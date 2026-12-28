# Partial development-task coverage figure

![Partial task coverage](../media/partial_coverage.png)

Exports: [vector SVG](../media/partial_coverage.svg), [300-dpi PNG](../media/partial_coverage.png), [PDF](../media/partial_coverage.pdf). The PDF contains the high-resolution raster; the SVG retains vector text and marks.

This snapshot ends after recovery wind32 on 2026-12-27 at 19:51:16.392750 UTC. It covers **2/29 distinct measured tasks for GPT-OSS 120B and 1/29 for Qwen3.8 27B**, across mixed frozen profiles. There are three measured-zero cells and 55 unmeasured cells. A positive-score style is provided in the legend; no positive result is present in this snapshot. The completed recovery retry is included; distinct task coverage is unchanged.

Each cell uses the latest valid measured result for its task/model pair, rather than the best score. Repeated trials do not expand coverage. An unmeasured later attempt does not erase an earlier measured observation: the GPT16 site grading failure is noted only in the figure footnote, while the earlier valid site result remains displayed. Unmeasured results never become zero. This is partial status reporting, not the required complete 29-task evaluation, a failure analysis, or evidence of model/reviewer superiority.

The source is [partial_coverage.json](partial_coverage.json): only public task IDs, model identifiers, numeric outcomes, dates, profile labels, source commits and evidence hashes. Eight sanitized local result reports supplied seven measured runs and one unmeasured attempt. Wind32 is grouped under the exact Groq GPT-OSS model it used, while retaining its declared sponsored alias in the data; competition-gateway equivalence is not claimed. The 29 IDs were read from the pinned official `eval/dev_set.yaml`, without reading task contents. Original private task assets, model messages/thoughts, trajectories, credentials and grader implementations are absent. Full context and limitations are in [PILOT_RESULTS.md](PILOT_RESULTS.md).

The displayed cells currently select these records:

| Task / model | Selected profile | Source commit | Measured score |
|---|---|---|---:|
| Site / GPT-OSS 120B | Baseline, 8-call cap | `2d47672342a0211f5244ecd9e2058eb6a6edef7a` | 0.0 |
| Site / Qwen3.8 27B | 16-call cap | `d6b435642271bce0d70e087ad8a484c6e7c9018f` | 0.0 |
| Wind / GPT-OSS 120B | Recovery retry, local sponsored alias, 32-call cap | `cc6cc83bed6cdac0970a38e3b7b15546374e92a1` | 0.0 |

To reproduce from the workspace root with the existing authoring environment:

```sh
.venv/bin/python ple-entry/research/render_coverage.py
.venv/bin/python -m unittest discover -s ple-entry/research -p test_render_coverage.py
```

The renderer uses the Python standard library for SVG and existing Pillow 12.1.0 for PNG/PDF. No plotting package was installed; Matplotlib was unavailable. Arial is used when present, with DejaVu Sans as the existing-system fallback. Outputs are 2400 × 3240 pixels or a 1200 × 1620 SVG viewBox. Font availability can affect raster glyph metrics; PDF document timestamps can differ between invocations. The data selection and geometry are reproducible.

To refresh, append only a completed sanitized result, update the snapshot cutoff/label, and regenerate. Verify input provenance and measurement status first. Updating an already measured wind task may change its cell but does not add distinct-task coverage. The input validator rejects unmeasured numeric scores and records after the cutoff; offline tests check missingness, repeated trials and non-best-score selection. The source and outputs remain authoring artifacts, separate from runtime behavior.
