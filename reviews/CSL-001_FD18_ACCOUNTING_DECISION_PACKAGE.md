# FD18 accounting-model decision package: proportional (P) vs inventory-aware (I)

**Operation:** SUBUTAI SUB-009. **Activation: NONE.** **FD18 remains OPEN.** This document does not amend v0.2.
**Leading sizing candidate:** 0.0005 BTC fixed quantity (A′), conditional on venue constraints and the closure of this accounting decision (SUB-009 §III).
**Venue-rule status:**

| Rule | Status |
|---|---|
| 0.0001 BTC minimum and step | DOCUMENTED, historical (Codex `483764d`) |
| Fee currency on BTC/USD buys | **UNVERIFIED** (inferred to be BTC) |
| "Fees are currently calculated and posted end of day" | DOCUMENTED (Alpaca crypto fees page, retrieved via search 2026-11-30) |

Every figure below is either exact arithmetic (Decimal, f = 0.0025, step = 0.0001 BTC) or explicitly labelled. No market data, returns or P&L were used.

## 1. The seven quantities

| # | Quantity | Model P (proportional, USD-equivalent) | Model I (inventory-aware) |
|---|---|---|---|
| 1 | Gross purchased BTC | Q_g = 0.0005 | Q_g = 0.0005 |
| 2 | BTC-denominated entry fee | None in BTC. The entry fee is f × Q_g × ask, in USD | F = f × Q_g = **0.00000125 BTC** (if charged in BTC) |
| 3 | Net credited BTC | Q_g | Q_n = Q_g − F = **0.00049875 BTC** (sub-case I-a: fee deducted at fill) |
| 4 | Pending fee liability and posting time | Not modelled; the fee is booked at fill | **Two unverified sub-cases.** **I-a:** fee deducted from the fill immediately. **I-b:** fee posted at end of day (DOCUMENTED wording), so Q_g is held and sellable intraday and a BTC liability of 0.00000125 posts later; settlement against a zero BTC balance is **UNVERIFIED** |
| 5 | Sellable quantity under the 0.0001 step | Q_g = 0.0005 (on grid) | **I-a:** floor((residual + Q_n) / step) × step. The first exit sells **0.0004**; later exits usually sell 0.0005 (table below). **I-b:** 0.0005 intraday, then the EOD liability |
| 6 | Residual inventory and mark-to-market | None; flat between trades | **I-a:** residual 0.00009875 BTC after the first trade, then falling by 0.00000125 per round trip, wrapping back to about 0.0001 every 80 round trips (truncated exits at trades 1, 81, 161, …; exact). The account holds about **0.0001 BTC (~20% of a position) when nominally flat**. It is marked at the bid (liquidation value) and its P&L is the price drift on the residual |
| 7 | Effect on paired comparisons | Episodes stay independent. All arms remain views of one ledger (v0.2 §6.3). Pairing, D matching and the circular shift are intact | **Path dependence:** each exit quantity depends on the prior residual, so C's and D's exits differ from B's for the same opportunity. Arms can no longer be subsets of one ledger; each arm needs its own simulation. Residual P&L adds arm-specific noise unrelated to the signal. **v0.2 §6.3, §8.2–8.3 and §9.6 would need redesign** |

**Exact I-a sequence** (repeated round trips; quantities only):

| Trade | Hold before exit | Sold | Residual after |
|---|---|---|---|
| 1 | 0.00049875 | 0.0004 | 0.00009875 |
| 2 | 0.00059750 | 0.0005 | 0.00009750 |
| 3 | 0.00059625 | 0.0005 | 0.00009625 |
| … | … | 0.0005 | −0.00000125 per trade |
| 8 | 0.00059000 | 0.0005 | 0.00009000 |

## 2. Cost equivalence and difference

