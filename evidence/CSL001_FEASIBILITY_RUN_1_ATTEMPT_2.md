# CSL-001 feasibility Run 01, attempt 2: FAILED (custody and failure record)

**Operation:** SUBUTAI SUB-005. **Activation: NONE.** **Formal feasibility status: UNVERIFIED.**
This is the repository custody entry (requirements rev 5 §4a) for a **failed** attempt. **It is not Run 1 of record and is not retroactively a successful canonical run** (OA-01 §4).

## 1. Custody

| Field | Value |
|---|---|
| Attempt | Run 01, attempt 2 (fresh directory; attempt 1 untouched) |
| Status | **FAILED** (exit code 1) |
| Implementation | Codex `9a4128fd8c3f46e728589a16c5448a15675b374d` (`report_version` 3; OA-01 v2 pin) |
| Execution handoff | `efbc4a58447bebe200d0061e57225601b45859bc` |
| Start (UTC) | 2026-12-01T03:22:58Z |
| End (UTC) | Not reported to Claude |
| **Externally anchored seal SHA-256** | **`2428a2acb569a3c6ac5220c14fb351847d3795e97cc05543810af8ddb657346a`** |
| External seal verification (`--verify-snapshot`) | **Passed** (founder-reported, OFFLINE-REPLAY-01; `evidence/CSL001_OFFLINE_REPLAY_01.md`) |
| Second custody location | **Founder to confirm** |
| Raw market data | Not committed |

**This snapshot is preserved permanently and is never modified, resealed or relabelled** (SUB-005 §VII).

## 2. Failure

> `https://docs.alpaca.markets/docs/crypto-fees: HTTP 403`

- **Stage:** after bar and quote acquisition and analysis had completed. Fee retrieval is the last network step in `collect()`, and an HTTP error there raises and fails the whole run.
- **Classification:** a **fee-provenance acquisition failure.** It is not a market-data failure. The design coupling (one documentation fetch able to void a completed market-data collection) is assessed in OA-02 (`pilot/FEASIBILITY_AMENDMENT_OA-02.md`).
- **Cause of the 403:** not established. Codex is investigating (SUB-005 §III-A). **Spoofing a browser User-Agent or otherwise working around the site's refusal is not an acceptable remedy**; see OA-02 §3.

## 3. Partial observations (probe-reported; not evidence of record)

| Measure | Reported | Would-be comparison (**not an outcome**) |
|---|---|---|
| Valid bars | 25,910 / 25,920 | Same as attempt 1 |
| Quote windows processed | 2,000 | — |
| Windows containing quotes | 1,997 | — |
| In-window quote records | 1,041,783 | About 521 per window, about 2.2 per second (COMPUTED from reported counts) |
| `quotes.returned_share` | 0.9985 | PR-2 threshold 0.99 |
| Valid-quote coverage at λ = 10 s | 0.9765 | PR-5 threshold 0.95 |
| Median spread at λ = 10 s | 2.675214 bps | PR-5 threshold 25 bps |
| Quote ordering violations | 0 | PR-8 threshold 0 |
| Equal-timestamp pairs | 363 | D-5 (diagnostic) |
| Largest gap between sampled observations | 7,600.9627 s | PR-1 limit 86,400 s |
| Median displayed bid notional | $79.2443947273 | — |
| Median displayed ask notional | $79.40587008 | — |
| Both-side size coverage at $500 / $1,000 / $3,000 | **0 / 0 / 0** | D-3 (FD04 trigger) |

**Classification:**

| Field | Value |
|---|---|
| CLAIM_BASIS | **DOCUMENTED**: founder-reported probe output from a failed attempt; no independent recomputation |
| EVIDENCE_LIFECYCLE | **INCONCLUSIVE** |

The "would-be comparison" column is for orientation only. Under rev 5 §3, a failed attempt leaves **every gating requirement UNVERIFIED**. No PASS is recorded, provisionally or otherwise.

These are level-1 partial observations, plus one level-3 signal (displayed size; see §4).

## 4. Material execution-model concern: zero displayed-size coverage

If genuine, a median top-of-book of about **$79 per side**, with **no** sampled time covering even $500 on both sides, means the v0.2 §5.3–5.4 fill model cannot be met at any notional the protocol currently allows:
- every entry would be `INSUFFICIENT_SIZE`, so the unfillable share would be about 100%;
- the v0.2 §10.1 adequacy gate (≤ 20% unfillable) would fail, and pilot P-3a.3 would FAIL;
- the FD04 fallbacks ($1,000, $500) are already shown to be insufficient.

This is consistent in direction with the Ripeness memo SL-RP-002-F01, which reported depth failures "prevalent from $100" on Alpaca for another instrument set (DOCUMENTED, not reconstructed).

**Codex is first checking whether $79 is genuine or a unit or calculation artifact** (SUB-005 §III-B). Until that is resolved, this is recorded as a **material execution-model concern (level 3)**, not as a finding about Alpaca. See `reviews/CSL-001_SUB005_ASSESSMENT.md` §3 and DECISIONS FD18.
