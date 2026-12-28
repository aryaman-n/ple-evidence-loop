# Initial development pilot results

Snapshot: 2026-12-27, after recovery wind32 completed on frozen `cc6cc83bed6cdac0970a38e3b7b15546374e92a1`. Seven runs measured 0.0; GPT16 remains separately unmeasured after grading failure. Distinct measured coverage is GPT 2/29 and Qwen 1/29 across different profiles, not a frozen full comparison. Wind's paired control remains staged/hash-verified and unrun. Completed wind32 runtime `813788b1bef2343ae43244c19c21cd988d13c1b2` passed 78 offline tests, official validation, and local build (115 MiB / 120,643,723 bytes, 41 seconds). Its reviewer restriction was exercised by the completed sponsored-alias wind32 profile, which also scored zero. Multiple settings changed, so no causal benefit is established. Subsequent recovery runtime `cc6cc83bed6cdac0970a38e3b7b15546374e92a1` passes 85 standalone tests and official configuration validation; independent focused review passed 21 tests. The working tree has 87 tests including two reporting additions; its latest full suite passed in 7.328 seconds. Its official local build status is pending; its completed recovery trial also measured zero. The private 71c2026 proxy check finished: build/model/listen/smoke/cancel passed, but ready=false because artifacts were missing. Files and MCP checks warned; this is not a full-check pass or final readiness. Main entry artifact import/review is accepted with missing-task and changed-harness warnings; final committed release, kit check and submission remain pending.

## Provenance and scope

| Item | Value |
|---|---|
| Baseline source commit | `2d47672342a0211f5244ecd9e2058eb6a6edef7a` |
| Qwen r2 source commit | `d7a45d6b57bb26471b88a3a249cd9782b866533d` |
| Frozen wind runtime | `71c20263ff44390b6f59213552cc52555caa49e5` |
| Completed wind32 runtime | `813788b1bef2343ae43244c19c21cd988d13c1b2` |
| Completed recovery runtime | `cc6cc83bed6cdac0970a38e3b7b15546374e92a1` |
| Intermediate diagnostic-only revision | `7757061a38179c7506e314050307ede168386571` |
| Official kit commit | `40357c967e22240509792623c54ffd4a61e044d3` |
| Dataset revision | `a10b6d1b56534e2b029615b9df903e13d0a20ad7` |
| Task subset SHA-256 | `30abff7ee4c6bcf25fff4fa608cf34885086068957c8bcb5d5807c98d8c55377` |
| Selected task | `data-center-site-model` |
| Provider and host | Groq Free; included-quota Linux Codespace with local Docker |
| Spending authorization | Hard $0; no paid resources used |

The pilots used constrained profiles and unchanged tasks, not the declared Stage 2 model. The intermediate diagnostic-only revision 7757061 passed 63 offline tests and its official local build (115 MiB, reported 30 seconds). Completed 813788b passed 78 tests and official validation/build (115 MiB, reported 41 seconds). Frozen 71c2026 passed 59 tests, official configuration validation, credential scan, and a 115 MiB local build (reported 30 seconds), and its private-repository push is verified. It reserves two final-review calls, gives final review remaining calls, and avoids repair without recheck capacity (24-call test: 15+4+2+3). The completed wind run exercised this runtime, but the unrun control prevents a matched review-benefit estimate. Optional hints remain default-off and unbenchmarked.

## Observed baseline results

| Metric | GPT-OSS 120B | Qwen3.8 27B |
|---|---:|---:|
| Exact model identifier | `openai/gpt-oss-120b` | `qwen/qwen3.8-27b` |
| Measured tasks / expected | 1 / 29 | 1 / 29 |
| Selected-task score | 0.0 | 0.0 |
| Recorded agent seconds | 68 | 68 |
| Launch wall seconds, including setup/grading | 272.138 | 185.615 |
| Reported input tokens | 1,430 | 1,806 |
| Reported output tokens | 84 | 196 |
| Attempted model calls | 2 | 2 |
| Unmetered calls | 1 | 1 |
| Launch exit code | 1 | 1 |

