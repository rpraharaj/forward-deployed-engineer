"""Release, documentation and historical evidence checks. No network or judge."""
import hashlib
import json
from pathlib import Path
import re
import unittest
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]


def read_json(relative):
    return json.loads((ROOT / relative).read_text(encoding="utf-8"))


def heading_ids(file):
    content = file.read_text(encoding="utf-8")
    headings = re.findall(r"^#+ (.+)$", content, re.MULTILINE)
    return {re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-") for h in headings} | set(
        re.findall(r'<a id="([^"]+)"', content)
    )


class RepositoryTests(unittest.TestCase):
    def test_marketplace_matches_packs_and_release_version(self):
        market = read_json(".claude-plugin/marketplace.json")
        self.assertEqual(market["name"], "fde-skills")
        names = [item["name"] for item in market["plugins"]]
        self.assertCountEqual(names, [p.name for p in ROOT.glob("fde-*") if p.is_dir()])
        for item in market["plugins"]:
            with self.subTest(pack=item["name"]):
                self.assertEqual(item["source"], "./" + item["name"])
                pack = ROOT / item["source"]
                plugin = read_json(pack / ".claude-plugin/plugin.json")
                self.assertEqual(plugin["name"], item["name"])
                self.assertEqual(plugin["version"], "0.3.0")
                self.assertTrue(plugin["description"].strip())
                self.assertTrue(list(pack.glob("skills/*/SKILL.md")))

    def test_documentation_links_and_sections(self):
        files = list(ROOT.glob("*.md"))
        for directory in ("docs", "guides", "templates", "examples", "playbooks"):
            files.extend((ROOT / directory).rglob("*.md"))
        for file in files:
            for link in re.findall(r"\]\(([^ )]+)\)", file.read_text(encoding="utf-8")):
                if re.match(r"[a-z]+:", link):
                    continue
                with self.subTest(document=file.name, link=link):
                    relative, _, anchor = unquote(link).partition("#")
                    target = (file.parent / relative).resolve() if relative else file
                    self.assertTrue(target.is_relative_to(ROOT) and target.exists(), target)
                    if anchor:
                        self.assertIn(anchor, heading_ids(target))

    def test_wave6_paired_evidence(self):
        evidence = read_json("eval/wave6-results.json")
        source = ROOT / evidence["scenario_source"]
        self.assertEqual(hashlib.sha256(source.read_bytes()).hexdigest(), evidence["scenario_sha256"])
        cases = read_json(source)["scenarios"]
        trials = evidence["trials"]
        self.assertEqual(len({case["skill"] for case in cases}), 15)
        self.assertCountEqual([(case["id"], case["skill"]) for case in cases],
                              [(trial["id"], trial["skill"]) for trial in trials])
        for trial in trials:
            with self.subTest(trial=trial["id"]):
                report = ROOT / trial["report"]
                self.assertEqual(hashlib.sha256(report.read_bytes()).hexdigest(), trial["report_sha256"])

    def test_saved_trial_artifacts(self):
        procedures = read_json("eval/procedure-results.json")
        codex = read_json("eval/codex-smoke-results.json")
        files = [(row["artifact"], row["artifact_sha256"]) for row in procedures["trials"]]
        files.extend((item["path"], item["sha256"]) for row in codex["trials"]
                     for item in row["artifacts"])
        self.assertEqual(len(set(path for path, _ in files)), 24)
        files.append((procedures["scenario_source"], procedures["scenario_source_sha256_final"]))
        for name, expected in files:
            with self.subTest(artifact=name):
                self.assertEqual(hashlib.sha256((ROOT / name).read_bytes()).hexdigest(), expected)
