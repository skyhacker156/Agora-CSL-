# CSL-001 feasibility Run 01, attempt 1: FAILED (custody and failure record)

**Operation:** SUBUTAI SUB-004. **Activation: NONE.** **Formal feasibility status: UNVERIFIED.**
This record is the repository custody entry required by feasibility requirements revision 5 §4a. It records a failed attempt. It is not a feasibility result.

## 1. Custody

| Field | Value |
|---|---|
| Attempt | Run 01, attempt 1 |
| Status | **FAILED** (exit code 1). The run did not complete |
| Implementation | Codex `2e7fc64176638860d479ebaed09271aed27b7beb` (`report_version` 3) |
| Execution handoff | Codex `execution/CSL001_FEASIBILITY_RUN01.md` on `codex/csl001-feasibility-handoff` (`39b8a22`). Read by GPT and the founder; Claude did not review it before the run |
| Specification | Feasibility requirements revision 5 (`ec4cdb5`, file SHA-256 `3aee5a0a…b6b2`); FD17 authorized |
| Start (UTC) | 2026-12-01T03:09:01Z |
| End (UTC) | Not reported to Claude |
| Window | [2026-09-01T00:00:00Z, 2026-11-30T00:00:00Z), N = 2,000 (pinned) |
| **Externally anchored seal SHA-256** | **`299b90bb81c4d12c2881da1516a139761660e5c631fd547b2022e29d9f773e27`** |
| Seal verification | `--verify-snapshot` against this digest: **passed** (exit 0), as reported by the founder |
| Retained files | 402 raw response files, plus the failure record, request log and seal (founder-reported) |
| Second custody location | **Founder to confirm** (rev 5 §4a) |
| `implementation_sha256` / `window.sample_closes_sha256` in the failure record | **Matched the original pins** (`2d169101…0937`, `34ded241…871f`; `1afb74e1…76ed8`). Confirmed by GPT from the founder's diagnostic transcript (SUB-004 closure preparation). CLAIM_BASIS for Claude's record: DOCUMENTED (GPT relay; Claude did not see the transcript) |
| Raw market data | Not committed (custody rule) |

**This attempt is preserved permanently.** Its directory is never overwritten, rerun into or deleted. Later attempts use fresh directories (SUB-004 §III).

## 2. Failure

> `quotes page budget exhausted for 2026-09-16T18:03:00Z through 2026-09-16T18:07:00Z after 4 pages and 4000 rows`

- **Window identity** (COMPUTED by Claude from the pinned schedule): sample index **350** of 0 … 1,999, close **2026-09-16T18:05:00Z**, ±120 s. This matches the error text.
- The final four requests returned HTTP 200. This is not an access, rate-limit or authentication failure.
- **Classification: the CX-11 pagination risk, now materialized.** CX-11 (`reviews/CSL-001_FPR_RECONCILIATION.md`) predicted that the fixed 4 × 1,000-row quote budget per ±120 s window would abort the whole run if Alpaca's BTC/USD quote density were higher. The rev 5 §7 known limits said the same, and that the result would be UNVERIFIED. It is an implementation limit, not a data-quality failure.
- **Request accounting** (DERIVED, approximate): 2 history requests + 30 bar chunks + about 370 quote responses ≈ 402 files. So about 351 quote windows had been fetched with about 19 extra pages before window 350 used up its 4 pages. Dense windows exist, and more than 4,000 quotes fell inside 240 s in at least one window. Their frequency across the 2,000 windows is **unknown**.

## 3. Partial bar observations

Founder-reported values from the retained failure record. **They are not evidence of record.**

| Measure | Reported | Note |
|---|---|---|
| Expected slots | 25,920 | Matches the pinned window |
| Present bars | 25,910 | |
| Missing bars | 10 | |
| Missing share | 0.000385802… | Consistent with 10 / 25,920 (COMPUTED check) |
| Longest missing run | 1 slot | |
| Duplicate / misaligned / non-ascending / OHLC-invalid | 0 / 0 / 0 / 0 | |
| Quote-derived share of present bars | 0.15349… | |
| Majority-quote-derived 12-bar windows | 0.01770… | |
| Complete 12-bar windows | 25,816 | |
| Earliest returned bar | 2021-01-01T06:00:00Z | ≈ 2,159 days before window end |
| Earliest returned quote | 2023-03-08T09:42:20.244941377Z | ≈ 1,363 days before window end |

**Classification:**

| Field | Value |
|---|---|
| CLAIM_BASIS | **DOCUMENTED**: founder-reported from the retained failure record. No raw-response recomputation by Claude or any other agent |
| EVIDENCE_LIFECYCLE | **INCONCLUSIVE**: from a failed, incomplete run |

Under rev 5 §3, a failed run leaves **every** gating requirement UNVERIFIED. These values **must not** be carried forward as PR-1, PR-4 or PR-4b outcomes, even where they would appear to meet a threshold. Each requirement is evaluated only on a completed run under the corrected implementation.

The values are **partial observations of data availability (level 1)**. They say nothing about statistical suitability (level 2), execution-model validity (level 3) or economic value (level 4).

## 4. Status

| Item | State |
|---|---|
| Formal feasibility | **UNVERIFIED** |
| FD03 | Unchanged: DECIDED (CONDITIONAL), Alpaca. A pagination limit is not a venue FAIL |
| FD17 (PR-6 = 0) | Unchanged: authorized |
| Next step | Codex corrected implementation, reviewed under operational amendment OA-01 (`pilot/FEASIBILITY_AMENDMENT_OA-01.md`); GPT acceptance; separate execution release |

## 5. Addendum: SUB-004 closure preparation

- Identity of the failed attempt confirmed as above. This record and the attempt-1 directory are **preserved unchanged** and are never reused (OA-01 §4).
- Corrected implementation pinned under OA-01 version 2: Codex `9a4128f` (quote page budget 16, bar page budget 4, 1,000 rows per page, 8,500-request global cap); handoff `efbc4a5`.
- Formal feasibility status: **UNVERIFIED** (unchanged).
