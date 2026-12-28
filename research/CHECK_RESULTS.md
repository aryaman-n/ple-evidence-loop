# Checked GPT profile and main Neon entry

On 2026-12-28, official kit `40357c967e22240509792623c54ffd4a61e044d3` reported **`ready=true`, exit 0** for the unchanged local recovery profile from runtime `cc6cc83bed6cdac0970a38e3b7b15546374e92a1`. This is interface and packaging evidence, not a benchmark score or submission receipt.

The checked profile was `ple-wind32-recovery-r1`, declaring `google-cloud/gpt-oss-120b` through a local alias to exact Groq GPT-OSS on Free. It retained its 32-attempt harness ceiling and 65-second spacing; the separate check proxy imposed a 20-attempt aggregate cap, with 15 actual upstream attempts. Runtime/configuration and retained artifact bytes matched the frozen package; only the optional ungraded trajectory was omitted.

Submission/files/build/model/listen/smoke/cancellation passed. MCP and artifacts warned: MCP completed the protocol but produced mismatching synthetic file content, and artifacts covered one usable task with 28 missing. The official readiness value preserves these warnings rather than treating them as passes. Exact timestamps, lower-bound usage, cleanup and limitations are in [the sanitized compatibility report](COMPATIBILITY_CHECK.md) and [fixed-field JSON](COMPATIBILITY_CHECK.json). This local route does not establish competition-gateway equivalence.

## Separate main-entry checks

The main `ple-evidence-loop` manifest passed official `kit validate` with `google-cloud/gemini-4-neon` and no declared egress. Official `kit artifacts --json` exited 0 and accepted the imported recovery export: one usable task, 28 missing, no problems, valid manifest, unchanged development set and no edited deliverables. It correctly reported **changed harness provenance**, because the generating local GPT profile differs from the main Neon configuration and subsequent documentation. [Bounded main artifact-review record](evidence/main_artifact_review.json).

The imported 850-byte ZIP and 473-byte final message remain unchanged. The ZIP passes CRC but all five members are empty. Its measured engineering score remains **0.0**; packaging acceptance is not a regrade. The main Neon model has **not** undergone the live model/listen/smoke/MCP/cancellation check. The permitted model switch after local artifact generation does not establish successful transfer to Neon.

The current public offline suite passed 87 tests, including two reporting tests beyond the frozen runtime's 85. Software checks are separate from model behavior. Frozen benchmark evidence and figure inputs remain unchanged; see [PILOT_RESULTS.md](PILOT_RESULTS.md). The release-preparation snapshot for repository publication, access and submission is in [readiness](../RULES_AND_READINESS.md); later publication receipts remain outside the repository.
