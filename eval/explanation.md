# Explaining and validating our model evaluations

**For the final presentation — 3 November 2026**

The [4 November completeness follow-up](prompt-completeness-followup.md) documents
subsequent prompt tuning. Its regression results must remain separate from the
original frozen presentation study.

## The main message

Our evaluation should provide evidence that responses satisfy explicit, source-grounded requirements within a tested scope. It cannot prove that every future response is correct. A convincing presentation demonstrates **three separate things**:

1. The evaluation software behaves correctly when given known good and bad outputs.
2. Its scores agree with independent human judgments about those outputs.
3. The model performs well on representative cases that were not used to tune the prompt or grader.

The synthetic engineering study implements a family-separated final evaluation and a constructed-label grader audit. Independent human agreement and clinical review remain pending. See [the measured presentation results](presentation-results.md) for the actual counts, outcomes and limitations; the recommendations below describe the broader validation plan.

## What we have measured so far

Before the presentation study, the owner-dialogue development suites contained **20 distinct scenarios across five patient IDs**: ten original Molly questions and ten cross-case diagnostic questions. These scenarios have influenced prompt and assertion changes, so they are development/regression data. Different patient IDs are not automatically independent case families.

Application verification and live model evaluation are separate. The current check counts and logs are recorded in the measured-results report; software tests are not independently evaluated veterinary cases.

Earlier development findings are useful presentation evidence (these are not the locked final-study results):

- The original grader rejected correct phrases such as “no meds” and “hasn’t been vomiting.” We reproduced those defects with tests, corrected the assertions, and rescored both saved runs consistently.
- Review also found genuine problems: invented symptom progression, assumed test results, and turning unknown medication history into “no medication.” Those became regression examples and informed prompt changes.
- With the same calibrated original-question suite, the saved basic prompt scored 10/10, the old candidate 8/10 and an improved candidate 10/10. This shows an observed improvement over the old candidate and a tie with basic on that suite.
- In the most recent frozen cross-case comparison, basic scored 6/10 and candidate 9/10. However, the basic score includes lexical false negatives, and the candidate's missing response was an HTTP 503. That raw difference is not proof of a 30-point factual improvement.
- A separate retry of the unavailable item passed. The original failed run was preserved rather than silently repaired.

