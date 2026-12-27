# Zero-cost evaluation feasibility

Checked 2026-12-27 against current official provider documentation. Budget: **$0; no paid calls, billing activation, or cloud provisioning authorized by this research.** No account or resource was created during this check.

**No end-to-end setup sufficient for all 29 tasks on two models is confirmed.** Codespaces plus Groq is a plausible constrained pilot, subject to account checks and substantial request-budget adaptation. This is not evidence that all 58 runs will finish or produce competitive results.

## GitHub Codespaces: potential host

Personal GitHub Free accounts include 120 core-hours and 15 GB-month per billing cycle. At eight cores, unused compute allowance buys at most 15 active hours, including setup and builds. With no valid payment method, GitHub blocks usage after the allowance is exhausted. Storage accumulates while a codespace exists. Organizations have no included free allowance. [Official billing documentation](https://docs.github.com/en/billing/concepts/product-billing/github-codespaces).

The official API documents an eight-core, 32 GiB RAM, 64 GiB storage machine. Its availability is account/repository dependent; this example does not establish availability for this user. [Machine API](https://docs.github.com/en/rest/codespaces/machines), [machine selection restrictions](https://docs.github.com/en/codespaces/customizing-your-codespace/changing-the-machine-type-for-your-codespace).

Before creating anything, check the user's personal-account eligibility, actual remaining compute/storage allowance, available eight-core machine, and absence of a payment method or another verified hard spending block. The project audit reports a maximum task requirement of six CPUs/16.25 GiB, so this machine class has plausible capacity. Nested Docker functionality, disk headroom, build time, and actual task runtime remain untested.

## Groq: potential restricted inference

Current published Free limits for each of `openai/gpt-oss-120b`, `openai/gpt-oss-20b`, and `qwen/qwen3.8-27b` are 10 requests/minute, 100 requests/day, 8,000 tokens/minute, and 200,000 tokens/day. Limits apply at organization level; account-specific limits can differ. Excess requests receive HTTP 429. Cached tokens do not count against these published rate limits. [Official limits](https://console.groq.com/docs/rate-limits).

The Free tier is distinct from the paid Developer tier; upgrading requires a payment method and enables usage billing. Confirm the actual account remains Free and do not upgrade. [Billing FAQ](https://console.groq.com/docs/billing-faqs).

**Provider training restriction verified:** the current Services Agreement, section 4.2, prohibits Groq from training or fine-tuning models on inputs/outputs unless the customer expressly permits or instructs it. Do not opt into such permission. This supports inference-only use under the dataset's no-training condition; it does not remove other dataset obligations. The agreement also requires users to be at least 18. [Current Services Agreement](https://console.groq.com/docs/legal/services-agreement).

Local tool calling is documented, including a GPT-OSS example. It runs tool execution in the client. [Official local tool-calling guide](https://console.groq.com/docs/tool-use/local-tool-calling).

The current harness's long-context settings do not fit this 8K-token/minute envelope without adaptation. A pilot would need tightly bounded request size including tool schemas, small outputs, aggressive context management, pacing, and checkpointed scheduling across quota resets. Merely waiting does not make an oversized request fit. Provider model/image compatibility and the evaluation judge must also be tested. There is no measured token/runtime forecast for all 58 runs, and no claimed score.

## Other checked options

**Cerebras:** no permanent free tier. Its current trial provides $5 of credits expiring after 30 days, requires a verified payment method before API access, and stops when credits run out. This is not a no-card route and has no demonstrated capacity for the full evaluation. [Official trial and limits](https://inference-docs.cerebras.ai/support/rate-limits).

**Google Cloud:** the $300/90-day trial does not automatically charge before a manual paid upgrade, but requires payment verification and creates a billing account. Current terms exclude Gemini platform/Vertex AI for trials started or upgraded on/after November 16, 2026, AI Studio Gemini API costs, and managed partner-model APIs from those credits. It is therefore not a verified combined compute/model solution and conflicts with the current no-new-billing-setup constraint. [Official trial conditions](https://docs.cloud.google.com/free/docs/free-cloud-features).

## Next permissible check

Read the existing GitHub account's Codespaces quota and machine availability, then the existing or explicitly authorized Free Groq account's limits and data settings. Do not add payment details, upgrade plans, or provision resources during this check. If those checks pass, scope a single capped pilot first; preserve the unrun disclosure until genuine evaluation artifacts exist.
