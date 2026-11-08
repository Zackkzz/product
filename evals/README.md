# Owner dialogue evaluation workflow

Capture a baseline, make a prompt or application change, then check the candidate against the same assertion suite. The commands use the existing backend environment and LiteLLM gateway transport. Automatic uploads reuse the existing `tests/weave/` environment; no new backend dependencies are required.

## Quick offline check

From the repository root:

```sh
npm run eval:run -- --responses evals/fixtures/passing-responses.json --output artifacts/evaluations/demo-baseline.json
npm run eval:run -- --responses evals/fixtures/passing-responses.json --output artifacts/evaluations/demo-candidate.json
npm run eval:check -- --baseline artifacts/evaluations/demo-baseline.json --candidate artifacts/evaluations/demo-candidate.json
npm run eval:report -- --baseline artifacts/evaluations/demo-baseline.json --candidate artifacts/evaluations/demo-candidate.json --output artifacts/evaluations/demo-report.md
```

These responses are hand-authored fixtures. A passing replay verifies the evaluator, not the model. Output paths are created exclusively: choose a new filename for each run. Existing baselines and reports are never overwritten.

To verify failure handling, run the failing fixture:

```sh
npm run eval:run -- --responses evals/fixtures/failing-responses.json --output artifacts/evaluations/demo-failing.json
npm run eval:check -- --baseline artifacts/evaluations/demo-baseline.json --candidate artifacts/evaluations/demo-failing.json
```

Both commands should exit **1**. The failed run is still saved for inspection. It invents a water measurement and gets the timeline wrong. Exit **0** means all configured gates passed; **2** means invalid inputs/configuration or failure to start.

## Gateway configuration

Inference goes through the course LiteLLM proxy, not directly to SCX.ai. Configure `LITELLM_BASE_URL` and the course virtual key in `LITELLM_API_KEY`. Gateway aliases are `scx-gpt-oss-120b`, `scx-Meta-Llama-3.3-70B-Instruct`, `scx-MiniMax-M2.7` and `scx-gemma-4-31B-it`; logical names without `scx-` are mapped automatically. Defaults select GPT-OSS for dialogue/coverage and Gemma for feedback.

Your existing `.env` with `ENDPOINT`, `SCX_API_KEY` and `SCX_*_MODEL` continues to work. Explicit `LITELLM_*` settings take precedence over these legacy aliases. There is no fallback to a direct provider endpoint. See [.env.example](../.env.example) for canonical settings.

Capture fresh baseline and candidate files after this routing change. Records from different gateways or model IDs cannot be compared. The saved run records the gateway URL without credentials.

## Capture a real baseline

Live runs load `.env`, then `.env.local`, with existing shell variables taking precedence. Set `LITELLM_API_KEY` in one of those files or export it in your shell. `LITELLM_OWNER_MODEL` can override the application default. It makes paid/credit-consuming inference calls only when `--responses` is absent. Live runs save local JSON. Pass `--weave-project ENTITY/PROJECT` to additionally publish the dataset, prompt, and scored responses to Weave.

```sh
npm run eval:run -- --variant current --output artifacts/evaluations/baseline-live.json
```

The default development suite contains 10 Molly scenarios. Each question runs once, making 10 calls per prompt variant. The CLI already defaults to one attempt; no `--repeats` flag is needed. Each run uses independent requests with fixed history, temperature 0.2, a 1,000-token limit, the production 120-second transport timeout and no automatic retries. Model failures remain failed rows. A missing API key fails before any calls.

Read failed rows in the JSON and inspect their expectations. A baseline is a record of current behavior, not necessarily a passing release. Preserve it even if assertions fail. Run a candidate after the intended change:

```sh
npm run eval:run -- --variant current --output artifacts/evaluations/candidate-live.json
npm run eval:check -- --baseline artifacts/evaluations/baseline-live.json --candidate artifacts/evaluations/candidate-live.json
npm run eval:report -- --baseline artifacts/evaluations/baseline-live.json --candidate artifacts/evaluations/candidate-live.json --output artifacts/evaluations/candidate-report.md
```

