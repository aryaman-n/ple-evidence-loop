# Zero-cost evaluation feasibility

Checked 2026-12-27 against current official provider documentation. Budget: **$0; no paid calls, billing activation, or cloud provisioning authorized by this research.** No account or resource was created during this check.

**No end-to-end setup sufficient for all 29 tasks on two models is confirmed.** Codespaces plus Groq is a plausible constrained pilot. GitHub account/quota checks are complete; free-model access and actual request/runtime behavior are not yet verified. This is not evidence that all 58 runs will finish or produce competitive results.

## GitHub Codespaces: verified offered capacity

The live browser account is **`aryaman-n`** on GitHub Free. The connector account `hades-02` is a different account; use the browser account for compute. The account shows **120 unused included core-hours and 15 GB-month storage**, with an explicit **Codespaces $0 budget and “Usage blocked”**. No Codespace or other resource has been started. These are observed account facts, not inferences from the general plan description.

The account offers **2 cores / 8 GB RAM / 32 GB disk** and **4 cores / 16 GB RAM / 32 GB disk**. No 8-core choice was shown. At four cores, 120 core-hours is at most 30 running hours arithmetically, including setup and builds. Storage continues accumulating while a codespace exists. Preserve the $0 block and recheck available allowance before starting; do not enable paid overages. [Official billing documentation](https://docs.github.com/en/billing/concepts/product-billing/github-codespaces), [machine selection restrictions](https://docs.github.com/en/codespaces/customizing-your-codespace/changing-the-machine-type-for-your-codespace).

**Prefer the 4-core machine for a first `data-center-site-model` pilot.** Verified task metadata declares 2 task CPUs / 4096 MiB; serving and egress add caps of 2 CPUs / 4.25 GiB, totaling a conservative **4 CPUs / 8.25 GiB** envelope. Among the programmatically graded tasks within this envelope, it has the shortest instruction (3,738 characters) and smallest environment inventory (7 files / 26,559 bytes). Its grader does not need a model judge. These observations identify a modest first launch, not a claim of low engineering difficulty or model competence.

### Capacity guidance versus enforced limits

The largest task-plus-serving caps sum to 6 CPUs / 16.25 GiB, and the official evaluation guide recommends capacity for that stack. However, **caps are not reservations**: the inspected kit's `default_trials()` uses the sum to estimate concurrency, then clamps to at least one. `preflight()` checks Harbor and local Docker availability, without an aggregate CPU/RAM admission test. Separate containers may consume less than their caps. The builder also caps its own resources to the local daemon. [Official evaluator source](https://github.com/google-research/ple/blob/main/eval/run.py), [serving limits](https://github.com/google-research/ple/blob/main/kit/stack.py), [builder limits](https://github.com/google-research/ple/blob/main/kit/build.py), [Docker resource semantics](https://docs.docker.com/engine/containers/resource_constraints/).

Therefore a 4-core / 16 GB host can **potentially attempt larger tasks sequentially with declarations unchanged**; the aggregate 6-CPU / 16.25-GiB sum is not by itself an upfront kit rejection or an automatic invalidity rule. Actual Docker/cgroup behavior, host overhead, peak memory, disk, OOM and CPU contention remain untested. Timed scores may differ on constrained hardware. Do not lower task resource declarations or present local timings as equivalent to official infrastructure without evidence. [Official evaluation guidance](https://github.com/google-research/ple/blob/main/eval/README.md).

The current Mac's Docker allocation of about 3.83 GiB is a much poorer fit against the declared caps, but this is also a capacity concern rather than a source-proven formal prohibition. Retain the Mac for software work. Nested Docker functionality and actual free space on the offered Codespace still require testing; a 32 GB disk does not guarantee all benchmark images can coexist. The complete two-model evaluation is not established as feasible.

## Groq: potential restricted inference

Current published Free limits for each of `openai/gpt-oss-120b`, `openai/gpt-oss-20b`, and `qwen/qwen3.8-27b` are 10 requests/minute, 100 requests/day, 8,000 tokens/minute, and 200,000 tokens/day. Limits apply at organization level; account-specific limits can differ. Excess requests receive HTTP 429. Cached tokens do not count against these published rate limits. [Official limits](https://console.groq.com/docs/rate-limits).

The Free tier is distinct from the paid Developer tier; upgrading requires a payment method and enables usage billing. Confirm the actual account remains Free and do not upgrade. [Billing FAQ](https://console.groq.com/docs/billing-faqs).

**Provider training restriction verified:** the current Services Agreement, section 4.2, prohibits Groq from training or fine-tuning models on inputs/outputs unless the customer expressly permits or instructs it. Do not opt into such permission. This supports inference-only use under the dataset's no-training condition; it does not remove other dataset obligations. The agreement also requires users to be at least 18. [Current Services Agreement](https://console.groq.com/docs/legal/services-agreement).

Local tool calling is documented, including a GPT-OSS example. It runs tool execution in the client. [Official local tool-calling guide](https://console.groq.com/docs/tool-use/local-tool-calling).

The baseline harness's long-context settings require adaptation for this 8K-token/minute envelope. An optional [local pilot profile](../profiles/README.md) has been prepared with smaller requests/outputs and pacing; its checks are offline, not proof of provider acceptance. Live validation still needs request sizing including tool schemas, context management, pacing, and scheduling across quota resets. Merely waiting does not make an oversized request fit. Provider model/image compatibility and the evaluation judge must also be tested. There is no measured token/runtime forecast for all 58 runs, and no claimed score.

## Other checked options

**Cerebras:** no permanent free tier. Its current trial provides $5 of credits expiring after 30 days, requires a verified payment method before API access, and stops when credits run out. This is not a no-card route and has no demonstrated capacity for the full evaluation. [Official trial and limits](https://inference-docs.cerebras.ai/support/rate-limits).

**Google Cloud:** the $300/90-day trial does not automatically charge before a manual paid upgrade, but requires payment verification and creates a billing account. Current terms exclude Gemini platform/Vertex AI for trials started or upgraded on/after November 16, 2026, AI Studio Gemini API costs, and managed partner-model APIs from those credits. It is therefore not a verified combined compute/model solution and conflicts with the current no-new-billing-setup constraint. [Official trial conditions](https://docs.cloud.google.com/free/docs/free-cloud-features).

## Next permissible check

GitHub quota, machine availability and the explicit $0 blocking budget are verified. Next check the existing or explicitly authorized Free Groq account's actual limits, model access and data settings, then validate the local pilot request profile. Do not add payment details or upgrade plans. Start with one programmatically graded task only after free access and usable Docker/disk resources are confirmed; preserve the no-evaluation disclosure until genuine artifacts exist. No resource or model call has been started by this feasibility review.
