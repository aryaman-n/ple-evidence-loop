# Evaluation plan under a hard $0 spending limit

Status: proposed experiments; **no development task has been run and no valid PLE score exists**. The user's latest instruction is **US$0 total**, superseding the earlier $500 authorization. No paid model calls, judge calls, cloud compute, storage, billing activation, or other paid resources are authorized. No paid resources have been used by this work. Free local development and offline validation may continue.

Hugging Face dataset access is approved, and the user-approved official OAuth CLI login completed successfully. Local authentication is available. The canonical private archive `../private-data/ple-dev-a10b6d1b56534e2b029615b9df903e13d0a20ad7.tar.gz` is fully verified: 33,416 files, 955,890,946 uncompressed bytes, 29 tasks, and 166 unique LFS objects checked. Extract this case-preserving archive on a case-sensitive Linux host; do not use the raw Git checkout or original partial download as task directories. Groq Free plan and actual quotas are confirmed, but API credential creation/local configuration is pending. A verified 4-core Linux Codespace was prepared and is now stopped under the $0 block; remote preparation is complete, with official local-Docker preflight and the local-only pilot build passed (115 MiB bundle; reported 48 seconds). Codespace shutdown is verified. This analysis tool makes no model calls.

The official Kaggle page requires evaluation on all 29 development tasks with at least two models for its generalizability criterion. Prefer different model families. Gemini 4 Neon remains the provisional submitted target; this is not a measured choice and does not establish free local access. Any comparison model and judge must have verified free access under the current limit, with the setup accurately disclosed. Use the same harness settings, task revision, judge and machine for comparisons. Only one declared model is used by a submitted harness.

## Zero-cost work and conditions for live evaluation

The [current provider feasibility review](ZERO_COST_FEASIBILITY.md) identifies a conditional Codespaces/Groq pilot. GitHub CLI authentication as `aryaman-n` succeeded, and the prepared 4-core x86_64 Codespace is now verified stopped under the explicit $0 blocking budget. Local Docker and initial RAM/disk are verified; toolkit, pilot runtime and unchanged site task are transferred. Groq Free status and actual quotas are confirmed, but no API key exists or is local yet. Official remote local-Docker preflight and the local-only pilot build have passed. Live request acceptance, any required judge and task resource behavior remain untested; shutdown is now verified by the API and the Codespace is stopped. No complete two-model evaluation is currently promised.

The previous $500 stage-allocation plan is superseded and provides no current spending authority. The current allocation for **every stage is $0**. Do not use paid endpoints or provision paid instances. A free-trial offer is insufficient unless all potential charges, including excess usage, storage and egress, are prevented. Model call/token governors and cloud budget alerts do not enforce zero billing.

| Stage | Current permitted work | Condition before advancing |
|---|---|---|
| Dataset preparation | Complete: canonical pinned archive and all LFS objects verified | Preserve gated data privately; extract on case-sensitive Linux before use |
| Software preparation | Current code: 42 tests, official configuration validation and fresh 115 MiB build passed | Report software evidence separately from benchmark accuracy |
| Model and compute access | Free host resources, Groq Free plan/quotas, remote preflight and local-only pilot build verified; shutdown verified | Complete user credential creation and test live request behavior; no paid setup |
| Single-task pilot | Blocked until free access and adequate compute are available | Run one genuine task, retain all outcomes and verify resource use |
| Two-model full development evaluation | Conditional; no promise of feasibility | Both free models, compatible free judge, sufficient free compute/time, all 29 tasks |
| Ablations and final artifact replay | Conditional on remaining free capacity | Matched configurations and honest reporting of all measurements |

