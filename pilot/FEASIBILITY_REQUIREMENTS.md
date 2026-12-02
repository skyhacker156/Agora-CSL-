# CSL-001 market-data feasibility requirements (revision 5, SUB-002 final amendment)

**Status:** final bounded amendment under SUB-002. Revision 4 (Claude `40e3150`) is the SUB-002 input. Revisions 3 and 4 are preserved in git history. **PR-6 threshold pending founder authorization (FD17).** No collection until GPT issues the separate execution release. **No Alpaca feasibility data may be collected until this revision is accepted and pinned.**
**Venue:** Alpaca US crypto v1beta3 (FD03 = Option A, conditional on this document). **Activation: NONE.**
**Pinned implementation:** Codex **`2e7fc64176638860d479ebaed09271aed27b7beb`** (`codex/csl001-sub001`), **`report_version` 3**.
- Expected `implementation_sha256` (file bytes as stored in git, LF line endings):
  - `csl001_alpaca_probe.py`: `2d1691011c21fce122daf573a426eb1ac45b440d7a896904537029dfa5830937`
  - `csl001_data_probe.py`: `34ded241a51560091a0402f33b10c58b51599897b78b3aced376b1290359871f`
- These values were computed by Claude from the pinned commit (COMPUTED). All gating fields below were confirmed present in the `report_version` 3 source (OBSERVED, source review).
- **Windows line endings:** the repository has no `.gitattributes`, and Git for Windows commonly checks files out with CRLF line endings. That changes the hashes (CRLF values would be `e6589db7…` and `ccd48e1f…`). The checkout used for preflight and both runs MUST therefore keep LF bytes, for example `git -c core.autocrlf=false clone …`. The offline plan's `implementation_sha256` MUST equal the LF values above before any collection. A mismatch stops the run (UNVERIFIED).
- Earlier mappings: CC-01 at `87bd46c` (`report_version` 2), CC-02 candidate at `40e3150`/`2e7fc64`.
- Every threshold below names the report field it is evaluated on.
**Requirement inventory:** gating PR-1, PR-2, PR-3, PR-4, PR-4b, PR-5, PR-6, PR-7, PR-8; diagnostics D-1 (= former PR-4a) to D-5.
**Changes from revision 4 (SUB-002):**
- PR-6 threshold set to 0 changed days (pending FD17).
- `report_version` 3 referenced.
- Sample-hash field path corrected to `window.sample_closes_sha256`.
- Externally anchored seal digest required for both snapshot verification and revision comparison.
- Codex `2e7fc64` pinned, with its implementation hashes and the Windows LF requirement.

**Changes from revision 3 (SUB-001, revision 4):**
- SUB-01: PR-6 justification and canonical snapshot custody (§4a).
- SUB-02: continuous-coverage inference removed (§5).
- PR-8 controlling metric selected (Codex CC-01 audit finding).
- Sample-list hash recorded (§2).
- Evidentiary-level scope stated (§0).

See `reviews/CSL-001_SUB001_RECONCILIATION.md`. Revision 3's changes from revision 2 (FPR-01 to FPR-07) are in `reviews/CSL-001_FPR_RECONCILIATION.md`.

## 0. Evidentiary scope (SUB-001 §III)

This document addresses **level 1 only: data availability and structural integrity.** All gating requirements passing does **not** establish:
- level 2, statistical and experimental suitability (the pilot, P-1 to P-6);
- level 3, execution-model validity (signal-time quote coverage, causal boundaries, displayed-quote fills);
- level 4, incremental economic value (the frozen evaluation).

Each level is assessed separately. A pass at one level never stands in for the next.

## 1. Constraints on the canonical probe

- Read-only public market data. HTTPS GET only.
- No credentials or account endpoints. No trading or order endpoints.
- Must not compute SMA, crossover signals, ERG decisions, returns, P&L or any arm contrast.
- Output goes to a new directory outside the clone. Raw responses are retained with SHA-256, and the run is sealed.
- Integrity errors abort the run (malformed envelope or rows, bad timestamps, timestamps after retrieval, oversize response, request budget exhausted). Data defects are measured, not fatal.

## 2. Frozen inputs (FPR-01)

