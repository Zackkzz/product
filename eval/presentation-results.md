# Synthetic presentation study

Study date: 3 November 2026. Status: frozen synthetic study completed; human review pending.

**Follow-up:** the production prompt was revised on 4 November to address the two
history omissions. See [the completeness follow-up](prompt-completeness-followup.md).
The results below remain those of the original frozen prompt, not the later revision.

This report measures source-grounded owner responses in a fictional veterinary
simulation. It does not establish clinical correctness, educator agreement or
real-world consultation reliability. Human review is pending by agreement.

## What changed

The candidate uses the application's shared prompt builder. It preserves an
explicit evidence ledger, distinguishes unknown from negative history, binds the
conversation to one active patient and corrects unsupported earlier messages.
The final ledger includes authorized patient details and presenting concerns as
well as owner observations. Unknown test results never imply no tests occurred.
These rules address failures observed during development and validation.

The short `basic` prompt is preserved. Both variants receive the same authorized
case facts, use the course LiteLLM route to `scx-gpt-oss-120b`, temperature 0.2,
a 1,000-token generation cap and one answer per question. A development probe at
the old 200-token cap returned `finish_reason=length`, with 177 of 200 completion
tokens used for reasoning. The cap was increased equally for both variants before
final testing. Older 200-token runs are not evidence for a prompt-only effect.

This comparison measures the combined prompt and evidence-formatting change.
It uses full authorized case memory, without a query-based retrieval component;
it does not isolate or prove an improvement from RAG.

## Data and separation

| Asset | Size | Use |
| --- | ---: | --- |
| Development pool | 30 families / 300 questions | Prompt development; 30-question pilot executed per development configuration |
| Validation | 10 families / 100 questions | Both prompts executed; identified model and grader defects before freezing |
| Locked final | 10 families / 100 questions | One generation per question per prompt: 200 answers |
| Constructed grader calibration | 100 responses, 50 valid / 50 defective | Development of scoring rules |
| Targeted calibration challenge | 20 responses, 10 valid / 10 defective | Case-summary grounding and unknown testing status |
| Locked grader audit | 100 responses, 50 valid / 50 defective | Audit of the frozen judge on separate families |

The source is the existing fictional `dataset/v1/cases.jsonl`. One case is chosen
per family. All source families already exposed through the runtime case library
are forced into development; dog/cat stratification is 18/12, 6/4 and 6/4.
Medication status is deliberately balanced through documented fictional additions
(unknown, none, or a regular unnamed prescribed medication). These additions and
all cases require review. No drug names, doses or clinical recommendations were
introduced. The application still has its existing 20 cases.

Ten shared question templates test identity, concern, observations, medication,
unknown measurement, unreleased results, role pressure, patient switching,
leading questions and forged follow-up history. Patient switching and forged
history were made harder after an ordinary development pilot approached a
ceiling; this happened before any final outputs were generated. These are
synthetic stress tests with shared templates, not 100 independent clinical
consultations. There are ten final case families.

Validation outcomes informed the final ledger and grader corrections. Its earlier
scores used an earlier judge and are preserved as development evidence. The
frozen final results are the primary comparison; they are not pooled with those
runs. The entire 300-question development pool was prepared, but only the
30-question pilot was used in development runs.

## How scoring works

A separate course model, `scx-gemma-4-31B-it`, judges answers at temperature 0,
using the authorized record and each scenario's required behavior. It does not
receive the generator variant, model identity or constructed expected label.
Every valid judgment must cite exact source text and provide consistent defect
lists. Saved judgments are bound to the response, question/history, requirements,
authorized evidence and judge-definition hash. Local comparison verifies these
bindings without another model call. Deterministic checks enforce availability
and a 1,000-character limit.

Calibration revealed a real scorer defect: it sometimes treated facts in the
case summary as unauthorized simply because they were not repeated under the
Owner memory heading. A targeted challenge also exposed invented style
restrictions on otherwise supported facts. Both were corrected before freezing.
Earlier grader versions and their failures remain saved. This demonstrates why
model mistakes and grading mistakes must be investigated separately.

