# CSL-001 | Feasibility threshold reconciliation (FPR-01 to FPR-07)

Responds to COP-001.1 §V (GPT threshold dispositions). Revised document: `pilot/FEASIBILITY_REQUIREMENTS.md` revision 3. Implementation referenced: Codex `87bd46c` (`report_version` 2). It was read-only throughout. Claude ran the tests at `fa9d46d` (12/12) and at `87bd46c` (OK), both OBSERVED on Python 3.13.18. Codex pushed `87bd46c` during drafting, and the field mapping was updated to it before publication. **Activation: NONE.** No Alpaca data has been collected.

> **SUB-002 update:** the PR-6 tolerance is now **0 changed days** (GPT recommendation, pending FD17), superseding the ≤ 3 days recorded below. The external seal anchor is required. Codex `2e7fc64` (`report_version` 3) is pinned. See feasibility requirements revision 5.
>
> **SUB-001 update (CC-02 candidate):** the DERIVED continuous-coverage element of FPR-02 is withdrawn (SUB-02). The FPR-05 tolerance change is reclassified as material and justified in rev 4 §4a. PR-8's controlling metric is now `bars.timestamp_defective_rows`. See `reviews/CSL-001_SUB001_RECONCILIATION.md`.

## GPT dispositions and where each now stands

| Requirement | GPT disposition | Change in revision 3 | Resolving FPR |
|---|---|---|---|
| PR-1 | Conditional | Bounded search (two `limit=1` requests); thresholds tied to `age_days_at_end`, `longest_missing_slots` and `largest_gap_between_observations_seconds` | FPR-02 |
| PR-2 | Conditional | Explicitly *sampled* coverage (`returned_share`); continuous coverage moved to a DERIVED diagnostic | FPR-02 |
| PR-3 | Accepted | Unchanged; field mapping added | — |
| PR-4 | Conditional | Slot states and defect-record accounting defined; defect cap of 26 records added | FPR-03 |
| PR-4a | Accepted | Reclassified as diagnostic D-1 (it never had a threshold) | — |
| PR-4b | Accepted | Unchanged; field mapping added | — |
| PR-5 | Conditional | Gating at λ = 10 s only; denominators, timestamp basis and tie rule defined; size coverage moved to the FD04 diagnostic D-3 | FPR-04 |
| PR-6 | Amendment required | "≤ 1% of days" (effectively 0 of 90) replaced by an explicit "≤ 3 changed days", plus seal verification | FPR-05 |
| PR-7 | Accepted | Clarified: PASS or UNVERIFIED only; it cannot fail FD03 | — |
| PR-8 | Amendment required | Cross-feed test demoted to diagnostic D-2; gating limited to ordering and timestamp-defect counts | FPR-06 |

## Findings

