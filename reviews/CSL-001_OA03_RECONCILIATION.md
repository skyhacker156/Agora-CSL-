# OA-03 reconciliation: corrected Codex implementation vs OA3-C1 to OA3-C12

**Operation:** SUBUTAI SUB-012B. **Activation: NONE.** **Formal feasibility: UNVERIFIED.**
**Controlling requirement:** `pilot/FEASIBILITY_AMENDMENT_OA-03.md` (Claude `f82c644`).
**Supersedes** the pre-correction reconciliation of `73b3c94` (Claude `30618e4`, preserved in git history).
**Result: all 12 criteria MET or MET with documented residuals. Pin recommended for GPT closure.**

## Commit reviewed and pinned

| Item | Value |
|---|---|
| Implementation | **`97b743f8cb9a9e2ce307b63513c0b02160d95e79`** (`codex/csl001-sub012a-oa03`) |
| Handoff and abort inventory | `9ccb0a5bf3e3c4c447dbc1e93df48cc9c09c0de7`: `execution/CSL001_FEASIBILITY_SUB012A.md`. No code change relative to `97b743f` (verified) |
| `report_version` | **5** |
| LF SHA-256 `csl001_alpaca_probe.py` | **`419782790f1ad6b988d6ff80384a5657ac65c709189ff5be431594e208dfe644`** |
| LF SHA-256 `csl001_data_probe.py` | **`34ded241a51560091a0402f33b10c58b51599897b78b3aced376b1290359871f`** (unchanged) |
| Other | `csl001_sub005_replay.py` `df65f241…f1d` (now rejects OA-03 logs); `csl001_sub006_liquidity.py` `e90a1633…00b5` (unchanged) |
| Checks by Claude | Hashes computed from the commit and matching the handoff's preflight table; **34/34 tests** (Linux, Python 3.13.18); the offline plan reproduces `report_version` 5, `status` `planned`, `window.sample_closes_sha256` `1afb74e1…76ed8` and both implementation hashes; the diff shows **no change** to measurement functions, sampling, `LIMIT` or the bar and quote page budgets (OBSERVED / COMPUTED) |
| Windows preflight | **Pending** (founder; GPT conditional acceptance for offline preflight) |

## Classification

