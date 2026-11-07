# Testing

Run all commands from the repository root. Use Node.js 20.9 or newer, Python 3.9+,
and `uv`. Install the JavaScript dependencies with `npm install` and sync the
backend's Python environment:

```sh
uv sync --project backend --locked
```

The prototype Python API itself uses only the standard library.

For manual development, `npm run product` starts local voice, the Python API and
Next.js together. `npm run frontend` starts only Next.js and requires a separate
API process for requests under `/api/*`.

- `npm test` runs the pytest backend, Colab data checks and offline evaluation-runner regression tests.
- `npm run typecheck` checks TypeScript without emitting application code.
- `npx playwright install chromium` installs the browser needed for end-to-end tests.
- `npm run test:e2e` starts both the Next.js frontend and Python API, then runs the Chromium test.
- `npm run test:all` runs TypeScript checks, pytest and Playwright sequentially.
- `npm run build` verifies the production Next.js build after the test suite.

The npm scripts use `uv run --project backend --locked`, so they select the
backend's environment without activating it. Run the complete checks after
structural changes and the affected automated tests after each implementation
change. Fix failures caused by the change before reporting it complete. Do not
run the build and Playwright concurrently: both use `.next/` output.

Pytest checks the training data that currently exists: JSONL records have the
prompt/completion format expected by the Colab trainer, and the standalone file
matches the copy embedded in the notebook. These are data integrity checks, not
evidence that model responses are clinically correct.

Playwright browser tests live in `tests/e2e/`, configured by `tests/playwright.config.ts`. They run the Python service and Next.js on ports 8001 and 3001, with a separate `.next-e2e` output directory so an existing development server can stay running. Model-dependent owner/debrief endpoints are intercepted with test-only fixtures; case loading, examination and investigation requests still use Python. Tests cover completion, retry, 20-case selection, case isolation, returning home from all five stages, error/retry UI and ignoring stale model responses. No scripted runtime mode is used.

Pytest verifies all 20 case files, public disclosure boundaries, case-specific prompts and findings, LLM-only routing (including adversarial questions), retryable model errors and evidence validation. TypeScript excludes local Python/model dependency trees from application checks.

These tests do not establish that a live model follows the prompts or that clinical content is correct. Run behavioural evaluations against the configured models behind the course LiteLLM gateway for owner grounding, unknowns, role-pressure attempts and cross-case leakage before teaching use; cases require educator review.

## Measuring prompt and retrieval changes

Follow [Evaluating RAG and prompt engineering](RAG_PROMPT_EVALUATION.md) for controlled comparisons, case-family splits, factual and disclosure scoring, Weave run records and the final report template. The guide distinguishes the current full-case memory approach from query-based retrieval. These live model experiments are separate from the application test suite.

## Evaluation commands

See [the implemented evaluation workflow](../evals/README.md) for baseline capture, saved-response replay, named assertions, regression gates and Markdown reports. `npm run eval:run`, `npm run eval:check` and `npm run eval:report` expose the CLI. Live run/check/report commands automatically publish to `zackzengg-unsw/vetsim-prompt-evals` through the existing `tests/weave/` environment. Use `--no-weave` for local-only live checks. Offline replay and evaluator tests do not upload. The manual `eval:publish` command remains available for recovery. The default suite is ten fictional Molly development scenarios; live runs use LiteLLM, while replay and `npm test` do not.

## Synthetic presentation study

The family-separated live study, constructed grader calibration/audit and blinded
human-review packets are documented in [the measured study report](../eval/presentation-results.md)
and [the study commands](../evals/README.md#synthetic-presentation-study). Source/data/model
hashes are frozen before final inference. Each of 100 final questions is answered
once per prompt, with a separate semantic judge call for each available answer.
Neither the application suite nor agreement with constructed labels establishes
clinical validity. Human and educator review remain pending.

Local speech uses Kokoro-82M through MLX on Apple Silicon. Run `npm run voice:setup` after upgrading from Qwen3-TTS. Delivery tests verify that the four profiles are validated, bound to accepted reply text, and mapped to server-owned pace settings with a fixed voice. Adapter tests cover joining multiple speech segments. Live listening checks and hardware measurements are separate from mocked application tests.
