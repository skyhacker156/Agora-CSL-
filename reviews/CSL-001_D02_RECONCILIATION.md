# CSL-001 D02 | Finding reconciliation matrix

Responds to dispatch CSL-001/D02 (GPT hostile review). Protocol under review: `protocols/CSL-001_v0.2.md`. Activation: NONE.

**Basis of this matrix.** The defects below restate findings G-CSL-01 to G-CSL-10 from their one-line titles in D02, applied to the v0.1 texts (the repository v0.1 and the Claude D01 candidate document). GPT's full finding text was not attached. Where GPT's intended defect differs from the restatement, GPT should mark the row REOPENED and state the difference.

**Closure classes:**

| Class | Meaning |
|---|---|
| CLOSED-PROPOSED | Normative text revised; awaiting GPT closure review |
| OPEN-PENDING-PROBE | Text revised, but a parameter or the feasibility depends on probe results |
| OPEN-PENDING-PILOT | Method revised; a binding value comes from the pilot |
| OPEN-PENDING-FD | A founder decision is required |

## Summary

| Finding | Subject | Proposed class | Blocks freeze until |
|---|---|---|---|
| G-CSL-01 | Upper confidence bound | CLOSED-PROPOSED | GPT closure |
| G-CSL-02 | Random-filter null, dependence | CLOSED-PROPOSED | GPT closure; FD09 |
| G-CSL-03 | Sample adequacy | CLOSED-PROPOSED | GPT closure; FD11 |
| G-CSL-04 | Canonical opportunity ledger | CLOSED-PROPOSED (spec) | GPT closure; implementation and tests |
| G-CSL-05 | Quote timing, validity, size, unfillable | OPEN-PENDING-PROBE | Probe PR-2/PR-5; FD04, FD10 |
| G-CSL-06 | Grid, warm-up, exit, tail | CLOSED-PROPOSED | GPT closure |
| G-CSL-07 | Paired bootstrap and attribution | CLOSED-PROPOSED | GPT closure; FD14 |
| G-CSL-08 | ERG provenance and claim scope | OPEN-PENDING-FD | FD08 |
| G-CSL-09 | Manifest and timestamp circularity | CLOSED-PROPOSED | GPT closure; FD13 |
| G-CSL-10 | Sample-size approximation | OPEN-PENDING-PILOT | Pilot P-6; FD05 |

---

## G-CSL-01: Unsupported upper confidence-bound construction

**Original defect.** The D01 candidate (§5.2) defined UCB = Δ_D + (q95 − q50), with the quantiles taken from the random-filter null distribution. That spread describes the statistic's variability **under H0 with the ledger held fixed**. It is not the sampling variability of C's true advantage, so it has no coverage guarantee. The REJECTED rule (UCB < MEI) therefore rested on an invalid bound.

**Revised text.** §8.1 defines the estimand θ = E[r | A = 1] − E[r], with plug-in θ̂ = r̄_acc − r̄_all. This equals C's mean minus the exact expectation of a same-size uniform subset. §8.4 replaces the bound with LB95/UB95 from a paired stationary day-block bootstrap of θ̂ (§9), and explicitly withdraws the v0.1 construction. §11.2: REJECTED iff θ̂ ≤ 0 or UB95(θ) < MEI. SUPPORTED requires LB95(θ) > 0 as well as θ̂ ≥ MEI.

**Direct dependencies.** G-CSL-07 (bootstrap algorithm), G-CSL-03 (D ≥ 60 days, so the bootstrap has days to resample), G-CSL-09 (bootstrap seed commitment).

**Residual risk.** Percentile intervals from a stationary bootstrap are first-order accurate only, and can under-cover with about 60 to 180 days and heavy tails. Block length is a frozen choice (sensitivity L ∈ {2, 10}). The synthetic power study (P-6) reports the simulated coverage of LB95 at θ = 0 as a check.

**Proposed closure:** CLOSED-PROPOSED.

---

## G-CSL-02: Uniform random-filter null and dependence-aware robustness

**Original defect.**
1. D was described as a "uniform random draw" with no algorithm, seed derivation or statistic definition, so it could not be independently recomputed.
2. The raw mean or sum statistic gives a permutation test that is miscalibrated when accepted and rejected variances differ (Behrens–Fisher). ERG selects high-range bars, so this is expected.
3. Uniform permutation assumes exchangeable labels. ERG labels and returns share volatility-regime autocorrelation, which can make the test anti-conservative.
4. The repository v0.1 also mixed a causal Bernoulli control with an exact-count diagnostic, without fixing which one was primary.

