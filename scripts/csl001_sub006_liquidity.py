"""Characterize displayed BTC/USD liquidity using only the sealed Attempt 02 files."""

import argparse
from collections import Counter
from decimal import Decimal
import math
from pathlib import Path

if __package__:
    from . import csl001_alpaca_probe as probe
    from . import csl001_sub005_replay as replay
else:
    import csl001_alpaca_probe as probe
    import csl001_sub005_replay as replay

LEVELS = (25, 50, 75, 100, 250, 500)
PERCENTILES = (1, 10, 25, 50, 75, 90, 95, 99)


def distribution(counts, total):
    if not total:
        return {}
    ranks = iter((p, math.ceil(total * p / 100)) for p in PERCENTILES)
    pending = next(ranks, None)
    quantiles = {}
    cumulative = 0
    for value in sorted(counts):
        cumulative += counts[value]
        while pending and cumulative >= pending[1]:
            quantiles[f"p{pending[0]}"] = value
            pending = next(ranks, None)
    return {"min": min(counts), **quantiles, "max": max(counts),
            "distinct": len(counts),
            "top_10_exact_share": sum(sorted(counts.values(), reverse=True)[:10]) / total}


def modes(counts):
    return [{"value": value, "count": count}
            for value, count in sorted(counts.items(), key=lambda item: (-item[1], item[0]))[:10]]


class Side:
    def __init__(self):
        self.sizes = Counter()
        self.notionals = Counter()
        self.usd_buckets = Counter()
        self.n = 0
        self.price = self.size = self.price2 = self.size2 = self.cross = Decimal(0)

    def add(self, price, size, notional):
        self.sizes[size] += 1
        self.notionals[notional] += 1
        self.usd_buckets[math.floor(notional / 5) * 5] += 1
        self.n += 1
        self.price += price
        self.size += size
        self.price2 += price * price
        self.size2 += size * size
        self.cross += price * size

    def report(self, daily):
        vx = self.n * self.price2 - self.price ** 2
        vy = self.n * self.size2 - self.size ** 2
        correlation = ((self.n * self.cross - self.price * self.size) / (vx * vy).sqrt()
                       if vx > 0 and vy > 0 else None)
        result = {
            "size_btc": distribution(self.sizes, self.n),
            "notional_usd": distribution(self.notionals, self.n),
            "pearson_price_vs_btc_size": correlation,
        }
        if not daily:
            result.update(common_btc_sizes=modes(self.sizes),
                          common_exact_usd_notionals=modes(self.notionals),
                          common_5_usd_bins=modes(self.usd_buckets))
        return result


class Population:
    def __init__(self):
        self.bid, self.ask = Side(), Side()
        self.coverage = Counter()
        self.eligible = 0
        self.rows = 0
        self.denominator = 0

    def add(self, row=None):
        self.denominator += 1
        if row is None:
            return
        bid, ask, bid_size, ask_size = row
        bid_usd, ask_usd = bid * bid_size, ask * ask_size
        self.bid.add(bid, bid_size, bid_usd)
        self.ask.add(ask, ask_size, ask_usd)
        self.rows += 1
        if 0 < bid < ask and min(bid_size, ask_size) > 0:
            self.eligible += 1
            for level in LEVELS:
                self.coverage[level] += min(bid_usd, ask_usd) >= level

    def report(self, daily=False):
        return {
            "denominator": self.denominator, "rows_with_values": self.rows,
            "positive_uncrossed_rows": self.eligible,
            "bid": self.bid.report(daily), "ask": self.ask.report(daily),
            "both_side_displayed_coverage": {
                str(level): {"count": self.coverage[level],
                             "share": self.coverage[level] / self.denominator if self.denominator else None}
                for level in LEVELS},
        }


def prevailing(rows, instant):
    # Compare timestamp then API position independently of the probe's sorted bisect.
    selected = max(((stamp, index, fields) for index, (stamp, fields) in enumerate(rows)
                    if stamp <= instant), default=None)
    if selected is None or instant - selected[0] > 60 * probe.NS:
        return None
    bid, ask, bid_size, ask_size = fields = selected[2]
    # The probe validates Decimal spread at the exact 100 bps boundary.
    if 0 < bid < ask and min(bid_size, ask_size) > 0:
        if (ask - bid) / ((ask + bid) / 2) * 10000 <= 100:
            return fields
    return None


class Liquidity:
    def __init__(self):
        self.all_quotes, self.samples = Population(), Population()
        self.daily = {}

    def summarize(self, samples, bars, start, end):
        def observe():
            day = None
            for close, rows in samples:
                current_day = probe.utc_text(close)[:10]
                if current_day != day:
                    if day is not None:
                        self.daily[day] = {"all_quote_rows": daily_rows.report(daily=True),
                                           "prevailing_10s": daily_samples.report(daily=True)}
                    day = current_day
                    daily_rows, daily_samples = Population(), Population()
                fields = []
                for stamp, row in rows:
                    quote = tuple(Decimal(row[key]) for key in ("bp", "ap", "bs", "as"))
                    fields.append((stamp, quote))
                    self.all_quotes.add(quote)
                    daily_rows.add(quote)
                selected = prevailing(fields, (close + 10) * probe.NS)
                self.samples.add(selected)
                daily_samples.add(selected)
                yield close, rows
            if day is not None:
                self.daily[day] = {"all_quote_rows": daily_rows.report(daily=True),
                                   "prevailing_10s": daily_samples.report(daily=True)}

        return probe.quote_metrics(observe(), bars, start, end)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    parser.add_argument("--expected-seal-sha256", required=True)
    args = parser.parse_args()
    analysis = Liquidity()
    try:
        derived = replay.derive(args.snapshot, args.expected_seal_sha256,
                                summarize_quotes=analysis.summarize)
        canonical = derived["measurements"]["quotes"]["latencies_seconds"]["10"]
        prevailing_summary = analysis.samples.report()
        if (not all(derived["matches_failure_record"].values())
                or analysis.samples.rows != canonical["valid_count"]
                or analysis.samples.coverage[500] != canonical["both_sides_counts"]["500"]
                or prevailing_summary["bid"]["notional_usd"].get("p50") != canonical["bid_usd"].get("p50")
                or prevailing_summary["ask"]["notional_usd"].get("p50") != canonical["ask_usd"].get("p50")):
            raise ValueError("replay or independent prevailing calculations disagree")
    except (ValueError, OSError, KeyError, TypeError, ArithmeticError, IndexError) as exc:
        parser.exit(1, f"offline liquidity analysis failed: {exc}\n")
    result = {
        "artifact": "exploratory_displayed_liquidity", "claim_basis": "COMPUTED",
        "formal_feasibility": "UNVERIFIED", "source": derived["source"],
        "calculation_source_sha256": {
            path.name: probe.digest(path.read_bytes())
            for path in (Path(__file__), Path(replay.__file__), Path(probe.__file__))
        },
        "matches_failure_record": derived["matches_failure_record"],
        "all_quote_rows": analysis.all_quotes.report(),
        "prevailing_10s": prevailing_summary,
        "daily_by_sample_close_utc": analysis.daily,
    }
    print(probe.encode(result).decode())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
