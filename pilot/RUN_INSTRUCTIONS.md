# CSL-001 feasibility execution: specification-side instructions

**Authority: NONE for trading.** No credentials, no orders. **No market-data request.** Attempt 6 completed collection (SUB-016): canonical candidate, acceptance conditional. Run 2 requires the 24 h interval (earliest 2026-12-02T05:25:04Z), canonical acceptance and a separate GPT release.

## Canonical command source

**The only canonical PowerShell commands are in Codex's SUB-012A handoff: `execution/CSL001_FEASIBILITY_SUB012A.md` at `9ccb0a5bf3e3c4c447dbc1e93df48cc9c09c0de7`.** GPT reconciles it and relays the commands. Earlier handoffs (RUN01 `39b8a22`, SUB-004 `efbc4a5`, SUB-006 `3cfa9e9`, SUB-012 `3efde61`) are historical and **not** used. This file gives **no commands**. It records the pins, gate state and specification-side checks.

## Pins

| Item | Value |
|---|---|
| Feasibility requirements | `pilot/FEASIBILITY_REQUIREMENTS.md` **revision 5** (committed `ec4cdb5`; file SHA-256 `3aee5a0a7a73013fe90e65888f868f37478c898c192ce288f46bb819c31bb6b2`), as amended operationally by OA-01 v2, OA-02 v2 (technically closed) and **OA-03 v2 (final candidate)** |
| Implementation | **Codex `97b743f8cb9a9e2ce307b63513c0b02160d95e79`**, **`report_version` 5** |
| Source hashes (LF) | `csl001_alpaca_probe.py` `419782790f1ad6b988d6ff80384a5657ac65c709189ff5be431594e208dfe644`; `csl001_data_probe.py` `34ded241a51560091a0402f33b10c58b51599897b78b3aced376b1290359871f` (the handoff also checks `csl001_sub005_replay.py` `df65f241…f1d`) |
| Checkout | The founder's existing checkout `$HOME\Agora-CSL-CC02`, switched to `97b743f` by the handoff (clean tree required) |
| Window and samples | [2026-09-01T00:00:00Z, 2026-11-30T00:00:00Z), 90 days; N = 2,000; `window.sample_closes_sha256` = `1afb74e15bc99fd26977a8a0955cd57c0243e75a671d11c8507454e9e4776ed8` |
| Transport (OA-03) | 4 attempts per logical GET; 2/4/8 s backoff; typed timeout, reset and refusal and HTTP 500/502/503/504 retried; 429 Retry-After 0–30 s; permanent refusals terminal; every attempt counts toward 8,500 |
| PR-6 | 0 changed canonical days (FD17, AUTHORIZED) |
| Thresholds | Every rev 5 threshold unchanged |

## Attempt history (all preserved; never reused or promoted)

| Attempt | Implementation | Outcome | Record |
|---|---|---|---|
| Run 01 attempt 1 | `2e7fc64` (v3) | FAILED: quote page budget (CX-11) | `evidence/CSL001_FEASIBILITY_RUN_1.md` |
| Run 01 attempt 2 | `9a4128f` (v3) | FAILED: fee page HTTP 403 after market data completed | `evidence/CSL001_FEASIBILITY_RUN_1_ATTEMPT_2.md` |
| Run 01 attempt 3 | `dc72c7e` (v4) | FAILED: socket timeout during quote collection (CX-17) | `evidence/CSL001_FEASIBILITY_RUN_1_ATTEMPT_3.md` |
| **Run 01 attempt 4** | **`97b743f` (v5)** | **INCOMPLETE / UNSEALED** (abrupt termination after request 1152, HTTP 200, 2026-12-01T05:03:13Z; no report, failure or seal; empty stderr; root cause UNVERIFIED) | `evidence/CSL001_FEASIBILITY_RUN_1_ATTEMPT_4.md` (noncanonical; never promoted) |
| Run 01 attempt 5 | `97b743f` + supervisor `c3ff4d3` | INCOMPLETE: window closure (founder-reported) | `evidence/CSL001_FEASIBILITY_RUN_1_ATTEMPT_5.md` (noncanonical) |
| **Run 01 attempt 6** | **`97b743f` + supervisor `c3ff4d3`** | **COLLECTED: canonical candidate.** Seal `bbe6a85c958df8f52377f53c0370104d643671f50a97ab1cf04d8551837b74e5`; supervisor exit code null (observation discrepancy under review) | `evidence/CSL001_FEASIBILITY_RUN_1_ATTEMPT_6.md` |

