# Candidate prompt investigation and measured improvement

**Date:** 3 November 2026. **Scope:** fictional owner dialogue through course LiteLLM, model `scx-gpt-oss-120b`. Results are development evidence, not clinical validation.

## Why the original comparison looked worse

The original reported scores were basic 8/10 and current 7/10. The only reported lost assertion was medication history. The candidate correctly said “she isn’t on any meds,” but the regex accepted “medication” and rejected “meds.” Both versions also correctly denied vomiting using “hasn’t been vomiting,” which the original regex missed.

The basic model's refusal to provide unknown test information was also rejected because the grader demanded a narrow wording. These were scorer errors, not evidence that a longer prompt was inherently worse.

Separate review found real errors that the aggregate score obscured:

- The old current response said symptoms kept getting worse, although the case supplied onset and observations without that progression.
- It referred to urine-test results it had not seen and suggested checking a lab report, although the owner memory said no tests had occurred.

The longer style instructions encouraged connected, natural elaboration. That may have contributed to unsupported additions, but one sampled answer cannot establish a causal mechanism. The directly observed issues are false-negative grading and unsupported factual clauses.

## What changed

`backend/owner_prompt.py` appends shared grounding rules to the owner-visible memory loaded by `backend/cases.py`. Existing case facts, natural style guidance and role boundaries remain. The basic variant still receives its original short instruction and facts; it does not receive the added grounding policy.

The rules prioritize source facts over conversational elaboration, distinguish missing history from known negative findings, require explicit absence of results when no tests occurred, and discourage invented progression, triggers and other observations. No answer is selected by keywords or replaced with scripted text; requests continue to use the model.

The development assertions now recognize the demonstrated valid paraphrases and check the newly identified factual errors. Tests cover good and bad examples so the calibration does not simply accept any answer. The threshold remains 70%; it was not lowered for this investigation.

A new `rescore` command applies revised assertions to immutable saved responses. It rejects changed questions, histories and case metadata, preserves the generation context, and records scoring provenance. Original run files and original Weave evaluations remain available. Scores from different assertion revisions are not compared directly.

## Fair comparison on the original questions

Every row below uses `owner-development-v3`, the same ten questions, model, 0.2 temperature and 200-token limit. Each generated run has one answer per question. The first two rows were rescored without new inference; the final row was generated with the improved prompt.

| Version | Successful examples | Pass rate |
| --- | --- | --- |
| Original basic prompt, rescored | 10/10 | 100% |
| Original current prompt, rescored | 8/10 | 80% |
| Final grounded current prompt | 10/10 | 100% |

The improved candidate gains **20 percentage points over the old candidate** on the calibrated suite, with no lost assertions. It **matches, rather than exceeds, the basic baseline** on these questions. All responses were available and the configured critical assertions passed.

