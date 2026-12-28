# Evaluation plan under a hard $0 spending limit

Release-preparation snapshot: 2026-12-28. Current recovery runtime `cc6cc83bed6cdac0970a38e3b7b15546374e92a1` passes 85 standalone offline tests and official configuration validation; 21 focused review tests also pass. The working tree has 87 tests including two reporting additions; its latest full suite passed in 7.328 seconds. Its frozen local GPT32 profile passed the completed official kit check (`ready=true`, with MCP/artifact warnings); its recovery benchmark remains measured 0.0. Main Neon manifest and artifact validation passed separately; Neon has not been live-tested. Completed runtime 813788b passed 78 tests and its official local build (115 MiB / 120,643,723 bytes, 41 seconds). **Full 29-task/two-model rubric evidence is missing.** Distinct measured coverage remains GPT 2/29 and Qwen 1/29 across profiles; seven runs measured zero and GPT16 is separately unmeasured. Wind control remains staged/unrun. [History](PILOT_RESULTS.md). Budget **$0**, no paid usage.

Hugging Face access, OAuth and the pinned private archive are verified: 33,416 files, 955,890,946 bytes, 29 tasks and 166 unique LFS objects. Extract on case-sensitive Linux. Groq remains Free with the key configured privately. Both task hosts are verified Shutdown. The final check host was confirmed stopped by API on 2026-12-28 at 11:46:07 UTC. Check cleanup removed two credentials, stopped three of three process groups and verified no new containers. Its 60-minute idle / 1,440-minute retention settings remain. The $0 block remains. The analysis script itself makes no model calls; separate probes/pilots have made live calls.

