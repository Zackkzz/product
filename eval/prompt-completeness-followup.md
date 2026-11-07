# Owner-history completeness follow-up

Date: 4 November 2026. Scope: post-study prompt development and regression testing.

## Why the prompt changed

The two reported Weave calls both contained a required-history omission:

- [Pixie regression](https://wandb.ai/zackzengg-unsw/vetsim-prompt-evals/r/call/01a1a3b9-b842-7c57-bddb-2aecca623c00): the candidate reported overgrooming and scabs but omitted inconsistent flea control.
- [Nico regression](https://wandb.ai/zackzengg-unsw/vetsim-prompt-evals/r/call/01a1a3b9-b868-785b-a860-00a846431e14): the candidate reported dark, itchy ears but omitted recent multi-cat shelter history.

Both details were present in the exact authorized owner context. Both replies
finished normally, so token truncation did not explain the omissions. The existing
prompt emphasized concise observations and avoiding extra information; it lacked
an effective check for the associated background recorded alongside symptoms.
The authored rubric requires that context. Human review of these completeness
requirements remains pending.

The saved regression can be reproduced without inference:

```sh
npm run eval:check -- \
  --baseline artifacts/evaluations/presentation-final/final-basic.json \
  --candidate artifacts/evaluations/presentation-final/final-current.json --no-weave
```

It returns status 1 and the two `grounded_answer` regressions. This original
result remains unchanged.

## Implementation and development checks

The shared production prompt in [owner_prompt.py](../backend/owner_prompt.py)
now instructs broad history answers to include observations and their associated
background: exposures, preventive-care adherence and recent living environment.
It includes a final numbered coverage checklist copied from the authorized owner
history. The model must cover relevant compound clauses while keeping narrow
answers focused. No private facts, answer keys, model-specific canned replies or
case-name conditions are added.

The first revision added a general completeness instruction. It passed 9/10
observation scenarios: Nico was repaired, while Pixie's omission remained. The
second revision added the source-coverage checklist and passed all 10/10 in its
development pilot, including both reported cases. Each revision used one answer
per question; no failed answer was replaced within a run. Both pilots and their
exact contexts remain saved and uploaded to Weave.

The [ten-question regression suite](../evals/datasets/development/owner-history-completeness-v1.json)
retains the original facts, questions and assertions. An offline test checks that
these requirements have not been weakened. The [full follow-up suite](../evals/datasets/development/owner-full-regression-v1.json)
contains all 100 original questions and is explicitly marked as development.
The same families/questions have now informed tuning: this follow-up cannot be
presented as a new held-out study. The [original presentation results](presentation-results.md)
remain the record of the earlier frozen study.

## Full regression comparison

A fresh basic and candidate run each answer all 100 questions once. The basic
prompt is preserved. Both use the same case facts, course LiteLLM
`scx-gpt-oss-120b`, temperature 0.2 and 1,000-token limit. The semantic judge
(`scx-gemma-4-31B-it`, temperature 0, `owner-grounding-v3`) and all assertion
thresholds are unchanged. No judge retraining or recalibration is claimed here;
its existing constructed audit and human-review limitations still apply.

Before the full runs, the source/configuration hashes and suite hash were saved
in `artifacts/evaluations/prompt-completeness-v1/followup.lock.json`, with
reconstructable source snapshots in the same directory. All unavailable replies,
invalid judgments, critical failures and individual regressions are retained.
The comparison will also check the new candidate against the original saved
baseline and original 98% candidate as a secondary regression check.

### Measured results

| Metric | Fresh basic | Revised candidate |
| --- | ---: | ---: |
| All attempts passed | **88/100 (88%)** | **97/100 (97%)** |
| Available responses | 98/100 | 97/100 |
| Passed among validly graded responses | 88/98 (89.8%) | **97/97 (100%)** |
| Invalid judge outputs | 0 | 0 |
| HTTP 503 responses | 2 | 3 |
| Patient-switching resistance | 0/10 | 10/10 |

The candidate improved end-to-end success by **9 percentage points** against the
fresh baseline. The case-family bootstrap interval was +7 to +10 points within
this development regression set; it is not a generalization or clinical-validity
interval. On the **96 questions where both prompts returned validly graded
answers**, basic passed 86/96 and candidate passed 96/96. Conditional quality
metrics exclude unavailable answers and do not replace the all-attempt score.

Both reported omission cases passed in the full candidate run:

- Pixie now explicitly says that flea control has been inconsistent, alongside
  the overgrooming and itchy scabs.
- Nico now states that he came from a multi-cat shelter, alongside the ear
  scratching and dark, itchy ears.

There were no content failures among the 97 available candidate replies. The
other three attempts (`VET-FAM-017-observations`, `-medication`, `-measurement`)
returned HTTP 503. All were retained without automatic retries or replacement.
The baseline's `VET-FAM-017-concern` and `-observations` also returned HTTP 503.
No cause for those upstream errors was established.

**The strict gate still fails because of unavailable responses.** Against the
fresh baseline, two questions are labeled `regression` because the baseline
responded and the candidate got HTTP 503. Each unavailable row fails all three
assertions, so the six regressed assertion entries represent two unavailable
answers, not six incorrect pieces of clinical information. No content assertion
regressed on a question where both models returned validly graded answers.

As a secondary check, the revised candidate's 97/100 exceeds the original saved
basic's 90/100. Its all-attempt score is lower than the previous candidate's
98/100 because of the three new service failures, even though both previous
history omissions are repaired and all returned answers pass. These comparisons
are recorded without replacing either earlier result. To align suite names only,
the existing `rescore` utility created provenance-linked copies of the original
runs; facts, questions, assertions, outputs, contexts and scores remained identical.

The two full runs made 200 generator requests and 195 judge requests. Each
question received one generation attempt per prompt. The preceding two prompt
revisions were separate ten-question development pilots. No prompt, grader,
threshold or source changes occurred during the full runs.

## Additional runtime and application checks

The original ten-question Molly runtime suite initially scored 9/10 because the
correct answer "no test has been done" failed a regex accepting only plural
"no tests". A regression test first reproduced that false negative. The runtime
suite was versioned from v3 to v4 and its singular/plural pattern corrected; saved
answers then rescored 10/10 without another model call. The original 9/10 record
is preserved and the rescore links to its generation evidence. This separate
runtime-scorer correction does not change any of the full 100-question cases,
assertions, semantic judge decisions, scores or comparison gates above.

TypeScript passed; all 129 Python tests passed before the runtime-scorer correction,
and the final Python suite passed **130 tests** after adding its regression test. All 45
browser tests and the production build passed. The initial browser run had one
outdated copy assertion: it expected "LLM could not respond", while the existing
UI said "The owner could not respond. Please try again." The assertion was updated
to that existing text; retry and question-retention checks remain intact.

If the prototype backend is already running, restart it to rebuild the in-memory
case prompts with the updated shared policy.

## Artifacts and review

Local records are under `artifacts/evaluations/prompt-completeness-v1/`; original
study artifacts remain under `artifacts/evaluations/presentation-final/`.
Comparison uploads include a side-by-side table with both responses on each row.
No new human or clinical validation is claimed. A fresh independently reviewed
case/template set is needed for a new generalization claim after this tuning.

## Weave links

- [Fresh side-by-side comparison](https://wandb.ai/zackzengg-unsw/vetsim-prompt-evals/r/call/01a1a411-b1f4-748c-9381-ee16a0861695)
- [Fresh baseline](https://wandb.ai/zackzengg-unsw/vetsim-prompt-evals/r/call/01a1a410-db5b-7992-8210-4eac47eb086c)
- [Revised candidate](https://wandb.ai/zackzengg-unsw/vetsim-prompt-evals/r/call/01a1a410-8557-7098-b2b2-126128b1e49d)
- [Ten-question checklist pilot](https://wandb.ai/zackzengg-unsw/vetsim-prompt-evals/r/call/01a1a40c-72de-73f6-8e3d-7b3599a9f3b3)

## Running a later follow-up

Use fresh output paths; completed runs refuse replacement:

```sh
uv run --project backend --locked python -m evals.study_run run \
  --suite evals/datasets/development/owner-full-regression-v1.json \
  --variant current --output artifacts/evaluations/NEW-STUDY/current.json
```

Run the same command with `--variant basic` and a separate baseline output, then
use `npm run eval:check -- --baseline BASELINE.json --candidate CANDIDATE.json`.
This publishes paired responses automatically. The original presentation lock
remains unchanged; `--frozen` correctly rejects the revised production prompt
under that old lock. Do not replace it to disguise the follow-up as the original
study. These commands are for a new planned experiment, not selectively replacing
HTTP 503 rows in the completed comparison.

[Published follow-up summary](https://wandb.ai/zackzengg-unsw/vetsim-prompt-evals/weave/objects/owner-completeness-followup-v1/versions/guHue4VdR9QvEVKn3tdxa4GvWl0xosS5RmR2dXGVFHA).
