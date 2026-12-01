# CSL-001 D02 | Compatibility assessment: Codex feasibility probe

**Reviewer:** Claude (specification lead).
**Reviewed:** Codex commit `64a846f04be70b2c1d240c6c664068c71f5f25cc` on `codex/csl001-data-feasibility`. Files: `scripts/csl001_data_probe.py` (125 lines), `tests/test_csl001_data_probe.py` (6 tests), `evidence/CSL001_DATA_FEASIBILITY.md`.
**Date:** 2026-11-30 (ET). **Activation: NONE.**

This is a review only. The Codex branch was not modified. Its tests were run read-only in a detached temporary worktree, which was then removed.

## 1. Verdict

The Codex probe is a **sound, tightly bounded single-window candle validator**. As written, it does **not** satisfy the D02 feasibility requirements, for two reasons:

1. **Venue conflict (blocking, FD03).** It targets Coinbase Exchange candles. v0.2 §3.1 and §5 assume Alpaca bars and quotes: Alpaca is the EAR execution venue, and its quotes drive the fill model. Coinbase's public candles API has no historical quote endpoint, so the v0.2 fill model cannot be built from it.
2. **Scope.** It validates one window of up to 60 candles per run. Coverage, history depth, rate limits, revisions and fees are outside its design.

Neither is a defect in Codex's engineering. Both are interface gaps between the probe and D02. Section 4 states them as interface requirements (IR) for Codex.

## 2. What was verified directly

| Check | Result |
|---|---|
| Codex tests on Python 3.13.18 (Linux) | **6/6 pass** (`python3 -B -m unittest discover -s tests -v`) |
| Plan-only default (`--start 2026-11-29T00:00:00Z --bars 60`, no `--request`) | Prints the planned URL; **no network call** |
| Live request | **Not attempted.** Network restrictions apply in Claude's sandbox too, and a live run is the founder's step |

## 3. Requirement coverage

Requirements are from `pilot/FEASIBILITY_REQUIREMENTS.md`.

