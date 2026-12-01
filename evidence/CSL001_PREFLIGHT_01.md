# CSL-001 PREFLIGHT-01: Windows offline preflight record

**Operation:** SUBUTAI. **Activation: NONE.** **No market data collected.**

| Field | Value |
|---|---|
| Result | **PASSED** (offline preflight only) |
| Executed by | Founder, on the founder's Windows machine |
| Reported to Claude | 2026-11-30 22:04 ET, via the PREFLIGHT-01 return (relayed by GPT) |
| Plan timestamp | 2026-12-01T03:01:08Z |
| Implementation commit | `2e7fc64176638860d479ebaed09271aed27b7beb` (Codex, `codex/csl001-sub001`) |
| Specification candidate | `ec4cdb5407406df0e774d10d75debe01fc0876c2` (Claude, feasibility requirements revision 5) |
| Environment | Windows, PowerShell, Python 3.12.10 |

## Reported results

| Check | Reported result | Expected value (spec revision 5) |
|---|---|---|
| Synthetic tests | 19/19 passed in 0.161 s | All pass (Claude observed 19/19 on Linux, Python 3.13.18) |
| `implementation_sha256`: `csl001_alpaca_probe.py` | Matched | `2d1691011c21fce122daf573a426eb1ac45b440d7a896904537029dfa5830937` (LF) |
| `implementation_sha256`: `csl001_data_probe.py` | Matched | `34ded241a51560091a0402f33b10c58b51599897b78b3aced376b1290359871f` (LF) |
| `window.sample_closes_sha256` | Matched | `1afb74e15bc99fd26977a8a0955cd57c0243e75a671d11c8507454e9e4776ed8` |
| `report_version` | 3 | 3 |
| Offline plan (`--end 2026-11-30T00:00:00Z --days 90 --quote-samples 2000`) | Succeeded, no network | Status `planned` |
| Working tree | Clean | Clean |
| Market data | None collected | None |

## Evidence classification

| Field | Value | Scope |
|---|---|---|
| CLAIM_BASIS (founder) | COMPUTED: founder-executed, transcript-supported | As stated in the PREFLIGHT-01 return |
| CLAIM_BASIS (Claude's record) | **DOCUMENTED**. Claude did not see the transcript or run the Windows preflight. This record restates the founder's report | — |
| EVIDENCE_LIFECYCLE | **REPRODUCED** in the Windows environment, **limited to synthetic tests and offline planning** | Says nothing about Alpaca availability, data quality, quote coverage or any evidentiary level above 1 |

## What this does and does not establish

- **Establishes:** the pinned implementation and its tests run on the founder's Windows Python 3.12. The checkout produced the pinned LF source hashes, so CX-16 was avoided. The deterministic plan reproduces the pinned sample list.
- **Does not establish:**
  - that Alpaca's public endpoints are reachable without credentials;
  - any PR-1 to PR-8 outcome;
  - data suitability, execution-model validity or economic value.
  Synthetic success is not empirical suitability.

## Open before the execution release

- FD17 (PR-6 = 0 changed days): **pending founder authorization**.
- GPT final convergence review and a separate feasibility execution release.
- Transcript retention: if the founder wants this record upgraded from DOCUMENTED, the PowerShell transcript can be committed here with its SHA-256.

## Confirmation (SUB-003)

The founder re-confirmed PREFLIGHT-01 as **PASSED** in SUB-003 (2026-11-30), with the same implementation (`2e7fc64`), specification (`ec4cdb5`), environment and results. Gemini acknowledged the return and preserved its reviewer exposure limitations. The record's classification is unchanged.
