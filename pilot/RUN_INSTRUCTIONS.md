# CSL-001 feasibility execution: specification-side instructions

**Authority: NONE.** **No market-data request is authorized until a separate empirical execution release is issued.**

## Canonical command source

**The only canonical PowerShell commands are in Codex's handoff under `execution/`.** Attempt 1 used `execution/CSL001_FEASIBILITY_RUN01.md` (`39b8a22`). The current handoff is **`execution/CSL001_FEASIBILITY_SUB004.md` at `efbc4a5`** (fresh attempt directory; `run-01` is never overwritten), reconciled and relayed by GPT. GPT retrieves it from GitHub, reconciles it with this record and relays the commands to the founder. This file gives **no commands**, so there is only one command source. It records the pins, the gate state and the specification-side checks the handoff must satisfy.

## Pins

| Item | Value |
|---|---|
| Feasibility requirements | `pilot/FEASIBILITY_REQUIREMENTS.md` **revision 5**, committed at `ec4cdb5407406df0e774d10d75debe01fc0876c2`; file SHA-256 `3aee5a0a7a73013fe90e65888f868f37478c898c192ce288f46bb819c31bb6b2` (unchanged since) |
| Implementation | **Codex `dc72c7ecb1ff3bd08e349cd3e66062a68b98f34c`** (`report_version` 4; OA-02 v2 technically closed by GPT; PREFLIGHT-03 passed). Earlier implementations are records of failed attempts only: `2e7fc64` (attempt 1, CX-11) and `9a4128f` (attempt 2, fee 403). Neither is used for runs of record, and attempts on different implementations are never compared for PR-6 |
| Implementation source hashes (LF) | Candidate (`dc72c7e`): `csl001_alpaca_probe.py` `301318e510b4ff6ca35f5da7460f0797f6866994a3a1ebbd2651186f6896aa21`; `csl001_data_probe.py` `34ded241a51560091a0402f33b10c58b51599897b78b3aced376b1290359871f`. Earlier probe hashes: `2d169101…` (`2e7fc64`), `fc1e50fe…` (`9a4128f`) |
| Checkout | The founder's existing checkout `$HOME\Agora-CSL-CC02`, verified in PREFLIGHT-01. No new clone is required |
| Window and samples | [2026-09-01T00:00:00Z, 2026-11-30T00:00:00Z), 90 days; N = 2,000; `window.sample_closes_sha256` = `1afb74e15bc99fd26977a8a0955cd57c0243e75a671d11c8507454e9e4776ed8` |
| PR-6 | 0 changed canonical days (FD17, AUTHORIZED) |

## Gate state

| # | Condition | State |
|---|---|---|
| 1 | FD03 | DECIDED (CONDITIONAL): Alpaca |
| 2 | FD17 (PR-6 = 0) | **DECIDED and AUTHORIZED** (SUB-003) |
| 3 | Windows offline preflight | **PASSED** (PREFLIGHT-01) |
| 4 | Codex standalone handoff published | Attempt 1: `39b8a22` (**FAILED, CX-11**; `evidence/CSL001_FEASIBILITY_RUN_1.md`). Corrected: implementation `9a4128f`, handoff `efbc4a5` |
| 4a | Run 01 attempt 2 (`9a4128f`) | **FAILED** on fee-page HTTP 403 after market-data acquisition completed (`evidence/CSL001_FEASIBILITY_RUN_1_ATTEMPT_2.md`). OA-02 v2 final candidate (implementation `dc72c7e`, handoff `3cfa9e9`). OA-02 closed and PREFLIGHT-03 passed. **Next attempt on hold** pending FD18 (displayed size; candidate under challenge) and a separate release. PR-7 via `pilot/PR7_FEE_PROVENANCE_PROCEDURE.md` |
| 5 | GPT review of the corrected implementation under OA-01 and the revised handoff | GPT source and test inspection done; OA-01 v2 final (Claude reconciliation complete). **PREFLIGHT-02 PASSED** (`evidence/CSL001_PREFLIGHT_02.md`) |
| 6 | **Separate empirical execution release** | **Pending. Required before any Alpaca request** |

## Specification-side checks the handoff must satisfy

1. **Checkout check:** the checkout is at the corrected implementation commit pinned under OA-01, and the source-file SHA-256 values equal its LF pins (OA-C8).
2. **Run arguments:** `--end 2026-11-30T00:00:00Z --days 90 --quote-samples 2000`.
3. **Plan check:** before run 1, the plan output shows `report_version` 3 and the pinned `window.sample_closes_sha256`.
4. **Output location:** outside the checkout, in a new directory per run. Failed runs are retained and sealed (requirements rev 5 §3).
5. **Anchoring:** each run's stdout `seal_sha256` is recorded in two independent places before any other use (rev 5 §4a). One of them is a commit adding `evidence/CSL001_FEASIBILITY_RUN_<n>.md`. Raw market data is never committed.
6. **Runs of record (OA-01 §4):** Run 1 of record is the first completed attempt under the corrected implementation, in a fresh directory. Run 2 starts ≥ 24 h after Run 1 of record started, with the same checkout and arguments, plus `--revision-of <run-01> --expected-seal-sha256 <run 1 anchored digest>`. The run 1 snapshot is verified with `--verify-snapshot` against that same anchored digest first. A digest read from the snapshot folder is never acceptable.
7. **After run 2:** run 2 is anchored the same way and verified with `--verify-snapshot`.
8. **No reruns to replace results:** a completed run showing any FAIL is never rerun to replace it (rev 5 §3).

## Evaluation (after the runs)

Return to Claude, via GPT: both `report.json` files, both stdout receipts and both anchored digests. Claude evaluates them against revision 5 (gating PR-1 to PR-8, including PR-4b; diagnostics D-1 to D-5) and reports PASS / FAIL / UNVERIFIED for each gating requirement.

- Any `changed_day_count` > 0 is a PR-6 FAIL. It triggers a documented investigation from both preserved snapshots, and a recorded FD03 reconsideration.
- The FD03 decision rule in revision 5 §6 is then applied.

## Stage 2: outcome-blind pilot

Starts only after Stage 1 passes, GPT accepts `PILOT_SPEC.md`, and `run_pilot.py` exists and passes its tests.

## Do not

- compute or look at historical SMA 20/50 trade P&L, ERG-filtered results or random-filter results;
- start the prospective evaluation window;
- modify Codex branches, or run EAR or paper-trading components from this repository.
