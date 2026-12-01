# NONCANONICAL: Claude development probe (D02)

**Status: noncanonical development artifact.** It is preserved, not maintained. **Activation: NONE.**

Under the CSL-001 D02 release dispatch, Codex owns the canonical market-data feasibility implementation (proposed commit `64a846f`, `scripts/csl001_data_probe.py`). This directory keeps the probe Claude wrote during D02, for reference and possible later comparison. It is **not** the CSL-001 feasibility record, and it must not be run as one without a separate founder authorisation.

| File | Content |
|---|---|
| `probe.py` | Alpaca v1beta3 crypto bars/quotes probe: standard library only, allowlisted unauthenticated GET, measurements corresponding to an earlier PR-1 to PR-7 inventory (superseded by revision 3: PR-1 to PR-8, D-1 to D-4) |
| `test_probe.py` | 11 offline tests: allowlist; no credentials or trading endpoints; no strategy or return identifiers; grid; quote validity; pagination; 429 retry; revision; seal |

**Verification status:**
- Tests pass offline: Python 3.13.18, Linux, 2026-11-30.
- Never run against live data: `data.alpaca.markets` is blocked from Claude's sandbox.
- Not run on Windows.

The requirements it was written against now live in `pilot/FEASIBILITY_REQUIREMENTS.md`. Interface differences from the Codex probe are documented in `reviews/CSL-001_D02_CODEX_COMPATIBILITY.md`, not by changing either implementation.