| Req | D02 item | Codex coverage | Finding |
|---|---|---|---|
| PR-1 | Bar / quote history depth | **Partial.** Can confirm that one chosen window exists; does not search for the earliest date | CX-03 |
| PR-2 | Historical quotes | **Not covered.** Coinbase candles carry OHLCV only, and the Coinbase docs point to WebSocket and current-book endpoints for real-time data, with no historical quote endpoint ([Coinbase docs](https://docs.cdp.coinbase.com/exchange/reference/exchangerestapi_getproductcandles)) | CX-01 |
| PR-3 | Pagination, rate limits | **Not covered by design.** No pagination, no retries, single request; capped at 60 candles although the API allows 300 per request | CX-04 |
| PR-4 | Missing grid, zero volume | **Inverted semantics.** Any missing candle raises `missing N requested candle(s)` and the run fails, so the missing share cannot be measured. Coinbase publishes no data for intervals with no ticks (same source), so gaps are expected, and Coinbase cannot produce zero-volume bars at all | CX-02 |
| PR-5 | Quote coverage, delay | **Not covered** (no quotes) | CX-01 |
| PR-6 | Revisions, snapshot integrity | **Partial.** SHA-256 of each response body is reported. Raw data is deliberately not saved, so a snapshot can be re-verified only by re-fetching; no per-day canonical hash or revision comparison | CX-05 |
| PR-7 | Fee provenance | **Not covered.** Coinbase fees would also not match the Alpaca execution venue | CX-06 |

**Strengths worth keeping in any canonical version:**
- plan-only default (`--request` must be explicit);
- no redirects;
- 10 s timeout and 128 KiB response cap;
- strict completed-candle rule;
- `Decimal` parsing;
- exact off-grid, order, uniqueness and OHLC checks;
- no credentials;
- no candle values printed;
- honest evidence note on unverified network access.

Several of these are stricter than Claude's noncanonical probe, notably the plan-only default and the redirect refusal.

## 4. Findings and interface requirements

| ID | Severity | Finding | Interface requirement for the canonical probe |
|---|---|---|---|
| CX-01 | **Blocking** | The venue has no historical quotes, so v0.2 §5 (prevailing quote, validity, top-of-book size) cannot be evaluated or later implemented | **IR-01:** the probe must target the venue chosen under FD03 for quotes. If FD03 keeps Coinbase for bars, a separate quote source (e.g. Alpaca `v1beta3/crypto/us/quotes`) must be probed for PR-2 and PR-5 |
| CX-02 | **High** | Missing candles abort the run, so PR-4 cannot be measured, and Coinbase omits no-trade intervals by design | **IR-02:** report missing slots as a measurement (count, share, longest run, per-day), not as an error. Keep fail-closed behaviour for integrity errors only |
| CX-03 | Medium | No history-depth discovery | **IR-03:** report the earliest available bar (and quote) for the symbol and granularity |
| CX-04 | Medium | 60-candle single request; no pagination or rate-limit evidence | **IR-04:** a bounded multi-request mode covering ≥ 90 days (Coinbase: ≤ 300 candles per request; about 26,000 five-minute slots means ≥ 87 requests), with pacing, retry/429 handling and a per-request log including rate-limit headers |
| CX-05 | Medium | No retained raw data, per-day hash or revision comparison | **IR-05:** retain raw responses outside the clone, or record a byte-reproducible retrieval. Emit per-UTC-day canonical hashes and a seal; support comparison with an earlier run (PR-6) |
| CX-06 | Medium | No fee provenance | **IR-06:** record the execution venue's fee source (URL, time, SHA-256, parsed Tier 1 maker/taker) |
| CX-07 | Low | `validate()` assumes newest-first order. That holds for Coinbase but is venue-specific | **IR-07:** a venue adapter normalises order before validation |
| CX-08 | Low | Tests import `from scripts import …`, so they must run from the repo root. The tests ran on Codex's 3.12.14 and Claude's 3.13.18, but not on Windows | **IR-08:** run once on the founder's Windows Python 3.12 before the probe output is of record |

## 5. Venue decision (escalated to FD03)

| Option | Bars / ERG | Quotes / fills | Fees | Assessment |
|---|---|---|---|---|
| A (Claude recommendation) | Alpaca | Alpaca | Alpaca | Single venue that matches EAR execution; avoids the Coinbase-versus-Alpaca mismatch already flagged in SL-RP-002-F01. Risk: thin own-venue bars, with many zero-volume, quote-derived bars |
| B | Coinbase | Alpaca | Alpaca | Signals on the deeper venue, fills on the execution venue. Adds cross-venue timing and basis risk; must be declared in v0.2 §3 and §5 |
| C | Coinbase | Coinbase (prospective WebSocket recording) | Coinbase | Needs a live recorder rather than a historical pull; breaks the link to EAR execution; Coinbase fees replace Alpaca's |

v0.2 is written for Option A. Option B needs a short §3 and §5 amendment. Option C needs a fill-model redesign and pushes the pilot back.

**Founder decision (2026-11-30): FD03 = Option A, conditional on the probe.** Codex is to retarget the canonical probe to Alpaca (`dispatches/CSL-001_D03_CODEX_RETARGET.md`, which adds IR-09 and IR-10). If Alpaca fails a predefined threshold, FD03 is reopened for Option B. Coinbase is preserved for future comparative use.

**Addendum (COP-001.1):** Codex `fa9d46d` adds the Alpaca probe. Its review continues as CX-09 to CX-14 in `reviews/CSL-001_FPR_RECONCILIATION.md`. Requirement inventory is now PR-1 to PR-8 with diagnostics D-1 to D-4, and IR-01 to IR-10.

## 6. Disposition

- **Codex probe (`64a846f`, Coinbase; historical assessment, superseded by `fa9d46d`):** retained as the proposed canonical implementation. Not compatible with D02 until IR-01 and IR-02 are met (blocking and high), and IR-03 to IR-06 for full coverage.
- **Claude probe:** preserved as noncanonical (`pilot/noncanonical/claude_probe/`). It is not to be run as the feasibility record.
- **No change** was made to either implementation. FD03 must be decided before Codex revises.
