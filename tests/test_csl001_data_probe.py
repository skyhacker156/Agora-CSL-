import contextlib
import io
import json
import unittest
from unittest.mock import MagicMock, patch
from urllib.error import HTTPError
from urllib.parse import parse_qs, urlsplit

from scripts import csl001_data_probe as probe


class DataProbeTests(unittest.TestCase):
    start = probe.parse_start("2020-01-01T00:00:00Z")
    end = start + 600

    def row(self, offset):
        return [self.start + offset, 90, 110, 100, 105.5, 2]

    def validate(self, rows, now=None):
        return probe.validate(json.dumps(rows).encode(), self.start, 2,
                              self.end if now is None else now)

    def test_valid_rows_and_exclusive_end(self):
        self.assertEqual(self.validate([self.row(300), self.row(0)]), 2)
        self.assertEqual(self.validate([self.row(600), self.row(300), self.row(0)]), 2)

    def test_time_integrity(self):
        first, second = self.row(0), self.row(300)
        for rows, error in [
            ([first, second], "newest-first"),
            ([second, second], "unique"),
            ([second], "missing 1"),
            ([], "missing 2"),
            ([self.row(301), first], "off-grid"),
            ([second, first, self.row(-300)], "outside"),
        ]:
            with self.subTest(rows=rows), self.assertRaisesRegex(ValueError, error):
                self.validate(rows)
        with self.assertRaisesRegex(ValueError, "incomplete"):
            self.validate([second, first], now=self.end - 1)

    def test_shape_prices_and_volume(self):
        for index, value, error in [
            (2, 80, "OHLC"),
            (3, 111, "OHLC"),
            (4, 0, "OHLC"),
            (5, -1, "negative volume"),
            (5, True, "non-numeric"),
            (5, "2", "non-numeric"),
            (5, float("nan"), "non-finite"),
        ]:
            with self.subTest(index=index, value=value), self.assertRaisesRegex(ValueError, error):
                row = self.row(300)
                row[index] = value
                self.validate([row, self.row(0)])
        with self.assertRaisesRegex(ValueError, "candle fields"):
            self.validate([self.row(300)[:-1]])
        with self.assertRaisesRegex(ValueError, "bounded array"):
            self.validate({"message": "error"})
        with self.assertRaises(json.JSONDecodeError):
            probe.validate(b"not JSON", self.start, 2, self.end)

    def test_request_bounds(self):
        url = urlsplit(probe.request_url(self.start, 2, self.end))
        self.assertEqual((url.scheme, url.netloc, url.path),
                         ("https", "api.exchange.coinbase.com", "/products/BTC-USD/candles"))
        self.assertEqual(parse_qs(url.query), {
            "start": ["2020-01-01T00:00:00Z"],
            "end": ["2020-01-01T00:10:00Z"],
            "granularity": ["300"],
        })
        for start, bars, now in [
            (self.start, 0, self.end),
            (self.start, 61, self.end),
            (self.start + 1, 1, self.end),
            (self.start, 2, self.end - 1),
        ]:
            with self.subTest(start=start, bars=bars, now=now), self.assertRaises(ValueError):
                probe.request_url(start, bars, now)

    def test_transport_bounds(self):
        url = probe.request_url(self.start, 2, self.end)
        with patch.object(probe, "build_opener") as build_opener:
            opener = build_opener.return_value
            response = opener.open.return_value.__enter__.return_value
            response.status = 200
            response.read.return_value = b"[]"
            self.assertEqual(probe.fetch(url), b"[]")
            request = opener.open.call_args.args[0]
            self.assertEqual(request.get_method(), "GET")
            self.assertEqual(request.full_url, url)
            self.assertEqual(opener.open.call_args.kwargs, {"timeout": probe.TIMEOUT_SECONDS})
            response.read.assert_called_once_with(probe.MAX_BYTES + 1)
            redirect_handler = build_opener.call_args.args[0]
            self.assertIsNone(redirect_handler.redirect_request(None, None, 302, None, None,
                                                                "https://example.com/"))
            response.read.return_value = b"x" * (probe.MAX_BYTES + 1)
            with self.assertRaisesRegex(ValueError, "response exceeds"):
                probe.fetch(url)

    def test_cli_plan_validate_and_fail(self):
        args = ["--start", "2020-01-01T00:00:00Z", "--bars", "2"]
        body = json.dumps([self.row(300), self.row(0)]).encode()
        with patch.object(probe, "fetch", MagicMock(return_value=body)) as fetch:
            with contextlib.redirect_stdout(io.StringIO()) as output:
                self.assertEqual(probe.main(args), 0)
            self.assertEqual(json.loads(output.getvalue())["status"], "planned")
            fetch.assert_not_called()

            with contextlib.redirect_stdout(io.StringIO()) as output:
                self.assertEqual(probe.main([*args, "--request"]), 0)
            report = json.loads(output.getvalue())
            self.assertEqual(report["status"], "validated")
            self.assertEqual(report["candles"], 2)
            self.assertEqual(len(report["response_sha256"]), 64)
            fetch.assert_called_once_with(report["url"])

            fetch.side_effect = HTTPError(report["url"], 403, "Forbidden", None, None)
            with contextlib.redirect_stderr(io.StringIO()) as error, self.assertRaises(SystemExit) as exit:
                probe.main([*args, "--request"])
            self.assertEqual(exit.exception.code, 1)
            self.assertIn("HTTP Error 403: Forbidden", error.getvalue())


if __name__ == "__main__":
    unittest.main()