**Revised text.**
- §2 D row: exact-count uniform subsets are primary, explicitly retrospective and non-causal.
- §8.2: H0_U stated as a conditional distribution over m-subsets. The seed is CSPRNG-generated and committed. A version-independent SHA-256 integer generator and a partial Fisher–Yates procedure are fully specified. The statistic is the studentised Welch t_W, and p_U uses the +1 convention with J = 9,999.
- §8.3: an exhaustive circular-shift null preserves label autocorrelation. Positive disposition requires both p_U ≤ 0.05 and p_CS ≤ 0.05.
- §1: the uniform control addresses trade frequency only, not conventional filters.

**Direct dependencies.** G-CSL-04 (the ledger defines the permutation population), G-CSL-09 (seed commitment and reveal), FD09.

**Residual risk.**
- The studentised permutation test is asymptotically, not exactly, valid under unequal variances.
- The circular shift has wrap-around artefacts and assumes rough stationarity across the window.
- Requiring two nulls lowers power; P-6 simulates the combined rule, so N_B absorbs this.
- No causal Bernoulli control is run. The founder may want it as a descriptive diagnostic (FD09; recommendation: no).

**Proposed closure:** CLOSED-PROPOSED.

---

## G-CSL-03: Minimum sample adequacy before positive disposition

**Original defect.** Under v0.1 the evaluator ran at N_B **or** the calendar cap, with no floor on accepted or rejected counts, days or fill availability. SUPPORTED could therefore be declared on a thin, unbalanced or heavily unfillable sample.

**Revised text.** §10.1 sets an adequacy gate required before SUPPORTED **or** REJECTED:
- n ≥ N_B; m ≥ 60; n − m ≥ 60;
- at least 30 distinct days with accepted trades; D ≥ 60 days; K ≥ 99 circular shifts;
- unfillable share ≤ 0.20; no void triggers; ledger reproduced independently.

Failure gives INSUFFICIENT_SAMPLE: the run is invalid for the hypothesis, consistent with the repository charter's "insufficient observations invalidate the run, not the hypothesis".

**Direct dependencies.** G-CSL-10 (N_B), G-CSL-05 (unfillable share), G-CSL-04 (ledger reproduction), FD11.

**Residual risk.** The 60, 30 and 0.20 floors are conventions, not derived values. The gate can make the 180-day cap end in INSUFFICIENT_SAMPLE, which wastes calendar time but cannot produce a false claim.

**Proposed closure:** CLOSED-PROPOSED.

---

## G-CSL-04: B's canonical opportunity ledger

**Original defect.** The arms were described as parallel simulations. There was no single per-opportunity record, no canonical serialisation, no status for opportunities that could not be filled, and no byte-level anchor for independent recomputation. That left room for arm-specific divergence.

**Revised text.** §6 defines a single ledger: one row per §4.3 opportunity, ordered by time, with the required columns. ERG inputs and decision are recorded before the fill, and entry and exit statuses are enumerated. Serialisation is canonical, all arms are views of the ledger (§6.3), and byte-for-byte reproduction is required before any disposition (§6.4). Unfillable rows stay in the ledger and are skipped by all arms (§5.4).

**Direct dependencies.** G-CSL-05 (statuses), G-CSL-06 (opportunity definition), G-CSL-02 (population for D).

**Residual risk.**
- Decimal quantisation and CSV details must be pinned in code and tested. Implementation is not yet written.
- Skipping unfillable rows conditions on fill availability. This is symmetric across arms, but if ERG correlates with availability the estimand is "among fillable opportunities". The unfillable rate is reported by ERG label.

**Proposed closure:** CLOSED-PROPOSED for the specification. Implementation and tests remain freeze blockers (FB-07).

---

## G-CSL-05: Quote timing, validity, available size and unavailable fills

**Original defect.** The D01 rule "first quote at or after the open of t+1" had several gaps:
- no decision latency;
- no staleness limit;
- no validity tests (locked, crossed, zero size, extreme spread);
- no size check against the order quantity;
- no rule when no usable quote exists;
- no exit-side handling.

