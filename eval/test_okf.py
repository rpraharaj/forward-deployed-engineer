"""Unit tests for the stdlib OKF v0.3 workspace validator, indexer, and reporter."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
OKF_TOOL = ROOT / "scripts/fde-okf.py"


class FdeOkfTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.ws = Path(self.temp.name) / ".fde"

    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, "-B", str(OKF_TOOL), *args],
            capture_output=True, text=True, timeout=15,
        )

    def test_init_validate_index_and_report_lifecycle(self):
        res = self.run_cli("init", str(self.ws), "--title", "Billing Engagement")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertTrue((self.ws / "index.md").is_file())
        self.assertTrue((self.ws / "log.md").is_file())

        # Non-concept working files must be skipped cleanly per OKF v0.3 §3.2
        (self.ws / "STATUS.md").write_text("# Engagement status\nNo frontmatter.\n", encoding="utf-8")

        # Valid human-reviewed concept
        (self.ws / "02-system-map.md").write_text(
            "---\n"
            "type: System Map\n"
            "title: Billing System Map\n"
            "description: Bounded map of the billing service.\n"
            "tags: [billing, recon]\n"
            "status: reviewed\n"
            "generated:\n"
            "  by: fde-skills/repo-recon\n"
            '  at: "2026-12-01T10:00:00Z"\n'
            "verified:\n"
            '  - by: "human:rev-eng-101"\n'
            '    at: "2026-12-01T12:00:00Z"\n'
            "x-fde-engagement: billing\n"
            'x-fde-source-revision: "no repository yet"\n'
            'x-fde-confidence: "Core path confirmed"\n'
            "---\n\n"
            "# Billing System Map\n\n"
            "- Refund flow verified `[confirmed]`.\n",
            encoding="utf-8",
        )

        # Concept whose trust tier degraded because agent edited after human verification
        (self.ws / "04-feasibility.md").write_text(
            "---\n"
            "type: Feasibility Assessment\n"
            "title: Multi-Currency Feasibility\n"
            "description: Code grounding for multi-currency refunds.\n"
            "status: draft\n"
            "generated:\n"
            "  by: fde-skills/feasibility-probe\n"
            '  at: "2026-12-05T10:00:00Z"\n'
            "verified:\n"
            '  - by: "human:rev-eng-101"\n'
            '    at: "2026-12-02T09:00:00Z"\n'
            '  - by: "process:ci-check"\n'
            '    at: "2026-12-05T11:00:00Z"\n'
            "x-fde-engagement: billing\n"
            'x-fde-source-revision: "no repository yet"\n'
            "---\n\n"
            "See [System Map](./02-system-map.md).\n"
            "Downstream export schema is `[unverified]`.\n",
            encoding="utf-8",
        )

        val = self.run_cli("validate", str(self.ws), "--strict")
        self.assertEqual(val.returncode, 0, val.stdout + val.stderr)
        self.assertIn("2 OKF concept(s)", val.stdout)

        idx = self.run_cli("index", str(self.ws), "--write")
        self.assertEqual(idx.returncode, 0, idx.stderr)
        index_text = (self.ws / "index.md").read_text(encoding="utf-8")
        # Root frontmatter must be preserved
        self.assertIn('okf_version: "0.3"', index_text)
        self.assertIn('title: "Billing Engagement"', index_text)
        self.assertIn("Billing System Map", index_text)
        self.assertIn("`human-reviewed`", index_text)
        self.assertIn("`machine-confirmed`", index_text)

        rep = self.run_cli("report", str(self.ws))
        self.assertEqual(rep.returncode, 0, rep.stderr)
        self.assertIn("02-system-map.md | System Map | reviewed | human-reviewed | no | 0", rep.stdout)
        self.assertIn("04-feasibility.md | Feasibility Assessment | draft | machine-confirmed | no | 1", rep.stdout)

    def test_stale_broken_link_and_secret_detection(self):
        self.run_cli("init", str(self.ws))
        (self.ws / "bad.md").write_text(
            "---\n"
            "type: Runbook\n"
            "title: Bad Runbook\n"
            'stale_after: "2020-01-01T00:00:00Z"\n'
            "---\n\n"
            "See [Missing](./does-not-exist.md).\n"
            "AKIA1234567890ABCDEF\n",
            encoding="utf-8",
        )
        res = self.run_cli("validate", str(self.ws))
        self.assertEqual(res.returncode, 1)
        self.assertIn("stale", res.stdout)
        self.assertIn("broken bundle link", res.stdout)
        self.assertIn("potential secret detected", res.stderr)


if __name__ == "__main__":
    unittest.main()
