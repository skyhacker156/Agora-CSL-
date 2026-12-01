# SUB-012A | OA-03 transport convergence and Windows preflight

Activation: NONE. Implementation: `97b743f8cb9a9e2ce307b63513c0b02160d95e79`.
Scope: the pinned OA-03 candidate. [OA-03 specification](https://github.com/skyhacker156/Agora-CSL-/blob/f82c644dfca471786445c9a55b615e3e88bc8442/pilot/FEASIBILITY_AMENDMENT_OA-03.md)

## Implementation reconciliation

- Four attempts per logical GET, with 2, 4 and 8 seconds of backoff for eligible
  transients. Typed timeout, reset and refusal are eligible at open or when
  reading a successful or otherwise retryable response. HTTP 500, 502, 503
  and 504 are eligible. Permanent refusals remain terminal, including when
  reading a refusal body times out.
- HTTP 429 shares the four-attempt budget. A complete 429 response retains
  the existing numeric Retry-After delay of 0–30 seconds, defaulting to two
  seconds if absent. Invalid, date-valued or larger delays stop the request.
- Each log row includes `logical_request`, global `request`, `attempt`,
  URL, UTC start, elapsed seconds, error class and any retry delay. Status,
  selected headers and response hashes are recorded when available. A retry
  uses exactly the same URL and token. A successful validated page advances
  the token once. Partial response bodies are discarded.
- Report version is 5. It adds retry policy and logical-request totals.
  Attempt 02 replay and dependent diagnostics continue supporting the pinned
  v3 corpus. Their replay adapter explicitly rejects OA-03 logs. They are
  scoped to Attempt 02 and cannot verify or replay a later collection.
- OA-02 still isolates fee retrieval errors. PR-7 remains UNVERIFIED until
  separately substantiated. The window, 2,000 sample closes, quote rules,
  thresholds, pagination and FD17 are unchanged. Attempts 1–3 remain failed
  and ineligible. No access settings or request identity were changed.

**Resource bound.** All attempts count against 8,500. A logical GET sleeps at
most 14 seconds for the 2/4/8 schedule, or 90 seconds if three allowed 429
responses each specify 30 seconds. At most 6,375 retry delays can occur within
8,500 attempts. The deterministic schedule adds at most 29,750 seconds of
backoff (8 h 15 m 50 s), or 191,250 seconds (53 h 7 m 30 s) under the most
conservative valid Retry-After bound. These are backoff ceilings, excluding
HTTP and disk time, and pacing of 0.35 seconds between attempt starts. The
10-second socket timeout is per blocking operation. The 1 MiB per response
limit, 1,000 rows per page, 4 bar pages and 16 quote pages continue.
These limits do not guarantee completion or bound the entire run's duration.

## OA3-C12 abort-path inventory

Rows describe market-data behavior. For the fee GET, terminal retrieval
failures have the OA-02 effect above. Storage errors remain fail-closed.

| Site | Classification and terminal behavior |
| --- | --- |
| `data_url`, `Transport.get` | **Integrity.** Unknown endpoint kind or URL outside the fixed allowlist aborts before transport. |
| `Transport.retrieve`, open | **Transient.** Typed timeout, reset or refusal may retry. Other open errors, including TLS verification failures, are terminal transport integrity stops. |
| `Transport.retrieve`, response read | **Transient** only for eligible typed socket errors at HTTP 200 or eligible 5xx. Other read errors, including incomplete response framing, are terminal. A known permanent refusal never becomes retryable. Partial bytes are discarded. |
| `Transport.retrieve`, complete non-200 | **Transient** for 500/502/503/504 and for 429 with an allowed delay. **Integrity/access** for redirects, permanent refusals, unlisted statuses or disallowed Retry-After. No retry with a modified URL or access path. |
| `Transport.get`, attempts/global counter | **Bounded resource.** No fifth attempt or 8,501st HTTP call. If another market-data attempt is required after exhaustion, seal a failed run. A successful last allowed response can complete its logical request. |
| `Transport.retrieve`, bounded read | **Bounded resource.** Response above 1 MiB aborts; no parse or retry. |
| `fetch_rows`, JSON and envelope | **Integrity.** Invalid JSON/encoding, duplicate JSON members, absent or malformed envelope, wrong symbol or non-list/oversized row array, non-object row or missing timestamp all abort. |
| `timestamp`, `fetch_rows` | **Integrity.** Invalid UTC timestamp format, invalid calendar/time fields, timestamps outside the request bounds or after retrieval abort. |
| `fetch_rows`, continuation | **Integrity.** Invalid or repeated token, or empty earliest-lookup page with a continuation, aborts. **Bounded resource.** A continuation beyond 4 bar or 16 quote pages aborts. Earliest lookup remains one logical page per endpoint. |
| `collect_market`, `bar_metrics`, `numeric` | **Integrity.** Off-grid earliest bar, missing bar fields, nonnumeric/nonfinite values including supplied VWAP, negative volume or trade count, or noninteger trade count abort. Existing grid and OHLC defect measurements remain in place. |
| `quote_fields`, `numeric` | **Integrity.** Missing quote fields or nonnumeric/nonfinite values abort. Stale, missing, crossed or otherwise invalid quotes remain counted under the existing diagnostic rules. |
| `Transport.log_attempt`, response/snapshot writes, `seal` | **Bounded resource / custody.** Filesystem failures, unreadable files or seal collisions abort. If storage is still writable, the outer handler attempts to retain and seal a failure. Storage failure or abrupt termination can leave incomplete evidence, which cannot be promoted. |
| `main`, user interruption | **External abort.** A handled interrupt attempts to write and seal failure evidence. Automatic retry is inapplicable. |
| `main`, plan, output and revision prechecks | **Integrity / custody.** CLI conflicts, invalid timing or sample bounds, invalid output scope or collisions, failed seal or inventory verification, incompatible source/schema/window/sample, non-collected prior snapshot or a start interval below 24 h prevent collection. |
| `compare`, post-collection revision check | **Integrity.** A differing UTC-day inventory or failed compatibility recheck fails and seals the attempted revision. |

**Synthetic verification.** All 34 tests and the deterministic offline plan
passed on Linux. Fixtures cover timeout recovery through a middle page,
all four retryable statuses, reset/refusal, complete and partial response
handling, permanent refusals, Retry-After limits, sealed retry exhaustion,
global count exhaustion and unsupported replay-log rejection. Windows
preflight is pending. No market-data requests were made.

## Checkout and offline preflight

```powershell
Set-Location -LiteralPath (Join-Path $HOME 'Agora-CSL-CC02') -ErrorAction Stop
$Commit = '97b743f8cb9a9e2ce307b63513c0b02160d95e79'
$Dirty = git status --porcelain
if ($LASTEXITCODE -ne 0 -or $Dirty) { throw 'Use a clean checkout.' }
git fetch origin refs/heads/codex/csl001-sub012a-oa03
if ($LASTEXITCODE -ne 0) { throw 'Could not fetch the SUB-012A branch.' }
git switch --detach $Commit
if ($LASTEXITCODE -ne 0 -or (git rev-parse HEAD) -ne $Commit) { throw 'Checkout pin mismatch.' }

$Hashes = @{
    '.\scripts\csl001_alpaca_probe.py' = '419782790f1ad6b988d6ff80384a5657ac65c709189ff5be431594e208dfe644'
    '.\scripts\csl001_data_probe.py' = '34ded241a51560091a0402f33b10c58b51599897b78b3aced376b1290359871f'
    '.\scripts\csl001_sub005_replay.py' = 'df65f241521b45c08d764e0845f3f7d0e086f9d8b75ba7524708f907c8578f1d'
}
foreach ($Path in $Hashes.Keys) {
    if ((Get-FileHash -LiteralPath $Path -Algorithm SHA256 -ErrorAction Stop).Hash -ne $Hashes[$Path]) {
        throw "Source hash mismatch: $Path"
    }
}
py -3.12 --version
if ($LASTEXITCODE -ne 0) { throw 'Python 3.12 is unavailable.' }
py -3.12 -B -m unittest discover -s tests -v
if ($LASTEXITCODE -ne 0) { throw 'Synthetic tests failed.' }
$Probe = '.\scripts\csl001_alpaca_probe.py'
$End = '2026-11-30T00:00:00Z'
$PlanJson = py -3.12 -B $Probe --end $End --days 90 --quote-samples 2000
if ($LASTEXITCODE -ne 0) { throw 'Offline plan failed.' }
$Plan = $PlanJson | ConvertFrom-Json -ErrorAction Stop
if ($Plan.report_version -ne 5 -or $Plan.status -ne 'planned' -or
    $Plan.window.quote_samples -ne 2000 -or
    $Plan.window.sample_closes_sha256 -ne '1afb74e15bc99fd26977a8a0955cd57c0243e75a671d11c8507454e9e4776ed8') {
    throw 'Frozen plan mismatch.'
}
$PlanJson
```

Return the commit, source-hash verification outcome, Python version, test output, and plan JSON to GPT. Attempt 04 requires a separate release.
