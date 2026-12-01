# CSL-001 feasibility Run 01, attempt 3 (CSL001-FEAS-R01-A03): FAILED (custody and failure record)

**Operation:** SUBUTAI SUB-012. **Activation: NONE.** **Formal feasibility: UNVERIFIED.**
This is the repository custody entry for a **failed** attempt. **It is not Run 1 of record, and no part of this partial snapshot may be promoted to a canonical run** (SUB-012 §III; OA-01 §4).

## 1. Custody

| Field | Value |
|---|---|
| Attempt | Run 01, attempt 3 (fresh directory; attempts 1 and 2 untouched) |
| Release | GPT technical release readiness (SUB-011), founder execution authorization |
| Status | **FAILED** |
| Implementation | Codex `dc72c7ecb1ff3bd08e349cd3e66062a68b98f34c` (`report_version` 4; OA-02 v2) |
| Handoff | `3cfa9e9` (SUB-006) |
| Start (UTC) | 2026-12-01T04:35:36Z |
| End (UTC) | Not reported to Claude |
| **Reported seal SHA-256** | **`4ba17734d1c4bf616f2003c5047eb9ef04cf27ecc25ecc00702cfd3895c292e4`** |
| External seal verification (`--verify-snapshot`) | **Not yet reported. Founder to run against the anchored digest** |
| Second custody location | **Founder to confirm** |
| Retained files | 232 response files (founder-reported), plus the failure record, request log and seal |
| Raw market data | Not committed |

**Preserved permanently**: never modified, resealed, relabelled or merged into a later attempt.

## 2. Failure

> `<urlopen error timed out>`

- **Stage:** quote collection, after bar collection had completed.
- **Request position** (DERIVED, approximate): about 32 non-quote requests (2 history lookups + 30 bar chunks), so roughly 200 quote responses before the timeout. The exact failing window is to be read from `requests.jsonl`.
- **Mechanism** (Claude source review of `dc72c7e`, OBSERVED): `Transport.get` turns any `OSError` on open (including a socket timeout) into an immediate `RetrievalError`, and read failures likewise. Only HTTP 429 is retried, once. A single transient timeout therefore fails a run of about 2,100 requests.
- **Classification:** a **transport-resilience defect.** It is not a data-quality, venue or threshold matter. A new risk, CX-17, is recorded below.

| ID | Severity | Finding |
|---|---|---|
| CX-17 | Medium (materialized) | No bounded retry for transient network errors (connection or read timeout, connection reset) or transient HTTP 5xx. Combined with a 10 s socket timeout across about 2,100 sequential requests, one transient fault aborts the whole collection. Resolution: OA-03 |

## 3. Partial observations (founder-reported; not evidence of record)

| Measure | Reported |
|---|---|
| Present bars | 25,910 / 25,920 (10 missing slots) |
| Structurally defective rows | 0 |
| Complete 12-bar windows | 25,816 |
| Quote collection | Incomplete |

**Classification:** CLAIM_BASIS **DOCUMENTED**; EVIDENCE_LIFECYCLE **INCONCLUSIVE**. Every gating requirement stays **UNVERIFIED** for this attempt.

The bar figures match attempts 1 and 2 (25,910 / 25,920; 25,816 windows). That is a consistency observation across three pulls only. It is not a PR-4 or PR-6 outcome: those require completed runs of record under one implementation.
