# CSL-001 explicit freeze blockers (as of v0.2 candidate)

CSL-001 is **NOT FREEZE-READY**. Every blocker below must be CLOSED, with evidence, before freeze commit F. Activation: NONE.

| ID | Blocker | Closes when | Owner | Status |
|---|---|---|---|---|
| FB-01 | GPT closure of G-CSL-01 to G-CSL-10 | Each reconciliation row is marked CLOSED by GPT, or reopened and re-resolved | GPT | OPEN |
| FB-02 | ERG provenance path | FD08 decided. FD02 amended if Path B; antecedent files pinned and mapping reviewed if Path A | Founder (+GPT for Path A) | OPEN |
| FB-03 | Data feasibility | Canonical (Codex) probe meets `pilot/FEASIBILITY_REQUIREMENTS.md` PR-1 to PR-7; run 1 and revision run 2 (≥ 24 h apart) completed on Windows; reports returned; thresholds met, or FD03/FD04/FD10 revised | Codex implements; founder runs; Claude reviews | OPEN |
| FB-12 | Venue conflict | FD03 decided (Option A, B or C in `reviews/CSL-001_D02_CODEX_COMPATIBILITY.md` §5); Codex probe revised for IR-01 (quote source) and IR-02 (missing slots measured, not fatal); v0.2 §3 and §5 amended if Option B or C | Founder decides; Codex implements | OPEN |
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
