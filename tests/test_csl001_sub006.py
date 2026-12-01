import contextlib
from decimal import Decimal
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from scripts import csl001_alpaca_probe as probe
from scripts import csl001_sub006_liquidity as liquidity
from test_csl001_alpaca_probe import END, START, bar, page, quote


class Sub006Tests(unittest.TestCase):
    def test_fee_isolation_retains_evidence_and_market_failure_still_fails(self):
        class Response(io.BytesIO):
            def __init__(self, code, body):
                super().__init__(body)
                self.code = code
                self.headers = {}

        close = START + 300
        bar_response = page("bars", [bar(START)])
        quote_response = page("quotes", [quote(close)])
        for stage, code in (("fees", 403), ("fees", 200), ("quote", 503)):
            with self.subTest(stage=stage, code=code), TemporaryDirectory() as tmp:
                output = Path(tmp) / "run"
                responses = [Response(200, bar_response), Response(200, quote_response),
                             Response(200, bar_response)]
                if stage == "fees":
                    responses.extend([Response(200, quote_response), Response(code, b"fee fixture")])
                else:
                    responses.extend(Response(code, b"quote unavailable") for _ in range(4))
                with (patch.object(probe, "build_opener") as opener,
                      patch.object(probe.time, "time", return_value=END + 120),
                      patch.object(probe.time, "time_ns", return_value=(END + 120) * probe.NS),
                      patch.object(probe.time, "sleep"),
                      contextlib.redirect_stdout(io.StringIO()) as stdout,
                      contextlib.redirect_stderr(io.StringIO())):
                    opener.return_value.open.side_effect = responses
                    argv = ["--end", probe.utc_text(END), "--days", "1", "--quote-samples", "1",
                            "--request", "--output", str(output)]
                    if stage == "quote":
                        with self.assertRaises(SystemExit) as error:
                            probe.main(argv)
                        self.assertEqual(error.exception.code, 1)
                    else:
                        self.assertEqual(probe.main(argv), 0)
                receipt = json.loads(stdout.getvalue())
                report = probe.verify_snapshot(output, receipt["seal_sha256"])
                self.assertEqual(report["report_version"], 5)
                if stage == "quote":
                    self.assertEqual(report["status"], "failed")
                    self.assertNotIn("fees", report)
                else:
                    self.assertEqual(report["status"], "collected")
                    self.assertEqual(report["fees"]["pr_7"], "UNVERIFIED")
                    self.assertEqual(report["fees"]["http_status"], code)
                    self.assertEqual(report["fees"]["status"], "retrieved" if code == 200 else "unavailable")
                    self.assertEqual((output / "response-00005.bin").read_bytes(), b"fee fixture")
                    if code == 200:
                        self.assertEqual(report["fees"]["sha256"], probe.digest(b"fee fixture"))

    def test_liquidity_populations_daily_and_tie_order(self):
        close = START + 300
        rows = [
            quote(close - 1, bp=100000, ap=100010, bs=Decimal("0.0005"), **{"as": Decimal("0.0005")}),
            quote(close + 10, bp=100000, ap=100010, bs=Decimal("0.001"), **{"as": Decimal("0.001")}),
            quote(close + 10, bp=100000, ap=100010, bs=Decimal("0.00075"), **{"as": Decimal("0.00075")}),
            quote(close + 11, bp=100000, ap=100010, bs=Decimal("0.005"), **{"as": Decimal("0.005")}),
        ]
        analysis = liquidity.Liquidity()
        reference = analysis.summarize([(close, rows), (close + probe.DAY, [])], {},
                                       START, END + probe.DAY)
        all_rows, samples = analysis.all_quotes.report(), analysis.samples.report()
        self.assertEqual(all_rows["denominator"], 4)
        self.assertEqual(all_rows["both_side_displayed_coverage"]["500"]["count"], 1)
        self.assertEqual(samples["denominator"], 2)
        self.assertEqual(samples["bid"]["notional_usd"]["p50"], 75)
        self.assertEqual(samples["both_side_displayed_coverage"]["75"]["share"], 0.5)
        self.assertEqual(samples["both_side_displayed_coverage"]["100"]["share"], 0)
        self.assertEqual(reference["latencies_seconds"]["10"]["bid_usd"]["p50"], 75)
        self.assertEqual(analysis.daily["2026-09-02"]["prevailing_10s"]["rows_with_values"], 0)

    def test_correlation_and_clustering_summaries(self):
        side = liquidity.Side()
        for price, size in [(10, 3), (20, 2), (30, 1), (30, 1)]:
            side.add(Decimal(price), Decimal(size), Decimal(price * size))
        result = side.report(daily=False)
        self.assertEqual(result["pearson_price_vs_btc_size"], -1)
        self.assertEqual(result["common_btc_sizes"][0], {"value": 1, "count": 2})
        self.assertEqual(result["common_5_usd_bins"][0], {"value": 30, "count": 3})


if __name__ == "__main__":
    unittest.main()