| Input | Value |
|---|---|
| Probe commit | `2e7fc64176638860d479ebaed09271aed27b7beb`, `report_version` 3, `implementation_sha256` as pinned above (LF checkout) |
| Window W | **[2026-09-01T00:00:00Z, 2026-11-30T00:00:00Z)**: 90 days, 25,920 five-minute slots. CLI: `--end 2026-11-30T00:00:00Z --days 90` |
| Quote samples | **N = 2,000** bar closes, deterministic: close_i = start + (⌊i · 25,920 / 2,000⌋ + 1) · 300 s, for i = 0 … 1,999 (as in `plan()`). No randomness. First close 1788221100 (2026-09-01T00:05:00Z); last 1795993200. SHA-256 of the ordered epoch-second list as compact JSON (`[1788221100,…]`, no spaces): `1afb74e15bc99fd26977a8a0955cd57c0243e75a671d11c8507454e9e4776ed8`. Computed independently by Codex (CC-01 audit) and by Claude (COMPUTED); the two match. **Report field: `window.sample_closes_sha256`**, which must equal this value, with `window.sample_algorithm = "even-grid-v1"`. The probe also seals `sample-closes.json` and checks it against that field. A run whose `window.sample_closes_sha256` differs is not of record (UNVERIFIED). |
| Quote request per sample | [close − 120 s, close + 120 s], `sort=asc`, ≤ 4 pages × 1,000 rows |
| Latencies λ | {0, 10, 60} s. **Gating at λ = 10 s only.** |
| Validity rules | Prevailing quote = last quote with t ≤ close + λ. Valid if age ≤ 60 s, bid > 0, ask > bid, both sizes > 0, spread ≤ 100 bps |
| Bars request | 3-day chunks over W, `timeframe=5Min`, `sort=asc` |
| Earliest-availability search | One request per feed, `limit=1`, from 2015-01-01 (bounded: two requests total) |
| Run 2 | Same commit, same `--end`, same `--days`, same N; started ≥ 24 h after run 1 started; `--revision-of run-01` |

These inputs are frozen once this revision is accepted. Changing any of them requires a new revision before any collection.

## 3. Outcome semantics (FPR-07)

Each gating requirement gets exactly one outcome:

| Outcome | Meaning |
|---|---|
| **PASS** | Measured on a run with `status = "collected"`, and the threshold is met |
| **FAIL** | Measured on a run with `status = "collected"`, and the threshold is not met |
| **UNVERIFIED** | Not measurable: the run failed (`status = "failed"` or `failure.json` present); the field is null or missing; the denominator is zero; a required second run is absent; or a required manual confirmation has not been recorded |

**Run handling:**
1. Every run, including failed runs, is retained and sealed.
2. A run that failed for an operational reason may be repeated with the same frozen inputs in a new output directory. The repetition is recorded.
3. **A run that completed and produced any FAIL may not be repeated to replace that outcome.**
4. Revisions to thresholds after any collection has started are prohibited. A threshold found to be ill-posed is recorded as a finding and goes to a founder decision.

## 4. Gating requirements

**CLAIM_BASIS of each measurement:** OBSERVED, from the probe report. Thresholds are ASSUMED (judgement fixed in advance).

| ID | Measures | Report field(s) in `fa9d46d` | PASS iff |
|---|---|---|---|
| PR-1 | Historical coverage (bounded, FPR-02) | `history.bars.age_days_at_end`, `history.quotes.age_days_at_end`, `bars.longest_missing_slots`, `quotes.largest_gap_between_observations_seconds` | Both `age_days_at_end` ≥ 120 **and** `longest_missing_slots` ≤ 288 **and** `largest_gap_between_observations_seconds` ≤ 86,400 (sampled observations only, per `continuity_measurement`) |
| PR-2 | Bid/ask availability, **sampled** (FPR-02) | `quotes.returned_share` (denominator: all 2,000 samples) | ≥ 0.99 |
| PR-3 | Pagination and rate limits | `status`, `transport.requests`, `transport.wall_seconds`, `requests.jsonl` | `status = "collected"` and the request log is retained. (Accepted by GPT; unchanged.) |
| PR-4 | Missing bars and defect accounting (FPR-03) | `bars.missing_share`, `bars.days_over_20pct_missing`, `bars.missing_runs_over_12`, `bars.raw_defective_rows` | `missing_share` ≤ 0.05 **and** `days_over_20pct_missing` ≤ 3 **and** `missing_runs_over_12` ≤ 3 **and** `bars.raw_defective_rows` ≤ 26 (distinct defective rows) |
| PR-4b | Quote-derived bar prevalence (accepted; unchanged) | `bars.quote_derived_share`, `bars.majority_derived_share`, `bars.complete_12_bar_windows` | Both shares ≤ 0.50 and `complete_12_bar_windows` > 0 |
| PR-5 | Quote validity and spread at λ = 10 s (FPR-04) | `quotes.latencies_seconds["10"].coverage`, `quotes.latencies_seconds["10"].spread_bps.p50` | `coverage` ≥ 0.95 **and** `p50` ≤ 25 bps |
| PR-6 | Revision and snapshot integrity (SUB-01, SUB-002) | `revision.changed_day_count`, `revision.compared_day_count`, `revision.previous_seal_sha256`; external seal digests of run 1 and run 2 | **(a)** Run 1's snapshot passes `--verify-snapshot` against its externally anchored seal digest; **(b)** run 2 was created with `--revision-of run-01 --expected-seal-sha256 <run 1 anchored digest>`, so `revision.previous_seal_sha256` equals that digest; **(c)** run 2's own snapshot passes `--verify-snapshot` against its anchored digest; **(d)** `compared_day_count` = 90; **(e)** **`changed_day_count` = 0**. Probe source, report version and window identity are enforced by the probe's `compare()`. Any changed day is a FAIL (§4a). **Threshold: GPT-recommended, pending founder authorization (FD17).** Until authorized, PR-6 is UNVERIFIED |
| PR-7 | Fee provenance (accepted; clarified) | `fees.source_url`, `fees.sha256`, `fees.retrieved_utc`, plus a manual reading of the retained fee response recorded in the review | Fee response retained and the Tier 1 taker value read and recorded. **PR-7 cannot FAIL FD03.** A taker fee other than 25 bps updates v0.2 §5.6 and c_rt. |
| PR-8 | Timestamp consistency (FPR-06) | `quotes.ordering_violations`, **`bars.timestamp_defective_rows`** (controlling) | `ordering_violations` = 0 **and** `timestamp_defective_rows` ≤ 26 (distinct rows with any timestamp defect; 0.1% of slots). The category counts in `bars.defects` are reported but not used: one row can fall into several categories, so a sum can disagree with the distinct-row count (Codex CC-01 audit). If the pinned implementation does not emit `timestamp_defective_rows`, PR-8 is UNVERIFIED |