**Revised text.** §5.1 to §5.5:
- λ = 10 s; prevailing quote at τ + λ, with ≤ 60 s staleness.
- Validity: bid > 0, ask > bid, positive sizes, spread ≤ 100 bps.
- Fixed q = notional / ask; top-of-book size test on both sides.
- Entry: fill or skip for all arms (`NO_VALID_QUOTE`, `INSUFFICIENT_SIZE`).
- Exit: never skipped. Size shortfall takes a π = 10 bps penalty. No quote gives `EXIT_DELAYED` (within 15 min), then `EXIT_FORCED_LATE`.
- §5.8: notional falls back to {1,000, 500} if coverage at $3,000 is below 80% (decided on coverage only).
- §5.9: no fill claim.

**Direct dependencies.** Probe PR-2 (quote history depth), PR-5 (coverage, delay, spread, size at λ ∈ {0, 10, 60} s), FD04, FD10.

**Residual risk.**
- No depth history, so the top-of-book test is optimistic for larger sizes.
- Queue position and IOC non-fill are not modelled.
- Alpaca's own venue may be thin. The Ripeness memorandum SL-RP-002-F01 reports depth failures "prevalent from $100" in E17, though for a different instrument set. That result is not independently reconstructed here, but it makes $3,000 BTC top-of-book coverage an open empirical question.
- If historical quotes are unavailable or sparse, this model cannot be used and the protocol needs a revision, not a fallback chosen silently.

**Proposed closure:** OPEN-PENDING-PROBE.

---

## G-CSL-06: Missing-grid, crossover warm-up, exit and tail semantics

**Original defect.**
- Warm-up after gaps was undefined.
- A crossover spanning a gap could count.
- Exit behaviour while SMAs were invalid was undefined.
- Max-hold was in bars, which is ambiguous when bars are missing.
- Duplicate and invalid bars had no rule.
- The tail and window end were loosely defined.
- Arm A's end was tied to the last B exit, so the benchmark depended on strategy behaviour.

**Revised text.**
- §3.2 to §3.7: grid definition; present/missing tests, with duplicates and inconsistent bars treated as missing (fail closed); zero-volume bars kept; no forward fill; canonical snapshot and revision rule; 10% void threshold.
- §4.1 to §4.8: exact sum comparison with equality excluded; 51 consecutive present slots for a crossover, so warm-up resets after any gap; level-based exit at valid slots; wall-clock 24-hour max-hold; hold through gaps with a flag.
- T1 defined by the N_B-th FILLED opportunity or the cap. T_end = T1 + 24 h. A runs T0 → T_end, independent of B.

**Direct dependencies.** G-CSL-04, G-CSL-09 (T0), probe PR-4 (missing-slot share, longest gap, eligible-slot counts).

**Residual risk.** Holding through a gap exposes the trade to unobserved moves, flagged as `GAP_EXPOSURE` and reported. The level exit differs from a strict cross exit only after gaps; this is by design and disclosed.

**Proposed closure:** CLOSED-PROPOSED.

---

## G-CSL-07: Paired bootstrap algorithms and attribution

**Original defect.** v0.1 named "stationary block bootstrap" without:
- the algorithm, block length rule or random stream;
- pairing across arms;
- how multi-day trades are attributed;
- how the calendar P&L series is marked to market;
- how C − B decomposes into avoided losses and missed gains.

**Revised text.**
- §9.1 to §9.2: Politis–Romano stationary bootstrap over UTC days, L = 5, R = 10,000, seeded with domain separation.
- §9.3: one day sequence per replicate, shared by all arms and statistics.
- §9.4: trades attributed to `signal_day`; invalid replicates counted and flagged above 1%.
- §9.5: daily MTM at the last present bar close; exact reconciliation to realised P&L.
- §9.6: exact decomposition of Total(C) − Total(B) into avoided losses and missed gains, also reported for D0.

**Direct dependencies.** G-CSL-01, G-CSL-09 (seed), FD14.

**Residual risk.** L = 5 is a judgement call, covered by sensitivity analysis. Marking at bar close rather than bid slightly flatters intraday drawdown. Resampling by signal day ignores cross-day dependence inside a trade (trades last at most 24 hours).

**Proposed closure:** CLOSED-PROPOSED.

---

## G-CSL-08: ERG provenance; claims limited to component efficacy

**Original defect.** The D01 candidate presented ERG as the Ripeness lab's retained "economic-range gate" without a pinned source.

