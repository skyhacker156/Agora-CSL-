# CSL-001 market-data feasibility requirements (D02)

**Status:** requirements for the **canonical** feasibility probe. Codex owns that implementation; its proposed commit is `64a846f`. **Activation: NONE.**

This document states what a feasibility probe must establish before the outcome-blind pilot. It does not prescribe an implementation. The Codex probe's coverage of each requirement is in `reviews/CSL-001_D02_CODEX_COMPATIBILITY.md`. Claude's earlier probe is kept as a noncanonical development artifact under `pilot/noncanonical/claude_probe/`. It is not to be run as the CSL-001 feasibility record.

## 1. Constraints on any canonical probe

- Read-only public market data. HTTPS GET only.
- No credentials or account endpoints. No trading or order endpoints.
- Must not compute SMA, crossover signals, ERG decisions, returns, P&L or any arm contrast.
- Writes only outside the git clone. Never overwrites an earlier run.
- Must not draw from a protected evaluation window. Under v0.2 every evaluation datum is prospective, so any historical window is permitted.
- Raw responses are retained, or their retrieval is exactly reproducible, with SHA-256 per response. This makes the snapshot verifiable later.

## 2. Requirements

The venue is set by FD03. Every requirement applies to **the venue whose data the protocol will use**, both for bars (signals, ERG) and for quotes (fills). If bars and quotes come from different venues, each requirement applies to each.

| ID | D02 §V item | The probe must establish | Pass threshold (for proceeding to the pilot) |
|---|---|---|---|
| PR-1 | Historical bar and quote availability | Earliest available 5-minute bar, and earliest available top-of-book quote, for BTC/USD | ≥ 120 days of both before the probe end date |
| PR-2 | Historical quote availability | Historical bid, ask, bid size and ask size around bar closes across the whole window. If the venue offers no historical quotes, state that explicitly. | Quotes available throughout. Otherwise v0.2 §5 is unusable and the protocol needs revision |
| PR-3 | Pagination and rate limits | Rows per request, pagination mechanism, documented and observed rate limits, retry/429 behaviour, request count and time to pull a 90-day window | A 90-day window plus quote samples can be pulled reproducibly |
| PR-4 | Missing grid and zero volume | Over a ≥ 90-day window: expected vs present slots, missing share, longest gap, days > 20% missing, duplicate/misaligned/OHLC-invalid counts (counted, not fatal), zero-volume share, and whether the venue omits or synthesises no-trade intervals | Missing share ≤ 5%; no more than 3 days > 20% missing |
| PR-5 | Quote coverage and delay | At λ ∈ {0, 10, 60} s after sampled bar closes: valid-quote coverage under v0.2 §5.2, invalid-reason counts, spread quantiles, median half-spread, top-of-book USD size quantiles, share where both sides cover $500 / $1,000 / $3,000, first-quote delay | ≥ 95% valid at λ = 10 s. Size coverage at $3,000 ≥ 80%, else FD04 notional fallback |
| PR-6 | Revision and snapshot integrity | Per-UTC-day canonical hash of bar data; a second pull ≥ 24 h later comparing day hashes; a seal over all outputs | 0 changed days, or the revisions are characterised |
| PR-7 | Fee-schedule provenance | For the **execution** venue: the fee page or API source, retrieval time, SHA-256 of the bytes, and the parsed Tier 1 maker/taker values (or flagged for manual confirmation) | Taker fee confirmed and cited |

## 3. Failure semantics

A probe should **measure and report** data defects rather than abort on the first one. A missing candle is a measurement for PR-4, not a reason to stop. Integrity failures (bad JSON, malformed rows, wrong host, oversize response) may still abort, as long as they are reported.

## 4. Mapping to protocol and decisions

| Requirement | Feeds |
|---|---|
| PR-1, PR-4 | FD03 (venue), v0.2 §3 |
| PR-2, PR-5 | v0.2 §5 fill model; FD04 (notional); FD10 (λ, staleness, spread cap) |
| PR-3 | Pilot and collection logistics; FD12 (data custody) |
| PR-6 | v0.2 §3.6 canonical-snapshot rule |
| PR-7 | v0.2 §5.6 fee constant and c_rt |

## 5. Known limits (any venue)

- Top-of-book only, unless the venue offers historical depth.
- Displayed quotes do not establish executable fills.
- Probe samples taken at evenly spaced bar closes are not signal times. The pilot (P-3) repeats the quote analysis at actual signal times.
