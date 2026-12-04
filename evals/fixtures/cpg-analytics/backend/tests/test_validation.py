import unittest

from app.validation import is_valid_upc


class UpcTest(unittest.TestCase):
    def test_upc_a(self):
        self.assertTrue(is_valid_upc("036000291452"))
        self.assertFalse(is_valid_upc("036000291453"))

    def test_ean_13(self):
        self.assertTrue(is_valid_upc("4006381333931"))

    def test_rejects_other_lengths_and_letters(self):
        self.assertFalse(is_valid_upc("12345"))
        self.assertFalse(is_valid_upc("03600029145X"))


if __name__ == "__main__":
    unittest.main()
