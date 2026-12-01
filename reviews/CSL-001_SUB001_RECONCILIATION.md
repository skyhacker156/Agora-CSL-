# CSL-001 | SUB-001 reconciliation (Claude items), CC-02 candidate

**Operation:** SUBUTAI SUB-001. **Baseline:** CC-01 (Claude `ab978b1`, Codex `87bd46c`). **Activation: NONE.** No market data collected.

## 1. Inputs and exposure

| Input | Status | CLAIM_BASIS |
|---|---|---|
| Claude `ab978b1` (CC-01 spec) | Preserved; this candidate builds on it | OBSERVED (remote matched before work) |
| Codex `87bd46c` (CC-01 implementation) | Unchanged | OBSERVED |
| Codex `38e9707` on `codex/csl001-cc01-audit` | **Newer than the SUB-001 pins.** Read-only. Used for two things: the PR-8 controlling-metric finding and the sample-list hash. Its proposed fields are required in the CC-02 Codex commit; the commit itself is not relied on as pinned | OBSERVED |
| Gemini CC-01 methodological challenge | **Full text not received by Claude.** No verbatim copy is stored yet. It will be saved under `reviews/` exactly as supplied when the founder provides it. Gemini had no repository access and did not inspect the pinned source files; no source exposure is attributed to Gemini here | DOCUMENTED (SUB-001 §II) |
| GPT and Gemini wording of SUB-01 and SUB-02 | Not received verbatim. The items are restated from the titles in SUB-001 §IV. A reviewer may reopen any row where the restatement differs from the original finding | — |

## 2. Items

| Item | Issue (restated) | Resolution | Where | Residual | Proposed closure |
|---|---|---|---|---|---|
| **SUB-01** revision tolerance and snapshot custody | Revision 3 relaxed PR-6 from an effective 0 to 3 changed days without justification or custody rules. The relaxation was mislabelled as a clarification | Classified as a **material relaxation**. Justification written: what PR-6 measures; why custody makes revisions non-contaminating; the per-bar rate implied by 3 of 90 (DERIVED); the number itself ASSUMED, with the alternatives left to GPT. Custody table added (canonical run 1, second copy, seal-hash commit within 24 h, failed runs retained). PR-6 now also requires matching `implementation_sha256` and `sample_closes_sha256` across runs | `pilot/FEASIBILITY_REQUIREMENTS.md` rev 4 §4 PR-6, §4a; DECISIONS FD12 | The early-revision residual (first hour after close) is not measured. It is a level-3 limit carried to FD12. Custody relies on founder operation until Codex SUB-04 (external anchoring) is accepted | CLOSED-PROPOSED (tolerance value pending GPT choice among 3 / 0 / non-gating) |
| **SUB-02** continuous quote coverage inference | Revision 3 inferred continuous quote coverage from bar presence (DERIVED) with no documented basis | **Withdrawn.** No continuous-coverage claim is made. Feasibility establishes sampled coverage only | Rev 4 §5 | Continuous coverage is unknown. Signal-time coverage is now measured directly in the pilot (P-3a) | CLOSED-PROPOSED |
| **Signal-time quote coverage** (pilot) | Feasibility samples 2,000 pre-set closes; signals may cluster in poor-quote periods | P-3a: entry and exit coverage at actual signal times; thresholds fixed now (≥ 0.95 entry and exit coverage, ≤ 0.20 unfillable, ≤ 25 bps median spread); diagnostic gap to PR-5; PASS/FAIL/UNVERIFIED semantics; **never split by ERG label** (outcome-adjacent) | `pilot/PILOT_SPEC.md` P-3a | Thresholds are ASSUMED. Displayed quotes are not fills | CLOSED-PROPOSED |
| **Signal-time vs execution-time causal boundaries** | The information set at the decision was not separated from the information set at the fill | v0.2 §5.0: signal time τ_t allows bars ≤ t only and decisions are final; execution time τ_t + λ allows quotes ≤ x, only to price or skip a fill under the frozen rules; nothing after x enters an entry fill. Bar-availability latency is stated as an ASSUMED level-3 limit. Snapshot timing is separated from live availability | `protocols/CSL-001_v0.2.md` §5.0 | Bar publication latency cannot be verified historically; covered by the λ sensitivity grid and deferred to EAR live testing | CLOSED-PROPOSED |
| **E21/E22 provenance restrictions** | No rules governed intake or use of antecedent material, or the exposure it creates | R1 to R8: code and configuration only; hashes and founder attestation; no modification of Ripeness; no outcome-based tuning; no equivalence claim before GPT review; no evidence transfer; exposure records; pinned before freeze | `provenance/ERG_PROVENANCE.md` §7 | Origin is DOCUMENTED by attestation only (private archives). Outcome-derived constants embedded in code can be flagged but not removed from what readers have seen | CLOSED-PROPOSED (FD08 still PENDING CONFIRMATION) |
| **PR-8 controlling metric** (Codex CC-01 audit) | PR-8 named a sum of categories but described distinct records; one row can count in several categories | Controlling metric is `bars.timestamp_defective_rows` (distinct rows); category counts are diagnostic. A missing field makes PR-8 UNVERIFIED | Rev 4 §4 PR-8, accounting | Depends on Codex including the field at CC-02 | CLOSED-PROPOSED |
| **Sample-list identity** | The FPR-01 schedule was given as a formula only | SHA-256 of the 2,000 closes as compact JSON recorded (`1afb74e1…76ed8`), computed independently by Claude and Codex, matching | Rev 4 §2 | None | CLOSED-PROPOSED |

