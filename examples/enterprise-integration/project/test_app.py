import unittest

import app


class Baseline(unittest.TestCase):
    def test_one_event(self):
        rows = []
        app.sync([("north", 42, 3)], rows)
        self.assertEqual(rows, [("north", 42, 3)])


if __name__ == "__main__":
    unittest.main()
