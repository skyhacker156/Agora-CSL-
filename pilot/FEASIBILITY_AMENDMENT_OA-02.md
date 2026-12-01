# CSL-001 feasibility operational amendment OA-02 (version 2): TECHNICALLY CLOSED

**Operation:** SUBUTAI SUB-005. **Activation: NONE.** **Formal feasibility status: UNVERIFIED.**
**Amends:** requirements revision 5 (file SHA-256 `3aee5a0a…b6b2`, unchanged) as operationally amended by OA-01 v2. **Scope: fee-document acquisition only.**
**Cause:** Run 01 attempt 2 completed bar and quote acquisition, then failed on HTTP 403 from the Alpaca fee documentation page (`evidence/CSL001_FEASIBILITY_RUN_1_ATTEMPT_2.md`).
**Status:** **technical closure granted by GPT (SUB-007).** Windows preflight PREFLIGHT-03 passed (27/27 tests, `report_version` 4, fail-stop source-hash check completed; `evidence/CSL001_SUB006_LIQUIDITY_DIAGNOSTIC.md`). In force for the next attempt once a separate execution release is issued. PR-7 manual route: `pilot/PR7_FEE_PROVENANCE_PROCEDURE.md`. The proposed text in §2 is unchanged from version 1. Version 2 adds the pinned implementation (§0), the field mapping (§0a), criterion dispositions (§3a) and methodological boundaries (§6).

## 0. Pinned implementation (Track A)

| Item | Value |
|---|---|
| Implementation commit | **`dc72c7ecb1ff3bd08e349cd3e66062a68b98f34c`** (`codex/csl001-sub006`) |
| Execution handoff | `3cfa9e9561b00602370bd3efc8d96e1e2e739416`: `execution/CSL001_FEASIBILITY_SUB006.md` (adds no implementation change) |
| `report_version` | **4** (bumped: the meaning of `status` narrows and the `fees` block is restructured) |
| LF `implementation_sha256`: `csl001_alpaca_probe.py` | **`301318e510b4ff6ca35f5da7460f0797f6866994a3a1ebbd2651186f6896aa21`** |
| LF `implementation_sha256`: `csl001_data_probe.py` | **`34ded241a51560091a0402f33b10c58b51599897b78b3aced376b1290359871f`** (unchanged) |
| Other files at this commit (not in `implementation_sha256`) | `csl001_sub005_replay.py` `8e185975…34e5`, which differs from the `1b72ec2a…` used for OFFLINE-REPLAY-01, so that replay's lineage stays tied to `72f9f8c`; `csl001_sub006_liquidity.py` `e90a1633…00b5` (Track B diagnostic, not part of collection) |
| Checks by Claude | Hashes computed from the commit; **27/27** tests pass (Linux, Python 3.13.18); the offline plan reproduces `report_version` 4, `status` `planned`, `window.sample_closes_sha256` `1afb74e1…76ed8`, and the hashes above (OBSERVED / COMPUTED) |
| Source change from `9a4128f` (collection path) | `RetrievalError` (a `ValueError` subclass carrying the HTTP status) replaces bare transport errors; `collect()` wraps **only** the fee GET; `collect_market()` is unchanged in what it measures; `REPORT_VERSION` 3 → 4. No measurement function changed (diff by Claude) |
| Windows | CX-16 applies (no `.gitattributes`): the LF hashes must be reproduced. A Windows preflight for `dc72c7e` is required before any release |

## 0a. Report field mapping under OA-02 (changes only)

| Field | Meaning in `report_version` 4 | Used by |
|---|---|---|
| `status` | `collected` = **market-data collection** (history, bars, quotes) completed; `failed` = a market-data, integrity or transport failure. **It no longer reflects fee retrieval** | Rev 5 §3 run validity |
| `fees.status` | `retrieved` or `unavailable` | PR-7 |
| `fees.http_status`, `fees.error` | Fee GET outcome; the response bytes are retained as a sealed `response-NNNNN.bin`, even on a 403 | PR-7 provenance |
| `fees.source_url`; plus `fees.retrieved_utc`, `fees.sha256` and `fees.tier_1_confirmation = "manual_required"` when retrieved | Retrieval record | PR-7 |
| `fees.pr_7` | Always `"UNVERIFIED"`. The probe never asserts PR-7 | PR-7 |

