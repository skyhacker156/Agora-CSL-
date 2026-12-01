# COP-001 | Claude status, evidence classification and exposure record

**Date:** 2026-11-30 (ET). **Branch:** `claude/csl001-d02`. **Activation: NONE.**
Evidence classes are per COP-001 §VI: OBSERVED, COMPUTED, DOCUMENTED, DERIVED, ASSUMED, UNVERIFIED.

## 1. Baseline check (OBSERVED, `git ls-remote`, 2026-12-01 02:2x UTC)

| Reference | COP-001 value | Remote now | Change |
|---|---|---|---|
| `main` | `310da9a` | `310da9a` | None |
| Claude D02 (`claude/csl001-d02`, PR #1 head) | `d74ecb6` | `9edc2ed` | **Moved.** Commit `9edc2ed` records FD03 and FD08, sets PR-1 to PR-8 thresholds, and adds the Codex retarget dispatch |
| Codex feasibility | `64a846f` | `64a846f` | None |
| Other branches | — | `claude/integration-verification` `8b681fa`, `codex/integration-verification` `0419a11` | Verification branches only |

PR #1 is still a draft, with 0 comments and 0 reviews.

## 2. Assignment status (COP-001 §V, Claude)

| Assignment | Status | Where |
|---|---|---|
| Maintain canonical specification candidate | Done for v0.2 | `protocols/CSL-001_v0.2.md` |
| Reconcile D02 with the Alpaca decision | Done | Protocol §3.1; `governance/DECISIONS.md` rev 3 |
| Reconcile with the Codex interface | Done | `reviews/CSL-001_D02_CODEX_COMPATIBILITY.md`; `dispatches/CSL-001_D03_CODEX_RETARGET.md` (IR-01 to IR-10) |
| Publish explicit feasibility acceptance criteria | Done; **awaiting GPT acceptance before any probe run** | `pilot/FEASIBILITY_REQUIREMENTS.md` §2–3 |
| Publish remaining freeze blockers | Done | `reviews/CSL-001_FREEZE_BLOCKERS.md` (FB-01 to FB-12) |
| No competing operational probe | Complied | Claude probe moved to `pilot/noncanonical/`; not run as a record |

## 3. Key claims by evidence class

| Claim | CLAIM_BASIS | Basis |
|---|---|---|
| Codex tests pass 6/6; plan-only mode makes no request | **OBSERVED** | Run by Claude, Python 3.13.18, detached worktree at `64a846f` |
| Claude noncanonical probe tests pass 11/11 | **OBSERVED** | Offline, Python 3.13.18; never run against live data |
| `data.alpaca.markets` is unreachable from Claude's sandbox | **OBSERVED** | Proxy HTTP 403, 2026-11-30 |
| The Ripeness lab has no economic-range gate definition at `97b03da` | **OBSERVED** | Repository search by Claude |
| E22 "range-qualified C": −$13.80 net, +$0.047 per matched decision, INSUFFICIENT_COVERAGE | **DOCUMENTED** | `SL-RP-002-F01.md` (itself ARBITER-reported, not reconstructed) |
| Alpaca crypto data comes from Alpaca's own exchange; zero-trade bars carry quote-derived prices; no keys needed | **DOCUMENTED** | Alpaca documentation and SDK docs |
| Alpaca Tier 1 taker fee is 25 bps | **DOCUMENTED** | Alpaca fee page (to be pinned by PR-7) |
| Coinbase omits no-tick intervals; ≤ 300 candles per request; no historical quote endpoint documented | **DOCUMENTED** | Coinbase Exchange candles reference |
| The Codex Coinbase probe cannot measure PR-4 or supply quotes | **DERIVED** | From its code (OBSERVED) and Coinbase docs (DOCUMENTED) |
| v0.2 estimand, nulls, bootstrap and adequacy rules are valid in principle | **DERIVED** | From cited statistical literature; awaiting GPT/Gemini challenge |
| Plain SMA 20/50 on 5-minute BTC is likely net-negative at 25 bps per side | **ASSUMED** | Cost-reasoning prior; deliberately not computed (outcome exposure) |
| Feasibility thresholds (e.g. quote-derived ≤ 50%, median spread ≤ 25 bps) | **ASSUMED** | Judgement calls fixed in advance; open to GPT and founder adjustment before the first run |
| MEI = 10 bps; μ_rej scenarios in P-6 | **ASSUMED** | Proposals; FD05 and FB-11 open |
| Alpaca meets PR-1 to PR-8 | **UNVERIFIED** | No probe run yet |
| ERG adds value | **UNVERIFIED** | No ERG outcome computed on any data |

## 4. Reviewer exposure record (Claude)

| Exposed to | Not exposed to |
|---|---|
| F01 summary figures for E12, E13, E17 and E22; E30-R protocol, preflight and kill threshold text; E13 summary JSON | Any ERG-conditioned or SMA 20/50 return on any BTC/USD 5-minute data |
| Codex probe source and tests (`64a846f`) | Any Alpaca bar or quote data (none fetched) |
| Earlier Sentinel corpus audit results (four-factor nulls, Track A/B), from prior sessions | E21/E22 source code and configuration (not yet supplied) |

Claude wrote the v0.2 specification and the noncanonical probe. It must not be the sole reviewer of either (FD16; FB-07).

## 5. Items for the founder and GPT

1. **FD08 status needs confirming.** COP-001 §IV lists only FD03 as decided and says other decisions remain open. Claude recorded FD08 = Path A in `9edc2ed`, based on the founder's explicit selection in chat (2026-11-30), not on silence. **Founder: confirm or revert.** Until then, treat FD08 as *recorded, pending COP confirmation*.
2. **Two label vocabularies.** COP-001 §VI (OBSERVED … UNVERIFIED) and `evidence/README.md` (PROPOSED, ASSUMED, SOURCE-REVIEWED, COMPUTED, REPRODUCED, INDEPENDENTLY VERIFIED, INVALID, INCONCLUSIVE) differ. Claude uses the COP-001 classes for claims and the README labels for run records. The founder should decide whether to unify them.
3. **Thresholds before data.** GPT should accept or amend `pilot/FEASIBILITY_REQUIREMENTS.md` §2 in its D02 closure, before Codex's Alpaca probe is run.
4. **E21/E22 files.** These are needed from the founder for FD08 Path A (FB-02).

---

## 6. COP-001.1 update (2026-11-30 ET)

**Baseline acknowledgement** (OBSERVED, `git ls-remote` before work):

| Reference | COP-001.1 value | Remote before this commit | Note |
|---|---|---|---|
| `main` | `310da9a` | `310da9a` | Unchanged |
| Claude D02 | `428025b` | `428025b` | Unchanged; this commit advances it |
| Codex Coinbase | `64a846f` | Ancestor of `fa9d46d` | Preserved at its original path |
| **Codex Alpaca** | (not listed) | **`fa9d46d`**, then **`87bd46c`** (pushed during drafting) | **Newer than COP-001.1.** Both acknowledged, read and tested read-only (OBSERVED). Revision 3 is mapped to `87bd46c` (`report_version` 2) |

**Assignments (COP-001.1 §VI, Claude):**

| Assignment | Done in |
|---|---|
| Bounded feasibility amendments | `pilot/FEASIBILITY_REQUIREMENTS.md` revision 3: every gating threshold mapped to an `fa9d46d` report field; PASS/FAIL/UNVERIFIED defined |
| FPR-01 to FPR-07 reconciliation matrix | `reviews/CSL-001_FPR_RECONCILIATION.md` (plus Codex interface notes CX-09 to CX-14) |
| Stale PR and IR references updated to the full inventory (PR-1 to PR-8, D-1 to D-4; IR-01 to IR-10) | Blockers, run instructions, D02 return, compatibility, D03 dispatch, noncanonical README |
| Decision-register header statuses corrected | `governance/DECISIONS.md` revision 4 |
| FD08 recorded as pending confirmation | `governance/DECISIONS.md`, `reviews/CSL-001_FREEZE_BLOCKERS.md` FB-02 |
| Two evidence fields defined (§IV) | `evidence/README.md` |

**Item resolved:** §5 item 2 (the two label vocabularies) is settled by COP-001.1 §IV. Both fields are kept and defined.

**EVIDENCE_LIFECYCLE of the main artifacts:**

| Artifact | EVIDENCE_LIFECYCLE |
|---|---|
| ERG definition | PROPOSED |
| v0.2 protocol | PROPOSED |
| Feasibility requirements revision 3 | PROPOSED (awaiting GPT acceptance) |
| Codex `87bd46c` probe | SOURCE-REVIEWED (Claude, read-only; synthetic tests only) |
