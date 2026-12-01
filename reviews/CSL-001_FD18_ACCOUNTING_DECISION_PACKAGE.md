# FD18 accounting-model decision package, version 2: proportional (P) vs inventory-aware (I)

**Operation:** SUBUTAI SUB-009. **Activation: NONE.** **FD18 remains OPEN.** This document does not amend v0.2.
**Version 2 (SUB-009 closure)** resolves GPT findings SUB9-G01 to G04 (§7). Version 1 (`cbcda9d`) is preserved in git history. **Gemini is temporarily unavailable** (access limits). Its methodological review is **outstanding**, and **no concurrence is attributed to Gemini.** GPT conditionally supports Model P for the narrow component-efficacy objective.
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
| 6 | Residual inventory: valuation vs liquidation | None; flat between trades | **I-a:** residual 0.00009875 BTC after the first trade, then falling by 0.00000125 per round trip, wrapping back to about 0.0001 every 80 round trips (truncated exits at trades 1, 81, 161, …; exact; matches Codex fixture `b558190`). The account holds up to about **0.0001 BTC (~20% of a position) when nominally flat**. **Valuation ≠ liquidation (SUB9-G02):** (a) **bid-marked value** = residual × bid, an accounting mark only; (b) **liquidation value** = what can actually be sold. The residual is **below the archived 0.0001 BTC minimum sell size**, so under the assumed rules it has **no independently sellable quantity under the assumed venue rules (0.0001 BTC minimum sell); this does **not** mean zero economic value. SUB9-G02 remains **conditional on actual venue liquidation rules**** (SUB-011). It can be sold only once pooled with a later purchase. A bid mark therefore overstates what is **immediately sellable**, and economic value depends on rules not yet verified |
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

- **Per-trade fee difference: no unqualified equivalence (SUB9-G01; version 1's "equivalent in expectation" is withdrawn).**
  - P charges f × Q_g × a_entry in USD at entry. I-a gives up F = f × Q_g BTC, whose USD value depends on when and at what price it is valued (DERIVED).
  - Valued at the exit bid, the difference is f × Q_g × (b_exit − a_entry). That is f times the trade's own gross price move, plus a spread term.
  - It is **not outcome-neutral.** It correlates with the very trade return under study, so its expectation conditional on a selected arm need not be zero.
  - It is **bounded in magnitude by f × |b_exit − a_entry| × Q_g**, i.e. 0.25% of the trade's gross USD move: second order, but non-zero.
  - It is **disclosed, not assumed away.** Fee posting time (end of day) and fee currency (UNVERIFIED) can change the valuation point further.
- **The material difference is not cost. It is residual exposure and path dependence** (items 6 and 7).

## 3. Claim scopes

| Claim type | Supportable under P? | Supportable under I? | Basis |
|---|---|---|---|
| **Signal or component efficacy:** does ERG select better SMA entries than matched random selection, in per-trade return units, at displayed top-of-book under proportional costs? | **Yes**, with the disclosures in §4 | Yes in principle, but the comparison is muddied by arm-specific residual noise and loses the paired-ledger design | CSL-001 §1 claim scope |
| **Executable portfolio performance:** what an account would actually have earned | **No** | Only partially. It still lacks real fills, queue position, depth, actual fee timing, and capital and inventory constraints across arms | Gemini B3 and B5 |

**CSL-001's objective is component efficacy (§1).** It never claims portfolio performance. Under either model, result statements must say so.

## 4. Minimum accounting conditions for a defensible component-efficacy comparison (proposed)

1. **Identical accounting for every arm:** one model, applied at the ledger level before arms are defined.
2. **Episode independence**, so that subset arms, exact-count random draws and circular shifts are valid. **P satisfies this; I does not.** **Classification (SUB9-G04): episode independence is a research-model abstraction (ASSUMED), not a property of the venue or of a real account.** A real account carries inventory, pending fees, capital and rounding across trades. P deliberately abstracts these away so that the paired selection comparison is well-defined.
3. **Costs stated, not assumed equal.** P books both fees in USD at fill. Its difference from in-kind valuation is the outcome-correlated term in §2, bounded at 0.25% of the trade's gross move; it is disclosed and never assumed to average out. P charges the exit-leg fee on Q_g, where I-a charges it on the sold quantity (0.0004 or 0.0005).
4. **Disclosed limitations.** Result text must state that the following are not modelled:
   - in-kind BTC fees;
   - end-of-day fee posting;
   - step rounding;
   - residual inventory (up to about 0.0001 BTC, ~20% of the 0.0005 BTC position, if I-a rules apply; not independently sellable under the assumed rules, which is not necessarily zero economic value).
5. **Quantity-only sensitivity, reported in the evaluation; no P&L (SUB9-G03).** Version 1's "P&L on a 0.0001 BTC residual over the window, as an upper bound" is **withdrawn**. It was not a valid bound: the residual varies, its P&L is sign-varying and path-dependent per arm, and computing it properly would need an account-level simulation, which is out of scope. Replacement, descriptive only, identical for every arm, and never used in any disposition:
   - (a) the number of exits I-a would truncate (0.0004 instead of 0.0005) over the arm's trade sequence;
   - (b) the maximum and time-averaged residual in BTC under I-a;
   - (c) the fraction of the evaluation window during which a sub-minimum residual would be held.

   All three are **quantities only**: no prices, no P&L.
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
- **Model I is preserved as EAR-relevant research evidence,** together with Codex's synthetic fixture (`b558190`, handoff `1ecbef9`; 3/3 tests pass for Claude; its cycles 1–3 match this package's exact table). In CSL-001 it contributes **only** the quantity-only sensitivity of §4 item 5. **CSL-001 does not become an account-level trading simulator.**
- **Inventory-aware accounting belongs to the execution-governance track (EAR).** EAR already concerns exposure accounting for actual paper fills. This package does **not** redesign EAR. It records the dust and EOD-posting facts as inputs EAR may need when it reaches BTC/USD round trips.
- **If GPT or Gemini judge P insufficient** for a component-efficacy claim, the next step is a protocol revision that replaces the paired-ledger design. That is a material change, not an accounting tweak.

