# SUB-001 Codex handoff for CC-02 review

Activation: NONE.

- **CLAIM_BASIS: OBSERVED. EVIDENCE_LIFECYCLE: SOURCE-REVIEWED.** CC-01 pins
  remain Claude `ab978b157df8c94977a309e63b5eb6c3b6113d61` and Codex
  `87bd46caed592be0e47c3389154090735a06bb64`. This branch builds on the
  separately published Codex audit `38e9707439f9783b4e81dc31ae4eca22922df005`.
  The Claude branch and Coinbase source were not edited. Codex inspected the
  pinned feasibility requirements, its own probe and synthetic fixtures.
  The dispatch reports Gemini had no direct access to the pinned source and
  no repository push access. The full challenge was not supplied on this branch.
- **CLAIM_BASIS: COMPUTED. EVIDENCE_LIFECYCLE: COMPUTED.** Nineteen synthetic
  tests passed on Linux Python 3.12.14. Coverage includes replacement of both
  files and manifest, missing anchors, fourth-page completion, token ambiguity,
  cross-page ordering, and windows with no in-scope quote observations.
- **CLAIM_BASIS: UNVERIFIED. EVIDENCE_LIFECYCLE: INCONCLUSIVE.** No Alpaca
  requests ran. Windows runtime execution remains unverified. The work prepares
  checks for availability and structural integrity. Statistical suitability,
  execution-model validity, and incremental economic value remain separate.

## CC-02 interface changes

| Item | Engineering behavior |
| --- | --- |
| SUB-03 | Report schema is now version 3. The sealed report contains SHA-256 of the two probe source files. A revision requires a successful first run with the same schema, source bytes, window, sample plan, UTC-day inventory and the 24-hour start interval. Its report records the first run's externally anchored seal digest. Record the accepted Git commit separately in the custody record. |
| SUB-04 | The probe emits `seal_sha256` on stdout for a completed or handled failed collection. Retain the digest independently of the snapshot directory. Standalone offline verification and revision preflight compare the manifest bytes against that supplied digest before checking its inventory and file hashes. A replaced manifest plus replaced files cannot verify against the original digest. A receipt kept only with the snapshot provides no independent custody or timestamp. |
| Pagination | Reject duplicate JSON member names so a later token cannot silently override an earlier one. The four-page limit and request windows remain unchanged. A completed fourth page is accepted; a further continuation fails with endpoint kind, query bounds, and received row count. An inconclusive bounded history lookup remains a collection failure. |
| Quote accounting | Preserve ordering diagnostics across page boundaries. Sampled windows with data are distinct from quote observations inside the pilot window. With zero in-window observations the sampled-gap statistic is null. The optional midpoint diagnostic now distinguishes eligible openings from comparable quotes. No metric is labeled continuous quote coverage. |

## Staged Windows execution and independent custody

Use these commands only after GPT closure, an accepted CC-02 commit and window,
and the separate founder execution release. From the repository root, run the
CC-01 audit's offline test and plan preflight against the final implementation
commit. The following stages use the proposed CC-01 window carried forward
for review. Supply amended inputs if the accepted CC-02 record changes them.

```powershell
$Commit = '<full accepted CC-02 implementation commit>'
git switch --detach $Commit
if ($LASTEXITCODE -ne 0 -or (git rev-parse HEAD).Trim() -ne $Commit) { throw 'Checkout mismatch' }
py -3.12 -B -m unittest discover -s tests -v
if ($LASTEXITCODE -ne 0) { throw 'Synthetic tests failed' }
$End = '2026-11-30T00:00:00Z'
py -3.12 -B .\scripts\csl001_alpaca_probe.py --end $End --days 90 --quote-samples 2000
if ($LASTEXITCODE -ne 0) { throw 'Offline plan failed' }
$Root = Join-Path (Split-Path -Parent (Get-Location).Path) 'CSL001-Alpaca-Evidence'
New-Item -ItemType Directory -Path $Root -Force | Out-Null
$Run1 = Join-Path $Root 'run-01'
$Run2 = Join-Path $Root 'run-02'
```

After release, collect run 1 and display the receipt even if the process exits
with a collection failure. Preserve the entire output directory.

```powershell
$Receipt1 = py -3.12 -B .\scripts\csl001_alpaca_probe.py --end $End --days 90 --quote-samples 2000 --request --output $Run1
$Exit1 = $LASTEXITCODE
$Receipt1
if ($Exit1 -ne 0) { throw 'Run 1 failed. Retain its output and receipt.' }
```

At collection, enter the emitted digest, run identifier, checkout commit and
UTC collection time in the founder's separately controlled evidence record.
Record handled failures there too when a receipt exists. For verification and
revision, retrieve the digest from that record. Computing it again from the
snapshot under review would skip the independent check.

At least 24 hours after run 1 began, use the same accepted checkout, arguments
and paths. Verify run 1 without network access before attempting the revision.

```powershell
$Anchor1 = '<run-01 seal_sha256 from the separately controlled record>'
py -3.12 -B .\scripts\csl001_alpaca_probe.py --verify-snapshot $Run1 --expected-seal-sha256 $Anchor1
if ($LASTEXITCODE -ne 0) { throw 'Run 1 verification failed' }
$Receipt2 = py -3.12 -B .\scripts\csl001_alpaca_probe.py --end $End --days 90 --quote-samples 2000 --request --output $Run2 --revision-of $Run1 --expected-seal-sha256 $Anchor1
$Exit2 = $LASTEXITCODE
$Receipt2
if ($Exit2 -ne 0) { throw 'Run 2 failed. Retain its output and receipt.' }
```

Record the run 2 digest independently and verify it with the same offline
command using the run 2 path and receipt. Keep both raw snapshot directories.
