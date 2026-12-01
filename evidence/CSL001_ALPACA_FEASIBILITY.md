# CSL-001 Alpaca feasibility handoff

Activation: None.

- **DOCUMENTED** — COP-001 and FD03 select Alpaca US crypto v1beta3 for BTC/USD
  five-minute bars and historical top-of-book quotes, conditional on feasibility.
  The Coinbase comparison probe remains at its original path and commit
  `64a846f04be70b2c1d240c6c664068c71f5f25cc`. Use
  `scripts/csl001_alpaca_probe.py` for the canonical source.
- **OBSERVED** — The Codex starting commit and remote main matched COP-001.
  PR 1's advertised head matched pinned D02 `d74ecb660b2bc0406865e28117c9ca9ae7f394cd`.
  The separate Claude branch tip was `9edc2edcf91f7d31471fa5f4cbacc58eb21155d1`,
  which adds the D03 retarget dispatch and revises the feasibility requirements.
  Both revisions were read for this implementation. No Claude changes were
  merged or pushed.
- **OBSERVED** — Cloud network mode was `restricted`, state `enforced`. Its
  effective allowlist excludes `data.alpaca.markets`, `docs.alpaca.markets`,
  and `api.github.com`. No GET or PR API call was attempted against those hosts.
- **COMPUTED** — Twelve local tests passed on Python 3.12.14: six Alpaca
  synthetic cases and six unchanged Coinbase cases. The CLI planned the
  90-day, 2,000-sample run without opening a connection.
- **ASSUMED** — An unauthenticated request can use the documented endpoints.
  The 2015 search floor predates candidate source coverage. The default
  90-day window and 2,000 uniformly spaced closes follow D03. Where no
  denominator exists, metrics are null. Quote spread and depth quantiles use
  nearest rank. Both-sides notional coverage uses all sampled closes.
- **UNVERIFIED** — Actual unauthenticated access, provider response behavior,
  history depth, coverage, observed rate limits, revisions and current fee
  tier. The probe records the original fee response and its SHA-256 with a
  manual Tier 1 confirmation flag. It does not issue an FD03 verdict.

## Evidence emitted for D03

| Requirement | Output |
| --- | --- |
| PR-1 | Earliest returned bar and quote since the search floor, age in days, longest bar gap, and largest time between observed quotes or window boundaries. A gap of more than 24 hours in sampled observations leaves quote continuity unresolved. |
| PR-2 | Fraction of deterministic ±120-second windows returning quotes. |
| PR-3 | Request and wall-time totals, raw page files, per-attempt HTTP metadata and rate-limit headers. Up to four pages per query, 1,000 rows per page, 8,500 HTTP attempts per run, one bounded retry per HTTP 429, 10-second socket timeout, 1 MiB per response, pacing and no redirects. Budget exhaustion is a failed collection with retained evidence. |
| PR-4, PR-4a, PR-4b | Missing slots and runs, excluded defects, daily/overall zero volume and quote-derived shares, and majority-derived share of complete 12-slot windows. |
| PR-5 | Prevailing quotes at 0, 10 and 60 seconds, invalid reasons, first-quote delay, spread and notional coverage. |
| PR-6 | Canonical daily bar hashes, sealed raw responses and report, and changed-day comparisons against a successful sealed run with identical inputs begun at least 24 hours earlier. Changed-day entries include the old and new hashes and daily counts. |
| PR-7 | Fee source URL, retrieval UTC time, raw response and SHA-256. Manually verify the Tier 1 maker/taker entries from the retained response. |
| PR-8 | Bar-grid and order defects, quote ordering and timestamp checks, and midpoint-in-range checks at sampled opens of quote-derived bars. |

## Windows PowerShell

**DOCUMENTED** — Run from a machine authorized to reach the two Alpaca hosts.
Use the plan and tests now. Live commands are staged for release. COP-001.1 requires pinned corrected thresholds,
recorded GPT acceptance, a pinned and reviewed Codex implementation, confirmed
interface compatibility, and a recorded local execution command before collection.
Use the same historical end for both runs. The end below is an example that
covers September 1 through November 29, 2026 UTC.

```powershell
git clone https://github.com/skyhacker156/Agora-CSL-.git Agora-CSL
Set-Location Agora-CSL
git switch --track origin/codex/csl001-data-feasibility
py -3.12 --version
py -3.12 -m unittest discover -s tests -v
if ($LASTEXITCODE -ne 0) { throw "Synthetic tests failed" }
$End = '2026-11-30T00:00:00Z'
py -3.12 .\scripts\csl001_alpaca_probe.py --end $End
if ($LASTEXITCODE -ne 0) { throw "Probe plan failed" }
```

For an existing clone, run `git fetch origin` and check out the Codex branch
there instead of cloning. Start run 1 from the checkout. Keep both result
directories outside the clone and use fresh names if a directory already exists.

