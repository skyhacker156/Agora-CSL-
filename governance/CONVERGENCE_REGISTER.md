# Convergence register (Operation SUBUTAI)

Each row records one convergence state, with its pinned commits and the dispositions that applied to it. Later rows supersede earlier ones; earlier rows are never edited. **Activation: NONE** throughout.

| ID | Date (ET) | Specification (Claude) | Implementation (Codex) | Main | Governing directive | Disposition and gate state |
|---|---|---|---|---|---|---|
| CC-01 | 2026-11-30 | `ab978b157df8c94977a309e63b5eb6c3b6113d61` (feasibility requirements rev 3) | `87bd46caed592be0e47c3389154090735a06bb64` (`report_version` 2) | `310da9a` | CC-01 dispatch | GPT closure of FPR-01 to FPR-07 requested; PR-6 justification requested. Superseded by CC-02 |
| CC-02 (candidate) | 2026-11-30 | `40e31508670d4eb4b5ddf4bf60312770a9746e47` (rev 4) | `2e7fc64176638860d479ebaed09271aed27b7beb` (`report_version` 3) | `310da9a` | SUB-001 | GPT: SUB-01 CONDITIONALLY CLOSED; SUB-02 CLOSED; SUB-03 and SUB-04 CLOSED at source-review level. PR-6 = 0 recommended |
| SUB-002 final amendment | 2026-11-30 | `ec4cdb5407406df0e774d10d75debe01fc0876c2` (rev 5) | `2e7fc64…` (unchanged) | `310da9a` | SUB-002 | PR-6 = 0 written, pending FD17. Codex pinned. External seal anchor required. LF checkout required (CX-16) |
| PREFLIGHT-01 | 2026-11-30 | `ec4cdb5…` | `2e7fc64…` | `310da9a` | SUB-002 / PREFLIGHT-01 | **Windows offline preflight PASSED**: 19/19 tests, both source hashes and the sample hash matched, `report_version` 3, plan OK, clean tree (`evidence/CSL001_PREFLIGHT_01.md`). No market data collected |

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