The GPT pilot ran from 15:47:10 to 15:51:42 UTC; Qwen ran from 15:54:09 to 15:57:14 UTC on 2026-12-27. The official selected-task result records mark each score as measured. Both pilots stopped on a model API failure after successful tool use, rather than exhausting the configured budget. This supports a delivery/API failure label, not a diagnosis of engineering reasoning quality.

The usage of each unmetered call is **unknown, not zero**. Reported tokens are therefore incomplete; neither provider cost nor complete usage can be reconstructed from them. Agent seconds exclude setup and grading. Synthetic probes are separate and are not added to benchmark tokens. The other 28 tasks per model remain unmeasured. The collector's missing-as-zero aggregate is not presented as a measured 29-task benchmark mean.

## Corrected Qwen r2 benchmark

The rerun used `qwen/qwen3.8-27b` on the same task from 16:01:14 to 16:10:48 UTC, with source `d7a45d6b57bb26471b88a3a249cd9782b866533d`.

| Metric | Observed value |
|---|---:|
| Measured tasks / expected | 1 / 29 |
| Selected-task score | 0.0 |
| Recorded agent seconds | 460 |
| Command wall seconds, including setup/grading | 574.371 |
| Reported input / output tokens | 29,437 / 911 |
| Attempted / unmetered calls | 8 / 0 |
| Tool observations | 9 |
| Executable observations | 7; all exited 0 |
| File reads | 2; both successful |
| Launch exit code | 1 |

The stop reason was the **phase request limit**. No repeated identical tool failures were observed. Successful tool execution does not prove deliverable completeness, valid artifact formatting, or engineering correctness; the score remained 0.0. This repeated task does not expand coverage beyond 1/29 for Qwen. No matched comparison isolates the effect of the serialization change from additional successful model calls or resource consumption.

## Qwen 16-call-profile comparison: measured zero, API stop

The `qwen/qwen3.8-27b` comparison used source `d6b435642271bce0d70e087ad8a484c6e7c9018f` and the same site task. It ran from 16:55:24.934935 to 17:06:03.413512 UTC on 2026-12-27. The official result is measured=true, kind=ok, score 0.0, with 1/29 measured coverage.

| Metric | Recorded value |
|---|---:|
| Agent seconds | 460 |
| Command wall seconds | 638.479 |
| Input / output tokens | 24,465 / 840 |
| Calls / unmetered calls | 8 / 1 |
| Tool observations | 8 |
| Launch exit code | 1 |

The stop reason was a model API failure, not the 16-call ceiling. The sanitized class is `StreamBadRequest`; HTTP status is absent and the error code unclassified, so no exact HTTP status or root cause is asserted. The unmetered request's usage is unknown, not zero, and recorded token totals are incomplete. The launch wrapper records credential removal. This attempt did not reach 16 calls, improve the measured score, or establish how a completed 16-call run would perform. It is distinct from Qwen r2's phase-limit stop and GPT16's unmeasured grader failure.

## GPT 16-call-profile attempt: unmeasured

The later `openai/gpt-oss-120b` attempt used committed runtime `d6b435642271bce0d70e087ad8a484c6e7c9018f`, a 16-call ceiling, and the same task/kit/dataset. It ran from 16:37:55 to 16:41:19 UTC. The official outcome is **measured=false, checks failed**: no valid score, metrics, or reward were produced. This run has 0/29 measured coverage and an unknown measured-only mean; the collector's missing-as-zero aggregate is not a measured zero score. Earlier measured coverage remains one distinct task per model.

| Metric | Recorded value |
|---|---:|
| Model calls | 2 |
| Input / output tokens | 3,340 / 515 |
| Agent seconds | 69 |
| Command wall seconds | 203.881 |
| Command exit code | 1 |

The verifier raised `TypeError: Object of type entity_instance is not JSON serializable` while encoding its JSON report. Harbor then reported `RewardFileNotFoundError`. An artifact-triggered serialization problem is plausible; dependency/environment incompatibility is not excluded. Neither the exception nor the absent reward establishes artifact correctness or a hypothetical score. The three earlier runs were measured zero with the same recorded task subset and kit, so this is not evidence of a universal initial setup failure.

