# CSL-001 market-data feasibility probe

Activation: None. Coinbase Exchange is a candidate source for public BTC/USD
five-minute candles. Live access and historical coverage remain unverified.

## Reproduce the local checks

From the repository root, using Python 3.12 and the standard library:

```sh
python3 -m unittest discover -s tests -v
python3 scripts/csl001_data_probe.py --start 2020-01-01T00:00:00Z --bars 12
```

Six synthetic tests passed in Codex Cloud with Python 3.12.14. They covered
request limits, timestamp order and uniqueness, cadence, missing and incomplete
candles, OHLC and volume validation, response size, and CLI request and error
handling with a mocked transport. The request planner emitted the expected
one-hour UTC window without opening a connection. The date is illustrative and
does not designate a CSL-001 development or holdout window.

## Request and validation bounds

The probe defaults to planning only. For an authorized, completed feasibility
window outside any protected holdout, run the same CLI with `--request` and
the chosen start and candle count. The probe makes one public HTTPS GET to
`api.exchange.coinbase.com/products/BTC-USD/candles`, with no redirects,
pagination, retries, or credentials. It requests 1–60 candles, uses a
10-second socket timeout, and rejects responses above 128 KiB.

The validator expects newest-first rows, exact five-minute coverage and valid
OHLC and volume values. It discards a candle at the exclusive end boundary if
present and rejects other out-of-window rows. It reports request provenance,
validated count, response size, and SHA-256 of the response bytes. It prints
no candle values and saves no raw market data.

## Cloud network result

Cloud runtime reported network mode `restricted` and state `enforced`.
The effective host allowlist contained neither `api.exchange.coinbase.com`
(the public market-data endpoint) nor `api.github.com` (the GitHub API used
by the CLI to create pull requests). No request to either host was attempted
for this task. No alternate host or route was used. The local tests establish
probe behavior on synthetic inputs. Venue availability, live response format,
window coverage, and fees remain unverified.
