# PLE Evidence Loop

A working implementation candidate for Google's Physical-Engineering's Last Exam harness competition. **Not yet evaluated on PLE and not ready to submit.** No benchmark score is claimed.

**Current spending limit: $0 total.** This supersedes the earlier $500 authorization. No paid APIs, judging, cloud compute, storage, or other paid resources may be used. No paid resources have been used by this work.

The official `custom-openai` streaming engine is extended with artifact-first work, an independent review context, bounded repairs, and a shared resource governor. See [WRITEUP_DRAFT.md](WRITEUP_DRAFT.md) and [NOTICE](NOTICE) for design and attribution. Code is Apache-2.0; original documentation is CC BY 4.0.

## Local tests

Python 3.12 is recommended. Install `requirements.txt` into a virtual environment, then run from this directory:

```sh
python -m unittest discover -s tests -v
```

Tests use synthetic fixtures and mocked model replies. They spend no model credits and are not benchmark evaluation.

Current software suite: **36 passed**, including two regressions for retaining provider-reported usage from unfinished streams. The earlier checkpoint passed 34 tests. The current code, including the usage-accounting fix, now passes official `kit validate` and `kit build`; the new bundle is 115 MiB.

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

Commands that contact model or judge endpoints may run only with verified free access and no possibility of paid usage under the current $0 limit. No live model/judge endpoint is configured. Keep credentials in `local.env` in the **kit directory, outside this entry**. Do not paste keys into chat or commit them. The official model proxy requires `MODEL_PROXY_URL` and `MODEL_PROXY_KEY`; its usual Vertex configuration is billed and is not authorized now. Judge settings are described in the official `eval/README.md`.

Dataset access is approved and the user-approved official Hugging Face OAuth CLI login succeeded; local authentication is available. The canonical private archive `../private-data/ple-dev-a10b6d1b56534e2b029615b9df903e13d0a20ad7.tar.gz` is fully verified: 33,416 files, 955,890,946 uncompressed bytes, 29 tasks, and all 166 unique LFS objects checked. Extract it on a case-sensitive Linux host; the raw Git checkout and original partial download are not usable evaluation directories. A free model endpoint, compatible free judge, and adequate free evaluation machine remain prerequisites for live runs.

The live competition also permits personal API or local-model evaluation and switching to the sponsored target before submission, with the local model/judge disclosed. Use separate entry checkouts for comparisons so artifacts remain attributable. The submitted runtime calls only its declared model.

Install Harbor in the evaluation machine using the pinned official command:

```sh
uv tool install harbor==0.20.0 --with websockets
```

The current Mac has 8 GB physical RAM and Docker has about 3.83 GiB. That is below the official full-evaluation requirement (at least 6 CPUs and 16.25 GB for the largest task plus serving stack). The full kit needs a larger x86_64 machine with local Docker; a remote `DOCKER_HOST` is not supported. No adequate free machine has been identified. Paid provisioning is not authorized, and paid usage has not started.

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