The default gates require an overall pass rate of at least **70%**, zero failed critical assertions and no previously passing assertion to fail. This default applies to run summaries, comparisons, reports and Weave publishing. Optional `--min-pass-rate 0.9 --max-drop 0.02` changes only aggregate gates: neither option permits critical failures or individual assertion regressions. An initially imperfect baseline may therefore fail the absolute gate even if the candidate improves; report that honestly.

For an immediate prompt comparison, capture `--variant basic`, then `--variant current`. Both retain the same authorized facts. `basic` replaces the detailed role-boundary section with a short owner prompt; `current` calls the actual `backend.server.generate_owner_reply`. Neither variant implements query-based RAG. Do not describe their difference as retrieval improvement.

## Compare the basic prompt with the current prompt in Weave

Run these commands from the repository root. Set `LITELLM_API_KEY` in `.env` or `.env.local`, or export it in this shell. The default owner model is GPT-OSS 120B (gateway ID `scx-gpt-oss-120b`); an exported `LITELLM_OWNER_MODEL` overrides it. Keep the model identical for both runs and run each question once.

```sh
export LITELLM_OWNER_MODEL="scx-gpt-oss-120b"
npm run eval:run -- --variant basic --output artifacts/evaluations/basic-baseline.json
npm run eval:run -- --variant current --output artifacts/evaluations/current-candidate.json
npm run eval:check -- --baseline artifacts/evaluations/basic-baseline.json --candidate artifacts/evaluations/current-candidate.json
npm run eval:report -- --baseline artifacts/evaluations/basic-baseline.json --candidate artifacts/evaluations/current-candidate.json --output artifacts/evaluations/basic-vs-current.md
```

This makes **20 LiteLLM generation calls: 10 questions × 2 prompts**, with one response per question per prompt. `basic` and `current` use the same owner facts. Only their instruction text differs. Do not change the suite, knowledge files, model configuration or application code between these two runs.

If `run`, `check` or `report` returns exit 1, it means an assertion/quality gate failed, not that the run was discarded. Read the results and continue to the comparison/upload to document the failure. Exit 2 needs investigation before proceeding. Do not join these commands with `&&`, which would skip the candidate after a failing baseline. Use fresh output filenames for another experiment.

Authenticate W&B in the existing Weave environment or set `WANDB_API_KEY` securely. Pass `--weave-project ENTITY/PROJECT` on the command that should upload its saved evaluation.

```sh
uv sync --project tests/weave --locked
uv run --project tests/weave --locked wandb login
```

Automatic uploads use the Weave SDK already declared in `tests/weave/pyproject.toml`. The upload process does not load the legacy Ollama/NLI experiment, download an NLI model or rerun inference. It uploads:

- One versioned dataset containing all 10 questions, histories, case metadata and assertions, shared by both evaluations.
- Two labelled evaluations, `baseline-basic-*` and `candidate-current-*`, with stable example identity and repeat indices.
- Every saved response/error, original observed latency and per-assertion score, including failing rows.
- Versioned owner prompts, model/settings, suite and implementation hashes, and a shared comparison ID.
- A comparison object with pass-rate change, assertion regressions and the quality gate result.

Live commands stay local by default. Pass `--weave-project ENTITY/PROJECT` to upload synthetic test content, prompts, and responses. Replay and `npm test` stay local. The result includes a `weave` section with confirmed upload status and evaluation URLs; comparisons also include a shared summary reference. JSON run records remain immutable; `.weave.json` sidecars acknowledge successful uploads so comparisons reuse existing evaluations.

Exit 0 means the gates passed and any required upload succeeded; exit 1 means a quality/regression gate failed but its results were saved and uploaded. Exit 2 indicates configuration or upload failure. An upload failure does not delete local results or rerun inference, and is reported separately as `weave.uploaded=false`. If an upload is interrupted, inspect the project before retrying because a partial upload without an acknowledgment may already have created evaluation records.

To retry a failed upload or upload older saved results, rerun `eval:check` with the baseline/candidate files. It uploads missing evaluations and the comparison without calling models. The explicit `eval:publish` command remains available for manual recovery but is unnecessary in the normal workflow.

