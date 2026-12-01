# CSL-001 pilot execution instructions (Windows, PowerShell)

**Authority: NONE.** These steps fetch public market data only. No keys, no account access, no orders. Do **not** set exchange or broker keys in the shell used for these steps.

## Gate 0: before any data run

1. **FD03 decided** (venue Option A, B or C; `reviews/CSL-001_D02_CODEX_COMPATIBILITY.md` §5).
2. **Codex probe revised** for at least IR-01 (quote source) and IR-02 (missing slots measured, not fatal), committed, and reviewed against `pilot/FEASIBILITY_REQUIREMENTS.md`.

Until both are done, do not run a feasibility probe for the record. The Claude probe under `pilot/noncanonical/` is not the feasibility record and is not run as one.

## Stage 1: canonical feasibility probe (Codex-owned)

3. Use a fresh clone at the reviewed Codex commit, and record that hash:

   ```powershell
   cd $HOME\Desktop
   git clone https://github.com/skyhacker156/Agora-CSL-.git agora-csl
   cd agora-csl
   git checkout <reviewed-codex-commit>
   git log -1 --format=%H
   ```

4. Run Codex's tests from the repository root with `py -3.12 -B -m unittest discover -s tests -v` (IR-08). Stop if anything fails.
5. Run the probe exactly as its reviewed evidence document instructs. Outputs go **outside** the clone. Run once, then run the revision pass at least 24 hours later (PR-6).
6. Return the outputs, their hashes and the clone hash. Claude reviews them against PR-1 to PR-7 and reports pass/fail per threshold.

## Stage 2: outcome-blind pilot (after GPT accepts `PILOT_SPEC.md` and `run_pilot.py` exists and passes its tests)

7. Same pattern: fresh clone, tests, then one run with output outside the clone. Commit only `PILOT_REPORT.json`, its seal and `PILOT_REPORT.md` (commit Q).

## Do not

- compute or look at historical SMA 20/50 trade P&L, ERG-filtered results or random-filter results;
- start the prospective evaluation window;
- modify Codex branches, or run EAR or paper-trading components from this repository.
