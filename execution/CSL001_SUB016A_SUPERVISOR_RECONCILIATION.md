# SUB-016A | Attempt 06 supervisor reconciliation

Activation: NONE. Collector pin:
`97b743f8cb9a9e2ce307b63513c0b02160d95e79`. This is a publication of the
SUB-016 investigation. It does not change the supervisor used for Attempt 06,
the collector, or either verified snapshot.

## Disposition

| Evidence | Disposition |
| --- | --- |
| Original supervisor journal | Preserve `wait_completed = true`, `exit_code = null`, `exit_code_hex = 0x00000000`, and `state = INCOMPLETE_OR_INCONSISTENT` verbatim. The original collector exit code is **UNKNOWN**. |
| Original and backup snapshots | Founder reports both returned `snapshot_status = collected` and `verification = matched_external_digest` with offline verification exit code 0. The verifier's exit code belongs to the verification process. |
| Collector receipt | Founder reports the receipt confirms both implementation hashes and the frozen sample hash. |
| Canonical acceptance | Pending GPT custody and reconciliation. Formal feasibility and PR-7 remain **UNVERIFIED**. FD18 remains **OPEN**. |

Both founder-reported verifications used seal SHA-256
`bbe6a85c958df8f52377f53c0370104d643671f50a97ab1cf04d8551837b74e5`.
The reported paths were `$HOME\CSL001-Alpaca-Evidence\run-01-attempt-06`
and `$HOME\CSL001-Evidence-Backup\run-01-attempt-06`.

## Source-level finding

