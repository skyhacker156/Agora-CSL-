# Evidence register
No CSL-001 runs or results exist at initialization.

Each run must record ID, UTC time, frozen protocol hash, code commit, input manifest and SHA-256, environment and dependency versions, parameters, seed commitment, command, logs, per-opportunity ledger, equity series, summary and invalidity flags. Retain rejected and failed runs. Never commit secrets or unlicensed datasets; store reproducible retrieval instructions where permitted.

Two separate fields are kept (COP-001.1 §IV). They are never merged.

| Field | Values | Applies to | Scope |
|---|---|---|---|
| `CLAIM_BASIS` | OBSERVED, COMPUTED, DOCUMENTED, DERIVED, ASSUMED, UNVERIFIED | Each individual claim, in any document, dispatch or review | How the author knows the claim right now. OBSERVED: directly seen or run by the author. COMPUTED: produced by code over data. DOCUMENTED: from a cited external source. DERIVED: reasoned from other labelled claims. ASSUMED: a judgement or prior adopted without evidence. UNVERIFIED: not yet established |
| `EVIDENCE_LIFECYCLE` | PROPOSED, ASSUMED, SOURCE-REVIEWED, COMPUTED, REPRODUCED, INDEPENDENTLY VERIFIED, INVALID, INCONCLUSIVE | Each evidence artifact: run record, result, dataset or mechanism definition | Where the artifact stands in the verification lifecycle. It advances only with a recorded assessor and scope |

Independent verification requires a documented assessor and an actual verification scope. Neither model agreement nor a successful commit constitutes empirical verification.

E30-R is a separate antecedent: preliminary results reported in conversation, not imported or independently recomputed here. Obtain its original artifacts before citing quantitative findings in this repository.
