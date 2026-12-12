import unittest

import app


class Acceptance(unittest.TestCase):
    def test_reject_before_export(self):
        for code in ("EUR", "JPY", ""):
            with self.subTest(code=code), self.assertRaises(ValueError):
                app.refund({"id": 7, "currency": code, "paid_minor": 2000}, 500)

    def test_existing_limits(self):
        for amount in (-1, 0, 2001):
            with self.assertRaises(ValueError):
                app.refund({"id": 7, "currency": "USD", "paid_minor": 2000}, amount)

    def test_export_contract(self):
        self.assertEqual(app.export_row((9, 2000, "USD")), "9,2000")
        with self.assertRaises(ValueError):
            app.export_row((9, 2000, "EUR"))


if __name__ == "__main__":
    unittest.main()
