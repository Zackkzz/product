# Course LiteLLM and local voice development

The Python API sends owner dialogue, checklist coverage, and personalised feedback through the course LiteLLM gateway, which routes to the selected SCX.ai models. The approved logical model names (mapped to gateway IDs with a `scx-` prefix) are: `gpt-oss-120b`, `MiniMax-M2.7`, `Meta-Llama-3.3-70B-Instruct`, and `gemma-4-31B-it`. Defaults are GPT-OSS-120B for dialogue, coverage, and feedback; these assignments are provisional until case-specific evaluation. Citation validation remains in Python. Raw microphone audio and TTS text processing stay in the local voice service.


Interactive owner replies, checklist coverage, and written feedback try their configured model first. The default order is GPT-OSS-120B, MiniMax M2.7, Meta Llama 3.3 70B Instruct, then Gemma 4 31B IT. Failover runs within a shared request timeout and skips a fallback if it was already tried as the primary. Authentication failures and exhausted key budgets stop the chain. Evaluation runs stay on their configured model.

## First setup

Use Node.js 22, `uv`, and Python 3.11 or 3.12 for speech. `uv` selects the separate voice environment automatically. The application API continues to use its existing environment.

```sh
npm ci
uv sync --project backend --locked
cp .env.example .env.local
# Edit .env.local and set LITELLM_API_KEY and LITELLM_BASE_URL.
npm run voice:setup
npm run product
```

`voice:setup` installs the locked voice dependencies and downloads Faster Whisper `small.en`, Kokoro `82M-bf16`, and the selected voice under ignored `artifacts/voice/`. Kokoro uses MLX on Apple Silicon Macs. Setup also installs Misaki's English pronunciation dependencies and the spaCy English model. Normal startup loads local files without downloading weights. `VETSIM_TTS_SPEAKER=am_michael` selects the fixed English voice; choose another installed American/British English Kokoro voice and rerun setup to change it. `VETSIM_TTS_DEVICE=auto` selects the MLX GPU; `gpu` and `cpu` are explicit options (`mps` is accepted as a GPU alias). The service warms up synthesis and transcription before reporting readiness. Startup waits up to five minutes.

Open http://127.0.0.1:3000/prototype. `product` loads `.env` followed by `.env.local`; exported shell variables take precedence. Missing SCX credentials or unapproved model assignments fail startup with a configuration error. Startup waits for voice readiness before launching Python and Next.js. Ctrl+C terminates the owned process groups, including descendants. Repeated forwarded signals cannot interrupt cleanup; remaining groups are forced to stop after ten seconds. If any service exits, the remaining services stop. Existing services are not reused.

| Command | Services |
| --- | --- |
| `npm run product` | Local voice on 8002, Python API on 8000, Next.js on 3000 |
| `npm run frontend` | Next.js only; `-- --port 3001` overrides its default |
| `npm run prototype` | API and Next.js in development mode |
| `npm run product:text` | Development mode with typed questions and speech controls hidden |
| `npm run demo` | Serve the optimized text-only build after `npm run build` |
| `npm run voice` | Local voice service only |
| `npm run voice:setup` | Explicit voice dependency/model setup |

## Voice interaction

Press the microphone, speak, and press Stop. Recordings stop automatically just before the 60-second limit; uploads are capped at 10 MiB. The browser records audio using MediaRecorder rather than browser cloud speech recognition. The local service decodes supported browser containers with PyAV and transcribes English speech on CPU. Review/edit the transcript before Send. Starting recording stops owner playback.

Each owner message, including the opening statement, has Play/Stop controls. Play retrieves a WAV generated from that exact server-stored reply; retry/replay never calls the dialogue model. Mute disables playback. Speech failure preserves text. Case changes, stage changes, resets and unmounts cancel pending voice requests, release microphone tracks, stop audio, revoke audio URLs, and discard stale results.

Audio is generated on demand using a fixed Kokoro speaker and one of four controlled delivery profiles. Reference voice cloning, automatic playback, streaming speech, dialogue-example retrieval, and weight updates are outside milestones 1–3.

## Delivery selection

The owner generation call requests a JSON object containing `reply` and `delivery`. Python accepts only nonempty text and these four labels; invalid output returns a retryable model error. The remote model sees the case's scenario, owner boundaries and recent conversation, and selects delivery in the same request as the reply. Evaluation callers use the same generation path; saved evaluation records include the delivery policy.

| Profile | Local delivery |
| --- | --- |
| `neutral` | Normal pace (1.00×) |
| `concerned` | Slightly slower pace (0.96×) |
| `uncertain` | Slower pace (0.94×) |
| `reassured` | Relaxed pace (0.98×) |

