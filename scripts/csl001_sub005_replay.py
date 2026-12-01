"""Read and reconstruct the anchored SUB-005 failed attempt without network access."""

import argparse
import json
from pathlib import Path

if __package__:
    from . import csl001_alpaca_probe as probe
else:
    import csl001_alpaca_probe as probe

ATTEMPT_SEAL = "2428a2acb569a3c6ac5220c14fb351847d3795e97cc05543810af8ddb657346a"
ORIGINAL_COMMIT = "9a4128fd8c3f46e728589a16c5448a15675b374d"
ORIGINAL_SOURCES = {
    "csl001_alpaca_probe.py": "fc1e50fe66ccde82df0a78f4f1cda113489229470b97b8ae9a3fe41d1b58cb82",
    "csl001_data_probe.py": "34ded241a51560091a0402f33b10c58b51599897b78b3aced376b1290359871f",
}
SAMPLE_HASH = "1afb74e15bc99fd26977a8a0955cd57c0243e75a671d11c8507454e9e4776ed8"


class RecordedMarket:
    def __init__(self, folder, attempts):
        self.folder = folder
        if any("logical_request" in entry for entry in attempts):
            raise ValueError("OA-03 request logs are unsupported by the Attempt 02 replay")
        self.attempts = iter(attempts)
        self.requests = 0

    def get(self, url):
        for retry in (1, 2):
            entry = next(self.attempts, None)
            self.requests += 1
            if (entry is None or entry["url"] != url or entry["request"] != self.requests
                    or entry["attempt"] != retry):
                raise ValueError(f"request log diverges at market attempt {self.requests}: {url}")
            filename = f"response-{self.requests:05}.bin"
            if entry["file"] != filename:
                raise ValueError(f"unexpected response name at market attempt {self.requests}")
            body = (self.folder / filename).read_bytes()
            if len(body) != entry["bytes"] or probe.digest(body) != entry["sha256"]:
                raise ValueError(f"request log does not match {filename}")
            if entry["status"] == 200:
                # Request start rounded down to a second is a lower bound on
                # response retrieval. Replay rejects rows beyond that bound.
                return body, probe.timestamp(entry["requested_utc"])
            if entry["status"] != 429 or retry == 2:
                raise ValueError(f"unexpected market response HTTP {entry['status']}")


def derive(folder, anchor, *, summarize_quotes=probe.quote_metrics):
    if anchor.lower() != ATTEMPT_SEAL:
        raise ValueError("anchor does not identify Run 01 Attempt 02")
    failed = probe.verify_snapshot(folder, anchor)
    if (failed["status"] != "failed" or failed["error"] != f"{probe.FEES}: HTTP 403"
            or failed["implementation_sha256"] != ORIGINAL_SOURCES
            or failed["report_version"] != 3 or failed["started_utc"] != "2026-12-01T03:22:58Z"):
        raise ValueError("unexpected failure record for Run 01 Attempt 02")
    window = failed["window"]
    end = probe.timestamp("2026-11-30T00:00:00Z") // probe.NS
    start, closes = probe.plan(end, 90, 2000, probe.timestamp(failed["started_utc"]) // probe.NS)
    samples = (folder / "sample-closes.json").read_bytes()
    if (samples != probe.encode(closes) or probe.digest(samples) != SAMPLE_HASH
            or window["sample_closes_sha256"] != SAMPLE_HASH
            or window["start_utc"] != probe.utc_text(start) or window["end_utc"] != probe.utc_text(end)
            or window["quote_samples"] != len(closes)):
        raise ValueError("retained sample plan does not match frozen inputs")
    attempts = [json.loads(line) for line in (folder / "requests.jsonl").read_bytes().splitlines()]
    fees = attempts.pop()
    if fees["url"] != probe.FEES or fees["status"] != 403 or any(
            entry["url"] == probe.FEES for entry in attempts):
        raise ValueError("expected one terminal fee HTTP 403")
    source = RecordedMarket(folder, attempts)
    measured = {}
    probe.collect_market(source, start, end, closes, measured, summarize_quotes=summarize_quotes)
    if source.requests != len(attempts):
        raise ValueError("unconsumed market attempts in the request log")
    matches = {name: probe.encode(value) == probe.encode(failed[name])
               for name, value in measured.items()}
    return {
        "artifact": "derived_market_replay", "claim_basis": "COMPUTED",
        "evidence_lifecycle": "REPRODUCED" if all(matches.values()) else "INCONCLUSIVE",
        "formal_feasibility": "UNVERIFIED", "pr_7": "UNVERIFIED",
        "source": {"implementation_commit": ORIGINAL_COMMIT, "seal_sha256": anchor.lower(),
                   "status": "failed", "window": window, "started_utc": failed["started_utc"]},
        "replay_source_sha256": {
            path.name: probe.digest(path.read_bytes())
            for path in (Path(__file__), Path(probe.__file__))
        },
        "market_attempts_consumed": source.requests,
        "matches_failure_record": matches, "measurements": measured,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    parser.add_argument("--expected-seal-sha256", required=True)
    args = parser.parse_args()
    try:
        result = derive(args.snapshot, args.expected_seal_sha256)
    except (ValueError, OSError, KeyError, TypeError, IndexError) as exc:
        parser.exit(1, f"offline replay failed: {exc}\n")
    print(probe.encode(result).decode())
    return 0 if all(result["matches_failure_record"].values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
