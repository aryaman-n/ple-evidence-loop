# PLE Evidence Loop

**Release-preparation snapshot — 2026-12-28. Local-profile kit checks complete; not submitted.** Current recovery runtime `cc6cc83bed6cdac0970a38e3b7b15546374e92a1` passes 85 standalone offline tests and official configuration validation; 21 focused review tests also pass. The working tree has 87 tests including two reporting additions; its latest full suite passed in 7.328 seconds. Its frozen local GPT32 profile passed the completed official kit check (`ready=true`, with MCP/artifact warnings); its recovery benchmark remains measured 0.0. Main Neon manifest and artifact validation passed separately; Neon has not been live-tested. Completed runtime 813788b passed 78 tests and its official local build (115 MiB / 120,643,723 bytes, 41 seconds).

Seven limited pilot runs scored 0.0; one separate GPT site run is unmeasured after grader failure. Distinct measured coverage is GPT 2/29 and Qwen 1/29 across different frozen profiles. The matched wind control is unrun, so no reviewer benefit is demonstrated. Wind32 exercised the reviewer restriction on 813788b; the recovery retry on cc6cc83 also scored zero. Its ZIP passed CRC but contained five empty members. [Full pilot evidence](research/PILOT_RESULTS.md), [write-up draft](WRITEUP_DRAFT.md), [rules/readiness](RULES_AND_READINESS.md).

The private source repository is [aryaman-n/ple-evidence-loop](https://github.com/aryaman-n/ple-evidence-loop). Publication, repository-sharing permission and reviewer/public access remain pending at this snapshot. The accepted artifacts retain the disclosed generating-profile mismatch. The portable source archive is generated from the final release commit outside this repository. Architecture artwork now reflects the current reviewer; it illustrates control flow, not performance.

Partial figures are prepared: [Figure 2, individual-task score versus reported tokens](media/partial_score_tokens.png), [Figure 3, observed failure breakdown](media/partial_failure_breakdown.png), and [supplemental coverage](media/partial_coverage.png). They include all seven measured-zero runs through the completed recovery retry, plus the separately identified unmeasured grading failure. Full-29 failure/scaling evidence remains incomplete. [Coverage method](research/PARTIAL_COVERAGE_FIGURE.md), [token method](research/PARTIAL_SCORE_TOKENS_FIGURE.md), [failure method](research/PARTIAL_FAILURE_BREAKDOWN_FIGURE.md).

## Runtime and limitations

The official `custom-openai` engine is extended with artifact-first work, a separate reviewer context, bounded repair, and shared resource accounting. The reviewer now has fixed read-only file/directory/ZIP inspection, bounded UTF-8/member reads, and scalar arithmetic. Arbitrary shell, write, and edit tools are removed and rejected at dispatch. Images, file reads, and provider-declared read-only MCP tools remain. This is not an OS-wide sandbox; MCP declarations are trusted. General PDF/Office/IFC/CAD validation is not supplied by these fixed tools, and unsupported checks must remain incomplete.

The reviewer restriction was exercised in wind32, which still scored zero; changed settings and no matched control prevent a benefit claim. A separate four-request synthetic MCP exercise succeeded; it used an in-memory bridge, not Docker, the actual proxy, or the full phase controller. The earlier private official check on frozen 71c2026 passed build/model/listen/smoke/cancel but ended `ready=false` for missing artifacts, with files/MCP warnings. That is not a full-check pass or submission readiness.

Code is Apache-2.0; original documentation is CC BY 4.0. Upstream attribution is retained in [NOTICE](NOTICE). No entrant implementation or hand-improved benchmark artifact is used.

## Local verification and evaluation

Use Python 3.12 and `requirements.txt`, then run:

```sh
python -m unittest discover -s tests -v
```

From the sibling official kit checkout (pinned `40357c967e22240509792623c54ffd4a61e044d3`):

```sh
uv run python -m kit validate ../ple-entry
uv run python -m kit build ../ple-entry
uv run python -m kit check ../ple-entry --env-file local.env --cancel-test
uv run python eval/run.py ../ple-entry --env-file local.env --trials 1
uv run python -m kit artifacts ../ple-entry
```

Model/judge commands require verified free access under the **hard $0 total limit**. Keep credentials and gated data outside this repository; never commit keys. Groq remains Free with a private local key. No paid resources have been used. Token guards alone are not billing controls.

Both task hosts are verified Shutdown. The final check host was confirmed stopped by API on 2026-12-28 at 11:46:07 UTC. Check cleanup removed two credentials, stopped three of three process groups and verified no new containers. Its 60-minute idle / 1,440-minute retention settings remain. The $0 block remains. [Next steps](SETUP_NEXT.md), [experiment plan](research/EXPERIMENT_PLAN.md), [all-task feasibility](research/TASK_FEASIBILITY.md).

## Submission

Observed deadline: January 5, 2027, 23:59 UTC. The official main-entry import/review accepted the unchanged recovery export: one usable task, 28 missing, no edited deliverables. It warns that the generating cc6cc83/GPT profile differs from the main Neon profile and later documentation. Artifacts are included in this release tree; publication and final access setup remain pending. The completed local GPT32 kit check reports ready=true; main Neon manifest/artifacts pass offline validation, but Neon has not been live-tested. [Check scope and warnings](research/CHECK_RESULTS.md). [Partial artifact coverage is allowed](https://github.com/google-research/ple/blob/40357c967e22240509792623c54ffd4a61e044d3/docs/artifacts.md); missing tasks score zero, and usable packaging does not imply engineering accuracy. All-29/two-model coverage is a 15-point rubric goal, not an automatic kit rejection rule. The user confirms solo eligibility; Kaggle is signed in and joined; the Writeup editor has title/subtitle/cover and all three figure-gallery uploads, but no final saved body or submission. Full-29 evaluation and failure/scaling evidence remain quality gaps, not a reason to block an otherwise eligible authorized submission.

## Runtime controls

| Setting | Default | Meaning |
|---|---:|---|
| `PLE_MAX_TASK_SECONDS` | 3600 | Local wall-clock ceiling, also bounded by evaluator deadline |
| `PLE_MAX_CALLS` | 96 | All model request attempts, including retries and compaction |
| `PLE_MAX_OUTPUT_TOKENS_TOTAL` | 196608 | Shared requested/reported output allowance |
| `PLE_MAX_INPUT_TOKENS_TOTAL` | 1500000 | Stop after observed input usage reaches this soft cap |
| `PLE_MAX_FIX_ROUNDS` | 2 | Maximum repair passes |
| `PLE_VERIFY` | 1 | Set 0 for matched-budget no-review ablation |
| `PLE_CONTRACT` | 1 | Set 0 to remove explicit acceptance-contract guidance |
| `PLE_IMAGES` | 1 | Set 0 to disable PNG/JPEG model inspection |

`submission.yaml` currently sets `REASONING_EFFORT=high` and `MAX_OUTPUT_TOKENS=16000`. These are provisional, uncalibrated settings. Change non-secret runtime values through the entry's YAML `env`, keeping every value quoted, so the evaluator receives them. Do not assume host environment flags are propagated automatically into containers. Use separate tracked configurations for each experiment.
