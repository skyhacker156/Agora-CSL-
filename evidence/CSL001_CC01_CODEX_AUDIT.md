# CSL-001 CC-01 Codex implementation audit

Activation: NONE. Engineering recommendation: hold the live run pending the
CC-01 convergence gate and a separate founder execution release.

## Baseline and exposure

| CLAIM_BASIS | EVIDENCE_LIFECYCLE | Scope |
| --- | --- | --- |
| OBSERVED | SOURCE-REVIEWED | Remote main matched `310da9a24e95a43d4f9f85311bdf1c323af7e81b`, Claude and PR #1 matched `ab978b157df8c94977a309e63b5eb6c3b6113d61`, and the Codex feasibility branch matched `87bd46caed592be0e47c3389154090735a06bb64`. The corrections are on a separate Codex branch for a subsequent candidate. |
| COMPUTED | COMPUTED | Pinned implementation: 12 tests. Proposed corrections: 16 tests. Both passed with Python 3.12.14 on Linux. The exact-window CLI plan completed offline. |
| UNVERIFIED | INCONCLUSIVE | Alpaca suitability, live page density, and Windows runtime. Codex reviewed Claude revision 3 and its reconciliation matrix, both implementations' relevant source paths, and synthetic outputs only. No live market data or strategy results were examined. |

## Engineering findings

| Area | Finding at CC-01 and disposition of the engineering work |
| --- | --- |
| Pagination | Normal fetches continue through empty intermediate pages, reject repeated tokens, and fail on a continuation after the fourth page. The one-page earliest lookup could return an empty list while a token advertised more pages. The correction classifies this as inconclusive and aborts without a second history request. The four-page budget remains unchanged. |
| Deterministic sample | The offline plan matches revision 3's 90-day half-open window and 2,000 closes. Ordered epoch-second list SHA-256: `1afb74e15bc99fd26977a8a0955cd57c0243e75a671d11c8507454e9e4776ed8`. |
| Quote timing | Exactly 60 seconds of staleness is allowed. Quotes after the evaluation instant are excluded. Equal timestamps retain API order and the last event wins. Coverage uses all sampled closes. The correction adds the number of censored first delays for D-4. |
| Missing grid and duplicates | Duplicated candle timestamps invalidate their slot, including an earlier otherwise valid record. PR-4 counts distinct defective input rows. PR-8 names a sum of categories but describes records. A repeated timestamp may count as both duplicate and nonascending, so the two readings can yield different outcomes. The correction exposes `bars.timestamp_defective_rows` alongside the existing category counts. The specification must select the controlling metric. |
| Seal integrity | The revision reader now rejects incomplete, failed, or nonregular snapshots and checks the retained sample list against its report. A handled interruption now attempts to retain and seal the failure with its plan. The seal detects corruption against a trusted manifest. Abrupt process termination or storage failure can leave an incomplete snapshot. |
| Revision identity | The pinned code checked report version and window, allowing different implementation bytes to be compared. The correction records and compares SHA-256 of both probe source files, checks identical UTC-day inventories, and retains the 24-hour minimum. Record the accepted Git commit separately. The implementation does not apply a tolerance. |
| Windows Python 3.12 | The standard-library source and PowerShell commands were reviewed for compatibility. Python 3.12 tests ran on Linux. No Windows or PowerShell runtime was available for execution. |

The PR-6 candidate allowance of three changed days is a material change from
the prior effective zero-day rule. The code reports the count and denominator
for either rule. The choice remains with threshold review. The midpoint test
continues as a diagnostic. A collection failure leaves feasibility
UNVERIFIED. No feasibility verdict is generated from synthetic runs.

## Exact Windows preflight and staged collection

From the repository root on Windows, replace the placeholder with the full
implementation hash from the eventual acceptance record. Run preflight on
that detached checkout.

```powershell
$Commit = '<full implementation commit from the acceptance record>'
git switch --detach $Commit
if ($LASTEXITCODE -ne 0) { throw 'Could not check out the reviewed implementation' }
if ((git rev-parse HEAD).Trim() -ne $Commit) { throw 'Unexpected implementation commit' }
py -3.12 -B -m unittest discover -s tests -v
if ($LASTEXITCODE -ne 0) { throw 'Synthetic tests failed' }
$End = '2026-11-30T00:00:00Z'
py -3.12 -B .\scripts\csl001_alpaca_probe.py --end $End --days 90 --quote-samples 2000
if ($LASTEXITCODE -ne 0) { throw 'Offline plan failed' }
```

After a separate release, use the same accepted checkout and arguments for
both runs. The second command is for a separate session at least 24 hours
after the first run began. Retain the whole output directory for each run,
including failure records and raw responses, outside the checkout.

```powershell
$Root = Join-Path (Split-Path -Parent (Get-Location).Path) 'CSL001-Alpaca-Evidence'
New-Item -ItemType Directory -Path $Root -Force | Out-Null
$Run1 = Join-Path $Root 'run-01'
$Run2 = Join-Path $Root 'run-02'
$End = '2026-11-30T00:00:00Z'

# Run 1 after release
py -3.12 -B .\scripts\csl001_alpaca_probe.py --end $End --days 90 --quote-samples 2000 --request --output $Run1
if ($LASTEXITCODE -ne 0) { throw 'Run 1 failed. Retain the output directory.' }

# Run 2 at least 24 hours after run 1 started, using the same variables above
py -3.12 -B .\scripts\csl001_alpaca_probe.py --end $End --days 90 --quote-samples 2000 --request --output $Run2 --revision-of $Run1
if ($LASTEXITCODE -ne 0) { throw 'Run 2 failed. Retain the output directory.' }
```
