import unittest

from app.pricing import round_invoice_amount, round_shelf_price


class PricingTest(unittest.TestCase):
    def test_shelf_price_ends_in_nine(self):
        self.assertEqual(round_shelf_price(4.858), 4.89)
        self.assertEqual(round_shelf_price(4.99), 4.99)

    def test_invoice_amount_rounds_half_even(self):
        self.assertEqual(round_invoice_amount(2.675), 2.68)
        self.assertEqual(round_invoice_amount(2.665), 2.66)


if __name__ == "__main__":
    unittest.main()
