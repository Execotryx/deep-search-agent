import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from deep_search.contracts import METHODS, REF, Policy, Problem
from deep_search.routing import load_method

from scripts.package import ARCHIVE, PLUGIN, build, members
from tests import CLI, ROOT, SKILLS
from tests.support import case, source


class Distribution(unittest.TestCase):
    def test_contract_parity(self):
        spec = ROOT / "openspec/changes/add-deep-search-agent"
        for folder in ("contracts", "examples"):
            target = REF / folder
            for file in (spec / folder).glob("*.json"):
                self.assertEqual(file.read_bytes(), (target / file.name).read_bytes())

    def test_package(self):
        expected = {p.relative_to(PLUGIN).as_posix(): p.read_bytes() for p in members()}
        self.assertEqual(len([s for s in expected if s.endswith("SKILL.md")]), 6)
        for name in ("entry", *METHODS):
            self.assertTrue(load_method(name))
        with tempfile.TemporaryDirectory() as work:
            fresh = Path(work) / "fresh.zip"
            build(fresh)
            for artifact in (fresh, ARCHIVE):
                with ZipFile(artifact) as archive:
                    self.assertEqual(
                        {name: archive.read(name) for name in archive.namelist()}, expected
                    )
        for text in expected.values():
            self.assertNotRegex(text.lower(), rb"research[-_ ]investigator|cognitive[-_ ]research")
        for path in SKILLS.rglob("*.md"):
            for link in re.findall(r"\]\(([^)]+)\)", path.read_text()):
                self.assertTrue((path.parent / link).is_file(), link)

    def test_safe_diagnostic(self):
        p = subprocess.run(
            [
                sys.executable,
                "-B",
                CLI,
                "run",
                "--question",
                "Private",
                "--corpus",
                "nothing",
                "--private=Private",
            ],
            capture_output=True,
        )
        self.assertEqual(p.returncode, 2)
        self.assertNotIn(b"Private", p.stderr + p.stdout)
        self.assertEqual(json.loads(p.stderr)["reason"], "invalid_arguments")
        with self.assertRaises(Problem):
            Policy("web:public")

    def test_versioned_disagreement(self):
        p = case(
            "Runtime v1?",
            [
                source("a", role="primary"),
                source("b", role="primary", content="runtime 8 s", value="8 s"),
            ],
        )
        self.assertEqual(p["stop"], "unresolved_conflict")

    def test_unjustified_cause(self):
        p = case("Did caching alone reduce runtime?", [source("a", role="primary")])
        self.assertEqual(p["status"], "partial")
