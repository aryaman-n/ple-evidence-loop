# Partial individual-task score versus reported token use

![Partial score and reported token use](../media/partial_score_tokens.png)

Exports: [vector SVG](../media/partial_score_tokens.svg), [300-dpi PNG](../media/partial_score_tokens.png), [PDF](../media/partial_score_tokens.pdf). The PDF contains a high-resolution raster; SVG retains vector text, grid and markers. The figure is original authoring from sanitized observations, not an illustration of invented performance.

This snapshot ends after recovery wind32 at 19:51:16.392750 UTC on 2026-12-27. It plots **seven measured individual-task runs**, all with score 0.0, across mixed frozen configurations. Color distinguishes GPT-OSS 120B and Qwen3.8 27B; shape distinguishes `data-center-site-model` (Site) and `wind-diaphragm-shear` (Wind). The horizontal axis is logarithmic so nearby small experiments remain distinguishable. Points retain their exact coordinates. Nearby annotation labels are staggered with leaders; there is no point jitter, connecting trend line, fitted curve or best-run aggregation.

| Figure run | Model / task | Reported input | Reported output | Plotted sum | Unmetered calls |
|---|---|---:|---:|---:|---:|
| A | GPT / Site baseline | 1,430 | 84 | 1,514† | 1 |
| B | Qwen / Site baseline | 1,806 | 196 | 2,002† | 1 |
| C | Qwen / Site r2 | 29,437 | 911 | 30,348 | 0 |
| D | Qwen / Site 16-call profile | 24,465 | 840 | 25,305† | 1 |
| E | GPT / Wind review24r2 | 60,573 | 1,737 | 62,310† | 2 |
| F | GPT / Wind32, local sponsored alias | 31,984 | 1,031 | 33,015† | 1 |
| G | GPT / Wind32 recovery retry | 25,091 | 1,254 | 26,345† | 3 |

† An unmetered request has unknown usage, not zero usage, so this reported token sum is a lower bound. Wind's 37,120 cached-input tokens are already a subset of its 60,573 input tokens and are **not added again**. No point includes synthetic probes, judge work, or usage missing from the run record. Even where all attempted calls have recorded usage, token count is a resource proxy rather than FLOPs, cost, or equivalent compute across different models.

The later GPT16 site run has no valid measured score because grading failed. It remains in the sanitized input with `measured=false` and `score=null`, and is excluded from both plot and numeric table. Its unmetered count is not stated in the bounded source report and remains null. Completed wind32 is included. Its 15,616 cached-input tokens are already in 31,984 input; 11 harness and 11 proxy attempts are not added together. Its declared `google-cloud/gpt-oss-120b` alias routed to exact Groq `openai/gpt-oss-120b`, which explains the grouping without claiming competition-gateway equivalence. The completed recovery retry is also included; its 17,152 cached tokens are already within its 25,091 input tokens. Its 11 harness attempts and 11 upstream attempts are the same requests, not additive counts.

This is a partial selected-task experiment figure. It is not a mean over all 29 tasks, a complete performance-versus-compute study, a failure analysis, a plateau finding, or evidence of model/reviewer superiority. Revisions, request limits and review settings differ. Repeated site runs are distinct experiments rather than independent task coverage; coverage remains in the separate [partial coverage figure](PARTIAL_COVERAGE_FIGURE.md).

The input [partial_score_tokens.json](partial_score_tokens.json) retains only public IDs, model names, dates, numeric outcomes/usage, profile labels, source revisions and provenance hashes. Scores and token counts were copied from the eight existing sanitized `pilot-evidence.json` reports; attempted/unmetered counts came from the bounded operator summaries in [PILOT_RESULTS.md](PILOT_RESULTS.md), whose snapshot hash is recorded. No task contents, trajectories, model thoughts, credentials or grader implementations are included. The generator does not open those sources during rendering.

Reproduce from the workspace root using existing dependencies:

```sh
.venv/bin/python ple-entry/research/render_score_tokens.py
```

The renderer reuses [render_coverage.py](render_coverage.py)'s standard-library SVG and Pillow primitives. No dependency was installed. Output dimensions are 2400 × 3240 pixels, with a 1200 × 1620 vector viewBox. PDF timestamps and system font metrics can vary; selection and geometry are reproducible.

Validation reconciled all eight source hashes and numeric records, checked all seven sums and six lower-bound markers, and confirmed GPT16's exclusion. The input validator rejects numeric unmeasured scores, duplicate run IDs, future records, negative/noninteger usage, cache larger than input, impossible unmetered counts and nonpositive measured usage on the log axis. These are authoring checks only; no runtime behavior or runtime validation count changed.

To update after a new run, append only completed sanitized evidence and advance the snapshot cutoff/label. Keep the old experiments instead of replacing them. The current layout supports up to seven measured runs; more require an explicit layout revision. Review the caption and provenance table when refreshing. No ongoing trial is automatically discovered or included.
