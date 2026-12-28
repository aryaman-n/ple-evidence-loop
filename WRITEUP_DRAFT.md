# PLE Evidence Loop: artifact inspection must test the deliverable

A reviewer prompt did not enforce read-only behavior: our first wind-task reviewer wrote files and rebuilt the submission archive. The archive was collected successfully and passed ZIP CRC checks, yet the official verifier rejected empty required schedules. This was the clearest lesson from our development experiments: protocol completion, archive integrity and engineering validity are different checks, and success at one does not establish the next.

PLE Evidence Loop combines an engineer, a fresh-context reviewer and bounded repair. Our hypothesis is that explicit acceptance criteria and inspection of generated files can improve reliability per unit of compute. The evidence does not yet support that improvement. Seven selected-task runs measured 0.0; a separate IFC attempt was unmeasured after a grader exception. Distinct coverage is two of 29 tasks for GPT-OSS and one for Qwen, across different frozen profiles. We report the failures and their implementation consequences without presenting missing tasks as measured zeros.

## Architecture and review boundaries

The controller extends the official PLE `custom-openai` engine. Every role uses the same declared model. “Independent review” means a separate conversation context, not a second model, professional certification or an independent source of truth.

The worker is instructed to inspect source files, identify deliverable paths and binding constraints, write an initial artifact early, and record concrete checks in a delivery manifest. The reviewer receives the task and manifest, reopens outputs, and returns structured checks and defects. Blank, malformed or uninspected reviews cannot pass. Repairs target reported defects and require another review when budget remains. The controller reserves inspection/verdict calls and avoids starting repair when it cannot afford rechecking.

The initial reviewer had shell access with prompt-level restrictions. After observing mutation, we removed arbitrary shell, write and edit tools from its catalog and rejected them at dispatch. The replacement tools expose fixed file/directory/ZIP metadata, bounded UTF-8 and archive-member reads, and scalar arithmetic. File reads, images and provider-declared read-only MCP tools remain. MCP declarations are trusted; this is not an OS-wide sandbox. These tools do not implement general PDF, Office, IFC or CAD validation, so unsupported checks must remain incomplete.

[Figure 1: controller architecture](media/architecture.png) shows these boundaries. The official engine supplies streaming, API/context handling and MCP discovery; our additions are phase control, acceptance-contract prompts, review gates, bounded repair and shared resource accounting. Upstream Apache-2.0 attribution is retained. No other entrant implementation was used.

## What the artifacts showed

The unmeasured site-model attempt delivered a 746-byte IFC and asserted parsing, validity and feasibility. Its recorded tool activity was one write, without input reads, a parser or reopening. A bounded text audit found nine project/site/building/metadata records and no geometry, placements, units, relationships, property sets or quantities. Numeric references resolved lexically, but that does not validate target types or attribute positions. Four spatial records repeated their first quoted identifier. No IFC parser was available for this audit, so we make no schema-valid or schema-invalid claim.

The absence of represented geometry and units left no basis for calculating footprints, areas or clearances. The verifier separately raised an IFC-entity JSON serialization error and produced no reward. That exception leaves the score unknown; it neither validates the artifact nor permits assigning a hypothetical zero. We retain the unmeasured outcome alongside the unsupported completion claims.

