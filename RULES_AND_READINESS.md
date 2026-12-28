# PLE rules and current readiness

Release-preparation snapshot: 2026-12-28. Rules verified against live official pages on 2026-12-27. This is a practical summary; the full rules govern.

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

No engineering degree or professional engineering license is listed as an entry requirement. The rubric's comparison with a licensed engineer's workflow is a technical-analysis requirement, not a requirement that the entrant personally hold that license. The user explicitly confirmed meeting the age-of-majority, eligible-residence, one-account/team, and applicable employer-permission requirements, and confirmed entering solo. This is user attestation, not independent verification. Kaggle sign-in and joined competition membership have now been observed; the Writeup editor is open, without a final saved body or submission.

## Submission mechanics and current status

Source: [live overview and evaluation rubric](https://www.kaggle.com/competitions/physical-engineerings-last-exam/overview).

| Requirement | Current status |
|---|---|
| Submit by January 5, 2027, 23:59 UTC | Pending |
| Dedicated Kaggle Writeup, at most 2,000 words | Local body drafted; Kaggle title/subtitle/cover and three figure uploads prepared; final body not saved/submitted |
| Cover and architecture diagram | Prepared; architecture refreshed for current reviewer, with no performance-data claim |
| GitHub Project Link and exact 40-character commit SHA | Private [repository](https://github.com/aryaman-n/ple-evidence-loop); current recovery runtime `cc6cc83bed6cdac0970a38e3b7b15546374e92a1`; exact release SHA will be supplied in the external posting copy |
| Root harness entry point, submission.yaml, compatible license | Prepared; Apache-2.0 attribution retained |
| Generated unpacked artifact folder within the format/size rules, including at least one usable dev task | Main import/review accepted the unchanged recovery export: one usable task, 28 missing, no edits; changed-harness/model warning retained; artifacts included in this release tree |
| Passing official kit check and kit artifacts | Frozen cc6 local GPT32 kit check ready=true, exit0, with MCP/artifact warnings. Main Neon manifest/artifact validation passed; main Neon live check not run. [Exact scope](research/CHECK_RESULTS.md) |
| Public repository at competition close; reviewer GitHub App if private during competition | Repository is private; sharing permission, reviewer App access and final public access pending |

**Technical acceptance is separate from competitive quality.** The [artifact rules](https://github.com/google-research/ple/blob/40357c967e22240509792623c54ffd4a61e044d3/docs/artifacts.md) allow missing dev-task folders with warnings; those tasks score zero. They reject an entry if no dev task has usable artifacts, among other packaging failures. “Usable” means the required artifact layout/path/content checks pass, not a positive engineering grade. A zero-scoring but technically usable export can qualify. The [kit readiness predicate](https://github.com/google-research/ple/blob/40357c967e22240509792623c54ffd4a61e044d3/kit/check.py#L2185) requires no failed or untested checks, smoke not skipped, and no unresolved readiness reason; it does not require all 29 tasks or a positive score.

All-29 evaluation on at least two models is evidence requested for the **15-point cross-model generalizability criterion**. Incomplete coverage weakens that rubric evidence and a competitive claim; it is not by itself a kit rejection. Required write-up visuals and analysis should be supported by the actual available results. Do not defer an otherwise eligible authorized submission solely to chase complete coverage or a higher score.

## Rubric evidence

Partial [score/token](media/partial_score_tokens.png), [failure breakdown](media/partial_failure_breakdown.png), and supplemental [coverage](media/partial_coverage.png) figures include the completed recovery retry. They preserve seven measured zeros, one separately unmeasured grader failure, and unchanged distinct coverage. They do not replace full-29 failure/scaling evidence.

The five Stage 1 criteria total 100 points:

| Criterion | Points | Required evidence |
|---|---:|---|
| Insight and failure analysis | 25 | Real failures, controlled ablations, and unsuccessful ideas |
| Engineering reasoning | 25 | Concrete dev-task analysis compared with a licensed engineer's workflow |
| Cross-model generalizability | 15 | All 29 dev tasks on at least two models, ideally different families |
| Efficiency and scaling | 20 | Score against compute budget, supported plateau/headroom analysis |
| Clarity and visuals | 15 | Clear explanation and all required figures within the word limit |

Top 100 eligible Stage 1 entries advance. Stage 2 runs 56 hidden tasks three times each. Prizes rank mean test score among systems on the performance–cost Pareto frontier, with at least 0.138 mean score required for prize eligibility. Software tests alone do not establish any of these performance criteria.

## Current readiness

The user confirms solo eligibility; this is not independent verification. Kaggle is signed in as Aryaman Vaishya and joined. Its dedicated Writeup editor has title/subtitle/cover and all three figure-gallery uploads, but no final saved body or submission. Hugging Face access, authentication, and dataset archive verification are complete. Groq remains Free, the private local key is configured, and the $0 Codespaces block remains. Both task hosts are verified Shutdown. The final check host was confirmed stopped by API on 2026-12-28 at 11:46:07 UTC. Check cleanup removed two credentials, stopped three of three process groups and verified no new containers. Its 60-minute idle / 1,440-minute retention settings remain. Operational details are in SETUP_NEXT.md.

Limited measured coverage is GPT 2/29 and Qwen 1/29 across different frozen profiles, with no demonstrated review benefit. Both restricted-reviewer wind32 and its recovery retry scored zero. The retry archive passed CRC but all five members were empty. Main artifact import/review is accepted with missing-task and changed-harness/model warnings; it is not engineering validation. The local GPT32 kit check is complete and reports ready=true with warnings; main Neon offline configuration/artifact checks pass, but Neon has not been live-tested. Artifacts are included in this release tree. Remaining work is publication/access setup, repository-sharing permission and Kaggle final-body save/submission. Full-29 evaluation and failure/scaling evidence remain rubric/quality gaps; they are not additional all-29 kit gates. Detailed results and failure provenance belong in [PILOT_RESULTS.md](research/PILOT_RESULTS.md); operational steps are in [SETUP_NEXT.md](SETUP_NEXT.md).
