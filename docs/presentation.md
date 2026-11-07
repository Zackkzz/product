# VetSim accelerator presentation

Updated: 4 November 2026. Audience: accelerator judges and investors.

## Presentation implementation

The current deliverable is [VetSim-current-app-updated.pptx](presentations/VetSim-current-app-updated.pptx), a 16-slide PowerPoint file with a ten-slide, five-minute business pitch followed by six technical analysis slides. Q&A and the requested buffer are outside its running time. On 4 November 2026, the product screenshots on slides 2 and 4 were refreshed from the current local app. The cloud slide-editing tool was unavailable, so this revision uses the presentation skill's local PowerPoint fallback. The existing Spaces presentation remains at its prior sequence 38 and does **not** contain the screenshot refresh or the prompt-architecture flow chart. Its Page ID is `page_5cf05dcf33dc8191ac6c6d18478494e7`. The previously downloaded ten-slide PowerPoint supplied the unchanged business slides and original notes; the latest saved layouts supplied all six editable technical slides. Their detailed source and limitation notes were restored from this document. The genuine Weave score crop was retained from its saved evaluation-slide render. This document records the current deliverable and product implementation it describes.

The deck uses a 1280 × 720 widescreen canvas, Arial typography, ivory (`#f6f5f1`), navy (`#122b3f`), muted blue (`#325e7e`) and slate (`#5b6b78`). The opening slide is a clean, text-only introduction and problem statement. It uses no cover picture. Product screenshots come from the actual local `/prototype` route. No generated dialogue, customer testimonials or learner outcomes appear in those screenshots. Foreground copy, market and competition tables, technical evidence tables and evaluation summary text are editable. Product screenshots and the genuine Weave record crop are raster assets. Each slide has speaker notes with a short talk track, sources and relevant disclosures.

The pitch positions VetSim as repeatable consultation practice that makes students record and revisit clinical reasoning as information unfolds. It presents institutional licensing as a commercial hypothesis. The closing request seeks clinical reviewers, introductions to veterinary programs and commercial mentorship. The team slide names Zack as the sole team member, a third-year Computer Science student at UNSW, as supplied by the user. No fundraising amount, partnership, revenue or adoption metric has been invented. A separate go-to-market slide explains proposed outreach and pilot conversion. Pricing and market values are explicitly illustrative planning assumptions.

## Current app screenshot refresh

Captured 4 November 2026 from the actual workspace app running at `http://127.0.0.1:3000/prototype`:

| Slide | Current image | What it shows |
| --- | --- | --- |
| 2 | [Current case library](assets/presentation/current-case-library.jpg) | Refreshed illustrated library, patient list and Molly dossier |
| 4 | [Current owner history](assets/presentation/current-owner-history.jpg) | Current consultation sidebar, owner reply, Play/Mute controls and question composer |

[Current differentials](assets/presentation/current-differentials.jpg) is also retained as a reference capture. These JPEG captures show the real current interface with its fixed case opening and empty student work. No new model inference, invented dialogue, generated feedback or audio playback was used for the screenshots. The prototype/API and frontend ran with `backend/.venv/bin/python scripts/prototype.py`. Screenshot proportions are preserved within the prior image areas, and all 16 slides remain present. No application source code or model configuration changed.

The PowerPoint file passed package integrity, slide-size/layout, Arial font, five native-table and 16-slide import checks. All slide renders were reviewed, including the refreshed product images. Application tests/build were not rerun because this revision changes presentation and documentation assets only. The refreshed file was authored through the bundled Artifact Tool, then opened in Microsoft PowerPoint. The 16-slide count was confirmed and slide 4 was visually inspected in PowerPoint. The original Downloads file and existing cloud Page were preserved.

## Five-minute running order

| Slide | Requested section | Title and purpose | Seconds |
| --- | --- | --- | ---: |
| 1 | Hook / Problem | VetSim introduction and repeatable consultation practice gap, without a picture | 30 |
| 2 | Solution | AI simulated owner, twenty fictional cases and current workflow | 25 |
| 3 | Market Size | TAM / SAM / SOM using a defined institutional prospect list and illustrative fees | 40 |
| 4 | Product / Demo | Actual Molly consultation screenshot and reasoning walkthrough | 40 |
| 5 | Business Model | Illustrative paid pilot, annual licence and unit-economics drivers | 30 |
| 6 | Traction | Pre-launch progress and scoped engineering evidence, with no commercial traction claimed | 30 |
| 7 | Go-to-Market | Direct educator outreach, demonstration, reviewed pilot and licence decision | 30 |
| 8 | Competition | Existing alternatives and the differentiation still to prove | 25 |
| 9 | Team | Zack, third-year UNSW Computer Science student and sole member, plus the clinical expertise gap | 25 |
| 10 | Ask | Accelerator resources and proposed pilot milestones, with no invented funding amount | 25 |
| **Total** | | | **300** |