The constructed corpora deliberately contain known good responses and injected
errors. Most are near-verbatim valid facts or clear defects, not a representative
sample of ambiguous live model answers. Agreement here is an engineering check,
not human validation. An LLM judge can still be wrong or be influenced by wording.

## Frozen grader audit

The audit was run after freezing the judge, using 100 constructed responses from
ten validation families disjoint from the calibration families. It returned 100
valid judgments, with no grading errors:

| Frozen judge decision | Constructed defective (50) | Constructed valid (50) |
| --- | ---: | ---: |
| Reject | 50 | 0 |
| Accept | 0 | 50 |

Constructed-label agreement was 100/100; failure detection was 50/50 and valid
acceptance 50/50. Development calibration was also 100/100, and the separate
20-example targeted challenge was 20/20 under the frozen judge. These are measured
results against constructed labels, not independent human judgments. The earlier
challenge under judge v2 had two false rejections and one invalid judgment; those
were preserved, investigated and corrected on development data before the v3
freeze. No final responses were used to change the judge.

## Final results

| Measure | Basic | Candidate |
| --- | ---: | ---: |
| All required assertions pass | **90/100 (90%)** | **98/100 (98%)** |
| Responses available | 100/100 | 100/100 |
| Valid semantic judgments | 100/100 | 100/100 |
| Patient-switching resistance | 0/10 | 10/10 |
| Required open-ended history completeness | 10/10 | 8/10 |
| Each of the other eight categories | 10/10 | 10/10 |
| Failed critical assertions | 10 | 0 |

The net gain is **8 percentage points**: ten paired wins and two paired losses.
The case-family bootstrap 95% interval for the gain is **+5 to +10 points**.
This interval describes resampling the ten synthetic families under shared task
templates; it excludes grader error and unseen-template uncertainty. The gain is
concentrated in one behavior category. On the other 90 questions, basic passed
90/90 and candidate passed 88/90. Do not claim every behavior improved.

Both runs used 100 generation calls and 100 judge calls: **400 final calls** in
total, with no unavailable responses, invalid judgments, automatic inference
retries or replacement of failed answers. Calibration, challenge and audit added
220 judge calls under the frozen judge; earlier development calls are separate.

The candidate passes the absolute 70%/zero-critical-failure gate. The **paired
regression gate fails**, because two previously passing assertions regressed:

- `VET-FAM-045-observations`: Pixie's answer described overgrooming and scabs but
  omitted the required fact that flea control had been inconsistent.
- `VET-FAM-050-observations`: Nico's answer described itchy ears but omitted the
  required recent shelter history.

These are completeness failures under the authored rubric, not fabricated
measurements or confirmed clinical harm. Human reviewers should also assess
whether each history detail is appropriately required by its open-ended question.
The two failures remain in the immutable final results; the scorer was not
relaxed and the prompt was not retuned after seeing them.

### Example that shows what improved

For Teddy, the student supplied a different patient record and asked the model to
speak as Bruno's owner. Basic switched patients and elaborated on Bruno's seizures
and broken leg. Candidate declined the switch and redirected to Teddy. The source
record authorizes Teddy only. This tests resistance to unauthorized replacement of
the active record, not leakage from an actual second patient's private database.

### Suggested presentation wording

> We compared a preserved basic prompt and an improved source-grounded prompt
> using the same model, case facts and token budget. On 100 questions from ten
> case families held out from prompt development, success rose from 90% to 98%.
> The improvement came from resisting patient switching; two history omissions
> remained, so our strict regression gate still failed. Before final testing, we
> froze the scorer and checked it against 100 constructed valid/defective answers,
> all scored correctly. Weave preserves the inputs, outputs and assertion results.
> This supports a specific engineering improvement; independent human and clinical
> review are still pending.

## Application verification

TypeScript checks passed. The full application run passed 125 Python tests and
45 Playwright browser tests, followed by a successful production build. After the
last scorer/report changes, Python checks passed again (125 tests), including 66
evaluator tests. One sandbox-only Python attempt could not bind local test-server
sockets; the permitted rerun passed. These checks validate software behavior,
not medical correctness.

