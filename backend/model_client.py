"""Task-specific inference through the course LiteLLM gateway; credentials never leave the backend."""
import json
import os
import time
from contextvars import ContextVar
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener
from urllib.parse import urlsplit

class RejectRedirects(HTTPRedirectHandler):
    """Keep the gateway bearer token on the configured HTTPS origin."""

    def redirect_request(self, request, response, code, message, headers, new_url):
        return None


urlopen = build_opener(RejectRedirects()).open
OWNER_MAX_TOKENS = 1000
_CALL_METADATA = ContextVar('model_call_metadata', default=None)


def call_metadata():
    """Return the serving model and safe completion statistics."""
    return dict(_CALL_METADATA.get() or {})


FALLBACK_MODELS = ("MiniMax-M2.7", "Meta-Llama-3.3-70B-Instruct", "gemma-4-31B-it")
ALLOWED_MODELS = frozenset(("gpt-oss-120b", *FALLBACK_MODELS))
GATEWAY_MODELS = {name: f"scx-{name}" for name in ALLOWED_MODELS}
FALLBACK_ERRORS = frozenset({
    "http_404", "http_429", "http_500", "http_502", "http_503", "http_504",
    "network_error", "invalid_response", "output_truncated",
})
REQUEST_TIMEOUT = 25
FALLBACK_ATTEMPT_TIMEOUT = 12
DEFAULTS = {"owner": "gpt-oss-120b", "coverage": "gpt-oss-120b", "feedback": "gpt-oss-120b"}


class ModelError(Exception):
    """Inference failed; code is safe to persist without provider response bodies."""

    def __init__(self, message, *, code="model_unavailable"):
        super().__init__(message)
        self.code = code


def model_name(task="owner"):
    primary, legacy = f"LITELLM_{task.upper()}_MODEL", f"SCX_{task.upper()}_MODEL"
    variable = primary if primary in os.environ else legacy
    model = os.environ.get(variable, DEFAULTS[task]).strip()
    if model in GATEWAY_MODELS:
        return GATEWAY_MODELS[model]
    if model in GATEWAY_MODELS.values():
        return model
    raise ModelError(f"{variable} must select one of the four approved course models")


def api_key():
    # Existing .env files used SCX_API_KEY for the course virtual key.
    key = os.environ.get("LITELLM_API_KEY", os.environ.get("SCX_API_KEY", "")).strip()
    if not key:
        raise ModelError("LITELLM_API_KEY is missing (legacy SCX_API_KEY is also supported). "
                         "Set the course virtual key in .env or export it in your shell")
    return key


def request_url():
    """Accept a gateway base URL or an existing full chat-completions endpoint."""
    base = os.environ.get("LITELLM_BASE_URL", os.environ.get("ENDPOINT", "")).strip().rstrip("/")
    try:
        parsed = urlsplit(base)
        valid_port = parsed.port is None or 0 < parsed.port <= 65535
    except ValueError:
        raise ModelError("Invalid LiteLLM gateway URL", code="invalid_configuration") from None
    if (parsed.scheme != "https" or not parsed.hostname or not valid_port
            or parsed.username or parsed.password or parsed.query or parsed.fragment):
        raise ModelError("Set LITELLM_BASE_URL (or legacy ENDPOINT) to the course HTTPS LiteLLM URL "
                         "without embedded credentials, query parameters or fragments")
    return base if base.endswith("/chat/completions") else base + "/chat/completions"


def validate_configuration():
    for task in DEFAULTS:
        model_name(task)
    api_key()
    request_url()


def chat(messages, *, task="owner", max_tokens=200, temperature=0.2, json_output=False, fallback=False):
    """Pin evaluations to one model and let interactive requests opt into failover."""
    _CALL_METADATA.set(None)
    key = api_key()
    primary = model_name(task)
    url = request_url()
    payload = {"messages": messages, "max_tokens": max_tokens, "temperature": temperature}
    if json_output:
        payload["response_format"] = {"type": "json_object"}
    headers = {"Content-Type": "application/json", "Authorization": f"Bearer {key}"}
    candidates = [primary]
    if fallback:
        candidates.extend(GATEWAY_MODELS[name] for name in FALLBACK_MODELS if GATEWAY_MODELS[name] != primary)
    deadline = time.monotonic() + REQUEST_TIMEOUT
    for index, model in enumerate(candidates):
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise ModelError("The model gateway timed out", code="network_error")
        timeout = min(FALLBACK_ATTEMPT_TIMEOUT, remaining) if index < len(candidates) - 1 else remaining
        request = Request(url, data=json.dumps({**payload, "model": model}).encode(), headers=headers)
        _CALL_METADATA.set(None)
        try:
            return _chat_once(request, model, timeout)
        except ModelError as error:
            if (error.code not in FALLBACK_ERRORS or index == len(candidates) - 1
                    or time.monotonic() >= deadline):
                raise


def _chat_once(request, model, timeout):
    try:
        with urlopen(request, timeout=timeout) as response:
            body = response.read(1_048_577)
        if len(body) > 1_048_576:
            raise ValueError("Oversized provider response")
        result = json.loads(body)
        # Only final content is exposed. Provider reasoning fields are deliberately excluded.
        choice = result["choices"][0]
        usage = result.get("usage") or {}
        if not isinstance(choice, dict) or not isinstance(usage, dict):
            raise ValueError("Invalid completion fields")
        details = usage.get("completion_tokens_details") or {}
        if not isinstance(details, dict):
            raise ValueError("Invalid token usage fields")
        safe_usage = {name: usage[name] for name in ('prompt_tokens','completion_tokens','total_tokens')
                      if type(usage.get(name)) is int}
        reasoning = details.get('reasoning_tokens')
        if type(reasoning) is int:
            safe_usage['reasoning_tokens'] = reasoning
        _CALL_METADATA.set({'model': model, 'finish_reason': choice.get('finish_reason') if isinstance(choice.get('finish_reason'), str) else None, 'usage': safe_usage})
        if choice.get('finish_reason') == 'length':
            raise ModelError('Model response reached the completion token budget', code='output_truncated')
        content = choice["message"]["content"]
        if not isinstance(content, str) or not content.strip() or "<think>" in content or "<|channel>" in content:
            raise ValueError("Missing or unseparated final answer")
        return content.strip()
    except HTTPError as error:
        if error.code == 429:
            try:
                quota_exhausted = b"budget" in error.read(4096).lower()
            except OSError:
                quota_exhausted = False
            if quota_exhausted:
                raise ModelError("The model gateway budget is exhausted", code="gateway_budget") from None
        hints = {
            401: "API key rejected. Check the course LiteLLM virtual key and configured gateway",
            403: "Access denied. Check project/model permissions",
            429: "Rate or quota limit reached",
        }
        hint = hints.get(error.code, "Provider request failed")
        raise ModelError(f"LiteLLM HTTP {error.code}: {hint}", code=f"http_{error.code}") from error
    except (URLError, OSError) as error:
        raise ModelError("LiteLLM network connection failed", code="network_error") from error
    except (ValueError, KeyError, IndexError, TypeError) as error:
        raise ModelError("LiteLLM returned no usable final answer", code="invalid_response") from error
