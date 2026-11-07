# Project Directory Layout

**Status:** recommended target layout, not a description of everything currently implemented.

**Updated:** 16 October 2026.

Use one Next.js application with a TypeScript backend implemented through Route Handlers. Keep clinical content, model evaluation and Python training workflows alongside the application, with explicit boundaries between them.

The current workspace has a root-level `app/`, reusable consultation UI in `features/consultation/`, a Python prototype in `backend/`, synthetic cases and dialogue splits in `dataset/v1/`, browser tests in `tests/e2e/`, and Colab examples in `examples/colab/`. The project instructions in `agents/AGENTS.md` require implementations to follow these boundaries and run the relevant tests. Preserve the working prototype while introducing the remaining target structure incrementally.

## 1. Recommended tree

The tree shows responsibilities and representative files. Create directories when a feature needs them rather than scaffolding every empty folder upfront.

```text
product/
├── app/                                  # Next.js routing, layouts and HTTP entry points
│   ├── layout.tsx
│   ├── page.tsx
│   ├── styles.css
│   ├── (auth)/
│   │   └── sign-in/page.tsx
│   ├── (student)/
│   │   ├── cases/page.tsx
│   │   ├── attempts/[attemptId]/page.tsx
│   │   └── progress/page.tsx
│   ├── (educator)/
│   │   └── educator/
│   │       ├── cases/page.tsx
│   │       └── reviews/page.tsx
│   ├── api/
│   │   ├── cases/route.ts
│   │   ├── attempts/
│   │   │   ├── route.ts
│   │   │   └── [attemptId]/
│   │   │       ├── route.ts
│   │   │       ├── messages/route.ts
│   │   │       ├── differentials/route.ts
│   │   │       ├── examination/route.ts
│   │   │       ├── investigations/route.ts
│   │   │       └── submissions/route.ts
│   │   └── educator/reviews/route.ts
│   └── prototype/page.tsx                # Existing prototype during transition
│
├── features/                             # Feature-specific UI and browser-safe contracts
│   ├── case-library/
│   │   ├── components/
│   │   └── case-summary.schema.ts        # Only fields permitted in a public case summary
│   ├── consultation/
│   │   ├── components/
│   │   │   ├── consultation-prototype.tsx
│   │   │   ├── clinical-workspace.tsx
│   │   │   ├── progress-panel.tsx
│   │   │   ├── owner-chat.tsx
│   │   │   ├── patient-context.tsx
│   │   │   └── prototype-state.tsx
│   │   ├── api.ts                       # Browser requests to the prototype API
│   │   ├── hooks/
│   │   └── contracts.ts                 # Released findings, messages, submissions
│   ├── debrief/
│   │   └── components/
│   ├── progress/
│   │   └── components/
│   └── educator/
│       └── components/
│
├── components/                           # UI reused across multiple features
│   ├── ui/                               # shadcn/ui primitives
│   └── app-shell.tsx
│
├── server/                               # Server-only application and integration code
│   ├── auth/
│   │   ├── session.ts
│   │   └── permissions.ts
│   ├── cases/
│   │   ├── case.service.ts
│   │   ├── case.repository.ts
│   │   └── case-record.schema.ts         # Full record, including hidden answer key
│   ├── simulation/
│   │   ├── simulation.service.ts
│   │   ├── progression.ts
│   │   ├── progression.test.ts
│   │   ├── owner-context.ts
│   │   ├── owner-context.test.ts
│   │   └── attempt.repository.ts
│   ├── assessment/
│   │   ├── assessment.service.ts
│   │   ├── rubric.ts
│   │   └── assessment.repository.ts
│   ├── review/
│   │   ├── review.service.ts
│   │   └── review.repository.ts
│   ├── prompts/
│   │   ├── owner/v1.ts
│   │   ├── assessment/v1.ts
│   │   └── registry.ts                  # Explicit prompt versions
│   └── integrations/
│       ├── supabase/
│       │   ├── server.ts
│       │   └── database.types.ts        # Generated from the database schema
│       ├── models/
│       │   ├── model-client.ts          # App-facing inference interface
│       │   ├── litellm-client.ts        # Course gateway
│       │   ├── ollama-client.ts         # Optional local development provider
│       │   └── model-config.ts          # Model ID, limits and adapter identity
│       └── weave/
│           └── trace.ts                # Approved fields and telemetry filtering
│
├── lib/                                  # Small, genuinely shared technical helpers
│   ├── env.server.ts                     # Validated server configuration
│   └── supabase/browser.ts               # Browser client for authentication
│
├── public/                               # Assets safe for unauthenticated public access
│   ├── icons/
│   └── illustrations/
│
├── content/                              # Authored, versioned teaching content
│   ├── README.md                         # Case format, review and publication process
│   ├── cases/
│   │   ├── drafts/canine-001/v1.json
│   │   └── published/                    # Only educator-approved case versions
│   └── references/
│       └── manifest.json                 # Citations, permissions and asset references
│
├── dataset/                              # Data preparation and training/evaluation exports
│   ├── README.md
│   └── v1/                               # Fictional, unreviewed development data
│       ├── cases.jsonl                   # Source case records; contains hidden answer keys
│       ├── generate_cases.py
│       ├── generate.py
│       ├── manifest.json                 # Case families assigned before augmentation
│       ├── train/owner_dialogue.jsonl
│       ├── validate/owner_dialogue.jsonl
│       └── heldout/owner_dialogue.jsonl
│
├── evals/                                # Model behaviour, separate from application tests
│   ├── __main__.py                        # Baseline run, regression check and report CLI
│   ├── runner.py                          # Assertions, records and comparison gates
│   ├── auto_publish.py                    # Automatic upload through the Weave uv environment
│   ├── weave_export.py                    # Dataset, evaluation and comparison records
│   ├── fixtures/                          # Hand-authored offline evaluator responses
│   ├── tests/                             # Evaluator regression tests (included in npm test)
│   ├── README.md
│   ├── datasets/
│   │   └── development/                  # Reviewed development scenarios and references
│   ├── scorers/
│   │   ├── grounding.ts
│   │   └── disclosure.ts
│   ├── configs/
│   └── run.ts                            # Calls the same application services/model client
│
├── training/                             # Optional Python fine-tuning workflow
│   ├── README.md
│   ├── requirements.txt                 # Training dependencies, separate from app tooling
│   ├── configs/
│   └── src/
│       ├── prepare_dataset.py
│       └── train_owner_lora.py
│
├── examples/
│   └── colab/                            # Existing self-contained teaching demonstration
│       ├── veterinary_owner_lora.ipynb
│       └── owner_dialogue_demo.jsonl
│
├── supabase/                             # Reproducible database and policy changes
│   ├── config.toml
│   ├── migrations/
│   └── seed.sql                          # Minimal development fixtures and metadata
│
├── tests/
│   ├── playwright.config.ts              # Browser runner configuration
│   ├── vitest.config.ts                  # Introduce with TypeScript application tests
│   ├── e2e/                              # Playwright browser workflows
│   │   ├── prototype.e2e.ts
│   │   └── consultation.e2e.ts
│   ├── integration/                      # Repositories, authorisation and HTTP integration
│   └── fixtures/                         # Small synthetic fixtures; no student records
│
├── backend/                              # Existing Python prototype during transition
│   ├── server.py
│   ├── ollama_client.py
│   ├── owner_prompt.py                   # Shared owner grounding rules; no scripted responses
│   ├── pyproject.toml                     # Python prototype and test dependencies
│   ├── uv.lock                            # Locked backend dependencies
│   └── tests/
├── scripts/                              # Project commands with little business logic
│   ├── prototype.py                      # Existing frontend/backend launcher
│   ├── validate-cases.ts
│   └── import-cases.ts
│
├── deploy/                               # Deployment configuration when a host is selected
│   ├── Dockerfile                        # Optional Next.js application image
│   └── inference/                        # Optional custom serving configuration
├── artifacts/                            # Ignored checkpoints, adapters, traces and eval output
│
├── docs/                                # Project documentation
│   ├── project_proposal.md
│   ├── PROTOTYPE.md                       # Current prototype workflow
│   ├── TESTING.md                         # Actual supported checks
│   ├── layout.md
│   ├── architecture.excalidraw
│   └── architecture.png
├── agents/                               # Agent instructions and workflow references
│   ├── AGENTS.md                          # Implementation and testing rules
│   ├── domain.md
│   ├── issue-tracker.md
│   └── triage-labels.md
├── README.md                             # Entry point and actual development commands
├── .env.example                          # Variable names and non-secret placeholders
├── .gitignore
├── package.json
├── package-lock.json
├── next.config.ts
├── next-env.d.ts                         # Next.js-generated type declarations
└── tsconfig.json
```

