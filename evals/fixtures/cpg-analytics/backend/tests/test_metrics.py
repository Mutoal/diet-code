import unittest
from datetime import date

from app import metrics


class MetricsTest(unittest.TestCase):
    def test_net_revenue_subtracts_trade_spend_and_returns(self):
        self.assertEqual(metrics.net_revenue(4275.0, 380.0, 45.5), 3849.5)

    def test_sell_through_rate(self):
        self.assertEqual(metrics.sell_through_rate(950, 1200), 0.7917)

    def test_sell_through_rate_with_nothing_shipped(self):
        self.assertEqual(metrics.sell_through_rate(10, 0), 0.0)

    def test_summarise_week(self):
        row = {"retailer_id": "northmart", "week_start": date(2026, 1, 4), "units_shipped": 1200,
               "units_sold": 950, "gross": 4275.0, "trade_spend": 380.0, "returns": 45.5}
        summary = metrics.summarise_week(row)
        self.assertEqual(summary["week_start"], "2026-01-04")
        self.assertEqual(summary["net_revenue"], 3849.5)


if __name__ == "__main__":
    unittest.main()
