# CSL-001 feasibility operational amendment OA-01 (version 2, final)

**Operation:** SUBUTAI SUB-004. **Activation: NONE.** **Formal feasibility status: UNVERIFIED.**
**Amends:** `pilot/FEASIBILITY_REQUIREMENTS.md` revision 5 (committed at `ec4cdb5`, file SHA-256 `3aee5a0a7a73013fe90e65888f868f37478c898c192ce288f46bb819c31bb6b2`), **operationally only.** The revision 5 file is not edited, and its bytes and pin are unchanged.
**Cause:** Run 01 attempt 1 failed on the CX-11 quote-pagination limit (`evidence/CSL001_FEASIBILITY_RUN_1.md`).
**Version 2 (SUB-004 closure preparation):** pins the corrected implementation inspected by GPT, accepts pagination metadata under `transport`, records the limits and the resource-budget rationale, and dispositions OA-C1 to OA-C9. Version 1 is preserved in git history.

## 0. Pinned corrected implementation

| Item | Value |
|---|---|
| Implementation commit | **`9a4128fd8c3f46e728589a16c5448a15675b374d`** (Codex, `codex/csl001-sub004-pagination`) |
| Execution handoff | `efbc4a58447bebe200d0061e57225601b45859bc`: `execution/CSL001_FEASIBILITY_SUB004.md` (fresh attempt directory; adds no implementation change) |
| `report_version` | **3**. It is unchanged from `2e7fc64`, so implementation identity is carried by the commit and `implementation_sha256`, not by the version number. The probe's revision `compare()` already requires identical `implementation_sha256` |
| LF `implementation_sha256`: `csl001_alpaca_probe.py` | **`fc1e50fe66ccde82df0a78f4f1cda113489229470b97b8ae9a3fe41d1b58cb82`** (changed) |
| LF `implementation_sha256`: `csl001_data_probe.py` | **`34ded241a51560091a0402f33b10c58b51599897b78b3aced376b1290359871f`** (unchanged) |
| Checks by Claude | Hashes computed from the commit; 22/22 tests pass (Linux, Python 3.13.18); the offline plan reproduces `report_version` 3, `window.sample_closes_sha256` `1afb74e1…76ed8`, and the hashes above (OBSERVED / COMPUTED) |
| Windows | No `.gitattributes`, so CX-16 applies: the checkout must reproduce the LF hashes. **PREFLIGHT-02 PASSED** (22/22 tests, both LF hashes matched, sample hash and window unchanged, `report_version` 3, clean tree; `evidence/CSL001_PREFLIGHT_02.md`) |
| Change from `2e7fc64` (source) | `MAX_QUOTE_PAGES = 16` replaces the shared `MAX_PAGES = 4` for quotes; `MAX_BAR_PAGES = 4`; the page budget is selected per endpoint; the error text uses the actual budget; `transport` records `quote_page_budget` and `request_budget`. Nothing else in the probe source changed |

## 0a. Limits and resource-budget rationale

| Limit | Value | Report field |
|---|---|---|
| Rows per page | 1,000 | `transport.rows_per_page_limit` |
| Bar pages per request range (3-day chunk) | 4 | `transport.page_budget` (this key now denotes the **bar** budget only) |
| Quote pages per ±120 s window | **16** (16,000 rows) | `transport.quote_page_budget` |
| Global HTTP requests per run (all attempts, including retries) | **8,500** | `transport.request_budget` |

