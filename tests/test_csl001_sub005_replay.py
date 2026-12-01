import unittest
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory

from scripts import csl001_alpaca_probe as probe
from scripts.csl001_sub005_replay import RecordedMarket


class Sub005Tests(unittest.TestCase):
    def test_fractional_base_size_is_multiplied_by_own_side_price(self):
        row = {"bp": 100000, "ap": 100010,
               "bs": Decimal("0.000792443947273"), "as": Decimal("0.0007940587008")}
        stamp = probe.timestamp("2026-09-01T00:00:00.000000001Z")
        reason, metrics = probe.quote_at([(stamp, probe.quote_fields(row))], [stamp], stamp)
        self.assertEqual(reason, "valid")
        self.assertEqual(metrics[2], Decimal("79.244394727300000"))
        self.assertEqual(metrics[3], Decimal("79.4138106670080"))
        self.assertLess(min(metrics[2:]), 500)

    def test_oa03_request_logs_are_explicitly_rejected(self):
        with self.assertRaisesRegex(ValueError, "OA-03 request logs are unsupported"):
            RecordedMarket(Path("."), [{"logical_request": 1}])

    def test_recorded_market_replays_retry_checks_url_and_uses_request_time_bound(self):
        url = probe.data_url("quotes", 0, 300)
        body = b'{"quotes":null,"next_page_token":null}'
        started = "2026-12-01T03:22:58Z"
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            log = []
            for number, status, response in [(1, 429, b"rate limit"), (2, 200, body)]:
                filename = f"response-{number:05}.bin"
                (folder / filename).write_bytes(response)
                log.append({"url": url, "request": number, "file": filename, "attempt": number,
                            "status": status, "bytes": len(response), "sha256": probe.digest(response),
                            "requested_utc": started})
            source = RecordedMarket(folder, log)
            self.assertEqual(source.get(url), (body, probe.timestamp(started)))
            self.assertEqual(source.requests, 2)
            with self.assertRaisesRegex(ValueError, "log diverges"):
                RecordedMarket(folder, log).get(probe.FEES)
            with self.assertRaisesRegex(ValueError, "log does not match"):
                RecordedMarket(folder, [dict(log[0], sha256="bad"), log[1]]).get(url)


if __name__ == "__main__":
    unittest.main()
