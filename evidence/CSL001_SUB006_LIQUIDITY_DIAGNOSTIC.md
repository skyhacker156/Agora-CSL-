# CSL-001 SUB-006: Windows preflight (PREFLIGHT-03) and offline liquidity diagnostic

**Operation:** SUBUTAI SUB-007. **Activation: NONE.** **No network request. No market data collected.** Formal feasibility: **UNVERIFIED**.
**Scope:** exploratory **capacity diagnostics** (level 3) computed offline from the sealed attempt 2 responses. **These are not acceptance thresholds and not feasibility outcomes.** No return or P&L was computed.

## 1. Identity and lineage

| Field | Value |
|---|---|
| Implementation | Codex `dc72c7ecb1ff3bd08e349cd3e66062a68b98f34c` (`report_version` 4; OA-02 v2) |
| Handoff | `3cfa9e9561b00602370bd3efc8d96e1e2e739416` (`execution/CSL001_FEASIBILITY_SUB006.md`) |
| **PREFLIGHT-03 (Windows)** | **27/27** synthetic tests passed; `report_version` 4 (founder-reported). The handoff runs a fail-stop `Get-FileHash` check against `301318e5…aa21` and `34ded241…871f`, so a completed preflight implies both LF source hashes matched (DERIVED from the handoff code) |
| Diagnostic script | `scripts/csl001_sub006_liquidity.py`, SHA-256 `e90a16337ebe0f84e393d3e77406da110bd5b79c00b01d8b4a5e7289ba0400b5` (computed by Claude from `dc72c7e`) |
| Source data | Run 01 attempt 2 sealed snapshot, seal `2428a2ac…346a` (externally verified, OFFLINE-REPLAY-01). Not modified |
| **Liquidity artifact SHA-256** | **`ae813817e829a8ace2519814ac5c99633bca74c8e3f4079f05496c69b303083a`**: computed independently by GPT from the uploaded artifact; exact match with the founder's terminal output |
| OA-02 | **Technical closure granted by GPT** (SUB-007 §III) |

## 2. Findings (as relayed)

| # | Finding |
|---|---|
| L1 | Prevailing displayed BTC quantity is concentrated near **0.001 BTC** on both sides |
| L2 | All-quote upper quantiles show a second concentration near **0.002 BTC** |
| L3 | Price-versus-size correlations are **near zero**: displayed **BTC quantity** is roughly constant, so displayed **USD** size moves with price |
| L4 | Both-side prevailing displayed coverage (λ = 10 s, 2,000 samples): **$25: 96.20%; $50: 96.05%; $75: 72.70%; $100, $250, $500: 0%** |
| L5 | Of 1,041,783 quote updates, **433** showed ≥ $500 on both sides. **No valid prevailing sample did** |
| L6 | At $50, **15 of 90 days** had coverage < 95%, and **5 of 90** had coverage < 80% |

**Interpretation boundaries (Gemini B3 and B4):**
- The data support **recurring base-asset quantity sizing** on Alpaca's displayed top of book (L1 to L3).
- The **mechanism is UNVERIFIED.** Market-maker convention, venue rules and feed construction remain hypotheses, and Codex is checking the documentation.
- **Displayed liquidity is not executable liquidity.** Coverage at $X means only that both displayed top-of-book sizes were ≥ $X at the sample time.

## 3. Classification

| Field | Value |
|---|---|
| CLAIM_BASIS | **COMPUTED** (founder-run diagnostic over sealed bytes), with the artifact hash independently matched by GPT. **DOCUMENTED** for Claude's record: Claude has not seen the artifact contents beyond the relayed findings |
| EVIDENCE_LIFECYCLE | **COMPUTED** (diagnostic). Not REPRODUCED by independent code |
| Population | 2,000 deterministic sample times in [2026-09-01, 2026-11-30), plus all in-window quote updates. **Not strategy signal times** (that is pilot P-3a) |

## 4. Consequences recorded (no decision)

- The v0.2 notional ($3,000) and the FD04 fallbacks ($1,000, $500) have **0% both-side displayed coverage** at prevailing samples. The original top-of-book fill model is **unsupported at every originally permitted notional** (level 3).
- **FD18 stays OPEN.** A $50 candidate is examined, not adopted, in `reviews/CSL-001_FD18_DECISION_CANDIDATE.md`.
- Feasibility thresholds, FD17 and the original protocol are unchanged.
