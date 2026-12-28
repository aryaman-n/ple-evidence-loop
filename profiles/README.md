# Optional constrained local pilot

The sponsored configuration at the repository root is unchanged. `free-pilot.env.example`
contains nonsecret settings for a separate local experiment. It has not been validated
against Groq or a benchmark task. It intentionally disables independent verification,
the extra engineering-contract prompt and images; report it as an ablation, not as the
full submitted system.

After the account is confirmed Free with no paid upgrade, use a separate local entry
configured for the verified model and endpoint. Copy the profile values into that
entry's `submission.yaml` `env` mapping as quoted strings. Keep API credentials in an
external env file; do not put them in this repository. This file does not select a
provider and does not authorize an API request.

The profile caps each response at 1,024 tokens and each task at eight API attempts,
including retries and compaction. Tool results are explicitly middle-clipped to
1,200 characters. Complete MCP schemas remain discoverable using `mcp_find`; the
full catalog is no longer sent on every model turn. A single schema can still exceed
the request budget and will cause an explicit stop instead of silent schema truncation.

Every request is measured after message/provider conversion, including tool schemas,
against a 24,000-byte serialized envelope. **Bytes are not tokens. This is not a
guarantee of fitting an 8,000-token quota.** Provider tokenization, tool formatting,
reasoning accounting and account-specific limits still need a real capped pilot.
The original instruction is never trimmed by this guard; an oversized request stops
before transmission with a size-limit diagnostic. Existing context compaction can
shorten prior history, but the size guard also applies to its model requests. Large
tasks may therefore stop without generating a useful artifact.

All attempts share a 65-second minimum start interval inside one harness session.
This includes retries and compaction and respects the remaining phase deadline.
Run only one pilot process at a time. Pacing is not an organization-wide quota ledger
and does not cover separate judge calls, other processes, previous runs or other users.
The provider's Free limits remain authoritative. Stop on quota exhaustion; do not
enable billing. Daily request/token capacity and judge requirements must be budgeted
separately before scheduling another task.

Default behavior is preserved when `PLE_REQUEST_MAX_BYTES=0`,
`PLE_MIN_REQUEST_INTERVAL_SEC=0`, `TOOL_RESULT_CHARS=30000` and
`MCP_CATALOG_ONLY=0`. The first two controls are disabled by default.

`PLE_REQUEST_BUDGET_HINTS=1` enables request-budget guidance (default `0`).
Both completed wind32 profiles enabled it, but no controlled comparison isolates
its effect; those mixed-profile results establish no hints benefit.
Each ordinary worker or repair request receives the remaining phase/global request
allowance, including that attempt and accounting for retries and compaction. At
three or fewer attempts, it adds guidance to save and reopen required deliverables
before reporting their paths and checks. Notices are temporary, count toward the
request-size guard, and leave stored history, reviewer requests, compaction requests
and forced summaries unchanged. This guidance does not reserve a final response or
guarantee completion; no score improvement has been established. The example profile
does not enable it.
