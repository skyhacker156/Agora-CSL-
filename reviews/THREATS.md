# Threats to validity
All listed risks open until evidence closes them.

| ID | Threat | Required control |
|---|---|---|
| T01 | Lookahead / forming candle | Timestamp availability checks and next-bar execution |
| T02 | Holdout contamination | Exposure declaration and untouched prospective window if needed |
| T03 | Weak benchmark | Identical baseline rules and random control |
| T04 | Selection and frequency confounding | Causal random control plus labeled exact-count diagnostic |
| T05 | Unrealistic costs / fills | Pinned adverse assumptions; sensitivity analysis; no fill claims |
| T06 | Serial dependence | Paired calendar returns and predeclared block inference |
| T07 | Multiple comparisons | One primary filter and predeclared joint decision rule |
| T08 | Underpowered sample | Development-only power assessment and frozen stopping rule |
| T09 | Missing/duplicate data | Fail closed on invalid windows; retain diagnostics |
| T10 | Reviewer dependence | Exposure statements and independent recomputation |
| T11 | Regime dependence | Predeclared chronological splits; no broad generalization |
| T12 | Complexity sprawl | Single mechanism; new hypotheses require separate protocol |
| T13 | Thin-venue quotes and top-of-book size | Quote validity/size rules (v0.2 §5); probe PR-5; notional fallback (FD04) |
| T14 | Label-return dependence through volatility regimes | Studentised statistic plus circular-shift null (v0.2 §8.3) |
| T15 | Component provenance overstated | ERG labelled PROPOSED; claim limited to component efficacy (FD08) |
| T16 | Freeze record circularity or backdating | Manifest, then OTS, then record-commit sequence (v0.2 §12) |
| T17 | Pilot leaks outcome information | Output whitelist; random-episode dispersion only; prohibition tests (PILOT_SPEC §3, §5) |
