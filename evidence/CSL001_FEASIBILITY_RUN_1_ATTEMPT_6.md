# CSL-001 feasibility Run 01, attempt 6: first completed collection candidate

**Operation:** SUBUTAI SUB-016. **Activation: NONE.**
**Formal feasibility: UNVERIFIED. No PASS is declared by this record.**
**Classification:** **COLLECTED: CANONICAL CANDIDATE.** Not yet Run 1 of record.
**Canonical acceptance is conditional** on:
1. offline seal verification against the anchored digest: **DONE for the original and the backup (SUB-016A, §1a)**;
2. a second independent custody anchor for the digest: **outstanding unless the founder confirms it (§6)**;
3. reconciliation of the supervisor discrepancy (§4): **pending; no Codex publication found as of `10d1a8a` + SUB-016A**;
4. GPT's canonical-acceptance reconciliation: **pending**.

This file is **external anchor location (1)** for the seal digest (rev 5 §4a). Raw market data is not committed.

## 1. Identity and custody (as reported by the founder in SUB-016; CLAIM_BASIS OBSERVED by the founder)

| Item | Value |
|---|---|
| Collection engine | `97b743f8cb9a9e2ce307b63513c0b02160d95e79`, report_version 5. `csl001_alpaca_probe.py` LF SHA-256 `419782790f1ad6b988d6ff80384a5657ac65c709189ff5be431594e208dfe644`; `csl001_data_probe.py` `34ded241a51560091a0402f33b10c58b51599897b78b3aced376b1290359871f` (both verified by Claude from the commit) |
| Supervisor | Inline PowerShell relay, Codex `c3ff4d3629b6b47afe849e4e49b6e80a8dd4c465`, `execution/CSL001_FEASIBILITY_SUB015_SUPERVISOR.md` (SHA-256 `f2a3ee896bf67579bc509b59257b1ba56bfe40ae2da0fc20c62bff6cbe5e6390`). **Engine files on that branch are byte-identical to `97b743f`** (verified by Claude). The handoff was written for attempt 5 paths; the paths used for attempt 6 were not relayed to Claude |
| Start UTC | **2026-12-01T05:25:04Z** |
| **Reported `seal_sha256`** | **`bbe6a85c958df8f52377f53c0370104d643671f50a97ab1cf04d8551837b74e5`** |
| Seal verification (`--verify-snapshot --expected-seal-sha256`) | **Matched, original and backup** (§1a) |
| Second anchor location (the digest, held independently) | **Not confirmed** (§6) |
| Second copy of the sealed directory | **Done:** `$HOME\CSL001-Evidence-Backup\run-01-attempt-06`, verified (§1a). Note: same machine and user profile as the original; see §7 |
| `window.sample_closes_sha256` | **Matched** the frozen `1afb74e15bc99fd26977a8a0955cd57c0243e75a671d11c8507454e9e4776ed8` (collector receipt, SUB-016A) |
| `implementation_sha256` in report | **Both matched** the hashes above (collector receipt, SUB-016A) |

### 1a. Offline seal verification (SUB-016A; CLAIM_BASIS OBSERVED by the founder; EVIDENCE_LIFECYCLE REPRODUCED: two copies independently verify against one digest)

| Copy | Path | `snapshot_status` | `verification` | Verification exit code |
|---|---|---|---|---|
| Original | `$HOME\CSL001-Alpaca-Evidence\run-01-attempt-06` | `collected` | `matched_external_digest` | 0 |
| Backup | `$HOME\CSL001-Evidence-Backup\run-01-attempt-06` | `collected` | `matched_external_digest` | 0 |

Both copies were checked against seal `bbe6a85c958df8f52377f53c0370104d643671f50a97ab1cf04d8551837b74e5`. This meets rev 5 PR-6(a) for Run 1, subject to the digest's custody (§6).

**Exit codes are kept separate.** The verification exit code (0) belongs to the later `--verify-snapshot` process. **It is not the collection process's exit code.** That stays **UNKNOWN** (§4).
| Collector status | `collected`; `report.json` and `seal.json` present; `failure.json` absent |

## 2. Reported collection metrics (CLAIM_BASIS COMPUTED by the collector, relayed; EVIDENCE_LIFECYCLE COMPUTED, **not reproduced**)