**OBSERVED / SOURCE-REVIEWED.** The published supervisor reads
`$Child.ExitCode` and immediately formats `[int]$Code` as hex. In PowerShell,
the integer cast of null yields zero. Its classification uses the original
null value, so the formatted zero and inconsistent-state label agree with
the code. The hexadecimal field does not support an exit-code-zero claim.
This is an observation defect in the supervisor. It does not establish a
collector failure. [Published supervisor](https://github.com/skyhacker156/Agora-CSL-/blob/c3ff4d3629b6b47afe849e4e49b6e80a8dd4c465/execution/CSL001_FEASIBILITY_SUB015_SUPERVISOR.md#L111-L140)

**DERIVED / SOURCE-REVIEWED.** The reviewed Windows PowerShell 7.4 path creates
the child, obtains a PID-backed `Process` object for `-PassThru`, and releases
the creation handle. .NET can wait with a temporary handle. Its `ExitCode`
getter separately requires a retained process handle. PowerShell can surface
the getter exception as null. This explains how a completed wait and
a missing exit code can coexist. The exact runtime and underlying getter
exception on the founder's host were not captured. [Windows launch path](https://github.com/PowerShell/PowerShell/blob/v7.4.0/src/Microsoft.PowerShell.Commands.Management/commands/management/Process.cs#L2115-L2135) · [.NET wait](https://github.com/dotnet/runtime/blob/v8.0.0/src/libraries/System.Diagnostics.Process/src/System/Diagnostics/Process.Windows.cs#L162-L186) · [.NET exit-code check](https://github.com/dotnet/runtime/blob/v8.0.0/src/libraries/System.Diagnostics.Process/src/System/Diagnostics/Process.cs#L992-L1003) · [PowerShell getter handling](https://github.com/PowerShell/PowerShell/blob/v7.4.0/src/System.Management.Automation/engine/runtime/Binding/Binders.cs#L5578-L5585)

**Exposure.** Codex inspected the pinned source and the founder's reported
observations. It did not inspect the actual Windows process object, terminal
journal, receipt, or snapshot bytes. The two seal checks are founder-executed
and founder-reported. They are not independent Codex verification.

## Synthetic evidence and Windows reproduction

The prior SUB-015 Linux subprocess fixture ran the pinned collector with a
mock collector function that logged an HTTP 200. A forced exit returned 71
with empty stdout and stderr, leaving only sample-plan and request-log
files. A handled retrieval error returned 1 with a failure record, seal,
receipt and stderr. That test distinguishes lifecycle paths. It does not
reproduce the Windows process-handle behavior.

The following offline PowerShell fixture is prepared for Windows. It
executes synthetic Python children only. The null-formatting case is
deterministic. The handle-less observation may vary with the host runtime.
The retained-handle cases should capture the known codes 0 and 23.

```powershell
$PSVersionTable
[System.Environment]::Version
$Python = py -3.12 -c 'import sys; print(sys.executable)'
if ($LASTEXITCODE -ne 0 -or -not $Python) { throw 'Python 3.12 is unavailable.' }

$Root = Join-Path ([System.IO.Path]::GetTempPath()) ('CSL001-SUB016A-' + [guid]::NewGuid())
New-Item -ItemType Directory -Path $Root -ErrorAction Stop | Out-Null
$Fixture = Join-Path $Root 'synthetic_exit.py'
@'
import sys
import time
from pathlib import Path

gate = Path(sys.argv[1])
deadline = time.monotonic() + 15
while not gate.exists() and time.monotonic() < deadline:
    time.sleep(0.05)
if not gate.exists():
    raise SystemExit(99)
raise SystemExit(int(sys.argv[2]))
'@ | Set-Content -LiteralPath $Fixture -Encoding ASCII -ErrorAction Stop

$Unknown = $null
[ordered]@{
    case = 'legacy_null_cast'; exit_code = $Unknown
    exit_code_hex = '0x{0:X8}' -f [int]$Unknown
} | ConvertTo-Json -Compress

foreach ($Case in @(
    @{ name = 'legacy'; retain = $false; expected = 23 },
    @{ name = 'retained-zero'; retain = $true; expected = 0 },
    @{ name = 'retained-nonzero'; retain = $true; expected = 23 }
)) {
    $Gate = Join-Path $Root ($Case.name + '.gate')
    $ArgsText = '"{0}" "{1}" {2}' -f $Fixture, $Gate, $Case.expected
    $Child = Start-Process -FilePath $Python -ArgumentList $ArgsText -NoNewWindow -PassThru `
        -RedirectStandardOutput (Join-Path $Root ($Case.name + '.out')) `
        -RedirectStandardError (Join-Path $Root ($Case.name + '.err')) -ErrorAction Stop
    $GetterError = $null
    $Code = $null
    try {
        if ($Case.retain) {
            $Handle = [System.Diagnostics.Process].GetProperty('SafeHandle').GetValue($Child)
            if ($null -eq $Handle -or $Handle.IsInvalid) { throw 'Could not retain process handle.' }
        }
        New-Item -ItemType File -Path $Gate -ErrorAction Stop | Out-Null
        while (-not $Child.WaitForExit(1000)) {}
        $Code = [System.Diagnostics.Process].GetProperty('ExitCode').GetValue($Child)
    } catch {
        $GetterError = $_.Exception.GetBaseException().Message
    } finally {
        $Child.Dispose()
    }
    [ordered]@{
        case = $Case.name; expected = $Case.expected; exit_code = $Code
        exit_code_hex = if ($null -ne $Code) { '0x{0:X8}' -f $Code } else { $null }
        getter_error = $GetterError
    } | ConvertTo-Json -Compress
    if ($Case.retain -and ($null -eq $Code -or $Code -ne $Case.expected)) {
        throw ('Synthetic exit-code mismatch: ' + $Case.name)
    }
}
```

## Proposed minimal correction

For a future supervisor revision, retain the child's `SafeHandle` immediately
after launch, validate it, and keep the original process object until the
exit observation is recorded. Use a getter path that surfaces failures
(for example the reflection call in the fixture). Write an explicit
observation error and null code and hex fields if the read fails. Record
wait completion independently. Validate both zero and nonzero synthetic
cases on the same Windows host before relying on that revision. This
proposal has not been applied to any live execution relay.

No Run 02 relay was prepared in SUB-016. No execution is authorized here.