The Mac has 8 GB physical RAM and Docker approximately 3.83 GiB with 8 CPUs. It is a poor fit for the declared resource envelopes, so retain it for code and synthetic checks. The source audit found aggregate caps of 4 CPUs / 8.25 GiB for the smallest stack and 6 CPUs / 16.25 GiB for the largest. These are usage ceilings, not reservations or an enforced aggregate minimum: `default_trials()` estimates concurrency and clamps it to at least one; the inspected preflight does not reject undersized hosts. [Official source](https://github.com/google-research/ple/blob/main/eval/run.py), [Docker semantics](https://docs.docker.com/engine/containers/resource_constraints/).

The live browser account `aryaman-n` offers 2 cores / 8 GB / 32 GB disk or 4 cores / 16 GB / 32 GB disk; no 8-core option was shown. The included allowance was initially unused at 120 core-hours / 15 GB-month; the explicit $0 Codespaces “Usage blocked” budget remains. A free 4-core instance was prepared and is now verified stopped, with verified x86_64 architecture, local Docker, 16,770,457,600 Docker memory bytes and 15,993 MiB OS RAM. Initial free disk was approximately 13 GB. After preparation, `/workspaces` reported 32 GB total / 14 GB used / 16 GB free; recheck before a future task run. Included-quota consumption is not yet reconciled. The selected first task is `data-center-site-model`: its aggregate caps are 4 CPUs / 8.25 GiB, its instruction and source assets are smaller than the other qualifying programmatic candidates, and it does not need an LLM judge. Larger unchanged tasks can potentially be attempted sequentially, but memory contention, OOM, timed-verifier scores and 32 GB disk capacity require observation. Do not lower task declarations. Run the kit **on the evaluation machine with local Docker**; remote `DOCKER_HOST` from the Mac is rejected. [Official evaluation guidance](https://github.com/google-research/ple/blob/main/eval/README.md).

Two models across 29 tasks can consume up to 348 task-hours at six hours each, before grading/setup. The harness's provisional shorter wall-clock ceiling may reduce runtime but has not been calibrated for engineering quality. Free compute quotas and endpoint limits must be sufficient. If they are not, retain the tested software and clearly report the unmet evaluation requirement rather than invent results or spend money. Pilot outputs are reusable only when generated by the exact frozen full-run configuration with valid artifact integrity.

## Comparisons and failure analysis

1. Freeze the official toolkit commit and resolved dataset revision. Record machine architecture, Docker allocation, model identifiers, judge settings, harness commit and environment flags in the experiment notebook. Apple-silicon emulation affects timed tasks; comparisons must use matching hardware.
2. The pilot compares the primary model with verification enabled and disabled on the same tasks. Record total score, hard-constraint feasibility where explicitly available, exact deliverable completeness, latency, token use, and cost. These are hypotheses until measured; a verifier may reduce score or consume time needed for the worker.
3. Freeze the best justified configuration before the full 29-task runs. Do not select best outputs across trials. The official exporter must produce the submitted artifacts for the frozen harness. Keep experiments and final runs separate.
4. Reserve a matched subset of dev tasks for confirmation after choosing settings. Report that all dev tasks are public and development-tuned; these results are not a hidden-test generalization estimate.
5. After both full runs, inspect low-scoring outputs and grade diagnostics. Manually assign supported categories: missing deliverable, invalid format, numerical error, unit error, infeasible design, misread source, incomplete requested work, tool failure, timeout or unknown. Record evidence privately by task and run; publish concise findings. An unmeasured task is an evaluation coverage gap, not proof of engineering failure.
6. Repeat ambiguous judge-dependent cases under identical settings only if verified free capacity remains. Report all attempts and variance; never present the best stochastic outcome as the mean. Regrade saved artifacts when only the judge failed, using the verified free judge.

Primary comparisons: full-set mean over 29 with missing measurements contributing zero and clearly marked; measured-only mean with coverage; per-task paired differences; input/output/cache tokens; runtime. Dollar figures need applicable verified prices or actual bills. Use score-vs-token and score-vs-runtime plots if pricing is unknown. Do not infer a Pareto frontier from unmatched subsets or a single run.

## Reproducible commands

From the official `ple-official` directory, only after verified free model/judge access and adequate free compute are configured (configuration validation itself is local):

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

Final artifact checks, after genuine evaluation and commit, using only the verified free model/judge infrastructure:

```sh
uv run python -m kit artifacts ../ple-entry
uv run python eval/run.py --artifacts ../ple-entry --env-file local.env
uv run python -m kit check ../ple-entry
```

The last command must report `ready to submit` before claiming readiness. Submission still needs the pinned commit, actual evaluation figures, an architecture diagram, supported failure analysis, and the Kaggle write-up. The deadline observed by the parent agent on the live competition page is January 5, 2027 at 23:59 UTC; recheck the live timeline before final submission.

Sources: [official evaluator guide](https://github.com/google-research/ple/blob/main/eval/README.md), [artifact requirements](https://github.com/google-research/ple/blob/main/docs/artifacts.md), [model configuration](https://github.com/google-research/ple/blob/main/docs/models.md), [Kaggle competition](https://www.kaggle.com/competitions/physical-engineerings-last-exam/overview). Analysis schema was inspected in official commit `40357c967e22240509792623c54ffd4a61e044d3`.
