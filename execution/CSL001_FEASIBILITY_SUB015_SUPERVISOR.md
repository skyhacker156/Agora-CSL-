# SUB-015 | Windows supervisor handoff for Attempt 05

Activation: NONE. This document publishes the completed SUB-015 review and
the PowerShell relay. Section 2 requires a separate GPT execution release.
The supervisor is the inline PowerShell block. No collector change,
standalone wrapper, automatic restart, or resume is involved.

## Findings and verification scope

Attempt 04 remains INCOMPLETE / UNSEALED. The founder reported request 1152,
HTTP 200, and last activity at 2026-12-01T05:03:13Z. The request log is
written after a successful body is retained and before the page is parsed
and validated. The root cause is UNVERIFIED. A forced stop, native process
termination, an exception outside the collector's catch list, or a failure
during failure-record writing or sealing can leave incomplete evidence.
The supervisor captures process lifecycle evidence while it survives.

A synthetic subprocess check on Linux injected two outcomes after writing
a mock HTTP 200 log row. Forced process exit produced code 71, an empty
stdout and stderr, and only the request log and sample-plan files. A handled
retrieval failure produced code 1, a failure record, seal, receipt and
stderr. These checks exercised the pinned collector's lifecycle with a
mock collection function. The PowerShell relay below is source-reviewed
and has not been executed on Windows. Preserve Attempt 04 in place.

## 1. Offline preflight

Use the founder's existing checkout. The implementation is
`97b743f8cb9a9e2ce307b63513c0b02160d95e79`; fetch it separately if absent.
This preflight resolves Python directly so the supervisor observes the
collector's PID and exit status rather than the launcher.

```powershell
Set-Location -LiteralPath (Join-Path $HOME 'Agora-CSL-CC02') -ErrorAction Stop
$Commit = '97b743f8cb9a9e2ce307b63513c0b02160d95e79'
$Dirty = git status --porcelain
if ($LASTEXITCODE -ne 0 -or $Dirty) { throw 'Use a clean checkout.' }
git switch --detach $Commit
if ($LASTEXITCODE -ne 0 -or (git rev-parse HEAD) -ne $Commit) { throw 'Checkout pin mismatch.' }

$Hashes = @{
    '.\scripts\csl001_alpaca_probe.py' = '419782790f1ad6b988d6ff80384a5657ac65c709189ff5be431594e208dfe644'
    '.\scripts\csl001_data_probe.py' = '34ded241a51560091a0402f33b10c58b51599897b78b3aced376b1290359871f'
}
foreach ($File in $Hashes.Keys) {
    if ((Get-FileHash -LiteralPath $File -Algorithm SHA256 -ErrorAction Stop).Hash -ne $Hashes[$File]) {
        throw "Source hash mismatch: $File"
    }
}
$Python = py -3.12 -c 'import sys; print(sys.executable)'
if ($LASTEXITCODE -ne 0 -or -not $Python -or -not (Test-Path -LiteralPath $Python -PathType Leaf)) {
    throw 'Could not resolve the Python 3.12 executable.'
}
& $Python --version
if ($LASTEXITCODE -ne 0) { throw 'Python check failed.' }
& $Python -B -m unittest discover -s tests -v
if ($LASTEXITCODE -ne 0) { throw 'Synthetic tests failed.' }
$Probe = (Resolve-Path -LiteralPath '.\scripts\csl001_alpaca_probe.py').Path
$End = '2026-11-30T00:00:00Z'
$PlanJson = & $Python -B $Probe --end $End --days 90 --quote-samples 2000
if ($LASTEXITCODE -ne 0) { throw 'Offline plan failed.' }
$Plan = $PlanJson | ConvertFrom-Json -ErrorAction Stop
if ($Plan.status -ne 'planned' -or $Plan.report_version -ne 5 -or
    $Plan.window.quote_samples -ne 2000 -or
    $Plan.window.sample_closes_sha256 -ne '1afb74e15bc99fd26977a8a0955cd57c0243e75a671d11c8507454e9e4776ed8') {
    throw 'Frozen plan mismatch.'
}
$PlanJson
```

## 2. Supervise Attempt 05 after separate release

Use the same PowerShell session as preflight. Collection writes to
`$HOME\CSL001-Alpaca-Evidence\run-01-attempt-05`. The supervisor records
lifecycle events and streams in the sibling
`run-01-attempt-05.supervisor` directory. Neither directory may already exist.

