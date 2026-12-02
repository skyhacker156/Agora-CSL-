# CSL-001 SUB-014: methodological convergence (Gemini SUB-013-G and G2; GPT dispositions)

**Operation:** SUBUTAI SUB-014. **Activation: NONE.** **Formal feasibility: UNVERIFIED.**
**Unchanged:** OA-03 technical closure, FD17 (PR-6 = 0), every rev 5 threshold, OA-01 and OA-02, attempts 1–3, and FD18 OPEN.
**GPT:** the attempt 4 release stands. No new transport defect is established.

## 1. Gemini returns and exposure

| Item | Status |
|---|---|
| Returns | SUB-013-G and SUB-013-G2, received by GPT and the founder |
| **Verbatim text in the repository** | **Not yet. Claude has not received the original text.** It is to be committed verbatim under `reviews/gemini/` when supplied (see `reviews/gemini/README.md`). Claude does not paraphrase it here as if it were Gemini's words |
| Gemini exposure | **Dispatch text only.** Gemini did not independently inspect repository artifacts or raw network evidence |
| Verification attributed | **None.** Gemini's points are methodological challenges, not verification |

## 2. GPT dispositions, checked against existing coverage

| Point | GPT | Existing coverage (verified by Claude) | Action |
|---|---|---|---|
| Intra-run upstream revision risk (data may change while a run is in progress) | SUSTAINED | **Partial.** Rev 5 §4a records an early-revision residual (first hour after close) for the evaluation; PR-6 compares two runs ≥ 24 h apart. Neither detects a change **during** one run | Recorded as a limitation. D-6 (§3) shows quote differences between runs, not within one. Within-run drift stays an acknowledged residual |
| Operational survivorship (only completed runs become canonical) | SUSTAINED | **Partial.** OA-01 §4 and OA-03 §4: Run 1 of record is the **first** completed attempt (no choice among completed runs); all failed attempts are preserved and reported (attempts 1–3) | Recorded as a limitation. Canonical selection is mechanical (first completed), never discretionary. Failed attempts stay in the evidence trail |
| Identical query identity ≠ identical responses | SUSTAINED | Covered in principle: PR-6 exists precisely because repeat queries may differ. Bar days are compared by hash | No threshold change. D-6 extends the observation to quotes, without gating |
| PR-6 is bounded to observed canonical bar stability | SUSTAINED | **Correct:** PR-6 compares per-UTC-day **bar** hashes only (rev 5 §4) | Scope stated explicitly: PR-6 says nothing about quotes, within-run drift or post-run revisions beyond the second pull |
| Quote-level revisions are outside PR-6 | SUSTAINED | **Not covered.** No requirement compares quote windows between runs | **Proposed D-6** (§3), non-gating |
| Immutable first-complete snapshot preservation | SUSTAINED | **Covered:** rev 5 §4a custody (run 1 canonical; never replaced; two-place anchor); OA-01 §4 and OA-03 §4 | None. Reaffirmed |
| Strict timestamp monotonicity is inappropriate where equal timestamps occur | QUALIFIED | **Already consistent:** PR-8 gates `ordering_violations` (strict decreases only); equal timestamps are allowed and counted in D-5; FPR-04 fixes the tie rule (last in API order) | None |
| Zero temporal gaps cannot be required for irregular quote streams | QUALIFIED | **Already consistent:** no zero-gap requirement exists. PR-1 caps only the largest **sampled** gap (≤ 24 h); D-4 reports first-quote delay. Prevailing-quote staleness (≤ 60 s) is a validity rule, not a gap rule | None |
| Pagination continuity checks cannot prove upstream snapshot isolation | QUALIFIED | Accepted. Token and URL continuity (OA3-C4) ensures **retrieval** integrity, not that the provider served a consistent snapshot across pages or windows | Recorded as a limitation (intra-run residual above) |

## 3. Proposed diagnostic D-6: quote-window revision comparison (non-gating; PROPOSAL)

**Status:** proposal only. **Not a threshold. No change to PR-1 to PR-8 or FD17.** It runs **offline**, after **both** canonical collections exist (Run 1 and Run 2 of record), under a separate dispatch authorizing Codex (SUB-014 §IV).

| Element | Definition |
|---|---|
| Inputs | The two sealed canonical snapshots (Run 1 and Run 2 of record, same implementation `97b743f`), each verified against its anchored digest first |
| Population | The same 2,000 scheduled ±120 s quote windows (`window.sample_closes_sha256` identical in both runs) |
| Canonical quote row | (t as a nanosecond string, bp, bs, ap, as) using the source decimal strings, in API order, from complete pages only |
| Per-window comparison | (a) windows whose canonical row sequence is identical or different; (b) counts of rows added, removed or changed (matched on t plus position among equal-t rows); (c) whether the **prevailing valid quote at λ = 10 s** (rev 5 §5.2 rules) differs between runs; (d) for windows where it differs: change in validity status, spread (bps) and both-side size coverage at 0.0005 BTC and $50 |
| Aggregates | Share of windows changed; share with a changed prevailing quote; distribution of row-level changes; daily breakdown |
| Reporting | Descriptive, with CLAIM_BASIS COMPUTED. Never a PASS or FAIL. Never alters PR-2, PR-5 or PR-6 outcomes |
| Limits | Detects differences **between the two runs only**. It cannot detect within-run drift or provider-side consolidation before run 1. Equal-timestamp matching is positional and may overstate change if the provider reorders ties |
| Use | Informs the level-1 data-stability narrative and FD12 custody planning. A material difference would be raised to the founder as a finding, **not** used to re-select a canonical snapshot |

## 4. Accounting dust vs open strategy positions at evaluation boundaries

**Existing coverage (verified):**
- v0.2 §4.6: no entry at or after T1; positions open at T1 run to their own exit; T_end = T1 + 24 h bounds every exit.
- §9.5: all positions are closed by T_end, so daily P&L sums to realized P&L.
- Under **Model P** (FD18 recommendation), exit quantity equals entry quantity, so **no residual exists**.

**Clarification proposed for v0.3** (with FD18; definitional only):

| Term | Definition | Treatment at T_end |
|---|---|---|
| **Open strategy position** | An episode with a filled entry and no exit yet | **None can exist at T_end** (§4.6). If data ends before an exit, that is a `DATA_END` anomaly and makes the run VOID-flagged, not a held position |
| **Accounting dust** | Under the **Model I quantity sensitivity only**: a sub-minimum BTC residual left by in-kind fees and lot rounding (≤ about 0.0001 BTC at the archived step) | **Not a strategy position.** Not marked into any arm's P&L. Reported in BTC only, as part of the quantity-only sensitivity (accounting package §4 item 5; SUB9-G03). It has no independently sellable quantity under the assumed rules, which is not necessarily zero economic value (SUB9-G02) |
| **Arm A (benchmark)** | A single position from T0 + λ to T_end + λ | Closed at T_end + λ by definition (§2); no dust under Model P |

## 5. Summary

- **No amendment to thresholds or gating.**
- **One proposed non-gating diagnostic (D-6)**, offline, after both canonical runs, under a separate dispatch.
- **One definitional clarification (dust vs open position)** for v0.3, with FD18.
- **Limitations recorded:** within-run upstream drift; operational survivorship (mitigated by mechanical first-completed selection plus preserved failures); pagination continuity does not prove snapshot isolation; PR-6 is bounded to bar-day stability.
