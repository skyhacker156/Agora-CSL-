"""Collect outcome-blind BTC/USD feasibility evidence from Alpaca US crypto."""

import argparse
from bisect import bisect_right
from collections import Counter
from datetime import datetime, timezone
from decimal import Decimal
from hashlib import sha256
from http.client import HTTPException
import json
import math
from pathlib import Path
import re
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, build_opener

if __package__:
    from .csl001_data_probe import NoRedirect, utc_text
else:
    from csl001_data_probe import NoRedirect, utc_text

REPORT_VERSION = 5
SYMBOL = "BTC/USD"
DATA = "https://data.alpaca.markets/v1beta3/crypto/us"
FEES = "https://docs.alpaca.markets/docs/crypto-fees"
NS = 10**9
SLOT = 300
DAY = 86400
LIMIT = 1000
MAX_BYTES = 1024 * 1024
MAX_REQUESTS = 8500
RETRY_BACKOFF_SECONDS = (2, 4, 8)
MAX_REQUEST_ATTEMPTS = 1 + len(RETRY_BACKOFF_SECONDS)
SOCKET_TIMEOUT_SECONDS = 10
MAX_RETRY_AFTER_SECONDS = 30
RETRYABLE_HTTP_STATUSES = {500, 502, 503, 504}
MAX_BAR_PAGES = 4
MAX_QUOTE_PAGES = 16
LATENCIES = (0, 10, 60)
NOTIONALS = (500, 1000, 3000)


def timestamp(value):
    match = re.fullmatch(r"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)(?:\.(\d{1,9}))?Z",
                         value if isinstance(value, str) else "")
    if not match:
        raise ValueError("expected RFC 3339 UTC timestamp ending in Z")
    seconds = datetime.strptime(match[1], "%Y-%m-%dT%H:%M:%S")
    return int(seconds.replace(tzinfo=timezone.utc).timestamp()) * NS + int(
        (match[2] or "").ljust(9, "0"))


def encode(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), default=str).encode()


def digest(body):
    return sha256(body).hexdigest()


def numeric(value):
    if type(value) not in (int, Decimal) or not Decimal(value).is_finite():
        raise ValueError("malformed numeric field")
    return Decimal(value)


def data_url(kind, start, end, limit=LIMIT, token=None):
    if kind not in ("bars", "quotes"):
        raise ValueError("unknown endpoint")
    params = {"symbols": SYMBOL, "start": utc_text(start), "end": utc_text(end),
              "limit": limit, "sort": "asc"}
    if kind == "bars":
        params["timeframe"] = "5Min"
    if token is not None:
        params["page_token"] = token
    return f"{DATA}/{kind}?{urlencode(params)}"


class RetrievalError(ValueError):
    def __init__(self, message, status=None):
        super().__init__(message)
        self.status = status


def socket_error_class(error):
    cause = error.reason if isinstance(error, URLError) else error
    if isinstance(cause, TimeoutError):
        return "timeout"
    if isinstance(cause, ConnectionResetError):
        return "connection_reset"
    if isinstance(cause, ConnectionRefusedError):
        return "connection_refused"
    return None


