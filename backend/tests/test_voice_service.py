"""Exercise the speech HTTP boundary and bounded content-verification retry offline."""
import json
import sys
from threading import Thread
from types import SimpleNamespace
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from http.server import ThreadingHTTPServer

import pytest

# Importing the standalone service must not load this developer's credentials in tests.
with patch("scripts.product.load_environment"):
    from voice.service import Handler
from voice.audio_cache import AudioCache


@pytest.fixture
def voice_api(monkeypatch):
    monkeypatch.setattr("voice.service.decode_recording", lambda body: [0] * 16000)
    module = SimpleNamespace(decode_audio=lambda *a, **kw: [0] * 16000)
    monkeypatch.setitem(sys.modules, "faster_whisper", SimpleNamespace(audio=module))
    monkeypatch.setitem(sys.modules, "faster_whisper.audio", module)
    calls = []
    transcripts = iter(["unrelated words", "The accepted owner reply."])
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    server.audio_cache = AudioCache()
    server.tts = SimpleNamespace(synthesize=lambda text, profile, **kw: calls.append((text, profile, kw["retry"])) or b"RIFF-test")
    server.stt = SimpleNamespace(transcribe=lambda *a, **kw: ([SimpleNamespace(text=next(transcripts))], None))
    Thread(target=server.serve_forever, daemon=True).start()
    try:
        yield f"http://127.0.0.1:{server.server_port}", calls, server
    finally:
        server.shutdown()
        server.server_close()


def post(url, payload):
    request = Request(url + "/synthesize", data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"})
    try:
        with urlopen(request) as response:
            return response.status, response.read()
    except HTTPError as error:
        return error.code, error.read()


def test_voice_retries_drift_once_without_changing_accepted_content(voice_api):
    url, calls, _ = voice_api
    assert post(url, {"text": "The accepted owner reply.", "delivery": "reassured"}) == (200, b"RIFF-test")
    assert calls == [("The accepted owner reply.", "reassured", False), ("The accepted owner reply.", "reassured", True)]


def test_unverified_audio_is_never_returned_after_retry(voice_api):
    url, calls, server = voice_api
    server.stt = SimpleNamespace(transcribe=lambda *a, **kw: ([SimpleNamespace(text="unrelated words")], None))
    status, body = post(url, {"text": "The accepted owner reply.", "delivery": "neutral"})
    assert status == 503
    assert "could not be verified" in json.loads(body)["error"]
    assert len(calls) == 2
    assert b"RIFF" not in body


def test_voice_rejects_unapproved_delivery_before_inference(voice_api):
    url, calls, _ = voice_api
    status, _ = post(url, {"text": "Hello", "delivery": "shout", "speaker": "different", "instruct": "arbitrary instructions"})
    assert status == 400
    assert calls == []


def test_repeated_text_reuses_verified_audio_without_any_model_calls(voice_api):
    url, calls, server = voice_api
    payload = {"text": "The accepted owner reply.", "delivery": "neutral"}
    first = post(url, payload)
    assert first == (200, b"RIFF-test")
    calls.clear()
    server.stt = SimpleNamespace(transcribe=lambda *a, **kw: pytest.fail("Cache hit must skip Whisper"))
    server.tts = SimpleNamespace(synthesize=lambda *a, **kw: pytest.fail("Cache hit must skip Kokoro"))
    assert post(url, payload) == first
    assert calls == []


def test_cache_keeps_different_text_and_delivery_separate(voice_api):
    url, calls, server = voice_api
    text = "The accepted owner reply."
    server.stt = SimpleNamespace(transcribe=lambda *a, **kw: ([SimpleNamespace(text=text)], None))
    assert post(url, {"text": text, "delivery": "neutral"})[0] == 200
    assert post(url, {"text": text, "delivery": "concerned"})[0] == 200
    other = "Another owner reply."
    server.stt = SimpleNamespace(transcribe=lambda *a, **kw: ([SimpleNamespace(text=other)], None))
    assert post(url, {"text": other, "delivery": "neutral"})[0] == 200
    assert len(calls) == 3


def test_failed_verification_is_not_cached(voice_api):
    url, calls, server = voice_api
    server.stt = SimpleNamespace(transcribe=lambda *a, **kw: ([SimpleNamespace(text="unrelated")], None))
    payload = {"text": "The accepted owner reply.", "delivery": "neutral"}
    assert post(url, payload)[0] == 503
    server.stt = SimpleNamespace(transcribe=lambda *a, **kw: ([SimpleNamespace(text=payload["text"])], None))
    assert post(url, payload) == (200, b"RIFF-test")
    assert len(calls) == 3


def test_audio_cache_evicts_least_recently_used_and_limits_bytes():
    cache = AudioCache(max_bytes=6, max_entries=2)
    cache.put("a", "neutral", b"aaa")
    cache.put("b", "neutral", b"bbb")
    assert cache.get("a", "neutral") == b"aaa"
    cache.put("c", "neutral", b"cc")
    assert cache.get("b", "neutral") is None
    cache.put("a", "neutral", b"aaaaa")
    assert cache.get("c", "neutral") is None
    assert cache.size == 5
    cache.put("too big", "neutral", b"1234567")
    assert cache.get("too big", "neutral") is None
    assert cache.size == 5


def test_fidelity_rejects_changed_quantities_and_units():
    from voice.fidelity import matches_spoken_text

    text = "I give her two tablets every morning before she eats her breakfast at home."
    assert matches_spoken_text(text, text.replace("two", "2"))
    assert not matches_spoken_text(text, text.replace("two", "five"))
    assert not matches_spoken_text(text, text.replace("tablets", "drops"))
