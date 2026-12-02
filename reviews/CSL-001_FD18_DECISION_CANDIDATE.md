# FD18 decision candidate, version 2: A ($50 fixed notional) vs A′ (0.0005 BTC fixed quantity). NOT FROZEN

**Operation:** SUBUTAI SUB-008. **Activation: NONE.** **FD18 remains OPEN.** This document does not amend v0.2. Version 1 (`59c5bb8`) is preserved in git history.
**Inputs:**
- SUB-006 liquidity diagnostic (`evidence/CSL001_SUB006_LIQUIDITY_DIAGNOSTIC.md`);
- Codex source review `483764d` (`evidence/CSL001_SUB007_ALPACA_SOURCE_REVIEW.md` on `codex/csl001-sub007-source-review`);
- GPT's SUB-007 reconciliation;
- Gemini's concerns (sustained, with GPT's qualifications). Claude has not received the verbatim text.

**Pending:** Codex's fixed-quantity coverage diagnostic (SUB-008 §III), and the asset-metadata interface for current minimums and increments.
No return or P&L has been computed.

## 0. Correction to version 1

Version 1 §2 said per-trade returns, θ, the MEI and every statistical rule were "invariant to notional apart from minimum-increment rounding." **That overstated it, and it is withdrawn.**
- Returns expressed in bps make the **cost per trade** proportional.
- They do **not** make the **estimand** invariant, because the sizing rule changes **which opportunities are fillable** (§1, item 5).
- They also leave quantity rounding, fee currency and dollar weighting unhandled (items 1 to 4).

Gemini's concern on this point is sustained.

## 1. Reconciliation of the eight items

Status labels: **DOCUMENTED** (source review), **DERIVED** (reasoning or arithmetic), **ASSUMED**, **UNVERIFIED**.

| # | Item | A: $50 fixed notional | A′: 0.0005 BTC fixed quantity | Proposed declaration |
|---|---|---|---|---|
| 1 | **Quantity rounding and minimums** | q = floor(50 / ask to the quantity step). With the archived 0.0001 BTC step (DOCUMENTED, historical), q is **stepwise and price-dependent**: 0.0008 at $60k, 0.0006 at $80k, 0.0005 at $90k–$100k, 0.0004 at $120k; notional $45–$50 (DERIVED). So A is effectively a **variable quantity** | 0.0005 = 5 × 0.0001 steps, on grid. ≥ 0.0001 minimum (DOCUMENTED, historical). Notional = 0.0005 × price | **Current** minimum quantity, step and minimum notional must be established from the asset-metadata interface (Codex, SUB-008 §III) before FD18 closes. **0.00025 and 0.00075 BTC are off the archived step grid**, so they are diagnostics only and infeasible as orders if that step applies |
| 2 | **Entry and exit quantity accounting** | Same issue as A′ | **Material if buy fees are charged in BTC.** Alpaca documents fees "denominated in" the credited asset for coin pairs, and in USD on BTC/USD sells (DOCUMENTED). That implies the BTC/USD **buy** fee is taken in BTC (DERIVED, not confirmed). Then a 0.0005 BTC buy leaves 0.00049875 BTC, which a 0.0001 step can only sell as **0.0004 BTC**, stranding about **19.75%** as dust (DERIVED). At 0.001 BTC the stranded share is about 9.75% | Declare one primary accounting model **before** any computation. **Recommended:** (P) fee modelled as a proportional USD-equivalent charge on both legs, with exit quantity = entry quantity (v0.2 §5.7). **Plus a mandatory disclosed limitation:** in-kind BTC fees and step rounding may leave unsellable dust, which P ignores. PR-7 and Codex should confirm the fee currency and current step. A dust-explicit model is a sensitivity, never primary after the fact |
| 3 | **Variable dollar exposure** | About constant ($45–$50; stepwise) | Proportional to price: $30 at $60k, $45 at $90k, $60 at $120k (DERIVED) | Dollar exposure differs across trades under A′ and, in steps, under A. **USD totals become price-weighted.** See item 4 |
| 4 | **Return normalization** | r = net P&L ÷ actual entry notional | Same formula | **Primary statistics in return units:** θ, p_U, p_CS and LB95/UB95 use r per trade, equally weighted. Calendar contrasts (v0.2 §9.5: Σ(C) − Σ(B), drawdown, exposure-adjusted return) use **normalized P&L = r × N_ref**, with N_ref = $50 for both A and A′, so that arms and periods are weighted equally and are **not** price-weighted. Actual USD P&L is reported descriptively only |
| 5 | **Fill eligibility and the estimand** | Eligible if ask size ≥ q at entry. Eligibility depends on **price × displayed BTC quantity** | Eligibility depends on **displayed BTC quantity only** | **The estimand is θ among opportunities fillable under sizing rule S, and it differs between A and A′.** If ERG labels correlate with displayed size (for example, thinner books in high-range periods), the fillable population interacts with treatment. Declarations: (a) **one primary rule S** fixed now; (b) the other rule's eligibility computed as a **pre-declared secondary**, since both come from the same recorded quotes; (c) fill rates **by ERG label** reported in the evaluation only (never in the pilot; P-3a stays label-blind); (d) the adequacy gate (unfillable ≤ 0.20) applies to S |
| 6 | **Paired comparative design** | Preserved | Preserved | Sizing is a **ledger-level rule** applied identically before any arm is defined. B, C and every D draw stay subsets of the same FILLED ledger. D matches count within FILLED. The circular shift runs over the same ordered ledger. **No arm-specific sizing is permitted** |
| 7 | **Prospective capacity validation** | Coverage falls if displayed BTC quantity × price falls below $50 | Coverage falls if the **displayed BTC quantity distribution itself changes** (venue or market-maker convention). **Price invariance holds only while the sizing convention persists** (Gemini, sustained) | (a) The adequacy gate (§10.1) makes a capacity collapse **INSUFFICIENT_SAMPLE**, never a re-sizing. (b) **No size change** after T0. (c) A pre-declared capacity monitor in the evaluation (share `INSUFFICIENT_SIZE` by week) is descriptive. (d) See item 8 for the out-of-sample check before freeze |
| 8 | **Calibration-sample exposure** | $50 chosen from attempt 2 data (2026-09-01 to 2026-11-30) | 0.0005 BTC chosen from the same data | **Disclosed:** both candidates are capacity-informed from the Sept–Nov 2026 corpus. **That corpus is also the pilot window**, so P-3a evaluated there would be **in-sample**: it cannot validate the size. **Proposed:** P-3a's size validation uses a **window disjoint from the calibration corpus**, e.g. data after 2026-11-30 and before freeze, collected under a future release. Only displayed-size data was seen; no outcome quantity |

