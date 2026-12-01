# SUB-006 Windows handoff

Activation: NONE. The liquidity analysis below is offline. The collection
commands are staged for a separate founder execution release after OA-02 review.

Implementation: `dc72c7ecb1ff3bd08e349cd3e66062a68b98f34c`.
OA-02 source reviewed: Claude `2ea6b2ad9050b032334c947a05f378b858729fea`.

## What changed

- **OA2-C1 through C3:** Market status is reported in `status`. Fee retrieval
  errors leave completed market data `collected`. `fees.status` is
  `retrieved` or `unavailable`, with HTTP status or null if unavailable before
  an HTTP response. Retained fee bytes are sealed when captured. Retrieval
  alone leaves `fees.pr_7 = "UNVERIFIED"` until the Tier 1 fee is substantiated
  and recorded separately. A market-data or snapshot-write failure still
  fails the run.
- **OA2-C4 through C6:** The original endpoint and transport identity remain
  in use. Report version is now 4. Synthetic sealed-run fixtures cover a fee
  HTTP 403, fee HTTP 200, and a quote HTTP 503. All 27 tests and the exact
  offline plan passed on Linux Python 3.12.14. The corrected Windows execution
  has not been performed here.
- The founder's OFFLINE-REPLAY-01 result at `72f9f8c` is REPRODUCED for the
  existing measurement functions. The new liquidity diagnostic is a separate
  derived artifact. Its real-data execution and outputs remain pending because
  the sealed snapshot is on the founder's machine.

## Checkout and offline preflight

```powershell
Set-Location -LiteralPath (Join-Path $HOME 'Agora-CSL-CC02') -ErrorAction Stop
$Commit = 'dc72c7ecb1ff3bd08e349cd3e66062a68b98f34c'
$Dirty = git status --porcelain
if ($LASTEXITCODE -ne 0 -or $Dirty) { throw 'Use a clean checkout.' }
git fetch origin refs/heads/codex/csl001-sub006
if ($LASTEXITCODE -ne 0) { throw 'Could not fetch the SUB-006 branch.' }
git switch --detach $Commit
if ($LASTEXITCODE -ne 0 -or (git rev-parse HEAD) -ne $Commit) { throw 'Checkout pin mismatch.' }

$Hashes = @{
    '.\scripts\csl001_alpaca_probe.py' = '301318e510b4ff6ca35f5da7460f0797f6866994a3a1ebbd2651186f6896aa21'
    '.\scripts\csl001_data_probe.py' = '34ded241a51560091a0402f33b10c58b51599897b78b3aced376b1290359871f'
    '.\scripts\csl001_sub005_replay.py' = '8e1859752ed0be8a8fbd3ca8fde0ba3dd0c35296b12918e794273ce2f42434e5'
    '.\scripts\csl001_sub006_liquidity.py' = 'e90a16337ebe0f84e393d3e77406da110bd5b79c00b01d8b4a5e7289ba0400b5'
}
foreach ($Path in $Hashes.Keys) {
    if ((Get-FileHash -LiteralPath $Path -Algorithm SHA256 -ErrorAction Stop).Hash -ne $Hashes[$Path]) {
        throw "Source hash mismatch: $Path"
    }
}
py -3.12 --version
if ($LASTEXITCODE -ne 0) { throw 'Python 3.12 is unavailable.' }
py -3.12 -B -m unittest discover -s tests -v
if ($LASTEXITCODE -ne 0) { throw 'Synthetic tests failed.' }
$Probe = '.\scripts\csl001_alpaca_probe.py'
$End = '2026-11-30T00:00:00Z'
$PlanJson = py -3.12 -B $Probe --end $End --days 90 --quote-samples 2000
if ($LASTEXITCODE -ne 0) { throw 'Offline plan failed.' }
$Plan = $PlanJson | ConvertFrom-Json -ErrorAction Stop
if ($Plan.report_version -ne 4 -or $Plan.status -ne 'planned' -or
    $Plan.window.quote_samples -ne 2000 -or
    $Plan.window.sample_closes_sha256 -ne '1afb74e15bc99fd26977a8a0955cd57c0243e75a671d11c8507454e9e4776ed8') {
    throw 'Frozen plan mismatch.'
}
$PlanJson
$Root = Join-Path $HOME 'CSL001-Alpaca-Evidence'
```

## Offline liquidity characterization

Supply the Attempt 02 digest from the independently held custody record.
The script verifies that seal and replays the recorded successful pages.
It never opens a network connection or writes to the source folder.

