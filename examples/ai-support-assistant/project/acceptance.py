import unittest

import app


class Acceptance(unittest.TestCase):
    def test_current_source(self):
        self.assertEqual(app.answer("retail", "standard"), ("14 days", "v2"))

    def test_review(self):
        for case in [("retail", "custom"), ("retail", "other"), ("unknown", "standard")]:
            with self.subTest(case=case):
                self.assertEqual(app.answer(*case), ("review", None))

    def test_conflict(self):
        from unittest.mock import patch
        with patch.object(app, "POLICIES", app.POLICIES + [("partner", "v4", True, 8)]):
            self.assertEqual(app.answer("partner", "standard"), ("review", None))


if __name__ == "__main__":
    unittest.main()