The operator's bounded tool audit found one successful `write_file` producing a 746-byte `submission/model.ifc`, and no input reads, executable commands, MCP calls, parsing, or reopening. Final validity/feasibility claims lacked tool evidence. This is a supported verification-process failure, separate from the grader error; it is not a substitute engineering grade.

Qwen16 and wind review24r2 have finished as recorded here. Wind control remains staged/hash-verified and unrun; older d6 packages remain frozen/unrun. Optional request-budget hints are committed/default-off and have no benchmark result. Preserve the original attempts; do not repair a grader report into a purported score. The official regrade path handles judge failures; this checks failure needs a new task trial for supported official remeasurement.

## Wind review24r2: measured zero

The `openai/gpt-oss-120b` review profile ran `wind-diaphragm-shear` on frozen source `71c20263ff44390b6f59213552cc52555caa49e5`, with a 24-call ceiling. Its task-subset SHA-256 is `517f41ebca042f1bd38b839a8e18f3563ed829b2df9ec8f714d50932db3b4757`; kit/dataset revisions match the earlier records. Start: 17:06:27.788656 UTC; end: 17:30:40.085485 UTC. Official outcome: measured=true, score 0.0, kind=ok, 1/29 measured for this run.

| Metric | Recorded value |
|---|---:|
| Agent seconds | 1,239 |
| Command wall seconds | 1,452.297 |
| Input tokens, including cache | 60,573 |
| Cached-input subset | 37,120 |
| Output tokens | 1,737 |
| Calls / unmetered calls | 19 / 2 |
| Launch exit code | 0 |

Cache is already included in input: do not add it again. Both unmetered requests have unknown usage, so reported tokens are incomplete. Credential removal is recorded as true. A zero launch exit code is not an engineering success: the measured task score is zero.

The worker stopped on an API failure before tools. The first reviewer completed with one observation. Repair stopped on an API failure after seven observations. Final review stopped at the input-token limit after five observations. The 60,000 observed-input threshold is soft: a request can cross it, as shown by 60,573 recorded input tokens. These events evidence phase execution and resource stopping, not artifact correctness or review benefit.

The matched control remains unrun. No causal reviewer improvement, completed 24-call outcome, or cross-model comparison follows. A bounded observation/manifest audit confirms collection of required `output/submission.zip` with status=ok. The original ZIP was subsequently recovered unchanged: 19,751 bytes, Git blob SHA-1 `29131f590d27c3a9ad593b9482442a5946d33987` matching the manifest, five members totaling 51,292 uncompressed bytes, and passing CRC checks. `calculations.pdf` is zero bytes and `design_basis.md` is 15 bytes; the other members are two XLSX files and a DXF. These observations verify archive structure and expose incomplete deliverable content, not engineering validity of the workbooks or drawing. No archive member was modified. The newer 7757061 diagnostic patch cannot be credited with this frozen run. Sanitized evidence is in `validation/wind-review24-r2-evidence-001/`.

The audit in `validation/WIND_ARTIFACT_AUDIT.md` counted 15 tool results: 14 executions and one read. Twelve executions exited 0; two exited 1 (missing copy source and missing output directory). Actual final-review command arguments confirm ZIP creation/update, two redirected `printf` writes, and another ZIP update. One write used an empty format string; the recovered calculation PDF is empty. Thus the nominally read-only reviewer performed writes and packaging. The original reviewer verdict remains uninspected; its single archive-listing tool result does not establish that it identified the official defect.

Authorized official format feedback is `parse_ok=false`, with the category “required schedule sheets are empty” and no scenario results. This is a supported schedule-completeness rejection. The feedback does not attribute rejection to the ZIP's `output/` prefix or the separately observed empty PDF. No ZIP member contents, target values, grader code, solutions, or model thoughts were read. Output files remain unchanged. Reviewer benefit remains unmeasured. Subsequent runtime 813788b removes arbitrary shell/write/edit tools from the reviewer and rejects them at dispatch. Fixed read-only file/directory/ZIP inspection, bounded UTF-8/member reads, and scalar arithmetic replace shell access; file reads, images, and provider-declared read-only MCP remain. This is not an OS-wide sandbox, and MCP declarations are trusted. Unsupported PDF/Office/IFC/CAD validation remains incomplete. The restriction was later exercised in wind32, which scored zero under a different profile. This does not isolate its effect or change this historical run.