```powershell
$Snapshot = Join-Path $Root 'run-01-attempt-02'
$Anchor = '<Attempt 02 seal digest retrieved from independent custody>'
if ($Anchor -ne '2428a2acb569a3c6ac5220c14fb351847d3795e97cc05543810af8ddb657346a') {
    throw 'Attempt 02 anchor mismatch.'
}
$LiquidityPath = Join-Path $Root 'run-01-attempt-02.liquidity-sub006.json'
if (Test-Path -LiteralPath $LiquidityPath) { throw 'The liquidity artifact already exists.' }
$Liquidity = py -3.12 -B .\scripts\csl001_sub006_liquidity.py $Snapshot --expected-seal-sha256 $Anchor
if ($LASTEXITCODE -ne 0) { throw 'Offline liquidity characterization failed. Preserve the snapshot and error output.' }
$Liquidity | Set-Content -LiteralPath $LiquidityPath -Encoding UTF8 -ErrorAction Stop
Get-FileHash -LiteralPath $LiquidityPath -Algorithm SHA256
```

Return the JSON and its SHA-256, commit, Python version, and retained anchor
through GPT. Each side has BTC size and USD notional distributions, exact
modes, frequency concentration, common USD $5 floor bins and Pearson
price–size correlation. Both-side coverage uses $25, $50, $75, $100, $250,
and $500. Daily results group by sample close UTC date, including quotes in
that close's window that fall on an adjoining UTC date.

The all-quote population counts every returned row from the sampled windows,
including invalid rows in the denominator. Its coverage numerator requires
positive sizes and prices and an uncrossed book. The prevailing population
has one observation per sample at close + 10 seconds if valid under the
probe rules. Invalid or absent observations remain in the coverage
denominator. Independent selection and multiplication are checked against
the sealed replay for valid count, $500 coverage and bid/ask notional
medians. Frequency and correlation describe observed samples and cannot
identify the cause of clustering or establish executable size. The
diagnostics add no acceptance threshold and leave FD18 open.

## Staged OA-02 collection after separate release

Run the checkout preflight in each session. The original two failed snapshots
remain evidence. Start Run 01 again in a new directory under the accepted OA-02
implementation, then run its revision at least 24 hours after the verified
start. FD17 requires zero changed canonical days.

```powershell
$Run1 = Join-Path $Root 'run-01-attempt-03'
$Run2 = Join-Path $Root 'run-02-oa02-attempt-01'
$Receipt1 = Join-Path $Root 'run-01-attempt-03.receipt.json'
if ((Test-Path -LiteralPath $Run1) -or (Test-Path -LiteralPath $Receipt1)) { throw 'Run 01 evidence already exists.' }
$Result1 = py -3.12 -B $Probe --end $End --days 90 --quote-samples 2000 --request --output $Run1
$Exit1 = $LASTEXITCODE
if ($Result1) { $Result1 | Set-Content -LiteralPath $Receipt1 -Encoding UTF8 -ErrorAction Stop }
$Result1
if ($Exit1 -ne 0) { throw 'Run 01 failed. Retain its directory and receipt.' }
```

Record Run 01's emitted seal digest independently with the attempt ID,
implementation commit, start UTC, status, and custody time. In the second
session, run preflight, then use the following block.

```powershell
$Run1 = Join-Path $Root 'run-01-attempt-03'
$Run2 = Join-Path $Root 'run-02-oa02-attempt-01'
$Anchor1 = '<Run 01 digest from independent custody>'
$Verified = py -3.12 -B $Probe --verify-snapshot $Run1 --expected-seal-sha256 $Anchor1
if ($LASTEXITCODE -ne 0) { throw 'Run 01 seal verification failed.' }
if (($Verified | ConvertFrom-Json).snapshot_status -ne 'collected') { throw 'Run 01 was unsuccessful.' }
$Run1Report = Get-Content -LiteralPath (Join-Path $Run1 'report.json') -Raw | ConvertFrom-Json
$Earliest = ([DateTimeOffset]$Run1Report.started_utc).ToUniversalTime().AddHours(24)
if ([DateTimeOffset]::UtcNow -lt $Earliest) { throw "Run 02 is too early. Earliest start: $Earliest" }
$Receipt2 = Join-Path $Root 'run-02-oa02-attempt-01.receipt.json'
if ((Test-Path -LiteralPath $Run2) -or (Test-Path -LiteralPath $Receipt2)) { throw 'Run 02 evidence already exists.' }
$Result2 = py -3.12 -B $Probe --end $End --days 90 --quote-samples 2000 --request --output $Run2 --revision-of $Run1 --expected-seal-sha256 $Anchor1
$Exit2 = $LASTEXITCODE
if ($Result2) { $Result2 | Set-Content -LiteralPath $Receipt2 -Encoding UTF8 -ErrorAction Stop }
$Result2
if ($Exit2 -ne 0) { throw 'Run 02 failed. Retain its directory and receipt.' }
```

Anchor the emitted Run 02 digest separately, then verify offline with
`--verify-snapshot $Run2 --expected-seal-sha256 <independently held digest>`.
Retain all snapshots and raw responses outside the repository. Return receipts,
exit codes, custody references, report or failure JSON, and verification
output via GPT. Preserve console output and partial files if a run cannot be
sealed. Keep PR-7 UNVERIFIED until the fee evidence is separately substantiated.
