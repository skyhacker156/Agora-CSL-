"""Offline tests for the noncanonical probe.py in this directory. No network. Run from OUTSIDE the clone:
    py -3.12 -I -B <clone>\\pilot\\noncanonical\\claude_probe\\test_probe.py
"""
import ast
import importlib.util
import io
import json
import os
import re
import shutil
import tempfile
import unittest
import urllib.error
import urllib.parse
from decimal import Decimal

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("probe", os.path.join(HERE, "probe.py"))
P = importlib.util.module_from_spec(spec)
spec.loader.exec_module(P)


def probe_src():
    with open(os.path.join(HERE, "probe.py"), encoding="utf-8") as f:
        return f.read()

T0 = P.parse_ts_ns("2026-11-01T00:00:00Z")
S = P.SLOT_NS


def bar(slot_ns, o="100", h="101", l="99", c="100.5", v="1.5"):
    return {"t": P.fmt_ns(slot_ns), "o": Decimal(o), "h": Decimal(h), "l": Decimal(l),
            "c": Decimal(c), "v": Decimal(v), "n": Decimal(3), "vw": Decimal("100.2")}


def quote(t_ns, bp="100000", ap="100010", bs="0.05", as_="0.05"):
    return {"t": P.fmt_ns(t_ns), "bp": Decimal(bp), "ap": Decimal(ap), "bs": Decimal(bs), "as": Decimal(as_)}


class FakeResp(io.BytesIO):
    def __init__(self, body, status=200, headers=None):
        super().__init__(body)
        self.status = status
        self.headers = _H(headers or {})

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


class _H(dict):
    def items(self):
        return list(super().items())


class FakeAlpaca:
    """Serves bars for one day (with one missing and one zero-volume slot),
    quotes every 7 s, a 429 on the first quotes request, and a fee page."""

    def __init__(self, day_start, close_shift="100.5"):
        self.day_start = day_start
        self.close_shift = close_shift
        self.seen_headers = []
        self.quote_calls = 0

    def bars(self, start, end):
        out = []
        for s in range(start - start % S, end, S):
            if s == self.day_start + 10 * S:
                continue                         # missing slot
            out.append(bar(s, c=self.close_shift, v="0" if s == self.day_start + 20 * S else "1.5"))
        return out

    def __call__(self, req, timeout=60):
        self.seen_headers.append(dict(req.header_items()))
        u = urllib.parse.urlsplit(req.full_url)
        q = dict(urllib.parse.parse_qsl(u.query))
        if u.hostname == P.DOCS_HOST:
            html = b"<table><tr><td>1</td><td>0 - 100,000</td><td>0.15%</td><td>0.25%</td></tr></table>"
            return FakeResp(html, headers={"ETag": "abc"})
        kind = u.path.rsplit("/", 1)[1]
        if q.get("limit") == "1":
            key = "bars" if kind == "bars" else "quotes"
            return FakeResp(json.dumps({key: {P.SYMBOL: [{"t": "2021-01-01T00:00:00Z"}]}}).encode())
        start, end = P.parse_ts_ns(q["start"]), P.parse_ts_ns(q["end"])
        if kind == "bars":
            rows = self.bars(start, end)
            tok = q.get("page_token")
            half = len(rows) // 2
            if tok is None:
                body = {"bars": {P.SYMBOL: rows[:half]}, "next_page_token": "p2"}
            else:
                body = {"bars": {P.SYMBOL: rows[half:]}, "next_page_token": None}
            return FakeResp(json.dumps(body, default=str).encode())
        self.quote_calls += 1
        if self.quote_calls == 1:
            raise urllib.error.HTTPError(req.full_url, 429, "rate", {"X-RateLimit-Reset": "0"}, io.BytesIO(b"slow"))
        rows = [quote(t) for t in range(start, end, 7 * P.NS)]
        return FakeResp(json.dumps({"quotes": {P.SYMBOL: rows}, "next_page_token": None}, default=str).encode(),
                        headers={"X-RateLimit-Remaining": "199"})


class Args:
    def __init__(self, out, revision_of=None):
        self.start, self.end, self.out = "2026-11-01", "2026-11-02", out
        self.quote_samples, self.revision_of = 12, revision_of


class TestSafety(unittest.TestCase):
    def test_allowlist(self):
        for bad in ["http://data.alpaca.markets/v1beta3/crypto/us/bars",
                    "https://paper-api.alpaca.markets/v2/orders",
                    "https://api.alpaca.markets/v2/account",
                    "https://data.alpaca.markets/v2/stocks/bars",
                    "https://evil.example/v1beta3/crypto/us/bars"]:
            with self.assertRaises(P.ProbeRefusal):
                P.Http.check_url(bad)
        P.Http.check_url(P.data_url("bars", timeframe="5Min"))

    def test_source_has_no_credentials_or_trading(self):
        src = probe_src()
        for pat in [r"APCA-API-(KEY|SECRET)", r"os\.environ", r"getenv", r"/v2/orders", r"paper-api",
                    r"\bPOST\b", r"method=\"(POST|PUT|DELETE|PATCH)\""]:
            self.assertIsNone(re.search(pat, src), pat)

    def test_no_strategy_or_return_identifiers(self):
        tree = ast.parse(probe_src())
        names = set()
        for n in ast.walk(tree):
            if isinstance(n, (ast.FunctionDef, ast.ClassDef)):
                names.add(n.name)
            elif isinstance(n, ast.Name):
                names.add(n.id)
            elif isinstance(n, ast.arg):
                names.add(n.arg)
        banned = {"sma", "pnl", "signal", "signals", "erg", "crossover", "ret", "returns", "profit"}
        hits = {x for x in names if banned & set(x.lower().split("_"))}
        self.assertEqual(hits, set())

    def test_refuses_output_inside_repo_or_nonempty(self):
        d = tempfile.mkdtemp()
        try:
            os.makedirs(os.path.join(d, ".git"))
            with self.assertRaises(P.ProbeRefusal):
                P.prepare_out(os.path.join(d, "out"))
            e = tempfile.mkdtemp()
            open(os.path.join(e, "x"), "w").close()
            with self.assertRaises(P.ProbeRefusal):
                P.prepare_out(e)
            shutil.rmtree(e)
        finally:
            shutil.rmtree(d)