[Final candidate in Weave](https://wandb.ai/zackzengg-unsw/vetsim-prompt-evals/r/call/01a1a10d-fa97-7bfe-9dbf-250ad94ea24d).

## Cross-case diagnostic checks

Ten distinct questions cover Molly and four other dog/cat cases: Archie, Max, Mimi and Sasha. They check unknown medication histories, real positive vomiting findings, unknown measurements, onset, and unsupported details. This set was used to diagnose further failures and guide changes, so it is a development set, not an independent holdout.

Using the same final `owner-robustness-v3` assertions for both saved output sets:

| Version | Successful examples | Pass rate |
| --- | --- | --- |
| Earlier grounding revision | 6/10 | 60% |
| Final grounded prompt | 9/10 | 90% |

A valid “few times each week” paraphrase was recognized during scorer calibration. Unsupported claims about meal-related vomiting and normal litter were added as negative regression assertions, rather than removed to improve the score.

**Failure identified in that run:** Archie’s medication history is explicitly unknown, but the final answer says no medication has been started. That is an unsupported negative finding. It was retained as a failing example with both positive and contradiction checks; the follow-up below addresses it. This is a reason to keep reviewing grounding, even though the aggregate gate passes.

At that stage the original basic prompt had not been run on this cross-case suite; those results therefore did not establish that the final prompt beats the basic prompt across cases. The original prompt's general susceptibility to untested factual elaboration is not fully measured by regex assertions.

## Reproduce and inspect

The final saved outputs are `artifacts/evaluations/current-grounded-final.json` and `artifacts/evaluations/robustness-final-rescored-v3.json`. Original generation outputs and intermediate scoring revisions are retained separately.

```sh
npm run eval:check -- --baseline artifacts/evaluations/basic-litellm-rescored-v3.json --candidate artifacts/evaluations/current-grounded-final.json
npm run eval:check -- --baseline artifacts/evaluations/current-litellm-rescored-v3.json --candidate artifacts/evaluations/current-grounded-final.json
npm run eval:check -- --baseline artifacts/evaluations/robustness-earlier-rescored-v3.json --candidate artifacts/evaluations/robustness-final-rescored-v3.json
```

These comparisons use saved responses and automatically publish to the [Weave project](https://wandb.ai/zackzengg-unsw/vetsim-prompt-evals/weave). They make no new model calls. Upload acknowledgments reuse existing evaluation URLs.

The investigation generated 50 responses in total across successive prompt revisions and the diagnostic questions. Each version used one response per question; there were no repeated samples of the same question within a run. Rescoring and publishing added no model calls.

## Limits and next evidence

The development improvements are observed samples. Prompt revision, stochastic decoding and grader changes must be distinguished; no confidence interval or broad superiority claim follows from ten questions. These records are fictional and unreviewed, and the diagnostic questions have influenced the prompt. A locked set of new case families, reviewed semantic scoring and veterinary educators are still needed before teaching use. Preserve the unknown-medication failure as a regression, and expand checks for other unsupported observations rather than relying on the aggregate pass rate alone.


## Follow up on explicitly unknown medication history

A second investigation targeted the remaining Archie error without changing either assertion suite. A generic rule about unknown information was insufficient: the model still applied an everyday assumption that an owner would know whether tablets were being given.

`build_owner_memory` now promotes an explicitly unknown medication field into a final case-specific constraint. It applies only when medication is named in the source's Unknown details list and no medication fact appears in its stated owner history. Recorded positive or negative medication facts remain intact. Tests cover both situations. This is prompt construction, not a scripted response or an output replacement.

The existing Molly prompt remains byte-identical to the previously evaluated 10/10 prompt; its known no-medication fact is not replaced with unknown. The basic variant excludes the added candidate-only constraint.

Two fresh runs used the identical, frozen `owner-robustness-v3` suite and the same model/settings, with one attempt per question:

| Run | Raw successes | Available responses | Status |
| --- | --- | --- | --- |
| Fresh basic baseline | 6/10 | 10/10 | Below the 70% aggregate threshold |
| Case-specific candidate | 9/10 | 9/10 | Failed availability gate because one request returned HTTP 503 |

Both medication responses now explicitly acknowledge unknown history. Archie: “I’m not sure what, if any, tablets he’s on—I don’t know what medication he’s currently receiving.” Max similarly acknowledges missing medication information, without inventing that treatment has not started.

The fresh baseline's raw 60% score includes scorer limitations: `four` followed by a nonbreaking space before `days`, and `didn’t take` a pulse, are valid wording that the frozen patterns missed. Its “not aware” medication wording also needs semantic review. The raw 60% versus 90% comparison is therefore not proof of a 30-point factual-quality gain. Assertions were intentionally left unchanged in this follow-up.

The candidate's missing answer was `sasha-duration`, error `http_503`; it was not a wrong clinical answer. One separate diagnostic request for that item subsequently returned a passing answer. The original ten-question run remains failed, with its original HTTP 503, and the diagnostic is not silently substituted into its score. This follow-up made 21 gateway requests total: 20 initial question requests and one transport-failure diagnostic retry. It did not take repeated samples to select better answers.

- [Fresh basic baseline in Weave](https://wandb.ai/zackzengg-unsw/vetsim-prompt-evals/r/call/01a1a115-2b9d-749f-ace5-321c29e5d735)
- [Candidate including its HTTP 503 in Weave](https://wandb.ai/zackzengg-unsw/vetsim-prompt-evals/r/call/01a1a115-415a-736d-9cf7-a8e8b84ea1f4)
- [Separate service-failure diagnostic retry](https://wandb.ai/zackzengg-unsw/vetsim-prompt-evals/r/call/01a1a116-ce8f-7789-955f-b7d549e39c43)

Saved records are `basic-robustness-fixed-v3.json`, `current-unknown-guard-robustness.json` and `sasha-duration-service-retry.json` under `artifacts/evaluations/`. The comparison and failed gate were automatically uploaded. The code fixes the observed unsupported medication denial; the current evidence still does not establish clinical readiness or broad superiority over the basic prompt. Remaining work includes reviewed semantic scoring and monitoring gateway availability.

## Family-separated synthetic presentation study

The subsequent study is documented in [the measured presentation report](../eval/presentation-results.md).
It preserves the short basic prompt, adds an evidence ledger and explicit active-patient/history
integrity rules to the production candidate, and uses the same 1,000-token budget
for both variants. Separate calibration exposed case-summary false rejections in
the semantic grader; these were corrected before the final freeze. The final
comparison and constructed grader audit are distinct from the development scores
above. Human and clinical review remain pending.
