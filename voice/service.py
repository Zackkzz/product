"""Local-only STT and Kokoro fixed-speaker TTS. Models are downloaded by setup_models.py."""
import io
import json
import os
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import BoundedSemaphore
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.product import load_environment
load_environment()

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "artifacts" / "voice"
from backend.delivery import DELIVERY_PROFILES, validate_delivery
from voice.tts import LocalTTS, MODEL_ID
from voice.fidelity import matches_spoken_text
from voice.audio_cache import AudioCache
VOICE = MODEL_ID
STT = os.environ.get("VETSIM_WHISPER_MODEL", "small.en")
LIMIT = 10 * 1024 * 1024
slot = BoundedSemaphore(1)


SAMPLE_RATE = 16_000
MAX_SAMPLES = 60 * SAMPLE_RATE


class InvalidRecording(ValueError):
    pass


def decode_recording(body):
    import av
    import numpy as np

    pcm = bytearray()
    resampler = av.AudioResampler(format="s16", layout="mono", rate=SAMPLE_RATE)

    def append(frames):
        for frame in frames:
            if len(pcm) + frame.samples * 2 > MAX_SAMPLES * 2:
                raise InvalidRecording("Record between 1 and 60 seconds.")
            pcm.extend(bytes(frame.planes[0])[:frame.samples * 2])

    try:
        with av.open(io.BytesIO(body)) as container:
            if not container.streams.audio:
                raise InvalidRecording("The recording has no audio.")
            for frame in container.decode(audio=0):
                append(resampler.resample(frame))
            append(resampler.resample(None))
    except av.FFmpegError:
        raise InvalidRecording("The recording could not be read. Try again.") from None
    if len(pcm) < SAMPLE_RATE * 2:
        raise InvalidRecording("Record between 1 and 60 seconds.")
    return np.frombuffer(pcm, dtype=np.int16).astype(np.float32) / 32768.0


def load_models():
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"
    from faster_whisper import WhisperModel
    stt, tts = (
        WhisperModel(STT, device="cpu", compute_type="int8", download_root=str(DATA / "whisper"), local_files_only=True),
        LocalTTS(),
    )
    # Pay lazy initialization costs before declaring readiness.
    from faster_whisper.audio import decode_audio
    warmup = tts.synthesize("Hello.", "neutral")
    audio = decode_audio(io.BytesIO(warmup), sampling_rate=16000)
    segments, _ = stt.transcribe(audio, language="en", vad_filter=True, beam_size=5)
    list(segments)
    return stt, tts


class Handler(BaseHTTPRequestHandler):
    timeout = 10
    def respond(self, status, body, content_type="application/json"):
        if content_type == "application/json":
            body = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/health":
            self.respond(200, {"status": "ready", "stt": STT, "tts": VOICE, "speaker": self.server.tts.speaker, "device": self.server.tts.device, "deliveryProfiles": list(DELIVERY_PROFILES)})
        else:
            self.respond(404, {"error": "Not found"})

    def do_POST(self):
        if self.path not in {"/transcribe", "/synthesize"}:
            self.respond(404, {"error": "Not found"})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            length = 0
        limit = LIMIT if self.path == "/transcribe" else 16_384
        if not 0 < length <= limit:
            self.respond(413, {"error": "Request too large or empty"})
            return
        if not slot.acquire(blocking=False):
            self.respond(429, {"error": "Voice service is busy. Try again."})
            return
        try:
            body = self.rfile.read(length)
            if self.path == "/transcribe":
                try:
                    audio = decode_recording(body)
                except InvalidRecording as error:
                    self.respond(400, {"error": str(error)})
                    return
                segments, _ = self.server.stt.transcribe(audio, language="en", vad_filter=True, beam_size=5)
                text = " ".join(segment.text.strip() for segment in segments).strip()
                if not text:
                    self.respond(422, {"error": "No speech detected. Try again."})
                    return
                self.respond(200, {"text": text})
            else:
                payload = json.loads(body)
                if not isinstance(payload, dict):
                    self.respond(400, {"error": "Expected a speech request"})
                    return
                text = payload.get("text")
                try:
                    delivery = validate_delivery(payload.get("delivery"))
                except ValueError:
                    self.respond(400, {"error": "Unknown owner delivery profile"})
                    return
                if not isinstance(text, str) or not text.strip() or len(text) > 5000:
                    self.respond(400, {"error": "Expected a short owner reply"})
                    return
                cached = self.server.audio_cache.get(text, delivery)
                if cached is not None:
                    self.respond(200, cached, "audio/wav")
                    return
                from faster_whisper.audio import decode_audio
                # A bounded retry can recover a bad acoustic sample without changing
                # the accepted words, speaker or delivery profile.
                for attempt in range(2):
                    audio_bytes = self.server.tts.synthesize(text, delivery, retry=bool(attempt))
                    check_audio = decode_audio(io.BytesIO(audio_bytes), sampling_rate=16000)
                    segments, _ = self.server.stt.transcribe(check_audio, language="en", vad_filter=True, beam_size=5)
                    transcript = " ".join(segment.text.strip() for segment in segments)
                    if matches_spoken_text(text, transcript):
                        self.server.audio_cache.put(text, delivery, audio_bytes)
                        self.respond(200, audio_bytes, "audio/wav")
                        break
                else:
                    self.respond(503, {"error": "Owner audio could not be verified. Use the text reply or try audio again."})
        except Exception:
            # Decoder/model errors can contain user text or paths; do not log payloads.
            self.respond(503, {"error": "Local speech processing failed. Try again."})
        finally:
            slot.release()


def main():
    print("Loading local Whisper and Kokoro-82M models...", flush=True)
    try:
        stt, tts = load_models()
    except Exception:
        raise SystemExit("Voice models are unavailable. Run npm run voice:setup first.")
    server = ThreadingHTTPServer(("127.0.0.1", int(os.environ.get("VETSIM_VOICE_PORT", "8002"))), Handler)
    server.stt, server.tts = stt, tts
    server.audio_cache = AudioCache()
    print(f"Local voice service ready on port {server.server_port}", flush=True)
    try:
        server.serve_forever()
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
