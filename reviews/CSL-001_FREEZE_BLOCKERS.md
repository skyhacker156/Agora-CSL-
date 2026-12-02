# CSL-001 explicit freeze blockers (as of v0.2 candidate)

CSL-001 is **NOT FREEZE-READY**. Every blocker below must be CLOSED, with evidence, before freeze commit F. Activation: NONE.

| ID | Blocker | Closes when | Owner | Status |
|---|---|---|---|---|
| FB-01 | GPT closure of G-CSL-01 to G-CSL-10 | Each reconciliation row is marked CLOSED by GPT, or reopened and re-resolved | GPT | OPEN |
| FB-02 | ERG provenance (FD08 = Path A, PENDING CONFIRMATION) | Founder supplies E21/E22 source and configuration files with SHA-256; files committed read-only under `provenance/antecedents/`; Claude's mapping document written; GPT judges same-mechanism; v0.2 §7 updated to the adapted rule | Founder → Claude → GPT | OPEN (awaiting confirmation and files) |
| FB-03 | Data feasibility | Canonical (Codex) probe evaluated against `pilot/FEASIBILITY_REQUIREMENTS.md` revision 3 PR-1 to PR-8 (including PR-4b; PR-4a is now diagnostic D-1; diagnostics D-1 to D-4); all gating requirements PASS; run 1 and revision run 2 (≥ 24 h apart) completed on Windows; reports returned; thresholds met, or FD03/FD04/FD10 revised | Codex implements; founder runs; Claude reviews | OPEN |
| FB-12 | Venue (FD03 = A, conditional) | Codex probe retargeted to Alpaca per dispatch `CSL-001_D03_CODEX_RETARGET` (IR-01 to IR-10); revision 3 thresholds accepted by GPT and pinned **before** any collection; COP-001.1 §VII convergence gate met; probe passes all thresholds, or FD03 is reopened for Option B | Codex implements; GPT accepts thresholds; founder runs | OPEN. Progress: Codex `2e7fc64` pinned; requirements rev 5 (`ec4cdb5`); **PREFLIGHT-01 PASSED** (Windows, offline). FD17 AUTHORIZED (SUB-003). Remaining: Codex handoff, GPT reconciliation, separate execution release, runs 1 and 2, PASS on all gating requirements |
| FB-04 | Pilot implementation | `PILOT_SPEC.md` accepted by GPT; `run_pilot.py` written with the §5 tests passing on Linux and Windows | Claude, then GPT review | OPEN |
| FB-05 | Pilot results and N_B | P-1 to P-6 run and committed (commit Q); N_B ≤ n_feasible, or the founder records an FD05 decision | Founder runs; founder decides | OPEN |
| FB-06 | Founder decisions | FD01, FD03 to FD06 and FD09 to FD16 decided and recorded | Founder | OPEN |
| FB-07 | Evaluation implementation | Ledger, fill model, arms, randomisation, circular shift, bootstrap, metrics and evaluator written, with tests for: no look-ahead; ledger determinism and byte stability; D generator test vectors; circular-shift exhaustiveness; bootstrap pairing; the §9.6 decomposition identity; every evaluator refusal path; no trading endpoints or credential reads | Claude, then GPT/Gemini review | OPEN |
| FB-08 | Cross-implementation test vectors | Published vectors (seed, n, m → D_j indices; small ledger → t_W, p_U, p_CS, θ̂) reproduced by GPT's independent code | Claude publishes; GPT reproduces | OPEN |
| FB-09 | Parameters and seed | `params.yaml` complete with every constant cited to its source (pilot commit Q, fee provenance PR-7, FD records); seed generated offline; SHA-256 entered | Founder | OPEN |
| FB-10 | Freeze mechanics dry run | The §12 sequence (F → OTS → G → T0 computation → evaluator verification of F's tree) rehearsed on a throwaway branch with dummy content | Founder + Claude | OPEN |
| FB-11 | C-versus-B component of the support rule | Decide whether SUPPORTED needs LB90[Σ(C) − Σ(B)] > 0 (current v0.2) or only Σ(C) > Σ(B) as a point estimate. P-6 shows how much power the LB90 version costs under each μ_rej scenario. | Founder, after GPT review | OPEN |

## Explicitly not blockers

- **Independent E30-R recomputation.** It remains OUTSTANDING in the Ripeness record. CSL-001 neither depends on it nor changes it.
- **EAR first governed BTC/USD paper round trip.** That is a separate operational track, and CSL-001 freeze does not wait for it.
- **Conventional-filter comparisons and architectural ablations.** These are reserved for later registered experiments.