Every other rev 5 gating and diagnostic field (PR-1 to PR-6, PR-8, D-1 to D-5) is unchanged in path and meaning at `dc72c7e` (diff by Claude). OFFLINE-REPLAY-01's match flags confirm the measurement outputs are reproducible.

**PR-7 under OA-02 (manual provenance preserved):** PASS requires **both**:
- fee evidence: either `fees.status = "retrieved"` with retained bytes, or a separate fee-provenance record under OA-02-3 (founder browser capture, saved outside the repo, SHA-256, URL, UTC, committed record);
- the Tier 1 taker value **read and recorded by a person** in the review.

Otherwise PR-7 is UNVERIFIED, and rev 5 §6 rule 3 blocks the FD03 decision. PR-7 can never FAIL FD03 (rev 5).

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

## 3a. Criterion dispositions (version 2)

| ID | Disposition | Basis |
|---|---|---|
| OA2-C1 Fee failure leaves the collection intact | **Met.** `RetrievalError` (HTTP error, network, oversize, budget) on the fee GET gives `fees.status = "unavailable"` with `http_status` and `error`; `status` stays `collected` | Source diff; test (fee 403) |
| OA2-C2 Market-data failures still fail | **Met.** Market-stage errors are raised inside `collect_market()`, outside the fee `try`, and propagate to `failed` | Source diff; test (quote 503) |
| OA2-C3 Fee recording and retention | **Met.** Status, URL and HTTP status always; time and SHA-256 when retrieved; response bytes written and sealed before any error is raised | Source; test checks sealed snapshot via `verify_snapshot` |
| OA2-C4 No circumvention | **Met.** `Request(url, method="GET")` with no custom headers; no User-Agent spoofing, alternate host or proxy | Source (Claude) |
| OA2-C5 Synthetic tests | **Met.** `test_fee_isolation_retains_evidence_and_market_failure_still_fails` covers (fee 403 → collected, unavailable), (fee 200 → collected, retrieved), (quote 503 → failed), each with seal verification. 27/27 pass | Claude Linux run |
| OA2-C6 Version and identity | **Met.** `report_version` 4; `status` meaning documented in §0a; commit and LF hashes pinned in §0; **Windows preflight passed (PREFLIGHT-03)** | §0, §0a, PREFLIGHT-03 |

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
| Codex Track A implementation | **Done: `dc72c7e`.** Checked by Claude; all of OA2-C1 to OA2-C6 met (§3a), the Windows preflight excepted | Claude review |
| GPT reconciliation | Pending | — |
| Gemini challenge (separating fee status from collection status) | Pending | — |

**Superseded by version 2. Items left after version 2:**
- GPT closure;
- a Windows preflight of `dc72c7e`;
- Gemini's verbatim text, to be preserved under `reviews/` when supplied.

## 6. Methodological boundaries (Gemini challenge scope, incorporated)

Gemini's full challenge text has **not been received by Claude**. The boundaries below are the ones Gemini was asked to challenge (SUB-005 §V, SUB-006 §IV). Each is written as a constraint on what OA-02 and the related evidence may claim. Gemini's verbatim text replaces or amends this section when supplied. No source exposure is attributed to Gemini.

| # | Boundary |
|---|---|
| B1 | **Fee status vs collection status.** Separating them is valid only because PR-7 still gates the FD03 decision (no decision while UNVERIFIED). OA-02 never makes PR-7 optional and never infers fees from market data |
| B2 | **Offline reconstruction.** A replay of a sealed failed collection that reuses the same functions shows **reproducibility of calculation**, not independent algorithmic verification, and never creates a run of record (FD19) |
| B3 | **Displayed size vs executable capacity.** Top-of-book displayed size does not establish depth, hidden or refreshed liquidity, fill probability or price impact. Even a large displayed size would not prove executability; a small one shows the top-of-book fill model is unsupported, not that no execution is possible. CSL-001 makes no capacity claim beyond displayed top of book |
| B4 | **Explanations for the narrow size distribution.** Venue microstructure, market-maker quoting conventions, feed construction, sampling or aggregation, unit interpretation, measurement. Only those testable from sealed data are treated as evidence: raw-size clustering, price-quantity relationships, daily variation, all-quote vs prevailing-quote populations (Track B). Unit interpretation and measurement are tested by source review and replay. The others stay hypotheses |
| B5 | **Levels stay separate.** Level 1 (data availability), level 3 (execution-model validity: displayed size, FD18) and level 4 (economic value) are never inferred from one another |
