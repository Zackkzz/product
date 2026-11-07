"""Task-specific inference through the course LiteLLM gateway; credentials never leave the backend."""
import json
import os
from contextvars import ContextVar
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from urllib.parse import urlsplit

OWNER_MAX_TOKENS = 1000
_CALL_METADATA = ContextVar('model_call_metadata', default=None)


def call_metadata():
    """Return only safe completion status/token counts, never reasoning or credentials."""
    return dict(_CALL_METADATA.get() or {})


ALLOWED_MODELS = frozenset({"gpt-oss-120b", "MiniMax-M2.7", "Meta-Llama-3.3-70B-Instruct", "gemma-4-31B-it"})
GATEWAY_MODELS = {name: f"scx-{name}" for name in ALLOWED_MODELS}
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
    parsed = urlsplit(base)
    if parsed.scheme not in {"https", "http"} or not parsed.hostname or parsed.username or parsed.password or parsed.query or parsed.fragment:
        raise ModelError("Set LITELLM_BASE_URL (or legacy ENDPOINT) to the course LiteLLM URL "
                         "without embedded credentials, query parameters or fragments")
    return base if base.endswith("/chat/completions") else base + "/chat/completions"


def validate_configuration():
    for task in DEFAULTS:
        model_name(task)
    api_key()
    request_url()


def chat(messages, *, task="owner", max_tokens=200, temperature=0.2, json_output=False):
    _CALL_METADATA.set(None)
    key = api_key()
    payload = {"model": model_name(task), "messages": messages, "max_tokens": max_tokens, "temperature": temperature}
    if json_output:
        payload["response_format"] = {"type": "json_object"}
    request = Request(request_url(), data=json.dumps(payload).encode(),
                      headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"})
    try:
        with urlopen(request, timeout=120) as response:
            result = json.load(response)
        # Only final content is exposed. Provider reasoning fields are deliberately excluded.
        choice = result['choices'][0]
        usage = result.get('usage') or {}
        safe_usage = {name: usage[name] for name in ('prompt_tokens','completion_tokens','total_tokens')
                      if type(usage.get(name)) is int}
        reasoning = (usage.get('completion_tokens_details') or {}).get('reasoning_tokens')
        if type(reasoning) is int:
            safe_usage['reasoning_tokens'] = reasoning
        _CALL_METADATA.set({'finish_reason': choice.get('finish_reason'), 'usage': safe_usage})
        if choice.get('finish_reason') == 'length':
            raise ModelError('Model response reached the completion token budget', code='output_truncated')
        content = choice["message"]["content"]
        if not isinstance(content, str) or not content.strip() or "<think>" in content or "<|channel>" in content:
            raise ValueError("Missing or unseparated final answer")
        return content.strip()
    except HTTPError as error:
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
