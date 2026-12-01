# CSL-001 feasibility and pilot execution instructions (Windows, PowerShell)

**Authority: NONE.** These steps fetch public market data only. No keys, no account access, no orders. Do **not** set exchange or broker keys in the shell used for these steps.

| Pin | Value |
|---|---|
| Specification | `ec4cdb5407406df0e774d10d75debe01fc0876c2`: `pilot/FEASIBILITY_REQUIREMENTS.md` revision 5 |
| Implementation | `2e7fc64176638860d479ebaed09271aed27b7beb`: Codex `codex/csl001-sub001`, `report_version` 3 |
| Command source | Codex `evidence/CSL001_SUB001_CODEX.md` at `2e7fc64`. The steps below follow it. If the two differ, the Codex document at the pinned commit governs the commands, and revision 5 governs the thresholds and custody |

## Gate 0: before any market-data request

| # | Condition | State |
|---|---|---|
| 1 | FD03 decided | Done: Option A, Alpaca, conditional on this probe |
| 2 | Windows offline preflight | **Done: PREFLIGHT-01 PASSED** (`evidence/CSL001_PREFLIGHT_01.md`) |
| 3 | FD17 (PR-6 = 0 changed days) authorized by the founder | **Pending** |
| 4 | GPT final convergence review | **Pending** |
| 5 | Separate feasibility execution release issued | **Pending** |

**Do not run steps 3 to 6 until rows 3 to 5 are complete.** The Claude probe under `pilot/noncanonical/` is not the feasibility record and is never run as one.

## Stage 1: canonical feasibility probe

1. **LF checkout at the pinned commit** (CX-16). This step was already verified in PREFLIGHT-01; repeat it if you use a fresh clone.

   ```powershell
   git -c core.autocrlf=false clone https://github.com/skyhacker156/Agora-CSL-.git Agora-CSL-LF
   Set-Location Agora-CSL-LF
   $Commit = '2e7fc64176638860d479ebaed09271aed27b7beb'
   git switch --detach $Commit
   if ($LASTEXITCODE -ne 0 -or (git rev-parse HEAD).Trim() -ne $Commit) { throw 'Checkout mismatch' }
   if ((Get-FileHash .\scripts\csl001_alpaca_probe.py -Algorithm SHA256).Hash -ne '2D1691011C21FCE122DAF573A426EB1AC45B440D7A896904537029DFA5830937') { throw 'Probe source hash mismatch' }
   if ((Get-FileHash .\scripts\csl001_data_probe.py -Algorithm SHA256).Hash -ne '34DED241A51560091A0402F33B10C58B51599897B78B3ACED376B1290359871F') { throw 'Helper source hash mismatch' }
   py -3.12 -B -m unittest discover -s tests -v
   if ($LASTEXITCODE -ne 0) { throw 'Synthetic tests failed' }
   $End = '2026-11-30T00:00:00Z'
   py -3.12 -B .\scripts\csl001_alpaca_probe.py --end $End --days 90 --quote-samples 2000
   if ($LASTEXITCODE -ne 0) { throw 'Offline plan failed' }
   $Root = Join-Path (Split-Path -Parent (Get-Location).Path) 'CSL001-Alpaca-Evidence'
   New-Item -ItemType Directory -Path $Root -Force | Out-Null
   $Run1 = Join-Path $Root 'run-01'
   $Run2 = Join-Path $Root 'run-02'
   ```

2. **Confirm the plan output** shows `report_version` 3, `window.sample_closes_sha256` = `1afb74e15bc99fd26977a8a0955cd57c0243e75a671d11c8507454e9e4776ed8`, and the LF `implementation_sha256` values. Any mismatch: stop.

3. **Run 1 (only after release).**

   ```powershell
   $Receipt1 = py -3.12 -B .\scripts\csl001_alpaca_probe.py --end $End --days 90 --quote-samples 2000 --request --output $Run1
   $Exit1 = $LASTEXITCODE
   $Receipt1
   if ($Exit1 -ne 0) { throw 'Run 1 failed. Retain its output and receipt.' }
   ```

4. **Anchor run 1** (revision 5 §4a), before any other use of the snapshot.
   - Copy the `seal_sha256` from `$Receipt1` (stdout) into two independent places:
     1. a commit within 24 h adding `evidence/CSL001_FEASIBILITY_RUN_1.md`, recording the digest, `implementation_sha256`, `window.sample_closes_sha256`, start and end UTC, status, and probe commit;
     2. a second custody location of your choice.
   - Copy the whole `run-01` directory to the second location within 24 h. Never commit raw market data.
   - Failed runs are anchored and recorded the same way.

5. **Run 2: at least 24 h after run 1 started,** same checkout and arguments. The anchor must come from your recorded copy, **never** from the snapshot folder.

   ```powershell
   $Anchor1 = '<run-01 seal_sha256 from the separately controlled record>'
   py -3.12 -B .\scripts\csl001_alpaca_probe.py --verify-snapshot $Run1 --expected-seal-sha256 $Anchor1
   if ($LASTEXITCODE -ne 0) { throw 'Run 1 verification failed' }
   $Receipt2 = py -3.12 -B .\scripts\csl001_alpaca_probe.py --end $End --days 90 --quote-samples 2000 --request --output $Run2 --revision-of $Run1 --expected-seal-sha256 $Anchor1
   $Exit2 = $LASTEXITCODE
   $Receipt2
   if ($Exit2 -ne 0) { throw 'Run 2 failed. Retain its output and receipt.' }
   ```

   Anchor run 2's `seal_sha256` exactly as in step 4 (`evidence/CSL001_FEASIBILITY_RUN_2.md`), then verify it:

   ```powershell
   $Anchor2 = '<run-02 seal_sha256 from the separately controlled record>'
   py -3.12 -B .\scripts\csl001_alpaca_probe.py --verify-snapshot $Run2 --expected-seal-sha256 $Anchor2
   if ($LASTEXITCODE -ne 0) { throw 'Run 2 verification failed' }
   ```

6. **Return** both `report.json` files, both receipts and both anchored digests. Claude evaluates them against revision 5 (gating PR-1 to PR-8, including PR-4b; diagnostics D-1 to D-5) and reports PASS / FAIL / UNVERIFIED for each gating requirement, then applies the FD03 decision rule (revision 5 §6). A completed run that shows a FAIL is never rerun to replace it.

## Stage 2: outcome-blind pilot

Starts only after GPT accepts `PILOT_SPEC.md`, `run_pilot.py` exists and passes its tests, and Stage 1 passes. Same pattern: pinned LF checkout, tests, one run with output outside the clone. Commit only `PILOT_REPORT.json`, its seal and `PILOT_REPORT.md` (commit Q).

## Do not

- compute or look at historical SMA 20/50 trade P&L, ERG-filtered results or random-filter results;
- start the prospective evaluation window;
- modify Codex branches, or run EAR or paper-trading components from this repository.