class Transport:
    def __init__(self, output):
        self.output = output
        self.open = build_opener(NoRedirect()).open
        self.requests = 0
        self.logical_requests = 0
        self.last_request = None

    def get(self, url):
        if url != FEES and not url.startswith((f"{DATA}/bars?", f"{DATA}/quotes?")):
            raise ValueError("endpoint outside Alpaca probe allowlist")
        self.logical_requests += 1
        for attempt in range(1, MAX_REQUEST_ATTEMPTS + 1):
            if self.requests >= MAX_REQUESTS:
                raise RetrievalError("global HTTP request budget exhausted")
            if self.last_request is not None:
                time.sleep(max(0, 0.35 - (time.monotonic() - self.last_request)))
            self.last_request = time.monotonic()
            self.requests += 1
            entry = {"url": url, "request": self.requests, "attempt": attempt,
                     "logical_request": self.logical_requests, "requested_utc": utc_text(int(time.time()))}
            try:
                body = self.retrieve(url, entry)
            except RetrievalError as exc:
                delay = self.retry_delay(entry, attempt) if attempt < MAX_REQUEST_ATTEMPTS else None
                budget_exhausted = delay is not None and self.requests >= MAX_REQUESTS
                entry.update(error=str(exc), retry_backoff_seconds=None if budget_exhausted else delay)
                self.log_attempt(entry)
                if budget_exhausted:
                    raise RetrievalError(f"global HTTP request budget exhausted after: {exc}",
                                         exc.status) from exc
                if delay is None:
                    raise
                time.sleep(delay)
            except OSError as exc:
                self.log_attempt({**entry, "stage": "storage", "error_class": "storage_error",
                                  "error": str(exc), "retry_backoff_seconds": None})
                raise
            else:
                self.log_attempt({**entry, "error_class": None, "retry_backoff_seconds": None})
                return body, time.time_ns()

    def retrieve(self, url, entry):
        try:
            response = self.open(Request(url, method="GET"), timeout=SOCKET_TIMEOUT_SECONDS)
        except HTTPError as exc:
            response = exc
        except OSError as exc:
            entry.update(stage="open", error_class=socket_error_class(exc) or "open_error")
            raise RetrievalError(str(exc)) from exc
        status = response.code
        entry.update(status=status, headers={})
        try:
            with response:
                entry["headers"] = {key.lower(): value for key, value in response.headers.items()
                                    if key.lower().startswith("x-ratelimit") or key.lower() == "retry-after"}
                body = response.read(MAX_BYTES + 1)
        except (OSError, HTTPException) as exc:
            entry.update(stage="read", error_class=socket_error_class(exc) or "read_error")
            raise RetrievalError(f"response read failed: {exc}", status) from exc
        entry["bytes"] = len(body)
        if len(body) > MAX_BYTES:
            entry.update(stage="read", error_class="response_size_limit")
            raise RetrievalError("oversize response", status)
        filename = f"response-{self.requests:05}.bin"
        (self.output / filename).write_bytes(body)
        entry.update(sha256=digest(body), file=filename)
        if status != 200:
            entry.update(stage="http", error_class=f"http_{status}")
            raise RetrievalError(f"{url}: HTTP {status}", status)
        return body

    @staticmethod
    def retry_delay(entry, attempt):
        status = entry.get("status")
        if entry["error_class"] in {"timeout", "connection_reset", "connection_refused"}:
            if status is None or status == 200 or status in RETRYABLE_HTTP_STATUSES:
                return RETRY_BACKOFF_SECONDS[attempt - 1]
        if entry["stage"] == "http":
            if status in RETRYABLE_HTTP_STATUSES:
                return RETRY_BACKOFF_SECONDS[attempt - 1]
            if status == 429:
                wait = entry["headers"].get("retry-after", "2")
                if wait.isascii() and wait.isdecimal() and len(wait) <= 2 and int(wait) <= MAX_RETRY_AFTER_SECONDS:
                    return int(wait)
        return None

    def log_attempt(self, entry):
        self.log({**entry, "elapsed_seconds": time.monotonic() - self.last_request})

    def log(self, entry):
        with (self.output / "requests.jsonl").open("ab") as log:
            log.write(encode(entry) + b"\n")


