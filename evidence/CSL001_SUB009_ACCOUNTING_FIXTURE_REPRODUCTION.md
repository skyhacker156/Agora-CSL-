# CSL-001 SUB-009 synthetic accounting fixture: Windows reproduction

**Operation:** SUBUTAI SUB-010. **Activation: NONE.** **Synthetic only. No market data, prices, returns or P&L.**
**Track:** FD18 / EAR-relevant research evidence. This is separate from venue feasibility.

| Field | Value |
|---|---|
| Implementation | Codex `b558190a452c24f5943b444f827c6af1475f8417` (handoff `1ecbef9`) |
| Fixture script SHA-256 | **`c082e630ee5af84ea2b2fba373351014f98314e63adf66416b4434870d028556`**: founder-reported, and **independently recomputed by Claude from the commit: match** (COMPUTED) |
| Tests | 31/31 synthetic tests on the founder's Windows machine |
| Assumptions (labelled in fixture output) | Entry fee 0.25% charged in BTC; fee reserved at entry and posted after exit; 0.0001 BTC lot increment and minimum sell; residual pooled across cycles; no BTC exit fee. **These are venue-rule assumptions, not verified venue facts** |

## Three-cycle inventory conservation

| Quantity | BTC |
|---|---|
| Gross acquired | 0.0015 |
| Sold | 0.0014 |
| Fees | 0.00000375 |
| Residual | 0.00009625 |
| Pending fees | 0 |
| Conservation check | 0.0015 − 0.0014 − 0.00000375 = **0.00009625** (exact) |

The per-cycle figures (sold 0.0004, then 0.0005, 0.0005; residual 0.00009875 → 0.00009750 → 0.00009625) match Claude's independently computed Model I table in `reviews/CSL-001_FD18_ACCOUNTING_DECISION_PACKAGE.md` §1.

## Classification

| Field | Value |
|---|---|
| CLAIM_BASIS | COMPUTED (founder-run; script identity verified by Claude). DOCUMENTED for Claude's record of the test count |
| EVIDENCE_LIFECYCLE | **REPRODUCED under synthetic assumptions**: Linux (Claude, 3/3 fixture tests) and Windows (founder, 31/31 suite) |
| Scope | It shows the arithmetic of in-kind fees × lot increment × repeated cycles under the stated assumptions. It does **not** show that Alpaca applies those rules (see the external dependencies in the FD18 decision record) |
