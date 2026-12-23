"""Exercise the portable installer through its public command line."""
from pathlib import Path
import json
import re
import shutil
import os
import subprocess
import sys
import tempfile
import unittest

import yaml


ROOT = Path(__file__).resolve().parents[1]
INSTALLER = ROOT / "scripts/install-skills.py"


class InstallSkillsTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.script = INSTALLER
        self.dest = Path(self.temp.name) / "project/.agents/skills"

    def install(self, *args):
        return subprocess.run(
            [sys.executable, str(self.script), "--dest", str(self.dest), *args],
            capture_output=True, text=True, timeout=30,
            env={**os.environ, "HOME": self.temp.name},
        )

    def test_core_and_ai_include_complete_resources(self):
        result = self.install("--packs", "fde-core", "fde-ai")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(len(list(self.dest.glob("*/SKILL.md"))), 45)
        self.assertTrue((self.dest / "_shared/agent-context.md").is_file())
        self.assertTrue((self.dest / "_shared/okf-conventions.md").is_file())
        self.assertTrue((self.dest / "repo-recon/references/entry-points-by-stack.md").is_file())
        self.assertEqual(
            (self.dest / "repo-recon/SKILL.md").read_bytes(),
            (ROOT / "fde-core/skills/repo-recon/SKILL.md").read_bytes(),
        )

    def test_all_eight_packs_install_seventy_five_skills(self):
        result = self.install("--packs", "fde-core", "fde-ai", "fde-product", "fde-data",
                              "fde-migration", "fde-operate", "fde-platform", "fde-engage")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(len(list(self.dest.glob("*/SKILL.md"))), 75)
        self.assertTrue((self.dest / "db-change-management/references/engine-notes.md").is_file())
        self.assertTrue((self.dest / "data-archaeology/references/data-shape.md").is_file())
        self.assertTrue((self.dest / "deploy-runbook/references/patterns-by-topology.md").is_file())
        # A complete copy must keep references usable from their installed paths.
        for skill in self.dest.glob("*/SKILL.md"):
            for ref in re.findall(r"(?:\.\./[A-Za-z0-9_-]+/(?:references/)?|references/)[A-Za-z0-9_./-]+\.md",
                                  skill.read_text()):
                self.assertTrue((skill.parent / ref).is_file(), f"{skill.parent.name}: {ref}")

    def test_wave6_adds_optional_packs_without_changing_default_core(self):
        self.assertEqual(self.install().returncode, 0)
        cases = json.loads((ROOT / "eval/wave6-scenarios.json").read_text())["scenarios"]
        for case in cases:
            self.assertFalse((self.dest / case["skill"]).exists())
        result = self.install("--packs", "fde-engage", "fde-product", "fde-ai", "fde-data")
        self.assertEqual(result.returncode, 0, result.stderr)
        for case in cases:
            with self.subTest(skill=case["skill"]):
                relative = Path(case["skill"]) / "SKILL.md"
                source = ROOT / case["pack"] / "skills" / relative
                self.assertEqual((self.dest / relative).read_bytes(), source.read_bytes())

    def test_adding_optional_pack_keeps_existing_core(self):
        self.assertEqual(self.install().returncode, 0)
        before = (self.dest / "repo-recon/SKILL.md").read_bytes()
        result = self.install("--packs", "fde-core", "fde-ai")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((self.dest / "repo-recon/SKILL.md").read_bytes(), before)
        self.assertTrue((self.dest / "ai-evaluation/SKILL.md").is_file())

    def test_identical_repeat_preserves_unrelated_skills(self):
        self.assertEqual(self.install().returncode, 0)
        unrelated = self.dest / "team-skill/SKILL.md"
        unrelated.parent.mkdir()
        unrelated.write_text("Team-owned instructions\n")
        self.assertEqual(self.install().returncode, 0)
        self.assertEqual(unrelated.read_text(), "Team-owned instructions\n")

    def test_conflict_stops_before_installing_anything(self):
        existing = self.dest / "repo-recon/SKILL.md"
        existing.parent.mkdir(parents=True)
        existing.write_text("Do not replace team instructions\n")
        result = self.install()
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("repo-recon", result.stderr)
        self.assertFalse((self.dest / "fde-orient").exists())
        self.assertEqual(existing.read_text(), "Do not replace team instructions\n")

    def test_symlink_conflict_is_not_followed(self):
        outside = Path(self.temp.name) / "team-owned"
        outside.mkdir()
        marker = outside / "marker"
        marker.write_text("preserve\n")
        self.dest.mkdir(parents=True)
        (self.dest / "_shared").symlink_to(outside, target_is_directory=True)
        result = self.install()
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("symlink", result.stderr)
        self.assertEqual(list(outside.iterdir()), [marker])

    def test_invalid_pack_does_not_create_destination(self):
        result = self.install("--packs", "../unknown")
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(self.dest.exists())

    def test_list_and_preview_never_create_destination(self):
        result = self.install("--list")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("starter", result.stdout)
        self.assertIn("core-delivery", result.stdout)
        self.assertIn("data-archaeology", result.stdout)
        result = self.install("--dry-run", "--profile", "starter")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("repo-recon", result.stdout)
        self.assertNotEqual(self.install("--check").returncode, 0)
        self.assertFalse(self.dest.exists())

    def test_profiles(self):
        for profile, count in (("starter", 8), ("core-discovery", 11), ("core-delivery", 31),
                               ("core", 35), ("ai-delivery", 45), ("enterprise", 56), ("full", 75)):
            with self.subTest(profile=profile):
                self.dest = Path(self.temp.name) / profile
                result = self.install("--profile", profile)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(len(list(self.dest.glob("*/SKILL.md"))), count)
                self.assertEqual(self.install("--profile", profile, "--check").returncode, 0)

    def test_each_standalone_pack_has_its_required_references(self):
        for pack in ROOT.glob("fde-*"):
            self.dest = Path(self.temp.name) / pack.name
            result = self.install("--packs", pack.name)
            self.assertEqual(result.returncode, 0, result.stderr)
            for skill in self.dest.glob("*/SKILL.md"):
                content = skill.read_text()
                if pack.name != "fde-core":
                    self.assertNotIn("_shared", content, f"{pack.name}/{skill.parent.name} must stay standalone")
                for ref in re.findall(r"`((?:\.\./|references/)[^`]+\.md)`", content):
                    self.assertTrue((skill.parent / ref).is_file(), ref)
        self.assertTrue((Path(self.temp.name) / "fde-data/data-archaeology/references/data-shape.md").exists())

    def test_collision_warning_and_namespaced_references(self):
        user = Path(self.temp.name) / ".agents/skills/incident-triage/SKILL.md"
        user.parent.mkdir(parents=True)
        user.write_text("personal")
        self.assertIn("incident-triage", self.install("--dry-run").stderr)
        self.assertFalse(self.dest.exists())
        team = self.dest / "team/SKILL.md"
        team.parent.mkdir(parents=True)
        team.write_text("team")
        self.assertEqual(self.install("--namespace", "--profile", "starter").returncode, 0)
        self.assertEqual(len(list(self.dest.glob("fde-*/SKILL.md"))), 8)
        result = self.install("--namespace", "--profile", "full")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("collision", result.stderr.lower())
        self.assertIn("name: fde-incident-triage", (self.dest / "fde-incident-triage/SKILL.md").read_text())
        self.assertIn("`fde-incident-triage`", (self.dest / "fde-orient/SKILL.md").read_text())
        self.assertIn("../fde-trace-the-flow/references/", (self.dest / "fde-blast-radius/SKILL.md").read_text())
        self.assertEqual(len(list(self.dest.glob("fde-*/SKILL.md"))), 75)
        for skill in self.dest.glob("fde-*/SKILL.md"):
            with self.subTest(installed=skill.parent.name):
                metadata = yaml.safe_load(skill.read_text().split("---\n", 2)[1])
                self.assertEqual(metadata["name"], skill.parent.name)
        orientation = (self.dest / "fde-orient/SKILL.md").read_text()
        self.assertIn("`fde-rapid-prototype`", orientation)
        self.assertIn("`fde-ai-workflow-design`", orientation)
        self.assertTrue((self.dest / "fde-trace-the-flow/references/following-indirection.md").is_file())
        edited = self.dest / "fde-repo-recon/SKILL.md"
        edited.write_text("local edits")
        self.assertEqual(self.install("--namespace", "--profile", "full", "--update").returncode, 1)
        self.assertEqual(edited.read_text(), "local edits")
        self.assertEqual(team.read_text(), "team")
        self.assertEqual(user.read_text(), "personal")

    def test_update_only_unchanged_installer_owned_folders(self):
        source = Path(self.temp.name) / "library"
        for folder in ["scripts", "fde-core", "fde-ai"]:
            shutil.copytree(ROOT / folder, source / folder)
        self.script = source / "scripts/install-skills.py"
        self.assertEqual(self.install().returncode, 0)
        manifest = self.dest / ".fde-install.json"
        self.assertEqual(json.loads(manifest.read_text())["schema"], 1)
        relative = "repo-recon/SKILL.md"
        upstream = source / "fde-core/skills" / relative
        installed = self.dest / relative
        before = installed.read_bytes()
        upstream.write_bytes(before + b"new guidance\n")
        self.assertEqual(self.install("--check").returncode, 1)
        self.assertEqual(self.install().returncode, 1)
        self.assertEqual(installed.read_bytes(), before)
        self.assertEqual(self.install("--update", "--dry-run").returncode, 0)
        self.assertEqual(installed.read_bytes(), before)
        result = self.install("--update")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(installed.read_bytes(), upstream.read_bytes())
        installed.write_text("team edit")
        result = self.install("--update", "--packs", "fde-core", "fde-ai")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(installed.read_text(), "team edit")
        self.assertFalse((self.dest / "ai-evaluation").exists())

    def test_manifest_failure_restores_prior_install(self):
        # Inject a publication error at the filesystem boundary, after staging.
        self.assertEqual(self.install("--profile", "starter").returncode, 0)
        manifest = self.dest / ".fde-install.json"
        before = manifest.read_bytes()
        probe = """
import runpy, sys
from pathlib import Path
from unittest.mock import patch
sys.argv = sys.argv[1:]
with patch.object(Path, "replace", side_effect=OSError("manifest unavailable")):
    runpy.run_path(sys.argv[0], run_name="__main__")
"""
        result = subprocess.run(
            [sys.executable, "-c", probe, str(self.script), "--dest", str(self.dest)],
            capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn("manifest unavailable", result.stderr)
        self.assertEqual(manifest.read_bytes(), before)
        self.assertEqual(len(list(self.dest.glob("*/SKILL.md"))), 8)
        self.assertEqual(self.install("--profile", "starter", "--check").returncode, 0)
        self.assertEqual(self.install().returncode, 0)

    def test_concurrent_installer_is_blocked(self):
        lock = self.dest / ".fde-install.lock"
        lock.mkdir(parents=True)
        result = self.install()
        self.assertEqual(result.returncode, 1)
        self.assertTrue(lock.is_dir())
        self.assertFalse((self.dest / "_shared").exists())

    def test_unmanaged_folders_are_never_replaced(self):
        file = self.dest / "fde-orient/SKILL.md"
        file.parent.mkdir(parents=True)
        file.write_text("local")
        self.assertEqual(self.install("--update").returncode, 1)
        self.assertEqual(file.read_text(), "local")
        self.assertFalse((self.dest / ".fde-install.json").exists())


if __name__ == "__main__":
    unittest.main()