| ID | Requirement | Implementation (`97b743f`) | Result |
|---|---|---|---|
| OA3-C1 | Retry only transient faults; never permanent refusals | `socket_error_class()` types timeout, `ConnectionResetError` and `ConnectionRefusedError`, retried at open and at read (read only for HTTP 200 or a retryable 5xx). `RETRYABLE_HTTP_STATUSES = {500, 502, 503, 504}`. 429 is retried with numeric Retry-After 0–30 s (default 2). 4xx, redirects, unlisted statuses, TLS failures and other open or read errors are terminal; a timeout while reading a 403 body is terminal | **MET.** Residuals R1, R2 |
| OA3-C2 | ≤ 4 attempts; deterministic 2/4/8 s | `RETRY_BACKOFF_SECONDS = (2, 4, 8)`; `MAX_REQUEST_ATTEMPTS = 4`. 429 uses its Retry-After value instead of the schedule, sharing the 4-attempt budget | **MET.** Deviation D1, documented and accepted |
| OA3-C3 | Every attempt in the 8,500 budget; logged with logical id, attempt, error class, timing; budget checked first | The budget is checked before each attempt. Each row carries `logical_request`, `request`, `attempt`, URL, UTC start, `elapsed_seconds`, `error_class`, `retry_backoff_seconds`, and status, headers and hash when available. Budget exhaustion during a retry raises an explicit error | **MET** |
| OA3-C4 | Same URL and `page_token`; token advances once after a valid 200; no duplicates | Retry happens inside `get(url)`; `fetch_rows` unchanged. Test: timeout recovery through a middle page with an exact token | **MET** |
| OA3-C5 | Partial body discarded | Read errors are raised before any write; only complete bodies are written or returned | **MET** |
| OA3-C6 | Fail closed after exhaustion | `RetrievalError` after the 4th attempt or at the budget leads to a sealed failed run (test) | **MET** |
| OA3-C7 | No circumvention | Same host and request; no header, host or proxy changes; TLS verification failures are terminal | **MET** |
| OA3-C8 | Tests (a)–(i) | (a) open timeout ✓; (b) read timeout with partial body ✓; (c) 500/502/503/504 ✓; (d) exhaustion sealed ✓; (e) 403 and partial-403 not retried ✓; (f) budget mid-retry (requests 8,499 → 8,500) ✓; (g) middle-page token continuity ✓; (h) `logical_request` sequences asserted ✓; (i) 34/34 ✓ | **MET** |
| OA3-C9 | Replay compatible or explicit rejection | `RecordedMarket` raises "OA-03 request logs are unsupported by the Attempt 02 replay" if any row has `logical_request` (test added). The attempt 2 tools stay scoped to the v3 corpus | **MET (explicit rejection).** Note N1 |
| OA3-C10 | `report_version` bump; pins; Windows preflight | v5; `transport` adds `max_request_attempts`, `socket_timeout_seconds`, `retry_backoff_seconds`, `max_retry_after_seconds`, `logical_requests`. Commit and hashes pinned above. Windows preflight pending | **MET**, preflight pending |
| OA3-C11 | Resource statement; no completion guarantee | Handoff: ≤ 14 s backoff per logical GET (2/4/8), or ≤ 90 s with three 30 s 429s; at most 6,375 retry delays within 8,500 attempts; backoff ceilings 29,750 s (8 h 15 m 50 s) and 191,250 s (53 h 7 m 30 s); explicitly "do not guarantee completion or bound the entire run's duration." **Arithmetic verified by Claude** (6,375 = 8,500 × 3/4; 2,125 × 14 = 29,750; 6,375 × 30 = 191,250) | **MET** |
| OA3-C12 | Complete abort-path inventory | 15 rows covering allowlist, open, read, non-200, attempt and global counters, size limit, JSON and envelope, timestamps, continuation, bar and quote numeric checks, storage and seal, interrupt, prechecks and revision compare. Each is classified transient, integrity or bounded resource/custody. **No integrity check is reclassified as transient** | **MET** (reviewed against Claude's earlier count of ~20 raise sites at `dc72c7e`; all are covered by the rows' scope) |

## Documented deviations and residuals (accepted, not silent)

| ID | Item | Assessment |
|---|---|---|
| D1 | 429 uses Retry-After (0–30 s) instead of the 2/4/8 schedule, and may now be retried up to 3 times (previously once) | Within OA3-C1 ("429 may move under the same retry budget"). Its bound is in C11. Accepted |
| R1 | Incomplete response framing (`http.client.IncompleteRead`) and other non-typed read errors are **terminal**, not retried | Not in OA3-C1's transient list; fails closed. A future amendment could reclassify it if it recurs. Accepted, recorded |
| R2 | Timeout typing relies on `TimeoutError` (including `URLError.reason`). Whether every live TLS read timeout on Windows Python 3.12 surfaces as `TimeoutError` is **UNVERIFIED** on a live network | If one does not, it fails closed, so there is no silent harm. Recorded |
| N1 | The attempt 2 replay and liquidity tools cannot replay an OA-03 run. A future evaluator for runs of record must parse `logical_request` logs | Recorded for the pilot and evaluation implementation |

## Unchanged

Every rev 5 threshold; FD17 (PR-6 = 0); OA-01 limits (16/4 pages, 1,000 rows, 8,500 attempts); OA-02 fee semantics (`status` for market data only, `fees.status`, PR-7 manual); sampling and windows; integrity checks. Attempts 1–3 are failed, preserved and ineligible (seals `299b90bb…`, `2428a2ac…`, `4ba17734…`).
