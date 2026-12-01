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
