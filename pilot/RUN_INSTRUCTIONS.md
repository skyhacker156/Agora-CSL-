# CSL-001 pilot execution instructions (Windows, PowerShell)

**Authority: NONE.** These steps fetch public market data only. No keys, no account access, no orders. Do **not** set exchange or broker keys in the shell used for these steps.

## Gate 0: before any data run

1. **FD03 decided: done** (2026-11-30, Option A, Alpaca, conditional on the probe).
2. **Revision 3 thresholds accepted by GPT and pinned** (`pilot/FEASIBILITY_REQUIREMENTS.md`) before any collection. COP-001.1 §VII convergence gate met. The exact commands are those in Codex's `evidence/CSL001_ALPACA_FEASIBILITY.md` at the pinned commit, with `--end 2026-11-30T00:00:00Z --days 90 --quote-samples 2000`.
3. **Codex probe retargeted to Alpaca** per `dispatches/CSL-001_D03_CODEX_RETARGET.md` (IR-01 to IR-10): implemented at `fa9d46d`, updated at `87bd46c`; reviewed by Claude (CX-09 to CX-14); synthetic tests reviewed by GPT; commit pinned.

Until both are done, do not run a feasibility probe for the record. The Claude probe under `pilot/noncanonical/` is not the feasibility record and is not run as one.

## Stage 1: canonical feasibility probe (Codex-owned)

4. Use a fresh clone at the reviewed Codex commit, and record that hash:

   ```powershell
   cd $HOME\Desktop
   git clone https://github.com/skyhacker156/Agora-CSL-.git agora-csl
   cd agora-csl
   git checkout <reviewed-codex-commit>
   git log -1 --format=%H
   ```

5. Run Codex's tests from the repository root with `py -3.12 -B -m unittest discover -s tests -v` (IR-08). Stop if anything fails.
6. Run the probe exactly as its reviewed evidence document instructs. Outputs go **outside** the clone. Run once, then run the revision pass at least 24 hours later (PR-6).
7. Return the outputs, their hashes and the clone hash. Claude evaluates them against revision 3 PR-1 to PR-8 (including PR-4b; PR-4a is now diagnostic D-1; diagnostics D-1 to D-4) and reports PASS / FAIL / UNVERIFIED per gating requirement.

## Stage 2: outcome-blind pilot (after GPT accepts `PILOT_SPEC.md` and `run_pilot.py` exists and passes its tests)

8. Same pattern: fresh clone, tests, then one run with output outside the clone. Commit only `PILOT_REPORT.json`, its seal and `PILOT_REPORT.md` (commit Q).

## Do not

- compute or look at historical SMA 20/50 trade P&L, ERG-filtered results or random-filter results;
- start the prospective evaluation window;
- modify Codex branches, or run EAR or paper-trading components from this repository.
