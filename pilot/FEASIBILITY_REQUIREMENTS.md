# CSL-001 market-data feasibility requirements

**Status:** requirements for the **canonical** feasibility probe (Codex-owned). **Venue: Alpaca** (FD03 = Option A, decided 2026-11-30, **conditional on this probe**). **Activation: NONE.**

This document states what the probe must establish, and the pass thresholds Alpaca must meet. It does not prescribe an implementation. The Codex retargeting instructions are in `dispatches/CSL-001_D03_CODEX_RETARGET.md`. The compatibility review of the original Coinbase probe is `reviews/CSL-001_D02_CODEX_COMPATIBILITY.md`. Claude's earlier probe is a noncanonical development artifact (`pilot/noncanonical/claude_probe/`).

## 1. Constraints on any canonical probe

- Read-only public market data. HTTPS GET only.
- No credentials or account endpoints. No trading or order endpoints.
- Must not compute SMA, crossover signals, ERG decisions, returns, P&L or any arm contrast.
- Writes only outside the git clone. Never overwrites an earlier run.
- Any historical window is permitted, because every v0.2 evaluation datum is prospective.
- Raw responses are retained outside the clone (or byte-reproducible), with SHA-256 per response.
- **Integrity errors abort** (bad JSON, wrong host, oversize response, malformed rows). **Data defects are measured, not fatal** (missing bars, gaps, zero-volume bars, invalid quotes).

## 2. Requirements and predefined thresholds

**The thresholds below are fixed before any probe output is seen.** They become binding when GPT accepts them (freeze blocker FB-12). They may not be changed after the probe runs. If a threshold proves ill-posed, that is recorded as a finding and resolved by a founder decision. It is never resolved by editing the number.

| ID | Measures | Pass threshold |
|---|---|---|
| PR-1 | **Historical coverage.** Earliest available 5-minute bar and earliest top-of-book quote for BTC/USD; continuity of both over the 90-day pilot window | Both available ≥ 120 days before probe end, with no gap > 24 h in either across the pilot window |
| PR-2 | **Bid/ask availability.** Historical quotes (bid price, bid size, ask price, ask size) at sampled bar closes across the pilot window | Quotes returned for ≥ 99% of sampled ±120 s windows |
| PR-3 | **Pagination and rate limits.** Rows per request; pagination mechanism; observed rate-limit headers; 429 and retry behaviour; requests and wall time for the 90-day pull | 90-day bars plus ≥ 2,000 quote samples pulled reproducibly, with no unrecovered errors |
| PR-4 | **Missing bars.** Expected vs present 5-minute slots, missing share, longest missing run, days > 20% missing; duplicate, misaligned and OHLC-invalid counts (counted as missing) | Missing share ≤ 5%; no more than 3 days > 20% missing; longest run ≤ 12 slots (1 h) except at most 3 runs |
| PR-4a | **Zero-volume frequency.** Share of present bars with volume = 0, overall and per UTC day | Reported (no pass/fail alone; feeds PR-4b) |
| PR-4b | **Quote-derived bar prevalence.** Share of present bars whose OHLC is quote-derived (volume = 0 or trade count = 0, per Alpaca's documented behaviour), overall and per day. Also the share of 12-bar windows (the ERG window) in which more than half of the bars are quote-derived | Quote-derived share of present bars ≤ 50% **and** majority-quote-derived 12-bar windows ≤ 50%. Above either, ERG would mostly read quote ranges rather than traded ranges: FAIL |
| PR-5 | **Spread distribution and quote validity.** At λ ∈ {0, 10, 60} s after sampled bar closes: valid-quote coverage (v0.2 §5.2); invalid-reason counts; spread quantiles (p50/p75/p90/p99); median half-spread; top-of-book USD size quantiles; share where both sides cover $500 / $1,000 / $3,000; first-quote delay after bar close | ≥ 95% valid at λ = 10 s; median spread ≤ 25 bps. Size coverage at $3,000 below 80% does not fail FD03; it triggers the FD04 notional fallback |
| PR-6 | **Revision and snapshot integrity.** Per-UTC-day canonical bar hash; second pull ≥ 24 h later; changed-day list; seal over outputs | Changed days ≤ 1% of pilot days, each characterised |
| PR-7 | **Fee provenance.** Alpaca crypto fee source URL, retrieval time, SHA-256, parsed Tier 1 maker/taker | Taker fee confirmed and cited (manual confirmation allowed if parsing fails) |
| PR-8 | **Timestamp consistency.** Bars: grid alignment, strict ordering, uniqueness, UTC `Z` format. Quotes: non-decreasing timestamps, nanosecond parse, no timestamps later than the fetch time. Cross-feed: for sampled quote-derived bars, the prevailing quote midpoint at bar open lies within the bar's [low, high] | Misaligned, duplicate or out-of-order bars ≤ 0.1% of slots; quote ordering violations = 0 after the API sort; cross-feed consistency ≥ 99% of samples |

## 3. Decision rule (FD03)

1. **All of PR-1 to PR-8 pass:** FD03 Option A stands. Proceed to the pilot specification review (FB-04).
2. **Any threshold fails:** FD03 is **REOPENED**. Record the failed IDs and values, then evaluate Option B (Coinbase bars, Alpaca quotes) under a separate amendment. If PR-2, PR-5 or PR-8 (quotes) failed, Option B does not cure the failure, and the protocol's fill model needs revision.
3. **No silent substitution.** No probe, pilot or protocol step may switch venue without a recorded founder decision.
4. **Coinbase is preserved** as a potential future comparative data source. The Codex Coinbase probe (`64a846f`) is retained unmodified.

## 4. Mapping to protocol and decisions

| Requirement | Feeds |
|---|---|
| PR-1, PR-4, PR-4a, PR-4b, PR-8 | FD03; v0.2 §3 (grid, validity); ERG validity (§7) |
| PR-2, PR-5 | v0.2 §5 fill model; FD04 (notional); FD10 (λ, staleness, spread cap) |
| PR-3 | Pilot and collection logistics; FD12 |
| PR-6 | v0.2 §3.6 canonical-snapshot rule |
| PR-7 | v0.2 §5.6 fee constant and c_rt |

## 5. Known limits

- Top-of-book only. Alpaca serves the latest order book, not historical depth.
- Displayed quotes do not establish executable fills.
- Probe samples at evenly spaced bar closes are not signal times. The pilot (P-3) repeats the quote analysis at actual signal times.
- The thresholds are judgement calls fixed in advance. Their purpose is to prevent post-hoc acceptance, not to be optimal.
