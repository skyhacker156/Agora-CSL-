# OA-03 reconciliation: Codex transport implementation vs OA3-C1 to OA3-C12

**Operation:** SUBUTAI SUB-012A. **Activation: NONE.** **Formal feasibility: UNVERIFIED.**
**Controlling requirement:** `pilot/FEASIBILITY_AMENDMENT_OA-03.md` v1 (Claude `f82c644`).
**Status: NOT ACCEPTED. No pin is granted.** The corrected Codex implementation requested in SUB-012A §II **had not been published** when this was written (remote checked: `codex/csl001-sub012-transport` head `3efde61`). This reconciliation therefore classifies the **pre-correction** commit, so the gaps are explicit. It is **re-run in full against the corrected commit** once that is published.

## Commit reviewed

| Item | Value |
|---|---|
| Implementation | `73b3c94572170586aec8877f36d64c3d634013bc` (handoff `3efde615…`) |
| `report_version` | 4 (unchanged) |
| LF SHA-256 `csl001_alpaca_probe.py` | `69070e31f2dee9f19e7d9bd4ddfa1c682ea3b9bc290609c19a79d9bf06f3ab3f` (recorded for identification only; **not pinned**) |
| LF SHA-256 `csl001_data_probe.py` | `34ded241…871f` (unchanged) |
| Change from `dc72c7e` | Transport only: `MAX_REQUEST_ATTEMPTS = 2`; `SOCKET_TIMEOUT_SECONDS = 10`; `TIMEOUT_BACKOFF_SECONDS = 2`; `is_timeout()` for open and read; read retry only when HTTP 200; 429 handling bounded by the same attempt limit; `transport` records the three constants. Measurement, sampling, pagination limits and integrity checks unchanged (diff by Claude) |
| Tests added | `test_recovers_open_and_read_timeouts_with_exact_page_token`, `test_retry_exhaustion_seals_failed_market_run`, `test_permanent_errors_and_global_budget_do_not_retry` |

## Classification

| ID | Requirement (OA-03) | `73b3c94` | Classification |
|---|---|---|---|
| OA3-C1 | Retry only transient faults: connection and read timeouts, socket reset or refusal, HTTP 500/502/503/504; 429 bounded; never retry permanent refusals | Timeouts (open, and read when HTTP 200) are retried. **Resets and refusals are not retried. HTTP 500/502/503/504 are not retried.** 429 is bounded. 403 and other permanent errors are not retried | **PARTIAL: deviation** (reset/refusal and 5xx missing) |
| OA3-C2 | At most 4 attempts; deterministic 2/4/8 s backoff (cap 30 s) | **2 attempts; fixed 2 s backoff** | **NOT MET: deviation** |
| OA3-C3 | Every attempt in the 8,500 budget and logged with logical request id, attempt number, error class and timing; budget checked before each attempt | Budget checked before each attempt; every attempt increments `requests` and is logged with `attempt`, `stage`, `timeout`, `error` and backoff. **No explicit logical-request id** (inferable only from URL plus attempt sequence) | **PARTIAL: deviation** (logical-request identity) |
| OA3-C4 | Same URL and `page_token` on retry; token advances only after a valid 200; page appended once | Retry loops inside `get(url)` with the identical URL. `fetch_rows` advances the token only after a successful body. The body is returned only on success. A test covers an exact page token | **MET** (source and test) |
| OA3-C5 | Partial body discarded; never parsed or counted | A read failure happens before any response file is written; only complete bodies are written and returned | **MET** (source) |
| OA3-C6 | Fail closed after exhaustion; failure sealed | `RetrievalError` after the last attempt leads to a failed, sealed run (test) | **MET** |
| OA3-C7 | No circumvention | Same host and request; no header changes | **MET** |
| OA3-C8 | Tests (a) to (i) | (a) open timeout then success ✓; (b) read timeout then success ✓ (counted once by construction); (c) 503 then success ✗ (not implemented); (d) exhaustion sealed ✓; (e) 403 not retried ✓; (f) global budget ✓; (g) mid-pagination continuity: partly (exact token test); (h) per-attempt log: partly; (i) existing suite: not verified by Claude for this commit | **PARTIAL** |
| OA3-C9 | Replay compatible, or explicit rejection | The SUB-005 replay and SUB-006 diagnostic are hard-coded to attempt 2's seal and its 403-terminated log, so they reject other snapshots. **No general handling** of logs with failed-attempt (file-less) entries | **PARTIAL: acceptable only if documented as explicit rejection.** A future evaluator must handle or reject retry entries |
| OA3-C10 | `report_version` bump (5 proposed) or explicit justification and Claude mapping; pins; Windows preflight | **`report_version` stays 4** while `transport` gains `max_request_attempts`, `socket_timeout_seconds` and `timeout_backoff_seconds`. No compatibility justification published | **NOT MET: deviation** (SUB-012A prefers 5) |
| OA3-C11 | Resource and backoff budget statement; no completion guarantee | Handoff states every attempt consumes the 8,500 budget. **No worst-case wall-time or backoff statement found** | **NOT MET** |
| OA3-C12 | Complete abort-path inventory | **Not published** | **NOT MET** |

## Summary of deviations (for Codex's correction)

1. Attempts 2 → **4**, and backoff 2 s fixed → **2/4/8 s** (C2).
2. Add **reset/refusal** and **HTTP 500/502/503/504** recovery, with a 503 test (C1, C8c).
3. Add an explicit **logical-request id** to every attempt log line (C3).
4. **`report_version` 5**, or a written justification for keeping 4 plus a field list for Claude to map (C10).
5. **Resource statement:** worst-case added wall time. For example, if every logical request used 4 attempts with 2+4+8 = 14 s of backoff, the 8,500 cap would allow only about 2,125 logical requests, roughly the expected total. The statement must show how the cap and backoff interact, and that **no completion is guaranteed** (C11).
6. **Abort-path inventory** for every in-run raise site (C12; Claude counted about 20 at `dc72c7e`).
7. Document C9 as explicit rejection, or add retry-aware log handling for future replays.

## Unchanged

Every rev 5 threshold; FD17 (PR-6 = 0); OA-01 limits; OA-02 fee semantics; sampling and windows; integrity checks; the three failed attempts (seals `299b90bb…`, `2428a2ac…`, `4ba17734…`). No partial snapshot is promoted.
