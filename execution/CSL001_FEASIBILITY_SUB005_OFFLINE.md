# CSL-001 SUB-005 fee isolation and displayed-size investigation

Activation: NONE. This is an offline evidence procedure.

## Fee failure and proposed OA-02 separation

**CLAIM_BASIS: OBSERVED · EVIDENCE_LIFECYCLE: SOURCE-REVIEWED.** At collection
commit `9a4128fd8c3f46e728589a16c5448a15675b374d`, the probe assigns its
history, bars and quote metrics to the report before fetching the fee page.
The final GET raised HTTP 403. The outer error handler wrote the accumulated
fields into `failure.json` and sealed the attempt. The transport summary
assignment and successful report write were never reached.

For OA-02, record market-data collection status separately from fee-provenance
status. Seal the completed market-data outputs and the retrieval attempt or
failure evidence with distinct statuses. An unavailable fee source leaves
PR-7 **UNVERIFIED**. Preserve its HTTP status, URL, and retained bytes, and
accept separately retained and reviewed fee evidence only under the amended
specification. Preserve the historical failure status, snapshot and seal
digest. The replay refactor extracts the market-data functions without
changing the live fee behavior or applying OA-02.

## Reconstruction scope

**CLAIM_BASIS: DERIVED · EVIDENCE_LIFECYCLE: PROPOSED.** The retained history,
bars and quotes can be reconstructed without network access if the external
seal and the complete request log verify. The tool checks the specimen's
failure reason, source hashes, start, frozen plan, and terminal fee 403.
It replays recorded request URLs and continuations in order, matches page
bytes to the log, and requires every market request to be consumed. The log
has request-start seconds, so replay uses those seconds as a conservative
lower bound for the original retrieval time. Any row after that bound makes
the replay fail. History, bar and quote outputs are compared to the sealed
failure record, including counts, canonical daily hashes, quantiles and
notional coverage.

The request count and logged HTTP evidence are recoverable. Exact elapsed
monotonic time, original nanosecond retrieval times, and the missing fee
document are unavailable from this evidence. PR-6 still requires an eligible
comparison under FD17. Admission of the derived JSON is a review decision.
The tool uses the same measurement functions, so a match reproduces the
calculations from raw bytes without independently validating the algorithms.

**CLAIM_BASIS: UNVERIFIED · EVIDENCE_LIFECYCLE: INCONCLUSIVE.** The founder's
Attempt 02 files were unavailable in this workspace. The reported seal
`2428a2acb569a3c6ac5220c14fb351847d3795e97cc05543810af8ddb657346a`,
partial market metrics and $79 medians have not been verified from the retained
bytes here. Original collection and formal feasibility remain failed and
UNVERIFIED, respectively.

## Displayed-size calculation