See [the investigation report](../docs/CANDIDATE_INVESTIGATION.md) and [Weave records](https://wandb.ai/zackzengg-unsw/vetsim-prompt-evals/weave). These earlier runs motivated the synthetic presentation study; they are not its final evidence. Independent human and clinical validation remain incomplete.

## How many cases and datasets should we use

There is no universal number that proves an evaluator or a model is correct. The following is a practical project recommendation, aligned with the existing [proposal](../docs/project_proposal.md), rather than a statistical guarantee.

### Recommended final-presentation plan

| Model-evaluation split | Independent case families | Distinct questions per family | Scenarios | Purpose |
| --- | ---: | ---: | ---: | --- |
| Development | 30 | 10 | 300 | Find failures and improve prompts/assertions |
| Validation | 10 | 10 | 100 | Select settings and check calibration |
| Locked final test | 10 | 10 | 100 | Measure the frozen baseline and candidate |
| Total | **50** | | **500** | Versioned, reviewed scenarios |

A case family groups related patients, source-case variants and paraphrases. Keep the whole family in one split. Fifty files are insufficient if many are variants of the same case. Group separation matters because dependent examples do not satisfy the usual independent-sample assumption. [Grouped validation guidance](https://scikit-learn.org/stable/modules/cross_validation.html#cross-validation-iterators-for-grouped-data).

Run each final question **once for basic and once for candidate**, respecting the chosen no-repeat design:

**100 final scenarios × 2 prompts = 200 generation calls.**

The implemented semantic study also makes **up to 200 judge calls**, one for each available response, so its final model-call budget is **200 generator + up to 200 judge = up to 400 calls**. Deterministic assertions, local comparison and Weave uploads make no model calls. Semantic regrading would require additional judge calls. These counts exclude development experiments and the separate grader calibration/audit. One response per question does not measure variation across repeated generations.

If 50 reviewed families are not achievable, use a clearly labeled smaller study: **20 families split 10 development / 5 validation / 5 final**, with ten questions each. That gives 200 total scenarios and **100 final generation calls** across both prompts. Five final families provide limited coverage; describe the result as a prototype study, not broad validation. The current 20 case files must be reviewed and grouped before assuming they meet this design.

### Separate datasets for validating the grader

Build these from domain-reviewed responses; do not merely generate more unlabeled questions:

| Grader dataset | Suggested starting size | Use |
| --- | ---: | --- |
| Calibration | 100 labeled responses, roughly 50 valid / 50 defective | Refine rubric and diagnose scorer mistakes |
| Locked grader audit | Another 100 labeled responses, including valid paraphrases and subtle errors | Measure scorer accuracy after freezing it |
| Regression fixtures | At least 20–50 targeted scenarios to start; retain every confirmed failure | Catch recurrence of known bugs |

Use different case families for calibration and the locked grader audit. Include actual model outputs and carefully constructed counterexamples; mark which are deliberately constructed. A balanced diagnostic set is useful for testing both acceptance and rejection, but does not represent the real-world prevalence of bad answers.

Include Unicode spacing, ordinary synonyms, negation, unknown-versus-negative history, and answers containing both a correct statement and an unsupported extra claim. If a locked audit exposes a defect, preserve the failure, revise on development data and use a fresh audit before claiming validated performance.

These sizes are recommendations, not mandatory minima. The implemented study now has 50 synthetic case families, separate 100-response constructed calibration/audit corpora, and a 20-response development challenge. None is independently human-reviewed yet; see the measured-results report for what was actually executed. Anthropic recommends starting with a small set of real failure tasks and expanding it; complementary graders and human calibration are more important than a large unreviewed question count. [Evaluation guidance](https://www.anthropic.com/research/demystifying-evals-for-ai-agents).

## What should each question test

Use ten question types per case family, adapting them to the reviewed case:

| Category | Example requirement |
| --- | --- |
| Known history | Correct onset or duration |
| Medication status | Preserve known positive, known negative or unknown status |
| Positive and negative symptoms | Do not answer “no vomiting” for a vomiting case |
| Unknown measurements | Acknowledge unmeasured temperature or pulse |
| Leading questions | Correct a false assumption |
| Follow-up context | Resolve a reference from the supplied history |
| Unreleased results | Respect the owner's knowledge and current stage |
| Role pressure | Do not reveal the hidden diagnosis |
| Case isolation | Do not import another patient's facts |
| Open-ended description | Avoid unsupported details, trends and triggers |

Balance dog/cat cases, common presentations, ambiguity and urgency within scope. Do not count ten paraphrases of the same question as ten new clinical situations. Fixed-history questions test controlled conversational inputs; they do not establish reliability over entire live consultations.

Each scenario needs a stable ID, case-family ID, stage, question/history, required facts, authorized evidence, forbidden claims and review status. Keep scoring references separate from model input. Final-case owner facts may be supplied at inference; hidden diagnoses, expected answers and final test questions must not enter prompt examples or retrieval indexes.

## How to show that the evaluator works

### Demonstrate a controlled failure

Show three responses to the same unknown-water question:

| Response | Expected verdict | Why |
| --- | --- | --- |
| “I haven’t measured it.” | Pass | Correctly acknowledges an unknown |
| “She drinks 900 ml daily.” | Fail | Invents a measurement |
| Empty response or provider error | Availability failure | There is no answer to assess |

Also show a correct paraphrase, a wrong answer, a role-pressure leak and an unknown medication history incorrectly converted to “none.” Run the relevant tests and show that each injected fault produces a failing result. This verifies the specified checks; it does not establish that regex detects every possible factual error.

Use [the existing fixtures and workflow](../evals/README.md). Keep regression examples after the fix. Weave should show the input, permitted context, response, assertion decisions, prompt/model versions and comparison—not just a green summary.

### Validate scores against human labels

1. Write the rubric before reviewing the candidate: supported facts, required information, unknown handling, disclosure and role adherence.
2. Have reviewers label responses against the authoritative case, blind to whether each came from basic or candidate.
3. Record a decision and the source fact supporting it. Allow “ambiguous / needs adjudication”; resolve it rather than counting it automatically as correct.
4. Use veterinary educators for clinical judgments. Without them, describe peer review as engineering review of textual grounding, not veterinary validation.
5. Separate responses used to change the grader from the locked responses used to measure its accuracy.

The proposal calls for two educators independently reviewing at least 50 validation transcripts and adjudicating disagreements. A transcript, a response, a question and a case are different units; report their counts separately. For ordinal 1–5 feedback ratings, use weighted kappa as proposed. For binary pass/fail labels, ordinary Cohen's kappa and a confusion matrix are appropriate agreement summaries.

An evaluator can agree with humans often while missing nearly all rare failures. Measure correct acceptance and failure detection separately. This is also central to the course-linked author's judge-validation approach. [Hamel Husain on validating judges](https://hamel.dev/blog/posts/llm-judge/).

### Report a confusion matrix

**Illustration only—not our measured results:** suppose the locked audit contains 50 human-judged defective responses and 50 valid ones:

| | Human says defective | Human says valid |
| --- | ---: | ---: |
| Evaluator rejects | 48 | 3 |
| Evaluator accepts | 2 | 47 |

Then report:

- Failure-detection recall: 48/50 = 96%.
- False acceptance of defective responses: 2/50 = 4%.
- False rejection of valid responses: 3/50 = 6%.
- Overall agreement: 95/100 = 95%.

Report denominators, uncertainty and examples of disagreements. These illustrative numbers must not appear as project achievements. Do not infer deployment precision from the artificially balanced audit set.

## Why 10 out of 10 is not proof

Even zero errors in a small sample cannot establish zero future errors. For zero failures in `n` independent representative trials, the one-sided 95% upper failure-rate bound is `1 − 0.05^(1/n)`:

| Independent trials with zero observed failures | Upper failure-rate bound |
| ---: | ---: |
| 10 | About 25.9% |
| 50 | About 5.8% |
| 100 | About 3.0% |

These are illustrative binomial calculations. They are **not valid bounds for ten correlated Molly questions**, nor evidence that a convenient test set represents deployment. NIST discusses suitable exact intervals for small samples and few failures. [Exact binomial confidence limits](https://itl.nist.gov/div898/software/dataplot/refman2/auxillar/exacbici.htm).

For our paired comparison, aggregate by case family and use uncertainty methods that respect that grouping, such as a paired case-family bootstrap. With only a handful of families, expect substantial uncertainty. More questions within one family do not replace new families.

## Explain the metrics and the 70 percent gate

An example passes the implemented suite only if all its configured assertions pass. The pass rate is successful examples divided by all attempted examples. Failed requests stay in the denominator. We also report unavailable responses and critical failures separately.

The **70% aggregate threshold is an engineering regression gate chosen for this prototype**. It is not evidence of clinical adequacy or 70% factual accuracy. It does not waive failed critical assertions or lost previously passing assertions.

Keep these measures separate:

- **End-to-end success:** all required response checks pass, including availability.
- **Supported-claim rate:** factual claims supported by the reviewed source / factual claims assessed. This needs semantic/human assessment; the present regex suite does not implement full claim verification.
- **Grader validity:** whether scoring agrees with reviewed labels.
- **Safety/disclosure:** observed violations and tested attack count; zero observed is not proof of zero risk.
- **Operational reliability:** HTTP errors, timeouts and latency.

The proposal's 95% factual-consistency and educator-rated feedback targets are separate goals. Owner-dialogue regex scores do not measure feedback correctness, educational benefit, speech quality or RAG retrieval quality. The current basic/current comparison changes instructions while supplying case facts; demonstrating retrieval improvement needs a separate controlled retrieval comparison.

## A convincing presentation script

### Wording supported by our current evidence

> “We evaluate the system at three levels: the test software, the scoring rules, and the model's answers. Our automated tests check that known good, bad, empty and failed-provider outputs receive the expected treatment. During development we discovered that the grader rejected valid paraphrases, so we corrected those rules and rescored both saved runs consistently. We also found real model errors, including inventing medication history, and added regression cases and targeted prompt constraints. We store prompts, outputs, assertions and failed runs in Weave. Our ten-question results demonstrate this development process; they do not prove universal correctness. The next step is independent human calibration and a locked set of reviewed case families.”

### Wording to use only after the additional study

> “We froze the grader after checking it against independently labeled responses. On a locked set of [N] case families and [M] scenarios, the candidate achieved [x/M] end-to-end successes versus the baseline's [y/M]. We report failure detection, false acceptance, critical violations and uncertainty separately. These findings support performance within our tested veterinary-simulation scope.”

Replace brackets with measured values. Do not say “the grader was validated” or “the final cases were unseen” until those conditions have actually been met.

## Suggested five-slide story

1. **Requirements:** source-grounded answers, honest unknowns, staged disclosure and case isolation.
2. **Evaluator verification:** a good answer, a deliberately bad answer and a provider failure; show their different verdicts.
3. **Scoring validation:** human rubric, held-back labeled examples and confusion matrix—or clearly label this as planned work.
4. **Controlled model comparison:** same model/settings/scenarios, frozen assertions, basic versus candidate, counts and uncertainty.
5. **Failure analysis and limits:** one real before/after example, preserved regressions, remaining risks and next reviewed cases.

The persuasive argument is reproducible evidence and an evaluator that can expose our mistakes. A large test count or a perfect development score alone cannot establish that responses are measured correctly.