A comparable professional workflow separates syntax/schema validation, model completeness, dimensional and unit checks, and compliance with project requirements. [buildingSMART describes that distinction](https://technical.buildingsmart.org/services/validation-service/entry/986/), while [Penn State's BIM planning guide](https://psu.pb.unizin.org/bimprojectexecutionplanning/open/download?type=pdf#page=47) assigns visual, interference, standards and element checks at milestones. Our artifacts lacked evidence for those steps. No licensed engineer or BIM professional reviewed or endorsed them.

The first wind ZIP contained five members, including an empty calculation PDF and a 15-byte design-basis note. Official feedback identified empty required schedule sheets and no scenarios; it did not attribute rejection to the PDF or archive prefix. Command auditing established that the nominal reviewer had modified files. A later 32-call profile with restricted reviewer tools still scored zero: three required deliverables were missing and the XLSX was rejected as not a ZIP file. Its recovered 410-byte archive contained only a 28-byte XLSX and 26-byte DXF. Passing archive CRC did not establish valid spreadsheet or drawing contents.

## Experiments and recovery

Development used a $0 budget, Groq Free endpoints and included-quota Linux Codespaces. Models were `openai/gpt-oss-120b` and `qwen/qwen3.8-27b`. The two latest wind runs declared `google-cloud/gpt-oss-120b` through a local alias to exact Groq GPT-OSS. This preserves the disclosed local model identity; it does not establish equivalence to the competition gateway.

| Experiment | Score | Agent seconds | Reported input + output | Attempts / unmetered |
|---|---:|---:|---:|---:|
| GPT site baseline | 0.0 | 68 | 1,514 | 2 / 1 |
| Qwen site baseline | 0.0 | 68 | 2,002 | 2 / 1 |
| Qwen site r2 | 0.0 | 460 | 30,348 | 8 / 0 |
| Qwen site, 16-call ceiling | 0.0 | 460 | 25,305 | 8 / 1 |
| GPT wind review24r2 | 0.0 | 1,239 | 62,310 | 19 / 2 |
| GPT wind32, restricted reviewer | 0.0 | 655 | 33,015 | 11 / 1 |
| GPT wind32, recovery retry | 0.0 | 655 | 26,345 | 11 / 3 |

These are individual selected-task scores, not full-set means. Repeated runs do not expand task coverage. The separate GPT16 IFC attempt has no measured score and is excluded from this table. Frozen code/profile identifiers and all outcomes are retained in [the pilot report](research/PILOT_RESULTS.md).

Both baselines stopped after tool use on API errors whose exact details were not captured. Separate synthetic probes established replay-field incompatibilities; corrected two-turn engine probes subsequently passed. These demonstrate limited API compatibility, not the cause of every historical failure. Qwen r2 then reached its phase request limit despite successful tool executions. Qwen16 stopped after eight calls on another API failure, so raising its ceiling did not demonstrate improved performance.

Wind32 on `813788b` stopped its worker before tools with the bounded category `tool_use_failed`. Review, repair and final review completed with 0, 4 and 3 observations, respectively; the controller ended with incomplete/defects status. The next frozen revision, `cc6cc83`, added bounded recovery for this category. In its retry, the worker completed with two observations after a recovery event. Repair encountered another recovery event and then failed again; final review completed with two observations. Official grading rejected both XLSX files as not ZIP files and evaluated no scenarios. Worker progress after recovery was observed, but score improvement was not.

The recovered retry archive was 850 bytes and passed CRC checks, but all five members were empty: both spreadsheets, the drawing, calculation PDF and design-basis note. This direct inventory is distinct from the official feedback, which specifically rejected the two XLSX files.

The recovery retry is a completed measured run. A stalled local progress connection did not interrupt the remote trial. Its agent time was 655 seconds and total setup/run/grading wall time 870.054 seconds. We distinguish that transport issue from benchmark completion and retain the verified result.

## Compute, failure distribution and limits

A shared governor accounts for attempted requests and output reservations across work, review, repair, retries and compaction. Requests without usage retain their reservation; observed input usage supplies a soft stopping threshold that can be crossed by the last request. Phase clocks and a final-response reserve bound execution. These controls manage experiments; they are not billing controls or guarantees of completed engineering work.

[Figure 2: task score versus reported tokens](media/partial_score_tokens.png) plots all seven measured runs. Six totals are lower bounds because request usage is missing. Cached input is included once: the final retry's 17,152 cached tokens are already within its 25,091 input tokens, to which 1,254 output tokens are added. Probe and judge work are excluded. Tokens are a resource proxy, not FLOPs, money or equivalent compute across models. The plot establishes no scaling plateau, efficiency advantage or headroom estimate.

[Figure 3: partial development failure breakdown](media/partial_failure_breakdown.png) preserves all 29 task IDs and marks missing observations as unmeasured. Across seven measured-zero runs, documented categories overlap: six had API failures, three had official format rejections, one hit a request limit and one hit an input limit. Their sum is not the number of failed runs. GPT16's unmeasured grader failure is separate. These are observed events, not inferred engineering root causes. [Figure methods](research/PARTIAL_FAILURE_BREAKDOWN_FIGURE.md) and [supplemental coverage](media/partial_coverage.png) document selection and provenance.

Only one run per changed configuration was completed, and the no-review control was not run. Changes to limits, model replay handling and reviewer capabilities confound comparisons across earlier profiles. Even the matched-budget recovery pair is too small to establish a causal reliability gain. Full two-model development coverage, a complete failure distribution and controlled scaling evidence remain absent.

## Reproduction and scope

The experiments use official kit `40357c967e22240509792623c54ffd4a61e044d3` and dataset revision `a10b6d1b56534e2b029615b9df903e13d0a20ad7`. Sanitized reports preserve source hashes, model routing, profiles, timestamps and measurement status. Figure generators consume only those numeric records and bounded failure categories. Original deliverables were not repaired after evaluation. Technical artifact acceptance is separate from engineering accuracy. The official importer accepted the unchanged recovery export into the main entry with one usable task and 28 missing, preserving its zero score. It warned that the generating GPT profile and current Neon harness differ. Optional ungraded trajectory data remain private. Acceptance establishes packaging eligibility, not native-format validity or successful reproduction on Neon.

An [official kit check of the frozen local GPT32 profile](research/CHECK_RESULTS.md) reported `ready=true`: submission, files, build, model, listen, smoke and cancellation passed; MCP and artifacts warned. Main Neon manifest and artifact checks passed separately. These checks establish technical compatibility within their stated scope, not engineering validity.

The selected competition model is Gemini 4 Neon. This harness has not been measured on Neon, and the local free experiments do not establish transfer to it. A supported Groq judge override is documented for local development, but compatibility and capacity across the 17 judge-dependent tasks remain untested. Offline tests and synthetic probes verify software properties, not cross-model generalizability.

[Project](https://github.com/aryaman-n/ple-evidence-loop) · [Official kit and artifact contract](https://github.com/google-research/ple) · [Competition](https://www.kaggle.com/competitions/physical-engineerings-last-exam/overview).

AI tools assisted implementation, testing, review and drafting. Upstream attribution is retained in `NOTICE`; all performance statements refer to recorded experiments. Original documentation is CC BY 4.0.
