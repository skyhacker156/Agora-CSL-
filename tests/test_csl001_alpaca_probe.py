import contextlib
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

from scripts import csl001_alpaca_probe as probe


START = probe.timestamp("2026-09-01T00:00:00Z") // probe.NS
END = START + probe.DAY


def bar(slot, volume=1, trades=1):
    return (slot * probe.NS, {"t": probe.utc_text(slot), "o": 101, "h": 102,
                              "l": 100, "c": 101, "v": volume, "n": trades})


def quote(slot, **overrides):
    return (slot * probe.NS, {"t": probe.utc_text(slot), "bp": 10000, "ap": 10001,
                              "bs": 1, "as": 1, **overrides})


class FakeHTTP:
    def __init__(self, responses):
        self.requests = 0
        self.responses = iter(responses)

    def get(self, url):
        self.requests += 1
        return next(self.responses), (END + 300) * probe.NS


def page(kind, records, token=None):
    return probe.encode({kind: {probe.SYMBOL: [row for _, row in records]},
                         "next_page_token": token})


class AlpacaTests(unittest.TestCase):
    def test_plan_full_and_invalid(self):
        start, closes = probe.plan(END, 90, 2000, END + 120)
        self.assertEqual(start, END - 90 * probe.DAY)
        self.assertEqual(len(set(closes)), 2000)
        self.assertTrue(all(start < close <= END for close in closes))
        with self.assertRaises(ValueError):
            probe.plan(END, 91, 2000, END + 120)
        with self.assertRaises(ValueError):
            probe.plan(END, 90, 2000, END + 119)
        with (patch.object(probe, "Transport") as transport,
              patch.object(probe.time, "time", return_value=END + 120),
              contextlib.redirect_stdout(io.StringIO()) as output):
            self.assertEqual(probe.main(["--end", probe.utc_text(END)]), 0)
            transport.assert_not_called()
        report = json.loads(output.getvalue())
        self.assertEqual(report["threshold_status"], "UNVERIFIED")
        self.assertEqual(report["window"]["sample_closes_sha256"], probe.digest(probe.encode(closes)))

    def test_timestamp_precision_and_pagination(self):
        self.assertEqual(probe.timestamp("2026-09-01T00:00:00.000000001Z"), START * probe.NS + 1)
        with self.assertRaises(ValueError):
            probe.timestamp("2026-09-01T00:00:00+00:00")
        first, second = bar(START), bar(START + 300)
        fake = FakeHTTP([page("bars", [first], "+/&"), page("bars", [second])])
        with patch.object(fake, "get", wraps=fake.get) as get:
            self.assertEqual(probe.fetch_rows(fake, "bars", START, END), [first, second])
        opts = parse_qs(urlsplit(get.call_args.args[0]).query)
        self.assertEqual(opts["page_token"], ["+/&"])
        self.assertEqual(opts["timeframe"], ["5Min"])
        with self.assertRaisesRegex(ValueError, "repeated pagination"):
            probe.fetch_rows(FakeHTTP([page("bars", [], "a")] * 2), "bars", START, END)
        with self.assertRaisesRegex(ValueError, "page budget"):
            fake = FakeHTTP([page("quotes", [], str(i)) for i in range(probe.MAX_PAGES)])
            probe.fetch_rows(fake, "quotes", START, END)
        with self.assertRaisesRegex(ValueError, "after retrieval"):
            probe.fetch_rows(FakeHTTP([page("quotes", [quote(END + 301)])]),
                             "quotes", START, END + 1000)

    def test_bar_defects_and_derived_windows(self):
        rows = [bar(START + i * 300, 0 if i < 7 else 1) for i in range(12)]
        rows.extend([bar(START + 3900), bar(START + 3900), bar(START + 4201)])
        _, metrics = probe.bar_metrics(rows, START, START + 4500)
        self.assertEqual(metrics["present"], 12)
        self.assertEqual(metrics["longest_missing_slots"], 3)
        self.assertEqual(metrics["complete_12_bar_windows"], 1)
        self.assertEqual(metrics["majority_derived_share"], 1)
        self.assertEqual(metrics["zero_volume_share"], 7 / 12)
        self.assertEqual(metrics["defects"]["duplicate"], 1)
        self.assertEqual(metrics["defects"]["misaligned"], 1)
        self.assertEqual(metrics["defects"]["nonascending"], 1)
        self.assertEqual(metrics["raw_rows_in_window"], 15)
        self.assertEqual(metrics["raw_defective_rows"], 2)
        self.assertEqual(metrics["timestamp_defective_rows"], 2)
        self.assertEqual(metrics["missing_slots"], 3)
        with self.assertRaisesRegex(ValueError, "missing bar field"):
            probe.bar_metrics([(START * probe.NS, {})], START, START + 300)

    def test_prevailing_quote_latency_without_lookahead(self):
        close = START + 300
        data = [(close, [quote(close - 61), quote(close + 1, ap=10000), quote(close + 30)]),
                (close + 300, [])]
        metrics = probe.quote_metrics(iter(data), {}, START, END)
        self.assertEqual(metrics["returned_share"], 0.5)
        by_lag = metrics["latencies_seconds"]
        self.assertEqual(by_lag["0"]["reasons"]["stale"], 1)
        self.assertEqual(by_lag["10"]["reasons"]["invalid_prices"], 1)
        self.assertEqual(by_lag["60"]["coverage"], 0.5)
        self.assertEqual(by_lag["60"]["both_sides_share_of_samples"]["3000"], 0.5)
        self.assertEqual(by_lag["60"]["both_sides_share_of_valid"]["3000"], 1)
        self.assertEqual(by_lag["0"]["both_sides_share_of_valid"]["3000"], None)
        self.assertEqual(metrics["continuity_measurement"], "sampled_observations_only")
        self.assertEqual(metrics["cross_feed_diagnostic"]["share"], None)
        self.assertEqual(metrics["first_quote_delay_seconds"]["p50"], 1)
        self.assertEqual(metrics["first_quote_delay_censored"], 1)

    def test_end_to_end_snapshot_and_revision(self):
        close = START + 300
        rows = [bar(START), bar(close, trades=0)]
        quotes = [quote(close, bp=100, ap=102)]
        def responses():
            return FakeHTTP([page("bars", rows[:1]), page("quotes", quotes),
                             page("bars", rows), page("quotes", quotes), b"fee fixture"])

        with TemporaryDirectory() as temp:
            root = Path(temp)
            first = root / "first"
            second = root / "second"
            args = ["--end", probe.utc_text(END), "--days", "1", "--quote-samples", "1", "--request"]
            def transport(output):
                (output / "requests.jsonl").touch()
                return responses()

            with patch.object(probe, "Transport", side_effect=transport), (
                contextlib.redirect_stdout(io.StringIO())
            ):
                with patch.object(probe.time, "time", return_value=END + 120):
                    self.assertEqual(probe.main([*args, "--output", str(first)]), 0)
                with patch.object(probe.time, "time", return_value=END + 120 + probe.DAY):
                    self.assertEqual(probe.main([*args, "--output", str(second),
                                                 "--revision-of", str(first)]), 0)
            report = probe.read_previous(second)
            self.assertEqual(report["quotes"]["cross_feed_diagnostic"],
                             {"checked": 1, "inside_range": 1, "share": 1})
            self.assertEqual(report["revision"]["changed_day_count"], 0)
            self.assertEqual(report["revision"]["compared_day_count"], 1)
            self.assertEqual(report["threshold_status"], "UNVERIFIED")
            self.assertEqual(report["window"]["sample_closes_sha256"],
                             probe.digest((second / "sample-closes.json").read_bytes()))
            self.assertEqual(report["revision"]["changed_days"], {})
            self.assertEqual(report["fees"]["tier_1_confirmation"], "manual_required")
            (second / "report.json").write_text("{}")
            with self.assertRaisesRegex(ValueError, "hash mismatch"):
                probe.read_previous(second)

    def test_empty_page_and_bounded_history(self):
        record = quote(START)
        fake = FakeHTTP([page("quotes", [], "more"), page("quotes", [record])])
        self.assertEqual(probe.fetch_rows(fake, "quotes", START, END), [record])
        fake = FakeHTTP([page("quotes", [], "more")])
        with self.assertRaisesRegex(ValueError, "history lookup inconclusive"):
            probe.fetch_rows(fake, "quotes", START, END, earliest=True)
        self.assertEqual(fake.requests, 1)

    def test_inclusive_staleness_and_api_tie_order(self):
        close = START + 300
        data = [(close, [quote(close - 50, ap=10000), quote(close - 50)])]
        result = probe.quote_metrics(data, {})
        self.assertEqual(result["equal_timestamp_pairs"], 1)
        self.assertEqual(result["latencies_seconds"]["10"]["valid_count"], 1)
        self.assertEqual(result["latencies_seconds"]["60"]["reasons"]["stale"], 1)

    def test_revision_rejects_different_sources_or_day_inventory(self):
        fields = {"status": "collected", "report_version": 2, "window": {},
                  "implementation_sha256": {"probe": "a"}, "bars": {"daily": {}}}
        previous = dict(fields, started_utc=probe.utc_text(START))
        current = dict(fields, started_utc=probe.utc_text(END))
        with self.assertRaisesRegex(ValueError, "identical probe sources"):
            probe.compare(dict(current, implementation_sha256={"probe": "b"}), previous)
        with self.assertRaisesRegex(ValueError, "UTC day inventory"):
            probe.compare(dict(current, bars={"daily": {"2026-09-01": {}}}), previous)
        with self.assertRaisesRegex(ValueError, "at least 24 hours"):
            probe.compare(dict(current, started_utc=probe.utc_text(END - 1)), previous)

    def test_interrupted_collection_preserves_sealed_plan(self):
        args = ["--end", probe.utc_text(END), "--days", "1", "--quote-samples", "1", "--request"]
        with TemporaryDirectory() as temp:
            output = Path(temp) / "interrupted"
            with (patch.object(probe, "collect", side_effect=KeyboardInterrupt),
                  patch.object(probe.time, "time", return_value=END + 120),
                  contextlib.redirect_stderr(io.StringIO()),
                  self.assertRaises(SystemExit)):
                probe.main([*args, "--output", str(output)])
            failure = json.loads((output / "failure.json").read_bytes())
            seal = json.loads((output / "seal.json").read_bytes())
            self.assertEqual(failure["status"], "failed")
            self.assertEqual(failure["threshold_status"], "UNVERIFIED")
            self.assertEqual(seal["sample-closes.json"], failure["window"]["sample_closes_sha256"])
            with self.assertRaisesRegex(ValueError, "sealed successful collection"):
                probe.read_previous(output)


    def test_429_retry_is_logged_and_bounded(self):
        class Response(io.BytesIO):
            def __init__(self, code):
                super().__init__(b"{}")
                self.code = code
                self.headers = {"Retry-After": "1", "X-RateLimit-Remaining": "0"}

        with TemporaryDirectory() as temp, patch.object(probe.time, "sleep"):
            path = Path(temp)
            transport = probe.Transport(path)
            with patch.object(transport, "open", side_effect=[Response(429), Response(200)]) as opened:
                self.assertEqual(transport.get(probe.FEES)[0], b"{}")
                self.assertEqual(opened.call_count, 2)
                self.assertEqual(opened.call_args.args[0].get_method(), "GET")
            events = [json.loads(line) for line in (path / "requests.jsonl").read_text().splitlines()]
            self.assertEqual([row["status"] for row in events], [429, 200])
            self.assertEqual(events[0]["headers"]["retry-after"], "1")
            self.assertEqual(events[1]["sha256"], probe.digest((path / events[1]["file"]).read_bytes()))
            with self.assertRaisesRegex(ValueError, "allowlist"):
                transport.get("https://api.alpaca.markets/v2/orders")


if __name__ == "__main__":
    unittest.main()
