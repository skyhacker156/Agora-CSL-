# CSL-001 feasibility execution: specification-side instructions

**Authority: NONE for trading.** No credentials, no orders. **No market-data request without founder execution authorization under the current release.**

## Canonical command source

**The only canonical PowerShell commands are in Codex's SUB-006 handoff: `execution/CSL001_FEASIBILITY_SUB006.md` at `3cfa9e9561b00602370bd3efc8d96e1e2e739416`.** GPT reconciles it and relays the commands to the founder. Earlier handoffs (`39b8a22` for RUN01, `efbc4a5` for SUB-004) are historical. They belong to failed attempts and are **not** used. This file gives **no commands**, so there is only one command source. It records the pins, gate state and specification-side checks.

## Pins

| Item | Value |
|---|---|
| Feasibility requirements | `pilot/FEASIBILITY_REQUIREMENTS.md` **revision 5** (committed `ec4cdb5`; file SHA-256 `3aee5a0a7a73013fe90e65888f868f37478c898c192ce288f46bb819c31bb6b2`), operationally amended by OA-01 v2 and **OA-02 v2 (technically closed by GPT)** |
| Implementation | **Codex `dc72c7ecb1ff3bd08e349cd3e66062a68b98f34c`**, **`report_version` 4** |
| Source hashes (LF) | `csl001_alpaca_probe.py` `301318e510b4ff6ca35f5da7460f0797f6866994a3a1ebbd2651186f6896aa21`; `csl001_data_probe.py` `34ded241a51560091a0402f33b10c58b51599897b78b3aced376b1290359871f` |
| Checkout | The founder's existing checkout `$HOME\Agora-CSL-CC02`, at `dc72c7e`, verified in PREFLIGHT-03 |
| Window and samples | [2026-09-01T00:00:00Z, 2026-11-30T00:00:00Z), 90 days; N = 2,000; `window.sample_closes_sha256` = `1afb74e15bc99fd26977a8a0955cd57c0243e75a671d11c8507454e9e4776ed8` |
| PR-6 | 0 changed canonical days (FD17, AUTHORIZED) |
| Thresholds | Every rev 5 threshold unchanged |

## Attempt history (all preserved; never reused)

| Attempt | Implementation | Outcome | Record |
|---|---|---|---|
| Run 01 attempt 1 | `2e7fc64` (`report_version` 3) | FAILED: quote page budget (CX-11) | `evidence/CSL001_FEASIBILITY_RUN_1.md` |
| Run 01 attempt 2 | `9a4128f` (`report_version` 3) | FAILED: fee page HTTP 403 after market data completed | `evidence/CSL001_FEASIBILITY_RUN_1_ATTEMPT_2.md` |
| Run 01 attempt 3 (CSL001-FEAS-R01-A03) | `dc72c7e` (`report_version` 4) | FAILED: `<urlopen error timed out>` during quote collection (CX-17) | `evidence/CSL001_FEASIBILITY_RUN_1_ATTEMPT_3.md` |
| Next attempt | OA-03 implementation (pending) | Not released | Requires OA-03, a Windows preflight and a separate execution release |

## Gate state

| # | Condition | State |
|---|---|---|
| 1 | FD03 | DECIDED (CONDITIONAL): Alpaca |
| 2 | FD17 (PR-6 = 0) | DECIDED and AUTHORIZED |
| 3 | OA-02 (fee isolation) | Technically closed by GPT |
| 4 | Windows preflight of `dc72c7e` | PASSED (PREFLIGHT-03) |
| 5 | GPT technical release readiness for attempt 3 | Granted (SUB-011). **Consumed: attempt 3 FAILED** |
| 6 | **OA-03 (transport resilience)** | **Candidate** (`pilot/FEASIBILITY_AMENDMENT_OA-03.md`). Implementation pending |
| 7 | **Separate execution release for the next attempt** | **Required.** No request until it is issued |

**FD18 (execution size and accounting) is not a prerequisite for venue-feasibility collection.** FD18 governs the execution model of the later pilot and evaluation. It stays OPEN until explicit founder authorization (`governance/FD18_DECISION_RECORD.md`).
**PR-7** is satisfied separately through `pilot/PR7_FEE_PROVENANCE_PROCEDURE.md` when `fees.status = "unavailable"`.

## Specification-side checks the handoff must satisfy

1. **Checkout:** at `dc72c7e`, with both source-file SHA-256 values equal to the LF pins.
2. **Arguments:** `--end 2026-11-30T00:00:00Z --days 90 --quote-samples 2000`.
3. **Plan check before collection:** `report_version` **4**, the pinned `window.sample_closes_sha256` and the pinned `implementation_sha256`.
4. **Output:** a new attempt directory outside the checkout. Attempts 1 and 2 are never overwritten. Failed runs are retained and sealed.
5. **Status semantics (`report_version` 4):** `status = "collected"` means market-data collection completed. `fees.status` (`retrieved` or `unavailable`) is separate. `fees.pr_7` is always `UNVERIFIED`.
6. **Anchoring:** the stdout `seal_sha256` is recorded in two independent places before any other use. One is a commit adding `evidence/CSL001_FEASIBILITY_RUN_1_ATTEMPT_3.md`. Raw market data is never committed.
7. **Runs of record (OA-01 §4):** if attempt 3 completes market-data collection, it becomes **Run 1 of record**.
8. **Run 2 requires a separate release.** It starts ≥ 24 h after Run 1 of record started, with the same checkout and arguments, plus `--revision-of <run 1> --expected-seal-sha256 <run 1 anchored digest>`, after `--verify-snapshot` against that anchored digest. A digest read from the snapshot folder is never acceptable.
9. **No reruns to replace results:** a completed run showing any FAIL is never rerun to replace it.

## Evaluation (after both runs of record)

Return to Claude, via GPT: both `report.json` files, both receipts and both anchored digests. Claude evaluates them against revision 5 (gating PR-1 to PR-8, including PR-4b; diagnostics D-1 to D-5) with OA-02 PR-7 semantics, and reports PASS / FAIL / UNVERIFIED per gating requirement.
- Any `changed_day_count` > 0 is a PR-6 FAIL, triggering a documented investigation and a recorded FD03 reconsideration.
- The FD03 decision rule (rev 5 §6) is then applied.

## Stage 2: outcome-blind pilot

Starts only after Stage 1 passes, FD18 is decided, GPT accepts `PILOT_SPEC.md`, and `run_pilot.py` exists and passes its tests. P-3a size validation uses data outside the calibration corpus (FD18 conditions).

## Do not

- compute or look at historical SMA 20/50 trade P&L, ERG-filtered results or random-filter results;
- start the prospective evaluation window;
- modify Codex branches or prior snapshots, or run EAR or paper-trading components from this repository.
