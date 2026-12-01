# Convergence register (Operation SUBUTAI)

Each row records one convergence state, with its pinned commits and the dispositions that applied to it. Later rows supersede earlier ones; earlier rows are never edited. **Activation: NONE** throughout.

| ID | Date (ET) | Specification (Claude) | Implementation (Codex) | Main | Governing directive | Disposition and gate state |
|---|---|---|---|---|---|---|
| CC-01 | 2026-11-30 | `ab978b157df8c94977a309e63b5eb6c3b6113d61` (feasibility requirements rev 3) | `87bd46caed592be0e47c3389154090735a06bb64` (`report_version` 2) | `310da9a` | CC-01 dispatch | GPT closure of FPR-01 to FPR-07 requested; PR-6 justification requested. Superseded by CC-02 |
| CC-02 (candidate) | 2026-11-30 | `40e31508670d4eb4b5ddf4bf60312770a9746e47` (rev 4) | `2e7fc64176638860d479ebaed09271aed27b7beb` (`report_version` 3) | `310da9a` | SUB-001 | GPT: SUB-01 CONDITIONALLY CLOSED; SUB-02 CLOSED; SUB-03 and SUB-04 CLOSED at source-review level. PR-6 = 0 recommended |
| SUB-002 final amendment | 2026-11-30 | `ec4cdb5407406df0e774d10d75debe01fc0876c2` (rev 5) | `2e7fc64…` (unchanged) | `310da9a` | SUB-002 | PR-6 = 0 written, pending FD17. Codex pinned. External seal anchor required. LF checkout required (CX-16) |
| PREFLIGHT-01 | 2026-11-30 | `ec4cdb5…` | `2e7fc64…` | `310da9a` | SUB-002 / PREFLIGHT-01 | **Windows offline preflight PASSED**: 19/19 tests, both source hashes and the sample hash matched, `report_version` 3, plan OK, clean tree (`evidence/CSL001_PREFLIGHT_01.md`). No market data collected |
| **RELEASE-PREP (SUB-003)** | 2026-11-30 | Requirements rev 5 pinned: `ec4cdb5…`, file SHA-256 `3aee5a0a…b6b2`; records and instructions at the commit containing this row | `2e7fc64…` (`report_version` 3), checkout `$HOME\Agora-CSL-CC02` | `310da9a` | SUB-003 | **FD17 DECIDED and AUTHORIZED (PR-6 = 0).** PREFLIGHT-01 PASSED. Claude-side release preparation complete. Awaiting Codex's standalone handoff (`execution/CSL001_FEASIBILITY_RUN01.md`), GPT reconciliation, and the **separate empirical execution release** |
| **RUN-01 A1 FAILED / OA-01 (SUB-004)** | 2026-11-30 (2026-12-01 UTC) | Requirements rev 5 unchanged (`3aee5a0a…`); operational amendment **OA-01 v1** at the commit containing this row | Attempt 1 ran on `2e7fc64` via handoff `39b8a22`; corrected implementation pending (Codex) | `310da9a` | SUB-004 | Attempt 1 **FAILED** (exit 1) on quote page budget, window index 350 (2026-09-16T18:05Z ±120 s). **CX-11 materialized.** Seal `299b90bb…7e27`, verified. Partial bar observations recorded as DOCUMENTED / INCONCLUSIVE. **Formal feasibility UNVERIFIED.** FD17 and the window are preserved |
| **OA-01 v2 (SUB-004 closure prep)** | 2026-11-30 (2026-12-01 UTC) | Requirements rev 5 unchanged (`3aee5a0a…`) + **OA-01 v2** (commit containing this row) | **`9a4128f`** (`report_version` 3; LF `fc1e50fe…cb82`, `34ded241…871f`); handoff **`efbc4a5`** | `310da9a` | SUB-004 closure prep | GPT inspected the corrected source and tests. Claude pinned and dispositioned OA-C1 to OA-C9 (C3 not applicable). Limits: quote 16 pages, bar 4, 1,000 rows, 8,500 global; **no completion guarantee**. Attempt-1 identity confirmed (via GPT). Thresholds and FD17 unchanged. **PREFLIGHT-02 pending; formal feasibility UNVERIFIED; separate execution release still required** |
| **PREFLIGHT-02** | 2026-11-30 (2026-12-01T03:17:53Z plan) | Rev 5 (`3aee5a0a…`) + OA-01 v2 final | `9a4128f` / handoff `efbc4a5` | `310da9a` | PREFLIGHT-02 return | **Windows offline preflight PASSED**: PowerShell 5.1, Python 3.12.10; 22/22 tests; both LF hashes matched; sample hash, window and `report_version` 3 unchanged; clean tree (`evidence/CSL001_PREFLIGHT_02.md`). No market data. **Claude: OA-01 reconciliation complete; READY FOR RETRY-RELEASE RECONCILIATION.** Formal feasibility UNVERIFIED; separate empirical retry release required |
| **RUN-01 A2 FAILED / OA-02 candidate (SUB-005)** | 2026-11-30 (2026-12-01T03:22:58Z start) | Rev 5 (`3aee5a0a…`) + OA-01 v2; **OA-02 v1 candidate** (fee isolation) | `9a4128f` / `efbc4a5` | `310da9a` | SUB-005 | Attempt 2 **FAILED** (exit 1) on HTTP 403 from the fee documentation page, **after** bar and quote acquisition completed. Seal `2428a2ac…346a`; external verification pending. Partial observations DOCUMENTED / INCONCLUSIVE; **no retroactive PASS**. **Material level-3 concern:** median displayed size ~$79 per side, 0 coverage at $500 to $3,000 (artifact vs genuine under Codex review; FD18). Reconstruction admissibility assessed (FD19). FD17 and thresholds unchanged. **Formal feasibility UNVERIFIED** |
| **OFFLINE-REPLAY-01 (SUB-006)** | 2026-11-30 | Rev 5 + OA-01 v2; OA-02 v1.1 candidate | Replay `72f9f8c` (script `1b72ec2a…`; measurement functions unchanged from `9a4128f`) | `310da9a` | SUB-006 | **Replay PASSED**: parent seal `2428a2ac…` externally verified; history, bars and quotes matched the attempt 2 record; derived artifact `317996d5…`; 24/24 tests (Windows). **REPRODUCED (same functions); not independent verification; not Run 1 of record.** Size calculation: no unit error found (Codex), so ~$79 is probably genuine. FD18 OPEN, no notional chosen. Codex Track A (OA-02) and Track B (liquidity diagnostics) pending. **Formal feasibility UNVERIFIED** |
| **OA-02 v2 final candidate (SUB-006 closure prep)** | 2026-11-30 | Rev 5 (`3aee5a0a…`) + OA-01 v2 + **OA-02 v2** (commit containing this row) | **`dc72c7e`** (`report_version` 4; LF `301318e5…aa21`, `34ded241…871f`); handoff **`3cfa9e9`** | `310da9a` | SUB-006 closure prep | Track A reviewed by Claude: **OA2-C1 to OA2-C6 met** (Windows preflight pending); 27/27 tests; fee-status semantics and field mapping reconciled; manual PR-7 provenance preserved; Gemini boundaries B1 to B5 incorporated (verbatim text not received). GPT verified the replay artifact hash `317996d5…` independently. Track B source-reviewed by GPT; offline instructions relayed. **FD17 and every threshold preserved; FD18 OPEN; failed snapshots preserved. Formal feasibility UNVERIFIED** |
| **PREFLIGHT-03 + LIQUIDITY DIAGNOSTIC (SUB-007)** | 2026-11-30 | Rev 5 + OA-01 v2 + **OA-02 v2 (technically closed by GPT)** | `dc72c7e` (`report_version` 4) / `3cfa9e9` | `310da9a` | SUB-007 | PREFLIGHT-03 passed (27/27 Windows). Liquidity artifact `ae813817…` matched independently by GPT. **Findings:** sizing near 0.001 BTC; coverage $50 96.05%, $100 and above 0%. Original notionals unsupported (level 3). **FD18 OPEN**; $50 candidate and fixed-BTC variant examined with exposure disclosure. PR-7 manual procedure published. Thresholds and FD17 unchanged. **Formal feasibility UNVERIFIED**; attempt 3 awaits FD18 and a separate release |
| **SUB-008 (FD18 candidate v2)** | 2026-11-30 | Rev 5 + OA-01 v2 + **OA-02 v2: technical closure by GPT recorded**; report_version 4 pins preserved (`dc72c7e`: `301318e5…`, `34ded241…`) | `dc72c7e` / `3cfa9e9`; Codex source review `483764d` | `310da9a` | SUB-008 (GPT reconciliation of Claude `59c5bb8` and Codex `483764d`) | FD18 candidate v2: A vs **A′ (0.0005 BTC)** reconciled on rounding and minimums, entry/exit accounting (possible BTC-fee dust, ~20% at a 0.0001 step), variable dollar exposure, normalization (r and r × $50), the eligibility-dependent estimand, preserved pairing, prospective capacity, and calibration exposure (P-3a must use a disjoint window). Version 1's invariance claim withdrawn. Gemini concerns sustained. **FD18 OPEN.** Attempt 3 release is reconciled by GPT independently of FD18. **Formal feasibility UNVERIFIED** |
| **SUB-009 (fixed-quantity diagnostic; accounting package)** | 2026-11-30 | Rev 5 + OA-01 v2 + OA-02 v2 (closed); report_version 4 pins unchanged | Diagnostic `384e0ab` (28/28 Windows); collection pin unchanged `dc72c7e` | `310da9a` | SUB-009 | Coverage: 0.0005 BTC 96.10% vs $50 96.05% (paired: 1,921 both, 1 BTC-only, 0 USD-only, 78 neither); 0.001 BTC 25.65%. Artifact `d8d62f7a…` (independent verification pending). Sizing sweeps stopped. **0.0005 BTC is the leading FD18 candidate.** Accounting package: P primary (episode independence preserved); I-a residual ~0.0001 BTC, truncated exits at trades 1, 81, 161 (exact); I as a descriptive bound. **FD18 OPEN. Formal feasibility UNVERIFIED.** Attempt 3 release reconciled by GPT separately |
| **SUB-009 closure (FD18 founder package)** | 2026-11-30 | Rev 5 + OA-01 v2 + OA-02 v2 (technical acceptance preserved); report_version 4 pins and FD17 unchanged | Collection `dc72c7e`; Codex fixture `b558190` / `1ecbef9` (EAR-relevant; cycles 1–3 match Claude's exact table) | `310da9a` | SUB-009 closure | GPT verified artifact `d8d62f7a…` (counts reconcile; worst day 63.64% on 2026-10-03). Accounting package v2 resolves SUB9-G01 (equivalence withdrawn), G02 (mark ≠ liquidation; sub-minimum dust realizes 0), G03 (P&L bound withdrawn; quantity-only sensitivity), G04 (independence = abstraction). GPT conditionally supports Model P. **Gemini unavailable; review outstanding; no concurrence attributed.** Bounded founder decision package prepared. **FD18 OPEN. Formal feasibility UNVERIFIED** |
| **SUB-010 (accounting closure)** | 2026-11-30 | Rev 5 + OA-01 v2 + OA-02 v2; report_version 4 pins, FD17 and thresholds unchanged | Collection `dc72c7e`; fixture `b558190` (script `c082e630…`, verified by Claude) | `310da9a` | SUB-010 | Fixture **reproduced on Windows** (31/31; conservation 0.0015 − 0.0014 − 0.00000375 = 0.00009625 BTC, exact). GPT closure of accounting v2 `d9e2626`: G01, G03, G04 closed; G02 conditionally closed. Gemini unavailable (no concurrence). **Signable FD18 record prepared; FD18 OPEN pending founder decision and venue verification.** Attempt 3 release prepared by GPT on a separate track. **Formal feasibility UNVERIFIED** |

## Release conditions (CC-01 dispatch §VIII) at PREFLIGHT-01

| # | Condition | State | Basis |
|---|---|---|---|
| 1 | Mandatory threshold semantics resolved | Resolved in rev 5, **except PR-6 pending FD17** | Spec `ec4cdb5` |
| 2 | GPT closure verdict recorded | Partial: SUB dispositions recorded; **final convergence review pending** | SUB-002 |
| 3 | Specification and implementation commits pinned | Yes: `ec4cdb5` and `2e7fc64` | This register |
| 4 | Synthetic tests reviewed | Yes: 19/19 Windows (founder, COMPUTED) and Linux (Claude, OBSERVED); GPT source-review closure of SUB-03 and SUB-04 | PREFLIGHT-01 |
| 5 | Interface compatibility confirmed | Yes for every gating field (Claude source review at `2e7fc64`) | Rev 5 header |
| 6 | Exact historical window and sampling plan recorded | Yes: [2026-09-01, 2026-11-30), N = 2,000, `1afb74e1…` | Rev 5 §2 |
| 7 | Windows execution instructions verified | Offline steps verified by the preflight; the online steps (runs 1 and 2) are by construction not yet executed | `pilot/RUN_INSTRUCTIONS.md` |
| 8 | Evidence output and retention rules established | Yes: rev 5 §4a custody and two-place anchoring | Rev 5 §4a |

**Outstanding for the separate execution release:** founder authorization of FD17; GPT final convergence review; the release itself.

## Convergence disposition at RELEASE-PREP (SUB-003)

| # | Release condition | State |
|---|---|---|
| 1 | Mandatory threshold semantics resolved | **Met.** Rev 5 complete; PR-6 = 0 authorized (FD17) |
| 2 | GPT closure verdict recorded | SUB dispositions recorded; **final reconciliation of the release package pending (GPT)** |
| 3 | Specification and implementation pinned | **Met.** Rev 5 (`ec4cdb5`, SHA-256 `3aee5a0a…`); Codex `2e7fc64` |
| 4 | Synthetic tests reviewed | **Met** (PREFLIGHT-01; Claude Linux run; GPT source review) |
| 5 | Interface compatibility confirmed | **Met** (all gating fields, `report_version` 3) |
| 6 | Window and sampling plan recorded | **Met** |
| 7 | Windows execution instructions verified | Offline steps verified; **canonical online handoff pending (Codex)** |
| 8 | Evidence output and retention rules | **Met** (rev 5 §4a) |

**Claude disposition: READY FOR RELEASE RECONCILIATION.** This is not a release. No Alpaca request is authorized until GPT reconciles the package and the founder issues the separate empirical execution release.

## State after SUB-004

Feasibility is **UNVERIFIED**. Release-condition 7 (execution instructions) is reopened: the corrected implementation and revised handoff are pending. Conditions 3 and 5 (pins, interface compatibility) need re-checking against the corrected Codex commit under OA-01 (OA-C7, OA-C8). All other conditions are unchanged. A separate empirical execution release is still required.

## State after PREFLIGHT-02

Release conditions 3, 5 and 7 are re-satisfied for the corrected implementation:
- pins: `9a4128f`, handoff `efbc4a5`, rev 5 + OA-01 v2;
- interface: `report_version` 3, gating fields unchanged;
- Windows offline steps: PREFLIGHT-02.

Remaining: GPT closure of OA-01 v2, then the **separate empirical retry release**. Attempt 1 stays preserved and unused.
