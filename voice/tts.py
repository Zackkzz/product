"""Fixed-speaker local Kokoro speech on Apple Silicon through MLX."""
import io
import os
from pathlib import Path

from backend.delivery import validate_delivery

MODEL_ID = "mlx-community/Kokoro-82M-bf16"
MODEL_PATH = Path(__file__).resolve().parents[1] / "artifacts" / "voice" / "kokoro"
# Kokoro has no instruction-based emotion control. Keep delivery changes subtle
# and preserve the same speaker and accepted words for every profile.
DELIVERY_SPEEDS = {"neutral": 1.0, "concerned": 0.96, "uncertain": 0.94, "reassured": 0.98}


def speaker_name():
    return os.environ.get("VETSIM_TTS_SPEAKER", "am_michael").strip()


class LocalTTS:
    def __init__(self):
        os.environ["HF_HUB_OFFLINE"] = "1"
        os.environ["TRANSFORMERS_OFFLINE"] = "1"
        import mlx.core as mx
        from mlx_audio.tts.utils import load_model
        requested = os.environ.get("VETSIM_TTS_DEVICE", "auto")
        if requested in {"auto", "mps"}:
            requested = "gpu"
        if requested not in {"cpu", "gpu"}:
            raise ValueError("Kokoro MLX requires VETSIM_TTS_DEVICE=auto, gpu or cpu on Apple Silicon")
        mx.set_default_device(mx.gpu if requested == "gpu" else mx.cpu)
        self.device = f"mlx-{requested}"
        self.speaker = speaker_name()
        self.voice_path = MODEL_PATH / "voices" / f"{self.speaker}.safetensors"
        if self.speaker[:2] not in {"am", "af", "bm", "bf"} or not self.voice_path.is_file():
            raise ValueError("Choose an installed English Kokoro VETSIM_TTS_SPEAKER and run npm run voice:setup")
        self.language = self.speaker[0]
        # Fail here rather than letting Misaki download a language model at runtime.
        import en_core_web_sm  # noqa: F401
        self.model = load_model(str(MODEL_PATH))

    def synthesize(self, text, delivery, *, retry=False):
        """Speak the exact accepted text; delivery labels never become speech."""
        import numpy as np
        import soundfile as sf
        validate_delivery(delivery)
        chunks = []
        for result in self.model.generate(
            text=text, voice=str(self.voice_path), lang_code=self.language,
            speed=DELIVERY_SPEEDS[delivery] + (0.025 if retry else 0),
        ):
            audio = np.asarray(result.audio, dtype=np.float32).reshape(-1)
            if len(audio):
                chunks.append(audio)
        if not chunks:
            raise ValueError("Kokoro returned no audio")
        output = io.BytesIO()
        sf.write(output, np.concatenate(chunks), self.model.sample_rate, format="WAV", subtype="PCM_16")
        return output.getvalue()
