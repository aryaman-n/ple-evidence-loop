# Access needed before the first real evaluation

Prepared on 2026-12-27. Model/cloud budget authorized: **US$500 total**. Paid model calls and cloud instances started by this work: **none**.

1. Sign in to [Kaggle](https://www.kaggle.com/competitions/physical-engineerings-last-exam/overview), review eligibility and rules, and join the hackathon under your one competition account. The agent has not accepted the binding competition rules on your behalf.
2. Sign in to [the PLE dataset on Hugging Face](https://huggingface.co/datasets/google/physical-engineerings-last-exam), review and accept the dataset access conditions, and request access. The dataset is gated; do not use mirrors to bypass the gate. Once approved, configure a read token locally using the Hugging Face CLI. Do not paste tokens into chat.
3. Configure a paid or local model endpoint and a compatible judge. Google Cloud is optional for local development. Keep API credentials outside `ple-entry`; if using the official Google proxy, follow `ple-official/docs/models.md`. Verify endpoint availability and current prices before any paid call.
4. Choose a larger x86_64 evaluation machine with local Docker (at least 6 CPUs and 24–32 GB RAM recommended here). The current 8 GB Mac cannot fit the full official stack. Obtain a quote and enforce the experiment plan's compute allocation before provisioning. A remote Docker socket from the Mac will not work with the kit.
5. Run a small paid pilot, reconcile actual costs, then freeze settings for two complete 29-task runs if the forecast fits the remaining budget. Record the models, judge, dataset revision, toolkit commit, flags, and all outcomes. Do not report mock tests as PLE performance.

GitHub connector identifies the account as `hades-02`; no remote repository has been created or published. The entry is a separate local repository. Publication should use the evaluated release, with actual artifacts and the final SHA. Keep account and billing setup separate from the public repository.

The required score-vs-compute and failure figures depend on real evaluations; only architecture/cover art is prepared. `WRITEUP_DRAFT.md` is deliberately marked unfinished. Do not submit that draft as if it were an evaluated result.
