"""Explicit model downloads; normal voice startup loads only local snapshots."""
from service import DATA, STT
from voice.tts import MODEL_ID, MODEL_PATH, speaker_name
from faster_whisper import WhisperModel
from huggingface_hub import snapshot_download

print(f"Downloading Whisper {STT} and {MODEL_ID}...", flush=True)
WhisperModel(STT, device="cpu", compute_type="int8", download_root=str(DATA / "whisper"))
speaker = speaker_name()
if speaker[:2] not in {"am", "af", "bm", "bf"} or "/" in speaker or "\\" in speaker:
    raise SystemExit("VETSIM_TTS_SPEAKER must name an English Kokoro voice, e.g. am_michael")
snapshot_download(repo_id=MODEL_ID, local_dir=str(MODEL_PATH),
                  allow_patterns=["config.json", "kokoro-v1_0.safetensors", f"voices/{speaker}.safetensors"])
print("Voice models installed. Run npm run product.")
