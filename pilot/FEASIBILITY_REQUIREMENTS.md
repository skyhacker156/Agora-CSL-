# CSL-001 market-data feasibility requirements (revision 3)

**Status:** CANDIDATE for GPT threshold acceptance (COP-001.1 §V). Not yet pinned. **No Alpaca feasibility data may be collected until this revision is accepted and pinned.**
**Venue:** Alpaca US crypto v1beta3 (FD03 = Option A, conditional on this document). **Activation: NONE.**
**Implementation reviewed against:** Codex `87bd46caed592be0e47c3389154090735a06bb64` (`scripts/csl001_alpaca_probe.py`, `report_version` 2). Every threshold below names the report field it is evaluated on. A report whose `report_version` is not 2 is UNVERIFIED until this mapping is re-checked. (The first draft of this revision mapped to `fa9d46d`; Codex pushed `87bd46c` during drafting, and the mapping was updated before publication.)
**Requirement inventory:** gating PR-1, PR-2, PR-3, PR-4, PR-4b, PR-5, PR-6, PR-7, PR-8; diagnostics D-1 (= former PR-4a) to D-5.
**Changes from revision 2:** resolve FPR-01 to FPR-07. See `reviews/CSL-001_FPR_RECONCILIATION.md`.

## 1. Constraints on the canonical probe

- Read-only public market data. HTTPS GET only.
- No credentials or account endpoints. No trading or order endpoints.
- Must not compute SMA, crossover signals, ERG decisions, returns, P&L or any arm contrast.
- Output goes to a new directory outside the clone. Raw responses are retained with SHA-256, and the run is sealed.
- Integrity errors abort the run (malformed envelope or rows, bad timestamps, timestamps after retrieval, oversize response, request budget exhausted). Data defects are measured, not fatal.

## 2. Frozen inputs (FPR-01)

| Input | Value |
|---|---|
| Probe commit | The Codex commit accepted at the convergence gate (currently `87bd46c`, `report_version` 2; pinned in the acceptance record) |
| Window W | **[2026-09-01T00:00:00Z, 2026-11-30T00:00:00Z)**: 90 days, 25,920 five-minute slots. CLI: `--end 2026-11-30T00:00:00Z --days 90` |
| Quote samples | **N = 2,000** bar closes, deterministic: close_i = start + (⌊i · 25,920 / 2,000⌋ + 1) · 300 s, for i = 0 … 1,999 (as in `plan()`). No randomness. |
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
| PR-6 | Revision and snapshot integrity (FPR-05) | Run 2 `revision.changed_days`; both runs' `seal.json` verify | Both seals verify **and** the number of changed days ≤ 3 |
| PR-7 | Fee provenance (accepted; clarified) | `fees.source_url`, `fees.sha256`, `fees.retrieved_utc`, plus a manual reading of the retained fee response recorded in the review | Fee response retained and the Tier 1 taker value read and recorded. **PR-7 cannot FAIL FD03.** A taker fee other than 25 bps updates v0.2 §5.6 and c_rt. |
| PR-8 | Timestamp consistency (FPR-06) | `quotes.ordering_violations`, `bars.defects.nonascending` + `.duplicate` + `.misaligned` | `ordering_violations` = 0 **and** the bar timestamp defects sum to ≤ 26 records (0.1% of slots) |

### Accounting definitions (FPR-03)

- **Slot states:** each of the 25,920 slots is either VALID (exactly one record, on grid, in order, OHLC-consistent) or NON-VALID.
- **Missing share:** `bars.missing_share` = NON-VALID / 25,920. Defective records are excluded from VALID, so they count as missing.
- **Defect records:** `bars.raw_defective_rows` counts distinct defective rows and is used for the PR-4 cap. `bars.defects` counts by category, so a row may appear in several categories; it is used for the PR-8 timestamp subset. A defective row both makes its slot NON-VALID (PR-4 share) and counts toward the caps.
- **Fatal rows:** bars with invalid volume or trade count abort the run (integrity error), so the run is UNVERIFIED.

### Quote denominators and timing (FPR-04)

- **Coverage and size-share denominator:** all 2,000 samples, including samples whose bar slot is NON-VALID. This is conservative.
- **Spread and size quantiles:** computed over valid quotes only, nearest rank.
- **Timestamp:** the Alpaca quote `t`, with no latency correction. Ties resolve to the last quote in API order.
- **First-quote delay:** first quote with t ≥ close within +120 s. Samples with none are censored (diagnostic D-4).

## 5. Diagnostics (reported; never gating)

| ID | Diagnostic | Field | Use |
|---|---|---|---|
| D-1 (= PR-4a) | Zero-volume share | `bars.zero_volume_share`, `bars.daily[*].zero_share` | Context for PR-4b |
| D-2 | Cross-feed consistency: prevailing midpoint at the open of a quote-derived bar lies in [low, high] | `quotes.cross_feed_diagnostic.share`, `.checked`, `.inside_range` | Retained as a diagnostic (FPR-06). Alpaca does not document exactly how quote-derived OHLC is constructed, so a threshold would test an undocumented semantic |
| D-3 | Size coverage at $500 / $1,000 / $3,000 | `quotes.latencies_seconds["10"].both_sides_share_of_samples` | **FD04 trigger:** < 0.80 at $3,000 starts the notional fallback; it never fails FD03 |
| D-4 | First-quote delay quantiles; censored count | `quotes.first_quote_delay_seconds` (censored count not yet emitted; CX-12) | FD10 (λ) |
| D-5 | Equal-timestamp quote pairs (tie frequency) | `quotes.equal_timestamp_pairs` | Context for the tie rule (FPR-04) |
| — | Continuous quote coverage | Not directly measured | **CLAIM_BASIS = DERIVED.** Alpaca documents quote-derived bars for no-trade intervals, so a VALID bar implies quote activity in its slot. Continuous coverage is therefore inferred from PR-4, not observed. Sampled coverage (PR-2) is OBSERVED |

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