### Accounting definitions (FPR-03)

- **Slot states:** each of the 25,920 slots is either VALID (exactly one record, on grid, in order, OHLC-consistent) or NON-VALID.
- **Missing share:** `bars.missing_share` = NON-VALID / 25,920. Defective records are excluded from VALID, so they count as missing.
- **Defect records:** `bars.raw_defective_rows` counts distinct defective rows (any defect) and is used for the PR-4 cap. `bars.timestamp_defective_rows` counts distinct rows with a timestamp defect and is used for PR-8. `bars.defects` counts by category, so a row may appear in several categories; it is diagnostic only. A defective row both makes its slot NON-VALID (PR-4 share) and counts toward the caps.
- **Fatal rows:** bars with invalid volume or trade count abort the run (integrity error), so the run is UNVERIFIED.

### Quote denominators and timing (FPR-04)

- **Coverage and size-share denominator:** all 2,000 samples, including samples whose bar slot is NON-VALID. This is conservative.
- **Spread and size quantiles:** computed over valid quotes only, nearest rank.
- **Timestamp:** the Alpaca quote `t`, with no latency correction. Ties resolve to the last quote in API order.
- **First-quote delay:** first quote with t ≥ close within +120 s. Samples with none are censored (diagnostic D-4).

## 4a. PR-6 justification and canonical snapshot custody (SUB-01)

### PR-6 threshold: zero changed canonical days (SUB-002)

1. **Threshold.** Zero changed UTC days between run 1 and run 2 (GPT recommendation, SUB-002). It is pending founder authorization (FD17), and it supersedes the 3-day proposal in revisions 3 and 4.
2. **What it measures** (unchanged). Two pulls of the same 90-day historical window, started ≥ 24 h apart, compared by per-day hash. This detects late changes to data 1 to 90 days old. It does not detect revisions in the first hour after a bar closes (residual below).
3. **Why zero.** It is the strictest initial stability standard, and it puts the burden on the data: any revision must be explained before Alpaca is accepted. The custody argument from revision 4 still holds: the canonical snapshot cannot be contaminated by later revisions. That argument now supports *how* a nonzero result is investigated, not tolerating one.
4. **On FAIL** (any changed day):
   - record slot-level characterisation from both retained snapshots (which slots and fields changed, and by how much);
   - record an FD03 reconsideration decision by the founder.
   No rerun may replace the result (§3).
5. **Superseded proposal** (kept for the record). Revisions 3 and 4 proposed ≤ 3 changed days, with an implied isolated-revision rate of about 1.2 × 10⁻⁴ per bar. That number was ASSUMED, and it is withdrawn in favour of zero.

### Canonical snapshot custody

