import unittest

import app


class Acceptance(unittest.TestCase):
    def test_replay(self):
        rows = [("north", 42, 3)]
        app.sync(app.EVENTS, rows)
        app.sync(app.EVENTS, rows)
        self.assertEqual(rows, [("north", 42, 3), ("south", 42, 2)])

    def test_conflict(self):
        rows = [("south", 42, 2)]
        with self.assertRaises(ValueError):
            app.sync([("south", 42, 5)], rows)
        self.assertEqual(rows, [("south", 42, 2)])

    def test_distinct_orders(self):
        rows = []
        app.sync([("north", 3, 1), ("north", 4, 1)], rows)
        self.assertEqual(rows, [("north", 3, 1), ("north", 4, 1)])


if __name__ == "__main__":
    unittest.main()
