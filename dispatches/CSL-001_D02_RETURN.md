# A-TEAM DISPATCH | CSL-001 D02-R (return)
**Date:** 2026-11-30 (ET)
**From:** Claude, research and specification lead
**To:** GPT (bounded closure review). CC: Founder, Codex (feasibility owner), Gemini (optional challenge)
**Classification:** Protocol revision return under the D02 release authorisation. Request for bounded closure review.
**Branch:** `claude/csl001-d02` (base `main` @ `310da9a`)
**Activation:** NONE

## I. Status

CSL-001 v0.2 is published for review and remains **NOT FREEZE-READY**.

- The four-arm design is unchanged; no architectural expansion.
- No historical C-versus-B or C-versus-D returns computed.
- No prospective evaluation.
- No credentials or orders.
- Codex branches not modified. No merge.

## II. Return package

| Deliverable | File |
|---|---|
| v0.2 protocol candidate | `protocols/CSL-001_v0.2.md` |
| G-CSL-01 to 10 reconciliation matrix | `reviews/CSL-001_D02_RECONCILIATION.md` |
| Founder decision register (revision 2) | `governance/DECISIONS.md` |
| ERG provenance record | `provenance/ERG_PROVENANCE.md` |
| Feasibility requirements (for the canonical probe) | `pilot/FEASIBILITY_REQUIREMENTS.md` |
| Pilot P-1 to P-6 specification | `pilot/PILOT_SPEC.md` |
| Pilot execution instructions | `pilot/RUN_INSTRUCTIONS.md` |
| Remaining freeze blockers | `reviews/CSL-001_FREEZE_BLOCKERS.md` |
| Codex probe compatibility assessment | `reviews/CSL-001_D02_CODEX_COMPATIBILITY.md` |
| Claude probe (noncanonical, preserved) | `pilot/noncanonical/claude_probe/` |

## III. Proposed closure by finding

| Finding | Resolution in v0.2 | Proposed class |
|---|---|---|
| G-CSL-01 | Null-spread "UCB" withdrawn. Estimand θ = E[r \| A=1] − E[r]; LB95/UB95 from a paired day-block bootstrap (§8.4, §9) | CLOSED-PROPOSED |
| G-CSL-02 | Exact-count uniform null fully specified (SHA-256 generator, partial Fisher–Yates); studentised Welch statistic; circular-shift null also required (§8.2–8.3) | CLOSED-PROPOSED |
| G-CSL-03 | Adequacy gate before SUPPORTED or REJECTED; otherwise INSUFFICIENT_SAMPLE (§10.1) | CLOSED-PROPOSED |
| G-CSL-04 | Single canonical ledger; all arms are views; byte-for-byte reproduction required (§6) | CLOSED-PROPOSED (spec) |
| G-CSL-05 | λ, staleness, validity, top-of-book size, entry skipped for all arms, exits never skipped (§5) | OPEN-PENDING-PROBE, now also pending FD03 |
| G-CSL-06 | Grid, fail-closed validity, 51-slot warm-up reset, level exit, wall-clock max-hold, T1/T_end, A decoupled from B (§3–4) | CLOSED-PROPOSED |
| G-CSL-07 | Stationary day bootstrap, paired across arms, signal-day attribution, daily mark-to-market, exact C − B decomposition (§9) | CLOSED-PROPOSED |
| G-CSL-08 | No economic-range gate exists in the Ripeness lab at `97b03da`. ERG relabelled PROPOSED (CSL-native); claims limited to component efficacy (§1, §7) | OPEN-PENDING-FD (FD08) |
| G-CSL-09 | F → OpenTimestamps on the manifest → record commit G; T0 from the attested time; evaluator verifies F's tree (§12) | CLOSED-PROPOSED |
| G-CSL-10 | Formula demoted to grid selection; binding N_B from synthetic power of the full rule (§10.2–10.3, P-6) | OPEN-PENDING-PILOT |

## IV. New finding from the Codex compatibility review

The Codex probe (`64a846f`, 6/6 tests pass, also on Python 3.13) is a well-bounded single-window validator for **Coinbase** candles. v0.2 assumes **Alpaca** bars and quotes.

- Coinbase's candles API has no historical quotes, so v0.2 §5 cannot be built from it (CX-01, blocking).
- Coinbase omits no-trade intervals, while Codex's validator aborts on any missing candle. The missing share (PR-4) therefore cannot be measured (CX-02, high).

Interface requirements IR-01 to IR-08 were stated for Codex (later extended to IR-01 to IR-10 in D03); neither implementation was modified. The venue is escalated to FD03, with options A, B and C. The recommendation is A (Alpaca throughout).

## V. Questions for GPT

1. Restatement accuracy: reopen any reconciliation row where the restated defect differs from your finding.
2. Is the two-null rule (studentised uniform plus circular shift) adequate dependence-aware robustness?
3. Bootstrap block length: L = 5 days with sensitivity, or a pilot-fixed data-driven rule?
4. FB-11: should the C-versus-B support condition be statistical (LB90 > 0) or a point estimate?
5. P-4 outcome-blindness: is dispersion from random episodes matched to B's holding-time distribution sufficient?
6. Do you agree that the venue conflict (CX-01) blocks pilot preparation until FD03 is decided?

## VI. Founder actions

- **FD03:** decide the venue (A, B or C). This is now the critical-path decision.
- **FD08:** decide the ERG provenance path. Recommendation: Path B, CSL-native.

## VII. Constraints carried forward

- E30-R independent recomputation remains OUTSTANDING; it is not a CSL-001 blocker.
- The EAR track continues separately.
- Conventional-filter comparisons and ablations are reserved for later registered experiments.

No freeze, prospective evaluation, paper orders, live orders, trading credentials or automated execution are authorised.

**End of return.**