## Sponsored-alias wind32: measured zero on frozen 813788b

Run `sponsored-wind32-001` used source `813788b1bef2343ae43244c19c21cd988d13c1b2`, declaring `google-cloud/gpt-oss-120b` through a local proxy to the exact Groq Free `openai/gpt-oss-120b`. This routing disclosure is not evidence of equivalence to the competition gateway. Kit/dataset and wind subset are unchanged. Start: 2026-12-27T19:06:29.773223+00:00; end: 19:22:44.508752+00:00. Official outcome: measured=true, kind=ok, score 0.0, 1/29 measured for this run. Repeating wind leaves distinct coverage at GPT 2/29 and Qwen 1/29.

| Metric | Recorded value |
|---|---:|
| Agent / command wall seconds | 655 / 974.736 |
| Input tokens, including cache | 31,984 |
| Cached-input subset | 15,616 |
| Output / input-plus-output tokens | 1,031 / 33,015 |
| Harness attempts / actual proxy attempts | 11 / 11, not summed |
| Unmetered harness attempts | 1 |
| Exit code / quota-429 latch | 0 / no latch |

The unmetered request has unknown usage, so 33,015 is a lower bound. Cache is not added twice; output accounting/reservations of 3,079 are not observed output. The wrapper confirms two credentials removed, three process groups stopped, and absence of new residual containers. Cleanup success does not establish engineering success.

The worker stopped before any tool observations with `StreamBadRequest`, `http_status=null`, and allowlisted `error_code=tool_use_failed`. No HTTP status or malformed-argument semantics is inferred. First review completed with zero observations, repair with four, and final review with three. The final controller annotation was “incomplete or defects remain.” No phase stopped on a call/input/output/time limit. Zero review observations could not satisfy the verified-pass gate, but no reviewer text was inspected and no claim is made about which official defects it recognized.

Official format feedback is `parse_ok=false`, with zero scenarios: `constraint_register.xlsx`, `calculations.pdf`, and `design_basis.md` were missing; `lateral_schedule.xlsx` was rejected as “not a zip file.” This is delivery/format failure before scenario evaluation, not a numerical engineering result.

The original export was recovered unchanged. The 410-byte ZIP has two members: an XLSX of 28 bytes and a DXF of 26 bytes. Its CRC checks pass; that does not establish valid spreadsheet/CAD contents. Manifest Git blob: `65727f966b4af49e7f02805be1748995366eba7f`. The bounded diagnosis is `validation/SPONSORED_WIND32_DIAGNOSTICS.md`; the operator separately verified recovered bytes/ZIP inventory. No output was edited, and no private grader, target solution, or model reasoning was inspected for this report.

The source/profile differs from review24r2 in multiple ways, including reviewer tools and limits (32 calls, 120,000 observed-input soft threshold, 2,400 seconds). Neither the repeated zero nor lower reported tokens establishes a recovery/reviewer improvement. The matched control remains unrun. Runtime 813 had 78 historical tests. Recovery commit `cc6cc83bed6cdac0970a38e3b7b15546374e92a1` has 85 standalone tests; the working tree has 87 including two reporting additions. Independent review passed 21 focused tests and official configuration validation passed. Its later matched-budget recovery trial is recorded below; the completed zero and worker progress do not establish an accuracy benefit.

The updated private ledger `validation/FREE_USAGE_LEDGER_WIND32_001.json` counts completed evidence once: GPT 64 observed attempts, 111,956 input, 3,983 output, 15 unmetered; Qwen 22 / 57,218 / 2,049 / 2. These are observed lower bounds, not remaining quota or billing. Prior proxy reconciliation and the synthetic MCP probe remain included once.

## Recovery wind32: completed measured zero

