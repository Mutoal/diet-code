import unittest
from datetime import date

from app.retailer_adapters import load_adapter


class AdapterTest(unittest.TestCase):
    def test_northmart_converts_cases_to_units(self):
        parse_feed = load_adapter("northmart")
        rows = parse_feed({"lines": [{"date": "2026-01-06", "upc": "036000291452",
                                      "cases_shipped": 5, "pack": "CASE24", "scan_units": 90}]})
        self.assertEqual(rows[0]["units_shipped"], 120)
        self.assertEqual(rows[0]["week_start"], date(2026, 1, 4))

    def test_valuco_uses_its_own_week(self):
        parse_feed = load_adapter("valuco")
        rows = parse_feed({"weekly_items": [{"week_ending": "2026-01-09", "gtin": "00036000291452",
                                             "received_units": 48, "pos_units": 40}]})
        self.assertEqual(rows[0]["week_start"], date(2026, 1, 3))

    def test_greenbasket_adds_up_stores(self):
        parse_feed = load_adapter("greenbasket")
        rows = parse_feed({"period_start": "2026-01-04", "stores": [
            {"items": [{"upc": "036000291452", "delivered": 24, "sold": 20}]},
            {"items": [{"upc": "036000291452", "delivered": 24, "sold": 11}]}]})
        self.assertEqual(rows[0]["units_sold"], 31)

    def test_unknown_retailer(self):
        with self.assertRaises(KeyError):
            load_adapter("cornerstore")


if __name__ == "__main__":
    unittest.main()