| FPR | GPT finding | Original defect (revision 2) | Resolution (revision 3) | Section | Residual risk | Proposed closure |
|---|---|---|---|---|---|---|
| FPR-01 | Freeze exact historical windows and deterministic sampling | "90-day pilot window" without exact dates; samples described as "sampled bar closes" with no formula | Window fixed at [2026-09-01, 2026-11-30) UTC. N = 2,000 closes by the closed-form formula in `plan()`; no randomness. Per-sample request window, λ grid, bar chunking and run-2 identity all fixed | §2 | The window is one autumn regime. Uniform spacing (~65 min) could alias a periodic data artefact; judged unlikely and not tested | CLOSED-PROPOSED |
| FPR-02 | Bound availability checks; distinguish sampled from continuous quote coverage | Unbounded "earliest available" search; PR-2 conflated sampled and continuous presence | Earliest search limited to one `limit=1` request per feed. PR-2 explicitly gates **sampled** coverage (OBSERVED). Continuous coverage is a DERIVED inference from bar presence, recorded as a diagnostic with its basis stated | §2, §4 PR-1/PR-2, §5 | The DERIVED inference depends on Alpaca's documented behaviour (quote-derived bars for no-trade slots). A gap in quotes inside a VALID slot would be invisible. A full continuous quote pull was rejected as unbounded (BTC quote volume per day is unknown) | CLOSED-PROPOSED |
| FPR-03 | Define valid-grid and raw-defect accounting | Missing and defective bars not separated; no rule on double counting | VALID vs NON-VALID slot states; defective records make a slot NON-VALID and are also counted as records; fatal-row conditions listed; Σ defects ≤ 26 records (0.1%) | §4 PR-4, accounting definitions | Codex reports defects as record counts, not distinct slots, so one bad slot with duplicates counts twice. This is conservative | CLOSED-PROPOSED |
| FPR-04 | Resolve quote timing, denominators and staleness | Three latencies without a gating choice; denominator unstated; tie and timestamp basis unstated | Gate at λ = 10 s only. Coverage and size-share denominator = all 2,000 samples (conservative). Quantiles over valid quotes, nearest rank. Timestamp = Alpaca `t`, ties resolve to the last quote in API order. Staleness ≤ 60 s inclusive. First-quote delay censored beyond +120 s | §2, §4 PR-5, §4 timing | Alpaca's `t` may not equal the time a quote was observable; no latency correction is applied. The censored count is not separately reported by `fa9d46d` (CX-12) | CLOSED-PROPOSED |
| FPR-05 | Clarify the effective zero-day revision tolerance | "≤ 1% of pilot days" with 90 days rounds to zero, which was unstated | Explicit integer: **≤ 3 changed days of 90**, plus both seals verifying. Revisions never alter canonical data (v0.2 §3.6 uses the earliest snapshot), so this gates instability, not contamination | §4 PR-6 | Day-level hashes cannot say how many slots changed. A single revised bar counts as a changed day, which is conservative | CLOSED-PROPOSED |
| FPR-06 | Justify cross-feed consistency semantics or retain as diagnostic | A gating ≥ 99% midpoint-in-range test without a documented construction of quote-derived OHLC | **Retained as diagnostic D-2.** Alpaca does not document how quote-derived OHLC is built, so a threshold would test an undocumented semantic. PR-8 now gates only quote ordering and bar timestamp defects | §4 PR-8, §5 D-2 | A real inconsistency between the feeds would not block Option A; it would be visible in D-2 and could be raised by any reviewer | CLOSED-PROPOSED |
| FPR-07 | Distinguish PASS, FAIL and UNVERIFIED | Only pass/fail; failed or partial runs undefined | Definitions of all three outcomes. Run-handling rules: operational failures may be rerun with frozen inputs; **a completed run showing FAIL may not be rerun to replace it**; no threshold change after collection starts. FD03 rule extended: UNVERIFIED gives no decision | §3, §6 | Whether a failure is "operational" is a judgement; each rerun is recorded for review | CLOSED-PROPOSED |

## Interface notes on Codex `fa9d46d` → `87bd46c` (review findings; no change made)

These continue the CX series in `reviews/CSL-001_D02_CODEX_COMPATIBILITY.md`.

| ID | Severity | Finding | Requirement |
|---|---|---|---|
| CX-09 | Info | Alpaca probe present; Coinbase probe preserved at its original path; plan window equals revision 3 §2 | In code: IR-01 to IR-07, IR-09 and IR-10 satisfied (OBSERVED by reading `fa9d46d` and running its tests). IR-08 (Windows run) remains UNVERIFIED |
| CX-10 | Info | Every revision 3 gating field exists in the `87bd46c` (`report_version` 2) schema. `87bd46c` renamed `continuity_24h` to `largest_gap_between_observations_seconds` plus `continuity_measurement`, and `cross_feed_consistency` to `cross_feed_diagnostic`; it added `raw_defective_rows`, `valid_count`, `both_sides_share_of_valid` and `equal_timestamp_pairs` | Specification-interface compatibility: **confirmed for gating fields at `87bd46c`**. Revision 3 requires `report_version` = 2 |
| CX-11 | Medium, **MATERIALIZED (SUB-004)**: Run 01 attempt 1 aborted at window index 350 after 4 pages × 1,000 rows. See `evidence/CSL001_FEASIBILITY_RUN_1.md` and OA-01 | Quote fetch has a 4-page × 1,000-row budget per ±120 s window. If BTC quote density is higher, the whole run aborts (UNVERIFIED) | Codex to decide: raise the budget, or narrow the window to [close − 60 s, close + 70 s], which still covers λ ≤ 60 s with 60 s staleness. A synthetic test at the boundary is recommended |
| CX-12 | Low | First-quote delays beyond +120 s are dropped from the quantiles without a censored count | Report `first_quote_delay_censored` (diagnostic D-4) |
| CX-13 | Low | `both_sides_share_of_samples` uses all samples as the denominator, matching revision 3 | None |
| CX-15 | Low | The schema moved twice in about 30 minutes while this revision was being drafted | The probe commit and `report_version` must be pinned together in the acceptance record (COP-001.1 §VII) |
| CX-17 | Medium, **MATERIALIZED (SUB-012)** | No bounded retry for transient network faults or 5xx; one timeout aborted attempt 3. Resolution: OA-03 |
| CX-14 | Low | No synthetic test for a run that completes with a FAIL-level metric being refused a "replacement" rerun | Process rule (§3); the founder enforces it, not the script |
