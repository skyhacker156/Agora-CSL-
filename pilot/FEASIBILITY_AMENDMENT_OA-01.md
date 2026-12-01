# CSL-001 feasibility operational amendment OA-01 (version 1)

**Operation:** SUBUTAI SUB-004. **Activation: NONE.** **Formal feasibility status: UNVERIFIED.**
**Amends:** `pilot/FEASIBILITY_REQUIREMENTS.md` revision 5 (committed at `ec4cdb5`, file SHA-256 `3aee5a0a7a73013fe90e65888f868f37478c898c192ce288f46bb819c31bb6b2`), **operationally only.** The revision 5 file is not edited, and its bytes and pin are unchanged.
**Cause:** Run 01 attempt 1 failed on the CX-11 quote-pagination limit (`evidence/CSL001_FEASIBILITY_RUN_1.md`).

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
| OA-C2 | **Inputs unchanged.** Sample closes, window radius (120 s), `sort=asc` and `window.sample_closes_sha256` are identical to revision 5. `window` metadata records any new pagination parameters. |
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

## 5. Status

| Item | State |
|---|---|
| OA-01 | Version 1, candidate for GPT review |
| Corrected implementation | Pending (Codex, SUB-004 §III) |
| Execution handoff | Codex's revised instructions under `execution/`, pending; reconciled by GPT |
| Release | **Separate empirical execution release still required** |
