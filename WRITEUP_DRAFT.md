# PLE Evidence Loop: verify the artifact, then repair the defect

**Working draft — not ready for submission.** The current implementation passes 42 offline software tests, official configuration validation, and a fresh official Docker build. No PLE development task has been run, so its engineering accuracy and score–cost benefit remain unmeasured. The required experimental results must be added before submission.

**Evaluated submission commit:** pending. **Original implementation checkpoint:** `9d2c06c47ef1f7b456cde180dc588aba41df57ef`. **Project link:** [aryaman-n/ple-evidence-loop](https://github.com/aryaman-n/ple-evidence-loop) (private source checkpoint backed up; evaluated release and reviewer/public access pending). The checkpoint contains software and tests, not development-set artifacts; subsequent fixes are recorded in the repository history.

## Approach and architecture

PLE asks an agent to transform project files into usable engineering deliverables. Our hypothesis is that explicit acceptance criteria and a fresh review of the resulting files can improve reliability per unit of compute. That hypothesis is not yet validated.

PLE Evidence Loop wraps the official PLE `custom-openai` engine with three roles: an engineer, an independent reviewer, and a repair engineer. All roles use the single model declared for a run. The review is independent context, not an independent model or a guarantee of correctness.

The engineer inspects the task and its source files, identifies output paths, formats, tolerances, and feasibility constraints, then writes an initial deliverable early. It computes numerical results with code and records concrete sources and checks in a concise delivery manifest. The reviewer sees the task and manifest, independently opens the actual outputs, and returns a structured list of checks and defects. Blank, malformed, or uninspected reviews cannot pass. Repairs address the reported defects and are followed by another review while resources remain.

The official engine supplies streaming, model-signature preservation, API retry and context handling, and task MCP discovery. Our contribution is the phased control policy, acceptance-contract prompts, stricter review acceptance, bounded repair, and shared request/output-token accounting. The code retains Google's Apache-2.0 attribution. No third-party entrant implementation was used.

**Figure 1:** `media/architecture.png` shows the implemented control flow. The Media Gallery cover is `media/cover.png`.

## Insight and failure analysis

The central test is whether review improves the submitted artifacts enough to justify its cost. We will compare the full harness with verification disabled under a matched total resource ceiling, and separately disable the explicit acceptance contract. We will report regressions as well as improvements. A review that notices a defect but cannot finish repairing it is a failure to deliver, even if its diagnosis is accurate.

Local software testing already exposed concrete delivery risks. Cancellation during a repair could replace a completed delivery manifest with unfinished progress text. The controller now retains completed worker/repair answers separately, and regression tests confirm that reviewer output and interrupted repair narration cannot overwrite them. A second edge case appeared when adding image inspection to a full MCP tool list: it could exceed the provider's tool-count limit. Reserving the image-tool slot before selecting direct tools or catalog lookup fixes that boundary. We also corrected multimodal message conversion for the Responses API and removed raw exception bodies from diagnostics. These are verified software fixes, not measured PLE score improvements.

Failure labels will come from inspection of actual outputs and grader evidence: input extraction, unsupported assumptions or standards, units and arithmetic, constraint violations, output format or path, tool/API failure, and unfinished work. Unrun or ungraded tasks will be identified separately. Labels will not be inferred from task names. No failure distribution is available yet.

**Figure 2, pending:** failure breakdown across all 29 dev tasks, including coverage and unresolved cases.

## Engineering reasoning

The acceptance contract asks for traceable inputs, explicit assumptions, executable calculations, and checks of units, signs, limiting cases, and hard constraints before optimizing a design. The reviewer must reopen outputs with appropriate parsers and recompute decisive quantities. Evidence references may be drawing pages, spreadsheet cells, CAD object IDs, or tool results.

Before submission, this section needs a concrete dev-task case study: the governing requirements, what the agent actually delivered, one numerical or geometric verification, the observed defect and repair, and the final grader outcome. Compare that evidence with a documented licensed-engineer workflow. No licensed-engineer review has occurred, and none is implied by the role prompts.

Direct file writes are removed from the reviewer's tool set, and MCP access is limited to tools marked read-only. Bash remains available for calculation and inspection; its non-mutating behavior is instructed rather than enforced by an operating-system sandbox. Correlated model errors and incomplete source extraction remain limitations.

## Cross-model generalizability

The runtime accepts evaluator-provided model credentials and uses one declared model per task. The current provisional Stage 2 target is `google-cloud/gemini-4-neon`, supported on the live competition page. This selection is not the result of a measured comparison.

The experiment plan prioritizes all 29 dev tasks on two model families. Record exact model identifiers, reasoning settings, request ceilings, judge model, kit commit, dataset commit, and run dates. Local models and judges are allowed by the competition, but results from a different judge must be labeled and are not interchangeable with official scores. A comparison table will be inserted only after both runs have actual results.

## Efficiency and scaling

A shared governor bounds attempted model calls and requested output tokens across work, review, repair, retries, and compaction. Failed streams without usage retain their full output reservation. Provider-reported usage from unfinished streams is retained; an omission in that accounting was fixed and covered by two regression tests. Input-token control uses observed usage and therefore is not a hard billing limit. Separate phase clocks and a final-response reserve prevent an individual phase from consuming the entire task deadline.

The current development spending limit is **$0 total**, superseding the earlier $500 authorization. No paid resources have been used. The plan in `research/EXPERIMENT_PLAN.md` permits free local work and makes live evaluation conditional on verified free model/judge access and adequate free compute. Token caps alone cannot guarantee zero charges.

**Figure 3, pending:** dev score against reported tokens or runtime for matched task coverage. Dollar costs will be shown only with documented applicable prices and explicit treatment of judge and infrastructure charges. No accuracy plateau or headroom estimate can be supported before those runs.

## Reproduction and current evidence

| Evidence | Observed status |
|---|---|
| Offline unit and protocol integration tests | 42 passed currently; synthetic inputs and in-memory model/WebSocket transports; earlier checkpoint passed 34 |
| Official configuration validation | Passed |
| Official Docker build | Current code passed; 115 MiB bundle |
| Full official `kit check` | Stops at missing model endpoint configuration |
| Development tasks evaluated | 0 of 29; no benchmark mean available |
| Two-model comparison and score–cost/failure figures | Not available |

The tests exercise control flow, protocol framing, streamed tool calls, usage accounting, cancellation, review/repair behavior, and analysis calculations. They do not measure engineering accuracy or live-provider compatibility. Full official smoke, MCP, cancellation, and artifact checks remain pending a working free endpoint and generated artifacts. Hugging Face dataset access and official OAuth CLI authentication are complete. The pinned private dataset archive is complete and verified, preserving case-sensitive paths for extraction on Linux. An included-quota Linux Codespace was prepared with local Docker and the unchanged pilot task; official local-Docker preflight and a local-only pilot build passed (115 MiB bundle). No model was called; this is not competition-readiness evidence. Codespace shutdown is verified. Groq Free status and quotas are confirmed, but API credential creation is pending. No model call or valid PLE score exists.

Run the official kit, generate unpacked `artifacts/` with `eval/run.py`, validate and regrade them, and commit the harness and matching artifacts together. The final write-up must contain the repository URL and its exact 40-character release SHA. No fabricated artifacts or synthetic test results will be presented as development-set evidence.

Sources: [competition requirements](https://www.kaggle.com/competitions/physical-engineerings-last-exam/overview), [official kit](https://github.com/google-research/ple), [protocol](https://github.com/google-research/ple/blob/main/docs/protocol.md), [artifact contract](https://github.com/google-research/ple/blob/main/docs/artifacts.md), [dataset](https://huggingface.co/datasets/google/physical-engineerings-last-exam).

AI tools assisted implementation, testing, review, and drafting. Upstream code attribution is retained in `NOTICE`; measured checks are distinguished from unperformed experiments. This disclosure does not replace the participant's responsibility for accuracy, originality, rights, and compliance.

Documentation license: CC BY 4.0.