**Verification performed (2026-11-30):**
- Searched The-Ripeness-Research-Laboratory at HEAD `97b03da01eb018e1640dc9c39cf2d3fbb3c5e19e`. No economic-range gate definition exists.
- The nearest antecedent is E22's "four-hour range-qualified C", cited only in `SL-RP-002-F01.md` (SHA-256 `fcf6ce48af140040090a580c337e420d53774179680047fd8d5a1dfaf9d49b41`). The E21/E22 code and configuration are not in the public repo.
- F01 reports that antecedent as weak: −$13.80 net, +$0.047 per matched decision against frequency-matched random, formally INSUFFICIENT_COVERAGE_OR_ACTIVITY.
- E22 was a cross-sectional, four-hour construct, not a single-asset 5-minute entry gate.

**Revised text.**
- §1: claim scope limited to component efficacy, with no claim against conventional filters.
- §7: ERG labelled **PROPOSED (CSL-native)**.
- `provenance/ERG_PROVENANCE.md`: full record with two paths (FD08).
  - **Path A:** obtain and pin the E21/E22 range-qualification source, then adapt it with a documented mapping.
  - **Path B, recommended:** declare ERG a new CSL-native component and drop "existing Sentinel mechanism" language.

**Direct dependencies.** FD08, FD02 (repository register: "Identify one existing Sentinel mechanism"). FD02's wording conflicts with Path B and needs amending if Path B is chosen.

**Residual risk.** Under Path B the "Sentinel" label is nominal, and a result says nothing about the Ripeness gate. Under Path A, adapting a cross-sectional four-hour qualifier to a single-asset 5-minute gate is itself a design choice that could be challenged as a new mechanism.

**Proposed closure:** OPEN-PENDING-FD (FD08).

---

## G-CSL-09: Manifest and timestamp circularity

**Original defect.** The D01 file list put `PREREG_TIMESTAMP.ots` and `MANIFEST.sha256` in the same frozen commit. A manifest cannot hash itself, a timestamp cannot be inside what it timestamps, and T0 was keyed to a timestamp whose source was undefined. The evaluator also had no stated rule for which tree (HEAD or the freeze commit) it verifies.

**Revised text.** §12:
- Pilot commit Q, then freeze commit F with a manifest that excludes itself and `freeze/records/`.
- M = SHA-256(manifest bytes), stamped with OpenTimestamps; a GitHub issue posting M and F serves as a second witness.
- Record commit G adds only `freeze/records/*`, checked by `git diff --name-only F G`.
- T0 = first 00:00 UTC ≥ attested time A + 24 h.
- The evaluator verifies against F's tree, the OTS proof, the seed commitment and the data manifest (commit H).

**Direct dependencies.** FD13 (timestamp method), FD06 (seed), FD07 (freeze approval).

**Residual risk.**
- OTS attestation takes hours, and verification needs a Bitcoin block header source.
- GitHub issue times are platform-trusted.
- Integrity still relies on the founder not running unreported freezes; mitigated by the public repo history.

**Proposed closure:** CLOSED-PROPOSED.

---

## G-CSL-10: Sample-size approximation and synthetic power checks

**Original defect.** The D01 closed-form N_B had several problems:
- it was presented as binding;
- it assumed independent trades, equal variance across labels and a normal approximation;
- its 1.25 inflation was arbitrary;
- it ignored the two-null rule and the adequacy gate;
- the illustrative N_B ≈ 267 could be mistaken for a plan.

**Revised text.**
- §10.2: the formula is labelled an approximation and lists its assumptions; it is used only to set the simulation grid.
- §10.3: N_B is the smallest grid n achieving ≥ 0.80 simulated power for the full §11.2 rule at θ = MEI, for every ρ ∈ {1.0, 1.5, 2.0}, with size at θ = 0 controlled.
- An explicit infeasibility outcome, and MEI may not be lowered to manufacture feasibility.
- `pilot/PILOT_SPEC.md` P-6 specifies an outcome-blind generator: random-episode returns matched to B's holding-time distribution (never B's realised trades), day-block resampling, a two-state Markov label process, and replication counts.

**Direct dependencies.** Pilot P-2 to P-5, FD05 (MEI), G-CSL-02 and G-CSL-03 (the decision rule being simulated).

**Residual risk.**
- The synthetic generator is a model. Random-episode returns may differ in dispersion from crossover-episode returns.
- The ρ grid bounds but does not measure heteroskedasticity.
- Monte Carlo error at 1,000 replicates per grid point is about ±1.3 points of power at 0.80.

**Proposed closure:** OPEN-PENDING-PILOT (method CLOSED-PROPOSED; value pending).