## 6. Dependencies

| Item | Owner | Status |
|---|---|---|
| Synthetic fixture: in-kind fees × step × repeated round trips; inventory conservation; residual exposure | Codex (SUB-009 §V) | **Done: `b558190` / `1ecbef9`. Reproduced on Windows (31/31; script `c082e630…`, verified by Claude; `evidence/CSL001_SUB009_ACCOUNTING_FIXTURE_REPRODUCTION.md`).** Claude ran it read-only: 3/3 tests; cycles 1–3 match the exact I-a table (independent code, COMPUTED agreement). Its venue-rule assumptions are labelled in its output (entry fee in BTC; posting after exit; pooled residual; minimum sell 0.0001) |
| Fee currency and posting time | Founder PR-7 capture | Pending |
| Current minimum and step | Codex metadata interface | Pending |
| Challenge of P for component efficacy | Gemini | **Outstanding: Gemini temporarily unavailable (access limits). No concurrence attributed** |
| Review | GPT | **Closure of version 2 (`d9e2626`, SUB-010):** G01 CLOSED; G02 CONDITIONALLY CLOSED; G03 CLOSED; G04 CLOSED within accounting scope. Conditional support for Model P |

## 7. GPT findings resolved (version 2)

| Finding | Resolution | Where |
|---|---|---|
| SUB9-G01: unqualified fee equivalence in expectation | Withdrawn. Replaced by an exact difference term, f × Q_g × (b_exit − a_entry), shown to be outcome-correlated and bounded at 0.25% of the gross move | §2 |
| SUB9-G02: bid-marked valuation vs liquidation value | Separated. Under assumed rules, a sub-minimum residual has no independently sellable quantity, which is **not** zero economic value; a bid mark is an accounting mark only. **CONDITIONALLY CLOSED (GPT); conditional on actual venue liquidation rules** | §1 item 6 |
| SUB9-G03: continuous residual-holding P&L upper bound | Withdrawn. Replaced by quantity-only sensitivity: truncated exits, residual size, holding fraction; no P&L | §4 item 5 |
| SUB9-G04: episode independence | Classified as a research-model abstraction (ASSUMED) | §4 item 2 |
