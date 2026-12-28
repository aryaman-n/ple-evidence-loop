# Partial failure-breakdown figure

![Partial failure breakdown](../media/partial_failure_breakdown.png)

**Suggested caption.** Partial development-set failure breakdown through the completed recovery-wind32-001 pilot, across mixed frozen profiles. The matrix lists all 29 public task IDs for two models but has only three measured task/model cells: GPT-OSS 2/29 and Qwen 1/29. Each cell uses its latest valid measured result and only documented observed categories. Repeated experiments are counted separately below: seven measured-zero runs, with overlapping API, format, request-limit and input-limit events. The later GPT16 site attempt has a grader failure and no valid score; it does not replace the earlier measured result. Missing cells are unmeasured, never zero. These events are not inferred engineering root causes, a full development-set failure analysis, or a causal comparison of models or profiles.

The completed recovery trial is included as measured zero; its saved completion record supersedes the interrupted live status stream. The GPT column groups the exact Groq `openai/gpt-oss-120b` model, including both wind32 trials' local `google-cloud/gpt-oss-120b` name alias. This does not establish equivalence to the competition model gateway.

## Evidence and category definitions

The input is [partial_failure_breakdown.json](partial_failure_breakdown.json). It retains completed run identities, timestamps, model/provider identity, frozen source revisions, numeric report fingerprints, and category-source fingerprints. The task list contains public task IDs only. No task instructions, model messages, tool arguments, generated artifacts, hidden graders or engineering target answers are included.

| Run | Valid score | Recorded categories |
| --- | --- | --- |
| GPT site baseline | 0 | Model/API failure |
| Qwen site baseline | 0 | Model/API failure |
| Qwen site r2 | 0 | Request-limit stop |
| GPT site 16 | Unmeasured | Grader failure; separate from measured categories |
| Qwen site 16 | 0 | Model/API failure |
| GPT wind review24 r2 | 0 | Model/API failure; official format rejection; input-limit stop |
| Sponsored-alias wind32 | 0 | Model/API failure before the worker's first tool observation; official format rejection |
| Recovery wind32 | 0 | Model/API failure in repair after bounded recovery; official format rejection |

`API` means the fixed phase/controller metadata recorded a model API failure. It does not identify an underlying cause unless safe diagnostics explicitly do so. Both wind32 trials recorded the allowlisted code `tool_use_failed`; earlier unknown causes are not retroactively assigned that code. `FMT` means official verifier feedback explicitly rejected the submitted format or delivery. In wind24 it reported empty required schedule sheets; in the first wind32 trial it reported missing required files and a workbook that was not a ZIP file. The recovery trial rejected both the schedule and constraint register as invalid ZIP-based workbooks. These are bounded format findings, not engineering accuracy conclusions. Request and input categories refer to the corresponding recorded controller stop reason.

Each measured-zero run contributes at most once to each documented category. Thus API=6, format=3, request limit=1 and input limit=1 overlap across seven runs; their sum is not the number of distinct failed runs. The recovery trial had two recovery-requested events but contributes only once to the API category. No category is inferred merely from a zero score. A future result without an evidenced category remains unclassified.

Category evidence uses the sanitized [pilot report](PILOT_RESULTS.md) and the private sanitized audits `validation/WIND_ARTIFACT_AUDIT.md`, `validation/SPONSORED_WIND32_DIAGNOSTICS.md` and `validation/RECOVERY_WIND32_DIAGNOSTICS.md`, with SHA-256 fingerprints captured in the input. Numeric report hashes and category-source hashes were verified at authoring time. Private source reports need not be distributed with this public figure input; the renderer reads only the sanitized JSON.

## Reproduce and update

From the workspace root, using the existing authoring environment (Pillow; no runtime dependency change):

```sh
.venv/bin/python ple-entry/research/render_failure_breakdown.py
.venv/bin/python -m unittest discover -s ple-entry/research -p 'test_render_failure_breakdown.py'
```

The generator reuses the existing `render_coverage.py` Canvas and emits [vector SVG](../media/partial_failure_breakdown.svg), [2400×3800 PNG](../media/partial_failure_breakdown.png), and [raster PDF](../media/partial_failure_breakdown.pdf). The PNG was visually inspected for readable labels and nonoverlapping layout. This is an original figure rendered from local sanitized records.

For a later completed experiment, append a uniquely identified row with its final timestamp, exact frozen profile/model provenance, numeric source hash, and only evidenced categories. Advance the snapshot cutoff and label. An unmeasured row must use `measured: false`, `score: null`, and no measured failure categories; it never overwrites earlier measured evidence. A measured row must have a finite score in [0,1]. Selection is latest measured, not best score. Positive scores remain distinct and do not enter the measured-zero category bars. Any newly observed category needs an explicit definition, evidence and layout review rather than an improvised mapping.

Five figure-authoring checks cover duplicate counting, overlapping counts, later unmeasured/positive rows, unsupported categories, and missing-versus-zero handling. These are separate from harness/runtime tests and do not establish benchmark performance or complete the required full-set evaluation.
