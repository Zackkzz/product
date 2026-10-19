# VetSim

A veterinary clinical consultation prototype: interview a fictional owner, record differentials, inspect fixed examination and investigation findings, and review formative feedback.

The current application uses a Next.js/React frontend and a Python API. Ollama provides optional local-model dialogue; scripted mode supports development and automated tests without a model. Authentication, database persistence and clinically reviewed cases are not implemented.

## Run locally

Use Node.js 20.9 or newer, Python 3.9 or newer, and `uv`.

```sh
npm install
uv sync --project backend --locked
```

For a deterministic preview without downloading a model:

```sh
VETSIM_INFERENCE_MODE=scripted npm run prototype
```

Open [the consultation prototype](http://localhost:3000/prototype). For local Ollama inference and configuration details, read [PROTOTYPE.md](docs/PROTOTYPE.md). The [.env.example](.env.example) file documents the supported variables; export them in your shell because the Python launcher does not load dotenv files.

## Verify an implementation

```sh
npm run test:all
npm run build
```

The complete check runs TypeScript, pytest and Playwright sequentially. See [TESTING.md](docs/TESTING.md) for browser installation, individual commands and the limits of the test coverage. Live model quality needs separate evaluation.

## Project map

| Location | Responsibility |
| --- | --- |
| `app/` | Next.js pages and layouts; `/prototype` composes the consultation feature |
| `features/consultation/` | Consultation UI, browser-safe contracts and API requests |
| `backend/` | Current Python API, Ollama client and pytest checks |
| `tests/` | Playwright configuration and browser workflows in `e2e/` |
| `dataset/v1/` | Unreviewed synthetic cases and train/validate/heldout dialogue exports |
| `examples/colab/` | Optional LoRA training demonstration and matching sample data |
| `scripts/` | Development launcher |
| `agents/` | Project agent instructions and engineering workflow references |
| `docs/` | Product proposal, prototype and testing guides, architecture and workflow references |

Follow [docs/layout.md](docs/layout.md) when adding or moving files. It describes the target structure, including a possible future TypeScript backend; the working Python prototype remains in place during that transition.

- [Product proposal](docs/project_proposal.md)
- [Editable architecture diagram](docs/architecture.excalidraw)
- [Architecture preview](docs/architecture.png)
- [Synthetic dataset notes](dataset/v1/README.md)
- [Project agent instructions](agents/AGENTS.md)

The clinical examples, model responses and checklist scores are illustrative and have not been approved for teaching or clinical use.