| Metric | Reported | Rev 5 requirement | Note |
|---|---|---|---|
| HTTP requests / logical requests | 2,380 / 2,380 | ≤ 8,500 global (OA-01) | No retry attempt was needed (OA-03 retry path not exercised) |
| Collection wall time | 909.625 s | OA-03 ceiling 29,750 s | |
| Bars | 25,910 of 25,920 (missing 10; share 0.0386%) | PR-4: `missing_share` ≤ 0.05, plus three further sub-conditions | Other PR-4 sub-fields not relayed |
| Defective bar rows | 0 | PR-4 `raw_defective_rows` ≤ 26; PR-8 `timestamp_defective_rows` ≤ 26 | **Which field "zero defective bar rows" refers to is not stated**; both must be read from the report |
| Sampled quote rows | 1,041,783 | — | |
| Quote-window retrieval | 99.85% | PR-2 `returned_share` ≥ 0.99 | |
| Valid prevailing quote at λ = 10 s | 97.65% | PR-5 coverage ≥ 0.95 | |
| Median spread at λ = 10 s | 2.67521448 bps | PR-5 p50 ≤ 25 bps | |
| Fee endpoint | HTTP 403, isolated (OA-02) | PR-7 via manual browser capture | **PR-7 UNVERIFIED** |

### 2a. Full receipt fields beside the rev 5 thresholds (SUB-016A)

CLAIM_BASIS: OBSERVED by the founder from the receipt of the verified snapshot; **not reproduced by Claude**.

| Req | Field | Value | Threshold | Value inside threshold? |
|---|---|---|---|---|
| PR-1 | `history.bars.age_days_at_end` / `history.quotes.age_days_at_end` | 2158.75 / 1362.595599 (order as relayed; assumed bars then quotes) | both ≥ 120 | Yes |
| PR-1 | `bars.longest_missing_slots` | 1 | ≤ 288 | Yes |
| PR-1 | `quotes.largest_gap_between_observations_seconds` | 7600.962706 | ≤ 86,400 | Yes |
| PR-2 | `quotes.returned_share` | 0.9985 (relayed as 99.85%) | ≥ 0.99 | Yes |
| PR-3 | `status`; request log retained | `collected`; `requests.jsonl` inside the sealed directory | `collected` and log retained | Yes (log retention follows from the seal manifest; the presence of `requests.jsonl` in the manifest is not separately relayed) |
| PR-4 | `bars.missing_share` | 0.000386 (DERIVED: 10 / 25,920; field value not relayed) | ≤ 0.05 | Yes |
| PR-4 | `bars.days_over_20pct_missing` | 0 | ≤ 3 | Yes |
| PR-4 | `bars.missing_runs_over_12` | 0 | ≤ 3 | Yes |
| PR-4 | `bars.raw_defective_rows` | 0 | ≤ 26 | Yes |
| PR-4b | `bars.quote_derived_share` / `bars.majority_derived_share` | 0.15349285989965264 / 0.017702200185931206 | both ≤ 0.50 | Yes |
| PR-4b | `bars.complete_12_bar_windows` | 25,816 | > 0 | Yes |
| PR-5 | coverage / spread p50 at λ = 10 s | 0.9765 / 2.67521448 bps | ≥ 0.95 / ≤ 25 bps | Yes |
| PR-6 | revision comparison | — | Run 2 required | **Not assessable** (PR-6(a) met; (b)–(e) need Run 2) |
| PR-7 | fee provenance | 403 isolated (OA-02) | manual browser capture | **UNVERIFIED** |
| PR-8 | `quotes.ordering_violations` / `bars.timestamp_defective_rows` | 0 / 0 | = 0 / ≤ 26 | Yes |

**Status:**
- Every Run 1 value relayed for PR-1 to PR-5 and PR-8 lies inside its threshold.
- **No requirement is declared PASS by this record.** Requirement outcomes are set at GPT's canonical-acceptance reconciliation.
- **Formal feasibility stays UNVERIFIED** while PR-6 (Run 2) and PR-7 are open.
- **Zero retries** (Gemini, SUB-016A): no drift was introduced by retries in this collection. This does not establish that the upstream snapshot is immutable. That remains a recorded limitation (SUB-014).

## 3. Status against the previous attempts

| Attempt | Engine | Outcome | Record |
|---|---|---|---|
| 1 | `87bd46c` era | FAILED (handled), sealed | `CSL001_FEASIBILITY_RUN_1.md` |
| 2 | — | FAILED (handled), sealed, verified | `CSL001_FEASIBILITY_RUN_1_ATTEMPT_2.md` |
| 3 | `dc72c7e` | FAILED (handled; socket timeout, CX-17), sealed | `CSL001_FEASIBILITY_RUN_1_ATTEMPT_3.md` |
| 4 | `97b743f` | INCOMPLETE / UNSEALED (abrupt termination) | `CSL001_FEASIBILITY_RUN_1_ATTEMPT_4.md` |
| 5 | `97b743f` + supervisor | Ended by window closure (founder-reported) | `CSL001_FEASIBILITY_RUN_1_ATTEMPT_5.md` |
| **6** | **`97b743f` + supervisor** | **COLLECTED: canonical candidate** | this file |

Attempt 6 is the **first attempt to complete collection with a seal**. By OA-01 §4 and OA-03 §4 it becomes Run 1 of record **once the acceptance conditions above are met**. That rule is mechanical: there was no choice among completed runs. Attempts 1–5 stay preserved as they are.

