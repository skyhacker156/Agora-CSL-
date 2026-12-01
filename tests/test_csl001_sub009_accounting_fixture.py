from decimal import Decimal
import unittest

from scripts import csl001_sub009_accounting_fixture as accounting


class SyntheticAccountingTests(unittest.TestCase):
    def assert_conserved(self, ledger):
        self.assertEqual(ledger.gross_purchased_btc,
                         ledger.sold_btc + ledger.posted_fees_btc + ledger.pending_fee_btc + ledger.net_btc)
        self.assertGreaterEqual(ledger.net_btc, 0)

    def test_pending_fee_reserves_inventory_before_it_posts(self):
        ledger = accounting.Inventory()
        ledger.enter()
        self.assert_conserved(ledger)
        self.assertEqual(ledger.posted_btc, Decimal("0.0005"))
        self.assertEqual(ledger.pending_fee_btc, Decimal("0.00000125"))
        self.assertEqual(ledger.net_btc, Decimal("0.00049875"))
        self.assertEqual(ledger.sellable_btc, Decimal("0.0004"))
        self.assertEqual(ledger.exit(), Decimal("0.0004"))
        self.assert_conserved(ledger)
        self.assertEqual(ledger.net_btc, Decimal("0.00009875"))
        self.assertEqual(ledger.exit(), 0)
        ledger.post_fee()
        self.assert_conserved(ledger)
        self.assertEqual(ledger.pending_fee_btc, 0)
        self.assertEqual(ledger.posted_btc, Decimal("0.00009875"))

    def test_repeated_operations_conserve_inventory_and_carry_residual(self):
        ledger = accounting.Inventory()
        expected = [
            ("0.0004", "0.00009875"),
            ("0.0005", "0.00009750"),
            ("0.0005", "0.00009625"),
        ]
        for sell, residual in expected:
            ledger.enter()
            self.assert_conserved(ledger)
            self.assertEqual(ledger.exit(), Decimal(sell))
            self.assert_conserved(ledger)
            ledger.post_fee()
            self.assert_conserved(ledger)
            self.assertEqual(ledger.net_btc, Decimal(residual))
            self.assertEqual(ledger.sellable_btc, 0)
        self.assertEqual(ledger.sold_btc, Decimal("0.0014"))
        self.assertEqual(ledger.posted_fees_btc, Decimal("0.00000375"))

    def test_immediate_and_reserved_delayed_posting_leave_same_btc(self):
        immediate, delayed = accounting.Inventory(), accounting.Inventory()
        for _ in range(3):
            immediate.enter()
            immediate.post_fee()
            delayed.enter()
            self.assertEqual(immediate.exit(), delayed.exit())
            delayed.post_fee()
            self.assertEqual(immediate, delayed)
            self.assert_conserved(delayed)


if __name__ == "__main__":
    unittest.main()
