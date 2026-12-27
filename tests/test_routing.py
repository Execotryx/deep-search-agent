import shutil
import tempfile
import tomllib
import unittest
from pathlib import Path

from deep_search.contracts import Problem
from deep_search.engine import run
from deep_search.routing import Card, Progress, priority

from tests import ROOT, SKILLS
from tests.support import case, fixture, measures, source


class RoutingTests(unittest.TestCase):
    def test_isolation(self):
        with tempfile.TemporaryDirectory() as work:
            skills = Path(work) / "bundle"
            shutil.copytree(SKILLS, skills)
            real = skills / "deep-search-replication"
            fake = Path(work) / "deep-search-replication"
            real.rename(fake)
            for _ in range(2):
                p = case("Independent replication?", measures(), skill_root=skills)
                self.assertNotIn(real.name, p["methods"])
                self.assertIn(real.name, str(p["gaps"]))
                self.assertEqual(p["status"], "partial")
                self.assertNotIn("Independent observations", p["answer"])
                if not real.exists():
                    real.symlink_to(fake, target_is_directory=True)
            (skills / "deep-search/SKILL.md").unlink()
            with self.assertRaisesRegex(Problem, "entry_unavailable"):
                case("runtime?", [], skill_root=skills)
        data = tomllib.loads((ROOT / ".codex/agents/deep_search.toml").read_text())
        self.assertEqual(data["name"], "deep_search")
        self.assertIn(".agents/skills/deep-search/SKILL.md", data["developer_instructions"])

    def test_timing(self):
        for question, expected in [
            (fixture("request")["question"], "partial"),
            (fixture("complete")["question"], "complete"),
        ]:
            p = run(
                {**fixture("request"), "question": question}, fixture("timing-corpus"), ":memory:"
            )
            self.assertEqual(p["status"], expected)
            self.assertEqual(p["spent"], dict(queries=0, opens=2))
            self.assertEqual(p["claims"][0]["dependence"], "shared")
            self.assertEqual(p["claims"][0]["lineage"][1]["path"], ["S2", "S1"])

    def test_prioritize_remaining_primary(self):
        opened = {"a": {"target": "b"}, "b": {"target": "c"}}
        cards = {k: Card(k, "", "primary" if k == "r" else "summary", "v1") for k in "abcr"}
        self.assertEqual(priority(cards, list(cards), opened, None, ["origin"], True), ["r", "c"])
        self.assertEqual(priority(cards, list(cards), opened, None, ["origin"], False), ["c", "r"])

    def test_shared_intermediary(self):
        rows = [source(x, cites="fixture:test/middle", role="summary") for x in ("a", "b")]
        rows.extend([source("middle", cites="fixture:test/run"), source("run", origin="E1")])
        p = case("Independent replication?", rows)
        self.assertEqual(p["claims"][-1]["dependence"], "shared")
        self.assertEqual([len(x["path"]) for x in p["claims"][-1]["lineage"]].count(3), 2)

    def test_cycle(self):
        rows = [source("a", cites="fixture:test/b"), source("b", cites="fixture:test/a")]
        p = case("Independent replication?", rows)
        self.assertEqual(p["spent"]["opens"], 2)
        self.assertEqual(p["claims"][-1]["dependence"], "unknown")
        self.assertEqual(p["status"], "partial")

    def test_versions(self):
        rows = [
            source("a", version="v1", content="runtime 8 s", value="8 s"),
            source("a", version="v2"),
        ]
        p = case("runtime v2?", rows)
        self.assertEqual(p["status"], "complete")
        self.assertNotIn("8 s", p["answer"])
        self.assertEqual(case("runtime v3?", rows)["status"], "partial")
        p = case("latest runtime?", rows)
        self.assertEqual(p["stop"], "limited")
        self.assertIn("v1", p["answer"])

    def test_direct_and_limits(self):
        rows = [source("first", role="primary"), source("second")]
        p = case("runtime v1?", rows, queries=0)
        self.assertEqual(p["spent"], dict(queries=0, opens=1))
        self.assertEqual(p["stop"], "sufficient")
        self.assertEqual(case("runtime?", rows, queries=0, opens=0)["stop"], "budget")
        self.assertEqual(
            case("runtime?", [source("b", access="blocked")], opens=1)["stop"], "inaccessible"
        )

    def test_correction(self):
        rows = [
            source("old", origin="E1", content="runtime 8 s", value="8 s"),
            source("new", origin="E2", role="correction", supersedes="fixture:test/old"),
        ]
        p = case("corrected runtime?", rows, queries=1)
        self.assertEqual(p["spent"]["queries"], 1)
        self.assertIn("deep-search-challenge", p["methods"])
        self.assertEqual(p["status"], "complete")
        self.assertEqual(len(p["observations"]), 2)
        self.assertIn("8 s", p["answer"])
        self.assertIn("4 s", p["answer"])
        self.assertIn("correct", p["answer"].lower())
        rows[-1]["conditions"] = "different workload"
        p = case("corrected runtime?", rows)
        self.assertEqual(p["status"], "partial")

    def test_conflict(self):
        p = case(
            "disputed runtime?",
            [
                source("a", origin="E1"),
                source("b", origin="E2", content="runtime 8 s", value="8 s"),
            ],
        )
        self.assertEqual(p["stop"], "unresolved_conflict")
        self.assertEqual(p["claims"][0]["contrary"], ["O2"])
        self.assertIn("8 s", p["answer"])
        self.assertIn("4 s", p["answer"])

    def test_coverage(self):
        rows = [source("x", content="Approved programs A, B", members=["A", "B"])]
        self.assertEqual(case("List all approved programs", rows)["stop"], "limited")
        rows.append(
            source(
                "ref",
                role="registry",
                content="Approved programs A, B",
                universe=["A", "B"],
                criteria="approved programs",
            )
        )
        self.assertEqual(case("List all approved programs", rows)["status"], "complete")
        rows[-1].pop("criteria")
        self.assertEqual(case("List all approved programs", rows)["status"], "partial")
        rows[-1].update(criteria="approved programs", universe=["A", "B", "C"])
        self.assertIn("C", case("List all approved programs", rows)["gaps"][0])

    def test_progress(self):
        progress = Progress()
        self.assertFalse(progress.observe("C1", "method", False))
        self.assertFalse(progress.observe("C1", "method", False))
        self.assertFalse(progress.observe("C2", "method", False))
        self.assertFalse(progress.observe("C2", "outcome", True))
        self.assertTrue(progress.observe("C1", "outcome", False))
        self.assertFalse(progress.observe("C2", "outcome", False))

    def test_no_progress(self):
        rows = [
            source("a", origin="E1", role="primary"),
            source("b", role="summary", cites="fixture:test/a"),
            source("c", cites="fixture:test/a"),
            source("d", role="summary", cites="fixture:test/a"),
        ]
        p = case("Independent replication?", rows)
        self.assertEqual(p["status"], "partial")
        self.assertEqual(p["stop"], "no_progress")
        self.assertEqual(p["spent"]["opens"], 3)

    def test_bad_lineage(self):
        rows = measures()
        rows[-1]["origin"] = "E1"
        p = case("Independent replication?", rows)
        self.assertEqual(p["status"], "partial")
        self.assertNotIn("Independent observations", p["answer"])
