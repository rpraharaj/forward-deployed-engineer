"""Portfolio-wide quality guardrails across all FDE skills (no model calls)."""
import importlib.util
from pathlib import Path
import re
import unittest

import yaml

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("fde_okf", ROOT / "scripts/fde-okf.py")
fde_okf = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(fde_okf)

APPEND_ONLY_SKILLS = {"nfr-validation", "security-compliance-check"}
PERSONAL_NAME_RE = re.compile(r"\b(J\. Okafor|A\. Reyes|T\. Nakamura|M\. Chen|R\. Silva|S\. Mehta)\b")
UNPRUNED_GREP_RE = re.compile(r"(?<!git )grep\s+-[a-zA-Z]*r[^\n]*\s\.\s*(\||$)")
GNU_SPACE_GREP_RE = re.compile(r"grep\s+-[a-zA-Z]*E[^\n]*\\s")


class SkillQualityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.skills = sorted(ROOT.glob("fde-*/skills/*/SKILL.md"))

    def test_skill_length_frontmatter_and_description_budget(self):
        self.assertEqual(len(self.skills), 75)
        for skill in self.skills:
            with self.subTest(skill=skill.relative_to(ROOT).as_posix()):
                text = skill.read_text(encoding="utf-8")
                lines = text.splitlines()
                self.assertLessEqual(len(lines), 250, f"{skill} exceeds 250 lines ({len(lines)})")
                parts = text.split("---\n", 2)
                self.assertGreaterEqual(len(parts), 3)
                meta = yaml.safe_load(parts[1])
                self.assertEqual(meta["name"], skill.parent.name)
                desc = meta["description"]
                self.assertGreaterEqual(len(desc), 250, f"Description too short ({len(desc)} chars)")
                self.assertLessEqual(len(desc), 520, f"Description too long ({len(desc)} chars)")

    def test_every_skill_has_stop_condition_and_privacy_hygiene(self):
        for skill in self.skills:
            with self.subTest(skill=skill.relative_to(ROOT).as_posix()):
                text = skill.read_text(encoding="utf-8")
                self.assertRegex(
                    text,
                    re.compile(r"(?i)(\*\*stop\*\*|stopping condition|stop when|stop once|stop after)"),
                    f"{skill} is missing an explicit stop condition",
                )
                self.assertIsNone(
                    PERSONAL_NAME_RE.search(text),
                    f"{skill} contains an unlabelled personal name",
                )

    def test_no_shell_antipatterns_in_skills_or_references(self):
        targets = list(self.skills) + sorted(ROOT.glob("fde-*/skills/*/references/*.md"))
        for path in targets:
            with self.subTest(file=path.relative_to(ROOT).as_posix()):
                for idx, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                    self.assertIsNone(UNPRUNED_GREP_RE.search(line), f"{path}:{idx}: unpruned grep -r .")
                    self.assertIsNone(GNU_SPACE_GREP_RE.search(line), f"{path}:{idx}: GNU \\s in grep -E")

    def test_optional_packs_have_zero_shared_dependencies(self):
        for skill in self.skills:
            pack = skill.parents[2].name
            if pack == "fde-core":
                continue
            with self.subTest(skill=f"{pack}/{skill.parent.name}"):
                self.assertNotIn("_shared", skill.read_text(encoding="utf-8"))

    def test_okf_v03_output_templates_parse_cleanly(self):
        for skill in self.skills:
            if skill.parent.name in APPEND_ONLY_SKILLS:
                continue
            with self.subTest(skill=skill.parent.name):
                text = skill.read_text(encoding="utf-8")
                match = re.search(r"````?markdown\n(---\n.*?---\n.*?)````?", text, re.S)
                self.assertIsNotNone(match, f"{skill} missing OKF markdown output template")
                meta, _, errors = fde_okf.parse_frontmatter(match.group(1))
                self.assertEqual(errors, [], f"{skill} OKF frontmatter parse errors: {errors}")
                self.assertIsInstance(meta, dict)
                self.assertTrue(meta.get("type"), f"{skill} OKF template missing 'type'")
                self.assertTrue(meta.get("x-fde-engagement"), f"{skill} OKF template missing 'x-fde-engagement'")


if __name__ == "__main__":
    unittest.main()