**Rationale and bounds** (DERIVED unless marked):
- **Fixed overhead** in the normal case is about 33 requests: 2 history lookups, 30 bar chunks (864 bars per chunk fit one page) and 1 fee page. Quotes can therefore use at most about 8,467 requests.
- **Theoretical maximum** quote demand is 2,000 × 16 = 32,000 pages, so **the global cap binds before the per-window cap** if density is high everywhere. The cap allows an average of about 4.2 quote pages per window over the full run.
- **Observed density** (attempt 1; DOCUMENTED counts with a DERIVED estimate): about 370 quote responses for the first 351 windows, roughly 1.05 per window. At least one window held more than 4,000 quotes in 240 s, about 17 per second. Extrapolating that rate gives roughly 2,100 quote requests in total. This is **weak**, because the first 351 windows cover only early September.
- **Per-window headroom:** 16 pages admit windows of up to 16,000 quotes (about 67 per second on average over 240 s), roughly 4 times the densest window observed.
- **Wall time:** pacing enforces ≥ 0.35 s between requests, so the pacing floor alone is about 12.5 minutes at about 2,140 requests and about 49.6 minutes at the 8,500 cap. Network latency and any HTTP 429 waits (up to 30 s, one retry) add to that.
- **Disk:** at most 8,500 response files of ≤ 1 MiB each (an 8.3 GiB theoretical ceiling; typical runs are far smaller).

**The maximum request allowance is not a guaranteed completion time, and it does not guarantee completion.** If real density exceeds these allowances (a window above 16,000 quotes, or total demand above about 8,467 quote requests), the run fails closed: no truncation, no exclusion, status UNVERIFIED. It is recorded as a new attempt failure. Any change to the limits after that requires OA-02.

## 1. What this amendment changes

| Revision 5 location | Change |
|---|---|
| §2 "Probe commit" | `2e7fc64` remains the record of attempt 1. Runs 1 and 2 of record use a **corrected implementation** that meets §3 below, pinned by commit, `report_version` and LF `implementation_sha256` on GPT acceptance |
| §3 run handling | Attempt rules in §4 below are added |
| §7 known limits (quote-page budget) | Replaced by the §3 acceptance criteria |

## 2. What this amendment does **not** change

All of the following stay exactly as in revision 5:

- every gating threshold (PR-1 to PR-8, including PR-4b) and diagnostic (D-1 to D-5);
- the window [2026-09-01, 2026-11-30); N = 2,000; the sampling formula; `window.sample_closes_sha256` = `1afb74e1…76ed8`;
- the ±120 s quote request window per sample;
- λ ∈ {0, 10, 60} s, gating at 10 s; prevailing-quote, staleness, validity and tie rules;
- PASS / FAIL / UNVERIFIED semantics; the FD03 decision rule;
- **FD17: PR-6 = 0 changed canonical days**;
- custody and two-place external seal anchoring.

No economic, statistical or data-quality acceptance threshold is relaxed. No dense or any other window may be excluded.

## 3. Acceptance criteria for the corrected implementation (specification side)

| ID | Criterion |
|---|---|
| OA-C1 | **Complete retrieval.** Every one of the 2,000 sampled ±120 s quote windows is retrieved in full: pagination continues until `next_page_token` is null. No window is truncated, sampled, skipped or excluded for density. |
| OA-C2 | **Inputs unchanged.** Sample closes, window radius (120 s), `sort=asc` and `window.sample_closes_sha256` are identical to revision 5. **Pagination metadata is recorded under `transport`** (version 2 change, accepted). `window` stays limited to the frozen sampling inputs, so `window.sample_closes_sha256` and the probe's window-identity check are unchanged. |
| OA-C3 | **If windows are subdivided:** sub-windows are deterministic, contiguous, non-overlapping and half-open, and together cover exactly [close − 120 s, close + 120 s]. Every quote appears exactly once after merging, including quotes stamped exactly on a sub-window boundary. Merged order equals the order a single unbounded request would return. |
| OA-C4 | **Ordering and ties unchanged.** `ordering_violations` and `equal_timestamp_pairs` are computed over the full per-window stream in request order. Equal timestamps keep API order, and the last event wins. Timestamp precision stays at nanoseconds. |
| OA-C5 | **Finite limits.** A per-window page (or sub-window) limit and a global request limit both remain, are recorded in the report, and are set with a written rationale so that a complete 90-day run is expected to finish. Exhausting either limit fails the run, leaving it UNVERIFIED, and never truncates silently. The expected worst-case request count and wall time are stated. |
| OA-C6 | **Synthetic tests**, at minimum: (a) a window with > 4,000 rows completes and returns every row; (b) the continuation limit is exhausted and fails closed; (c) a quote exactly on a page or sub-window boundary is counted once; (d) ordering and tie handling are unchanged across page or sub-window joins; (e) the existing 19 tests still pass. |
| OA-C7 | **Report mapping.** If `report_version` changes, every field used by revision 5 gating and diagnostics keeps its meaning and path, or the change is listed so Claude can re-map it before release. A changed meaning needs a new requirements revision, not OA-01. |
| OA-C8 | **Identity.** New LF `implementation_sha256` values, `report_version` and commit are pinned together. The Windows checkout must reproduce the LF hashes (CX-16). The original `2e7fc64` and its branch are preserved. |
| OA-C9 | **No market contact** until GPT acceptance and a separate empirical execution release. |

