"""Compare displayed fixed-BTC and fixed-USD coverage on sealed Attempt 02."""

import argparse
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

if __package__:
    from . import csl001_alpaca_probe as probe
    from . import csl001_sub005_replay as replay
    from .csl001_sub006_liquidity import prevailing
else:
    import csl001_alpaca_probe as probe
    import csl001_sub005_replay as replay
    from csl001_sub006_liquidity import prevailing

LEVELS = tuple(map(Decimal, ("0.00025", "0.0005", "0.00075", "0.001")))
PAIR = {
    (1, 1): "both", (1, 0): "fixed_btc_only",
    (0, 1): "fixed_usd_only", (0, 0): "neither",
}


class Coverage:
    def __init__(self):
        self.totals = Counter()
        self.daily = defaultdict(Counter)

    def summarize(self, samples, bars, start, end):
        def observe():
            for close, rows in samples:
                decoded = [(stamp, probe.quote_fields(row)) for stamp, row in rows]
                selected = prevailing(decoded, (close + 10) * probe.NS)
                counts = Counter(scheduled=1)
                if selected is not None:
                    bid, ask, bid_size, ask_size = selected
                    counts["valid"] = 1
                    counts.update({str(level): int(min(bid_size, ask_size) >= level)
                                   for level in LEVELS})
                    counts["50_usd"] = int(min(bid * bid_size, ask * ask_size) >= 50)
                btc, usd = counts["0.0005"], counts["50_usd"]
                counts[PAIR[btc, usd]] = 1
                self.totals.update(counts)
                self.daily[probe.utc_text(close)[:10]].update(counts)
                yield close, rows

        return probe.quote_metrics(observe(), bars, start, end)


def summarize_counts(counts):
    scheduled = counts["scheduled"]

    def coverage(key):
        return {"count": counts[key], "share": probe.ratio(counts[key], scheduled)}

    return {
        "scheduled_count": scheduled, "valid_prevailing_count": counts["valid"],
        "fixed_btc": {str(level): coverage(str(level)) for level in LEVELS},
        "fixed_50_usd": coverage("50_usd"),
        "paired_0.0005_btc_vs_50_usd": {
            **{key: counts[key] for key in PAIR.values()},
            "btc_minus_usd_share": probe.ratio(counts["0.0005"] - counts["50_usd"], scheduled),
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    parser.add_argument("--expected-seal-sha256", required=True)
    args = parser.parse_args()
    coverage = Coverage()
    try:
        derived = replay.derive(args.snapshot, args.expected_seal_sha256,
                                summarize_quotes=coverage.summarize)
        quotes = derived["measurements"]["quotes"]
        if (not all(derived["matches_failure_record"].values())
                or coverage.totals["scheduled"] != quotes["sample_count"]
                or coverage.totals["valid"] != quotes["latencies_seconds"]["10"]["valid_count"]):
            raise ValueError("scheduled or valid quote counts differ from the anchored replay")
    except (ValueError, OSError, KeyError, TypeError, ArithmeticError, IndexError) as exc:
        parser.exit(1, f"offline fixed-quantity diagnostic failed: {exc}\n")
    print(probe.encode({
        "artifact": "exploratory_fixed_quantity_coverage", "claim_basis": "COMPUTED",
        "formal_feasibility": "UNVERIFIED", "source": derived["source"],
        "calculation_source_sha256": {
            path.name: probe.digest(path.read_bytes()) for path in (
                Path(__file__), Path(replay.__file__), Path(probe.__file__),
                Path(__file__).with_name("csl001_sub006_liquidity.py"),
            )
        },
        "matches_failure_record": derived["matches_failure_record"],
        "aggregate": summarize_counts(coverage.totals),
        "daily_by_sample_close_utc": {
            day: summarize_counts(counts) for day, counts in coverage.daily.items()
        },
    }).decode())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
