# CSL-001 Windows feasibility retry after SUB-004

**Activation: NONE.** This handoff prepares two read-only Alpaca BTC/USD
collections. Run the collection commands only after GPT accepts the corrected
implementation and relays a separate release for this retry. FD17 authorizes the PR-6 decision rule. A
completed, verified comparison passes PR-6 with zero changed canonical days.
Any nonzero count is FAIL and requires documented investigation and FD03
reconsideration. Preserve both snapshots and both independently held digests.
A missing or unverifiable comparison leaves PR-6 UNVERIFIED.

**Frozen inputs:** implementation `9a4128fd8c3f46e728589a16c5448a15675b374d`,
report version 3, window `[2026-09-01T00:00:00Z, 2026-11-30T00:00:00Z)`,
90 days, 25,920 five-minute slots and 2,000 deterministic quote samples.
The sample-list SHA-256 is
`1afb74e15bc99fd26977a8a0955cd57c0243e75a671d11c8507454e9e4776ed8`.
Run the offline preflight below against the corrected commit before collecting.

**Prior attempt and correction.** The founder reported that the original
Run 01 at `2e7fc64176638860d479ebaed09271aed27b7beb` stopped after four
successful HTTP pages containing 4,000 rows, with a continuation outstanding
for September 16, 2026, 18:03–18:07 UTC. It had exit code 1. The founder
reported 402 retained raw responses and successful external verification
against seal SHA-256
`299b90bb81c4d12c2881da1516a139761660e5c631fd547b2022e29d9f773e27`.
These are founder-reported observations. Formal feasibility remains UNVERIFIED.
Keep the original `run-01` directory, logs and external custody entry intact.

The corrected probe follows the same continuation tokens and raises only
the quote-window allowance from 4 to 16 pages of up to 1,000 rows per
page. It keeps the global 8,500-request cap, four pages per bars query,
timeouts, pacing, and response-size cap. Larger pages were unnecessary for
the demonstrated defect and could interact with the response-size cap.
Subdivision would add boundary and tie-order handling. The wider page
allowance keeps each original query and order intact. A continuation at the
cap still fails the collection, rather than returning partial data.
No acceptance threshold has changed.

**Synthetic evidence.** On Linux Python 3.12.14, 22 tests passed. The new
fixtures cover complete retrieval of 4,002 rows over five pages, inclusive
endpoints and rejection outside the window, nanosecond precision, a cross-page
timestamp tie, completion and exhaustion at page 16, and global request
exhaustion before transport. The frozen offline sample hash matched. Windows
execution of the corrected build and empirical completion remain unverified.

## 1. Verify the existing checkout

Run this block before each collection session. It uses the founder's existing
checkout, checks the exact source bytes, and verifies the frozen plan offline.

```powershell
Set-Location -LiteralPath (Join-Path $HOME 'Agora-CSL-CC02') -ErrorAction Stop
$Commit = '9a4128fd8c3f46e728589a16c5448a15675b374d'
$Dirty = git status --porcelain
if ($LASTEXITCODE -ne 0 -or $Dirty) { throw 'Expected a clean checkout.' }
$Head = git rev-parse HEAD
if ($LASTEXITCODE -ne 0) { throw 'Could not read checkout commit.' }
if ($Head -ne $Commit) {
    git fetch origin refs/heads/codex/csl001-sub004-pagination
    if ($LASTEXITCODE -ne 0) { throw 'Could not fetch the correction branch.' }
    git switch --detach $Commit
    if ($LASTEXITCODE -ne 0) { throw 'Could not check out the pinned commit.' }
}
$Head = git rev-parse HEAD
if ($LASTEXITCODE -ne 0 -or $Head -ne $Commit) { throw 'Checkout pin mismatch.' }
$Head

$Probe = '.\scripts\csl001_alpaca_probe.py'
$SourceHashes = @{
    '.\scripts\csl001_alpaca_probe.py' = 'fc1e50fe66ccde82df0a78f4f1cda113489229470b97b8ae9a3fe41d1b58cb82'
    '.\scripts\csl001_data_probe.py' = '34ded241a51560091a0402f33b10c58b51599897b78b3aced376b1290359871f'
}
foreach ($File in $SourceHashes.Keys) {
    $Hash = (Get-FileHash -LiteralPath $File -Algorithm SHA256 -ErrorAction Stop).Hash
    if ($Hash -ne $SourceHashes[$File]) { throw "Source hash mismatch for $File" }
    "$Hash  $File"
}
py -3.12 --version
if ($LASTEXITCODE -ne 0) { throw 'Python 3.12 is unavailable.' }

py -3.12 -B -m unittest discover -s tests -v
if ($LASTEXITCODE -ne 0) { throw 'Synthetic tests failed.' }

$End = '2026-11-30T00:00:00Z'
$PlanJson = py -3.12 -B $Probe --end $End --days 90 --quote-samples 2000
if ($LASTEXITCODE -ne 0) { throw 'Offline plan failed.' }
$Plan = $PlanJson | ConvertFrom-Json -ErrorAction Stop
if ($Plan.report_version -ne 3 -or $Plan.status -ne 'planned' -or
    [DateTimeOffset]$Plan.window.start_utc -ne [DateTimeOffset]'2026-09-01T00:00:00Z' -or
    [DateTimeOffset]$Plan.window.end_utc -ne [DateTimeOffset]$End -or
    $Plan.window.quote_samples -ne 2000 -or
    $Plan.window.sample_closes_sha256 -ne '1afb74e15bc99fd26977a8a0955cd57c0243e75a671d11c8507454e9e4776ed8') {
    throw 'Plan does not match the frozen inputs.'
}
$Root = Join-Path $HOME 'CSL001-Alpaca-Evidence'
New-Item -ItemType Directory -Path $Root -Force -ErrorAction Stop | Out-Null
$Run1 = Join-Path $Root 'run-01-attempt-02'
$Run2 = Join-Path $Root 'run-02-attempt-01'
```

