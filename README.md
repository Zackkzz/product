# VetTutor

A veterinary clinical consultation prototype: interview a fictional owner, record differentials, inspect fixed examination and investigation findings, and review formative feedback.

The current application uses a Next.js/React frontend and a Python API. The course LiteLLM gateway routes owner dialogue, coverage analysis and personalized feedback using case-specific Markdown memories. The library contains 20 fictional cases. Authentication, database persistence and clinically reviewed cases are not implemented.

## Run locally

Use Node.js 22 and `uv`. The API and test suite support Python 3.10 or newer. Local voice uses Python 3.11–3.12 on Apple Silicon.

```sh
npm ci
uv sync --project backend --locked
cp .env.example .env.local
# Set LITELLM_API_KEY and LITELLM_BASE_URL in .env.local.
```

Start the text-only simulator:

```sh
npm run product:text
```

Open [VetTutor](http://127.0.0.1:3000/) and choose **Explore cases** to enter the [case library](http://127.0.0.1:3000/prototype). `npm run frontend` starts only Next.js. See [HYBRID.md](docs/HYBRID.md) for model settings, local speech setup, commands and runtime boundaries. `npm run product` loads `.env.local`; exported variables take precedence. Voice model downloads happen only during `voice:setup`. Questions and written work are sent to the course gateway for inference. Microphone audio is processed by the separate voice service.

For an Apple Silicon voice rehearsal, run `npm run voice:setup` and then
`npm run product`. For a presentation using the optimized build, run
`npm run build` followed by `npm run demo`. The demo binds to loopback and
keeps attempts in memory. The course key needs available inference budget.
After changing the key, restart the application. Build and start with matching
`VETSIM_API_PORT` or configure a trusted `VETSIM_API_ORIGIN` at build time.

## Verify an implementation

```sh
npm run test:all
npm run build
```

The complete check runs TypeScript, pytest and Playwright sequentially. See [TESTING.md](docs/TESTING.md) for browser installation, individual commands and the limits of the test coverage. Live model quality needs separate evaluation.

## Project map

| Location | Responsibility |
| --- | --- |
| `app/` | Next.js pages and layouts; `/` is the entrance and `/prototype` composes the consultation feature |
| `features/consultation/` | Consultation UI, browser-safe contracts and API requests |
| `knowledge/` | Twenty case memories, owner boundaries and private stage-specific clinical records |
| `backend/` | Python API, LiteLLM gateway client and pytest checks |
| `tests/` | Playwright configuration and browser workflows in `e2e/` |
| `examples/colab/` | Optional LoRA training demonstration and matching sample data |
| `scripts/` | Development launchers |
| `voice/` | Local Whisper transcription and Kokoro MLX speech runtime |
| `docs/` | Product proposal, prototype and testing guides, architecture and workflow references |

Follow [docs/layout.md](docs/layout.md) when adding or moving files. It describes the target structure, including a possible future TypeScript backend; the working Python prototype remains in place during that transition.

- [Product proposal](docs/project_proposal.md)
- [Editable architecture diagram](docs/architecture.excalidraw)
- [Architecture preview](docs/architecture.png)

The clinical examples, model responses and checklist scores are illustrative and have not been approved for teaching or clinical use.
