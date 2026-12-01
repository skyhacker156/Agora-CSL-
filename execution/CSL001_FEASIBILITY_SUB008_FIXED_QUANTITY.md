# SUB-008 | Offline fixed-quantity coverage diagnostic

Activation: NONE. Implementation:
`384e0ab590dc3f907f8e96e12e2180045b51eb21`. This diagnostic reads the
sealed Run 01 Attempt 02. The market-data probe and its version 4
implementation pin remain unchanged.

**Method.** Reuse the 2,000 scheduled evaluation points and the existing
prevailing-quote validity rules at close + 10 seconds. At each point, test
whether both displayed BTC quantities meet each of 0.00025, 0.0005,
0.00075 and 0.001 BTC. For the $50 comparator, each side's price times its
quantity must reach $50. The denominator is all scheduled points, including
invalid or absent quotes. Report counts and shares overall and by sample-close
UTC date. The paired comparison also reports points covered by both
candidates, either candidate alone, or neither. These are displayed-capacity
diagnostics, with FD18 still open. No rounding, order acceptance, fills, or
strategy outcomes are modeled.

**Evidence scope.** All 28 synthetic tests passed on Linux, including the
same-timestamp tie, lookahead exclusion, stale and absent observations,
threshold equality, daily aggregation, and cases where each candidate alone
qualifies. The founder's prior SUB-006 return reported 96.05% coverage at $50
(1,921 of 2,000). Use that as a cross-check when comparing the new artifact.
The retained Attempt 02 bytes were unavailable here. The fixed-quantity
counts, daily results and Windows run remain unverified.

## Windows PowerShell

Use the existing checkout. Git fetch retrieves the diagnostic code. The
analysis itself checks the independently held seal, consumes local response
files, reproduces the existing history, bars and quote measurements, and
writes nothing inside the snapshot.

```powershell
Set-Location -LiteralPath (Join-Path $HOME 'Agora-CSL-CC02') -ErrorAction Stop
$Commit = '384e0ab590dc3f907f8e96e12e2180045b51eb21'
$Dirty = git status --porcelain
if ($LASTEXITCODE -ne 0 -or $Dirty) { throw 'Use a clean checkout.' }
git fetch origin refs/heads/codex/csl001-sub008-fixed-quantity
if ($LASTEXITCODE -ne 0) { throw 'Unable to fetch the diagnostic branch.' }
git switch --detach $Commit
if ($LASTEXITCODE -ne 0 -or (git rev-parse HEAD) -ne $Commit) { throw 'Checkout pin mismatch.' }

$Script = '.\scripts\csl001_sub008_fixed_quantity.py'
$ScriptHash = (Get-FileHash -LiteralPath $Script -Algorithm SHA256 -ErrorAction Stop).Hash
if ($ScriptHash -ne '54e7e237e6797b16fd4b12c6e181137a781dc05cdb7564891185f7d304aecf71') {
    throw 'Diagnostic source hash mismatch.'
}
py -3.12 --version
if ($LASTEXITCODE -ne 0) { throw 'Python 3.12 is unavailable.' }
py -3.12 -B -m unittest discover -s tests -v
if ($LASTEXITCODE -ne 0) { throw 'Synthetic tests failed.' }

$Root = Join-Path $HOME 'CSL001-Alpaca-Evidence'
$Snapshot = Join-Path $Root 'run-01-attempt-02'
$Anchor = '<Attempt 02 seal digest from independent custody>'
if ($Anchor -ne '2428a2acb569a3c6ac5220c14fb351847d3795e97cc05543810af8ddb657346a') {
    throw 'Attempt 02 anchor mismatch.'
}
$Output = Join-Path $Root 'run-01-attempt-02.fixed-quantity-sub008.json'
if (Test-Path -LiteralPath $Output) { throw 'Diagnostic artifact already exists.' }
$Json = py -3.12 -B $Script $Snapshot --expected-seal-sha256 $Anchor
if ($LASTEXITCODE -ne 0) { throw 'Offline diagnostic failed. Retain the source snapshot and console output.' }
$Json | Set-Content -LiteralPath $Output -Encoding UTF8 -ErrorAction Stop
$Result = $Json | ConvertFrom-Json -ErrorAction Stop
$Result.aggregate | ConvertTo-Json -Depth 8
$Result.matches_failure_record
Get-FileHash -LiteralPath $Output -Algorithm SHA256
```

Return the JSON, SHA-256, aggregate summary, commit, Python version,
test outcome, and independently held parent anchor to GPT. The JSON
includes the daily breakdown. Flag any discrepancy with the prior $50
summary and preserve the artifact for review.

## Read-only asset metadata interface for separate authorization

The official Trading API asset list interface is
`GET https://api.alpaca.markets/v2/assets?asset_class=crypto`. The paper
environment exposes the same path at `https://paper-api.alpaca.markets`.
In Alpaca's SDK this is `TradingClient.get_all_assets` with a
`GetAssetsRequest(asset_class=AssetClass.CRYPTO)` filter. Select the exact
`symbol == "BTC/USD"` from the response. For a known asset UUID, the
single-asset interface is `GET /v2/assets/{asset_id}` on the same base.
The list avoids ambiguity about encoding the slash in the symbol path.
These are authenticated metadata interfaces, documented here for later
authorized use. No call was made. [SDK base URLs](https://github.com/alpacahq/alpaca-py/blob/bcb514051ed51e7a4be0c1ff28a11a3441d1b063/alpaca/common/enums.py#L21-L25) · [SDK asset methods](https://github.com/alpacahq/alpaca-py/blob/bcb514051ed51e7a4be0c1ff28a11a3441d1b063/alpaca/trading/client.py#L376-L416) · [Official asset-list example](https://github.com/alpacahq/alpaca-docs/blob/2080c5e0efbbd812c48eef9209a7a9962de67d2a/content/trading/crypto-trading.md#L24-L43)

For later evidence, record which environment returned the asset, retrieval
UTC, ID, symbol, exchange, status, tradability, `min_order_size`,
`min_trade_increment`, and `price_increment` from the raw asset record.
The latter three fields are optional. A missing field leaves that rule
unverified. The asset response does not establish a separate USD minimum
notional or account-specific order acceptance. [SDK Asset fields](https://github.com/alpacahq/alpaca-py/blob/bcb514051ed51e7a4be0c1ff28a11a3441d1b063/alpaca/trading/models.py#L63-L89)