## 4. Attempt rules (added to revision 5 §3)

1. **Attempt 1 is preserved, never reused.** Run 01 attempt 1 (`2e7fc64`, seal `299b90bb…7e27`) stays in its own directory. It is never overwritten, never merged into later runs, never used for PR-6 comparison, and never used as gating evidence.
2. **Run 1 of record** is the first **completed** attempt under the corrected implementation X, in a **fresh** attempt directory. If an attempt under X fails operationally, another fresh attempt under X is allowed (revision 5 §3). Each attempt is anchored and recorded.
3. **Run 2 of record** starts ≥ 24 h after Run 1 of record started. It uses the same implementation X and the same arguments, plus `--revision-of <Run 1 of record> --expected-seal-sha256 <its anchored digest>`.
4. A completed attempt that produces any FAIL is never rerun to replace it (unchanged).
5. If X itself proves defective, a new amendment (OA-02) and a new review are required. Attempts under different implementations are never compared for PR-6.

## 4a. Criterion dispositions (version 2)

| ID | Disposition | Basis |
|---|---|---|
| OA-C1 Complete retrieval | **Met within the stated bounds.** Pagination continues to a null token up to 16 pages; beyond that, the run fails closed | Source (Claude); GPT inspection |
| OA-C2 Inputs unchanged | **Met.** Plan reproduces `1afb74e1…`; pagination metadata is under `transport` | Claude plan run; source |
| OA-C3 Subdivision | **Not applicable.** No subdivision; a larger bounded allowance was chosen as the simplest correction | Source |
| OA-C4 Ordering and ties | **Met.** No change to parsing, ordering or tie code; join order covered by a synthetic test | Source diff; GPT inspection |
| OA-C5 Finite limits and rationale | **Met.** Limits and rationale in §0a; no completion guarantee claimed | §0a |
| OA-C6 Synthetic tests | **Met.** New tests: dense window with boundary and page-order preservation; final-page acceptance with continuation rejection; global budget stops before transport. 22/22 pass | Claude Linux run; GPT inspection |
| OA-C7 Report mapping | **Met.** `report_version` 3; every rev 5 gating and diagnostic field unchanged in path and meaning; `transport` additions are informational | Source diff |
| OA-C8 Identity | **Met.** Commit, `report_version` and LF hashes pinned in §0; `2e7fc64` preserved | §0 |
| OA-C9 No market contact | **In force.** No request until a separate empirical execution release | — |

## 5. Status

| Item | State |
|---|---|
| OA-01 | **Version 2, final. Claude reconciliation complete.** Submitted for GPT closure |
| Corrected implementation | **Pinned: `9a4128f`** (`report_version` 3, LF hashes in §0) |
| Execution handoff | `efbc4a5`, `execution/CSL001_FEASIBILITY_SUB004.md`; reconciled and relayed by GPT. **PREFLIGHT-02 PASSED** |
| Release | **Separate empirical retry release required** before Run 01 attempt 2 |
| Release | **Separate empirical execution release still required** |
