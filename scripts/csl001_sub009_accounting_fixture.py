"""Synthetic BTC inventory fixture. Constants are assumptions, not venue rules."""

import json
from dataclasses import dataclass
from decimal import Decimal

ZERO = Decimal("0")
GROSS_ENTRY = Decimal("0.0005")
ENTRY_FEE_RATE = Decimal("0.0025")
LOT_INCREMENT = Decimal("0.0001")
MIN_SELL = Decimal("0.0001")


@dataclass
class Inventory:
    posted_btc: Decimal = ZERO
    pending_fee_btc: Decimal = ZERO
    gross_purchased_btc: Decimal = ZERO
    posted_fees_btc: Decimal = ZERO
    sold_btc: Decimal = ZERO

    @property
    def net_btc(self):
        return self.posted_btc - self.pending_fee_btc

    @property
    def sellable_btc(self):
        rounded = (self.net_btc // LOT_INCREMENT) * LOT_INCREMENT
        return rounded if rounded >= MIN_SELL else ZERO

    def enter(self):
        self.gross_purchased_btc += GROSS_ENTRY
        self.posted_btc += GROSS_ENTRY
        self.pending_fee_btc += GROSS_ENTRY * ENTRY_FEE_RATE

    def post_fee(self):
        self.posted_btc -= self.pending_fee_btc
        self.posted_fees_btc += self.pending_fee_btc
        self.pending_fee_btc = ZERO

    def exit(self):
        quantity = self.sellable_btc
        self.posted_btc -= quantity
        self.sold_btc += quantity
        return quantity


def fixture():
    inventory = Inventory()
    cycles = []
    for index in range(1, 4):
        inventory.enter()
        net_before_exit = inventory.net_btc
        pending_before_exit = inventory.pending_fee_btc
        quantity = inventory.exit()
        inventory.post_fee()
        cycles.append({
            "cycle": index, "net_btc_before_exit": net_before_exit,
            "pending_fee_btc_before_exit": pending_before_exit,
            "sold_btc": quantity, "residual_btc": inventory.net_btc,
        })
    return {
        "classification": "synthetic_inventory_fixture",
        "assumptions": {
            "gross_entry_btc": GROSS_ENTRY, "entry_fee_rate": ENTRY_FEE_RATE,
            "lot_increment_btc": LOT_INCREMENT, "minimum_sell_btc": MIN_SELL,
            "entry_fee_asset": "BTC", "fee_posting": "after exit, reserved at entry",
            "residual_policy": "pool BTC across cycles",
            "exit_fee_btc": ZERO,
        },
        "cycles": cycles, "totals": vars(inventory),
    }


if __name__ == "__main__":
    print(json.dumps(fixture(), default=str, indent=2))
