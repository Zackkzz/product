"""Verify provider restrictions and that speech can only render generated owner text."""
import io
import json
from urllib.error import HTTPError

import pytest

from backend import model_client, speech


@pytest.fixture(autouse=True)
def gateway_settings(monkeypatch):
    for key in ('LITELLM_API_KEY', 'LITELLM_OWNER_MODEL', 'LITELLM_COVERAGE_MODEL', 'LITELLM_FEEDBACK_MODEL'):
        monkeypatch.delenv(key, raising=False)
    monkeypatch.setenv('ENDPOINT', 'https://gateway.example/v1')
    monkeypatch.delenv('LITELLM_BASE_URL', raising=False)


def test_litellm_task_routing_and_final_content(monkeypatch):
    monkeypatch.setenv("SCX_API_KEY", "test-key")
    for task in ("OWNER", "COVERAGE", "FEEDBACK"):
        monkeypatch.delenv(f"SCX_{task}_MODEL", raising=False)
    captured = []

    def request(req, **kwargs):
        captured.append(json.loads(req.data))
        assert req.full_url == "https://gateway.example/v1/chat/completions"
        return io.BytesIO(json.dumps({"choices": [{"message": {"content": "Final answer", "reasoning_content": "private reasoning"}}]}).encode())

    monkeypatch.setattr(model_client, "urlopen", request)
    for task in model_client.DEFAULTS:
        assert model_client.chat([], task=task) == "Final answer"
    assert [item["model"] for item in captured] == ["scx-gpt-oss-120b", "scx-gpt-oss-120b", "scx-gpt-oss-120b"]


def test_unapproved_remote_model_is_rejected_without_request(monkeypatch):
    monkeypatch.setenv("SCX_OWNER_MODEL", "unapproved")
    monkeypatch.setenv("SCX_API_KEY", "test-key")
    monkeypatch.setattr(model_client, "urlopen", lambda *a, **k: pytest.fail("Must not call unapproved model"))
    with pytest.raises(model_client.ModelError):
        model_client.chat([])


def test_speech_token_preserves_exact_text_and_case(monkeypatch):
    token = speech.remember_reply("case-a", "The accepted owner reply.")
    captured = []
    monkeypatch.setattr(speech, "local_request", lambda path, data: captured.append(json.loads(data)) or b"WAV")
    assert speech.synthesize("case-a", token) == b"WAV"
    assert captured == [{"text": "The accepted owner reply.", "delivery": "concerned"}]
    with pytest.raises(speech.SpeechError):
        speech.synthesize("case-b", token)
    monkeypatch.setattr(speech.time, "monotonic", lambda: float("inf"))
    with pytest.raises(speech.SpeechError):
        speech.synthesize("case-a", token)


def test_authentication_failure_preserves_status_without_provider_body(monkeypatch):
    monkeypatch.setenv('SCX_API_KEY', 'private-key')
    monkeypatch.setenv('SCX_OWNER_MODEL', 'gpt-oss-120b')

    def unauthorized(*args, **kwargs):
        raise HTTPError('https://gateway.example/v1/chat/completions', 401,
                        'private-provider-detail', None, io.BytesIO(b'private-body'))

    monkeypatch.setattr(model_client, 'urlopen', unauthorized)
    with pytest.raises(model_client.ModelError) as caught:
        model_client.chat([{'role': 'user', 'content': 'Hello'}])
    assert caught.value.code == 'http_401'
    assert 'API key rejected' in str(caught.value)
    assert 'private-' not in str(caught.value)


@pytest.mark.parametrize('base', ['https://gateway.example/v1', 'https://gateway.example/v1/', 'https://gateway.example/v1/chat/completions'])
def test_configured_gateway_and_virtual_key_are_used(monkeypatch, base):
    monkeypatch.setenv('LITELLM_BASE_URL', base)
    monkeypatch.setenv('LITELLM_API_KEY', 'virtual-key')
    monkeypatch.setenv('SCX_API_KEY', 'old-key')
    monkeypatch.setenv('LITELLM_OWNER_MODEL', 'scx-gpt-oss-120b')

    def respond(req, **kwargs):
        assert req.full_url == 'https://gateway.example/v1/chat/completions'
        assert req.get_header('Authorization') == 'Bearer virtual-key'
        assert json.loads(req.data)['model'] == 'scx-gpt-oss-120b'
        return io.BytesIO(b'{"choices":[{"message":{"content":"Hello"}}]}')

    monkeypatch.setattr(model_client, 'urlopen', respond)
    assert model_client.chat([]) == 'Hello'