```powershell
$Root = Join-Path $HOME 'CSL001-Alpaca-Evidence'
$Attempt = Join-Path $Root 'run-01-attempt-05'
$Control = Join-Path $Root 'run-01-attempt-05.supervisor'
if ((Test-Path -LiteralPath $Attempt) -or (Test-Path -LiteralPath $Control)) {
    throw 'Attempt 05 evidence already exists. Preserve it and stop.'
}
New-Item -ItemType Directory -Path $Root -Force -ErrorAction Stop | Out-Null
New-Item -ItemType Directory -Path $Control -ErrorAction Stop | Out-Null
$Stdout = Join-Path $Control 'stdout.txt'
$Stderr = Join-Path $Control 'stderr.txt'
$Journal = Join-Path $Control 'lifecycle.jsonl'
function Write-Lifecycle($Record) {
    $Record['observed_utc'] = [DateTimeOffset]::UtcNow.ToString('o')
    $Record | ConvertTo-Json -Compress -Depth 5 |
        Add-Content -LiteralPath $Journal -Encoding UTF8 -ErrorAction Stop
}
Write-Lifecycle ([ordered]@{
    event = 'launch_intent'; supervisor_pid = $PID; implementation = $Commit
    python = $Python; script = $Probe; output = $Attempt
    end_utc = $End; days = 90; quote_samples = 2000
})

# Windows paths cannot contain double quotes. Quote the two paths for
# Start-Process, which joins ArgumentList into a native command line.
$Arguments = '-u -B "{0}" --end {1} --days 90 --quote-samples 2000 --request --output "{2}"' -f $Probe, $End, $Attempt
$Child = $null
$WaitCompleted = $false
try {
    $Child = Start-Process -FilePath $Python -ArgumentList $Arguments -NoNewWindow -PassThru `
        -WorkingDirectory (Get-Location).Path -RedirectStandardOutput $Stdout `
        -RedirectStandardError $Stderr -ErrorAction Stop
    Write-Lifecycle ([ordered]@{ event = 'child_started'; child_pid = $Child.Id })
    while (-not $Child.WaitForExit(1000)) {}
    $WaitCompleted = $true
} catch {
    Write-Lifecycle ([ordered]@{ event = 'supervisor_error'; message = $_.Exception.Message })
    throw
} finally {
    $Exited = $null -ne $Child -and $Child.HasExited
    $Code = $null
    $Hex = $null
    if ($Exited) {
        $Code = $Child.ExitCode
        $Hex = '0x{0:X8}' -f [int]$Code
    }
    $Inventory = [ordered]@{}
    foreach ($Name in @('report.json', 'failure.json', 'seal.json', 'requests.jsonl', 'sample-closes.json')) {
        $Inventory[$Name] = Test-Path -LiteralPath (Join-Path $Attempt $Name) -PathType Leaf
    }
    $State = if ($null -eq $Child) { 'LAUNCH_NOT_CONFIRMED' }
        elseif (-not $Exited) { 'CHILD_EXIT_NOT_OBSERVED' }
        elseif ($Inventory['seal.json'] -and $Code -eq 0 -and $Inventory['report.json'] -and -not $Inventory['failure.json']) {
            'COLLECTION_CANDIDATE_PENDING_VERIFICATION'
        } elseif ($Inventory['seal.json'] -and $Code -eq 1 -and $Inventory['failure.json']) {
            'HANDLED_FAILURE_CANDIDATE_PENDING_VERIFICATION'
        } else { 'INCOMPLETE_OR_INCONSISTENT' }
    Write-Lifecycle ([ordered]@{
        event = 'supervisor_terminal_observation'; state = $State
        wait_completed = $WaitCompleted
        child_pid = if ($null -ne $Child) { $Child.Id } else { $null }
        exit_code = $Code; exit_code_hex = $Hex; files = $Inventory
    })
}
Get-Content -LiteralPath $Journal
```

## 3. Classify and return evidence

A process exit code is operational evidence. Read stdout for the collector
receipt and record its seal digest with independent custody. Verify the
snapshot offline with the independently held digest:

```powershell
$Anchor = '<Attempt 05 digest from independent custody>'
& $Python -B $Probe --verify-snapshot $Attempt --expected-seal-sha256 $Anchor
if ($LASTEXITCODE -ne 0) { throw 'Attempt 05 seal verification failed. Preserve the artifacts.' }
```

A consistent collected report, receipt, exit code 0 and verified seal can
enter canonical review. A consistent failure record, receipt, exit code 1
and verified seal is a handled failure. Missing or inconsistent terminal
evidence stays incomplete. When the supervisor's terminal record is absent,
the exit code is unknown. If the supervisor stopped observing the child,
record the interruption and process observations separately. The wrapper
never stops or relaunches the child and never creates a collector seal.
Session or machine termination can also stop the wrapper.

Return the preflight result, both directories' paths, `lifecycle.jsonl`,
`stdout.txt`, `stderr.txt`, observed exit code and any collector report or
failure record through GPT. Include receipt, independent custody reference
and verification output when available. For an incomplete run, also return
the last complete request-log row and relevant Windows process or event-log
observations if available. Retain raw responses and all partial artifacts
outside the repository. No rerun or promotion is authorized by these commands.
