# CSL-001 feasibility Run 01, attempt 4: INCOMPLETE / UNSEALED

**Operation:** SUBUTAI SUB-015. **Activation: NONE.** **Formal feasibility: UNVERIFIED.**
**Classification:** **INCOMPLETE / UNSEALED.** **Root cause: UNVERIFIED.**
**Canonical status:** **none.** Not Run 1 of record, not a FAILED attempt of record, and never to be promoted in whole or in part.

## 1. Observation (as relayed by the founder in SUB-015; CLAIM_BASIS OBSERVED by the founder, not by Claude)

| Item | Value |
|---|---|
| Implementation | `97b743f8cb9a9e2ce307b63513c0b02160d95e79` (report_version 5); `scripts/csl001_alpaca_probe.py` LF SHA-256 `419782790f1ad6b988d6ff80384a5657ac65c709189ff5be431594e208dfe644` (verified by Claude from the commit) |
| Release | GPT (SUB-014: attempt 4 release stands) |
| Last recorded request | **1152** (of the 8,500 global cap) |
| Last recorded HTTP status | **200** |
| Last activity | **2026-12-01T05:03:13Z** |
| `report.json` | **Absent** |
| `failure.json` | **Absent** |
| Receipt / stdout seal digest | **Absent** |
| stderr | **Empty** |
| Matching Python process | **None detected** |
| Output directory contents | **Not inventoried in the repository** (raw data is not committed) |

## 2. Abrupt termination versus a handled retrieval failure

| | **Handled failure (attempts 1–3)** | **Abrupt termination (attempt 4)** |
|---|---|---|
| Terminal artifact | `failure.json` with status `failed` and an error string | None |
| Seal | `seal()` runs; seal digest printed to stdout and anchored in two places | No seal; no digest to anchor |
| Verifiable offline | Yes (`--verify-snapshot --expected-seal-sha256`) | **No.** Nothing to verify against; the directory's integrity cannot be established by the implementation's own mechanism |
| Cause known | Yes, from the error string and attempt log (for example CX-17 socket timeout) | **No** |
| Status of record | FAILED attempt, preserved, counted in attempt history | INCOMPLETE / UNSEALED attempt, preserved, counted in attempt history, **no PASS, FAIL or threshold statement possible** |
| Rev 5 "a completed run with a FAIL is never rerun" | Not triggered (collection failed before any threshold computation) | Not triggered (no completed run) |
| Becomes Run 1 of record | No | **No.** Run 1 of record is the first attempt that **completes** collection with a seal (OA-01 §4; OA-03 §4) |

**Anticipated in the handoff (DOCUMENTED):** the OA-03 abort inventory (`9ccb0a5`, `execution/CSL001_FEASIBILITY_SUB012A.md`, storage/seal row) states that "storage failure or abrupt termination can leave incomplete evidence, which cannot be promoted." Attempt 4 is that case. OA-03 C1–C12 covered **handled** paths; it did not claim coverage of termination outside the Python handler.

## 3. What the code establishes about the termination path (CLAIM_BASIS DERIVED from `97b743f`; root cause still UNVERIFIED; full analysis is Codex's SUB-015 assignment)

1. **Request 1152 completed.** `Transport` writes an attempt-log entry only after `retrieve` returns or raises (lines 119–138). A logged status of 200 for request 1152 means that response was fully read and logged. Termination happened afterwards: during processing of that page, a storage write, the inter-request pause, or while request 1153 was in flight (an in-flight request leaves no log entry until it returns or times out).
2. **The outer handler covers a fixed list of exceptions** (line 636): `ValueError` (including `RetrievalError` and JSON errors), `OSError`, `URLError`, `KeyError`, `TypeError`, `KeyboardInterrupt`. Any other Python exception (for example `MemoryError`, `RecursionError`, `AttributeError`, `IndexError`, `ArithmeticError`, an `HTTPException` raised outside `retrieve`) would bypass failure sealing, **but** Python would normally print a traceback to stderr.
3. **Empty stderr therefore points away from an uncaught Python exception**, *if* stderr was redirected to the file that was inspected for this run (to be confirmed by the founder). Paths that end a Windows Python process with no traceback and no handler include:
   - closing the console window;
   - logoff, shutdown or a restart (including a Windows Update restart);
   - `taskkill /F` or Task Manager;
   - Ctrl+Break, which by default terminates without raising `KeyboardInterrupt`;
   - a native crash of the interpreter;
   - power loss.

   These are candidates, **not findings**.
4. **System sleep does not by itself end the process.** A resumed process would continue or later log a timeout, so sleep alone does not match "no process."

**Cheap read-only evidence that could narrow the cause (the founder's choice; no market-data request):**
- Windows Event Viewer around 05:03Z (00:03 local):
  - System log: Kernel-Power 41, EventLog 6006/6008, User32 1074 (shutdown or restart initiator), Windows Update restart events;
  - Application log: Application Error 1000 or Windows Error Reporting 1001 for `python.exe`.
- How the run was launched: console type, whether stdout and stderr were redirected, and whether the window was still open.

## 4. Preservation instructions (artifacts stay noncanonical)

1. **Do not modify, delete, rename or re-seal** the attempt 4 output directory. Do not run the probe against it. `--verify-snapshot` is inapplicable because no anchored digest exists.
2. **Record a custody inventory outside the probe:** a list of every file with size and SHA-256, plus a SHA-256 of that list, written to two locations as for earlier seals. Label it **"post-termination custody inventory — not a probe seal."** This fixes the bytes as found. It does not certify completeness or integrity of collection.
3. Keep a read-only second copy.
4. **Do not resume from it, and do not merge its pages into any later run** (no resumable collection: SUB-015; no partial-snapshot promotion).
5. Its attempt log may be **read** for diagnostics, for example the request timing near the end. Any numbers taken from it stay diagnostic and are never feasibility evidence.

## 5. Preserved unchanged

- Feasibility requirements rev 5 (`ec4cdb5`, bytes unchanged) and every threshold PR-1 to PR-8.
- FD17 (PR-6 = 0 changed canonical days).
- OA-01 v2, OA-02 v2, and **OA-03 v2 technical closure**. Attempt 4 is outside OA-03's handled-path scope; it is not a transport defect, and no OA-03 condition is reopened by this record.
- Attempts 1–3 and their seals.
- FD18 OPEN.

## 6. Next attempt

Attempt 5 requires:
- GPT's determination of the minimum correction (SUB-015). This may be an external supervisor recording start, exit code, interruption and terminal state without touching acquisition logic, per Codex's assessment.
- Reconciliation by Claude of any changed implementation.
- A separate execution release.

Until then: **no market-data requests.** Run 1 of record remains the first attempt that completes collection with a seal.