`recovery-wind32-001` ran frozen `cc6cc83bed6cdac0970a38e3b7b15546374e92a1` with the same wind task, kit/dataset, 32-call profile and locally routed sponsored model alias. The actual model remained Groq Free `openai/gpt-oss-120b`; no competition-gateway equivalence is asserted. Start: 2026-12-27T19:36:46.338614+00:00; end: 19:51:16.392750+00:00. The official result is measured=true, kind=ok, score 0.0. Coverage remains GPT 2/29 and Qwen 1/29 across mixed profiles.

| Metric | Recorded value |
|---|---:|
| Agent / command wall seconds | 655 / 870.054 |
| Input tokens, including cache | 25,091 |
| Cached-input subset | 17,152 |
| Output / input-plus-output tokens | 1,254 / 26,345 |
| Harness / proxy upstream attempts | 11 / 11, not summed |
| Unmetered harness attempts | 3 |
| Wrapper status / exit code | finished / 0 |

The token sum is a lower bound; three requests have unknown usage, not zero. Cache is already included in input. These task totals exclude probes and judging. The new ledger `validation/FREE_USAGE_LEDGER_RECOVERY_WIND32_001.json` records GPT 75 observed attempts, 137,047 input, 5,237 output and 18 unmetered; Qwen remains 22 / 57,218 / 2,049 / 2. These are lower bounds, not remaining quota, accepted-request counts or billing.

Worker completed with two observations after a bounded tool-use-failure recovery at call 1. First review completed with zero observations. Repair recorded a recovery at call 6, then stopped on another `StreamBadRequest` with null HTTP status and `tool_use_failed`, after one observation. Final review completed with two observations. These fixed fields establish worker progress after recovery, not a score improvement or specific reviewer diagnosis. This single matched-budget retry still scored zero; no statistical or causal reliability gain is established.

Official format feedback is `parse_ok=false`, no scenarios: both schedule and constraint-register XLSX files were rejected as “not a zip file.” The unchanged recovered ZIP is 850 bytes and passes CRC checks, but all five members are zero bytes: `lateral_schedule.xlsx`, `diaphragm_plan.dxf`, `constraint_register.xlsx`, `calculations.pdf`, and `design_basis.md`. Its SHA-256 is `2b5445878b204a663ca332c69ea80f86b2db31ca5601beaa5143c867cc19e5bf`; bounded metadata is in `validation/RECOVERY_WIND32_ZIP_METADATA.json`. No member contents were decoded or modified. This direct artifact inventory is distinct from the official feedback, which specifically rejects the two XLSX files. Archive integrity does not establish usable document contents or engineering quality. The immutable bounded audit is `validation/RECOVERY_WIND32_DIAGNOSTICS.md`, and sanitized numeric evidence is `validation/recovery-wind32-001-evidence/pilot-evidence.json`.

The local launcher's progress stream stopped updating after 91 seconds. The operator directly verified that the remote job subsequently finished, then interrupted the stalled local transport. This was a **completed measured trial**, not an interrupted or unmeasured benchmark. Wrapper metadata confirms two credentials removed, three process groups stopped, and absence of new residual containers. Cleanup does not establish engineering success.

## Official technical artifact review of the frozen wind32 export

The official importer and artifact reviewer were run on a private temporary entry matching exact frozen 813788b. Import and both full/optional-trajectory-omitted reviews exited 0 and reported accepted=true: one usable task, 28 missing, no problems, manifest ok, dev set/harness same, and no edited files. Original exported deliverable bytes and modes stayed unchanged. The official importer refreshed its own manifest creation time; the derived no-trajectory copy retains that manifest byte-for-byte and omits only the optional, ungraded trajectory. No model or regrade was run.

This proves technical packaging acceptance for the private frozen entry, not engineering validity or positive score. Wind32 remains measured 0.0. That private frozen review is historical and distinct from the later main-entry recovery-artifact import described below. Final kit readiness and submission remain separate. The allowed sponsored-model switch after local generation must be disclosed; it does not turn the local Groq trial into a Neon result. Sanitized evidence: `validation/wind32-official-artifacts-review-001/summary.json` and `IMPORT_STEPS.md`.