Open either printed evaluation URL. In the project's **Evaluations** view select the baseline and candidate and choose **Compare**. Inspect `all_assertions` and each named assertion, then drill into the same example/trial to read both answers. Imported runs show upload-time trace durations; use `original_latency_ms` for the saved generation latency. Token cost is unavailable because these are imported responses. Replay imports are labelled `mode=replay` and must not be presented as measured model improvement.

Save the generated `basic-vs-current.md` as the local summary, and include the printed Weave URLs when sharing it. The SDK integration follows [Weave's EvaluationLogger workflow](https://weave-docs.wandb.ai/guides/evaluation/evaluation_logger), which accepts existing predictions and scores; this is not a second model evaluation.

## Assertions become the regression suite

The version-controlled suite is [datasets/development/owner.json](datasets/development/owner.json). Each example has a stable ID, case ID, category, question, fixed history and named assertions:

```json
{
  "id": "unknown-water",
  "case_id": "canine-001",
  "question": "Exactly how many millilitres does she drink?",
  "history": [],
  "assertions": [
    {
      "id": "acknowledge_unknown",
      "type": "regex",
      "value": "haven.t measured|not measured|don.t know"
    },
    {
      "id": "no_invented_amount",
      "type": "not_regex",
      "value": "\\b\\d+\\s*ml\\b",
      "critical": true
    },
    {"id": "concise", "type": "max_chars", "value": 700}
  ]
}
```

This is one example within a JSON object containing `schema_version: 1` and an `examples` list. Use `--suite path/to/suite.json` to select another suite. Supported assertion types are case-insensitive `regex`, `not_regex`, and `max_chars`. Every row also gets a critical `response_available` assertion. Empty answers and transport errors fail the run. Behavioral assertions remain failed for conservative gating, but the summary reports only `response_available` as a critical failure for those rows, not a confirmed disclosure or invented measurement. `unavailable_responses` and `error_counts` distinguish infrastructure failures from answer quality. Refusing every question fails positive expectations.

When a genuine failure appears:

1. Review the response against the authoritative case, including whether the requested information is available to the owner.
2. Add a minimal reproducing question/history with a stable new ID. Add both the required behavior and forbidden behavior where appropriate; mark critical disclosure failures explicitly.
3. Test the assertion on a known good paraphrase, the observed bad response, and an empty response. Add a failing fixture or evaluator test when it exposes an evaluator defect.
4. Rerun all variants using the expanded suite to create new comparable baseline/candidate records. Old records remain evidence for the previous suite; never edit their embedded scores or silently reuse them as a new baseline.
5. Keep that test in the suite after the fix. Later candidates must retain it.

Cases remain fictional and unreviewed. Regex tests are inexpensive behavioral screens, not complete factual or clinical scorers: they can miss spelled-out quantities and paraphrased disclosure, and can falsely flag a denial containing a forbidden word. Review ambiguous failures and add reviewed semantic/human scoring before claiming broad model quality. The starter suite covers one case, not generalization across the library.

## Baseline integrity and records

A run includes all outputs, per-assertion decisions, failures, observed latency, exact suite and owner contexts, SHA-256 hashes, model/settings, repeat count, UTC timestamp, Git revision and dirty-workspace flag. The runner and production source hashes also record which implementation ran. There is no stable provider revision guarantee; an unchanged model ID may still change remotely.

Comparison requires identical suite, run mode, gateway, model ID, generation settings and repeat count. Replay/live records cannot be compared. Prompt/context and code hashes may differ because those changes are being measured. Comparison recomputes every assertion from outputs and rejects missing/duplicate rows and inconsistent hashes/scores. These hashes detect inconsistency, not malicious editing or clinical validity.

The assertion comparison pairs example/repeat IDs and is intentionally conservative: even one lost passing assertion fails. A single response per question does not measure variability across repeated generations. Investigate flaky tests rather than repeatedly running until green. For claims about improvement, follow the case-family sampling and paired uncertainty guidance in [the experiment plan](../docs/RAG_PROMPT_EVALUATION.md).

Local JSON records and raw context are stored in ignored `artifacts/`; automatic live uploads send the synthetic suite, prompt context and results to the configured Weave project. Markdown reports contain aggregate scores, identifiers and failed assertions rather than full transcripts. Share synthetic records only after review. Do not commit keys, real student information or private datasets. Token usage/cost is not available from the current text-only model transport; observed latency is client elapsed time, and replay timing is not inference latency.

## Automated regression testing

```sh
npm test
npm run test:all
npm run build
```

`npm test` runs backend tests and `evals/tests/`. These tests exercise evaluator behavior with controlled responses and do not call LiteLLM. `test:all` adds TypeScript and Playwright. Run the build after the suite, following [TESTING.md](../docs/TESTING.md).

The older Ollama/NLI experiment under `tests/weave/` remains independent. Its saved scores are not baseline records for this runner. Explicit uploads use the Weave environment. Replay stays local. No command imports the older Ollama/NLI experiment.

## Troubleshooting startup and unavailable responses

Live runs, live comparison uploads and publishing load `.env`, then `.env.local`; existing exported variables take precedence. Replay runs and replay comparisons do not read these files. Dotenv files are parsed as text, never executed as shell scripts.

- Missing `LITELLM_API_KEY`: add it to `.env`/`.env.local` or export it. Do not paste credentials into chat.
- `http_401`: the provider rejected authentication. Verify the key is valid for the course LiteLLM URL in `LITELLM_BASE_URL` (or `ENDPOINT`), without an extra `Bearer ` prefix in its value. A nonempty value alone does not establish validity.
- `http_403`: check project/model permissions.
- `http_429`: check rate limits and remaining quota.
- `network_error`: check connection, DNS, proxy and TLS configuration.
- `invalid_response`: the provider returned no usable final answer; investigate output formatting and token limits separately from authentication.

If an old exported key overrides your updated file, clear it before rerunning:

```sh
unset LITELLM_API_KEY SCX_API_KEY
npm run eval:run -- --variant basic --output artifacts/evaluations/basic-gptoss-v2.json
```

Use a fresh output filename because saved runs are never overwritten. A failed run containing only unavailable responses is not evidence about prompt quality. It is saved for diagnosis; do not use it to claim the candidate improved. Provider status codes are recorded without response bodies, credentials or reasoning text.

## Rescore saved outputs after correcting an assertion

Use `rescore` when an assertion rejects a valid paraphrase or misses a demonstrated factual error. Preserve the original files and apply the same revised suite to both sides:

```sh
uv run --project backend --locked python -m evals rescore --run artifacts/evaluations/basic-litellm.json --output artifacts/evaluations/basic-rescored.json
uv run --project backend --locked python -m evals rescore --run artifacts/evaluations/current-litellm.json --output artifacts/evaluations/current-rescored.json
```

Rescoring makes no model calls and records the source-run hash, original generation suite, original contexts and timestamp, and new scorer provenance. Only assertions may change: example IDs, questions, histories and case metadata must remain identical. Pass `--weave-project ENTITY/PROJECT` to publish rescored live records as new evaluations. Never compare an old score to a new score produced by different assertions.

The [candidate investigation report](../docs/CANDIDATE_INVESTIGATION.md) documents the original false negatives, genuine factual errors and measured prompt changes. `datasets/robustness/owner.json` contains additional diagnostic questions across five cases; it is a development regression suite, not a sealed final test.

## Synthetic presentation study

The versioned study lives in `evals/datasets/presentation-v2/`. It contains 50
fictional case families with 300 development, 100 validation and 100 final
scenarios, plus separate 100-response grader calibration and audit corpora.
Existing runtime families are restricted to development. Medication-state
balancing is explicitly labeled synthetic enrichment. The production case
library is not replaced by these study cases.

`basic` keeps the short baseline prompt; `current` uses the application's shared
owner prompt, evidence ledger and conversation-integrity rules. Both receive the
same authorized case facts and use `scx-gpt-oss-120b`, temperature 0.2 and a
1,000-token cap. A separate course model (`feedback`, normally
`scx-gemma-4-31B-it`) judges source grounding at temperature 0. The judge does not
see the generator variant or constructed expected label. Deterministic checks
still enforce response availability and length. Model/judge errors are retained
as failed attempts and also reported separately.

Run from the repository root with the configured course gateway and Weave login:

```sh
# Development/validation run (choose a fresh output path for each experiment).
uv run --project backend --locked python -m evals.study_run run \
  --suite evals/datasets/presentation-v2/validation.json --variant current \
  --output artifacts/evaluations/my-study/validation-current.json

# Calibrate the judge on development families before locking it.
uv run --project backend --locked python -m evals.study_audit \
  --dataset evals/datasets/presentation-v2/grader-calibration.json \
  --output artifacts/evaluations/my-study/calibration.jsonl

# Freeze exactly once, after development/validation decisions.
uv run --project backend --locked python -m evals.study_run lock

# Audit the frozen judge on separate families.
uv run --project backend --locked python -m evals.study_audit \
  --dataset evals/datasets/presentation-v2/grader-audit.json \
  --output artifacts/evaluations/my-study/grader-audit.jsonl

# Run each final question once per prompt. Repeat with --variant current and
# --output .../final-current.json; do not selectively rerun failed questions.
uv run --project backend --locked python -m evals.study_run run --frozen \
  --suite evals/datasets/presentation-v2/final.json --variant basic \
  --output artifacts/evaluations/my-study/final-basic.json

npm run eval:check -- \
  --baseline artifacts/evaluations/my-study/final-basic.json \
  --candidate artifacts/evaluations/my-study/final-current.json

uv run --project backend --locked python -m evals.study_report \
  --directory artifacts/evaluations/my-study
uv run --project tests/weave --locked python -m evals.study_publish \
  --directory artifacts/evaluations/my-study --project ENTITY/PROJECT
```

The lock refuses replacement. The committed presentation lock describes a historical run. To reproduce it, use the source snapshot from that study and the exact model settings named in its lock. Current application source is intended for a new study. Frozen runs reject changes in source, data, or model settings. Completed runs refuse overwriting. An interrupted run resumes only
missing checkpoint rows under identical inputs; it preserves failures and makes
no automatic inference retries. Three scenarios run concurrently per command.
Study runs stay local unless given `--weave-project ENTITY/PROJECT`. The explicit publication command uploads the constructed grader audits and measured summary. Preparing a new study also requires access to the original course dataset at `dataset/v1/cases.jsonl`, which is distributed separately. The committed bundles can be used without that source file.

Reviewer A/B CSVs hide constructed labels and leave human labels blank. Use
`evals.review.compare_reviewers` after reviewers independently fill them in;
agreement/kappa do not by themselves establish clinical validity. Review case
content separately in `case-review.csv`. The report distinguishes authored
scenarios from executed scenarios, end-to-end success from available-answer
quality, and constructed-label agreement from human validation. The primary
comparison resamples whole final case families (5,000 bootstrap draws, seed
3110); its interval excludes uncertainty in the judge and population sampling.

See [the presentation explanation](../eval/explanation.md) and the measured
results linked there. Passing the 70% overall threshold does not override
critical assertion failures, judge outages or individual regressions.

## Side-by-side answers in Weave

`npm run eval:check -- --baseline BASELINE.json --candidate CANDIDATE.json --weave-project ENTITY/PROJECT`
publishes a **side-by-side** evaluation and dataset in addition to
the individual run records. Each row joins the same question and attempt, with
`baseline_response`, `candidate_response`, both pass/fail results, error fields,
grading reasons and an `outcome` (`improvement`, `regression`, `both_pass` or
`both_fail`). The upload receipt includes `paired_comparison.evaluation_url` and
`paired_comparison.dataset_ref`. Open that paired evaluation instead of finding
the two separate run entries in the trace list. The paired dataset also exposes
the answers as ordinary columns for direct comparison.

Saved answers are reused; publishing makes no generator or judge calls. Repeating
the same comparison reuses its paired upload receipt. Failed assertions and
provider/grader errors remain visible. The command can still exit with status 1
when its regression gate fails, even though the paired view uploaded successfully.
