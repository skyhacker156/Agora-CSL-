# SUB-012 | Windows transport-recovery handoff

Activation: NONE. The commands under staged collection require a separate
execution release after OA-03 review and Windows preflight.

Implementation pin: `73b3c94572170586aec8877f36d64c3d634013bc`.

## Findings and scope

**OBSERVED, founder-reported.** Run 01 Attempt 03 at `dc72c7e` failed
during quote collection with `<urlopen error timed out>`. The founder
reported 232 retained response files and seal SHA-256
`4ba17734d1c4bf616f2003c5047eb9ef04cf27ecc25ecc00702cfd3895c292e4`.
The snapshot was unavailable for independent verification here. Preserve
`run-01-attempt-03` and its separately held seal. Feasibility remains
UNVERIFIED and the partial attempt is ineligible as a canonical run.

**SOURCE-REVIEWED.** The prior code gave each attempt a 10-second socket
timeout and retried only a bounded HTTP 429. An open timeout or a read
timeout immediately raised a retrieval error. The OA-03 candidate
recognizes a typed `TimeoutError`, including one wrapped in `URLError`.
It retries once after two seconds for an open timeout or a read timeout on
HTTP 200. HTTP 429 retains its existing numeric Retry-After handling
(default two seconds if absent, maximum 30 seconds). A 429 or a timeout
uses the same single retry. HTTP 403, other permanent refusals, certificate
errors, malformed payloads and oversized responses have no added retry.

Both attempts use precisely the same GET URL, including its encoded page
token. Every attempt consumes one of the same 8,500 global request slots.
Logs retain the sequential request number, logical attempt number, URL,
timeout stage, error, known HTTP status and applied timeout backoff.
Partial timed-out bodies are not persisted or passed to the parser. An
exhausted market-data request fails the run and preserves available
evidence. Under OA-02 a fee retrieval failure still leaves completed market
data collected and PR-7 UNVERIFIED. Page limits, 1 MiB response cap, pacing,
endpoint allowlist, frozen sample inputs, acceptance thresholds and FD17
are unchanged. Report version 4 continues with additive transport fields.

**COMPUTED on synthetic inputs.** All 30 tests and the frozen offline plan
passed on Linux. The tests exercise connection and HTTP 200 read recovery,
URL and token identity, request accounting, fail-closed sealing after a
mixed 429/timeout exhausts the retry, and refusal and request-cap handling.
The Windows run of this corrected build remains unverified. No live
requests were made.

## Checkout and offline preflight

```powershell
Set-Location -LiteralPath (Join-Path $HOME 'Agora-CSL-CC02') -ErrorAction Stop
$Commit = '73b3c94572170586aec8877f36d64c3d634013bc'
$Dirty = git status --porcelain
if ($LASTEXITCODE -ne 0 -or $Dirty) { throw 'Use a clean checkout.' }
git fetch origin refs/heads/codex/csl001-sub012-transport
if ($LASTEXITCODE -ne 0) { throw 'Could not fetch the SUB-012 branch.' }
git switch --detach $Commit
if ($LASTEXITCODE -ne 0 -or (git rev-parse HEAD) -ne $Commit) { throw 'Checkout pin mismatch.' }

$Hashes = @{
    '.\scripts\csl001_alpaca_probe.py' = '69070e31f2dee9f19e7d9bd4ddfa1c682ea3b9bc290609c19a79d9bf06f3ab3f'
    '.\scripts\csl001_data_probe.py' = '34ded241a51560091a0402f33b10c58b51599897b78b3aced376b1290359871f'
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

## Staged OA-03 collection after separate release

Run the checkout preflight in each session. The prior failed snapshots
remain evidence. Start Run 01 again in a new directory under the accepted OA-03
implementation, then run its revision at least 24 hours after the verified
start. FD17 requires zero changed canonical days.

```powershell
$Run1 = Join-Path $Root 'run-01-attempt-04'
$Run2 = Join-Path $Root 'run-02-oa03-attempt-01'
$Receipt1 = Join-Path $Root 'run-01-attempt-04.receipt.json'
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
$Run1 = Join-Path $Root 'run-01-attempt-04'
$Run2 = Join-Path $Root 'run-02-oa03-attempt-01'
$Anchor1 = '<Run 01 digest from independent custody>'
$Verified = py -3.12 -B $Probe --verify-snapshot $Run1 --expected-seal-sha256 $Anchor1
if ($LASTEXITCODE -ne 0) { throw 'Run 01 seal verification failed.' }
if (($Verified | ConvertFrom-Json).snapshot_status -ne 'collected') { throw 'Run 01 was unsuccessful.' }
$Run1Report = Get-Content -LiteralPath (Join-Path $Run1 'report.json') -Raw | ConvertFrom-Json
$Earliest = ([DateTimeOffset]$Run1Report.started_utc).ToUniversalTime().AddHours(24)
if ([DateTimeOffset]::UtcNow -lt $Earliest) { throw "Run 02 is too early. Earliest start: $Earliest" }
$Receipt2 = Join-Path $Root 'run-02-oa03-attempt-01.receipt.json'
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