## Main-entry official import of the recovery export

The official importer and reviewer subsequently accepted the unchanged recovery export into main `ple-entry/artifacts`: exit 0, accepted=true, one usable task, 28 missing, no problems, manifest ok, dev set same, and edited files `[]`. The imported ZIP is the unchanged 850-byte archive above, accompanied by the unchanged 473-byte final message. The optional ungraded trajectory remains private and is omitted from publication. The official importer refreshed its manifest creation field; no deliverable was repaired and no regrade ran.

The review correctly warns that the main entry changed since generation: the export came from `ple-wind32-recovery-r1`, frozen `cc6cc83`, declared GPT-OSS through the disclosed Groq route, while the current main profile targets Neon and includes subsequent documentation. Harness provenance is therefore `changed`, not `same`. Missing tasks and this warning are preserved. Technical acceptance does not establish a positive score, valid native documents, or reproduction on Neon. The artifact folder is not yet committed. Safe receipt: `validation/main-entry-artifacts-import-recovery-001/summary.json` and `IMPORT_STEPS.md`.

## Bounded audit of the original GPT16 artifact

The original `submission/model.ifc` was recovered and inspected without modification. It is 746 bytes, SHA-256 `36da38bb2834219524a2c7444ea444fb856a2877b689f402dcbbb580aa48c626`. The complete lexical inventory contains nine data records: one `IFCPROJECT`, one `IFCSITE`, two `IFCBUILDING`, and five authorship/application metadata records. Its header declares IFC4.

The inventory contains no geometric representations, placements, coordinate-system entities, unit definitions/assignments, `IFCREL` relationships, property sets, or element quantities. All numeric references resolve to declared record IDs, but this does not establish correct target types, attribute positions, cardinalities, or values. The project/site/building records repeat the same first quoted identifier value; formal identifier validation remains outstanding.

Consequently, the file provides no represented geometry or units from which to calculate footprints, dimensions, areas, clearances, overlaps, or placement relationships. The final response's parsing, validity, and feasibility claims are unsupported by the recorded single write and this bounded audit. Successful artifact collection establishes delivery only.

The method was text inspection, not an IFC parser or EXPRESS validation. Neither available local Python had `ifcopenshell`, and `IfcConvert` was unavailable. **No schema-valid or schema-invalid conclusion is made.** The audit did not read the task prompt, source requirements, grader, hidden solution, or model reasoning, and did not modify the artifact. Its result is an unsupported completion/verification finding, not a task-specific grade or a repaired submission. The original error and unmeasured score status remain unchanged.

The sanitized method and inventory are in workspace `validation/GPT16_ARTIFACT_AUDIT.md`. This case supports comparing file delivery with professional validation steps; it does not demonstrate that the proposed reviewer can repair the defect.

## Compatibility diagnosis: established and unresolved

| Separate synthetic check | Observed outcome |
|---|---|
| GPT-OSS assistant history with `reasoning_content` | HTTP 400; diagnostic flags identify an unknown field |
| GPT-OSS assistant history with `reasoning` | HTTP 200; 183 reported tokens |
| Corrected real-engine Qwen tool round trip | Two HTTP 200 responses; 745 input + 41 output = 786 reported tokens; no unmetered call |
| Historical GPT-OSS r2 actual-engine tool round trip | First request HTTP 200; second HTTP 400; 204 reported tokens from the first request, one unmetered call |
| GPT-OSS r3 actual-engine tool round trip | Passed after excluding response-only `channel`; two HTTP 200 responses; 368 input + 45 output = 413 reported tokens; no unmetered call |

The field-level test establishes a serialization incompatibility. The adapter now uses Groq's accepted `reasoning` field and excludes response-only tool-call `channel` from request history. The later GPT r3 two-turn actual-engine probe passes. These results do **not** prove the exact historical pilot failures: the original diagnostics did not record their error details.

The probes use the actual engine but synthetic content. Successful tool round trips do not prove large-context acceptance, image support, engineering correctness, or benchmark success. Probe usage remains separate from task-run totals.

