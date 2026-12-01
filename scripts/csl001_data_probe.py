"""Validate a bounded sample of public Coinbase Exchange BTC-USD candles."""

import argparse
import hashlib
import json
from datetime import datetime, timezone
from decimal import Decimal
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener

ENDPOINT = "https://api.exchange.coinbase.com/products/BTC-USD/candles"
INTERVAL = 300
MAX_BARS = 60
MAX_BYTES = 128 * 1024
TIMEOUT_SECONDS = 10


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def parse_start(value):
    try:
        return int(datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ")
                   .replace(tzinfo=timezone.utc).timestamp())
    except ValueError as exc:
        raise argparse.ArgumentTypeError("use UTC format YYYY-MM-DDTHH:MM:SSZ") from exc


def utc_text(epoch):
    return datetime.fromtimestamp(epoch, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def request_url(start, bars, now):
    if not 1 <= bars <= MAX_BARS:
        raise ValueError(f"bars must be between 1 and {MAX_BARS}")
    if start < 0 or start % INTERVAL:
        raise ValueError("start must be on a five-minute UTC boundary after the Unix epoch")
    end = start + bars * INTERVAL
    if end > now:
        raise ValueError("window must contain only completed candles")
    query = urlencode({"start": utc_text(start), "end": utc_text(end),
                       "granularity": INTERVAL})
    return f"{ENDPOINT}?{query}"


def fetch(url):
    request = Request(url, headers={"Accept": "application/json"}, method="GET")
    with build_opener(NoRedirect()).open(request, timeout=TIMEOUT_SECONDS) as response:
        if response.status != 200:
            raise ValueError(f"unexpected HTTP status {response.status}")
        body = response.read(MAX_BYTES + 1)
    if len(body) > MAX_BYTES:
        raise ValueError(f"response exceeds {MAX_BYTES} bytes")
    return body


def validate(body, start, bars, now):
    rows = json.loads(body, parse_float=Decimal)
    if not isinstance(rows, list) or len(rows) > MAX_BARS + 1:
        raise ValueError("expected a bounded array of candle rows")

    previous = None
    timestamps = set()
    end = start + bars * INTERVAL
    for row in rows:
        if not isinstance(row, list) or len(row) != 6:
            raise ValueError("expected candle fields [time, low, high, open, close, volume]")
        timestamp, low, high, opening, closing, volume = row
        if type(timestamp) is not int or timestamp % INTERVAL:
            raise ValueError("invalid candle timestamp or off-grid cadence")
        if previous is not None and timestamp >= previous:
            raise ValueError("expected unique timestamps in newest-first order")
        previous = timestamp
        if timestamp == end:
            # An inclusive end boundary can return one extra row. Exclude it.
            continue
        if not start <= timestamp < end:
            raise ValueError("candle outside the requested window")
        if timestamp + INTERVAL > now:
            raise ValueError("incomplete candle")
        if any(type(value) not in (int, Decimal) or not Decimal(value).is_finite()
               for value in (low, high, opening, closing, volume)):
            raise ValueError("non-finite or non-numeric candle field")
        if low <= 0 or high < low or not (low <= opening <= high and low <= closing <= high):
            raise ValueError("inconsistent OHLC prices")
        if volume < 0:
            raise ValueError("negative volume")
        timestamps.add(timestamp)

    expected = set(range(start, end, INTERVAL))
    if expected != timestamps:
        raise ValueError(f"missing {len(expected - timestamps)} requested candle(s)")
    return len(timestamps)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start", required=True, type=parse_start)
    parser.add_argument("--bars", type=int, default=12)
    parser.add_argument("--request", action="store_true",
                        help="perform one HTTPS GET after confirming network authorization")
    args = parser.parse_args(argv)
    now = datetime.now(timezone.utc).timestamp()
    try:
        url = request_url(args.start, args.bars, now)
        summary = {"url": url, "start_utc": utc_text(args.start),
                   "end_utc_exclusive": utc_text(args.start + args.bars * INTERVAL),
                   "granularity_seconds": INTERVAL, "requested_bars": args.bars}
        if args.request:
            body = fetch(url)
            summary.update(status="validated", candles=validate(body, args.start, args.bars, now),
                           response_bytes=len(body), response_sha256=hashlib.sha256(body).hexdigest())
        else:
            summary.update(status="planned")
    except (ValueError, URLError, OSError) as exc:
        parser.exit(1, f"probe failed: {exc}\n")
    print(json.dumps(summary, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