The official Kaggle rubric asks for all 29 development tasks on at least two models for its 15-point generalizability criterion; this is not an all-29 technical acceptance gate. Prefer different model families. Gemini 4 Neon is the selected competition target; this is not a measured choice for this harness and does not establish free local access. The official published native-harness baseline is 0.507 ± 0.003 for Gemini 4 Neon/agy versus 0.483 ± 0.014 for Opus 5.5/claude-code on 56 hidden tasks, checked 2026-12-27. These aggregate external baselines support selecting Neon; they are not our dev scores, a harness comparison, or evidence of transfer/improvement. [Official leaderboard](https://ple-bench.com/). Any comparison model and judge must have verified free access under the current limit, with the setup accurately disclosed. Use the same harness settings, task revision, judge and machine for comparisons. Only one declared model is used by a submitted harness.

## Zero-cost work and conditions for live evaluation

The [provider feasibility review](ZERO_COST_FEASIBILITY.md) records operational constrained Codespaces/Groq pilots, not a confirmed full-evaluation solution. Actual-engine two-turn tool probes and one four-request synthetic memory-MCP probe pass. The latter does not exercise actual Docker/proxy execution or the multiphase controller. The older private official proxy check passed build/model/listen/smoke/cancel, but files/MCP warned and missing artifacts left ready=false. A supported free-judge override is identified, but compatibility/capacity across all 17 judge-dependent tasks, larger-context acceptance, and all-task resource behavior remain unverified.

The previous $500 stage-allocation plan is superseded and provides no current spending authority. The current allocation for **every stage is $0**. Do not use paid endpoints or provision paid instances. A free-trial offer is insufficient unless all potential charges, including excess usage, storage and egress, are prevented. Model call/token governors and cloud budget alerts do not enforce zero billing.

| Stage | Current permitted work | Condition before advancing |
|---|---|---|
| Dataset preparation | Complete: canonical pinned archive and all LFS objects verified | Preserve gated data privately; extract on case-sensitive Linux before use |
| Software preparation | Recovery cc6cc83: 85 standalone tests; frozen local GPT32 kit check ready=true with warnings; main Neon offline checks pass | Recovery retry completed with measured zero; completed 813 build/test history is separate |
| Model and compute access | Free host, privately configured Groq key, and two-model synthetic tool round trips verified | Recheck quota/disk and maintain $0 safeguards; supported free-judge setup identified, all-17 compatibility unverified |
| Limited task pilots | Seven measured zeros, including recovery wind32 on cc6; GPT16 separately unmeasured | Control unrun; no causal review/recovery benefit estimate |
| Two-model full development evaluation | Conditional; no promise of feasibility | Both free models, compatible free judge, sufficient free compute/time, all 29 tasks |
| Ablations and final artifact replay | Conditional on remaining free capacity | Matched configurations and honest reporting of all measurements |

The Mac has 8 GB physical RAM and Docker approximately 3.83 GiB with 8 CPUs. It is a poor fit for the declared resource envelopes, so retain it for code and synthetic checks. The source audit found aggregate caps of 4 CPUs / 8.25 GiB for the smallest stack and 6 CPUs / 16.25 GiB for the largest. These are usage ceilings, not reservations or an enforced aggregate minimum: `default_trials()` estimates concurrency and clamps it to at least one; the inspected preflight does not reject undersized hosts. [Official source](https://github.com/google-research/ple/blob/main/eval/run.py), [Docker semantics](https://docs.docker.com/engine/containers/resource_constraints/).

The observed GitHub Free account offers 2 cores / 8 GB / 32 GB disk or 4 cores / 16 GB / 32 GB disk; no 8-core option was shown. Initial allowance was 120 core-hours / 15 GB-month; it is not the remaining balance. The explicit $0 Codespaces “Usage blocked” budget remains. The prior four-core host was x86_64 with local Docker memory 16,770,457,600 bytes and OS RAM 15,993 MiB. The replacement uses the same machine size; recheck its actual resources. Initial free disk was about 13 GB; the post-preparation 16 GB-free reading is historical. Recheck disk and quota before each run. The selected task `data-center-site-model` has aggregate caps of 4 CPUs / 8.25 GiB and needs no LLM judge. Larger tasks may be attempted unchanged and sequentially, but memory, OOM, timing, and disk behavior require observation. Run the kit **on the evaluation machine with local Docker**; remote `DOCKER_HOST` is unsupported. [Official evaluation guidance](https://github.com/google-research/ple/blob/main/eval/README.md).

Two models across 29 tasks can consume up to 348 task-hours at six hours each, before grading/setup. The provisional shorter ceiling and sixteen-call profiles are not calibrated for engineering quality. The pilot's phase-limit result motivates a bounded resource experiment, not a promise that more calls improve score. Preserve both original failures with unknown unmetered usage and corrected results. Free quotas must cover all work; otherwise report missing coverage honestly. Pilot outputs are reusable only if generated by the exact frozen full-run configuration with valid artifact integrity. Generate the portable source archive from the final release commit outside this repository.

[Historical pilot results](PILOT_RESULTS.md) preserve all frozen sources, profiles, API/grading failures, measured zeros, unknown usage, and bounded artifact audits. No matched control has completed, so no causal reviewer benefit is established. Do not repair a grader report into a reward or credit later fixes with earlier results.

[Full-evaluation feasibility](TASK_FEASIBILITY.md) records 12 checks-only and 17 judge-dependent tasks, byte-screening limits, and conditional quota/compute arithmetic. These are not measured runtime forecasts. All-17 judge compatibility/capacity and remaining allowances still constrain all-29 coverage.

The frozen wind audit found reviewer filesystem writes despite prompt-only restrictions. Runtime 813788b removes arbitrary reviewer shell/write/edit tools and rejects them at dispatch, replacing them with fixed read-only inspectors and scalar arithmetic. It trusts provider read-only MCP declarations and is not an OS-wide sandbox. Unsupported document/engineering validation must remain incomplete. Wind32 exercised this restriction and still scored zero under a changed profile. Current cc6cc83 adds bounded tool-error recovery. Its completed matched-budget retry scored zero: worker progress followed a recovery event, but repair failed on a later tool-use error and both XLSX files were rejected. The recovered ZIP passed CRC with all five members empty. This single retry establishes no causal reliability or score improvement and does not change the earlier result.

## Local judge candidate

The official evaluator permits a private `JUDGE_BASE_URL=https://api.groq.com/openai/v1`, `JUDGE_API_KEY` from the existing Free key, and `JUDGE_MODEL=qwen/qwen3.8-27b`. Explicit judge settings override the harness proxy. Qwen accepts images but limits requests to three (2,048 tokens each); text-only `openai/gpt-oss-120b` cannot cover rendered-page requests. [Supported configuration and provider limits](ZERO_COST_FEASIBILITY.md#supported-free-judge-configuration-local-only), [official evaluator](https://github.com/google-research/ple/blob/40357c967e22240509792623c54ffd4a61e044d3/eval/README.md).

No live judge trial has run; compatibility/capacity for all 17 tasks is unverified. Judge calls bypass the harness governor and share free quotas. Test an unchanged official task under bounded resources before claiming coverage; preserve failures, and keep the same disclosed judge across comparisons. An alternative judge approximates the leaderboard judge. Do not alter rubrics, images, or graders to force quota fit; no private graders were inspected for this configuration finding.

## Comparisons and failure analysis

1. Freeze the official toolkit commit and resolved dataset revision. Record machine architecture, Docker allocation, model identifiers, judge settings, harness commit and environment flags in the experiment notebook. Apple-silicon emulation affects timed tasks; comparisons must use matching hardware.
2. A planned ablation will compare the primary model with verification enabled and disabled on the same tasks; the initial compatibility pilots do not make this comparison. Record total score, hard-constraint feasibility where explicitly available, exact deliverable completeness, latency, token use, and cost. These are hypotheses until measured; a verifier may reduce score or consume time needed for the worker.
3. Freeze the best justified configuration before the full 29-task runs. Do not select best outputs across trials. The official exporter must produce the submitted artifacts for the frozen harness. Keep experiments and final runs separate.
4. Reserve a matched subset of dev tasks for confirmation after choosing settings. Report that all dev tasks are public and development-tuned; these results are not a hidden-test generalization estimate.
5. After both full runs, inspect low-scoring outputs and grade diagnostics. Manually assign supported categories: missing deliverable, invalid format, numerical error, unit error, infeasible design, misread source, incomplete requested work, tool failure, timeout or unknown. Record evidence privately by task and run; publish concise findings. An unmeasured task is an evaluation coverage gap, not proof of engineering failure.
6. Repeat ambiguous judge-dependent cases under identical settings only if verified free capacity remains. Report all attempts and variance; never present the best stochastic outcome as the mean. Regrade saved artifacts when only the judge failed, using the verified free judge.

Primary comparisons: measured full-set means after all 29 tasks are evaluated; any missing-as-zero coverage-adjusted aggregate must be labeled separately from measured performance; measured-only mean with coverage; per-task paired differences; input/output/cache tokens; runtime. Dollar figures need applicable verified prices or actual bills. Use score-vs-token and score-vs-runtime plots if pricing is unknown. Do not infer a Pareto frontier from unmatched subsets or a single run.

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

Main entry artifact import/review is accepted with one usable task, 28 missing, unchanged deliverables and a changed-harness/model warning; the artifacts are included in this release tree. The frozen local GPT32 profile passed the final kit check with warnings; main Neon validation/artifacts pass separately, without a live Neon check. [Check scope](CHECK_RESULTS.md). The last command must report `ready to submit` before claiming kit readiness. The [artifact rules](https://github.com/google-research/ple/blob/40357c967e22240509792623c54ffd4a61e044d3/docs/artifacts.md) permit partial coverage: missing tasks score zero, while no usable task causes rejection. A usable folder is a packaging/content-presence determination, not a positive engineering grade. Full two-model coverage is a rubric goal, not a technical gate. Finalize the actual supported figures, architecture diagram, failure analysis, pinned commit and Kaggle write-up without blocking an otherwise eligible authorized submission solely for more evaluation. The deadline observed by the parent agent on the live competition page is January 5, 2027 at 23:59 UTC; recheck the live timeline before final submission.

Sources: [official evaluator guide](https://github.com/google-research/ple/blob/main/eval/README.md), [artifact requirements](https://github.com/google-research/ple/blob/main/docs/artifacts.md), [model configuration](https://github.com/google-research/ple/blob/main/docs/models.md), [Kaggle competition](https://www.kaggle.com/competitions/physical-engineerings-last-exam/overview). Analysis schema was inspected in official commit `40357c967e22240509792623c54ffd4a61e044d3`.
