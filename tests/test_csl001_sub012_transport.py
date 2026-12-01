import contextlib
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from urllib.error import URLError
from urllib.parse import parse_qs, urlsplit

from scripts import csl001_alpaca_probe as probe
from test_csl001_alpaca_probe import END, START, bar, page, quote


class Response(io.BytesIO):
    def __init__(self, status, body=b"", *, timeout=False):
        super().__init__(body)
        self.code = status
        self.headers = {}
        self.timeout = timeout

    def read(self, size=-1):
        if self.timeout:
            super().read(1)
            raise TimeoutError("read timed out")
        return super().read(size)


def events(folder):
    return [json.loads(line) for line in (folder / "requests.jsonl").read_text().splitlines()]


class TransportTimeoutTests(unittest.TestCase):
    def test_recovers_open_and_read_timeouts_with_exact_page_token(self):
        token = "a+/=&%"
        first, second, last = quote(START), quote(START + 1), quote(START + 2)
        replies = [URLError(TimeoutError("timed out")), Response(200, page("quotes", [first], token)),
                   Response(200, b"partial", timeout=True),
                   Response(200, page("quotes", [second], "last")),
                   Response(200, page("quotes", [last]))]
        with TemporaryDirectory() as tmp, patch.object(probe.time, "sleep") as sleep:
            folder = Path(tmp)
            transport = probe.Transport(folder)
            with patch.object(transport, "open", side_effect=replies) as opened:
                self.assertEqual(probe.fetch_rows(transport, "quotes", START, END), [first, second, last])
            urls = [call.args[0].full_url for call in opened.call_args_list]
            self.assertEqual(urls[0], urls[1])
            self.assertEqual(urls[2], urls[3])
            self.assertEqual(parse_qs(urlsplit(urls[2]).query)["page_token"], [token])
            for call in opened.call_args_list:
                self.assertEqual(call.args[0].get_method(), "GET")
                self.assertEqual(call.kwargs["timeout"], 10)
            rows = events(folder)
            self.assertEqual([row["request"] for row in rows], [1, 2, 3, 4, 5])
            self.assertEqual([row["attempt"] for row in rows], [1, 2, 1, 2, 1])
            self.assertEqual([row["logical_request"] for row in rows], [1, 1, 2, 2, 3])
            self.assertEqual([row["error_class"] for row in rows], ["timeout", None, "timeout", None, None])
            self.assertEqual([rows[i]["stage"] for i in (0, 2)], ["open", "read"])
            self.assertEqual([rows[i]["retry_backoff_seconds"] for i in (0, 2)], [2, 2])
            self.assertEqual([call.args[0] for call in sleep.call_args_list].count(2), 2)
            self.assertTrue(replies[2].closed)
            self.assertEqual(sorted(path.name for path in folder.glob("response-*.bin")),
                             ["response-00002.bin", "response-00004.bin", "response-00005.bin"])

    def test_retry_exhaustion_seals_failed_market_run(self):
        replies = [
            Response(200, page("bars", [bar(START)])),
            Response(200, page("quotes", [quote(START)])),
            Response(200, page("bars", [bar(START)])),
            Response(429, b"rate limited"),
            URLError(ConnectionResetError("reset")),
            Response(503, b"unavailable"),
            Response(200, b"partial", timeout=True),
        ]
        with TemporaryDirectory() as tmp:
            output = Path(tmp) / "attempt"
            with (patch.object(probe.time, "time", return_value=END + 120),
                  patch.object(probe.time, "time_ns", return_value=(END + 120) * probe.NS),
                  patch.object(probe.time, "sleep"),
                  patch.object(probe, "build_opener") as opener,
                  contextlib.redirect_stdout(io.StringIO()) as stdout,
                  contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as error):
                opener.return_value.open.side_effect = replies
                probe.main(["--end", probe.utc_text(END), "--days", "1", "--quote-samples", "1",
                            "--request", "--output", str(output)])
            self.assertEqual(error.exception.code, 1)
            receipt = json.loads(stdout.getvalue())
            failure = probe.verify_snapshot(output, receipt["seal_sha256"])
            self.assertEqual(failure["status"], "failed")
            self.assertEqual(failure["threshold_status"], "UNVERIFIED")
            self.assertIn("response read failed: read timed out", failure["error"])
            self.assertIn("bars", failure)
            self.assertNotIn("quotes", failure)
            self.assertNotIn("fees", failure)
            rows = events(output)
            self.assertEqual(len(rows), 7)
            self.assertEqual(len({row["url"] for row in rows[-4:]}), 1)
            self.assertEqual([row["attempt"] for row in rows[-4:]], [1, 2, 3, 4])
            self.assertEqual([row["retry_backoff_seconds"] for row in rows[-4:]], [2, 4, 8, None])
            self.assertFalse((output / "response-00007.bin").exists())

    def test_retryable_statuses_and_typed_socket_refusal(self):
        url = probe.data_url("quotes", START, END)
        for failure in (Response(500), Response(502), Response(503), Response(504),
                        URLError(ConnectionRefusedError("connection refused")),
                        ConnectionResetError("connection reset")):
            with self.subTest(failure=failure), TemporaryDirectory() as tmp:
                transport = probe.Transport(Path(tmp))
                with (patch.object(transport, "open", side_effect=[failure, Response(200, b"ok")]) as opened,
                      patch.object(probe.time, "sleep")):
                    self.assertEqual(transport.get(url)[0], b"ok")
                rows = events(Path(tmp))
                self.assertEqual([row["logical_request"] for row in rows], [1, 1])
                self.assertEqual([row["attempt"] for row in rows], [1, 2])
                self.assertTrue(all(row["elapsed_seconds"] >= 0 for row in rows))
                self.assertIsNotNone(rows[0]["error_class"])
                self.assertEqual(opened.call_args_list[0].args[0].full_url,
                                 opened.call_args_list[1].args[0].full_url)

    def test_429_retry_after_constraints(self):
        url = probe.data_url("quotes", START, END)
        for header, delay in (("30", 30), ("31", None), ("Wed, 21 Oct 2015 07:28:00 GMT", None)):
            with self.subTest(header=header), TemporaryDirectory() as tmp:
                response = Response(429)
                response.headers["Retry-After"] = header
                transport = probe.Transport(Path(tmp))
                with (patch.object(transport, "open", side_effect=[response, Response(200, b"ok")]) as opened,
                      patch.object(probe.time, "sleep")):
                    if delay is None:
                        with self.assertRaisesRegex(probe.RetrievalError, "HTTP 429"):
                            transport.get(url)
                        opened.assert_called_once()
                    else:
                        self.assertEqual(transport.get(url)[0], b"ok")
                        self.assertEqual(opened.call_count, 2)
                self.assertEqual(events(Path(tmp))[0]["retry_backoff_seconds"], delay)

    def test_global_budget_reached_mid_retry(self):
        url = probe.data_url("quotes", START, END)
        with TemporaryDirectory() as tmp:
            transport = probe.Transport(Path(tmp))
            transport.requests = probe.MAX_REQUESTS - 2
            with (patch.object(transport, "open", side_effect=[Response(503), TimeoutError("timed out")]),
                  patch.object(probe.time, "sleep"),
                  self.assertRaisesRegex(probe.RetrievalError, "global HTTP request budget exhausted")):
                transport.get(url)
            rows = events(Path(tmp))
            self.assertEqual([row["request"] for row in rows], [8499, 8500])
            self.assertEqual([row["retry_backoff_seconds"] for row in rows], [2, None])

    def test_permanent_errors_and_global_budget_do_not_retry(self):
        url = probe.data_url("quotes", START, END)
        cases = [
            (Response(403, b"refused"), 0, "HTTP 403"),
            (Response(403, b"partial refusal", timeout=True), 0, "response read failed"),
            (URLError("certificate verification failed"), 0, "certificate verification failed"),
            (TimeoutError("timed out"), probe.MAX_REQUESTS - 1, "timed out"),
        ]
        for reply, request_count, message in cases:
            with self.subTest(message=message), TemporaryDirectory() as tmp:
                transport = probe.Transport(Path(tmp))
                transport.requests = request_count
                with (patch.object(transport, "open", side_effect=[reply]) as opened,
                      patch.object(probe.time, "sleep") as sleep):
                    with self.assertRaisesRegex(probe.RetrievalError, message):
                        transport.get(url)
                    opened.assert_called_once()
                    sleep.assert_not_called()
                self.assertEqual(transport.requests, request_count + 1)
                self.assertEqual(len(events(Path(tmp))), 1)


if __name__ == "__main__":
    unittest.main()