## 2. Responsibilities and import boundaries

### Routing and UI

- Keep `app/` at the repository root, matching the current project. A `src/app/` migration provides no immediate benefit here.
- Pages and layouts compose feature components. Extract the existing large consultation page into `features/consultation/` as individual parts change.
- Route groups such as `(student)` organise layouts without adding URL segments. Groups are not permission boundaries; every server operation still authorises the caller.
- Put a component in `features/` when it belongs to one product workflow. Promote it into root `components/` only when multiple features actually share it.
- `components/ui/` holds reusable UI primitives. Clinical state transitions and assessment rules belong to server modules.

### Backend

The request dependency direction is:

```text
React UI → app/api/**/route.ts → server/<feature>/*.service.ts
                                      ↓
                         repositories / integration clients
                                      ↓
                       Supabase / model API / approved telemetry
```

- Route Handlers validate transport input, establish identity, authorise the operation, call a service and construct an HTTP response.
- Services own simulation actions and assessment behaviour. Persist the authoritative attempt stage and transcript on the server.
- Keep repositories near the feature that owns their records. All database requests pass through repository/integration code.
- `server/simulation/progression.ts` owns allowed stage transitions. `owner-context.ts` builds an explicit owner-only projection of the full case.
- Mark server entry modules with `import "server-only"` so accidental imports into client code fail at build time.
- Browser-safe request/response contracts describe released information. Keep the full case schema under `server/cases/`; UI code must not import a record that includes the answer key.
- Put provider-specific transport in `server/integrations/models/`. Owner and assessment services depend on the app-facing interface rather than scattering LiteLLM or Ollama calls across the codebase.

