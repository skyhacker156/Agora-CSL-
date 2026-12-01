# ERG provenance record

Component: Economic Range Gate (ERG), CSL-001 v0.2 §7. Record date: 2026-11-30 (ET). Activation: NONE.

## 1. Status

**Evidence label: PROPOSED.** ERG is a CSL-native construct, written by Claude in the D01 candidate on 2026-11-30. It is **not** a pinned, pre-existing Sentinel mechanism. No CSL-001 claim may describe it as one unless FD08 Path A is completed.

## 2. Definition (as proposed in v0.2)

```
range_t   = max(high, slots t−11..t) − min(low, slots t−11..t)
accept_t  ⇔ range_t ≥ k · c_rt · close_t
c_rt      = 2 × fee_taker + 2 × median half-spread (pilot, at λ)
k         = 1.0 (subject to the outcome-blind acceptance-rate gate)
```

- Evaluated once, at the SMA 20/50 cross-up slot t.
- Causal inputs: OHLC of slots t−11 … t only, plus frozen constants.
- Not re-evaluated later in the episode.

**Economic reading:** take a crossover only when the market's last hour has moved at least as much as the round trip costs.

## 3. Antecedent search

| Source | Location / pin | Finding |
|---|---|---|
| Ripeness lab repository | `skyhacker156/The-Ripeness-Research-Laboratory` @ `97b03da01eb018e1640dc9c39cf2d3fbb3c5e19e` (100 tracked files) | No file defines an "economic-range gate". A grep for economic-range, range gate and range-qualified found no definition. |
| SL-RP-002-F01 feasibility memo | `SL-RP-002-F01.md`, SHA-256 `fcf6ce48af140040090a580c337e420d53774179680047fd8d5a1dfaf9d49b41` | Cites E22 "four-hour range-qualified C": 497/504 matched, 43 active, −$13.80 net, +$0.047 per matched decision versus frequency-matched random participation, formally INSUFFICIENT_COVERAGE_OR_ACTIVITY. The memo calls its own figures ARBITER-reported, not independently reconstructed. |
| SL-RP-AUDIT-002 closure dispatch (conversation, 2026-11-29) | Not in any repository | GPT accepted "retention of the economic-range gate as a descriptive conditioning baseline, not validated predictive intelligence". No definition is attached. |
| E21/E22 code and configuration | Not public; held in founder's local archives | Not reviewed by Claude. |
| E12/E13 economic feasibility | `E13_PROTOCOL.md`, `E13_DISCOVERY_SUMMARY.json` @ 97b03da | Cost-boundary diagnostics (fees 25/10/0 bps, inherited costs ≥ 50 bps). These are related in spirit (cost coverage), but they define a feasibility boundary, not an entry gate. |

**Conclusion.** The Ripeness antecedent is (a) not pinned, (b) cross-sectional and four-hour, not single-asset and 5-minute, and (c) weak where reported. ERG shares an idea with it (qualify on range relative to cost) but is not the same mechanism.

## 4. Paths for FD08

**Founder decision (2026-11-30): Path A.** ERG remains PROPOSED until steps 1–3 below are complete and GPT has judged the adapted rule. Step 1 (founder supplies files) is the current blocker. Until then, §2 is a placeholder definition and may change to match the antecedent.

**Path A: pin and adapt the antecedent.**
1. Founder supplies the E21/E22 source and configuration files with SHA-256 hashes, committed read-only under `provenance/antecedents/`, without modifying Ripeness evidence.
2. Claude writes a mapping document: each E22 rule and its CSL-001 equivalent, with every adaptation (horizon, universe, threshold) named as a design choice.
3. GPT reviews whether the adapted rule is still the same mechanism.

Cost: one more review cycle. Risk: the adaptation may itself be judged a new mechanism.

**Path B: declare CSL-native (not selected; fallback if GPT judges the Path A adaptation a new mechanism).**
1. Keep ERG as defined in §2, labelled PROPOSED, CSL-native.
2. Amend FD02 from "Identify one existing Sentinel mechanism" to "Specify one Sentinel-proposed component with causal inputs pinned".
3. Every result statement names "ERG (CSL-native)", never "the Ripeness economic-range gate".

Cost: the "Sentinel" label is nominal. Benefit: no adaptation ambiguity, and the experiment can proceed on the probe timeline.

## 5. Claim limits (both paths)

- Component efficacy only: ERG against uniform same-count random selection.
- Not superiority over conventional filters. ERG is close to a volatility filter, and an ATR or volatility-percentile comparison belongs in a separately registered CSL-002.
- Not evidence for or against the Ripeness E22 result, the Sentinel architecture, or any other component.
- Evidence does not transfer between Agora, Ripeness, SITF and EAR automatically (README).

## 6. Exposure declaration

- Claude saw F01's summary figures for E22 before proposing ERG.
- No ERG outcome on any BTC/USD 5-minute data has been computed by anyone as far as Claude knows.
- The pilot computes ERG acceptance rates only (P-5), never ERG-conditioned returns.

## 7. E21/E22 provenance restrictions (SUB-001)

These apply to any antecedent material supplied for FD08 Path A. FD08 is still PENDING CONFIRMATION, and the restrictions apply whichever way it is decided.

| # | Restriction |
|---|---|
| R1 | **Intake.** Only source code and configuration files are accepted. Market data, outcome records, result files, seals and evidence ZIPs from E21/E22 are **not** committed to Agora-CSL- and **not** read by Claude for this purpose. Code and configuration may embed outcome-derived constants (for example, a threshold chosen after E22). Any such constant is flagged in the mapping and treated as exposure. |
| R2 | **Identity.** Each file is committed read-only under `provenance/antecedents/`, with its SHA-256, original filename, the archive or commit it came from, and the founder's attestation of origin. CLAIM_BASIS: DOCUMENTED (founder attestation). It is not independently authenticated, because the archives are private. |
| R3 | **No modification.** Ripeness evidence, archives and repository bytes are never edited. Agora holds copies only. |
| R4 | **No outcome-based tuning.** The CSL-001 adaptation may change horizon, universe and cost inputs only as named, recorded design choices. It must not use E21/E22 outcomes (net results, matched-decision deltas, coverage results) to choose any CSL-001 parameter, threshold or window. Where an E22 parameter was itself chosen after E22 outcomes were seen, the mapping must say so. |
| R5 | **No equivalence claim before review.** Until GPT has judged the adapted rule the same mechanism (FB-02), CSL-001 text says "ERG (adapted from the E21/E22 range-qualification rule, equivalence not established)". If GPT judges it a new mechanism, the label reverts to CSL-native (Path B fallback). |
| R6 | **No evidence transfer.** E21/E22 results are not evidence for or against ERG in CSL-001, in either direction. The E22 antecedent figures stay DOCUMENTED (F01), not reproduced. |
| R7 | **Exposure records.** Claude's exposure record is updated to list every antecedent file read. Any reviewer who reads E21/E22 outcomes records that exposure before reviewing CSL-001 results. |
| R8 | **Timing.** The antecedent mapping and any resulting change to v0.2 §7 must be pinned before freeze (FB-02). Neither may change after prospective evaluation begins. |
