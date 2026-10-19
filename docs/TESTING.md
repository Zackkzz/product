# Testing

Run all commands from the repository root. Use Node.js 20.9 or newer, Python 3.9+,
and `uv`. Install the JavaScript dependencies with `npm install` and sync the
backend's Python environment:

```sh
uv sync --project backend --locked
```

The prototype Python API itself uses only the standard library.

- `npm test` runs the pytest backend and Colab data checks.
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

Playwright browser tests live in `tests/e2e/`, configured by
`tests/playwright.config.ts`. The existing test exercises the fictional case from selection through debrief
and retry. It runs the Python service in scripted mode on ports 8001 and 3001,
so Ollama is not needed for this check. It also checks that the owner
acknowledges unknown information and does not reveal the intended diagnosis
during the interview. Live `qwen3.5:9b` behaviour needs separate,
educator-reviewed evaluation cases as described in [the product proposal](project_proposal.md).

Pytest checks the backend's owner replies, debrief scoring, initial case
disclosure, request validation, and investigation result selection.
