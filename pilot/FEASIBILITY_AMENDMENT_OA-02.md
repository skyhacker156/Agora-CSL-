# CSL-001 feasibility operational amendment OA-02 (version 1.1, CANDIDATE)

**Operation:** SUBUTAI SUB-005. **Activation: NONE.** **Formal feasibility status: UNVERIFIED.**
**Amends:** requirements revision 5 (file SHA-256 `3aee5a0a…b6b2`, unchanged) as operationally amended by OA-01 v2. **Scope: fee-document acquisition only.**
**Cause:** Run 01 attempt 2 completed bar and quote acquisition, then failed on HTTP 403 from the Alpaca fee documentation page (`evidence/CSL001_FEASIBILITY_RUN_1_ATTEMPT_2.md`).
**Status:** candidate. Not in force. Version 1.1 (SUB-006) adds the reconciliation state in §5; the proposed text in §2 is unchanged from version 1.

## 1. Assessment

| Question | Assessment |
|---|---|
| Is the coupling defensible? | **No.** PR-7 (fee provenance) is a documentation check. Rev 5 already says PR-7 "cannot FAIL FD03" and allows manual confirmation. Letting a documentation fetch void a completed market-data collection makes PR-1 to PR-6 and PR-8 hostage to an unrelated host. That is a design defect, not a threshold matter |
| Does separating them weaken any test? | **No**, provided that (a) PR-7 stays UNVERIFIED until fee evidence exists, (b) the FD03 decision rule still needs PR-7 resolved (rev 5 §6, rule 3: any UNVERIFIED means no decision), and (c) a failure of the **market-data** stages still fails the run exactly as before |
| Is this purely operational? | **Yes.** No threshold, window, sample, λ, validity rule, PR-6 or FD17 change. Its motivation is an operational failure, not observed data values |

## 2. Proposed text

**OA-02-1. Two statuses.** A collection run reports two separate statuses:
- `status`: market-data collection — history, bars and quotes. Unchanged semantics: any integrity or transport failure in these stages fails the run.
- `fees.status` (new): `retrieved`, or `unavailable` with the HTTP status and error.

A fee retrieval failure sets `fees.status = "unavailable"`. It **does not** change `status`, and the run is still written, sealed and anchored normally.

**OA-02-2. PR-7 semantics (clarified, not relaxed).** PR-7 is PASS only when fee evidence exists **and** the Tier 1 taker value has been read and recorded. Otherwise it is **UNVERIFIED**. Rev 5 §6 rule 3 still applies: FD03 Option A cannot stand while PR-7 is UNVERIFIED.

**OA-02-3. Separate fee-provenance record.** PR-7 may be satisfied by a separately sealed fee-provenance record, independent of any market-data run:
- the founder retrieves the fee page in an ordinary browser session;
- saves the page bytes **outside** the repository;
- commits `evidence/CSL001_FEE_PROVENANCE_<n>.md` with the URL, retrieval UTC, the file's SHA-256, and the Tier 1 maker and taker values as displayed.

The page itself is not committed. A fee value other than 25 bps updates v0.2 §5.6 and c_rt (rev 5 PR-7), and never changes a feasibility threshold.

**OA-02-4. No circumvention.** The probe MUST NOT spoof a browser User-Agent, rotate hosts or proxies, or otherwise work around a refusal from `docs.alpaca.markets`. If the site refuses programmatic access, that refusal is recorded and OA-02-3 is used instead.

**OA-02-5. Unchanged.** Every gating threshold and diagnostic, the window, N = 2,000, `window.sample_closes_sha256`, λ, validity and tie rules, PASS/FAIL/UNVERIFIED semantics, OA-01 attempt rules and limits, and **FD17 (PR-6 = 0)**.

**OA-02-6. Attempts.** Attempts 1 and 2 stay failed and preserved. Run 1 of record is the first attempt that completes market-data collection under the implementation pinned by OA-02 (or, if Codex changes no market-data code, an implementation whose market-data source is unchanged and stated as such). Run 2 follows OA-01 §4: ≥ 24 h later, same implementation, anchored `--revision-of`.

## 3. Acceptance criteria for an implementation under OA-02

| ID | Criterion |
|---|---|
| OA2-C1 | A fee fetch failure (any HTTP status or network error) sets `fees.status = "unavailable"` with the error recorded. `status` stays `collected` when the market-data stages succeeded |
| OA2-C2 | Failures in history, bar or quote stages still fail the run, exactly as before |
| OA2-C3 | The report records `fees.status`. When retrieved, it records the URL, time, SHA-256 and raw bytes in the sealed snapshot |
| OA2-C4 | No User-Agent spoofing or other circumvention (OA-02-4) |
| OA2-C5 | Synthetic tests cover: fee 403 with complete market data gives `collected` and fees `unavailable`; quote failure still gives `failed`; seal and verification still pass |
| OA2-C6 | `report_version` bumped (the meaning of `status` narrows), or the change listed for Claude to re-map; LF hashes and commit pinned; Windows preflight repeated |

## 4. What OA-02 does not do

- It does not admit attempt 2's measurements as a run of record. See `reviews/CSL-001_SUB005_ASSESSMENT.md` §2.
- It does not address displayed size. That is a level-3 concern handled separately (assessment §3, FD18).

## 5. Reconciliation state (version 1.1, SUB-006)

| Item | State | Basis |
|---|---|---|
| Codex agreement with OA-02 design | **Aligned.** Codex's SUB-005 findings (`f1f0d9b`) propose the same separation: distinct market-data and fee statuses, PR-7 UNVERIFIED when the fee source is unavailable, historical failure status and seal preserved | SOURCE-REVIEWED by Codex; read by Claude |
| Root cause confirmed | At `9a4128f` the fee GET is the last network call in `collect()`. Its HTTP 403 was caught by the outer handler, which wrote `failure.json` and sealed the attempt before the transport summary and report write were reached | Codex source review; Claude read the `72f9f8c` diff |
| Programmatic access to the docs host | Refused (HTTP 403) from the founder's machine (attempt 2) **and** from Codex's environment for the hosted docs pages. This supports OA-02-3 (a manual fee-provenance record) as the expected PR-7 route, with OA-02-4 (no circumvention) in force | Founder-reported; Codex-reported |
| Replay refactor | `collect_market()` was extracted at `72f9f8c`. The live fee behaviour is unchanged and OA-02 is **not** applied there | Diff (Claude) |
| Codex Track A implementation | **Pending** (SUB-006 §II). Claude will check it against OA2-C1 to OA2-C6, with particular attention to OA2-C6: `report_version` bump or an explicit statement of the narrowed `status` meaning | — |
| GPT reconciliation | Pending | — |
| Gemini challenge (separating fee status from collection status) | Pending | — |

**Remaining to finalise OA-02 (version 2):**
- pin the Track A commit and its LF hashes;
- check OA2-C1 to OA2-C6;
- record GPT's reconciliation and any material Gemini finding;
- set the Windows preflight.
