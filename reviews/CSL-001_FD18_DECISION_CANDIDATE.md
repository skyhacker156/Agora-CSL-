# FD18 decision candidate: $50 experimental notional (NOT FROZEN)

**Operation:** SUBUTAI SUB-007. **Activation: NONE.** **Status: candidate for Gemini challenge and GPT reconciliation. FD18 remains OPEN. This document does not amend v0.2.**
**Evidence base:** `evidence/CSL001_SUB006_LIQUIDITY_DIAGNOSTIC.md` (L1 to L6). No return or P&L has been computed by anyone.

## 1. Mandatory disclosure: capacity-informed selection after data exposure

Any notional chosen now is chosen **after** the team has seen displayed-liquidity data from the same venue (attempt 2, Sept–Nov 2026). This is disclosed in full:

| Fact | Status |
|---|---|
| Original notional | $3,000 (v0.2 §5.8). FD04 fallbacks $1,000 and $500. All set **before** any data |
| Why it is being revisited | 0% both-side displayed coverage at $500 and above (L4). The original top-of-book fill model is unsupported (level 3). This is a capacity finding, not a performance finding |
| What the candidate is selected from | **Only displayed-size distributions** (L1 to L6). No SMA, ERG, signal, return, P&L or C/B/D quantity was computed or seen |
| Can the selection be tuned to outcomes? | **Not directly.** The evaluation window is prospective and unseen. Indirect risk: liquidity in Sept–Nov 2026 may not represent the prospective window |
| Original protocol | Preserved unchanged in git history (v0.2 at `40e3150` and later). Any adoption needs a **new protocol revision** (v0.3) with a change log; the original is never rewritten |

## 2. Why the notional does not change the statistical test

v0.2's estimand θ and the MEI are defined in **return per unit notional** (bps). Fees are proportional (25 bps per side), and spread costs are proportional to price. So per-trade returns, θ, the MEI and every statistical rule are **invariant to notional**, apart from minimum-increment rounding (to be checked against Codex's increment report).

The notional matters **only** for execution realism: whether the order fits within displayed top-of-book size. Lowering the notional therefore changes **no threshold**. It changes which execution claim the experiment can support.

## 3. Candidates

| Option | Definition | For | Against |
|---|---|---|---|
| **A. $50 fixed notional** (examined, per SUB-007) | v0.2 §5.8 notional $50; q = 50 / ask | Highest round figure with ≥ 95% overall prevailing coverage (96.05%, L4) | Only about 1.5 points of margin over 95%. 15 of 90 days below 95% and 5 below 80% (L6). **Because displayed size is fixed in BTC (L3), a USD notional's coverage falls if BTC's price falls** during the prospective window |
| **A′. Fixed BTC quantity** (variant for challenge) | q = a fixed BTC quantity (e.g. 0.0005 BTC, half the modal 0.001 BTC), notional = q × ask | Coverage is **invariant to BTC price**, because it tracks the sizing convention directly (L1, L3) | The notional varies with price. It departs further from v0.2's fixed-notional design. The quantity must respect venue minimums and increments (Codex report pending) |
| **B. Depth-aware fill model** | Walk recorded order-book depth | Closer to executable reality | No historical depth on Alpaca; needs prospective book recording. A level-3 redesign with a long delay |
| **C. Capacity caveat at $3,000** | Keep the notional; report fills as not executable at displayed size | No change to design | Conflicts with v0.2 §5.4 (entries would be about 100% `INSUFFICIENT_SIZE`); would need a protocol revision; it is effectively not an experiment on fillable trades |
| **D. Venue reconsideration (FD03)** | Different quote venue | Possibly deeper books | FD03 Option B (Coinbase bars) does not change Alpaca quote depth. A new quote venue reopens feasibility from scratch |

## 4. Conditions any adopted notional must meet (proposed; none are new feasibility thresholds)

1. **Signal-time gate unchanged.** Pilot P-3a (entry coverage ≥ 0.95, unfillable ≤ 0.20 at signal times) is evaluated at the adopted size. Uniform-sample coverage (L4) is **not** a substitute: signals may cluster in thin periods.
2. **Daily variability disclosed.** Day-level coverage (L6) is reported with the pilot. A pre-declared diagnostic counts evaluation days with coverage below 80%, reported, not gating.
3. **Venue constraints.** The size must be at or above the documented minimum order quantity and notional, and respect increments (Codex report pending). If $50 or the chosen quantity is below a documented minimum, it is infeasible.
4. **Claim scope narrowed.** Every result statement adds: "simulated at ≤ $50 (or q BTC) per trade, fillable at displayed Alpaca top of book; no claim about larger sizes, depth, queue position or actual fills."
5. **Economic relevance disclosed.** At $50 per trade, with one position against the $3,000 I-1 reference capital, capital use is under 2%. CSL-001 remains a **component-efficacy** test in return terms. It is not evidence that the strategy can deploy meaningful capital.
6. **Decision recorded before computation.** FD18 is decided and recorded in a v0.3 change log **before** any pilot computation that uses it, and is never revisited after pilot or evaluation outcomes are seen.

## 5. Claude's assessment (not a decision)

- **A ($50) is defensible**, under the conditions in §4, as a capacity-constrained research notional. The disclosure in §1 is necessary and sufficient, because no outcome quantity was seen.
- **A′ (fixed BTC quantity) is the more robust variant.** L3 shows sizing is in BTC, so a fixed-USD notional builds price-level dependence into fillability. If the prospective window's BTC price is meaningfully below Sept–Nov levels, $50 coverage would degrade, and P-3a would catch it only at pilot time. I recommend Gemini and GPT weigh A′ explicitly.
- **Either way, the margin is thin.** 96% overall with poor days (L6) means P-3a at signal times is the real test. A P-3a FAIL at the adopted size should lead to options B or D, **not** to lowering the size again after seeing the pilot.
- **Not recommended:** C, because it abandons fillability. B, as a CSL-001 step, because the delay is out of proportion to a component-efficacy question; B may be suitable for a later experiment.

## 6. Open inputs before FD18 can be decided

| Input | Owner |
|---|---|
| Minimum order quantity and notional, increments, quote-size semantics, top-of-book representation | Codex documentation report (SUB-007 §IV) |
| Challenge on capacity-informed selection, daily variability, signal-time representativeness, displayed vs simulated fills | Gemini (SUB-007 §V) |
| Reconciliation | GPT |
| Decision | Founder |
