# CSL-001 PREFLIGHT-02: Windows offline preflight for the corrected implementation

**Operation:** SUBUTAI SUB-004. **Activation: NONE.** **No market data collected.** Formal feasibility status: **UNVERIFIED**.

| Field | Value |
|---|---|
| Result | **PASSED** (offline preflight only) |
| Executed by | Founder, on the founder's Windows machine |
| Reported to Claude | 2026-11-30 22:20 ET, via the PREFLIGHT-02 return (relayed by GPT) |
| Plan timestamp | 2026-12-01T03:17:53Z |
| Implementation | `9a4128fd8c3f46e728589a16c5448a15675b374d` (OA-01 v2 pin) |
| Execution handoff | `efbc4a58447bebe200d0061e57225601b45859bc` (`execution/CSL001_FEASIBILITY_SUB004.md`) |
| Environment | Windows PowerShell 5.1, Python 3.12.10 |

## Reported results

| Check | Reported | Expected (OA-01 v2 / requirements rev 5) |
|---|---|---|
| Synthetic tests | 22/22 passed in 0.253 s | All pass (Claude observed 22/22 on Linux, Python 3.13.18) |
| `implementation_sha256`: `csl001_alpaca_probe.py` | Matched | `fc1e50fe66ccde82df0a78f4f1cda113489229470b97b8ae9a3fe41d1b58cb82` |
| `implementation_sha256`: `csl001_data_probe.py` | Matched | `34ded241a51560091a0402f33b10c58b51599897b78b3aced376b1290359871f` |
| `window.sample_closes_sha256` | Unchanged | `1afb74e15bc99fd26977a8a0955cd57c0243e75a671d11c8507454e9e4776ed8` |
| `report_version` | 3 | 3 |
| Window | Unchanged | [2026-09-01T00:00:00Z, 2026-11-30T00:00:00Z), N = 2,000 |
| Working tree | Clean | Clean |
| Market data | None requested | None |

## Classification

| Field | Value |
|---|---|
| CLAIM_BASIS (founder) | COMPUTED: founder-executed, transcript-supported |
| CLAIM_BASIS (Claude's record) | **DOCUMENTED**. Claude did not see the transcript. "Matched" is taken as matching the OA-01 v2 pins listed above |
| EVIDENCE_LIFECYCLE | **REPRODUCED**, scoped to synthetic tests and offline planning behaviour |

**What this does not establish:** that Alpaca's quote density stays within the 16-page and 8,500-request limits, that the run will complete, or any PR-1 to PR-8 outcome. Synthetic success is not empirical suitability.

## Next

A **separate empirical retry release** is required before Run 01 attempt 2, in a fresh directory, under OA-01 §4. Attempt 1 (`2e7fc64`, seal `299b90bb…7e27`) stays preserved and unused.
