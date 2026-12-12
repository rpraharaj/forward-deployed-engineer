import unittest

import app


class Baseline(unittest.TestCase):
    def test_usd(self):
        payment = {"id": 7, "currency": "USD", "paid_minor": 2000}
        self.assertEqual(app.export_row(app.refund(payment, 500)), "7,500")


if __name__ == "__main__":
    unittest.main()