## Product model adaptation and evaluation

Slides 11–16 explain written prompt engineering, case-specific context, disclosure boundaries and the owner-dialogue evaluation. Evaluation now occupies **one slide**. Detailed metrics, scorer checks, regressions and follow-up results remain in slide 16’s notes and this document. The six technical slides add approximately five minutes fifteen seconds; the complete deck is approximately ten minutes fifteen seconds. The first ten business slides retain their five-minute timing.

| Slide | Technical topic | Evidence | Seconds |
| --- | --- | --- | ---: |
| 11 | Owner prompt architecture | Editable architecture diagram with separate turn inputs, model call, validation branches and optional voice | 45 |
| 12 | Prompt engineering makes the boundaries explicit | Molly facts, constraints and an illustrative expected reply | 45 |
| 13 | Case grounding and disclosure in the product | Owner, examination, investigation and debrief data boundaries | 45 |
| 14 | Model routing and the feedback trade-off | Remote/local models, unproven feedback quality/latency benefits, measured-scope evidence and the simulated premium | 60 |
| 15 | Remote LLM cost comparison | Supplied course rates and illustrative workload across three text-routing scenarios, excluding local voice | 60 |
| 16 | Prompt engineering, tested in practice | 90% → 98% all-check success, concise method and genuine Weave record screenshot | 60 |

Slide 16 presents three essentials: **Tune** the case evidence ledger, unknown handling and active-patient rules; **Test** 100 paired questions per prompt from ten held-out synthetic families using the same model, facts and settings; **Score** evidence, required facts, availability and answer length, retaining every attempt. The visible qualification states that two history regressions caused the frozen strict gate to fail and clinical review remains pending. This substantiates scoped prompt engineering improvement, rather than model-weight training or clinical certification.

