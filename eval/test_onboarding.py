"""Public command checks in disposable workspaces without agent accounts."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class OnboardingTests(unittest.TestCase):
    def setUp(self):
        area = tempfile.TemporaryDirectory()
        self.addCleanup(area.cleanup)
        self.home = Path(area.name).resolve()
        self.project = self.home / "practice copy"
        self.env = {**os.environ, "HOME": str(self.home)}
        self.env.pop("FDE_WORKSPACE", None)

    def cli(self, script, *args, expected=0, input_text="", cwd=None):
        path = (cwd or ROOT / "scripts") / script
        result = subprocess.run([sys.executable, "-B", str(path), *args],
                                env=self.env, text=True, cwd=cwd or self.home,
                                input=input_text, timeout=20, capture_output=True)
        output = result.stdout + result.stderr
        self.assertEqual(result.returncode, expected, output)
        return output

    def test_billing_walkthrough_from_guide(self):
        self.cli("setup.py", input_text=f"1\n{self.project}\n1\n1\n1\ny\n")
        self.cli("doctor.py", "--project", self.project, "--track", "assessment")
        self.cli("setup.py", "--project", self.project, "--track", "core", "--apply")
        self.cli("doctor.py", "--project", self.project, "--track", "core")
        app = self.project / "app.py"
        sample = ROOT / "examples/billing-refunds/sample/07-verification.md"
        guard = sample.read_text().split("```python\n")[1].split("```")[0]
        first, rest = app.read_text().split("\n", 1)
        app.write_text(first + "\n" + guard + rest)
        self.cli("test_app.py", cwd=self.project)
        self.cli("acceptance.py", cwd=self.project)
        report = self.cli("app.py", cwd=self.project)
        self.assertIn("EUR unsupported currency", report)
        self.assertEqual(report.count("7,500"), 1)

    def test_preview_and_interactive_cancel(self):
        self.cli("setup.py", "--practice", "billing-refunds", "--project", self.project)
        self.cli("setup.py", input_text=f"1\n{self.project}\n1\n1\n1\nn\n")
        self.assertFalse(self.project.exists())

    def test_exercises_and_second_round(self):
        for lesson, track, count, symptom in [
            ("billing-refunds", "assessment", 8, "EUR (7, 500, 'USD')"),
            ("ai-support-assistant", "ai", 51, "retail custom ('30 days', 'v1')"),
            ("enterprise-integration", "integration", 49, "('south', 42, 2)"),
        ]:
            with self.subTest(lesson=lesson):
                folder = self.home / lesson
                self.cli("setup.py", "--practice", lesson, "--project", folder, "--apply")
                self.assertEqual(len(list(folder.glob(".agents/skills/*/SKILL.md"))), count)
                self.cli("doctor.py", "--project", folder, "--track", track)
                self.assertIn(symptom, self.cli("app.py", cwd=folder))
                self.cli("test_app.py", cwd=folder)
                self.assertIn("FAIL:", self.cli("acceptance.py", cwd=folder, expected=1))
                app = folder / "app.py"
                start, entry = app.read_text().split('if __name__ == "__main__":')
                candidate = start + SOLUTIONS[lesson] + '\nif __name__ == "__main__":' + entry
                app.write_text(candidate)
                self.cli("app.py", cwd=folder)
                self.cli("test_app.py", cwd=folder)
                self.assertIn("Ran 3 tests", self.cli("acceptance.py", cwd=folder))
                self.cli("setup.py", "--practice", lesson, "--project", folder,
                         "--apply", expected=1)
                self.assertEqual(app.read_text(), candidate)

    def test_manual_existing_directory_unchanged(self):
        self.project.mkdir()
        for agent in ("claude", "other"):
            self.assertIn("fde-orient/SKILL.md", self.cli(
                "setup.py", "--project", self.project, "--agent", agent, "--apply"))
        self.assertEqual(list(self.project.iterdir()), [])

    def test_preview_warns_and_guided_install_can_switch_namespace(self):
        self.project.mkdir()
        personal = self.home / ".agents/skills/incident-triage"
        personal.mkdir(parents=True)
        (personal / "SKILL.md").write_text("existing")
        self.assertIn("collision", self.cli("setup.py", "--project", self.project))
        result = self.cli("setup.py", input_text=f"4\n2\n{self.project}\n1\n1\n1\n1\ny\ny\n")
        self.assertIn("Namespaced skills", result)
        self.assertTrue((self.project / ".agents/skills/fde-repo-recon/SKILL.md").exists())
        self.cli("doctor.py", "--project", self.project, "--track", "engagement")
        self.assertEqual((personal / "SKILL.md").read_text(), "existing")

    def test_ambiguous_workspace_no_write(self):
        (self.project / ".fde").mkdir(parents=True)
        (self.home / "practice copy-fde").mkdir()
        self.assertIn("Ambiguous", self.cli("setup.py", "--project", self.project,
                                          "--apply", expected=1))
        self.assertFalse((self.project / ".agents").exists())

    def test_practice_cannot_inherit_real_workspace(self):
        self.env["FDE_WORKSPACE"] = str(self.home)
        self.cli("setup.py", "--practice", "billing-refunds", "--project", self.project,
                 "--apply", expected=1)
        self.assertFalse(self.project.exists())

    def test_missing_or_edited_skill_reported_without_repair(self):
        self.project.mkdir()
        self.cli("doctor.py", "--project", self.project, "--track", "engagement", expected=1)
        self.cli("setup.py", "--project", self.project, "--apply")
        skill = self.project / ".agents/skills/fde-orient/SKILL.md"
        skill.write_text("team edits")
        self.cli("doctor.py", "--project", self.project, "--track", "engagement", expected=1)
        self.assertEqual(skill.read_text(), "team edits")

    def test_setup_refuses_library_and_linked_targets(self):
        self.cli("setup.py", "--project", ROOT, expected=1)
        self.project.mkdir()
        (self.project / ".agents").symlink_to(self.home, target_is_directory=True)
        self.cli("setup.py", "--project", self.project, "--apply", expected=1)
        self.assertFalse((self.home / "skills").exists())

    def test_selected_track_is_checked_in_full(self):
        self.project.mkdir()
        self.cli("setup.py", "--project", self.project, "--track", "assessment", "--apply")
        self.cli("doctor.py", "--project", self.project, "--track", "engagement", expected=1)
        self.cli("setup.py", "--project", self.project, "--track", "engagement", "--apply")
        self.cli("doctor.py", "--project", self.project, "--track", "engagement")
        self.env["FDE_WORKSPACE"] = str(self.home / "missing")
        self.cli("doctor.py", "--project", self.project, "--track", "engagement", expected=1)

    def test_status_template_is_portable(self):
        self.assertEqual((ROOT / "templates/engagement-status.md").read_bytes(),
                         (ROOT / "fde-core/skills/_shared/status-template.md").read_bytes())

    def test_skill_search(self):
        result = self.cli("install-skills.py", "--find", "workflow AI")
        self.assertIn("fde-ai/ai-workflow-design", result)
        self.assertIn("No matches", self.cli("install-skills.py", "--find", "zzzzzz", expected=1))


# Independent, minimal implementations to check that the practice criteria are achievable.
SOLUTIONS = {
    "billing-refunds": """
original = refund
def refund(payment, amount):
    if payment['currency'] != 'USD':
        raise ValueError('unsupported')
    return original(payment, amount)
""",
    "ai-support-assistant": """
def answer(segment, item):
    matches = [(f'{days} days', version) for group, version, active, days in POLICIES
               if group == segment and active and item == 'standard']
    return matches[0] if len(matches) == 1 else ('review', None)
""",
    "enterprise-integration": """
def sync(events, sink):
    for event in events:
        if event not in sink:
            if any(row[:2] == event[:2] for row in sink):
                raise ValueError('conflict')
            sink.append(event)
""",
}
