# Owner voice without fine-tuning

Research checked 30 October 2026. This note distinguishes **what the fictional owner says** from **what the owner sounds like**.

## Implemented direction

The user clarified that only remote models are restricted to the four approved SCX.ai IDs; local STT/TTS models are allowed. The implementation now uses the course LiteLLM gateway for text, local Faster Whisper transcription, and local Qwen3-TTS with fixed speaker Ryan and four controlled delivery profiles. See [HYBRID.md](../HYBRID.md) for setup and current boundaries. The alternatives below record the preceding research; reference voice cloning remains a later milestone.

## What the project has

- The [v1 owner-dialogue dataset](../../dataset/v1/README.md) contains 1,000 **text** prompt/completion examples, split into 600 train, 200 validate and 200 heldout examples. It contains no reference recordings or speaker labels. Its examples can inform phrasing through few-shot prompting or retrieval; they cannot specify a unique vocal timbre or train/condition a voice clone.
- Nineteen of the 20 current library cases have ten matching examples each in the train split. Molly (`canine-001`) has three separate [demo examples](../../examples/colab/owner_dialogue_demo.jsonl). A selected-case lookup is therefore small enough to implement without embeddings or a vector database.
- The current Python backend already retrieves the selected case's owner-visible Markdown facts for [Ollama text generation](../../docs/PROTOTYPE.md). Keep the case record as the factual authority. If retrieving dialogue examples for style, use only the train split, filter to the selected case where possible, and never feed validate/heldout examples into a runtime prompt. The validate and heldout splits have evaluation roles stated in the [dataset notes](../../dataset/v1/README.md).
- The browser currently transcribes the student's speech into editable text, while the owner API returns text. Speech output would be a separate TTS stage after the owner reply is accepted.

## Feasible paths

| Path | Spoken voice | What it uses from the dataset | Trade-off |
| --- | --- | --- | --- |
| A. Browser speech synthesis | A voice available on the student's device | Only the final owner reply text; optional selected-case style examples shape Ollama's wording | Smallest prototype change. Voice quality and identity vary by browser and operating system; no audio cloning. The [Web Speech API](https://developer.mozilla.org/en-US/docs/Web/API/SpeechSynthesis) exposes available voices and `speak()`/`cancel()`. |
| B. Local preset TTS | A selected, fixed Piper voice per owner or small owner group | Same text-only retrieval for wording; Piper turns final text into WAV | Consistent sound on a given deployment, local synthesis, no reference recording. Piper's [HTTP API](https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/API_HTTP.md) accepts text and returns WAV. The current implementation is [GPL-3.0](https://github.com/OHF-Voice/piper1-gpl); each voice has its own [model card and license](https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/VOICES.md). Check both before distribution. |
| C. Local conditioned TTS | A designed synthetic voice or a voice conditioned on an authorised recording | Dialogue examples still shape words. A separate audio clip and transcript condition the sound | Closest to a distinct, stable fictional owner voice, but adds a second model and hardware/latency work. [Qwen3-TTS Base](https://huggingface.co/Qwen/Qwen3-TTS-12Hz-0.6B-Base) supports reference-audio-plus-transcript voice cloning. Its [official API examples](https://github.com/QwenLM/Qwen3-TTS) show `create_voice_clone_prompt` and reuse of that prompt for multiple lines, without changing model weights. The same repo documents a VoiceDesign-to-reusable-reference workflow if no authorised recording exists. Qwen3-TTS code and this checkpoint are Apache-2.0; inspect the precise checkpoint before adoption. |

**Recommendation:** start with A to prove the interaction and interruption controls; choose B if a stable local preset voice is enough. Use C only if a recognisable fictional owner identity materially improves the teaching experience. The text dataset alone is insufficient for C's cloning path; create an original synthetic voice reference or obtain a consented recording and transcript. A speech model is separate from the existing Ollama `qwen3.5:9b` chat model.

## Implementation plan

1. **Set the text boundary.** Generate one grounded owner reply with the existing selected-case memory. Optionally retrieve 1–3 train examples for conversational style, filtered to the same case and question type; present them as examples, not facts. Review retrieved snippets for private facts and cross-case leakage. Because the dataset uses repeated templates, compare the added examples against the existing case-memory-only baseline before keeping retrieval.
2. **Keep text canonical.** Show the text response first. Hand only that exact text to TTS; never ask TTS to improvise clinical content. Return a short-lived audio URL or stream associated with the same case, attempt and message ID. If speech fails, the text remains usable.
3. **Add explicit playback controls.** Provide play, pause/stop, replay, mute and loading/error states. Cancel queued speech when switching cases, resetting, or starting a new owner turn. Default to user-initiated playback, because browsers may [block audible autoplay](https://developer.mozilla.org/en-US/docs/Web/Media/Guides/Autoplay).
4. **Evaluate separately.** On the existing validate split, compare factual grounding, unknown acknowledgements, hidden-answer refusal and style consistency with and without retrieved examples. Use heldout only after prompt/retrieval choices are fixed. For TTS, have listeners assess intelligibility of veterinary terms, speaker consistency, perceived naturalness and playback latency on the target hardware. Include failure/retry and rapid case-switching checks. The synthetic case content still needs educator review before teaching use.

## Decision still needed

“Voice dataset” may mean a separate collection of actual owner recordings that is not in this repository. If one exists, record its speaker consent, transcript, language, permitted uses and storage location before selecting path C. If it is the current JSONL, choose A or B now, or generate a new synthetic reference voice for C.
