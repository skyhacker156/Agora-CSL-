"""NONCANONICAL development artifact (see README.md here). CSL-001 Alpaca data probe (D02).

Authority: NONE. Research data feasibility only.

What this script does
  * GET requests to an allowlist of public endpoints: Alpaca v1beta3 crypto
    bars and quotes for BTC/USD, plus the Alpaca crypto fee documentation page.
  * No API keys, no account endpoints, no trading or order endpoints. The
    script never reads environment variables for credentials and never sends
    an Authorization or APCA-* header.
  * Measures bar availability, grid completeness, zero-volume share, quote
    coverage, quote delay, top-of-book size, pagination and rate-limit
    behaviour, snapshot hashes, revision against an earlier run, and fee-page
    provenance.

What this script must never do (enforced by test_probe.py)
  * Compute moving averages, crossover signals, ERG decisions, trade returns,
    or any C/B/D contrast. It outputs data-quality measurements only.

Python standard library only. Run with:  py -3.12 -I -B pilot/noncanonical/claude_probe/probe.py --help
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from datetime import datetime, timedelta, timezone
from decimal import Decimal

VERSION = "CSL-001-PROBE-0.2.0"
SYMBOL = "BTC/USD"
DATA_HOST = "data.alpaca.markets"
DOCS_HOST = "docs.alpaca.markets"
ALLOWED = {
    (DATA_HOST, "/v1beta3/crypto/us/bars"),
    (DATA_HOST, "/v1beta3/crypto/us/quotes"),
    (DOCS_HOST, "/docs/crypto-fees"),
}
FEE_URL = "https://docs.alpaca.markets/docs/crypto-fees"
SLOT_NS = 300 * 1_000_000_000
NS = 1_000_000_000
COMPLETED_LAG_NS = 3600 * NS          # a bar is "completed" 60 min after slot end
STALENESS_NS = 60 * NS                # prevailing quote must be <= 60 s old
LATENCIES_S = (0, 10, 60)             # decision latency lambda candidates
NOTIONALS_USD = (500, 1000, 3000)
SPREAD_CAP_BPS = Decimal(100)
PACE_S = 0.35                          # ~170 requests/minute ceiling
MAX_RETRIES = 6


class ProbeRefusal(Exception):
    """Raised when a safety or integrity precondition fails. Fail closed."""


# ---------------------------------------------------------------- time utils
_TS = re.compile(r"^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2}):(\d{2})(?:\.(\d{1,9}))?Z$")


def parse_ts_ns(s: str) -> int:
    m = _TS.match(s)
    if not m:
        raise ProbeRefusal(f"unparseable timestamp {s!r}")
    y, mo, d, h, mi, se, frac = m.groups()
    base = datetime(int(y), int(mo), int(d), int(h), int(mi), int(se), tzinfo=timezone.utc)
    return int(base.timestamp()) * NS + int((frac or "0").ljust(9, "0"))


def fmt_ns(ns: int) -> str:
    dt = datetime.fromtimestamp(ns // NS, tz=timezone.utc)
    return dt.strftime("%Y-%m-%dT%H:%M:%S") + (f".{ns % NS:09d}" if ns % NS else "") + "Z"


def day_of(ns: int) -> str:
    return datetime.fromtimestamp(ns // NS, tz=timezone.utc).strftime("%Y-%m-%d")


def quantiles(xs, qs=(0.5, 0.75, 0.9, 0.99)):
    """Nearest-rank quantiles on a sorted copy; returns strings for Decimals."""
    if not xs:
        return {str(q): None for q in qs}
    s = sorted(xs)
    out = {}
    for q in qs:
        k = max(0, min(len(s) - 1, int(-(-q * len(s) // 1)) - 1))
        out[str(q)] = str(s[k])
    return out


# ---------------------------------------------------------------- HTTP layer
class Http:
    """Allowlisted, unauthenticated GET client with pacing and a request log."""

    def __init__(self, opener=None, sleep=time.sleep, pace=PACE_S):
        self._open = opener or urllib.request.urlopen
        self._sleep = sleep
        self._pace = pace
        self.log = []

    @staticmethod
    def check_url(url: str) -> None:
        p = urllib.parse.urlsplit(url)
        if p.scheme != "https" or (p.hostname, p.path) not in ALLOWED:
            raise ProbeRefusal(f"URL not on allowlist: {url}")

    def get(self, url: str):
        self.check_url(url)
        req = urllib.request.Request(url, method="GET", headers={
            "Accept": "application/json, text/html;q=0.9",
            "User-Agent": VERSION,
        })
        for h in req.header_items():
            if h[0].lower() == "authorization" or h[0].lower().startswith("apca"):
                raise ProbeRefusal("credential header present")
        delay = 1.0
        for attempt in range(MAX_RETRIES):
            self._sleep(self._pace)
            t0 = time.monotonic()
            try:
                with self._open(req, timeout=60) as r:
                    body = r.read()
                    status, headers = r.status, dict(r.headers.items())
            except urllib.error.HTTPError as e:
                body, status, headers = e.read(), e.code, dict(e.headers.items())
            entry = {
                "url": url, "status": status, "attempt": attempt,
                "latency_ms": round((time.monotonic() - t0) * 1000),
                "bytes": len(body), "sha256": hashlib.sha256(body).hexdigest(),
                "ratelimit": {k: v for k, v in headers.items() if k.lower().startswith("x-ratelimit")},
                "utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            }
            self.log.append(entry)
            if status == 200:
                return body, headers
            if status == 429 or 500 <= status < 600:
                reset = headers.get("X-RateLimit-Reset") or headers.get("x-ratelimit-reset")
                wait = delay
                if reset and reset.isdigit():
                    wait = max(delay, int(reset) - time.time() + 1)
                self._sleep(min(wait, 120))
                delay *= 2
                continue
            raise ProbeRefusal(f"HTTP {status} for {url}: {body[:200]!r}")
        raise ProbeRefusal(f"retries exhausted for {url}")


def data_url(kind: str, **params) -> str:
    q = {"symbols": SYMBOL, **{k: v for k, v in params.items() if v is not None}}
    return f"https://{DATA_HOST}/v1beta3/crypto/us/{kind}?" + urllib.parse.urlencode(q)


def fetch_pages(http: Http, kind: str, key: str, raw_dir=None, **params):
    """Follow next_page_token to exhaustion. Returns (rows, page_stats)."""
    rows, pages, token = [], [], None
    while True:
        body, _ = http.get(data_url(kind, page_token=token, **params))
        doc = json.loads(body, parse_float=Decimal, parse_int=Decimal)
        chunk = (doc.get(key) or {}).get(SYMBOL) or []
        rows.extend(chunk)
        sha = hashlib.sha256(body).hexdigest()
        pages.append({"rows": len(chunk), "sha256": sha, "has_next": bool(doc.get("next_page_token"))})
        if raw_dir is not None:
            with gzip.open(os.path.join(raw_dir, f"{kind}_{len(pages):05d}_{sha[:12]}.json.gz"), "wb") as f:
                f.write(body)
        token = doc.get("next_page_token")
        if not token:
            return rows, pages


# ---------------------------------------------------------------- bar checks
def canonical_bar_line(b) -> str:
    return ",".join(str(b.get(k, "")) for k in ("t", "o", "h", "l", "c", "v", "n", "vw"))


def analyse_bars(bars, start_ns: int, end_ns: int):
    """Grid completeness and validity. Invalid/duplicate slots count as missing."""
    by_slot, problems = {}, Counter()
    prev = None
    for b in bars:
        t = parse_ts_ns(b["t"])
        if prev is not None and t <= prev:
            problems["non_increasing_order"] += 1
        prev = t
        if t % SLOT_NS:
            problems["misaligned"] += 1
            continue
        o, h, l, c, v = (Decimal(str(b[k])) for k in ("o", "h", "l", "c", "v"))
        if not (l <= min(o, c) and max(o, c) <= h and l > 0 and v >= 0):
            problems["ohlc_inconsistent"] += 1
            by_slot[t] = None
            continue
        if t in by_slot:
            problems["duplicate_slot"] += 1
            by_slot[t] = None   # fail closed: duplicated slot is treated as missing
            continue
        by_slot[t] = b
    slots = list(range(start_ns - start_ns % SLOT_NS, end_ns, SLOT_NS))
    present = [s for s in slots if by_slot.get(s) is not None]
    zero_vol = [s for s in present if Decimal(str(by_slot[s]["v"])) == 0]
    # longest run of missing slots and count of 51-consecutive-valid windows
    longest_gap = run = streak = 0
    eligible = 0
    for s in slots:
        if by_slot.get(s) is None:
            run += 1
            longest_gap = max(longest_gap, run)
            streak = 0
        else:
            run = 0
            streak += 1
            if streak >= 51:
                eligible += 1
    per_day = {}
    for s in slots:
        d = per_day.setdefault(day_of(s), {"expected": 0, "present": 0, "zero_volume": 0})
        d["expected"] += 1
        if by_slot.get(s) is not None:
            d["present"] += 1
            if Decimal(str(by_slot[s]["v"])) == 0:
                d["zero_volume"] += 1
    day_hash = {}
    for day in per_day:
        lines = [canonical_bar_line(by_slot[s]) for s in slots
                 if day_of(s) == day and by_slot.get(s) is not None]
        day_hash[day] = hashlib.sha256(("\n".join(lines) + "\n").encode()).hexdigest()
    n = len(slots)
    return {
        "expected_slots": n,
        "present_slots": len(present),
        "missing_share": round(1 - len(present) / n, 6) if n else None,
        "zero_volume_share_of_present": round(len(zero_vol) / len(present), 6) if present else None,
        "longest_missing_run_slots": longest_gap,
        "slots_with_51_consecutive_valid": eligible,
        "problems": dict(problems),
        "days_over_20pct_missing": sorted(d for d, x in per_day.items() if x["present"] < 0.8 * x["expected"]),
        "per_day": per_day,
        "per_day_sha256": day_hash,
    }, {s: by_slot[s] for s in present}


# ---------------------------------------------------------------- quote checks
def quote_ok(q):
    """Returns (ok, reason). Validity rules match protocol v0.2 section 5."""
    try:
        bp, ap = Decimal(str(q["bp"])), Decimal(str(q["ap"]))
        bs, as_ = Decimal(str(q["bs"])), Decimal(str(q["as"]))
    except (KeyError, ArithmeticError):
        return False, "malformed"
    if bp <= 0 or ap <= 0:
        return False, "nonpositive_price"
    if ap <= bp:
        return False, "crossed_or_locked"
    if bs <= 0 or as_ <= 0:
        return False, "nonpositive_size"
    if (ap - bp) / ((ap + bp) / 2) * 10000 > SPREAD_CAP_BPS:
        return False, "spread_over_cap"
    return True, "ok"


def prevailing(quotes_ns, at_ns):
    """Latest quote with t <= at_ns. quotes_ns: list of (t_ns, q) sorted asc."""
    best = None
    for t, q in quotes_ns:
        if t <= at_ns:
            best = (t, q)
        else:
            break
    return best


def analyse_quote_sample(samples):
    """samples: list of (tau_ns, [(t_ns, quote), ...]) with quotes covering
    [tau-120s, tau+120s]. Pure function; no network."""
    res = {"samples": len(samples)}
    for lam in LATENCIES_S:
        at = None
        cov, reasons, spreads = 0, Counter(), []
        size_ok = {n: 0 for n in NOTIONALS_USD}
        ask_usd, bid_usd = [], []
        for tau, qs in samples:
            at = tau + lam * NS
            p = prevailing(qs, at)
            if p is None:
                reasons["no_quote_before"] += 1
                continue
            t, q = p
            if at - t > STALENESS_NS:
                reasons["stale"] += 1
                continue
            ok, why = quote_ok(q)
            if not ok:
                reasons[why] += 1
                continue
            cov += 1
            bp, ap = Decimal(str(q["bp"])), Decimal(str(q["ap"]))
            bs, as_ = Decimal(str(q["bs"])), Decimal(str(q["as"]))
            spreads.append(((ap - bp) / ((ap + bp) / 2) * 10000).quantize(Decimal("0.01")))
            ask_usd.append((as_ * ap).quantize(Decimal("0.01")))
            bid_usd.append((bs * bp).quantize(Decimal("0.01")))
            for n in NOTIONALS_USD:
                if as_ * ap >= n and bs * bp >= n:
                    size_ok[n] += 1
        res[f"lambda_{lam}s"] = {
            "valid_coverage": round(cov / len(samples), 6) if samples else None,
            "invalid_reasons": dict(reasons),
            "spread_bps_quantiles": quantiles(spreads),
            "half_spread_bps_median": str((Decimal(quantiles(spreads)["0.5"]) / 2).quantize(Decimal("0.1"))) if spreads else None,
            "top_ask_usd_quantiles": quantiles(ask_usd, (0.1, 0.25, 0.5)),
            "top_bid_usd_quantiles": quantiles(bid_usd, (0.1, 0.25, 0.5)),
            "both_sides_cover_notional_share": {str(n): (round(size_ok[n] / cov, 6) if cov else None) for n in NOTIONALS_USD},
        }
    delays, gaps = [], []
    for tau, qs in samples:
        after = [t for t, _ in qs if t >= tau]
        if after:
            delays.append(Decimal(after[0] - tau) / NS)
        ts = [t for t, _ in qs]
        gaps.extend(Decimal(b - a) / NS for a, b in zip(ts, ts[1:]))
    res["first_quote_delay_s_quantiles"] = quantiles([d.quantize(Decimal("0.001")) for d in delays])
    res["inter_quote_gap_s_quantiles"] = quantiles([g.quantize(Decimal("0.001")) for g in gaps])
    res["mean_quotes_per_240s_window"] = round(sum(len(q) for _, q in samples) / len(samples), 2) if samples else None
    return res


# ---------------------------------------------------------------- fee page
_FEE_ROW = re.compile(r"0\s*-\s*100,000.{0,200}?(\d+(?:\.\d+)?)\s*(%|bps).{0,80}?(\d+(?:\.\d+)?)\s*(%|bps)", re.S)


def parse_fee_tier1(html: str):
    text = re.sub(r"<[^>]+>", " ", html)
    m = _FEE_ROW.search(text)
    if not m:
        return {"status": "PARSE_FAILED_MANUAL_REVIEW"}
    def bps(v, u):
        return str(Decimal(v) * (100 if u == "%" else 1))
    return {"status": "PARSED", "tier1_maker_bps": bps(m.group(1), m.group(2)),
            "tier1_taker_bps": bps(m.group(3), m.group(4))}


# ---------------------------------------------------------------- safety
def inside_git_repo(path: str) -> bool:
    p = os.path.abspath(path)
    while True:
        if os.path.isdir(os.path.join(p, ".git")):
            return True
        parent = os.path.dirname(p)
        if parent == p:
            return False
        p = parent


def prepare_out(out: str) -> None:
    if inside_git_repo(out):
        raise ProbeRefusal("output directory is inside a git repository; use a path outside the clone")
    if os.path.exists(out) and os.listdir(out):
        raise ProbeRefusal("output directory exists and is not empty; never overwrite a probe run")
    os.makedirs(os.path.join(out, "raw"), exist_ok=True)


# ---------------------------------------------------------------- main
def run(args, http: Http, now_ns: int):
    start_ns = parse_ts_ns(args.start + "T00:00:00Z")
    end_ns = parse_ts_ns(args.end + "T00:00:00Z")
    if end_ns + COMPLETED_LAG_NS > now_ns:
        raise ProbeRefusal("end is too recent: bars must be completed (slot end + 60 min) before fetch")
    if end_ns <= start_ns:
        raise ProbeRefusal("end must be after start")
    raw = os.path.join(args.out, "raw")
    report = {"version": VERSION, "authority": "NONE", "symbol": SYMBOL,
              "window": {"start": args.start, "end": args.end},
              "fetched_utc": fmt_ns(now_ns), "python": sys.version.split()[0],
              "excluded_by_design": ["SMA", "signals", "ERG decisions", "returns", "arm contrasts"]}

    # PR-1 earliest availability
    body, _ = http.get(data_url("bars", timeframe="5Min", start="2015-01-01T00:00:00Z", limit=1, sort="asc"))
    eb = ((json.loads(body).get("bars") or {}).get(SYMBOL) or [{}])[0].get("t")
    body, _ = http.get(data_url("quotes", start="2015-01-01T00:00:00Z", limit=1, sort="asc"))
    eq = ((json.loads(body).get("quotes") or {}).get(SYMBOL) or [{}])[0].get("t")
    report["PR1_earliest_available"] = {"bar_5min": eb, "quote": eq}

    # PR-3/PR-4 bars over the window, paginated, raw pages kept
    bars, pages = fetch_pages(http, "bars", "bars", raw, timeframe="5Min",
                              start=fmt_ns(start_ns), end=fmt_ns(end_ns), limit=10000, sort="asc")
    grid, present = analyse_bars(bars, start_ns, end_ns)
    report["PR4_grid"] = {k: v for k, v in grid.items() if k not in ("per_day", "per_day_sha256")}
    report["PR3_bar_pagination"] = {"pages": len(pages), "rows": len(bars),
                                    "rows_per_page_max": max((p["rows"] for p in pages), default=0)}
    with open(os.path.join(args.out, "per_day.json"), "w", encoding="utf-8") as f:
        json.dump(grid["per_day"], f, indent=1, sort_keys=True)
    with open(os.path.join(args.out, "DATA_MANIFEST.sha256"), "w", encoding="utf-8", newline="\n") as f:
        for d in sorted(grid["per_day_sha256"]):
            f.write(f"{grid['per_day_sha256'][d]}  bars_{d}\n")

    # PR-6 revision check against an earlier run
    if args.revision_of:
        prev = {}
        with open(os.path.join(args.revision_of, "DATA_MANIFEST.sha256"), encoding="utf-8") as f:
            for line in f:
                h, name = line.split()
                prev[name[5:]] = h
        common = sorted(set(prev) & set(grid["per_day_sha256"]))
        changed = [d for d in common if prev[d] != grid["per_day_sha256"][d]]
        report["PR6_revision"] = {"compared_days": len(common), "changed_days": changed}

    # PR-2/PR-5 quotes at a deterministic sample of bar closes
    slots = sorted(range(start_ns - start_ns % SLOT_NS, end_ns, SLOT_NS))
    stride = max(1, len(slots) // args.quote_samples)
    samples, qpages = [], 0
    for s in slots[::stride][: args.quote_samples]:
        tau = s + SLOT_NS                                 # bar close = decision time
        qs, pg = fetch_pages(http, "quotes", "quotes", None, start=fmt_ns(tau - 120 * NS),
                             end=fmt_ns(tau + 120 * NS), limit=10000, sort="asc")
        qpages += len(pg)
        samples.append((tau, sorted((parse_ts_ns(q["t"]), q) for q in qs)))
    report["PR2_PR5_quotes"] = analyse_quote_sample(samples)
    report["PR3_quote_pagination"] = {"windows": len(samples), "pages": qpages}

    # PR-7 fee-schedule provenance
    body, headers = http.get(FEE_URL)
    with open(os.path.join(raw, "crypto-fees.html"), "wb") as f:
        f.write(body)
    report["PR7_fee_provenance"] = {
        "url": FEE_URL, "sha256": hashlib.sha256(body).hexdigest(),
        "last_modified": headers.get("Last-Modified"), "etag": headers.get("ETag"),
        **parse_fee_tier1(body.decode("utf-8", "replace")),
        "note": "Documented schedule only. Account tier not checked: no credentials authorised.",
    }

    statuses = Counter(e["status"] for e in http.log)
    report["PR3_http"] = {"requests": len(http.log), "status_counts": {str(k): v for k, v in statuses.items()},
                          "ratelimit_headers_seen": sorted({k for e in http.log for k in e["ratelimit"]})}
    with open(os.path.join(args.out, "request_log.json"), "w", encoding="utf-8") as f:
        json.dump(http.log, f, indent=1)
    with open(os.path.join(args.out, "report.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, indent=1, sort_keys=True, default=str)
    # seal: hash of every output file except the seal itself
    with open(os.path.join(args.out, "SEAL.sha256"), "w", encoding="utf-8", newline="\n") as f:
        for root, _, files in os.walk(args.out):
            for name in sorted(files):
                p = os.path.join(root, name)
                if name == "SEAL.sha256":
                    continue
                with open(p, "rb") as g:
                    f.write(f"{hashlib.sha256(g.read()).hexdigest()}  {os.path.relpath(p, args.out)}\n")
    return report


def main(argv=None):
    ap = argparse.ArgumentParser(description="CSL-001 read-only data feasibility probe. Authority: NONE.")
    ap.add_argument("--start", required=True, help="UTC date YYYY-MM-DD (inclusive)")
    ap.add_argument("--end", required=True, help="UTC date YYYY-MM-DD (exclusive)")
    ap.add_argument("--out", required=True, help="new, empty directory OUTSIDE the git clone")
    ap.add_argument("--quote-samples", type=int, default=2000)
    ap.add_argument("--revision-of", help="earlier probe output directory to compare day hashes against")
    a = ap.parse_args(argv)
    prepare_out(a.out)
    now = time.time_ns()
    rep = run(a, Http(), now)
    print(json.dumps({k: rep[k] for k in ("PR1_earliest_available", "PR4_grid")}, indent=1, default=str))
    print(f"Report: {os.path.join(a.out, 'report.json')}")


if __name__ == "__main__":
    try:
        main()
    except ProbeRefusal as e:
        print(f"REFUSED: {e}", file=sys.stderr)
        sys.exit(2)
