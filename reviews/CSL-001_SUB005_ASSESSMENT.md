# CSL-001 SUB-005 assessment (Claude): reconstruction admissibility and displayed size

**Activation: NONE.** **Formal feasibility: UNVERIFIED.** Inputs: the attempt 2 record (`evidence/CSL001_FEASIBILITY_RUN_1_ATTEMPT_2.md`) and OA-02 v1 candidate. Codex's SUB-005 findings had not been received when this was written.

## 1. Context: what has now been seen

Two failed attempts have exposed most level-1 observations: bar completeness, quote presence, coverage, spread, ordering and size. Several of these would clear their thresholds; one (size) would make the execution model unworkable. **The thresholds were frozen before any data, so this exposure cannot move them.** It does constrain what may be decided now: any new evidentiary rule adopted *after* seeing these values must be justified on grounds unrelated to them.

## 2. Offline reconstruction of a failed but sealed collection

**Question.** Can measurements recomputed offline from attempt 2's sealed raw responses be admitted as evidence?

| Use | Admissible? | Classification | Reason |
|---|---|---|---|
| **A. Independent recomputation check** of the probe's arithmetic (counts, coverage, spreads, sizes, unit handling) from the sealed bytes, by an agent other than the probe author | **Yes, recommended** | CLAIM_BASIS: COMPUTED (by the recomputing agent); EVIDENCE_LIFECYCLE: REPRODUCED (calculation reproduction only) | It tests whether the probe computes correctly, which is exactly what the $79 size question needs. It makes no feasibility claim |
| **B. Diagnostic level-1 evidence** that informs operational decisions (e.g. whether the OA-01 limits suffice, or the FD04/FD18 size question) | **Yes, labelled** | DERIVED-OFFLINE, INCONCLUSIVE for gating | Decisions about method may use it, provided they change no threshold |
| **C. Substitute for Run 1 of record** (gating PR outcomes) | **No** | — | (1) Rev 5 §3 and OA-01 §4 make a failed attempt UNVERIFIED and require a *completed* attempt. Admitting it now would be a new evidentiary rule chosen after the values are known, a forking-paths risk. (2) PR-6 requires Run 1 and Run 2 from the same implementation, ≥ 24 h apart, with the anchored `--revision-of` flow; a reconstruction cannot take part in that. (3) Precedent: it would invite reconstructing any failed run whose partial results look favourable |

**Conditions for uses A and B:**
- The original snapshot is never modified, resealed or relabelled. Verify it first against its anchored digest (`2428a2ac…346a`; verification still pending).
- The derived artifact is a separate file set, outside the original directory. It carries:
  - lineage: source seal digest, source implementation commit, the reconstruction code's commit and SHA-256, and the command used;
  - its own seal and anchored digest;
  - a statement that no network request was made.
- The reconstruction code is reviewed. Ideally the recomputing agent is not the probe's author (Codex).
- Results are stored as DERIVED-OFFLINE / INCONCLUSIVE and never entered as PR outcomes.

## 3. Displayed size: a material execution-model concern (level 3)

**Observation** (DOCUMENTED, attempt 2): median top-of-book of about $79 per side; 0% of sampled times cover $500 on both sides.

**Two possibilities, and only Codex's check (SUB-005 §III-B) can tell them apart:**

| If… | Consequence |
|---|---|
| **Artifact** (unit or calculation error) | Probe defect. Fix under an OA, preflight again, and recompute from sealed bytes (use A) to confirm. FD04 and FD18 are then reassessed on correct values |
| **Genuine** | The v0.2 §5 top-of-book fill model is **not executable at any allowed notional**. Every entry would be `INSUFFICIENT_SIZE`; adequacy (§10.1) and P-3a.3 would fail; and the FD04 fallbacks are already below what is displayed. **This would be a level-3 failure of the execution model as specified, not a level-1 data failure.** Level-1 feasibility can still be evaluated separately, because rev 5 deliberately made size a diagnostic (D-3) and kept it out of FD03 |

**If genuine, the options go to the founder (FD18). Claude does not choose here:**
1. **Notional below displayed size.** For example, a notional set from the observed distribution, decided on coverage only and before any return is computed. Risk: a tiny notional could fall below venue minimums, makes results economically trivial, and is selected after seeing data. It must be justified on capacity grounds alone.
2. **Depth-aware fill model.** It would need order-book depth. Alpaca serves only the latest book, so depth would have to be recorded prospectively. That is a level-3 redesign and would delay the experiment.
3. **Explicit capacity caveat.** Keep the model and report that fills are not executable at the stated size. This weakens any economic claim to "hypothetical at displayed prices" and conflicts with v0.2 §5.4 as written; it would need a protocol revision.
4. **Venue reconsideration (FD03).** Note that Option B (Coinbase bars) does not change Alpaca quote depth.

**Not affected:** the economic thresholds. The MEI, the statistical rules and every feasibility threshold stay unchanged.

**Evidence still needed:** Codex's unit verification against Alpaca documentation; a recomputation (use A) of size quantiles from sealed bytes; and the distribution of displayed size at actual signal times, which is pilot P-3a, not feasibility.

## 4. Recommendations

1. Adopt **OA-02** after Codex's implementation and GPT reconciliation, so fee provenance stops voiding market-data collection.
2. Permit offline reconstruction for **uses A and B only**. Never as Run 1 of record.
3. Hold the next attempt until the size question (artifact or genuine) is answered. Collecting another 1,000,000 quotes before knowing whether the size calculation is right gains nothing.
4. Record FD18 (execution-size model) as OPEN.
