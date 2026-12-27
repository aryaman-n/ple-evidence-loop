# Evaluation plan and spending ledger policy

Status: proposed experiments; **no development task has been run and no score is claimed**. The user authorized a maximum of **US$500 total** for model calls and cloud compute. Hugging Face access, the model endpoint, and billing are not yet configured. There is no API usage in this analysis tool.

The official Kaggle page requires evaluation on all 29 development tasks with at least two models for its generalizability criterion. Prefer different model families. The current provisional primary model is Gemini 4 Neon; Claude Opus 5.5 is a candidate comparison model. Neither choice is validated by this entry's own measurements. Confirm each endpoint's availability and current prices before choosing the second model. Use the same harness settings, task revision, judge and machine for comparisons. Only one declared model is used by a submitted harness.

## Spending stages

These are allocations, not cost predictions. Provider billing, including judge calls and compute, is the source of truth. The local evaluator's final-trial token totals can omit retry spend, so they cannot enforce the $500 cap alone.

Pricing reconnaissance on 2026-12-27: [Google's general-purpose VM page](https://cloud.google.com/products/compute/pricing/general-purpose) lists an `e2-standard-8` configuration with 8 vCPUs and 32 GiB; this is a candidate size, not an accepted quote. [Model pricing](https://cloud.google.com/model-garden/pricing) varies by endpoint region and serving tier. It also states that the Gemini 3.8 Flash introductory rate ends on December 31, before this competition's deadline. Recheck the actual endpoint's rates on the run date; do not hard-code a search snippet or promotional price into the budget guard.

| Stage | Maximum allocation | Evidence required before continuing |
|---|---:|---|
| Configuration and one-task smoke checks | $15 | Model and judge work; artifacts export; no secret leakage; billing meter reconciled |
| Matched four-task pilot on two models | $35 | At least one numeric, one document/MCP, one design/model and one mixed-check task; actual cost and runtime measured |
| Full 29 tasks on each of two models | $300 | Forecast below remaining budget with reserve; all tasks included, even weak ones |
| Targeted ablations and repeated uncertain results | $30 | Only after both full-set evaluations; matched tasks, same model and judge |
| Remote x86_64 compute and storage | $70 | Obtain current quote; stop/delete compute promptly after runs and preserve artifacts |
| Contingency and final replay/validation | $50 | Recover failed grading from saved deliverables; reserve until final packaging |
| **Total** | **$500** | Do not exceed without a new user limit |

Keep a private spending ledger outside the submission repository with UTC date, provider, model, experiment label, actual billed USD, remaining stage allocation, cumulative spend, and billing source. Do not store keys or payment details in it. Reconcile after every pilot task and each batch. Set provider quotas or a pre-call spending guard where available; cloud budget alerts alone are not a hard cap. The controller's token limit is a guard against runaway calls, not a reliable dollar ceiling.

The local machine has 8 GB physical RAM and Docker approximately 3.83 GiB with 8 CPUs. It cannot satisfy the official largest-task stack's 16.25 GB memory requirement. Use this Mac for code and lightweight smoke checks. The full evaluation needs an x86_64 VM with at least 24 GB, preferably 32 GB RAM, at least 6 vCPUs, and enough disk for images, task files, artifacts and logs (budget at least 80 GB). Run the kit **on the VM with that VM's local Docker daemon**; a remote `DOCKER_HOST` from the Mac is rejected by the kit. No cloud instance has been purchased. Verify current instance, storage, egress and tax prices before provisioning; the $70 allocation is a cap, not a promise that any provider or worst-case runtime will fit. Two models across 29 tasks can consume up to 348 task-hours at six hours each, before grading/setup. Use measured pilot runtimes to check both cost and deadline feasibility.

Before launching 58 full-set task runs, use pilot spend per family and representative worst-case context growth to estimate the full cost, including judge calls and compute. Pilot outputs are reused only if they were generated with the exact frozen full-run configuration and artifact integrity remains valid. If the projected two-model evaluation will not fit, first reduce unnecessary calls/context, rerun the pilot, and choose a less costly permitted comparison model if necessary. Do not quietly omit tasks, invent results, or exceed $500.

## Comparisons and failure analysis

1. Freeze the official toolkit commit and resolved dataset revision. Record machine architecture, Docker allocation, model identifiers, judge settings, harness commit and environment flags in the experiment notebook. Apple-silicon emulation affects timed tasks; comparisons must use matching hardware.
2. The pilot compares the primary model with verification enabled and disabled on the same tasks. Record total score, hard-constraint feasibility where explicitly available, exact deliverable completeness, latency, token use, and cost. These are hypotheses until measured; a verifier may reduce score or consume time needed for the worker.
3. Freeze the best justified configuration before the full 29-task runs. Do not select best outputs across trials. The official exporter must produce the submitted artifacts for the frozen harness. Keep experiments and final runs separate.
4. Reserve a matched subset of dev tasks for confirmation after choosing settings. Report that all dev tasks are public and development-tuned; these results are not a hidden-test generalization estimate.
5. After both full runs, inspect low-scoring outputs and grade diagnostics. Manually assign supported categories: missing deliverable, invalid format, numerical error, unit error, infeasible design, misread source, incomplete requested work, tool failure, timeout or unknown. Record evidence privately by task and run; publish concise findings. An unmeasured task is an evaluation coverage gap, not proof of engineering failure.
6. Repeat ambiguous judge-dependent cases under identical settings if budget remains. Report all attempts and variance; never present the best stochastic outcome as the mean. Regrade saved artifacts when only the judge failed, instead of paying for a new harness run.

Primary comparisons: full-set mean over 29 with missing measurements contributing zero and clearly marked; measured-only mean with coverage; per-task paired differences; input/output/cache tokens; runtime. Dollar figures need applicable verified prices or actual bills. Use score-vs-token and score-vs-runtime plots if pricing is unknown. Do not infer a Pareto frontier from unmatched subsets or a single run.

## Reproducible commands

From the official `ple-official` directory, once access is configured:

```sh
uv run python -m kit validate ../ple-entry
uv run python -m kit check ../ple-entry
uv run python eval/run.py ../ple-entry --env-file local.env --tasks data-center-site-model
uv run python eval/run.py ../ple-entry --env-file local.env --out runs/frozen-primary
```

Keep `local.env` outside the entry repository. For the comparison model, use a separate worktree or copied entry configured with that model, and a separate run directory. Confirm the current official flags and controller ablation flags in their help/readme before each run. Do not rewrite exported `artifacts/manifest.json` or copy manually improved deliverables into it.

After obtaining genuine result files, from `ple-entry`:

```sh
python3 research/analyze.py \
  --dev-set ../ple-official/eval/dev_set.yaml \
  --run primary=../ple-official/runs/frozen-primary/results.json \
  --run comparison=../ple-official/runs/frozen-comparison/results.json \
  --out research/reports/full-comparison
```

The output directory must be new. This prevents a stale plot from an older run being mistaken for current evidence. The report reads only whitelisted score, coverage, runtime and token fields; it does not open trajectories or endpoint configuration. `summary.json`, `tasks.csv`, and `REPORT.md` are always produced. Full measured runs with complete token/runtime coverage also produce their respective CSV and SVG plots. Dollar plots require explicit pricing. Manual failure figures require annotations; no failure types are inferred automatically.

Optional `--prices prices.json` format (replace every placeholder with independently checked applicable pricing; this is **not a usable price file**):

```json
{
  "MODEL_IDENTIFIER_EXACTLY_AS_IN_RESULTS": {
    "verified_at": "YYYY-MM-DD",
    "source_url": "https://PROVIDER_PRICING_PAGE",
    "input_includes_cached": true,
    "usd_per_million": {"input": "NUMBER", "cache": "NUMBER", "output": "NUMBER"}
  }
}
```

The bundled engine reports total prompt input including cached tokens. Pricing calculations subtract cached input before applying the uncached-input rate. Verify semantics for other engines. Flat pricing is inappropriate when variable context tiers, cache writes, or other charges cannot be represented. Leave prices unknown and use actual billing instead. The calculator never fetches prices or asserts their truth.

Optional `--failures failures.json` format:

```json
{"primary": {"data-center-site-model": ["infeasible_design"]}}
```

That example is syntax only, **not a finding about this entry**. Use only supported, manually observed findings. Allowed categories are defined in `research/analyze.py`; tags may overlap. Original diagnostics and context stay out of this report.

Final artifact checks, after official evaluation and commit:

```sh
uv run python -m kit artifacts ../ple-entry
uv run python eval/run.py --artifacts ../ple-entry --env-file local.env
uv run python -m kit check ../ple-entry
```

The last command must report `ready to submit` before claiming readiness. Submission still needs the pinned commit, actual evaluation figures, an architecture diagram, supported failure analysis, and the Kaggle write-up. The deadline observed by the parent agent on the live competition page is January 5, 2027 at 23:59 UTC; recheck the live timeline before final submission.

Sources: [official evaluator guide](https://github.com/google-research/ple/blob/main/eval/README.md), [artifact requirements](https://github.com/google-research/ple/blob/main/docs/artifacts.md), [model configuration](https://github.com/google-research/ple/blob/main/docs/models.md), [Kaggle competition](https://www.kaggle.com/competitions/physical-engineerings-last-exam/overview). Analysis schema was inspected in official commit `40357c967e22240509792623c54ffd4a61e044d3`.