## Gate state

| # | Condition | State |
|---|---|---|
| 1 | FD03 | DECIDED (CONDITIONAL): Alpaca |
| 2 | FD17 (PR-6 = 0) | DECIDED and AUTHORIZED |
| 3 | OA-02 (fee isolation) | Technically closed by GPT |
| 4 | OA-03 (transport resilience) | **Technically closed** (GPT; C1–C12 met) |
| 5 | Windows offline preflight of `97b743f` | Result not relayed to Claude; covered by GPT's release |
| 6 | Execution release for attempt 4 | Used; attempt 4 ended INCOMPLETE / UNSEALED (SUB-015) |
| 7 | GPT minimum correction for attempt 5 | Done: inline supervisor `c3ff4d3`; engine unchanged |
| 8 | Execution releases for attempts 5 and 6 | Used. Attempt 5 ended by window closure; attempt 6 collected |
| 9 | Attempt 6 seal verification (original and backup) | **Done:** both `matched_external_digest` (SUB-016A) |
| 9a | **Second independent digest anchor** (off the repository and off the machine) | **Outstanding unless confirmed** (instructions: attempt 6 record §6) |
| 10 | **Supervisor null exit-code reconciliation** (Codex) | **Pending: not published** (no Codex commit after `c3ff4d3`). Collector exit code recorded as UNKNOWN |
| 11 | **GPT canonical acceptance of attempt 6 as Run 1 of record** | **Pending** |
| 12 | **Run 2 release** (≥ 2026-12-02T05:25:04Z; `--revision-of` attempt 6 with the anchored digest) | **Not released** |

**FD18 is not a prerequisite** for venue-feasibility collection. It stays OPEN (`governance/FD18_DECISION_RECORD.md`). **PR-7** goes through `pilot/PR7_FEE_PROVENANCE_PROCEDURE.md` when `fees.status = "unavailable"`.

## Specification-side checks the handoff must satisfy

1. **Checkout:** clean tree at `97b743f`, with source-file SHA-256 values equal to the LF pins.
2. **Arguments:** `--end 2026-11-30T00:00:00Z --days 90 --quote-samples 2000`.
3. **Plan check before collection:** `report_version` **5**, the pinned `window.sample_closes_sha256` and the pinned `implementation_sha256`.
4. **Output:** a new attempt directory outside the checkout. Attempts 1–3 are never overwritten. Failed runs are retained and sealed.
5. **Status semantics (v5, unchanged from v4):** `status = "collected"` means market-data collection completed. `fees.status` is separate. `fees.pr_7` is always `UNVERIFIED`. `transport` carries the retry policy and `logical_requests`.
6. **Anchoring:** the stdout `seal_sha256` is recorded in two independent places before any other use. One is a commit adding `evidence/CSL001_FEASIBILITY_RUN_1_ATTEMPT_4.md`. Raw market data is never committed.
7. **Run 1 of record:** the first attempt that completes market-data collection **with a seal** becomes Run 1 of record (OA-01 §4; OA-03 §4). Attempt 4 did not. An unsealed directory is never promoted or resumed.
8. **Run 2 requires a separate release:** ≥ 24 h after Run 1 of record started; **same implementation `97b743f`**; same arguments, plus `--revision-of <run 1> --expected-seal-sha256 <run 1 anchored digest>`, after `--verify-snapshot` against that anchored digest.
9. **No reruns to replace results.**

## Evaluation (after both runs of record)

Claude evaluates both v5 reports against revision 5 (gating PR-1 to PR-8, including PR-4b; diagnostics D-1 to D-5), with OA-02 PR-7 semantics, and reports PASS / FAIL / UNVERIFIED.
- Any `changed_day_count` > 0 is a PR-6 FAIL, triggering an investigation and a recorded FD03 reconsideration.
- The FD03 decision rule (rev 5 §6) is then applied.
- Request logs carry `logical_request`. The attempt 2 replay tools explicitly reject them (OA-03 N1).

## Stage 2: outcome-blind pilot

Starts only after Stage 1 passes, FD18 is decided, GPT accepts `PILOT_SPEC.md`, and `run_pilot.py` exists and passes its tests. P-3a size validation uses data outside the calibration corpus.

## Do not

- compute or look at historical SMA 20/50 trade P&L, ERG-filtered results or random-filter results;
- start the prospective evaluation window;
- modify Codex branches or prior snapshots, or run EAR or paper-trading components from this repository.