class TestPure(unittest.TestCase):
    def test_timestamp_nanoseconds(self):
        ns = P.parse_ts_ns("2024-03-12T10:39:40.501160019Z")
        self.assertEqual(ns % P.NS, 501160019)
        self.assertEqual(P.fmt_ns(ns), "2024-03-12T10:39:40.501160019Z")

    def test_grid(self):
        bars = [bar(T0 + i * S) for i in range(100) if i != 7]
        bars.append(bar(T0 + 30 * S))                          # duplicate -> missing
        bars.append(bar(T0 + 40 * S, h="99", l="100"))          # inconsistent -> missing
        bars.sort(key=lambda b: b["t"])
        bars[50]["v"] = Decimal(0)
        g, present = P.analyse_bars(bars, T0, T0 + 100 * S)
        self.assertEqual(g["expected_slots"], 100)
        self.assertEqual(g["present_slots"], 97)                 # 7, 30, 40 missing
        self.assertEqual(g["problems"]["duplicate_slot"], 1)
        self.assertEqual(g["problems"]["ohlc_inconsistent"], 1)
        self.assertEqual(g["longest_missing_run_slots"], 1)
        self.assertEqual(g["slots_with_51_consecutive_valid"], 9)  # slots 41..99 run of 59 -> 9 eligible
        self.assertGreater(g["zero_volume_share_of_present"], 0)

    def test_quote_validity_and_prevailing(self):
        tau = T0
        qs = [(tau - 90 * P.NS, quote(tau - 90 * P.NS)),                       # stale at lambda 0
              (tau + 5 * P.NS, quote(tau + 5 * P.NS, ap="100000")),            # locked -> invalid
              (tau + 50 * P.NS, quote(tau + 50 * P.NS, bs="1", as_="1"))]      # valid, big size
        r = P.analyse_quote_sample([(tau, qs)])
        self.assertEqual(r["lambda_0s"]["invalid_reasons"], {"stale": 1})
        self.assertEqual(r["lambda_10s"]["invalid_reasons"], {"crossed_or_locked": 1})
        self.assertEqual(r["lambda_60s"]["valid_coverage"], 1.0)
        self.assertEqual(r["lambda_60s"]["both_sides_cover_notional_share"]["3000"], 1.0)
        self.assertEqual(r["first_quote_delay_s_quantiles"]["0.5"], "5.000")

    def test_spread_cap(self):
        ok, why = P.quote_ok(quote(T0, bp="100", ap="102"))
        self.assertEqual((ok, why), (False, "spread_over_cap"))

    def test_fee_parse(self):
        r = P.parse_fee_tier1("<td>0 - 100,000</td><td>15 bps</td><td>25 bps</td>")
        self.assertEqual((r["tier1_maker_bps"], r["tier1_taker_bps"]), ("15", "25"))


class TestEndToEnd(unittest.TestCase):
    def test_run_and_revision(self):
        base = tempfile.mkdtemp()
        try:
            day = P.parse_ts_ns("2026-11-01T00:00:00Z")
            now = P.parse_ts_ns("2026-11-03T00:00:00Z")
            out1 = os.path.join(base, "run1")
            P.prepare_out(out1)
            fake = FakeAlpaca(day)
            http = P.Http(opener=fake, sleep=lambda s: None, pace=0)
            rep = P.run(Args(out1), http, now)
            self.assertEqual(rep["PR4_grid"]["expected_slots"], 288)
            self.assertEqual(rep["PR4_grid"]["present_slots"], 287)
            self.assertEqual(rep["PR3_bar_pagination"]["pages"], 2)
            self.assertIn("429", rep["PR3_http"]["status_counts"])
            self.assertEqual(rep["PR7_fee_provenance"]["tier1_taker_bps"], "25.00")
            self.assertEqual(rep["PR2_PR5_quotes"]["samples"], 12)
            self.assertTrue(os.path.exists(os.path.join(out1, "SEAL.sha256")))
            for h in fake.seen_headers:
                self.assertFalse(any(k.lower() == "authorization" or k.lower().startswith("apca") for k in h))
            out2 = os.path.join(base, "run2")
            P.prepare_out(out2)
            rep2 = P.run(Args(out2, revision_of=out1),
                         P.Http(opener=FakeAlpaca(day, close_shift="100.6"), sleep=lambda s: None, pace=0), now)
            self.assertEqual(rep2["PR6_revision"]["changed_days"], ["2026-11-01"])
        finally:
            shutil.rmtree(base)

    def test_refuses_incomplete_window(self):
        base = tempfile.mkdtemp()
        try:
            out = os.path.join(base, "r")
            P.prepare_out(out)
            now = P.parse_ts_ns("2026-11-02T00:30:00Z")
            with self.assertRaises(P.ProbeRefusal):
                P.run(Args(out), P.Http(opener=FakeAlpaca(T0), sleep=lambda s: None, pace=0), now)
        finally:
            shutil.rmtree(base)


if __name__ == "__main__":
    unittest.main(verbosity=2)