The exact shape of shared error classes and HTTP response helpers should follow the implementation as it develops. Add them when repeated handling warrants a shared abstraction rather than creating a generic framework upfront.

## 3. Clinical content, datasets and public assets

These directories have different purposes and release rules:

| Location | Purpose | Availability |
| --- | --- | --- |
| `public/` | Icons and other public assets | Anyone can fetch these files; exclude complete cases and hidden findings |
| `content/cases/drafts/` | Authored or synthetic cases awaiting review | Development and review only |
| `content/cases/published/` | Approved, versioned source cases | Import through a controlled server process into the runtime database |
| `dataset/v1/cases.jsonl` | Synthetic development case source | Contains answer keys; explicitly unreviewed and not automatically teaching content |
| `dataset/v1/train/` and `dataset/v1/validate/` | Derived owner-dialogue records | Include provenance, review status and source case/family IDs |
| `dataset/v1/heldout/` | Held-out owner-dialogue records | Keep separate from training and tuning; each related case family stays in one split |
| `evals/datasets/development/` | Behavioural scenarios used during improvement | Separate from the locked final evaluation set |
| `artifacts/` | Outputs from training, evaluation and inference | Ignored locally or stored in an appropriately controlled artifact store |

Keep authored case content as the canonical source for each clinical version. The database is its runtime publication, and dialogue datasets are derived exports. Record source IDs and versions instead of maintaining independently editable copies of the same clinical facts.

Runtime case files do not belong in `public/` or client imports. Store investigation images and references in protected Supabase Storage, with access granted only after the appropriate stage. A folder name alone provides no security: enforce access in the application and database/storage policies.

Large source collections, licensed material and private records need appropriate external storage and access controls. Keep the locked final evaluation corpus outside a public repository and outside training exports; reference its authorised location and version in evaluation configuration.

## 4. Application tests, evaluations and training

