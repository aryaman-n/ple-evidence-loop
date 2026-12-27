# PLE rules and current readiness

Verified against live official pages on 2026-12-27. This is a practical summary; the full rules govern.

## AI use

- **Coding agents:** explicitly supported by the [official PLE coding-agent guide](https://ple-bench.com/competition/agents), which instructs an agent to build, check, and run the harness. Using AI coding assistance is therefore contemplated by the organizers.
- **Hackathon Writeup drafting:** no explicit prohibition was found in the PLE rules and overview checked. This is not a blanket guarantee covering every use or future rule update.
- **Discussion posts and comments:** [Kaggle's Community Guidelines](https://www.kaggle.com/community-guidelines) explicitly limit generative AI use there to translating original content and spelling/grammar checks or edits. A dedicated Hackathon Writeup is a distinct submission flow; do not post an AI-written draft as a Discussion thread.
- **Truthfulness and rights:** the participant remains responsible for original work, appropriate rights/licenses, attribution, and truthful claims. AI output cannot substitute for real results. The PLE [rules](https://www.kaggle.com/competitions/physical-engineerings-last-exam/rules) permit external models and automated ML tools subject to licensing, accessibility, and their reasonableness standard.
- **Dataset use:** the [Hugging Face dataset terms](https://huggingface.co/datasets/google/physical-engineerings-last-exam) permit inference, including external model APIs, but prohibit training, fine-tuning, and distillation on the data. Dataset access is gated. The competition also restricts data sharing outside eligible participants.
- **Final runtime:** call the single declared sponsored model through evaluator-provided access. External model servers, custom keys, hosted search, and unrelated network APIs cannot be used in Stage 2. Local development may use personal APIs or local models, with the setup disclosed. No hard-coded benchmark answers or hand-improved exported artifacts. See the [model contract](https://github.com/google-research/ple/blob/main/docs/models.md) and [artifact contract](https://github.com/google-research/ple/blob/main/docs/artifacts.md).

## Participant eligibility

The [competition rules](https://www.kaggle.com/competitions/physical-engineerings-last-exam/rules), sections B and C, require:

1. A registered Kaggle account, registration for the competition, and acceptance of its rules. Only one Kaggle account and one team per person.
2. At least 18 years old **and** the age of majority where you live, unless the sponsor grants an exception and obtains appropriate parental/guardian consent.
3. Compliance with residence, sanctions/export-control, and local-law restrictions. The stated excluded locations are Crimea, the so-called Donetsk and Luhansk People's Republics, Cuba, Iran, and North Korea; persons/entities subject to applicable U.S. controls or sanctions are also excluded.
4. No more than five team members and one submission per team.
5. Any required employer/institution authorization if entering on its behalf. Certain sponsor/Kaggle-related employees and affiliates may participate but are not prize-eligible. Winners must satisfy identity, tax, licensing, and other prize-document requirements.

No engineering degree or professional engineering license is listed as an entry requirement. The rubric's comparison with a licensed engineer's workflow is a technical-analysis requirement, not a requirement that the entrant personally hold that license. Eligibility has not been verified for this user.

## Submission requirements and current status

Source: [live overview and evaluation rubric](https://www.kaggle.com/competitions/physical-engineerings-last-exam/overview).

| Requirement | Current status |
|---|---|
| Submit by January 5, 2027, 23:59 UTC | Pending |
| Dedicated Kaggle Writeup, at most 2,000 words | Draft saved locally; not submitted |
| Cover and architecture diagram | Prepared |
| Score-versus-cost/compute and 29-task failure figures | Missing; require real evaluation |
| GitHub Project Link and exact 40-character commit SHA | Private source-backup repository [aryaman-n/ple-evidence-loop](https://github.com/aryaman-n/ple-evidence-loop) contains the source checkpoint; evaluated release SHA pending |
| Root harness entry point, submission.yaml, compatible license | Prepared; Apache-2.0 attribution retained |
| Generated unpacked artifacts, at most 512 MiB / 10,000 files, no LFS/symlinks | Missing |
| Passing official kit check and kit artifacts | Current configuration/build pass; 42 software tests pass; full check blocked; no artifacts |
| Public repository at competition close; reviewer GitHub App if private during competition | Repository is private; reviewer App access and final public access pending |

The five Stage 1 criteria total 100 points:

| Criterion | Points | Required evidence |
|---|---:|---|
| Insight and failure analysis | 25 | Real failures, controlled ablations, and unsuccessful ideas |
| Engineering reasoning | 25 | Concrete dev-task analysis compared with a licensed engineer's workflow |
| Cross-model generalizability | 15 | All 29 dev tasks on at least two models, ideally different families |
| Efficiency and scaling | 20 | Score against compute budget, supported plateau/headroom analysis |
| Clarity and visuals | 15 | Clear explanation and all required figures within the word limit |

Top 100 eligible Stage 1 entries advance. Stage 2 runs 56 hidden tasks three times each. Prizes rank mean test score among systems on the performance–cost Pareto frontier, with at least 0.138 mean score required for prize eligibility. Software tests alone do not establish any of these performance criteria.

## Verified account and work status

The live Hugging Face dataset page confirms account access, and the user-approved official OAuth CLI login completed successfully. Local authentication is available. The canonical private archive for dataset revision `a10b6d1b56534e2b029615b9df903e13d0a20ad7` is complete and verified: 33,416 files, 955,890,946 uncompressed bytes, 29 tasks, and 166 unique LFS objects checked. It preserves case-sensitive paths and must be extracted on a case-sensitive Linux host; the raw checkout and original partial download are not usable evaluation directories. Kaggle sign-in and competition registration remain unresolved; no competition submission has been made.

GitHub CLI authentication as `aryaman-n` succeeded. The account initially showed unused 120 core-hours / 15 GB-month and an explicit Codespaces $0 “Usage blocked” budget. A free-quota 4-core Codespace was prepared and is now verified stopped; its verified host details are: x86_64, local Docker, 16,770,457,600 Docker memory bytes, 15,993 MiB OS RAM, and about 13 GB free disk initially. Verified pilot and unchanged task files are transferred; official local-Docker preflight and the remote local-only pilot build passed (115 MiB bundle; reported 48 seconds). At completion, `/workspaces` had 32 GB total / 14 GB used / 16 GB free. Shutdown is now verified by the API; the Codespace is stopped. This is package/build evidence, not a live model or competition-ready evaluation. Connector account `hades-02` is different. The 4-core option covers a smaller pilot’s conservative declared limits; larger unchanged tasks can potentially run sequentially because caps are not reservations and the inspected kit has no aggregate capacity admission check. Runtime success and score comparability remain unmeasured. Groq Personal / Default Project is confirmed Free; actual limits for the selected GPT-OSS and Qwen models are 10 RPM / 100 RPD / 8,000 TPM / 200,000 TPD. No API key exists or is local yet; user credential-creation completion is pending. Inference ZDR remains Disabled with no setting change. Live inference compatibility and measured resource behavior remain unverified; a compatible free judge is also needed for judge-based tasks. [Resource findings and sources](research/ZERO_COST_FEASIBILITY.md). No development task or paid model/cloud run has been made by this work. The user's latest instruction sets a hard **$0 total spending limit**, superseding the earlier $500 authorization. Free local work may continue; paid calls, billing activation, and paid cloud resources are not authorized. There is no valid PLE score yet.