## 2. Comparison (pending Codex's diagnostic)

| Criterion | A ($50) | A′ (0.0005 BTC) |
|---|---|---|
| Overall prevailing both-side coverage | 96.05% (measured, L4) | **Pending** (SUB-008 §III) |
| Daily coverage | 15 of 90 days < 95%; 5 < 80% (L6) | Pending |
| Price dependence of eligibility | Yes (USD threshold against a BTC-denominated book) | No, while the BTC sizing convention persists |
| Order-grid conformity (archived step) | Requires rounding; stepwise quantity | On grid |
| Dust risk under in-kind BTC fees | Present (step-dependent) | Present (about 20% at 0.0001 step), **if** the buy fee is in BTC |
| Dollar weighting | ~Constant | Price-proportional; handled by normalization (item 4) |
| Closeness to v0.2's fixed-notional design | Closer | Further |

## 3. Claude's assessment (not a decision)

- **Neither candidate is ready to decide.** Three facts are open: current minimum and step, buy-fee currency, and A′ coverage. All three can be settled without market contact (Codex metadata interface, PR-7 capture, Codex offline diagnostic).
- **If the buy fee is in BTC and the step is 0.0001,** both candidates carry material dust risk. **Model P (proportional USD-equivalent fees, equal entry and exit quantity) with an explicit limitation** is then the simplest defensible primary. A dust-explicit model would add execution complexity that SUB-008 §I asks to avoid.
- **A′ is preferable if** its coverage is comparable to A's: it removes the price-level dependence of eligibility, and it is order-grid-native. **A is preferable if** A′ coverage is materially lower, or if staying close to v0.2's fixed-notional semantics is valued more.
- **Either way:**
  - one primary sizing rule and one primary accounting model are declared before computation;
  - the other rule is a pre-declared secondary;
  - P-3a validation uses data **outside** the calibration corpus;
  - no re-sizing after any pilot or evaluation output.

> **SUB-009 update:** A′ coverage is 96.10% vs 96.05% for A (in-sample; `evidence/CSL001_SUB008_FIXED_QUANTITY_DIAGNOSTIC.md`). **0.0005 BTC is now the leading candidate.** Accounting items 2–4 are developed in `reviews/CSL-001_FD18_ACCOUNTING_DECISION_PACKAGE.md`.

## 4. Open inputs

| Input | Owner |
|---|---|
| A′ (and 0.00025 / 0.00075 / 0.001 BTC) coverage, aggregate and daily, compared with $50 | Codex (offline, sealed attempt 2) |
| Read-only asset-metadata interface for current `min_order_size`, `min_trade_increment`, `price_increment` | Codex (identify only; no credentialed call) |
| Fee currency on BTC/USD buys; Tier 1 taker | Founder PR-7 capture (`pilot/PR7_FEE_PROVENANCE_PROCEDURE.md`), plus a reading |
| Bounded challenge of the fixed-BTC candidate | Gemini |
| Final founder decision package | GPT |
