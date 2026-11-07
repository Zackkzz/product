# VetSim

A veterinary clinical consultation prototype: interview a fictional owner, record differentials, inspect fixed examination and investigation findings, and review formative feedback.

The current application uses a Next.js/React frontend and a Python API. The course LiteLLM gateway routes owner dialogue, coverage analysis and personalized feedback using case-specific Markdown memories. The library contains 20 fictional cases. Authentication, database persistence and clinically reviewed cases are not implemented.

## Run locally

Use Node.js 20.9 or newer and `uv`. Local voice uses its own Python 3.11–3.12 environment.

```sh
npm install
uv sync --project backend --locked
cp .env.example .env.local
# Set LITELLM_API_KEY and LITELLM_BASE_URL in .env.local.
npm run voice:setup
```

Start local voice, the Python API, and the frontend together:

```sh
npm run product
```

Open [VetSim](http://127.0.0.1:3000/) and choose **Explore cases** to enter the [case library](http://127.0.0.1:3000/prototype). `npm run frontend` starts only Next.js. See [HYBRID.md](docs/HYBRID.md) for model settings, local speech setup, commands and runtime boundaries. `npm run product` loads `.env.local`; exported variables take precedence. Voice model downloads happen only during `voice:setup`.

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
| `dataset/v1/` | Unreviewed synthetic cases and train/validate/heldout dialogue exports |
| `examples/colab/` | Optional LoRA training demonstration and matching sample data |
| `scripts/` | Development launchers |
| `voice/` | Local Whisper transcription and Kokoro MLX speech runtime |
| `agents/` | Project agent instructions and engineering workflow references |
| `docs/` | Product proposal, prototype and testing guides, architecture and workflow references |

Follow [docs/layout.md](docs/layout.md) when adding or moving files. It describes the target structure, including a possible future TypeScript backend; the working Python prototype remains in place during that transition.

- [Product proposal](docs/project_proposal.md)
- [Editable architecture diagram](docs/architecture.excalidraw)
- [Architecture preview](docs/architecture.png)
- [Synthetic dataset notes](dataset/v1/README.md)
- [Project agent instructions](agents/AGENTS.md)

The clinical examples, model responses and checklist scores are illustrative and have not been approved for teaching or clinical use.
