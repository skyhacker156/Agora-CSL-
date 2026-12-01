# FD18 founder decision package (bounded)

> **SUB-010:** the signable final record is `governance/FD18_DECISION_RECORD.md`. This package is its supporting rationale.

**Operation:** SUBUTAI SUB-009 closure. **Activation: NONE.** **FD18 remains OPEN until the founder decides. Nothing here is adopted.**

**Reviewer status:**
- GPT conditionally supports Model P for the narrow component-efficacy objective.
- **Gemini's review is outstanding** (temporarily unavailable; no concurrence attributed).
- Claude recommends as below.

**Unchanged by any FD18 outcome:** every feasibility threshold (rev 5), FD17 (PR-6 = 0), OA-02 technical acceptance, the `report_version` 4 pins (`dc72c7e`), the MEI, and the statistical rules. FD18 governs the **execution model of the pilot and evaluation**. It does not govern feasibility.

## 1. What the founder is asked to decide

| Item | Recommended | Alternatives |
|---|---|---|
| **FD18-a: primary sizing rule** | **Fixed quantity 0.0005 BTC per entry** | Fixed $50 notional, which rounds to a stepwise 0.0004–0.0008 BTC on the archived step; or a depth-aware model (prospective book recording; not recommended for CSL-001); or venue reconsideration (FD03) |
| **FD18-b: secondary sizing rule** (eligibility computed from the same recorded quotes, pre-declared, never decision-bearing) | **Fixed $50** | None |
| **FD18-c: accounting model** | **Model P**: proportional fees booked in USD at each fill; exit quantity = entry quantity; no residual; **episode independence as a declared research-model abstraction** | Model I (inventory-aware). It breaks the paired-ledger design and would require a protocol redesign and an account-level simulation. Preserved for EAR |
| **FD18-d: claim scope** | **Component efficacy only:** whether ERG selects better SMA 20/50 entries than matched random selection, in per-trade return units, at displayed Alpaca top of book, under proportional costs. **No portfolio-performance, capacity or executable-fill claim** | — |

## 2. Evidence (all in sample, on the Sept–Nov 2026 calibration corpus)

| Fact | Value | Source |
|---|---|---|
| Displayed coverage at 0.0005 BTC / $50 | 96.10% / 96.05% (1,921 both, 1 BTC-only on 2026-11-05, 0 USD-only) | SUB-008 diagnostic, GPT-verified `d8d62f7a…` |
| Daily coverage, 0.0005 BTC | 15/90 days < 95%; 5/90 < 80%; worst 63.64% on 2026-10-03 | Same |
| Original notionals ($3,000 / $1,000 / $500) | 0% both-side coverage | SUB-006 diagnostic `ae813817…` |
| Quantity step and minimum | 0.0001 BTC (archived; **current value unverified**) | Codex `483764d` |
| Fee currency on BTC/USD buys | **Unverified** (inferred BTC) | PR-7 pending |
| Model I residual dynamics | Up to ~0.0001 BTC carried; truncated exits at trades 1, 81, 161 | Exact arithmetic; Codex fixture `b558190` agrees |

## 3. Conditions attached to the recommendation (all must be written into v0.3 before any pilot computation)

1. **Disclosure:** the size was chosen after exposure to displayed-liquidity data, from capacity diagnostics only. No signal, return, P&L or arm quantity was seen.
2. **Out-of-sample capacity validation:** pilot P-3a, at signal times, uses data **outside** the Sept–Nov calibration corpus (a new window under a future release). In-sample P-3a does not validate the size.
3. **No re-sizing** after any pilot or evaluation output. A P-3a FAIL leads to a depth-aware model or venue reconsideration, never a smaller size.
4. **Accounting conditions** (package §4): identical accounting across arms; episode independence as a declared abstraction; costs stated, not assumed equal; limitations disclosed (in-kind fees, end-of-day posting, step rounding, sub-minimum residual with no independently sellable quantity under assumed rules (not necessarily zero economic value)); quantity-only Model I sensitivity reported descriptively.
5. **Venue facts recorded before freeze:**
   - fee currency and posting (PR-7);
   - current minimum and step (read-only asset-metadata interface).

   **If the step is not 0.0001 BTC, or 0.0005 BTC is below the current minimum, FD18-a is reopened.**
6. **Adequacy unchanged:** unfillable ≤ 0.20 (v0.2 §10.1) applies under the primary rule. A capacity collapse produces INSUFFICIENT_SAMPLE.
7. **Economic relevance stated:** about $45 per trade at $90k BTC, under 2% of the $3,000 reference capital. CSL-001 tests selection efficacy, not deployable economics.

## 4. Founder options

| Option | Effect |
|---|---|
| **Approve as recommended** | FD18 DECIDED. Claude drafts v0.3 (sizing, accounting, claim scope, change log); GPT reviews; v0.2 is preserved in history |
| **Approve with $50 primary and 0.0005 BTC secondary** | The same, with the rules swapped. Price-dependent eligibility is disclosed |
| **Defer until Gemini's review** | FD18 stays OPEN. Attempt 3 (feasibility) can still proceed: its release is separate from FD18 |
| **Reject the top-of-book approach** | Choose a depth-aware model or venue reconsideration. This is a larger redesign, and the CSL-001 timeline extends |

**Decision record format:** "FD18 = [option]; date; any conditions changed (none permitted to relax thresholds)."
