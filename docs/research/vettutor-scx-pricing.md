# SCX pricing verification for VetTutor

Checked 4 November 2026 against the official public website and its live pricing UI.

## Public-site check (before supplied course rates)

| Product model | Official pricing page in USD | Model detail page |
| --- | --- | --- |
| `gpt-oss-120b` | `Pricing -`; “Contact us for pricing” after filtering the live list | No input/output unit rates displayed |
| `gemma-4-31B-it` | `Pricing -`; “Contact us for pricing” | No input/output unit rates displayed |

Sources: [SCX pricing](https://scx.ai/pricing), [GPT-OSS detail](https://scx.ai/models/gpt-oss-120b), [Gemma detail](https://scx.ai/models/gemma-4-31b-it). The live page's currency control showed USD selected. Search filtering was used to inspect GPT-OSS rather than infer its rates from unrelated rows. Both detail pages describe text output rather than speech generation. A priced remote text pipeline therefore does not replace Kokoro synthesis.

No model-specific input/output USD or AUD unit rate for these two models could be verified on these official pages at this check. Do not label third-party aggregator numbers as current SCX-published prices. Obtain a quotation or account/gateway rate card before estimating an actual bill. VetTutor uses a course LiteLLM gateway; public direct-provider prices, if supplied later, are a retail scenario rather than proof of the course account's charges.

## Separate official STU plan information

[SCX Inference as a Service](https://scx.ai/tokens) publishes Starter A$500/month for 400 STU, Growth A$4,000/month for 5,000 STU, and Enterprise A$9,000/month for 15,000 STU. It lists Band-L 1 STU per million tokens, Band-S (70B class) 2, Band-P (premium/MoE) 8, batch STT 0.40 STU/hour and standard TTS 0.25 STU/million characters. However, that page does not assign the exact product model IDs to bands or give distinct input/output rates. These are subscription allowances rather than marginal pay-as-you-go unit prices, so dividing plan fee by included STUs requires a utilisation assumption. They cannot establish a precise GPT-OSS-versus-Gemma cost comparison.

## Initial simulation guidance (superseded by supplied course rates below)

Use explicit workload assumptions, separately configurable input and output rates, and `sum(input_tokens * input_rate + output_tokens * output_rate) / 1,000,000`. Label unverified numeric rates as hypothetical sensitivity inputs. Compare the current GPT-OSS owner/coverage plus Gemma feedback routing with all-GPT-OSS and all-Gemma LLM routing, holding workload and local voice identical. Parameter count alone does not establish the lower-cost model.

Keep local Kokoro-82M speech synthesis and Faster Whisper small.en transcription/voice verification in every feasible text-model scenario. They incur no SCX voice API charge in the implemented local path, but electricity, hardware allocation and hosting labour/capacity remain real costs. Include an explicit local-compute allowance if a total operating-cost estimate is shown. Prices cannot establish relative latency or equal task quality; measure those separately.

## User-supplied course activity rate card

After the public-site check, the user supplied a screenshot of section **4.4 Estimate request cost** on 4 November 2026. The source explicitly labels the prices **USD per one million tokens for this activity**. Saved unchanged as [course-model-pricing.png](../analysis/course-model-pricing.png).

| Model ID | Input USD / 1M | Output USD / 1M |
| --- | ---: | ---: |
| scx-gpt-oss-120b | 0.22 | 0.71 |
| scx-MiniMax-M2.7 | 0.62 | 2.30 |
| scx-Meta-Llama-3.3-70B-Instruct | 0.68 | 1.40 |
| scx-gemma-4-31B-it | 0.39 | 1.17 |

The simulation now uses these user-supplied course rates, superseding its hypothetical AUD prices. They do not establish a universal public retail quote or an actual invoice. Workload, retries and local hardware allocation still require assumptions or measurement. In particular Gemma costs more per input and output token than GPT-OSS on this card, so the current mix cannot be claimed to minimise text API costs.