## 3. Evidentiary levels (SUB-001 §III)

| Level | Addressed by | Status |
|---|---|---|
| 1. Data availability and structural integrity | Feasibility requirements rev 4 (PR-1 to PR-8) | Specified; not measured |
| 2. Statistical and experimental suitability | Pilot P-1, P-2, P-4, P-5, P-6 | Specified; not implemented |
| 3. Execution-model validity | Pilot P-3a; v0.2 §5.0; FD12 residual; EAR (live latency) | Specified in part; bar latency ASSUMED |
| 4. Incremental economic value | Frozen evaluation (v0.2 §8–11) | Not started; protocol not frozen |

## 4. Effect on earlier records

- `reviews/CSL-001_FPR_RECONCILIATION.md`, FPR-02: the DERIVED continuous-coverage part is superseded by SUB-02.
- FPR-05: the justification is now in rev 4 §4a, and the change is reclassified as material.
- CX-12 (censored first-quote count) is resolved if the CC-02 Codex commit includes `quotes.first_quote_delay_censored`.

## 5. SUB-002 final amendment (feasibility requirements revision 5)

**Pins:** Claude `40e3150` (input to this amendment), Codex `2e7fc64` (`report_version` 3). Remote verified unchanged before work (OBSERVED).
**GPT dispositions recorded:** SUB-01 CONDITIONALLY CLOSED; SUB-02 CLOSED; SUB-03 and SUB-04 CLOSED at source-review level.

| SUB-002 instruction | Applied |
|---|---|
| Apply the PR-6 threshold | `changed_day_count` = 0, with `compared_day_count` = 90. Any change is a FAIL, triggering investigation and a recorded FD03 reconsideration. **Pending founder authorization (FD17).** It is not treated as approved until the founder authorizes it on the common plane |
| Reference `report_version` 3 | Pinned with Codex `2e7fc64`. Every gating field confirmed present in the version 3 source |
| Correct the sample-hash field path | `window.sample_closes_sha256` (with `window.sample_algorithm = "even-grid-v1"`), equal to `1afb74e1…76ed8` |
| Require the externally anchored seal digest | Snapshot verification via `--verify-snapshot … --expected-seal-sha256`. Revision comparison: run 2 started with `--revision-of run-01 --expected-seal-sha256 <run 1 anchor>`. Anchor = stdout `seal_sha256`, recorded in two independent places before any use. A digest read from the snapshot itself is never accepted |
| Pin the accepted Codex implementation | `2e7fc64`, with expected LF `implementation_sha256` values computed from the commit |
| Preserve Gemini's distinctions and exposure limits | The four-level evidentiary scope (§0) is unchanged. Gemini's full text has still not been received by Claude. No source exposure is attributed to Gemini |

**New material finding (for Codex; Claude does not modify Codex code):**

| ID | Severity | Finding |
|---|---|---|
| CX-16 | Medium | The repository has no `.gitattributes`. Git for Windows commonly checks out with CRLF line endings, which changes `implementation_sha256` (`e6589db7…` and `ccd48e1f…` instead of the pinned LF `2d169101…` and `34ded241…`). Runs 1 and 2 on the same checkout would still compare consistently, but binding to the pinned commit would fail. **Revision 5 requires an LF checkout (`git -c core.autocrlf=false clone …`) and an offline-plan hash check.** Codex should reflect this in the final preflight commands. A `.gitattributes` file would be a change to Codex's implementation baseline, and therefore Codex's or the founder's call |
