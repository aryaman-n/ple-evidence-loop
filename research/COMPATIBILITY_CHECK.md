# Official local check evidence

UTC date: 2026-12-28. Source: `cc6cc83bed6cdac0970a38e3b7b15546374e92a1`.

Compatibility evidence only; not a benchmark score or submission.

The check exercised the frozen cc6 GPT-OSS development profile. It did not exercise the current main Gemini 4 Neon configuration; Neon performance and live compatibility remain unmeasured.

| Stage | Official status |
|---|---|
| submission.yaml | pass |
| files | pass |
| build | pass |
| model | pass |
| listen | pass |
| smoke | pass |
| mcp | warn |
| cancel | pass |
| artifacts | warn |

Official ready: `True`. Exit: `0`. Wall seconds: `1093.82`.

Token/call totals are incomplete observed lower bounds; see the sanitized JSON. Missing usage is unknown. No dollar or remaining-quota estimate is made.

Observed upstream attempts: 15; recorded smoke/MCP input tokens: 7316; output tokens: 300. Upstream attempts without matched metered harness usage: 8.

The MCP check completed the protocol, but its output did not match the expected synthetic file content.

The artifact check reported 1/29 usable task exports; 28 task folders were missing. This is export compatibility, not a passing engineering score.

Cleanup recorded 2/2 credential paths removed and 3/3 process groups stopped. New container absence verified: `True`. Docker networks were not assessed.

The model alias was `google-cloud/gpt-oss-120b`, routed locally to Groq Free. This does not establish exact competition gateway equivalence.
