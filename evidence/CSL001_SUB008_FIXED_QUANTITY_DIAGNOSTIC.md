# CSL-001 SUB-008: fixed-quantity displayed-coverage diagnostic

**Operation:** SUBUTAI SUB-009. **Activation: NONE.** **No network request. No market data collected.** Formal feasibility: **UNVERIFIED**.
**Scope:** an exploratory capacity diagnostic (level 3) over the sealed attempt 2 corpus. These are **not acceptance thresholds** and **not feasibility outcomes**. No return or P&L was computed. **Per SUB-009 §III, this is the last sizing sweep.**

## Identity

| Field | Value |
|---|---|
| Implementation | Codex `384e0ab590dc3f907f8e96e12e2180045b51eb21` (`codex/csl001-sub008-fixed-quantity`; branch head now `0d69a5c`) |
| Tests | 28/28 synthetic tests on Windows (founder-reported) |
| Diagnostic | Exit 0. History, bars and quotes reproduced from the sealed snapshot (seal `2428a2ac…346a`) |
| Artifact SHA-256 | `d8d62f7a7188044af26a7ffec1f2c5b155f2f88ec0516d2b6a3f2d859a6048c4`: founder-reported and **independently verified by GPT** (SUB-009 closure); aggregate and daily counts reconcile |
| Population | The same 2,000 scheduled points; λ = 10 s; the same validity rules |

## Results (both-side prevailing displayed coverage)

| Size | Covered | Share |
|---|---|---|
| 0.00025 BTC | 1,924 / 2,000 | 96.20% |
| **0.0005 BTC** | **1,922 / 2,000** | **96.10%** |
| 0.00075 BTC | 1,919 / 2,000 | 95.95% |
| 0.001 BTC | 513 / 2,000 | 25.65% |
| Fixed $50 | 1,921 / 2,000 | 96.05% |

**Paired comparison, 0.0005 BTC vs $50:** both qualify 1,921; BTC only 1; USD only 0; neither 78.

## Reading

- **0.0005 BTC and $50 have practically identical displayed coverage** on this corpus (they differ on 1 of 2,000 points).
- The sharp drop at 0.001 BTC (25.65%) fits the 0.001 BTC quoting concentration (L1): the displayed size often equals about 0.001 BTC, and the coverage test needs ≥ q on **both** sides.
- 0.00025 and 0.00075 BTC are **off the archived 0.0001 BTC step**. They are diagnostic reference points only.
- **No superiority of either candidate and no execution guarantee is established.** Displayed is not executable (Gemini B3). This is in-sample, on the calibration corpus (FD18 candidate v2, item 8).

## Classification

| Field | Value |
|---|---|
| CLAIM_BASIS | COMPUTED (founder-run). DOCUMENTED for Claude's record |
| EVIDENCE_LIFECYCLE | COMPUTED; artifact identity independently verified (GPT) |

## Daily detail for 0.0005 BTC (GPT-verified)

| Measure | Value |
|---|---|
| Days below 95% | 15 / 90 |
| Days below 80% | 5 / 90 |
| Worst day | **63.64%, 2026-10-03** |
| The one sample that qualifies at 0.0005 BTC but not at $50 | 2026-11-05 |

The daily pattern for 0.0005 BTC matches the $50 pattern (L6). Coverage is concentrated, not uniform: on its worst day about a third of sample points lacked displayed size on both sides.
