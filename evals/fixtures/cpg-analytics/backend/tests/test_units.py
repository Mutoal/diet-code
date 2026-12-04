import unittest

from app.units import cases_to_units


class UnitsTest(unittest.TestCase):
    def test_known_pack_codes(self):
        self.assertEqual(cases_to_units(10, "CASE24"), 240)
        self.assertEqual(cases_to_units(10, "TRAY12"), 120)
        self.assertEqual(cases_to_units(2.5, "6PK"), 15)

    def test_unknown_pack_code_is_an_error(self):
        with self.assertRaises(ValueError):
            cases_to_units(1, "PALLET")


if __name__ == "__main__":
    unittest.main()
