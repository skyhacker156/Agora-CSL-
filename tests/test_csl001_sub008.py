from decimal import Decimal
import unittest

from scripts import csl001_alpaca_probe as probe
from scripts.csl001_sub008_fixed_quantity import Coverage, summarize_counts
from test_csl001_alpaca_probe import START, quote


class FixedQuantityTests(unittest.TestCase):
    def test_paired_coverage_uses_same_scheduled_points_and_validity(self):
        close = START + 300

        def row(at, bid, size, ask_size=None):
            return quote(at, bp=bid, ap=bid + 1, bs=Decimal(size),
                         **{"as": Decimal(ask_size or size)})

        samples = [
            (close, [row(close + 10, 90000, "0.001"),
                     row(close + 10, 90000, "0.0005"),
                     row(close + 11, 90000, "0.001")]),
            (close + 300, [row(close + 300, 125000, "0.0004")]),
            (close + 600, [row(close + 600, 100000, "0.001", "0.00075")]),
            (close + 900, [row(close + 849, 100000, "0.001")]),
            (close + probe.DAY, []),
        ]
        diagnostic = Coverage()
        quotes = diagnostic.summarize(samples, {}, START, START + 2 * probe.DAY)
        result = summarize_counts(diagnostic.totals)
        self.assertEqual(result["scheduled_count"], 5)
        self.assertEqual(result["valid_prevailing_count"], quotes["latencies_seconds"]["10"]["valid_count"])
        self.assertEqual(result["valid_prevailing_count"], 3)
        self.assertEqual([item["count"] for item in result["fixed_btc"].values()], [3, 2, 1, 0])
        self.assertEqual(result["fixed_50_usd"], {"count": 2, "share": 0.4})
        self.assertEqual(result["paired_0.0005_btc_vs_50_usd"],
                         {"both": 1, "fixed_btc_only": 1, "fixed_usd_only": 1,
                          "neither": 2, "btc_minus_usd_share": 0})
        self.assertEqual(summarize_counts(diagnostic.daily["2026-09-01"])["scheduled_count"], 4)
        self.assertEqual(summarize_counts(diagnostic.daily["2026-09-02"])["scheduled_count"], 1)


if __name__ == "__main__":
    unittest.main()
