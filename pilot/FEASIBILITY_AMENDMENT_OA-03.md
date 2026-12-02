# CSL-001 feasibility operational amendment OA-03 (version 2): TECHNICALLY CLOSED. Bounded transport resilience

**Operation:** SUBUTAI SUB-012. **Activation: NONE.** **Formal feasibility: UNVERIFIED.**
**Amends:** requirements revision 5 (file SHA-256 `3aee5a0a…b6b2`, unchanged), as amended by OA-01 v2 and OA-02 v2. **Scope: transport retry behaviour only.**
**Cause:** Run 01 attempt 3 failed on `<urlopen error timed out>` (CX-17; `evidence/CSL001_FEASIBILITY_RUN_1_ATTEMPT_3.md`).
**Status:** **technical closure by GPT recorded (SUB-014: "preserve OA-03 technical closure"; the attempt 4 release stands).** Windows preflight result not relayed to Claude. Requirements §1–§4 are unchanged from version 1 (C12 was added in version 1, at `f82c644`).

## 0. Pinned implementation

| Item | Value |
|---|---|
| Implementation | **`97b743f8cb9a9e2ce307b63513c0b02160d95e79`** (`codex/csl001-sub012a-oa03`) |
| Handoff and abort inventory | **`9ccb0a5bf3e3c4c447dbc1e93df48cc9c09c0de7`**: `execution/CSL001_FEASIBILITY_SUB012A.md` |
| `report_version` | **5** |
| LF `implementation_sha256` | `csl001_alpaca_probe.py` **`419782790f1ad6b988d6ff80384a5657ac65c709189ff5be431594e208dfe644`**; `csl001_data_probe.py` **`34ded241a51560091a0402f33b10c58b51599897b78b3aced376b1290359871f`** |
| Reconciliation | `reviews/CSL-001_OA03_RECONCILIATION.md`: **C1–C12 MET**; deviation D1 and residuals R1, R2 and N1 documented |
| Claude checks | 34/34 tests; offline plan v5; sample hash; implementation hashes; no measurement, sampling or pagination-limit change |
| Windows preflight | Pending |
| `report_version` 5 field additions (`transport`) | `max_request_attempts`, `socket_timeout_seconds`, `retry_backoff_seconds`, `max_retry_after_seconds`, `logical_requests`. **No gating or diagnostic field path or meaning changes**, so the rev 5 / OA-02 mapping carries over unchanged |

## 1. What OA-03 changes

The transport may retry **transient** failures a **bounded** number of times, with backoff. It still fails closed after exhaustion. Nothing else changes.

## 2. What OA-03 does not change

- Every gating threshold and diagnostic (PR-1 to PR-8, D-1 to D-5); **FD17 (PR-6 = 0)**.
- The window, N = 2,000, the sampling formula, `window.sample_closes_sha256`, and the ±120 s quote windows.
- λ, validity, staleness and tie rules; PASS / FAIL / UNVERIFIED semantics.
- OA-01 limits (16 quote pages, 4 bar pages, 1,000 rows, **8,500 global requests including every retry attempt**) and attempt rules.
- **OA-02 fee semantics:** `status` reflects market data only; `fees.status`; PR-7 manual provenance.
- No partial snapshot (attempts 1–3) is ever promoted or merged.

## 3. Acceptance criteria (specification side)

| ID | Criterion |
|---|---|
| OA3-C1 | **Transient vs permanent.** Retry **only** transient failures: connection timeout, response-read timeout, connection reset or refusal at the socket level, and HTTP 500, 502, 503 and 504. HTTP 429 keeps its existing bounded handling, which may move under the same retry budget. **Never retry** permanent refusals: HTTP 400, 401, 403, 404 and any other 4xx. For the fee page, a permanent refusal gives `fees.status = "unavailable"` under OA-02. For market data it fails the run |
| OA3-C2 | **Bounded.** A fixed maximum number of attempts per logical request (proposed: 4 in total, i.e. 3 retries) with deterministic exponential backoff (proposed: 2 s, 4 s, 8 s, capped at 30 s). Values are recorded in `transport` |
| OA3-C3 | **Accounting.** Every attempt, failed or not, counts against the 8,500 global budget, and is logged in `requests.jsonl` with the logical request id, attempt number, error class and timing. The budget is checked **before** each attempt |
| OA3-C4 | **Continuity.** A retry repeats **exactly** the same URL, including the same `page_token`. A token advances only after a complete, validated 200 response. A retried page is appended **once**: no duplicate or skipped rows. Timestamp precision, ordering and tie handling are unchanged |
| OA3-C5 | **Partial bodies.** A response-read timeout discards the partial body. No partial body is ever parsed or counted as a page. Whether the partial bytes are kept is Codex's choice; if kept, they are named and logged so they can never be mistaken for a complete response |
| OA3-C6 | **Fail closed.** If retries are exhausted, or the global budget is reached, the run fails, the failure record is retained and sealed, and the attempt is UNVERIFIED. **No silent truncation, skipping or substitution** |
| OA3-C7 | **No circumvention.** Same host and same request only. No User-Agent changes, alternate hosts, proxies or credentials (OA-02-4) |
| OA3-C8 | **Synthetic tests**, at minimum: (a) connection timeout, then success; (b) read timeout with a partial body, then success, with the page counted once; (c) 503, then success; (d) retries exhausted, failing closed with a sealed failure record; (e) a 403 is not retried; (f) the global budget is reached mid-retry and fails closed; (g) pagination continuity across a retried middle page (no duplicates or gaps); (h) the request log records every attempt; (i) all existing tests pass |
| OA3-C9 | **Replay compatibility.** The offline replay and diagnostic tools either consume retried-attempt logs correctly, or explicitly refuse them. They are never silently wrong |
| OA3-C10 | **Identity.** `report_version` bumped (proposed: 5, since `transport` gains retry fields); commit and LF `implementation_sha256` pinned; a Windows preflight is required before release |
| OA3-C11 | **Resource statement.** Expected worst-case additional wall time from backoff is stated. **The request allowance is still not a completion guarantee** |
| OA3-C12 | **Abort-path pre-mortem.** Codex publishes a table of **every** in-run abort point in the collection path, each classified as: (i) **transient**, retried under C1 and C2; (ii) **intended integrity check**, failing closed unchanged (e.g. malformed envelope or row, duplicate JSON member, timestamp out of bounds or after retrieval, invalid or repeated pagination token, invalid bar volume or trade count); or (iii) **bounded resource limit**, failing closed unchanged (16 or 4 page budget, 8,500 global requests, 1 MiB per response). No integrity check may be reclassified as transient. Claude's source review of `dc72c7e` found about 20 in-run raise sites; the table must account for all of them |

## 4. Attempt rules (added to OA-01 §4)

1. Attempts 1 (`2e7fc64`), 2 (`9a4128f`) and 3 (`dc72c7e`) are preserved, failed and never reused.
2. **Run 1 of record** is the first attempt that completes market-data collection under the OA-03 implementation, in a fresh directory.
3. **Run 2** (a separate release) uses the **same** OA-03 implementation: ≥ 24 h later, anchored `--revision-of`.
4. A completed attempt with any FAIL is never rerun to replace it.

## 5. Status

| Item | State |
|---|---|
| OA-03 | **Version 2, final candidate** for GPT closure |
| Implementation | `73b3c94` was narrower than OA-03 (superseded). **Corrected and pinned: `97b743f`**; C1–C12 met |
| Review | GPT: conditional acceptance for offline Windows preflight; closure pending |
| Release | Separate execution release after a Windows preflight |
