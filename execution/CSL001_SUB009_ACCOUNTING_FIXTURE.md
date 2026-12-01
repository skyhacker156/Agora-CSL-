# SUB-009 | Synthetic BTC inventory fixture

Activation: NONE. Source pin: `b558190a452c24f5943b444f827c6af1475f8417`.

**ASSUMED · PROPOSED.** Each synthetic purchase credits 0.0005 BTC gross and
creates a 25 bps BTC-denominated fee. It reserves the liability immediately.
The fee posts after the synthetic exit. Exit size is the net available
balance rounded down to a 0.0001 BTC step, with a 0.0001 BTC minimum. Residual
BTC remains in a common inventory pool across cycles. The fixture deducts no
BTC fee on exits and models no cash leg. These are scenario assumptions.
The current venue increments, minimum, fee asset, posting time, and any fee
rounding remain unverified. [SUB-007 source review](../evidence/CSL001_SUB007_ALPACA_SOURCE_REVIEW.md)

**COMPUTED · COMPUTED on synthetic inputs.** Per-entry fees are 0.00000125 BTC.
The first gross credit of 0.0005 BTC leaves 0.00049875 BTC net after reservation,
which rounds down to a 0.0004 BTC exit.

| Cycle | Net BTC before exit | BTC sold | Residual after exit and fee posting |
| ---: | ---: | ---: | ---: |
| 1 | 0.00049875 | 0.0004 | 0.00009875 |
| 2 | 0.00059750 | 0.0005 | 0.00009750 |
| 3 | 0.00059625 | 0.0005 | 0.00009625 |

At each step, gross BTC purchased equals BTC sold plus posted BTC fees,
pending BTC fee liabilities, and net retained BTC. The final balance is
0.0015 − 0.0014 − 0.00000375 = 0.00009625 BTC. This residual is positive
exposure even though it is below the assumed sell step. Posting a reserved
fee changes the posted and pending balances while preserving net available
BTC. Later exits can draw from leftover inventory, so pooling can make exit
quantity depend on prior cycles. This matters if paired arms have different
order counts or histories.

The fixture performs no valuation, sizing sweep, return calculation, or
strategy evaluation. FD18 remains open. All 31 repository tests passed on
Linux, including the three new inventory tests. Windows execution of the new
fixture was not performed here.

## Windows PowerShell

From the existing repository checkout, use the pinned synthetic source.

```powershell
Set-Location -LiteralPath (Join-Path $HOME 'Agora-CSL-CC02') -ErrorAction Stop
$Commit = 'b558190a452c24f5943b444f827c6af1475f8417'
$Dirty = git status --porcelain
if ($LASTEXITCODE -ne 0 -or $Dirty) { throw 'Use a clean checkout.' }
git fetch origin refs/heads/codex/csl001-sub009-accounting
if ($LASTEXITCODE -ne 0) { throw 'Could not fetch the fixture branch.' }
git switch --detach $Commit
if ($LASTEXITCODE -ne 0 -or (git rev-parse HEAD) -ne $Commit) { throw 'Checkout pin mismatch.' }

py -3.12 -B -m unittest discover -s tests -p 'test_csl001_sub009_accounting_fixture.py' -v
if ($LASTEXITCODE -ne 0) { throw 'Accounting fixture tests failed.' }
py -3.12 -B .\scripts\csl001_sub009_accounting_fixture.py
if ($LASTEXITCODE -ne 0) { throw 'Accounting fixture failed.' }
```