def unique_json_object(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate JSON member in Alpaca response")
    return result


def fetch_rows(http, kind, start, end, *, earliest=False):
    rows = []
    tokens = set()
    token = None
    page_budget = 1 if earliest else {"bars": MAX_BAR_PAGES, "quotes": MAX_QUOTE_PAGES}[kind]
    for _ in range(page_budget):
        body, fetched = http.get(data_url(kind, start, end, 1 if earliest else LIMIT, token))
        payload = json.loads(body, parse_float=Decimal, object_pairs_hook=unique_json_object)
        if not isinstance(payload, dict) or kind not in payload or "next_page_token" not in payload:
            raise ValueError(f"malformed {kind} envelope")
        grouped = payload[kind]
        page = [] if grouped is None else grouped.get(SYMBOL, []) if isinstance(grouped, dict) else None
        if (not isinstance(page, list) or len(page) > (1 if earliest else LIMIT)
                or (isinstance(grouped, dict) and set(grouped) - {SYMBOL})):
            raise ValueError(f"malformed {kind} symbol rows")
        for row in page:
            if not isinstance(row, dict) or "t" not in row:
                raise ValueError(f"malformed {kind} row")
            stamp = timestamp(row["t"])
            if not start * NS <= stamp <= end * NS or stamp > fetched:
                raise ValueError(f"{kind} timestamp outside requested bounds or after retrieval")
            rows.append((stamp, row))
        token = payload["next_page_token"]
        if token is not None and (not isinstance(token, str) or not token or len(token) > 2048):
            raise ValueError("invalid pagination token")
        if earliest:
            if not rows and token is not None:
                raise ValueError(f"{kind} history lookup inconclusive: empty first page has a continuation")
            return rows
        if token is None:
            return rows
        if token in tokens:
            raise ValueError("repeated pagination token")
        tokens.add(token)
    raise ValueError(f"{kind} page budget exhausted for {utc_text(start)} through "
                     f"{utc_text(end)} after {page_budget} pages and {len(rows)} rows")


def ratio(numerator, denominator):
    return numerator / denominator if denominator else None


def bar_metrics(rows, start, end):
    fields = ("o", "h", "l", "c", "v", "n")
    bars = {}
    seen = set()
    defects = Counter()
    excluded = set()
    previous = -1
    defective_rows = timestamp_defective_rows = 0
    for stamp, row in rows:
        try:
            opening, high, low, close, volume, trades = (numeric(row[key]) for key in fields)
        except KeyError as exc:
            raise ValueError(f"missing bar field {exc}") from exc
        if type(row["n"]) is not int or volume < 0 or trades < 0:
            raise ValueError("invalid bar volume or trade count")
        if stamp == end * NS:
            continue
        nonascending = stamp <= previous
        duplicate = stamp in seen
        misaligned = bool(stamp % (SLOT * NS))
        invalid_ohlc = low <= 0 or not (low <= opening <= high and low <= close <= high)
        for name, found in (("nonascending", nonascending), ("duplicate", duplicate),
                            ("misaligned", misaligned), ("ohlc_invalid", invalid_ohlc)):
            defects[name] += found
        timestamp_defective_rows += nonascending or duplicate or misaligned
        defective_rows += nonascending or duplicate or misaligned or invalid_ohlc
        if nonascending or duplicate:
            excluded.add(stamp)
        previous = stamp
        seen.add(stamp)
        if not misaligned and not invalid_ohlc:
            bars[stamp // NS] = (row, volume == 0, volume == 0 or trades == 0)
    for stamp in excluded:
        if stamp % (SLOT * NS) == 0:
            bars.pop(stamp // NS, None)

    daily = {}
    streak = 0
    gaps = []
    present_window = []
    majority = windows = 0
    for slot in range(start, end, SLOT):
        day = utc_text(slot)[:10]
        daily.setdefault(day, {"expected": 0, "rows": [], "zero": 0, "derived": 0})
        bucket = daily[day]
        bucket["expected"] += 1
        if slot not in bars:
            streak += 1
            present_window.clear()
            continue
        if streak:
            gaps.append(streak)
            streak = 0
        row, zero, derived = bars[slot]
        bucket["rows"].append({
            **{key: str(numeric(row[key]).normalize()) for key in fields},
            "t": utc_text(slot),
            **({"vw": str(numeric(row["vw"]).normalize())} if "vw" in row else {}),
        })
        bucket["zero"] += zero
        bucket["derived"] += derived
        present_window.append(derived)
        if len(present_window) == 12:
            windows += 1
            majority += sum(present_window) > 6
            del present_window[0]
    if streak:
        gaps.append(streak)
    for bucket in daily.values():
        day_rows = bucket.pop("rows")
        bucket.update(present=len(day_rows), sha256=digest(encode(day_rows)),
                      missing_share=ratio(bucket["expected"] - len(day_rows), bucket["expected"]),
                      zero_share=ratio(bucket["zero"], len(day_rows)),
                      derived_share=ratio(bucket["derived"], len(day_rows)))
    expected = (end - start) // SLOT
    return bars, {
        "expected": expected, "present": len(bars), "missing_slots": expected - len(bars),
        "raw_rows_in_window": len(rows) - sum(stamp == end * NS for stamp, _ in rows),
        "raw_defective_rows": defective_rows, "timestamp_defective_rows": timestamp_defective_rows,
        "defects": defects, "daily": daily,
        "missing_share": ratio(expected - len(bars), expected),
        "longest_missing_slots": max(gaps, default=0),
        "missing_runs_over_12": sum(gap > 12 for gap in gaps),
        "days_over_20pct_missing": sum(day["missing_share"] > .2 for day in daily.values()),
        "zero_volume_share": ratio(sum(item[1] for item in bars.values()), len(bars)),
        "quote_derived_share": ratio(sum(item[2] for item in bars.values()), len(bars)),
        "complete_12_bar_windows": windows, "majority_derived_share": ratio(majority, windows),
    }


def quote_fields(row):
    try:
        return tuple(numeric(row[field]) for field in ("bp", "ap", "bs", "as"))
    except KeyError as exc:
        raise ValueError(f"missing quote field {exc}") from exc


def quote_at(quotes, stamps, instant):
    index = bisect_right(stamps, instant) - 1
    if index < 0:
        return "missing", None
    if instant - stamps[index] > 60 * NS:
        return "stale", None
    bid, ask, bid_size, ask_size = quotes[index][1]
    if bid <= 0 or ask <= bid:
        return "invalid_prices", None
    if min(bid_size, ask_size) <= 0:
        return "invalid_size", None
    midpoint = (bid + ask) / 2
    spread = (ask - bid) / midpoint * 10000
    if spread > 100:
        return "spread_cap", None
    return "valid", (midpoint, spread, bid * bid_size, ask * ask_size)


def quantiles(values):
    values = sorted(values)
    return {f"p{p}": values[math.ceil(len(values) * p / 100) - 1]
            for p in (50, 75, 90, 99)} if values else {}


def quote_metrics(samples, bars, start=None, end=None):
    reasons = {delay: Counter() for delay in LATENCIES}
    values = {delay: [] for delay in LATENCIES}
    delays = []
    sample_count = present = ordering = ties = cross_checked = cross_pass = 0
    in_window_observations = cross_comparable = 0
    previous_stamp = start * NS if start is not None else None
    largest_gap = 0
    for close, rows in samples:
        sample_count += 1
        present += bool(rows)
        ordering += sum(b[0] < a[0] for a, b in zip(rows, rows[1:]))
        quotes = sorted(((stamp, quote_fields(row)) for stamp, row in rows), key=lambda pair: pair[0])
        stamps = [stamp for stamp, _ in quotes]
        if previous_stamp is not None:
            for stamp in stamps:
                if start * NS <= stamp <= end * NS:
                    in_window_observations += 1
                    largest_gap = max(largest_gap, stamp - previous_stamp)
                    previous_stamp = stamp
        ties += sum(a == b for a, b in zip(stamps, stamps[1:]))
        index = bisect_right(stamps, close * NS - 1)
        if index < len(stamps):
            delays.append(Decimal(stamps[index] - close * NS) / NS)
        for delay in LATENCIES:
            reason, metrics = quote_at(quotes, stamps, (close + delay) * NS)
            reasons[delay][reason] += 1
            if metrics is not None:
                values[delay].append(metrics[1:])
        if close in bars and bars[close][2]:
            cross_checked += 1
            prevailing = bisect_right(stamps, close * NS) - 1
            if prevailing >= 0:
                bid, ask, _, _ = quotes[prevailing][1]
                row = bars[close][0]
                if bid > 0 and ask > bid:
                    cross_comparable += 1
                    cross_pass += row["l"] <= (bid + ask) / 2 <= row["h"]
    result = {}
    for delay in LATENCIES:
        valid = values[delay]
        spreads = [item[0] for item in valid]
        result[str(delay)] = {
            "coverage": ratio(len(valid), sample_count), "valid_count": len(valid),
            "reasons": reasons[delay],
            "spread_bps": quantiles(spreads), "median_half_spread_bps": quantiles(
                [spread / 2 for spread in spreads]).get("p50"),
            "bid_usd": quantiles([item[1] for item in valid]),
            "ask_usd": quantiles([item[2] for item in valid]),
            "both_sides_counts": {
                str(size): sum(min(bid, ask) >= size for _, bid, ask in valid) for size in NOTIONALS},
        }
        counts = result[str(delay)]["both_sides_counts"]
        result[str(delay)].update(
            both_sides_share_of_samples={size: ratio(count, sample_count) for size, count in counts.items()},
            both_sides_share_of_valid={size: ratio(count, len(valid)) for size, count in counts.items()},
        )
        # Reasons and size counts retain their denominator independently of any threshold.
    report = {
        "sample_count": sample_count, "windows_with_quotes": present,
        "returned_share": ratio(present, sample_count), "latencies_seconds": result,
        "ordering_violations": ordering, "equal_timestamp_pairs": ties,
        "first_quote_delay_seconds": quantiles(delays),
        "first_quote_delay_censored": sample_count - len(delays),
        "cross_feed_diagnostic": {"checked": cross_checked, "inside_range": cross_pass,
                                  "share": ratio(cross_pass, cross_checked),
                                  "comparable": cross_comparable,
                                  "share_of_comparable": ratio(cross_pass, cross_comparable)},
    }
    if previous_stamp is not None:
        largest_gap = max(largest_gap, end * NS - previous_stamp) / NS
        report["largest_gap_between_observations_seconds"] = (
            largest_gap if in_window_observations else None)
        report["in_window_sampled_quote_rows"] = in_window_observations
        report["continuity_measurement"] = "sampled_observations_only"
    return report


def plan(end, days, sample_count, now):
    if not 1 <= days <= 90 or not 1 <= sample_count <= min(2000, days * 288):
        raise ValueError("use 1–90 days and 1–2000 samples, at most one per slot")
    start = end - days * DAY
    if end % DAY or start < 0 or end + 120 > now:
        raise ValueError("end must be UTC midnight with the final quote window completed")
    slots = days * 288
    closes = [start + ((index * slots // sample_count) + 1) * SLOT
              for index in range(sample_count)]
    return start, closes


def seal(output):
    hashes = {file.name: digest(file.read_bytes()) for file in sorted(output.iterdir())
              if file.is_file() and file.name != "seal.json"}
    body = encode(hashes) + b"\n"
    with (output / "seal.json").open("xb") as stream:
        stream.write(body)
    return digest(body)


def verify_snapshot(folder, expected_digest):
    if not re.fullmatch(r"[0-9a-fA-F]{64}", expected_digest):
        raise ValueError("expected an external seal SHA-256 in hexadecimal")
    files = {file.name: file for file in folder.iterdir()}
    for file in files.values():
        if file.is_symlink() or not file.is_file():
            raise ValueError(f"snapshot contains a nonregular entry: {file.name}")
    if "seal.json" not in files:
        raise ValueError("snapshot has no seal")
    body = files.pop("seal.json").read_bytes()
    if digest(body) != expected_digest.lower():
        raise ValueError("seal SHA-256 does not match the external anchor")
    manifest = json.loads(body)
    if not isinstance(manifest, dict) or manifest.keys() != files.keys():
        raise ValueError("snapshot has missing or unexpected files")
    for name, expected in manifest.items():
        if digest(files[name].read_bytes()) != expected:
            raise ValueError(f"snapshot hash mismatch: {name}")

    if "failure.json" in files:
        record = json.loads(files["failure.json"].read_bytes())
        if record["status"] != "failed":
            raise ValueError("invalid failure record")
    else:
        required = {"report.json", "sample-closes.json", "requests.jsonl"}
        if not required <= files.keys():
            raise ValueError("snapshot has no complete collection record")
        record = json.loads(files["report.json"].read_bytes())
        if record["status"] != "collected":
            raise ValueError("invalid collection record")
        if record["window"]["sample_closes_sha256"] != manifest["sample-closes.json"]:
            raise ValueError("sample-close digest does not match the report")
    return record


def compare(current, previous):
    if (previous["status"] != "collected"
            or current["report_version"] != previous.get("report_version")
            or current["implementation_sha256"] != previous.get("implementation_sha256")
            or current["window"] != previous["window"]):
        raise ValueError("prior run must be successful and use identical probe sources and inputs")
    if timestamp(current["started_utc"]) - timestamp(previous["started_utc"]) < DAY * NS:
        raise ValueError("revision runs must start at least 24 hours apart")
    before = previous["bars"]["daily"]
    after = current["bars"]["daily"]
    if before.keys() != after.keys():
        raise ValueError("prior and current UTC day inventory differ")
    days = {day: {"before": before[day], "after": after[day]}
            for day in after if before[day]["sha256"] != after[day]["sha256"]}
    return {"previous_started_utc": previous["started_utc"], "changed_days": days,
            "changed_day_count": len(days), "compared_day_count": len(after),
            "changed_share": ratio(len(days), len(after))}


def collect_market(http, start, end, closes, report, *, summarize_quotes=quote_metrics):
    origin = int(datetime(2015, 1, 1, tzinfo=timezone.utc).timestamp())
    history = {}
    for kind in ("bars", "quotes"):
        earliest = fetch_rows(http, kind, origin, end, earliest=True)
        if earliest:
            stamp, row = earliest[0]
            if kind == "quotes":
                quote_fields(row)
            else:
                if stamp % (SLOT * NS):
                    raise ValueError("earliest bar is off grid")
                bar_metrics(earliest, stamp // NS, stamp // NS + SLOT)
        history[kind] = {"earliest_at_or_after_2015": earliest[0][1]["t"] if earliest else None,
                         "age_days_at_end": (end * NS - earliest[0][0]) / (DAY * NS)
                         if earliest else None}
    report["history"] = history
    rows = []
    for lower in range(start, end, 3 * DAY):
        upper = min(lower + 3 * DAY, end)
        # Keep the final end boundary for validation, but avoid overlap across chunks.
        rows.extend(pair for pair in fetch_rows(http, "bars", lower, upper)
                    if upper == end or pair[0] < upper * NS)
    bars, report["bars"] = bar_metrics(rows, start, end)
    samples = ((close, fetch_rows(http, "quotes", close - 120, close + 120))
               for close in closes)
    report["quotes"] = summarize_quotes(samples, bars, start, end)


def collect(http, start, end, closes, report):
    began = time.monotonic()
    collect_market(http, start, end, closes, report)
    fee_record = {"source_url": FEES, "pr_7": "UNVERIFIED"}
    try:
        fees, fetched = http.get(FEES)
    except RetrievalError as exc:
        fee_record.update(status="unavailable", http_status=exc.status, error=str(exc))
    else:
        fee_record.update(status="retrieved", http_status=200, retrieved_utc=utc_text(fetched // NS),
                          sha256=digest(fees), tier_1_confirmation="manual_required")
    report["fees"] = fee_record
    report["transport"] = {"requests": http.requests, "wall_seconds": time.monotonic() - began,
                           "rows_per_page_limit": LIMIT, "page_budget": MAX_BAR_PAGES,
                           "quote_page_budget": MAX_QUOTE_PAGES, "request_budget": MAX_REQUESTS,
                           "max_request_attempts": MAX_REQUEST_ATTEMPTS,
                           "socket_timeout_seconds": SOCKET_TIMEOUT_SECONDS,
                           "retry_backoff_seconds": RETRY_BACKOFF_SECONDS,
                           "max_retry_after_seconds": MAX_RETRY_AFTER_SECONDS,
                           "logical_requests": http.logical_requests, "pagination": "next_page_token", "attempt_log": "requests.jsonl"}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--end", help="completed UTC midnight (YYYY-MM-DDT00:00:00Z)")
    parser.add_argument("--days", type=int, default=90)
    parser.add_argument("--quote-samples", type=int, default=2000)
    parser.add_argument("--request", action="store_true")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--revision-of", type=Path)
    parser.add_argument("--verify-snapshot", type=Path, help="verify a retained snapshot offline")
    parser.add_argument("--expected-seal-sha256", help="digest obtained from independent custody")
    args = parser.parse_args(argv)
    if args.verify_snapshot:
        if args.request or args.revision_of or args.output or args.end or not args.expected_seal_sha256:
            parser.error("--verify-snapshot requires --expected-seal-sha256 and runs alone")
    elif not args.end:
        parser.error("--end is required for planning and collection")
    elif (bool(args.revision_of) != bool(args.expected_seal_sha256)
          or (args.revision_of and not args.request)):
        parser.error("a revision requires --request, --revision-of and --expected-seal-sha256")
    output = None
    try:
        if args.verify_snapshot:
            record = verify_snapshot(args.verify_snapshot, args.expected_seal_sha256)
            print(encode({"snapshot_status": record["status"], "verification": "matched_external_digest",
                          "seal_sha256": args.expected_seal_sha256.lower()}).decode())
            return 0
        now = int(time.time())
        end_stamp = timestamp(args.end)
        if end_stamp % NS:
            raise ValueError("end cannot have fractional seconds")
        end = end_stamp // NS
        start, closes = plan(end, args.days, args.quote_samples, now)
        window = {
            "start_utc": utc_text(start), "end_utc": utc_text(end), "quote_samples": len(closes),
            "sample_closes_sha256": digest(encode(closes)), "sample_algorithm": "even-grid-v1",
            "quote_window_radius_seconds": 120, "history_search_start_utc": "2015-01-01T00:00:00Z",
        }
        report = {
            "report_version": REPORT_VERSION, "status": "planned", "venue": "Alpaca US crypto",
            "implementation_sha256": {
                name: digest(Path(__file__).with_name(name).read_bytes())
                for name in ("csl001_alpaca_probe.py", "csl001_data_probe.py")
            },
            "symbol": SYMBOL, "window": window, "started_utc": utc_text(now),
            "threshold_status": "UNVERIFIED", "threshold_scope": "Alpaca venue feasibility",
        }
        if args.request:
            if args.output is None:
                raise ValueError("--request requires a new output directory outside the clone")
            output_path = args.output.resolve()
            if output_path.is_relative_to(Path(__file__).resolve().parents[1]):
                raise ValueError("output must be outside the clone")
            previous = (verify_snapshot(args.revision_of, args.expected_seal_sha256)
                        if args.revision_of else None)
            if previous:
                if previous["status"] != "collected":
                    raise ValueError("revision requires a successful prior collection")
                # Validate the comparison before opening any network connection.
                compare({**report, "bars": previous["bars"]}, previous)
            output_path.mkdir()
            output = output_path
            (output / "sample-closes.json").write_bytes(encode(closes))
            collect(Transport(output), start, end, closes, report)
            report["status"] = "collected"
            if previous:
                report["revision"] = compare(report, previous)
                report["revision"]["previous_seal_sha256"] = args.expected_seal_sha256.lower()
            (output / "report.json").write_bytes(encode(report) + b"\n")
            report["seal_sha256"] = seal(output)
    except (ValueError, OSError, URLError, KeyError, TypeError, KeyboardInterrupt) as exc:
        error = str(exc) or type(exc).__name__
        if output is not None:
            failure = {**report, "status": "failed", "error": error}
            (output / "failure.json").write_bytes(encode(failure))
            print(encode({"status": "failed", "seal_sha256": seal(output)}).decode())
        parser.exit(1, f"probe failed: {error}\n")
    print(encode(report).decode())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