- **Per-trade fee cost is equivalent in expectation.** P charges f × Q_g × ask at entry. I-a gives up F BTC, worth about f × Q_g × (exit price) (DERIVED). The difference is f × Q_g × (exit − entry price), a second-order term of about 25 bps of the trade's own move.
- **The material difference is not cost. It is residual exposure and path dependence** (items 6 and 7).

## 3. Claim scopes

| Claim type | Supportable under P? | Supportable under I? | Basis |
|---|---|---|---|
| **Signal or component efficacy:** does ERG select better SMA entries than matched random selection, in per-trade return units, at displayed top-of-book under proportional costs? | **Yes**, with the disclosures in §4 | Yes in principle, but the comparison is muddied by arm-specific residual noise and loses the paired-ledger design | CSL-001 §1 claim scope |
| **Executable portfolio performance:** what an account would actually have earned | **No** | Only partially. It still lacks real fills, queue position, depth, actual fee timing, and capital and inventory constraints across arms | Gemini B3 and B5 |

**CSL-001's objective is component efficacy (§1).** It never claims portfolio performance. Under either model, result statements must say so.

## 4. Minimum accounting conditions for a defensible component-efficacy comparison (proposed)

1. **Identical accounting for every arm:** one model, applied at the ledger level before arms are defined.
2. **Episode independence**, so that subset arms, exact-count random draws and circular shifts are valid. **P satisfies this; I does not.**
3. **Costs not understated.** P's USD-equivalent fee is equivalent to the in-kind fee in expectation (§2). P also charges a full exit-leg fee on Q_g, where I-a charges it on the smaller sold quantity: slightly conservative.
4. **Disclosed limitations.** Result text must state that the following are not modelled:
   - in-kind BTC fees;
   - end-of-day fee posting;
   - step rounding;
   - residual inventory (up to about 0.0001 BTC, ~20% of the 0.0005 BTC position, if I-a rules apply).
5. **A quantified bound reported in the evaluation**, descriptive only: (a) the number of exits that I-a would have truncated (e.g. 0.0004 instead of 0.0005); (b) the P&L that would have accrued on a residual of 0.0001 BTC over the evaluation window, as an **upper bound** on the residual-exposure effect; (c) both computed identically for every arm and never used in any disposition.
6. **Venue facts recorded before freeze:**
   - fee currency (PR-7 capture);
   - fee posting time (DOCUMENTED wording, to be confirmed);
   - current minimum and step (Codex metadata interface).

   If the step is much finer than 0.0001 BTC, the residual problem shrinks accordingly and §1 items 5 and 6 are re-stated.

## 5. Recommendation (not a decision)

- **Primary model for CSL-001: P (proportional USD-equivalent fees; exit quantity = entry quantity; no residual)**, together with the §4 conditions and the §3 claim scope.
  - It keeps v0.2's paired-ledger design intact.
  - It adds no execution-model complexity (SUB-009 §I).
  - It supports exactly the claim CSL-001 makes.
- **Model I as a descriptive bound only** (§4 item 5), computed only in the final evaluation, after the primary dispositions, for all arms identically.
- **Inventory-aware accounting belongs to the execution-governance track (EAR).** EAR already concerns exposure accounting for actual paper fills. This package does **not** redesign EAR. It records the dust and EOD-posting facts as inputs EAR may need when it reaches BTC/USD round trips.
- **If GPT or Gemini judge P insufficient** for a component-efficacy claim, the next step is a protocol revision that replaces the paired-ledger design. That is a material change, not an accounting tweak.

## 6. Dependencies

| Item | Owner | Status |
|---|---|---|
| Synthetic fixture: in-kind fees × step × repeated round trips; inventory conservation; residual exposure | Codex (SUB-009 §V) | Pending. This package's I-a table should match its output |
| Fee currency and posting time | Founder PR-7 capture | Pending |
| Current minimum and step | Codex metadata interface | Pending |
| Challenge of P for component efficacy | Gemini | Pending |
| Review | GPT | Pending |