- **Unit tests:** colocate meaningful `*.test.ts` files with progression, context selection and other application logic. Vitest is the target TypeScript test runner.
- **Integration tests:** use `tests/integration/` for persistence, ownership checks, disclosure boundaries and HTTP behaviour.
- **Browser tests:** use `tests/e2e/` for Playwright consultation workflows. The prototype test continues to cover the current prototype.
- **Model evaluations:** use `evals/` for grounded responses, information disclosure, structured feedback and educator comparisons. Reuse the actual prompt builder and model client rather than writing a separate approximation of production behaviour.
- **Training:** keep Python training dependencies and scripts in `training/`. Next.js does not import or execute training jobs during user requests.
- **Colab demonstration:** keep the existing notebook self-contained. Its embedded data and companion JSONL are an intentional teaching convenience; continue checking that they match. Later training jobs should read a versioned dataset export rather than copy examples into several scripts.
- **Generated outputs:** store adapters and checkpoints in `artifacts/` or an artifact registry, with base-model revision, tokenizer/chat template, dataset hash, configuration and observed dependency versions.

The backend uses its own `uv` project. `npm test` invokes the Python prototype tests through that project, `npm run typecheck` checks TypeScript, and `npm run test:e2e` invokes Playwright. `npm run test:all` runs those checks sequentially. Update `package.json` and `docs/TESTING.md` together when TypeScript tests or additional model-evaluation commands are introduced.

## 5. Introducing the layout without breaking the prototype

1. Keep `app/prototype/page.tsx` as a thin entry point. The consultation container, progress panel, patient context and workspace layout now live in `features/consultation/components/`; continue extracting components there as the UI evolves.
2. Implement one application workflow at a time under `server/`, then expose it through a Next.js Route Handler.
3. Preserve `backend/`, its pytest checks and `scripts/prototype.py` while the Python prototype is still used.
4. Adjust the existing `/api/:path*` rewrite in `next.config.ts` when introducing Route Handlers. Make the routing for migrated and remaining prototype endpoints explicit and verify that each request reaches the intended implementation.
5. Replace browser-owned authoritative state with persisted attempts and server-enforced progression as those workflows become available. Treat this as a behaviour change requiring integration checks, not a folder move.
6. Adopt the `content/`, `dataset/` and evaluation boundaries as cases are reviewed and published. The 100 synthetic sample cases do not become approved merely by moving them.
7. Retire the Python API only after the chosen TypeScript workflows have equivalent required behaviour and the prototype path is no longer needed. If the team instead chooses Python as the lasting backend, revise the architecture and this target rather than maintaining two competing application backends.

The consultation UI has been extracted into the feature directory. The remaining tree is a target; this cleanup does not migrate the Python API, implement persistence or create unused modules.

## 6. Configuration and repository hygiene

- Place tool configuration with its responsibility when supported: `tests/playwright.config.ts` configures browser tests, and `backend/pyproject.toml` lists Python test dependencies. The `test:e2e` npm script selects the relocated Playwright config explicitly; direct Playwright test commands must include `--config tests/playwright.config.ts`.
- Keep `next.config.ts`, `tsconfig.json`, generated `next-env.d.ts`, npm manifests, `.gitignore` and environment-file conventions at the root for standard framework, editor and CLI discovery.

- Keep project guides and the product proposal in `docs/`. Keep the repository entry point `README.md` at the root and agent instructions in `agents/AGENTS.md`; keep dataset and example notes alongside their content.

- Keep non-secret variable names and setup notes in `.env.example`; inject real credentials through local or deployment environment configuration.
- Keep database migrations, access policies and required generated database types with the application change that uses them.
- Keep model IDs and generation settings in one server configuration module; record the selected values for each attempt/model run.
- Ignore `.env.local`, virtual environments, dependency directories, build outputs, browser reports and generated model artifacts. Confirm source-data permissions before committing a dataset.
- Introduce `deploy/` configuration when its host/runtime is selected. A vLLM service is a separate inference deployment from the Next.js application, even if both use Docker.
- Keep the existing package manager and lockfile. This layout does not require a monorepo manager, a new state library or an additional application backend framework.

## 7. Related material

- [Product proposal](project_proposal.md)
- [Editable architecture diagram](architecture.excalidraw)
- [Architecture preview](architecture.png)
- [Current prototype](PROTOTYPE.md)
- [Current test commands](TESTING.md)
- [Synthetic case dataset](../dataset/v1/README.md)
- [Colab training demonstration](../examples/colab/veterinary_owner_lora.ipynb)