A later synthetic MCP probe on current 813788b passed four HTTP-200 requests under the original local proxy policy: 4,889 input, 139 output, no cache or unmetered requests, and 195.62 seconds. It initialized/listed the memory bridge, made one MCP tool call, and wrote the correct in-memory file once, without reopening it. This verifies that limited synthetic path, not actual Docker/proxy execution, the multiphase controller, general MCP compatibility, or a benchmark score. Evidence: workspace `validation/groq-mcp-gpt-001.json`.

## Completed private official proxy check

A separate compatibility check used a private sponsored-name candidate derived from frozen 71c2026. Start: 17:35:27 UTC; end: 17:53:04 UTC; wall time 1,057.687 seconds; exit code 0. It finished before the older Codespace stopped; stalled local transport initially hid completion.

- PASS: build, model, listen, smoke, cancellation.
- WARN: files, because the private candidate was uncommitted; MCP, because `mcp.txt` was missing after 13 task HTTP requests; artifacts, because no artifacts were present.
- Final status: `ready=false`, unready reason `artifacts`. **Not a full-check pass or ready-to-submit result.**

The proxy made 16 upstream model requests. Both remote credential files were removed. This is compatibility evidence, not a new benchmark score or sponsored-model accuracy evidence; final model selection is unchanged. The newer diagnostics and committed reviewer restriction did not affect this frozen check.

Usage reconciliation counts the 16 actual upstream attempts once, excluding the 5 smoke and 13 MCP task HTTP requests. Smoke/MCP top-level usage contributes 8,510 input and 302 output tokens. Eight attempts have no recorded usage, inferred from the upstream total minus eight metered harness attempts; model/cancel token usage and exact attribution remain unknown. Repeated display/log telemetry is not added again. These are lower bounds, not billing or remaining quota; the private workspace ledger retains source hashes.

## Evidence handling and next analysis

This report uses sanitized numeric records from workspace `validation/site-pilot-evidence-001/`, `validation/qwen-site-pilot-evidence-001/`, and `validation/qwen-site-pilot-evidence-r2-001/`, `validation/free-pilot-site-16-001-evidence/` (sanitized collector records and bounded diagnosis), `validation/qwen-site-pilot-evidence-16-001/`, and `validation/wind-review24-r2-evidence-001/`, plus `groq-message-field-001.json`, `groq-message-field-002.json`, `groq-engine-qwen-r2-001.json`, `groq-engine-gpt-r2-001.json`, and `groq-engine-gpt-r3-001.json`, plus the later limited `groq-mcp-gpt-001.json` probe. Call counts, stop/observation summaries, and current operational status are recorded separately by the run operator. No private task assets, trajectories, model reasoning, credentials, or grader implementation are reproduced here.

The Groq key remains private, Groq remains Free, the Codespaces $0 block is unchanged, and no paid resources were used. Both task hosts are verified Shutdown. The replacement was resumed for recovery wind32, then verified stopped on 2026-12-28 at 10:49:25 UTC; safe evidence is `validation/recovery-host-stop.json`. The trial and cleanup completed. Its 60-minute idle / 1,440-minute retention settings remain. Launch preflight recorded 4 CPUs, 16,770,457,600 bytes Docker RAM, 18,985,234,432 bytes free disk, 12 source files and 65 task files verified. One later Docker snapshot was instantaneous, not a measured peak or local-host feasibility proof. Main entry artifact import/review is accepted with provenance/missing warnings; full rubric coverage, final committed release/checks, and submission remain pending; source ZIP `3266f02b4a263b8dfddce5bbc932dc0cfb7a14ba` awaits refresh.

The artifact case study distinguishes standard IFC validation from project-specific compliance, following [buildingSMART's validation-service scope](https://technical.buildingsmart.org/services/validation-service/entry/986/). The documented-workflow comparison uses the milestone, visual, interference, standards, and element checks described in [Penn State's BIM Project Execution Planning Guide](https://psu.pb.unizin.org/bimprojectexecutionplanning/open/download?type=pdf#page=47). These references describe comparable workflows; **no licensed engineer or BIM professional has reviewed or endorsed these outputs**.