```powershell
$End = '2026-11-30T00:00:00Z'
$Root = Join-Path (Split-Path -Parent (Get-Location).Path) 'CSL001-Alpaca-Evidence'
New-Item -ItemType Directory -Path $Root -Force | Out-Null
$Run1 = Join-Path $Root 'run-01'
py -3.12 .\scripts\csl001_alpaca_probe.py --end $End --request --output $Run1
if ($LASTEXITCODE -ne 0) { throw "Run 1 failed. Inspect failure.json and requests.jsonl if present." }
Get-Content (Join-Path $Run1 'report.json')
```

At least 24 hours after run 1 started, use the same probe commit and end date.

```powershell
$End = '2026-11-30T00:00:00Z'
$Root = Join-Path (Split-Path -Parent (Get-Location).Path) 'CSL001-Alpaca-Evidence'
$Run1 = Join-Path $Root 'run-01'
$Run2 = Join-Path $Root 'run-02'
py -3.12 .\scripts\csl001_alpaca_probe.py --end $End --request --output $Run2 --revision-of $Run1
if ($LASTEXITCODE -ne 0) { throw "Run 2 failed. Inspect failure.json and requests.jsonl if present." }
Get-Content (Join-Path $Run2 'report.json')
```

Retain `report.json`, `seal.json`, `requests.jsonl`, `sample-closes.json`, and the raw response
files together. If the public endpoint returns 401 or 403, preserve that
failure as evidence for review. The probe takes no credentials.

## Reviewer exposure

- **OBSERVED** — Codex implementation exposure includes COP-001, pinned D02
  feasibility materials and protocol sections, Claude D03 dispatch and
  feasibility requirements, and the earlier Codex Coinbase implementation.
  Codex saw synthetic inputs and results only. No live market data, holdout
  observations, or economic results were examined.
- **UNVERIFIED** — Independent reviewer exposure to this implementation and to
  any future live results. Each reviewer should record their own exposure.

## COP-001.1 synthetic-only amendment

The two label fields apply at the claim level. CLAIM_BASIS records how the
statement is supported. EVIDENCE_LIFECYCLE records the maturity of that specific
evidence. Computation on fixtures establishes fixture behavior only. Use
INCONCLUSIVE for unresolved empirical feasibility while no eligible sample exists.

| Scope | CLAIM_BASIS | EVIDENCE_LIFECYCLE | Record |
| --- | --- | --- | --- |
| Repository baseline | OBSERVED | SOURCE-REVIEWED | Main matched `310da9a`. Claude branch and PR #1 matched `428025bc8b3e36ec039be55a6bd4c11eab945808`. Codex continued from its own published Alpaca commit `fa9d46d`; no merge or edit to Claude's branch. |
| Probe mechanics | COMPUTED | COMPUTED | Twelve local tests passed, including mock transport, sample-plan hashing, defect accounting, and revision checks. No actual Alpaca data was collected. |
| Alpaca suitability | UNVERIFIED | INCONCLUSIVE | Corrected requirements and the release gate remain open. No venue, quote, or revision threshold verdict has been issued. |

The interface below records measurements for threshold review. It does not
amend the specification.

| Item | Engineering output and open decision |
| --- | --- |
| FPR-01 | Plan records exact UTC bounds, sample count, algorithm version, and SHA-256 of the ordered sample-close list. The list is retained as epoch seconds with the sealed snapshot. The PowerShell date remains an example pending a pinned window. |
| FPR-02 | Availability search is bounded from 2015-01-01 UTC through the selected end, with one ascending result for each endpoint. The quote gap statistic uses only sampled observations and boundaries. It cannot identify the true longest feed gap. |
| FPR-03 | Expected, present, and missing slots are distinct from raw row counts. Defect reasons can overlap; the total number of defective rows counts each affected row once. The provider's possible inclusive end row is outside the measurement window. |
| FPR-04 | Reports quote-window count, valid-quote count at each delay, invalid reasons, equal-timestamp pairs, and two size-coverage denominators. Current candidate timing uses the last returned event at or before the requested instant, with 60-second maximum staleness. Same-timestamp ties use provider order pending specification closure. |
| FPR-05 | Compares sealed runs at identical window and sampling settings and reports integer changed-day counts and the day denominator. Under the earlier 1% proposal, one changed day out of 90 is about 1.11%, so the effective tolerance would be zero. The probe does not apply that proposal. |
| FPR-06 | Midpoint-in-range remains diagnostic and reports its checked count and inside-range count. It does not contribute to a verdict. |
| FPR-07 | Collection status is separate from `threshold_status`. The current threshold status is `UNVERIFIED`; transport failures are retained as collection failures and cannot establish a venue failure. |

**Reviewer exposure** — CLAIM_BASIS: OBSERVED. EVIDENCE_LIFECYCLE: SOURCE-REVIEWED.
Codex read COP-001.1, Claude's pinned status record and the earlier D02/D03
materials listed above. Codex exercised synthetic fixtures and plan-only
commands. Independent interface review and Windows runtime validation remain
outstanding.
