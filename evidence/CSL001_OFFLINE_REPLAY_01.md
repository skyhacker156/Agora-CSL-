# CSL-001 OFFLINE-REPLAY-01: reproduction of attempt 2 measurements from sealed bytes

**Operation:** SUBUTAI SUB-006. **Activation: NONE.** **No network request. No market data collected.** Formal feasibility: **UNVERIFIED**.
**Admission:** under FD19 (recommended scope), this is a **calculation reproduction and diagnostic only. It is never Run 1 of record.**

## 1. Result and lineage

| Field | Value |
|---|---|
| Result | **PASSED** (replay exit 0), founder-reported |
| Parent snapshot | Run 01 attempt 2, seal **`2428a2acb569a3c6ac5220c14fb351847d3795e97cc05543810af8ddb657346a`** |
| Parent seal external verification | **Passed** (founder-reported). This closes the "verification pending" item in the attempt 2 record |
| Parent implementation | Codex `9a4128f` |
| Replay implementation commit | **`72f9f8c09a57a88e1ef454a90dab8a36b37b1c8c`** (`codex/csl001-sub005-offline`; branch head since moved to `f1f0d9b`, which adds only `execution/CSL001_FEASIBILITY_SUB005_OFFLINE.md`) |
| Replay script | `scripts/csl001_sub005_replay.py`, SHA-256 **`1b72ec2aaf9e009d132542b3e85d2aec8f806f24c1355c80527f267bc7c8202c`**. Claude recomputed this from the commit and it matches (COMPUTED) |
| Probe at the replay commit | `csl001_alpaca_probe.py` SHA-256 `6d36761f7bd74beec76597d4732d4627e57283d2aaf05febf2bd766bd6c01e8b`. Its only change from `9a4128f` is a refactor: `collect()` is split into `collect_market()` plus the fee fetch. **Measurement functions (`bar_metrics`, `quote_metrics`, `quote_at`, `quantiles`) are textually unchanged** (OBSERVED, diff by Claude) |
| Derived artifact | SHA-256 **`317996d5c300e7405888d57cfc00eb64bdc9ca154eab637d2a87f5000ea9e21a`**. Stored outside the parent directory; the parent was not modified, resealed or relabelled |
| Tests | 24/24 synthetic tests on Windows (founder-reported) |
| Outcome | History, bars and quotes **matched the attempt 2 failure record** |
| Working tree | Clean |

## 2. Classification and scope

| Field | Value |
|---|---|
| CLAIM_BASIS (Claude's record) | **DOCUMENTED** for the replay outcome (founder-reported); **COMPUTED** for the hash and diff checks Claude ran |
| EVIDENCE_LIFECYCLE | **REPRODUCED**, scope: the same measurement functions re-run over the sealed raw responses |

**What this establishes:** attempt 2's reported history, bar and quote figures follow deterministically from its sealed raw bytes under the pinned functions. That includes the ~$79 median displayed notionals and zero both-side coverage at $500. So the failure record was not corrupted between computation and report.

**What this does not establish:**
- **Independent algorithmic verification.** The same functions were reused, so a shared bug would reproduce exactly. FD19 use A asks for recomputation by different code, ideally not by the probe's author. That has **not** happened yet.
- Any feasibility outcome. No PR is PASS, and attempt 2 stays FAILED.
- PR-6. Replay cannot provide a second, eligible run under FD17.
- Fee provenance. The fee document is absent, and PR-7 stays UNVERIFIED.

## 3. Bearing on the displayed-size question (FD18)

- **Calculation:** Codex's source review (SOURCE-REVIEWED, `f1f0d9b`) finds no unit or conversion error. Alpaca's SDK maps `bs` and `as` to sizes in fractional BTC, and the probe multiplies each side's price by its own size. Replay confirms the figures reproduce from the bytes.
- **Status:** the ~$79 median is now **probably genuine, not a calculation artifact.** The question remains open until Track B characterises the size distribution and Gemini's challenge covers feed construction and venue conventions.
- **FD18 stays OPEN. No notional is selected** (SUB-006 §III).

## 4. Addendum: SUB-006 closure preparation

- **GPT independently computed the SHA-256 of the uploaded derived artifact: exact match `317996d5c300e7405888d57cfc00eb64bdc9ca154eab637d2a87f5000ea9e21a`.** GPT also inspected the artifact's lineage and all three measurement-match flags (history, bars, quotes). CLAIM_BASIS: COMPUTED (GPT); DOCUMENTED for Claude's record.
- The replay script at the later commit `dc72c7e` hashes to `8e185975…34e5`, because a quote-summary hook was added. OFFLINE-REPLAY-01's lineage stays the replay at `72f9f8c` with script `1b72ec2a…`.
- Classification unchanged: REPRODUCED (same functions). Not independent verification. Not Run 1 of record.
