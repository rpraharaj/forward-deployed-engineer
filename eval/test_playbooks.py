"""Run the documented read-only shell examples in isolated projects."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
CORE = ROOT / "fde-core/skills"


class PlaybookTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.parent = Path(temp.name).resolve()
        self.repo = self.parent / "order service"
        self.repo.mkdir()

    def example(self, document, **env):
        code = (CORE / document).read_text().split("```bash\n")[1].split("```")[0]
        outputs = []
        for shell in ("bash", "zsh"):
            if shutil.which(shell):
                with self.subTest(shell=shell):
                    result = subprocess.run(
                        [shell, "-c", code], cwd=self.repo, timeout=10, text=True,
                        env={"PATH": os.environ["PATH"], "HOME": str(self.parent), **env},
                        capture_output=True,
                    )
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(result.stderr, "")
                    outputs.append(result.stdout)
        self.assertTrue(outputs)
        return outputs

    def discover(self, **env):
        return self.example("fde-orient/SKILL.md", **env)

    def test_new_engagement(self):
        for output in self.discover():
            self.assertIn("No workspace", output)

    def test_unrelated_engagement_is_invisible(self):
        (self.parent / "another-fde").mkdir()
        for output in self.discover():
            self.assertNotIn("another", output)
            self.assertIn("No workspace", output)

    def test_exact_sibling_and_ambiguous_locations(self):
        sibling = self.parent / "order service-fde"
        sibling.mkdir()
        for output in self.discover():
            self.assertIn(str(sibling), output)
        (self.repo / ".fde").mkdir()
        for output in self.discover():
            self.assertIn("Ambiguous", output)
        for output in self.discover(FDE_WORKSPACE=str(sibling)):
            self.assertIn(str(sibling), output)
            self.assertNotIn("Ambiguous", output)

    def test_unavailable_override_never_falls_back(self):
        (self.repo / ".fde").mkdir()
        for output in self.discover(FDE_WORKSPACE="missing"):
            self.assertIn("unavailable", output)
            self.assertNotIn(".fde", output)

    def test_recursive_manifest_survey(self):
        manifests = ["requirements-dev.txt", "setup.py", "build.sbt", "Gemfile",
                     "package.json", "billing.csproj", "build.gradle.kts", "MODULE.bazel"]
        for name in manifests:
            path = self.repo / "nested/with spaces/module" / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.touch()
        for folder in ("vendor", ".venv", "node_modules", "target", ".git"):
            (self.repo / folder).mkdir()
            (self.repo / folder / "package.json").touch()
        (self.repo / "pom.xml").touch()
        for output in self.example("_shared/stack-detection.md"):
            self.assertEqual(set(output.splitlines()), {"./pom.xml"} |
                             {f"./nested/with spaces/module/{name}" for name in manifests})

    def test_no_manifest_is_valid(self):
        for output in self.example("_shared/stack-detection.md"):
            self.assertEqual(output, "")