def test_missing_endpoint_cannot_fall_back_to_direct_provider(monkeypatch):
    monkeypatch.delenv('ENDPOINT', raising=False)
    monkeypatch.delenv('LITELLM_BASE_URL', raising=False)
    monkeypatch.setenv('SCX_API_KEY', 'virtual-key')
    monkeypatch.setattr(model_client, 'urlopen', lambda *a, **k: pytest.fail('Must not send key to a default provider'))
    with pytest.raises(model_client.ModelError, match='LITELLM_BASE_URL'):
        model_client.chat([])


def test_truncated_answers_fail_without_exposing_reasoning(monkeypatch):
    monkeypatch.setenv('SCX_API_KEY','test-key')
    payload={'choices':[{'finish_reason':'length','message':{'content':'Partial answer','reasoning_content':'private reasoning'}}],
             'usage':{'prompt_tokens':50,'completion_tokens':200,'total_tokens':250,
                      'completion_tokens_details':{'reasoning_tokens':180}}}
    monkeypatch.setattr(model_client,'urlopen',lambda *a,**k:io.BytesIO(json.dumps(payload).encode()))
    with pytest.raises(model_client.ModelError) as caught:
        model_client.chat([])
    assert caught.value.code=='output_truncated'
    metadata=model_client.call_metadata()
    assert metadata['finish_reason']=='length'
    assert metadata['usage']['reasoning_tokens']==180
    assert 'private reasoning' not in json.dumps(metadata)


def test_invalid_gateway_shape_is_sanitized(monkeypatch):
    monkeypatch.setenv("LITELLM_API_KEY", "test-only")
    monkeypatch.setattr("backend.model_client.urlopen", lambda *args, **kwargs: io.BytesIO(b'{"choices":[null]}'))
    with pytest.raises(model_client.ModelError) as caught:
        model_client.chat([{"role": "user", "content": "Hi"}])
    assert caught.value.code == "invalid_response"


def test_gateway_rejects_plain_http_and_redirects(monkeypatch):
    from backend.model_client import RejectRedirects, request_url
    monkeypatch.setenv("LITELLM_BASE_URL", "http://gateway.example/v1")
    with pytest.raises(model_client.ModelError):
        request_url()
    assert RejectRedirects().redirect_request(None, None, 302, "", {}, "https://other.example") is None


def test_interactive_requests_try_models_in_order_and_record_the_serving_model(monkeypatch):
    monkeypatch.setenv("LITELLM_API_KEY", "test-only")
    attempts = []

    def open_request(request, timeout):
        model = json.loads(request.data)["model"]
        attempts.append(model)
        if len(attempts) < 4:
            raise HTTPError(request.full_url, 503, "Unavailable", {}, io.BytesIO())
        return io.BytesIO(b'{"choices":[{"message":{"content":"Owner reply"}}]}')

    monkeypatch.setattr(model_client, "urlopen", open_request)
    assert model_client.chat([], fallback=True) == "Owner reply"
    assert attempts == [
        "scx-gpt-oss-120b",
        "scx-MiniMax-M2.7",
        "scx-Meta-Llama-3.3-70B-Instruct",
        "scx-gemma-4-31B-it",
    ]
    assert model_client.call_metadata()["model"] == "scx-gemma-4-31B-it"


@pytest.mark.parametrize(("fallback", "status", "body", "expected"), [
    (True, 429, b'{"error":{"message":"Key budget exceeded"}}', "gateway_budget"),
    (True, 401, b"", "http_401"),
    (False, 503, b"", "http_503"),
])
def test_fallback_stops_for_key_errors_and_is_disabled_for_evaluations(
        monkeypatch, fallback, status, body, expected):
    monkeypatch.setenv("LITELLM_API_KEY", "test-only")
    attempts = []

    def open_request(request, timeout):
        attempts.append(json.loads(request.data)["model"])
        raise HTTPError(request.full_url, status, "Gateway error", {}, io.BytesIO(body))

    monkeypatch.setattr(model_client, "urlopen", open_request)
    with pytest.raises(model_client.ModelError) as caught:
        model_client.chat([], fallback=fallback)
    assert caught.value.code == expected
    assert attempts == ["scx-gpt-oss-120b"]
