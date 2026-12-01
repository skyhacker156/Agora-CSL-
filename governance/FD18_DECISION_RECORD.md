# FD18 decision record (final bounded form)

**Status: PENDING FOUNDER DECISION.** **Activation: NONE.** This record is prepared for signature. Until the founder completes §4, FD18 stays OPEN and nothing below is in force.

## 1. Decision proposed (SUB-010 research direction)

| Item | Proposed |
|---|---|
| FD18-a: primary sizing | **Fixed 0.0005 BTC per entry** |
| FD18-b: secondary sizing | Fixed $50 notional (eligibility computed from the same recorded quotes; pre-declared; never decision-bearing) |
| FD18-c: accounting | **Model P**: proportional fees booked in USD at each fill; exit quantity = entry quantity; no residual. Episode independence is a **declared research-model abstraction** |
| FD18-d: claim scope | **Component efficacy only.** **No executable portfolio-performance, capacity or fill claim** |
| Model I | **Retained as EAR-relevant research evidence** (Claude's exact table; Codex fixture `b558190`, reproduced on Linux and Windows). In CSL-001 it contributes only quantity-only sensitivity: no prices, no P&L |

## 2. Review state at signature

| Reviewer | State |
|---|---|
| GPT | Accounting package v2 (`d9e2626`): SUB9-G01 CLOSED; **SUB9-G02 CONDITIONALLY CLOSED** (GPT's condition was not relayed verbatim to Claude. Claude's reading, not attributed to GPT: it most plausibly depends on actual venue liquidation semantics for sub-minimum residuals; §3, item 3); SUB9-G03 CLOSED; SUB9-G04 CLOSED within accounting scope. Conditional support for Model P |
| Gemini | **Temporarily unavailable; review outstanding; no concurrence attributed** |
| Claude | Recommends §1, with the conditions in §3 |

## 3. Conditions (binding if approved; none relaxes any threshold)

**External verification required before freeze.** If any item contradicts the assumptions, FD18-a or FD18-c is reopened.
1. **Current BTC/USD asset constraints:** minimum order quantity, quantity step and price increment, from the read-only asset-metadata interface Codex identified. FD18-a is reopened if the step ≠ 0.0001 BTC or 0.0005 BTC < the minimum.
2. **PR-7 fee provenance,** including the fee currency on BTC/USD buys (`pilot/PR7_FEE_PROVENANCE_PROCEDURE.md`).
3. **Fee settlement and liquidation semantics** where relevant: posting time, and whether sub-minimum residuals can be liquidated. These bear on the disclosed limitations, and plausibly on SUB9-G02's condition.

**Protocol and validation requirements:**
4. **v0.3 protocol revision** carrying FD18-a to FD18-d, with a change log. **v0.2 is preserved unchanged in history.**
5. **Disclosure** of capacity-informed selection after exposure to the Sept–Nov 2026 displayed-liquidity corpus. No outcome quantity was seen.
6. **Prospective and out-of-sample validation preserved:**
   - pilot P-3a, at signal times, on data **outside** the calibration corpus;
   - adequacy (unfillable ≤ 0.20) under the primary rule;
   - no re-sizing after any pilot or evaluation output. A P-3a FAIL leads to a depth-aware model or venue reconsideration, never a smaller size.
7. **Disclosed limitations in every result statement:** in-kind fees, end-of-day posting, step rounding, sub-minimum residual (zero standalone liquidation value), and the outcome-correlated fee-valuation difference (bounded at 0.25% of the trade's gross move).

**Unchanged:** every feasibility threshold (rev 5), FD17 (PR-6 = 0), OA-02 technical acceptance, the `report_version` 4 pins (`dc72c7e`), the MEI, the statistical rules, and the original protocol in history.

**Separate tracks:** the Run 01 attempt 3 execution release (venue feasibility, GPT) does not depend on FD18. FD18 governs the execution model of the later pilot and evaluation.

## 4. Founder decision (to be completed by the founder)

| Field | Entry |
|---|---|
| Decision | ☐ Approve as proposed · ☐ Approve with $50 primary and 0.0005 BTC secondary · ☐ Defer pending Gemini review · ☐ Reject the top-of-book approach (specify) |
| Date (ET) | |
| Conditions changed | (none may relax a threshold) |
| Recorded by | |