| Rule | Feasibility runs | Prospective evaluation (forward requirement, FD12) |
|---|---|---|
| Canonical copy | Run 1's sealed output directory | The first sealed snapshot of each UTC day that meets v0.2 §3.3 |
| Run 2 / later pulls | Comparison only; never replaces run 1 | Revision detection only; never replaces the canonical copy |
| Location | Outside the clone, on the founder's machine | Same |
| Second copy | Founder copies the whole sealed directory to a second location (e.g. cloud drive) within 24 h | Same, weekly at minimum |
| **External anchor** (seal digest) | The `seal_sha256` printed on stdout at the end of each run (it is not stored inside the sealed directory) is recorded **before any further use of the snapshot**, in at least two independent places: (1) a commit within 24 h adding `evidence/CSL001_FEASIBILITY_RUN_<n>.md` (the digest, `implementation_sha256`, `window.sample_closes_sha256`, start and end UTC, status, probe commit); (2) a second custody location chosen by the founder. Raw market data is never committed | Weekly day-hash manifest committed (v0.2 §3.6) |
| Use of the anchor | **Snapshot verification:** `--verify-snapshot <dir> --expected-seal-sha256 <anchored digest>` before any analysis or review. **Revision comparison:** run 2 MUST be started with `--revision-of <run-01> --expected-seal-sha256 <run 1 anchored digest>`. The probe refuses a revision run without it. A digest taken from the snapshot directory itself is never acceptable | Same principle |
| Failed runs | Retained, sealed and recorded the same way | Same |
| Integrity check before any use | `--verify-snapshot` against the anchored digest; a mismatch makes the snapshot INVALID (EVIDENCE_LIFECYCLE) | Same |

**Residual (recorded, not resolved here).** Revisions within the first hour after a bar closes are not measured by any feasibility requirement. In the prospective evaluation, a snapshot taken later than about 60 minutes after bar close could contain revisions that a live system would not have seen at decision time. This is a **level-3 (execution-model validity)** limit. It is carried to FD12. A prospective collection cadence that snapshots each bar close to +60 min is the expected remedy, decided at the pilot-specification stage.

## 5. Diagnostics (reported; never gating)

| ID | Diagnostic | Field | Use |
|---|---|---|---|
| D-1 (= PR-4a) | Zero-volume share | `bars.zero_volume_share`, `bars.daily[*].zero_share` | Context for PR-4b |
| D-2 | Cross-feed consistency: prevailing midpoint at the open of a quote-derived bar lies in [low, high] | `quotes.cross_feed_diagnostic.share`, `.checked`, `.inside_range` | Retained as a diagnostic (FPR-06). Alpaca does not document exactly how quote-derived OHLC is constructed, so a threshold would test an undocumented semantic |
| D-3 | Size coverage at $500 / $1,000 / $3,000 | `quotes.latencies_seconds["10"].both_sides_share_of_samples` | **FD04 trigger:** < 0.80 at $3,000 starts the notional fallback; it never fails FD03 |
| D-4 | First-quote delay quantiles; censored count | `quotes.first_quote_delay_seconds`, `quotes.first_quote_delay_censored` | FD10 (λ) |
| D-5 | Equal-timestamp quote pairs (tie frequency) | `quotes.equal_timestamp_pairs` | Context for the tie rule (FPR-04) |
| — | Continuous quote coverage | **Not measured; no claim made** (SUB-02) | The revision 3 inference from bar presence to continuous quote coverage is **withdrawn**. Alpaca does not document that a present bar implies quotes throughout its slot, so the inference had no support. Feasibility establishes **sampled** coverage only (PR-2, PR-5, at 2,000 pre-set closes). Coverage at strategy signal times is a pilot requirement (P-3a, level 3) |

## 6. FD03 decision rule

1. **All gating requirements PASS:** Option A stands. Proceed to the pilot specification review (FB-04).
2. **Any FAIL:** FD03 is REOPENED. Record the failed IDs and values, then evaluate Option B (Coinbase bars, Alpaca quotes) under a separate amendment. A FAIL in PR-2, PR-5 or PR-8 (quotes) is not cured by Option B; the fill model needs revision.
3. **No FAIL, but any UNVERIFIED:** no decision. Resolve the cause (rerun under §3, or record the manual confirmation), then re-evaluate.
4. **No silent substitution.** Coinbase is preserved as a potential future comparative source; Codex `64a846f` is retained.

## 7. Known limits

- Top-of-book only.
- Displayed quotes do not establish executable fills.
- 2,000 samples, about every 65 minutes, are not signal times. The pilot (P-3) repeats the quote analysis at actual signal times.
- The thresholds are judgement calls fixed in advance. Their job is to prevent post-hoc acceptance, not to be optimal.
- The quote-page budget (4 × 1,000 rows per ±120 s window) aborts the whole run if exceeded. If that happens, the result is UNVERIFIED and an implementation finding (see compatibility addendum CX-11).