## 2. Run 01 after the separate release

The probe creates `$HOME\CSL001-Alpaca-Evidence\run-01-attempt-02`.
This is a fresh Run 01 attempt. The receipt and stderr log sit beside the snapshot. A collision stops this
sequence before collection and preserves the existing evidence.

```powershell
$ReceiptPath1 = Join-Path $Root 'run-01-attempt-02.receipt.json'
$ErrorPath1 = Join-Path $Root 'run-01-attempt-02.stderr.txt'
if ((Test-Path -LiteralPath $Run1) -or (Test-Path -LiteralPath $ReceiptPath1) -or
    (Test-Path -LiteralPath $ErrorPath1)) { throw 'Run 01 evidence already exists.' }

$Receipt1 = py -3.12 -B $Probe --end $End --days 90 --quote-samples 2000 `
    --request --output $Run1 2> $ErrorPath1
$Exit1 = $LASTEXITCODE
if ($Receipt1) { $Receipt1 | Set-Content -LiteralPath $ReceiptPath1 -Encoding UTF8 -ErrorAction Stop }
$Receipt1
"Run 01 exit code: $Exit1"
if ($Exit1 -ne 0) { throw 'Run 01 failed. Retain all output and return the failure evidence.' }
```

## 3. Anchor and return each run's evidence

At completion, copy `seal_sha256` from the emitted receipt into a separately
controlled, timestamped founder evidence record. Record the exact attempt ID,
implementation commit, `started_utc` from the report or failure record, exit
code, status and timestamp of the custody entry. Use the digest from that record
for later verification. A digest computed from the snapshot under review
would skip the independent custody check. Anchor a handled failure too when
the probe emits a receipt.

Return the following through GPT's centralized execution relay after **each**
attempt, including any failure. Keep the full local evidence directory intact.

- Run ID, Windows Python version, implementation commit, exit code, and
  `started_utc` when available.
- The receipt JSON, independent custody record reference and anchored
  `seal_sha256`. Report any missing receipt or anchor explicitly.
- `report.json` for a collection or `failure.json` for a handled failure,
  plus `seal.json`, `sample-closes.json`, `requests.jsonl` and the stderr
  log where present. Include the offline verification output when available.
- The local snapshot path and confirmation that the complete directory,
  including every raw `response-*.bin` file, is retained for review.
  Keep raw market data outside the repository. For Run 02 include
  `revision.changed_day_count` and `revision.changed_days` from its report.

If an interruption leaves partial files or no seal, retain the partial directory,
receipt if present, and available stderr or console output. Report the attempt
as incomplete. Preserve the original folders and logs if a repeat is authorized.

## 4. Run 02 at least 24 hours after Run 01 began

Run section 1 again in the second session. Retrieve Run 01's digest from its
independent custody record. `run-01-attempt-02` must have succeeded with the corrected commit. Its verified
report's UTC start controls the 24-hour minimum.

```powershell
$Anchor1 = '<run-01-attempt-02 seal_sha256 retrieved from the independent custody record>'
if ($Anchor1 -notmatch '^[0-9a-fA-F]{64}$') { throw 'Supply the independently held Run 01 seal digest.' }

$Verify1Json = py -3.12 -B $Probe --verify-snapshot $Run1 --expected-seal-sha256 $Anchor1
if ($LASTEXITCODE -ne 0) { throw 'Run 01 seal verification failed.' }
$Verify1Json
$Verify1 = $Verify1Json | ConvertFrom-Json -ErrorAction Stop
if ($Verify1.snapshot_status -ne 'collected') { throw 'Run 01 must be a successful collection.' }
$Report1 = Get-Content -LiteralPath (Join-Path $Run1 'report.json') -Raw -ErrorAction Stop |
    ConvertFrom-Json -ErrorAction Stop
$EarliestRun2 = ([DateTimeOffset]$Report1.started_utc).ToUniversalTime().AddHours(24)
if ([DateTimeOffset]::UtcNow -lt $EarliestRun2) {
    throw "Run 02 may begin at or after $($EarliestRun2.ToString('o'))."
}

$ReceiptPath2 = Join-Path $Root 'run-02-attempt-01.receipt.json'
$ErrorPath2 = Join-Path $Root 'run-02-attempt-01.stderr.txt'
if ((Test-Path -LiteralPath $Run2) -or (Test-Path -LiteralPath $ReceiptPath2) -or
    (Test-Path -LiteralPath $ErrorPath2)) { throw 'Run 02 evidence already exists.' }

$Receipt2 = py -3.12 -B $Probe --end $End --days 90 --quote-samples 2000 `
    --request --output $Run2 --revision-of $Run1 --expected-seal-sha256 $Anchor1 2> $ErrorPath2
$Exit2 = $LASTEXITCODE
if ($Receipt2) { $Receipt2 | Set-Content -LiteralPath $ReceiptPath2 -Encoding UTF8 -ErrorAction Stop }
$Receipt2
"Run 02 exit code: $Exit2"
if ($Exit2 -ne 0) { throw 'Run 02 failed. Retain all output and return the failure evidence.' }
```

Apply section 3 to Run 02. Once its digest has been recorded independently,
verify its snapshot offline and return the verification output with the evidence.

```powershell
$Anchor2 = '<run-02-attempt-01 seal_sha256 retrieved from the independent custody record>'
py -3.12 -B $Probe --verify-snapshot $Run2 --expected-seal-sha256 $Anchor2
if ($LASTEXITCODE -ne 0) { throw 'Run 02 seal verification failed.' }
```
