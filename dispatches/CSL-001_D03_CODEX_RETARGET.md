# A-TEAM DISPATCH | CSL-001 D03: canonical probe retarget to Alpaca
**Date:** 2026-11-30 (ET)
**From:** Founder (decision FD03), prepared by Claude (specification lead)
**To:** Codex (owner of the canonical feasibility implementation)
**CC:** GPT (accepts thresholds before the probe runs)
**Activation:** NONE

## I. Decision

**FD03 = Option A: Alpaca v1beta3 for both bars and quotes, conditional on the feasibility probe.** If Alpaca fails any predefined threshold, FD03 is reopened and Option B evaluated. **No venue may be silently substituted.** Coinbase is preserved as a potential future comparative data source.

**Status (PREFLIGHT-01):** implemented by Codex at `fa9d46d`, then `87bd46c`, `38e9707` and **`2e7fc64` (pinned, `report_version` 3)**. Windows offline preflight PASSED. See `governance/CONVERGENCE_REGISTER.md`. Earlier status (COP-001.1): implemented by Codex at `fa9d46d`, updated at `87bd46c`. Reviewed in `reviews/CSL-001_FPR_RECONCILIATION.md` (CX-09 to CX-14). The thresholds are superseded by `pilot/FEASIBILITY_REQUIREMENTS.md` revision 3.

## II. Task for Codex

Retarget the canonical feasibility probe to Alpaca so that it measures PR-1 to PR-8 in `pilot/FEASIBILITY_REQUIREMENTS.md`.

- **Do not modify or delete** the Coinbase probe at `64a846f` on `codex/csl001-data-feasibility`. Build the Alpaca version on a new branch or as a new module, leaving the Coinbase code in place for future comparative use.
- How you structure it (venue adapters, file layout) is your decision.

### Endpoints (public, no authentication)

| Purpose | Endpoint |
|---|---|
| Bars | `GET https://data.alpaca.markets/v1beta3/crypto/us/bars?symbols=BTC/USD&timeframe=5Min&start=…&end=…&limit=…&sort=asc&page_token=…` |
| Quotes | `GET https://data.alpaca.markets/v1beta3/crypto/us/quotes?symbols=BTC/USD&start=…&end=…&limit=…&sort=asc&page_token=…` |
| Fee provenance | `GET https://docs.alpaca.markets/docs/crypto-fees` |

Responses are keyed by symbol (`bars["BTC/USD"]`, `quotes["BTC/USD"]`) and paginated by `next_page_token`. Bar fields: `t,o,h,l,c,v,n,vw`. Quote fields: `t,bp,bs,ap,as`. Timestamps are RFC 3339 with up to nanosecond precision. Alpaca documents that bars with no trades have volume 0 and quote-derived prices.

### Interface requirements, carried from the compatibility review

| IR | Requirement |
|---|---|
| IR-01 | Quote source: Alpaca historical quotes (PR-2, PR-5) |
| IR-02 | Missing bars are **measured, not fatal**. Keep fail-closed behaviour for integrity errors only |
| IR-03 | Discover the earliest available bar and quote (PR-1) |
| IR-04 | Bounded multi-request mode for ≥ 90 days, with pacing, 429/retry handling and a per-request log including rate-limit headers (PR-3) |
| IR-05 | Retain raw responses outside the clone; per-UTC-day canonical hashes; seal; comparison with an earlier run (PR-6) |
| IR-06 | Fee provenance record (PR-7) |
| IR-07 | Normalise order per venue before validation (Alpaca: `sort=asc`) |
| IR-08 | Tests runnable on the founder's Windows Python 3.12 |
| **IR-09 (new)** | Quote-derived bar prevalence: overall, per day, and per 12-bar window (PR-4b) |
| **IR-10 (new)** | Timestamp consistency checks: bars, quotes, and the cross-feed midpoint-in-range test (PR-8) |

### Keep from your current design

Plan-only default with explicit `--request`; no redirects; timeouts; response-size caps; `Decimal` parsing; no credentials; no values printed beyond the summary.

### Prohibited

SMA, crossover signals, ERG decisions, returns, P&L, arm contrasts; any credential, account, trading or order endpoint; writing inside the clone.

## III. Sequence

1. GPT accepts the PR thresholds in `pilot/FEASIBILITY_REQUIREMENTS.md` §2. They are fixed before any output is seen.
2. Codex implements, with tests, and returns the commit hash.
3. Claude reviews the implementation against IR-01 to IR-10 and PR-1 to PR-8, without modifying it.
4. The founder runs the probe on Windows, twice, ≥ 24 h apart.
5. Claude reports pass or fail per threshold, then applies the §3 decision rule. If anything fails: FD03 is reopened and Option B evaluated.

No freeze, strategy evaluation, paper orders, live orders or trading credentials are authorised.

**End of dispatch.**