**CLAIM_BASIS: DOCUMENTED · EVIDENCE_LIFECYCLE: SOURCE-REVIEWED.** Alpaca's
official SDK maps `bp`, `ap`, `bs` and `as` directly to bid price, ask
price, bid size and ask size. Its historical BTC/USD quote fixture uses
`bp=29058`, `bs=0.3544`, `ap=29059`, and `as=3.252`. This supports
reading size as fractional BTC and price as USD per BTC, with no lot
multiplier. The SDK mapping and fixture establish the field mapping and
expected representation. The hosted historical and real-time documentation
requests returned HTTP 403, so an explicit unit declaration from those pages
was unavailable. [Alpaca SDK raw-field mapping](https://github.com/alpacahq/alpaca-py/blob/bcb514051ed51e7a4be0c1ff28a11a3441d1b063/alpaca/data/mappings.py#L18) · [Official historical crypto quote fixture](https://github.com/alpacahq/alpaca-py/blob/bcb514051ed51e7a4be0c1ff28a11a3441d1b063/tests/data/test_historical_crypto_data.py#L150)

**CLAIM_BASIS: COMPUTED · EVIDENCE_LIFECYCLE: COMPUTED.** The probe uses Decimal
and multiplies each side's price by its own size. It selects the last quote
at or before close + 10 seconds in API tie order, applies the validity rules,
and takes nearest-rank quantiles across valid quotes. The both-side thresholds
count a sample only when the smaller of the two side notionals meets the
threshold. The denominator is all 2,000 samples. A synthetic fractional BTC
quantity at a price near $100,000 produces approximately $79 with this exact
calculation. All 24 local synthetic tests passed with Python 3.12.14.

There is no evident conversion error. The reported medians are consistent
with small displayed quantities, conditional on the raw check below. Zero
both-side coverage at $500, $1,000 and $3,000 merits execution-model review.
Displayed top-of-book size cannot establish executable size or fill quality.

## Windows offline procedure

Use the existing checkout. Fetch the replay branch through Git first if the
pinned commit is absent locally. The replay itself performs no GETs and writes
nothing to the source snapshot.

```powershell
Set-Location -LiteralPath (Join-Path $HOME 'Agora-CSL-CC02') -ErrorAction Stop
$ReplayCommit = '72f9f8c09a57a88e1ef454a90dab8a36b37b1c8c'
$Dirty = git status --porcelain
if ($LASTEXITCODE -ne 0 -or $Dirty) { throw 'Use a clean checkout.' }
git switch --detach $ReplayCommit
if ($LASTEXITCODE -ne 0 -or (git rev-parse HEAD) -ne $ReplayCommit) { throw 'Replay commit mismatch.' }

$Root = Join-Path $HOME 'CSL001-Alpaca-Evidence'
$Snapshot = Join-Path $Root 'run-01-attempt-02'
$Anchor = '<digest from independent custody for Run 01 Attempt 02>'
if ($Anchor -ne '2428a2acb569a3c6ac5220c14fb351847d3795e97cc05543810af8ddb657346a') {
    throw 'Independent anchor does not match the reported attempt.'
}
$Derived = Join-Path $Root 'run-01-attempt-02.derived-sub005.json'
if (Test-Path -LiteralPath $Derived) { throw 'Derived artifact already exists.' }
$Replay = py -3.12 -B .\scripts\csl001_sub005_replay.py $Snapshot --expected-seal-sha256 $Anchor
$ReplayExit = $LASTEXITCODE
if ($Replay) { $Replay | Set-Content -LiteralPath $Derived -Encoding UTF8 -ErrorAction Stop }
if ($ReplayExit -ne 0) { throw 'Replay verification failed or metrics differ. Preserve any derived output.' }

$Result = $Replay | ConvertFrom-Json
$Result.matches_failure_record
$Result.measurements.quotes.latencies_seconds.'10' | ConvertTo-Json -Depth 8
Get-FileHash -LiteralPath $Derived -Algorithm SHA256
```

After seal verification, spot-check the independent multiplication below.
It selects the first successful paginated sample response that has quote rows,
prints raw price and size plus each exact Decimal product, and identifies the
source file. This is a row-level check. Use the derived artifact for the
aggregate prevailing-quote medians.

```powershell
@'
import json, sys
from decimal import Decimal
from pathlib import Path

folder = Path(sys.argv[1])
for line in (folder / "requests.jsonl").read_bytes().splitlines():
    event = json.loads(line)
    url = event["url"]
    if event.get("status") != 200 or "/quotes?" not in url or "limit=1000" not in url:
        continue
    rows = (json.loads((folder / event["file"]).read_bytes(), parse_float=Decimal)
            .get("quotes") or {}).get("BTC/USD", [])
    if rows:
        print(event["file"], url)
        for row in rows[:5]:
            print(row["t"], "bp", row["bp"], "bs", row["bs"], "bid USD",
                  row["bp"] * row["bs"], "ap", row["ap"], "as", row["as"],
                  "ask USD", row["ap"] * row["as"])
        break
else:
    raise SystemExit("No populated sampled quote page")
'@ | py -3.12 -B - $Snapshot
if ($LASTEXITCODE -ne 0) { throw 'Raw quote spot check failed.' }
```

Return the replay commit, independently held anchor, derived JSON and its
SHA-256, comparison booleans and spot-check output through GPT. Retain the
original source directory unchanged. Windows runtime validation of the replay
procedure remains outstanding.