## 4. Supervisor discrepancy

**Observed (as relayed):** `wait_completed = true`, `exit_code = null`, `exit_code_hex = 0x00000000`, `state = INCOMPLETE_OR_INCONSISTENT`, with report and seal present and the failure record absent.

**How the relay produces this state (CLAIM_BASIS DERIVED by source review of `c3ff4d3`; not executed on Windows; confirmation is Codex's SUB-016 assignment):**

1. `$Code = $Child.ExitCode` returned `$null` although `HasExited` was true. A known behaviour of `Start-Process -PassThru` in Windows PowerShell is that `ExitCode` can come back empty when nothing touched the process handle while the child was running. The usual remedy is to read `$Child.Handle` right after start. *Hypothesis, UNVERIFIED for this run.*
2. `'0x{0:X8}' -f [int]$Code` turns `$null` into `0`. So **`exit_code_hex = 0x00000000` is a formatting artifact of a null value, not an observed exit code of 0.**
3. The state rule requires `$Code -eq 0`, and `$null -eq 0` is false. So with report, seal and no failure present, the rule falls through to `INCOMPLETE_OR_INCONSISTENT`.

**Interpretation for custody:**
- **Recorded value: collector exit code = UNKNOWN** (SUB-016A). The verification exit code (0, §1a) is never substituted for it.
- The process exit code is **unknown**. It is neither 0 nor nonzero, and must not be recorded as 0.
- The supervisor's state label is the result of its classification rule meeting a null exit code. It is **not independent evidence of collector failure**.
- Whether the null is an **observation defect** (supervisor) rather than a **collector defect** is the open question for Codex. The collector's own terminal artifacts point toward an observation defect: status `collected`, `report.json` and `seal.json` present, no `failure.json`, and a printed seal digest. That is what the collector writes only after `seal()` returns (`main`, lines 630–635 and 643). The stdout receipt and offline seal verification are the decisive collector-side evidence.
- **The pinned collection engine must not change** to resolve this (SUB-016). Any fix belongs in the supervisor relay and would apply to Run 2's supervision only. It does not alter attempt 6's evidence.

## 5. Mandatory interval and Run 2

| Item | Value |
|---|---|
| Earliest Run 2 start (≥ 24 h after Run 1 start; rev 5 §4 and the probe's own precheck) | **2026-12-02T05:25:04Z** (00:25:04 America/New_York) |
| Run 2 configuration | Same commit `97b743f`, same `--end 2026-11-30T00:00:00Z`, `--days 90`, `--quote-samples 2000`, `--revision-of <attempt 6 directory> --expected-seal-sha256 bbe6a85c…74e5` (rev 5 PR-6(b)) |
| Release | **GPT only, after the interval and after canonical acceptance of attempt 6.** Not released |

## 6. Second digest custody: instructions (outstanding unless the founder confirms)

**Why it matters.** Rev 5 §4a requires the seal digest to be held in **at least two independent places** before any further use.
- **Place 1** is this commit.
- **Place 2** must not depend on this repository or on the machine that holds the snapshot.

The backup directory is a **second copy of the data**. It does not count as a second **digest anchor**: it sits on the same machine and profile, and its own `seal.json` is not an external anchor.

**Do once, then report "anchor 2 recorded: <location>, <UTC time>" to GPT:**

1. Copy this exact line, without retyping it:
   `CSL-001 Run01 attempt06 seal_sha256 bbe6a85c958df8f52377f53c0370104d643671f50a97ab1cf04d8551837b74e5 start 2026-12-01T05:25:04Z engine 97b743f8cb9a9e2ce307b63513c0b02160d95e79`
2. Put it somewhere that is outside this repository, outside the evidence machine, and timestamped by a third party. Pick one, for example:
   - an email to yourself;
   - a note in a cloud account other than the backup's;
   - a printed and dated page.
3. **Compare character by character** what you stored with the digest printed in the original collector stdout receipt (`stdout.txt` in the attempt 6 `.supervisor` directory). Do not compare it with this file.
4. **Recommended:** copy the sealed directory to storage off the machine (an external drive or a cloud drive). Both current copies sit under the same `$HOME`, so one disk or profile failure would lose both. Then run `--verify-snapshot` on that copy with the digest **taken from anchor 2**.

**Do not:**
- edit, re-seal or re-run anything in the attempt 6 directories;
- commit raw data;
- start Run 2 (not authorized; earliest 2026-12-02T05:25:04Z, and only on GPT's release).

## 7. Preserved unchanged

- Rev 5 (`ec4cdb5`, bytes unchanged) and every threshold.
- FD17 (PR-6 = 0 changed canonical days).
- OA-01 v2, OA-02 v2, OA-03 v2 technical closure.
- Attempts 1–5.
- PR-7 UNVERIFIED; FD18 OPEN.
