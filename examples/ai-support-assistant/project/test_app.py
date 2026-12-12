import unittest

import app


class Baseline(unittest.TestCase):
    def test_partner(self):
        self.assertEqual(app.answer("partner", "standard"), ("7 days", "v3"))


if __name__ == "__main__":
    unittest.main()