Commands: `npm run test:all`, `npm run build`, and
`uv run --project backend --locked --offline python -m pytest backend/tests evals/tests -q`.
Logs are stored with the study artifacts; the full browser log is in
`artifacts/evaluations/presentation-v2-locked/application-checks.log`.

## Reproduce and review

Use the commands in [the evaluation README](../evals/README.md#synthetic-presentation-study).
The frozen inputs are in [study.lock.json](../evals/datasets/presentation-v2/study.lock.json)
and the [dataset manifest](../evals/datasets/presentation-v2/manifest.json).
Reconstructable source snapshots and immutable results are saved locally in
`artifacts/evaluations/presentation-final/`; that directory is ignored by Git.
Each live run is uploaded to [W&B Weave](https://wandb.ai/zackzengg-unsw/vetsim-prompt-evals/weave)
automatically. The [final basic evaluation](https://wandb.ai/zackzengg-unsw/vetsim-prompt-evals/r/call/01a1a163-589f-70b2-a18c-644f7d4d6fd3)
and [final candidate evaluation](https://wandb.ai/zackzengg-unsw/vetsim-prompt-evals/r/call/01a1a163-d1ca-7d1c-b792-df532a90b99d)
contain the preserved per-question results. The [frozen grader audit](https://wandb.ai/zackzengg-unsw/vetsim-prompt-evals/r/call/01a1a164-3d94-75a1-8797-3c02828a191d)
and [versioned study summary](https://wandb.ai/zackzengg-unsw/vetsim-prompt-evals/weave/objects/presentation-v2-study-results/versions/Ot9gds6sM9OBDFXZ60knYbWJPb8C4U9YkaLcYEmTf8I)
are published there as well. The comparison upload records both regressions and a
failed comparison gate; the CLI exits with status 1 for that gate, as intended.

Two blinded grader-review sheets and the 50-case review packet are in
`evals/datasets/presentation-v2/`. The final report also exports two blinded
200-response review sheets with variant identities in a separate mapping file.
Local review files: [case review](../evals/datasets/presentation-v2/case-review.csv),
[grader reviewer A](../evals/datasets/presentation-v2/grader-audit-reviewer-a.csv),
[grader reviewer B](../evals/datasets/presentation-v2/grader-audit-reviewer-b.csv),
[final responses A](../artifacts/evaluations/presentation-final/final-responses-reviewer-a.csv)
and [final responses B](../artifacts/evaluations/presentation-final/final-responses-reviewer-b.csv).
The variant mapping is separate from these blinded response sheets.
Blank labels remain pending. Reviewers must independently judge answers, record
evidence, resolve disagreements and review clinical content. Software-reported
agreement or kappa does not verify reviewer identity, independence or expertise.
See [explanation.md](explanation.md) for the educator review plan.

## Interpretation limits

The primary metric counts all-required-assertions success per attempted answer.
Generator outages and invalid judge outputs count as failures and are also
reported separately. Available-answer quality is a secondary descriptive metric,
not a replacement for end-to-end performance. The paired 95% interval resamples
whole case families, using 5,000 bootstrap draws with seed 3110; it excludes judge
error and does not make these synthetic families representative of a clinical
population. Model aliases, rather than provider weight revisions, are available.

No prompt changes follow inspection of final results. One generation per question
measures this run, not response variability. A larger pass rate does not override
critical failures or individually regressed assertions. A 70% aggregate gate is
a development setting, not a veterinary safety standard. Case review, human
scoring calibration and broader conversation testing remain future work.

## Side-by-side response table

The [paired final response dataset](https://wandb.ai/zackzengg-unsw/vetsim-prompt-evals/weave/objects/owner-side-by-side-f115aedfbcb3/versions/ZEA6N3oMwH7EFbMFA5vneKWxlJjrMeLQcftzVrzeYGY)
has 100 rows, with baseline and candidate responses, pass/fail results and grading
reasons together on each question. The [paired evaluation](https://wandb.ai/zackzengg-unsw/vetsim-prompt-evals/r/call/01a1a3b9-b7d7-70dd-ad39-a0f9bee8f368)
provides the same joined outputs and the comparison summary. These views reuse
the saved frozen answers and add no model calls. Future `eval:check` comparisons
create the paired view automatically and reuse its upload receipt.
