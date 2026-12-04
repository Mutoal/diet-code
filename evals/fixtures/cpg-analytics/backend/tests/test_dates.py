import unittest
from datetime import date

from app.dates import fiscal_week_number, fiscal_week_start


class RetailCalendarTest(unittest.TestCase):
    def test_default_week_starts_sunday(self):
        self.assertEqual(fiscal_week_start(date(2026, 12, 2)), date(2026, 11, 29))

    def test_valuco_week_starts_saturday(self):
        self.assertEqual(fiscal_week_start(date(2026, 12, 2), "valuco"), date(2026, 11, 28))

    def test_week_number_counts_from_week_of_january_first(self):
        self.assertEqual(fiscal_week_number(date(2026, 1, 1)), 1)
        self.assertEqual(fiscal_week_number(date(2026, 1, 4)), 2)


if __name__ == "__main__":
    unittest.main()
