# SUB-007 | Alpaca BTC/USD order constraints and quote semantics

Activation: NONE. Scope is documentation and source review for FD18.

| Question | Finding and evidence scope |
| --- | --- |
| Minimum BTC/USD quantity | **DOCUMENTED, historical.** Alpaca's archived Broker API table gives 0.0001 BTC for BTCUSD. Its archived Trading API sample also gives `min_order_size = 0.0001` for BTC/USD, but the sample is labeled FTXU. Alpaca marks the archive outdated and warns that fractional precision can change. The current applicable minimum is **UNVERIFIED**. [Broker table](https://github.com/alpacahq/alpaca-docs/blob/2080c5e0efbbd812c48eef9209a7a9962de67d2a/content/broker/integration/crypto-trading-broker.md#L114-L120) · [Trading API example](https://github.com/alpacahq/alpaca-docs/blob/2080c5e0efbbd812c48eef9209a7a9962de67d2a/content/trading/crypto-trading.md#L36-L55) · [Archive notice](https://github.com/alpacahq/alpaca-docs/blob/2080c5e0efbbd812c48eef9209a7a9962de67d2a/README.md#L1-L3) |
| Minimum BTC/USD notional | **UNVERIFIED.** The archived trading guide documents fractional `qty` or `notional` input. It supplies no fixed USD minimum for BTC/USD. The archived quantity minimum implies a price-dependent equivalent of `0.0001 × price` USD. That arithmetic does not establish any separate minimum notional or whether a $50 order would be accepted. [Fractional order inputs](https://github.com/alpacahq/alpaca-docs/blob/2080c5e0efbbd812c48eef9209a7a9962de67d2a/content/trading/crypto-trading.md#L61-L65) |
| Quantity and price increments | **DOCUMENTED, historical.** The archived table gives a 0.0001 BTC quantity step and a $1 price step. The official SDK still exposes asset-level fields `min_order_size`, `min_trade_increment` and `price_increment` as optional values. The SDK supplies no current BTC/USD constants or rounding rules for notional orders. Current increments and order-type applicability are **UNVERIFIED**. [Broker table](https://github.com/alpacahq/alpaca-docs/blob/2080c5e0efbbd812c48eef9209a7a9962de67d2a/content/broker/integration/crypto-trading-broker.md#L114-L120) · [SDK Asset model](https://github.com/alpacahq/alpaca-py/blob/bcb514051ed51e7a4be0c1ff28a11a3441d1b063/alpaca/trading/models.py#L86-L88) |
| Quote-size units | **DOCUMENTED.** The SDK maps `bs` and `as` directly to bid and ask size and `bp` and `ap` to the corresponding prices. Its historical BTC/USD fixture uses fractional sizes and no scale conversion. **DERIVED.** Reading size as BTC and price as USD/BTC, each side's displayed USD notional is its own price times its quantity. This is the supported interpretation. An explicit current hosted unit declaration was unavailable. [SDK mapping](https://github.com/alpacahq/alpaca-py/blob/bcb514051ed51e7a4be0c1ff28a11a3441d1b063/alpaca/data/mappings.py#L14-L23) · [Historical BTC/USD fixture](https://github.com/alpacahq/alpaca-py/blob/bcb514051ed51e7a4be0c1ff28a11a3441d1b063/tests/data/test_historical_crypto_data.py#L150-L195) |
| Liquidity representation | **DOCUMENTED.** The official SDK calls `v1beta3/crypto/us/quotes` for historical US crypto quotes and describes its Quote type as a Level 1 bid/ask pair. It exposes a different endpoint for the latest order book. The historical fixture contains a price and size for each side and no per-side exchange ID. **DERIVED.** Treat the sampled records as the historical top-of-book representation published by the US feed. **UNVERIFIED.** The reviewed sources do not establish the exact matching-venue lineage for every retained row, whether displayed sizes aggregate multiple orders at that price, or how the feed is constructed. The quotes provide no queue position or fill guarantee. [SDK historical client](https://github.com/alpacahq/alpaca-py/blob/bcb514051ed51e7a4be0c1ff28a11a3441d1b063/alpaca/data/historical/crypto.py#L180-L208) · [Quote model](https://github.com/alpacahq/alpaca-py/blob/bcb514051ed51e7a4be0c1ff28a11a3441d1b063/alpaca/data/models/quotes.py#L11-L23) · [Separate latest order book](https://github.com/alpacahq/alpaca-py/blob/bcb514051ed51e7a4be0c1ff28a11a3441d1b063/alpaca/data/historical/crypto.py#L339-L366) |

**FD18 implication.** The reported 96.05% both-side displayed coverage at
$50 came from sampled closes and informed the candidate after data exposure.
The archived order settings do not validate that candidate. A fixed
$50 research notional can imply a BTC quantity between order increments.
For example, at a hypothetical $80,000/BTC it implies 0.000625 BTC. If the
archived 0.0001 BTC step were applicable and the model rounded down, the
result would be 0.0006 BTC, or $48 before fees. This is an illustration,
with actual increment, rounding behavior, signal-time coverage and fills
still to be established. FD18 remains open.

**Review limits.** The hosted crypto-trading, historical quote reference and
support pages returned HTTP 403 in this environment. The evidence above uses
pinned public Alpaca source repositories. No market-data, asset-metadata or
order endpoints were called. This review did not rerun the liquidity diagnostic.
