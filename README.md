# PLE Evidence Loop

A working implementation candidate for Google's Physical-Engineering's Last Exam harness competition. **Not yet evaluated on PLE and not ready to submit.** No benchmark score is claimed.

Private source repository: [aryaman-n/ple-evidence-loop](https://github.com/aryaman-n/ple-evidence-loop). The source checkpoint is backed up to this private repository. An evaluated release with matching artifacts, reviewer GitHub App access and final public access remain pending.

**Current spending limit: $0 total.** This supersedes the earlier $500 authorization. No paid APIs, judging, cloud compute, storage, or other paid resources may be used. No paid resources have been used by this work.

The official `custom-openai` streaming engine is extended with artifact-first work, an independent review context, bounded repairs, and a shared resource governor. See [WRITEUP_DRAFT.md](WRITEUP_DRAFT.md) and [NOTICE](NOTICE) for design and attribution. Code is Apache-2.0; original documentation is CC BY 4.0.

## Local tests

Python 3.12 is recommended. Install `requirements.txt` into a virtual environment, then run from this directory:

```sh
python -m unittest discover -s tests -v
```

Tests use synthetic fixtures and mocked model replies. They spend no model credits and are not benchmark evaluation.

The [optional local pilot profile](profiles/README.md) reduces outputs and tool results, requests MCP schemas on demand, and adds request pacing and a serialized-byte guard. It is untested against a live provider and must not be reported as the default reviewed harness.

Current software suite: **42 passed**, including regressions for unfinished-stream usage, optional request-size guards, and request pacing. The earlier checkpoint passed 34 tests. The current code, including the optional free-pilot controls, passes official `kit validate` and `kit build`; the new bundle is 115 MiB.

## Official validation and evaluation

Keep this entry in its own Git repository beside the [official kit](https://github.com/google-research/ple). The starter used kit commit `40357c967e22240509792623c54ffd4a61e044d3`. From the kit directory:

```sh
uv run python -m kit validate ../ple-entry
uv run python -m kit build ../ple-entry
uv run python -m kit check ../ple-entry --env-file local.env --cancel-test
uv run python eval/run.py ../ple-entry --env-file local.env --trials 1
uv run python -m kit artifacts ../ple-entry
uv run python eval/run.py --artifacts ../ple-entry --env-file local.env
```

Commands that contact model or judge endpoints may run only with verified free access and no possibility of paid usage under the current $0 limit. Groq’s signed-in account is confirmed Free, with actual organization limits checked, but no API key exists or is configured locally. No live model call has been made. Keep credentials in `local.env` in the **kit directory, outside this entry**. Do not paste keys into chat or commit them. The official model proxy requires `MODEL_PROXY_URL` and `MODEL_PROXY_KEY`; its usual Vertex configuration is billed and is not authorized now. Judge settings are described in the official `eval/README.md`.

Dataset access is approved and the user-approved official Hugging Face OAuth CLI login succeeded; local authentication is available. The canonical private archive `../private-data/ple-dev-a10b6d1b56534e2b029615b9df903e13d0a20ad7.tar.gz` is fully verified: 33,416 files, 955,890,946 uncompressed bytes, 29 tasks, and all 166 unique LFS objects checked. Extract it on a case-sensitive Linux host; the raw Git checkout and original partial download are not usable evaluation directories. A verified subset for the site-model pilot has now been transferred to a free Linux Codespace. Remote local-Docker preflight and the local-only pilot build have passed; API credential creation remains pending; the site-model pilot does not need a model judge.

The live competition also permits personal API or local-model evaluation and switching to the sponsored target before submission, with the local model/judge disclosed. Use separate entry checkouts for comparisons so artifacts remain attributable. The submitted runtime calls only its declared model.

Install Harbor in the evaluation machine using the pinned official command:

```sh
uv tool install harbor==0.20.0 --with websockets
```

The current Mac has 8 GB physical RAM and Docker about 3.83 GiB, leaving little headroom against the official declared container limits. This is a poor fit for real evaluation, not a formal prohibition: container CPU/RAM settings are caps, not reservations, and the inspected kit uses their sum to estimate concurrency rather than reject a smaller host. The guide recommends 6 CPUs / 16.25 GB for the largest stack; actual usage may be lower. [Official evaluation guide](https://github.com/google-research/ple/blob/main/eval/README.md), [concurrency code](https://github.com/google-research/ple/blob/main/eval/run.py), [Docker cap semantics](https://docs.docker.com/engine/containers/resource_constraints/).

The verified GitHub browser account is `aryaman-n`; connector account `hades-02` is different. Codespaces initially showed unused 120 core-hours / 15 GB-month and an explicit $0 budget with “Usage blocked.” GitHub CLI authentication is complete, and an included-quota 4-core Codespace was prepared and is now verified stopped. It is verified x86_64 with local Docker reporting 16,770,457,600 memory bytes; the OS reports 15,993 MiB RAM. Initial free disk was about 13 GB. Remote preparation completed: official local-Docker preflight and the local-only pilot build passed, producing a 115 MiB bundle with reported build time of 48 seconds. At completion, `/workspaces` showed 32 GB total / 14 GB used / 16 GB free. Shutdown is now verified by the API; the Codespace is stopped. This build is not a live model test, PLE score, or competition-readiness result. Current included-quota consumption has not yet been reconciled. No paid usage or model call has occurred. The 4-core choice covers the conservative 4-CPU / 8.25-GiB site-model pilot envelope. Larger unchanged tasks may also be attempted sequentially because summed caps are not an admission threshold; completion, OOM risk, timing effects and score comparability remain unmeasured. Use Docker local to the evaluation host; remote `DOCKER_HOST` is unsupported. [Current feasibility review](research/ZERO_COST_FEASIBILITY.md).

## Submission

Deadline observed on Kaggle: **2027-01-05 23:59 UTC**. A valid entry needs the evaluated code, generated unpacked artifacts, passing official checks, a GitHub repository, and a Kaggle write-up of no more than 2,000 words. Include a cover image, architecture figure, score-versus-compute plot, and a 29-task failure breakdown. The cross-model rubric asks for all 29 tasks on at least two models.

After real evaluation, retain the generated manifest unchanged, commit matching code and artifacts, and run `kit check` until it explicitly reports `ready to submit`. The final SHA comes from `git rev-parse HEAD`. Add the repo under Project Links, the SHA at the top of the write-up, and submit rather than leaving a draft. Confirm the live rules before submission.

## Limitations

The hypothesis that review improves score/cost is untested. Reviewer Bash access is instructed read-only, not sandbox-enforced. Model-generated verification can be wrong. Token and call caps do not guarantee a dollar cap, and provider invoices may include usage missing from interrupted replies. Original project files and hidden task content are not persisted in harness logs; evaluator-managed logs and required dev artifacts are separate.

Image inspection supports PNG/JPEG files in the task container. Image-only MCP responses are not currently forwarded as multimodal input; the agent must obtain/render a task file or use text-based tool evidence. This can limit document/CAD tasks and needs measurement.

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
