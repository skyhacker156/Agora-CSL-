# Founder decision register
All entries OPEN. No implied approval. A recommendation is Claude's proposal, not a decision.

Revision 2 (D02, 2026-11-30): FD01–FD07 unchanged in substance, with D02 recommendations added. FD08–FD16 are new. Revision 1 (commit `310da9a`, SHA-256 `a6fea637…bdf46b0`) is preserved in git history.

| ID | Decision required | Recommendation (D02) | Needed before | Status |
|---|---|---|---|---|
| FD01 | BTC/USD five-minute SMA 20/50 as initial strategy | Keep: long-only, 24 h max-hold, exact rules per v0.2 §4 | Freeze | OPEN |
| FD02 | Identify one existing Sentinel mechanism; pin source and causal inputs | Amend wording per FD08. If FD08 = Path B: "Specify one Sentinel-proposed component with causal inputs pinned" | GPT closure | OPEN |
| FD03 | Venue/feed, development and untouched evaluation windows | Alpaca v1beta3 bars + quotes (execution venue). Pilot = 90 days before freeze, outcome-blind. Evaluation = prospective from T0 (v0.2 §12.4). Revisit if probe shows > 5% missing slots or historical quotes unavailable. **Conflict:** the Codex probe (`64a846f`) targets Coinbase candles, which have no historical quotes. Options A/B/C in `reviews/CSL-001_D02_CODEX_COMPATIBILITY.md` §5 (recommend A) | Before Codex revises probe | OPEN |
| FD04 | Initial capital, fixed notional, costs and fill assumptions | $3,000 fixed notional, no compounding; 25 bps taker per side from PR-7 provenance; quote-based fills per v0.2 §5. Fall back to $1,000 or $500 if both-side top-of-book coverage at $3,000 is < 80% (coverage only) | Pilot | OPEN |
| FD05 | Minimum economic effect, sample/power target and stopping rule | MEI = 10 bps of notional per accepted trade. N_B from P-6 simulation (v0.2 §10.3). Single evaluation at T_end + 1 h; no interim P&L analysis | Pilot | OPEN |
| FD06 | Random-control seed commitment, matching tolerance and inference | Exact-count matching (tolerance 0). CSPRNG seed, SHA-256 committed at F, revealed at evaluation. Generator per v0.2 §8.2 | Freeze | OPEN |
| FD07 | Freeze candidate after hostile review; record file and data hashes | Freeze sequence per v0.2 §12 (F → OTS → G), only after every blocker in `reviews/CSL-001_FREEZE_BLOCKERS.md` is closed | Freeze | OPEN |
| FD08 | ERG provenance path and k | Path B (CSL-native, PROPOSED). k = 1.0, subject to the acceptance-rate gate [0.20, 0.80]. See `provenance/ERG_PROVENANCE.md` | GPT closure | OPEN |
| FD09 | Primary inference | Studentised t_W; require both uniform p_U ≤ 0.05 and circular-shift p_CS ≤ 0.05. No causal Bernoulli control, even as a diagnostic | GPT closure | OPEN |
| FD10 | Execution parameters | λ = 10 s; staleness 60 s; spread cap 100 bps; exit depth penalty π = 10 bps. Revisit λ and the cap after PR-5 | Probe review | OPEN |
| FD11 | Adequacy thresholds | m ≥ 60, n − m ≥ 60, ≥ 30 accepted-trade days, D ≥ 60, K ≥ 99, unfillable ≤ 0.20 (v0.2 §10.1) | GPT closure | OPEN |
| FD12 | Data custody during collection | Founder runs a weekly snapshot pull to a folder outside the clone; day hashes committed weekly to `data/manifests/`; snapshots never edited | Freeze | OPEN |
| FD13 | Timestamp method | OpenTimestamps on the manifest, plus a GitHub issue posting M and F as second witness | Freeze | OPEN |
| FD14 | Bootstrap block length | L = 5 days; sensitivity {2, 10}; R = 10,000 | GPT closure | OPEN |
| FD15 | Calendar cap | 180 days from T0 | Freeze | OPEN |
| FD16 | Independent recomputation | GPT recomputes the ledger and dispositions from canonical snapshots with its own code before the result is of record; Gemini challenges; exposure disclosed | Freeze | OPEN |

A freeze record must identify the exact commit and SHA-256 of normative artifacts, reviewer exposure, resolved findings and founder approval. Amendments require new versions, and prior records are preserved. A research freeze grants no trading authority.