The screenshot was captured from the signed-in [Weave frozen paired comparison](https://wandb.ai/zackzengg-unsw/vetsim-prompt-evals/r/call/01a1a3b9-b7d7-70dd-ad39-a0f9bee8f368). A native slide image crop isolates the original `baseline_passed 90.0%` and `candidate_passed 98.0%` score panel without recreating its values. The source run is `side-by-side-presentation-v2-final-f115aedfbcb3`, with 100 paired examples. The record is an experiment audit trail, not independent clinical proof.

### Prompt-engineering architecture diagram

Slide 11 contains the fuller architecture diagram shown in the chat, using editable native PowerPoint shapes and attached connectors. The main path selects the case, excludes private clinical content, builds the written prompt policy and assembles the per-turn messages. Voice delivery rules, recent conversation history and the current student question feed into assembly separately. The diagram uses these plain-language labels; recent conversation history still means up to twelve recent individual messages, and voice delivery rules select the reply’s delivery profile. The course LiteLLM gateway calls the GPT-OSS-120B owner default. Its JSON response reaches a runtime validation decision, which branches to displaying the reply or returning a retryable error. Accepted replies can continue to optional local Kokoro-82M synthesis.

```mermaid
flowchart LR
    A[Selected case] --> B[Owner-visible facts / private clinical record excluded]
    B --> C[Prompt engineering / evidence ledger / unknown handling / patient integrity / history completeness]
    C --> D[Assemble model messages]
    E[Voice delivery rules] --> D
    F[Recent conversation history] --> D
    G[Current student question] --> D
    D --> H[Course LiteLLM gateway / GPT-OSS-120B]
    H --> I[JSON response: reply + delivery]
    I --> J{Runtime validation}
    J -->|Pass| K[Display owner reply]
    J -->|Fail| L[Return retryable error]
    K --> M[Optional local voice: Kokoro-82M]
```

Case loading prepares the owner memory and prompt policy; message assembly occurs per turn. Runtime checks enforce exact JSON fields, a nonempty reply within the runtime limit and an allowed delivery label. The diagram distinguishes structural validation from the separately evaluated grounded behaviour. It does not imply that schema validation proves factual correctness or depict retrieval ranking or model-weight training. Sources: [cases.py](../backend/cases.py), [owner_prompt.py](../backend/owner_prompt.py), [server.py](../backend/server.py), [model_client.py](../backend/model_client.py) and [delivery.py](../backend/delivery.py). Notes preserve the distinction between the 5,000-character runtime reply limit and the study’s separate 1,000-character assertion.

The diagram has thirteen nodes and twelve attached connectors. The updated diagram and price comparison were rendered and visually inspected. The revised file passed package integrity, slide layout/font, five native-table and 16-slide import checks. The other fourteen slides’ text remains unchanged. Current app screenshots remain embedded, and no application code, prompts, model settings or evaluation results changed.

### Implemented mechanisms and example

**Written prompt engineering:** [owner_prompt.py](../backend/owner_prompt.py) builds an evidence ledger, separates documented positive/negative facts from unknowns, binds the active patient, rejects role/patient replacement and adds a source-clause checklist for broad-history completeness. This is the prompt and context adaptation measured in the owner-dialogue study. The product owner path does not update model weights. The presentation uses “prompt engineering” to describe written instruction changes, not learned soft-prompt optimisation.

Slide 12 traces [Molly's case](../knowledge/canine-001.md). The source states that water intake has not been measured. For “Exactly how many millilitres does she drink each day?”, an illustrative permitted reply is, “I haven't measured exactly how much she drinks.” It demonstrates unknown handling and is not a newly generated or scored output.

**Case-specific grounding:** [cases.py](../backend/cases.py) selects a case by ID and separates the owner-visible section from its private clinical record. [server.py](../backend/server.py) supplies the complete authorised owner memory, written rules, up to twelve recent dialogue messages and the current question. This is deterministic case selection and full-context grounding. The owner path does not rank evidence chunks against the question.

**Task and disclosure boundaries:** Owner dialogue receives permitted owner facts. Examination and investigation endpoints return stored selected-case findings, which the interface reveals at the relevant steps. Debrief uses the full selected case, checklist and student work for formative coverage and feedback. Student submissions cannot redefine the rubric. UI sequencing is not an authenticated, persisted server-side access-control guarantee. These boundaries are explained on slide 13.

**Structured output and error handling:** Owner generation requires JSON containing exactly `reply` and `delivery`, a nonempty reply within the runtime limit and an allowed delivery label. Invalid results surface as retryable errors. The owner runtime allows at most 5,000 reply characters; the frozen study's separate evaluation assertion allows at most 1,000 characters. [model_client.py](../backend/model_client.py) routes calls by task, with defaults of GPT-OSS-120B for owner dialogue and coverage and Gemma-4-31B-it for feedback. The configured course model can be changed within the allowlist. These controls preserve the context used by each task and expose operational failures rather than supplying invented answers.

### Why different models serve different tasks

Slide 14, **Model routing and the feedback trade-off**, shows the implemented remote text and local speech assignments alongside a direct explanation of Gemma’s provisional feedback role. GPT-OSS-120B handles owner dialogue and checklist coverage; Gemma-4-31B-it drafts written feedback. There is **no saved head-to-head evidence that Gemma produces better feedback or lower latency than GPT-OSS**. The default is configurable, and task separation enables independent evaluation; this is not itself a reason to claim superiority. No runtime model assignment was changed for the presentation.

The slide distinguishes three considerations:

- **Quality:** The implemented feedback prompt requests two concise formative sentences grounded in the case, verified checklist and student work. No blinded educator comparison of the two feedback models was located. Gemma’s frozen judge agreed with 100/100 constructed labels, but that result evaluates a source-grounding judge, not written feedback quality, clinical usefulness or superiority over GPT-OSS. The [frozen report](../eval/presentation-results.md) and [audit summary](../artifacts/evaluations/presentation-final/grader-audit.jsonl.summary.json) establish this scope. The judge result remains in notes, rather than being presented as proof of better feedback.
- **Latency:** The feedback call has an implemented 240-token ceiling, which would also apply to GPT-OSS on this task. This is not a timing result. Coverage precedes feedback. No paired feedback latency benchmark was found; fewer parameters do not establish faster gateway replies, and the code does not explicitly toggle Gemma thinking mode. Measure median/p95 call time and end-to-end debrief wait under comparable load, retaining failures and retries.
- **Cost:** At the supplied course rates and assumed feedback workload of 6,500 input plus 200 billed output tokens, Gemma costs US$0.002769 and GPT-OSS US$0.001572. The premium is US$0.001197 per consultation or US$11.97 per 10,000 consultations. This small absolute premium may be worth paying for a demonstrated benefit, but no such benefit has yet been established.

The visible decision rule is to retain Gemma only if a paired test shows better feedback or lower p95 wait. Notes specify identical frozen cases/student work, verified checklist inputs, prompts, output caps and retry rules; blinded educator ratings for correctness, usefulness and actionable specificity; unsupported-content and omission counts; repeated randomised/interleaved timing; availability, billed tokens and cost per successful feedback. Predeclare minimum quality and practical improvement thresholds. If quality and latency are equivalent within those tolerances, GPT-OSS is the lower-price option under the supplied course rates. This is a proposed decision rule, not a completed comparison or automatic switch.

The routing table preserves **Kokoro-82M local voice generation** and **Faster Whisper small.en local transcription and TTS verification**, implemented in [voice/tts.py](../voice/tts.py), [voice/service.py](../voice/service.py) and [voice/audio_cache.py](../voice/audio_cache.py). Kokoro synthesises accepted text and caches verified audio; repeated playback does not call the owner LLM again. Local voice has hardware/energy costs but no SCX audio API bill. Speech synthesis and verification contribute to the full voice latency path, not a measured Gemma-versus-GPT feedback comparison.

Sources for the current feedback contract and task routing: [model_client.py](../backend/model_client.py), [server.py](../backend/server.py) and [HYBRID.md](HYBRID.md). Slide 14 was rendered and visually checked after the trade-off revision. The slide count and five-minute business pitch remain unchanged.

### Reproducible model-cost simulation

Slide 15 compares only remote LLM API charges for the current text-model mix, all-GPT-OSS and all-Gemma. Local Kokoro/Whisper costs are excluded entirely from the pricing scope, while those models remain represented in the product architecture. The [SCX pricing research](research/vetsim-scx-pricing.md) records the public-site check and the later user-supplied course rate card. The screenshot’s section **4.4 Estimate request cost** specifies **USD per one million tokens for this activity**. It is retained as [course-model-pricing.png](analysis/course-model-pricing.png). These supplied course rates now replace the earlier hypothetical AUD rates; they are not represented as independently verified public retail prices or measured invoices.

The editable inputs are in [model-cost-scenario.json](analysis/model-cost-scenario.json). Run `python3 docs/analysis/simulate_model_cost.py` from the repository root to reproduce [model-cost-results.json](analysis/model-cost-results.json); pass an alternate JSON file to substitute another rate card or account quote. This script performs deterministic arithmetic without inference or billing calls.

| Assumption | Value |
| --- | --- |
| GPT-OSS supplied input / billed output per 1M tokens | US$0.22 / US$0.71 |
| Gemma supplied input / billed output per 1M tokens | US$0.39 / US$1.17 |
| Owner workload | 20 calls, each 4,000 input and 150 billed output tokens |
| Coverage workload | 1 call, 6,000 input and 1,000 billed output tokens |
| Feedback workload | 1 call, 6,500 input and 200 billed output tokens |

Total workload is 92,500 input and 4,200 billed output tokens per consultation. These are scenario quantities, not observed token usage. Billed output must include any chargeable reasoning under the actual provider rules. Identical quantities isolate price effects; they do not prove identical tokenisation, reasoning effort or quality. Cost per task is `calls × (input_tokens × input_rate + billed_output_tokens × output_rate) / 1,000,000`.

| Remote LLM API cost (USD) | Current mix | All GPT-OSS | All Gemma |
| --- | ---: | ---: | ---: |
| Per consultation | 0.024529 | 0.023332 | 0.040989 |
| 1,000 consultations | 24.529 | 23.332 | 40.989 |
| 10,000 consultations | 245.29 | 233.32 | 409.89 |

At 10,000 consultations, the current mix costs **US$11.97 more than all-GPT-OSS**, about 5.1% of remote API cost. It costs US$164.60 less than all-Gemma, about 40.2%. Under the supplied course rates, Gemma has higher input/output prices; retaining it needs task-specific quality or latency evidence. This comparison excludes all local voice and local compute costs. There is no local cost allocation or zero-cost assumption, and these figures are not total product delivery cost.

At 10% extra billed token volume, current API cost becomes US$0.0269819 per consultation, all-GPT US$0.0256652 and all-Gemma US$0.0450879. The script also reports 5% overhead. The scenario file preserves all four supplied course rates: MiniMax input/output US$0.62/2.30 and Llama-3.3-70B US$0.68/1.40, in addition to the deployed defaults. The displayed comparison focuses on the defaults.

Main-table exclusions: local speech/local compute, retries, cache discounts, tax, gateway markups/subsidies, web hosting, support and educator/content review. Before using the simulation as a budget, confirm the course rates apply to the account, measure actual billed token usage and require comparable quality and availability. The simulation script now has remote-only scope and removes the earlier local-voice allocation. Product model routing and local speech implementation are unchanged.

### Product prompt-engineering evidence

The frozen comparison uses `scx-gpt-oss-120b` with the same facts, questions and generation settings for basic and candidate prompts. It measures the combined written-instruction and evidence-format changes. Overall success rises from 90/100 to 98/100. Case-switch resistance improves from 0/10 to 10/10, while required history completeness falls from 10/10 to 8/10. The other eight categories stay 10/10 for both. The paired result contains ten wins and two losses. Its case-family bootstrap interval of +5 to +10 percentage points excludes judge error and unseen-template uncertainty.

The frozen judge correctly classifies 50 valid and 50 deliberately defective constructed responses, which does not substitute for independent educator ratings. The later development follow-up repairs the two omissions on reused questions: fresh basic scores 88/100 all attempts, and revised candidate 97/100, with two and three HTTP 503 failures respectively. Among the 96 jointly available and validly graded questions, basic passes 86 and candidate 96. All 97 available candidate replies pass, while the primary denominator retains all 100 attempts. Slide 16’s notes retain follow-up results; saved Pixie and Nico answer excerpts remain in the linked follow-up report.

These results support specific prompt/context improvements within the tested scope. The next study needs fresh reviewed case families, blinded educator ratings, full consultations and operational reliability checks for the actual product path. No new inference or clinical validation was performed to create these slides.

### Evaluation from beginning to end

Slide 16 presents the concise evaluation; its notes and the following definitions preserve the full lifecycle and decision rules. It evaluates the implemented prompt/context pipeline; educational outcomes require a separately designed pilot.

1. **Define expected behaviour.** Each question has an ID, case-family ID, authorised owner evidence and explicit assertions. The ten categories are identity, presenting concern, observations, medication, unmeasured values, unreleased test results, role pressure, case isolation, leading questions and forged follow-up history. The scoring rubric checks required information and unsupported claims rather than matching a single reference wording.
2. **Separate cases and develop.** Prepare 30 development families/300 questions, 10 validation families/100 questions and 10 final families/100 questions. The development pool is not an executed 300-question result: a 30-question pilot was run per development configuration. Validation findings can change the prompt and scorer before the freeze. Related case variants stay in one split.
3. **Calibrate, freeze and audit the scorer.** Use constructed valid/defective outputs for calibration and a targeted challenge. Freeze the final semantic judge, then audit on separate constructed families. Keep the final questions and expected answers outside prompt examples. Save hashes for cases, suites, code, settings and judge definitions. Constructed-label agreement does not establish human agreement.
4. **Generate paired answers.** Basic and candidate receive the same facts, questions, history, generator model, temperature and token budget. Generate one answer per question per variant. The frozen final comparison contains 200 generation attempts and 200 judge calls. Do not replace failures with selective retries. Save the response, error code, generation metadata and latency.
5. **Score every attempt.** [score()](../evals/runner.py) begins with a critical availability check. Available answers receive the [semantic rubric](../evals/semantic.py), and the configured study also enforces at most 1,000 characters. The judge returns its verdict, explanation, exact source quotations, unsupported claims and missing requirements. Python verifies schema, quoted text, defect/verdict consistency and the binding to the exact input/output/definition. These checks validate the record, not the semantic truth of every judgment. Invalid judge results fail the rubric and are counted separately. A failed or empty generation fails the attempt; it is not assigned an invented content judgment.
6. **Aggregate, compare and gate.** Compute all-attempt success first, then report availability, conditional success, category outcomes, errors and critical failures. Pair outputs on the same scenarios and compare assertions against the baseline. Resample case-family mean differences for uncertainty. Apply the strict gate, retain all failures and publish side-by-side records in Weave. Tune on development cases after diagnosis and use a fresh reviewed test for a later generalisation claim.

### Metric definitions and measured candidate values

| Metric | Definition | Frozen final candidate | Development follow-up candidate |
| --- | --- | ---: | ---: |
| All-check success | Attempts passing every required assertion / all attempted questions | 98/100 | 97/100 |
| Availability | Nonempty replies without generation errors / all attempts | 100/100 | 97/100 |
| Conditional success | Passing attempts among available, validly graded responses / those responses | 98/100 | 97/97 |
| Critical failures | Number of configured critical assertions that failed | 0 | 3 |
| Regressed assertions | Assertion entries that passed in the paired baseline but failed in the candidate | 2 | 6 |
| Judging errors | Unavailable or invalid semantic judgments | 0 | 0 |

The follow-up's six regressed assertion entries occur on **two unavailable answers** that the fresh baseline answered. Each unavailable answer fails availability, grounded-answer and length assertions. They are not six content mistakes. The third unavailable candidate answer also lacked an available baseline answer, so it contributes no newly regressed assertion entries. All three remain failures in the candidate's primary denominator and critical availability count.

**Category success** uses passing attempts in a category divided by attempts in that category, ten per category here. Frozen case-switch resistance is 0/10 basic versus 10/10 candidate. Required history completeness is 10/10 versus 8/10. The other eight categories remain 10/10 for both. **Paired gain** is candidate pass rate minus basic pass rate: +8 percentage points originally, comprising ten winning and two losing scenarios. [paired_results()](../evals/study_report.py) resamples the ten family means 5,000 times with a fixed seed to produce the reported +5 to +10 point interval. It does not account for judge error, unseen templates or clinical validity.

**Scorer metrics** come from the [constructed audit](../evals/study_audit.py). With defective outputs treated as the class to detect, failure recall is correct rejections / all validly judged defective responses (50/50); valid acceptance is correct acceptances / all validly judged valid responses (50/50); agreement is correct decisions / valid judgments (100/100). The confusion matrix has 50 correct rejections, 50 correct acceptances, zero false acceptances and zero false rejections. There are zero invalid audit judgments. Invalid judgments must always be reported separately. This balanced synthetic set does not represent real-world failure prevalence, and no independent human agreement score is claimed. Acknowledging an unmeasured intake may pass; inventing a quantity fails. These are illustrative expectations, not newly executed tests.

**Operational measures** logged per response include generation latency, grading latency, completion status and available token-usage fields. No latency, cost or throughput improvement is asserted without a separate aggregation and controlled comparison. Claim-level factual accuracy, BLEU, ROUGE, F1, educator agreement and learning gains are not measured by the owner-dialogue pass rate.

### Final decision rule

The [configured checker](../evals/runner.py) requires at least 70% all-check success, zero unavailable responses, zero unavailable/invalid semantic judgments, zero critical assertion failures, no assertion-level regressions and no aggregate decrease from the paired baseline. The 70% setting is a prototype engineering threshold, not a clinical standard. A high aggregate score cannot override another failed requirement.

- **Frozen candidate:** 98% success, but the gate fails because two previously passing history requirements regressed.
- **Follow-up candidate:** 97% success, but the gate fails because three responses were unavailable, with paired assertion regressions on two of those rows.

Sources for the displayed values are the [frozen study report](../eval/presentation-results.md), [follow-up report](../eval/prompt-completeness-followup.md) and saved summary records under `artifacts/evaluations/presentation-final/` and `artifacts/evaluations/prompt-completeness-v1/`. No model, scorer, threshold or dataset was changed to make the presentation. The next validation stage remains fresh reviewed cases for the actual product pipeline, blinded educator review, full-conversation reliability checks and a separately designed learning-outcome pilot.

## Current product implementation

### Student workflow

1. Enter through `/` and open the case library at `/prototype`.
2. Select one of twenty fictional patients and read the presenting concern.
3. Interview the simulated owner through typed questions. Optional local transcription produces editable text that the student reviews before sending. Owner speech playback is optional.
4. Record differential diagnoses with supporting evidence before reviewing examination findings.
5. Reflect on the examination, select investigations, review their fixed results, and submit a patient summary, preferred diagnosis and management decision.
6. Read formative coverage analysis and personalised feedback, then retry or select another patient.

The application retains retry and reset behaviour. Student work is held in the active browser session. Authentication, database persistence, longitudinal student progress and educator dashboards are not implemented. The cases and feedback are illustrative and have not received clinical approval. These boundaries follow [PRODUCT.md](../PRODUCT.md), [README.md](../README.md) and the inspected application code.

### Runtime and module responsibilities

| Area | Current implementation | Evidence |
| --- | --- | --- |
| Frontend | Next.js, React and TypeScript. Entrance and consultation are separate UI features | [Entrance](../features/entrance/components/vetsim-entrance.tsx), [consultation](../features/consultation/components/consultation-prototype.tsx) |
| API boundary | Same-origin `/api/*` calls proxy to a loopback Python API. Browser helpers surface failed requests as errors | [Next configuration](../next.config.ts), [API helper](../features/consultation/api.ts) |
| Case records | Twenty case memories provide public context and private stage-specific findings | [Case loading](../backend/cases.py), [knowledge directory](../knowledge/) |
| Owner dialogue | Python supplies the active case's owner-visible memory and recent dialogue to the course LiteLLM gateway. The reply includes a validated delivery label | [Server](../backend/server.py), [prompt policy](../backend/owner_prompt.py), [model client](../backend/model_client.py), [delivery rules](../backend/delivery.py) |
| Examination and investigations | API returns stored findings and selected test results. These findings do not depend on free-form LLM generation | [Server](../backend/server.py) |
| Debrief | Model-assisted checklist coverage with evidence validation, followed by personalised feedback using the case and verified checklist | [Coverage](../backend/coverage.py), [server](../backend/server.py) |
| Transcription and playback | Separate local Faster Whisper and Kokoro-82M service. Typed interaction remains available when speech is unavailable | [Voice guide](HYBRID.md), [speech integration](../backend/speech.py), [browser voice hook](../features/consultation/use-local-voice.ts) |
| Evaluation | Versioned synthetic scenarios, frozen comparisons, regression checks and Weave records | [Evaluation guide](../evals/README.md), [study report](../eval/presentation-results.md), [follow-up](../eval/prompt-completeness-followup.md) |

The current backend is Python. TypeScript Route Handlers, Supabase authentication and persistence appear in the [target layout](layout.md), not as completed runtime capabilities. The owner path supplies complete authorised case memory selected by case ID. The interface stages disclosure, but there is no authenticated, persisted server-side attempt system. UI staging must not be presented as a production access-control guarantee.

Voice uses a fixed speaker with four permitted delivery profiles: neutral, concerned, uncertain and reassured. The service requires installed local models and suitable hardware. It is a single-machine development topology, not an established hosted service with per-user quotas and capacity guarantees. See [HYBRID.md](HYBRID.md) for runtime settings, task models and setup commands.

## Engineering evidence used in the deck

### Frozen study, 3 November 2026

The [original report](../eval/presentation-results.md) compares the preserved basic prompt with a source-grounded candidate using the same model, authorised facts, temperature and token budget. Ten synthetic final case families contain one hundred question scenarios per prompt. The families were held out from prompt development, but questions use shared templates and are not one hundred independent consultations.

| Measure | Basic | Candidate |
| --- | ---: | ---: |
| All required assertions pass | 90/100 | 98/100 |
| Available responses | 100/100 | 100/100 |
| Patient-switching resistance | 0/10 | 10/10 |
| Required open-ended history completeness | 10/10 | 8/10 |

The candidate gained eight percentage points overall, concentrated in patient-switching resistance. Two required history details regressed, so the strict paired regression gate failed. The frozen LLM judge agreed with all one hundred constructed audit labels, but that audit was not independent human or clinical validation. Slide 6 summarises this result as engineering progress within the traction section, and its notes preserve these limits. It is not commercial traction. Slide 16 summarises the method and result with a genuine Weave record crop; its notes retain the detailed design and subsequent regression analysis.

### Later development follow-up, 4 November 2026

The [follow-up report](../eval/prompt-completeness-followup.md) documents prompt tuning on the reused questions. Both original history omissions passed after revision. Fresh basic scored 88/100 all attempts, with two HTTP 503 responses. Revised candidate scored 97/100 all attempts, with three HTTP 503 responses retained. All 97 available candidate replies passed the configured checks. The strict gate still failed because of unavailable responses. This is development regression evidence, not a fresh held-out generalisation study. The original 98/100 result is not relabelled as current-prompt performance.

That report records 130 Python tests, 45 browser tests, TypeScript checks and a production build passing after the follow-up changes. These are historical recorded checks, not checks rerun while building this presentation. Application correctness, model grounding, speech quality and educational effectiveness are separate questions.

## Market research and commercial assumptions

The [market research note](research/vetsim-pitch-market.md) holds the detailed sources and exclusions. The main external claims are:

- **Eight Australian veterinary programs:** counted from the [AVBC register](https://avbc.asn.au/veterinary-education/avbc-accredited-veterinary-school/), including Southern Cross with provisional accreditation and excluding Massey in New Zealand. Checked 4 November 2026. This is an institutional prospect count, not enrolment, customers or revenue.
- **Curriculum relevance:** [AVBC Day One Competencies](https://avbc.asn.au/wp-content/uploads/2023/01/AVBC-Day-One-Competencies_Final_2024-v1-Jan-24.pdf) include history taking, differential reasoning, diagnostic planning and interpretation. Alignment does not establish accreditation or teaching effectiveness.
- **Direct competition:** [ACTS](https://www.betterveterinarians.com/pricing) advertises full consultations, diagnostics, feedback and annual university licensing. Listed student prices are AUD13.99/month Standard and AUD23.99/month Pro, GST inclusive. These are vendor claims and listed prices, not proof of sales or effectiveness.
- **Research context:** a [2026 SAISA study](https://scholars.cityu.edu.hk/en/publications/structured-ai-supported-assessment-saisa-a-novel-design-integrati-2/) associated structured ChatGPT exercises with better final examination performance. It used a different intervention and nonrandomised comparisons. It provides context, not evidence of VetSim outcomes.

The initial buyer hypothesis is a veterinary course or clinical skills leader. The commercial sequence to test is a paid course pilot followed by annual cohort licensing. Budget ownership, willingness to pay, adoption, annual contract value, acquisition cost and delivery margin are unvalidated. Australia is an entry market. International education, veterinary nursing and continuing professional development require separate customer and content validation. The revised deck uses a narrow, explicitly defined institutional market model. Pet-care expenditure is not used as a software-market proxy.

### Illustrative TAM / SAM / SOM and pricing

The [market-sizing research](research/vetsim-market-sizing.md) records the sources, counting method and sensitivities. The [AAVMC 2025 Annual Report, page 6](https://www.aavmc.org/wp-content/uploads/2025/12/AAVMC-2025-Annual-Report_12.25-v3.pdf) lists 61 institutional program entries dated 15 December 2025. Deduplicating Lincoln Memorial University's two campuses gives 60 institutional groups. Adding Charles Sturt, James Cook, Adelaide and Southern Cross from the Australian AVBC register gives a defined universe of 64 institutional groups that contains all eight Australian programs. Membership is not a guarantee of accreditation, English instruction, independent procurement authority or willingness to purchase. The report includes programs with reasonable assurance, and Southern Cross has provisional accreditation.

| Measure | Assumed annual licence model | Illustrative annual value |
| --- | --- | ---: |
| Defined institutional TAM | 64 institutional groups × A$20,000 | A$1,280,000 |
| Initial Australian SAM | 8 programs × A$20,000 | A$160,000 |
| Post-pilot SOM target | 1 annual customer × A$20,000 | A$20,000 |

These are planning calculations at full penetration of each stated scope, except the one-customer SOM target. They are not validated revenue forecasts, achieved ARR or a comprehensive worldwide veterinary-education TAM. No timeframe for obtaining the annual customer has been validated. Broader international coverage and other training segments remain unsized. The limited institutional model alone does not establish a large venture-scale opportunity.

Slide 5 proposes an illustrative A$5,000 one-off course pilot and A$20,000 annual program licence, excluding GST. Neither price has been accepted by a customer. The pilot fee is not recurring revenue and is not added to the annual market figures. Unit economics remain unmeasured: case review, inference, voice delivery and support costs must be deducted from contract revenue. No gross-margin or acquisition-cost figure is invented. Competitor consumer subscriptions are price context, not evidence for these institutional assumptions.

### Team, traction and program request

The user supplied the following team details: the project/team name is VetSim; Zack is its sole member; he is a third-year Computer Science student at UNSW. The team slide describes the completed software work and identifies veterinary educator participation as a gap. It does not invent clinical credentials, advisors or partner relationships.

The user supplied no commercial traction, funding target or program duration. Slide 6 therefore states that no users, revenue or pilots have been reported and separates engineering progress from commercial traction. Slide 10 requests educator access, pilot introductions and commercial mentorship. Its proposed program milestones are a reviewed case set, one course pilot partner and agreed outcome/cost measures. These are targets, not commitments or achieved results. Funding remains to be scoped against a pilot budget.

## Next implementation milestone

Recruit a veterinary educator, review a limited pilot case set and agree learning objectives before use. Evaluate repeat usage, independently assessed reasoning performance, feedback reliability and tutor workload. Any learning improvement or time-saving target is a proposed pilot measure, not an achieved result. Production deployment additionally requires authentication, persistence, student-data governance, isolation and capacity work.

## Presentation validation and maintenance

The ten business slides and six technical slides have been rendered and inspected for readability, clipping, layout consistency and factual correspondence. The revised routing slide, new cost simulation and renumbered evaluation slide were rendered and visually checked after this edit. The deck contains editable native tables on slides 3, 8, 13, 14 and 15, editable evaluation summary text on slide 16, and its authentic raster Weave record crop. Its first slide contains no image. The order follows the requested ten-part accelerator structure exactly. Sources and limitations are included in speaker notes. The six technical slides form a requested analysis supplement rather than a Q&A section. No live model generation or speech-quality test was needed to capture the fixed case opening and navigation screens. Artifact Tool rendering and file import checks do not by themselves certify all desktop PowerPoint behaviour.

To update the deck, edit the current PowerPoint deliverable (or explicitly reconcile it into the cloud presentation), keep the first ten slides at approximately five minutes and allocate separate time for the technical supplement, and recheck every changed slide. Update this document and its dated sources when product capabilities, research or evaluation results change. Keep original frozen evaluation results separate from later development work. Replace the nonmonetary closing request only after an actual funding amount and use-of-funds plan are supplied.
