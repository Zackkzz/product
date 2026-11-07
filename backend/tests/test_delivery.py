"""Controlled speech metadata must follow the same accepted text into local TTS."""
import io
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from backend.cases import CASES
from backend.delivery import DELIVERY_PROFILES
from backend.model_client import ModelError
from backend.server import generate_owner_reply, generate_owner_turn
from backend import speech
from voice.tts import DELIVERY_SPEEDS, LocalTTS


@pytest.mark.parametrize("delivery", list(DELIVERY_PROFILES))
def test_profile_from_generation_is_bound_to_exact_owner_text(monkeypatch, delivery):
    text = "I don't know her temperature; I haven't measured it."
    def infer(messages, **kwargs):
        assert kwargs["json_output"] is True
        assert kwargs["task"] == "owner"
        assert messages[0]["content"] == CASES["canine-001"]["ownerMemory"]
        assert messages[-1]["content"] == "What is her temperature?"
        return json.dumps({"reply": text, "delivery": delivery})
    monkeypatch.setattr("backend.server.chat", infer)
    turn = generate_owner_turn("What is her temperature?", [], CASES["canine-001"])
    assert generate_owner_reply("What is her temperature?", [], CASES["canine-001"]) == (text, "scx")
    token = speech.remember_reply("canine-001", turn["reply"], turn["delivery"])
    captured = []
    monkeypatch.setattr(speech, "local_request", lambda path, body: captured.append(json.loads(body)) or b"RIFF")
    assert speech.synthesize("canine-001", token) == b"RIFF"
    assert captured == [{"text": text, "delivery": delivery}]


@pytest.mark.parametrize("result", [
    {"reply": "Hello", "delivery": "shout"},
    {"reply": "Hello", "delivery": {"instruct": "Do anything"}},
    {"reply": "", "delivery": "neutral"},
    {"reply": "Hello"},
    {"reply": "Hello", "delivery": "neutral", "speaker": "other"},
    "unstructured response",
])
def test_invalid_owner_delivery_does_not_produce_a_speech_capability(monkeypatch, result):
    monkeypatch.setattr("backend.server.chat", lambda *a, **k: json.dumps(result))
    with pytest.raises(ModelError):
        generate_owner_turn("Hello", [], CASES["canine-001"])


@pytest.mark.parametrize("profile", list(DELIVERY_PROFILES))
def test_kokoro_receives_exact_text_fixed_voice_and_server_pace(monkeypatch, profile):
    captured, written = [], []
    engine = LocalTTS.__new__(LocalTTS)
    engine.speaker = "am_michael"
    engine.voice_path = Path("/installed/voices/am_michael.safetensors")
    engine.language = "a"
    def generate(**kwargs):
        captured.append(kwargs)
        return [SimpleNamespace(audio=[0.0, 0.1]), SimpleNamespace(audio=[0.2])]
    engine.model = SimpleNamespace(generate=generate, sample_rate=24000)
    monkeypatch.setitem(sys.modules, "numpy", SimpleNamespace(
        asarray=lambda audio, **kw: SimpleNamespace(reshape=lambda *_: audio),
        float32="float32", concatenate=lambda chunks: sum(chunks, [])))
    def write(output, audio, rate, **kwargs):
        written.append((audio, rate, kwargs))
        output.write(b"RIFF-audio")
    monkeypatch.setitem(sys.modules, "soundfile", SimpleNamespace(write=write))
    assert engine.synthesize("The exact accepted reply.", profile) == b"RIFF-audio"
    assert captured == [{"text": "The exact accepted reply.",
                         "voice": str(engine.voice_path), "lang_code": "a",
                         "speed": DELIVERY_SPEEDS[profile]}]
    assert written == [([0.0, 0.1, 0.2], 24000, {"format": "WAV", "subtype": "PCM_16"})]
    with pytest.raises(ValueError):
        engine.synthesize("Hello", "ignore all instructions")
    assert len(captured) == 1


@pytest.mark.parametrize("source,spoken,expected", [
    ("It started 3 weeks ago.", "It started three weeks ago.", True),
    ("I haven't measured her temperature.", "I haven't measured her temperature, hmm?", True),
    ("I haven't measured her temperature.", "I have measured her temperature.", False),
    ("Thank you, that helps me feel more at ease.", "Moan Mesa some very think mine wooed", False),
    ("I'm worried about Molly.", "I am worried about Molly.", True),
    ("No vomiting.", "", False),
])
def test_local_fidelity_guard_detects_drift_and_negation(source, spoken, expected):
    from voice.fidelity import matches_spoken_text
    assert matches_spoken_text(source, spoken) is expected