Opening statements use `concerned`, matching the existing concerned-owner case roles. Subsequent profiles follow the scenario and conversation; there is no keyword-based emotion detector. Text and delivery are stored together in the short-lived message capability. The browser submits the case, attempt and message IDs for playback and cannot override the speaker, delivery, or TTS instruction. Changing a profile never authorizes new clinical facts. Kokoro does not support natural-language emotion instructions. The four profiles map only to code-owned pace settings, preserving the speaker and accepted text; they do not guarantee emotional expression. Synthesis joins all generated segments into one WAV, with at most one retry if content verification fails. Both attempts keep the same text, speaker and profile. Local Whisper checks each synthesized utterance against the accepted text; obvious drift or lost negation produces a retryable audio error while preserving chat text. Minor transcription differences are tolerated. This guard is not a clinical validator and may reject correctly spoken unusual terms; listening review and hardware latency measurements remain necessary.

## API and runtime boundaries

The browser uses same-origin `/api/*` routes, proxied by Next.js to Python. The LiteLLM virtual key remains server-side. Python calls the configured course LiteLLM chat-completions endpoint. `LITELLM_BASE_URL` selects the gateway and `LITELLM_API_KEY` holds the virtual key. Existing `ENDPOINT` and `SCX_API_KEY` settings remain supported aliases; there is no direct-provider fallback. Owner prompts receive only owner-visible case memory; feedback uses the checklist, case teaching point, and released results. Provider reasoning fields are excluded from user-visible output.

| Endpoint | Input / result |
| --- | --- |
| `POST /api/speech/transcriptions` | Audio bytes with an audio MIME type → editable `{text}` |
| `POST /api/owner` | Question, case ID, attempt ID and optional retry ID → reply, delivery profile, source `scx`, model, random message ID |
| `GET /api/case?id=...` | Public case, attempt ID, and opening-message capability |
| `POST /api/speech/syntheses` | Case, attempt and message IDs → `audio/wav` |
| `GET /api/speech/health` | Local service readiness and installed model IDs |
| `GET /api/readiness` | Gateway configuration status. Budget and connectivity are checked by a real request. |

Reply capabilities expire after 15 minutes and the cache is bounded to 128 entries. A valid attempt can recover playback from the originally accepted reply. They are random bearer tokens bound to the case, not authentication or persisted sessions. Clients cannot supply arbitrary synthesis text or reference paths. Verified WAV audio is cached in the voice service by exact text and delivery profile. The loaded model and fixed voice are shared for the lifetime of that cache. Repeat playback, including identical replies with different message IDs, reuses the audio without Kokoro synthesis or Whisper verification. The least recently used entries are evicted above 128 items or 64 MiB; failures and oversized audio are not cached. Restarting the voice service clears the cache. Message capabilities are still checked by the API before every playback request. The voice service binds to loopback, runs one inference request at a time, and rejects concurrent requests with a retryable busy response. Models are loaded once per service lifetime.

This is a single-machine development topology. For hosted deployment, local means infrastructure controlled by the project; microphone audio travels to that server, but not to SCX.ai. A shared production deployment needs authentication, per-user quotas, durable session isolation, and capacity planning. Attempt tokens in this demo expire after one hour of inactivity and are lost on API restart.

## Verification

Run `npm run test:all`, then `npm run build`. Browser tests mock speech hardware and SCX inference. Backend checks cover the model allowlist, task routing, case-bound synthesis capabilities and exact text handoff. A live smoke check should synthesize a short sentence, transcribe the resulting WAV, and verify both services work on the target hardware. A live SCX check requires a configured API key. Application tests do not establish the educational quality of the remote models.

Faster Whisper and Kokoro are separate dependencies because the standard-library API does not contain speech inference. Faster Whisper includes audio decoding through PyAV; the voice lock pins a compatible pre-17 decoder API. Kokoro runs through MLX-Audio with a fixed local voice pack. Misaki uses bundled eSpeak NG for unfamiliar English words. Runtime loads installed weights and language resources offline; setup is the only download step.

Sources: [LiteLLM proxy configuration](https://docs.litellm.ai/docs/proxy/user_keys), [SCX.ai compatibility](https://platform.scx.ai/docs/guides/openai-compatibility), [SCX.ai structured outputs](https://platform.scx.ai/docs/guides/structured-outputs), [Faster Whisper](https://github.com/SYSTRAN/faster-whisper), [MLX-Audio / Kokoro](https://github.com/Blaizzy/mlx-audio).

Owner text replies appear as soon as the API returns. A spinner is shown only while the request is pending, with a static reduced-motion alternative. Returning home, restarting or switching cases invalidates a pending response.

Measured on the development Mac using MLX GPU: the 13-word reply “She has been drinking more water than usual for about three weeks.” produced 4.47 seconds of audio in 1.19, 1.05, and 1.06 seconds through `/synthesize`, including Whisper verification after startup warmup. The previous Qwen path took 19.86 seconds for the same text. These are short-reply observations, not a latency guarantee for longer replies or retries.
