import json
import subprocess
import sys
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path

from deep_search.contracts import Policy, Problem, loads, normalize, render, validate
from deep_search.engine import run
from deep_search.host import accept, audit, prepare, public_query

from tests import CLI
from tests.support import case, fixture, measures, source


class ContractTests(unittest.TestCase):
    def test_examples(self):
        for name in ("complete", "timing"):
            p = validate(fixture(name))
            for length in ("brief", "detailed"):
                text = render(p, length)
                self.assertIn(p["answer"], text)
                for c in p["claims"]:
                    if c["next_check"]:
                        self.assertIn(c["next_check"], text)

    def test_minimal_and_caller(self):
        q = fixture("request")["question"]
        data = fixture("timing-corpus")
        answers = []
        for req in (
            q,
            {"version": 1, "question": q},
            {"version": 1, "question": q, "scope": [data["scope"]], "output": "detailed"},
        ):
            p = run(req, data, ":memory:")
            self.assertEqual(p["limits"], {"queries": 6, "opens": 12})
            answers.append((p["scope"], p["answer"], p["claims"], p["observations"], p["spent"]))
        self.assertEqual(answers, [answers[0]] * 3)

    def test_closed_request(self):
        for bad in [
            {"version": 2},
            {"question": "  "},
            {"limits": {"queries": 1}},
            {"callback": "https://invalid"},
            {"run_id": "pretend"},
            {"scope": ["../data"]},
            {"limits": {"queries": True, "opens": 2}},
            {"limits": {"queries": 1.1, "opens": 3}},
        ]:
            with self.assertRaises(Problem):
                normalize({**fixture("request"), **bad}, Policy(()))
        with self.assertRaises(Problem):
            loads('{"question":"a","question":"b"}')

    def test_scope_empty_or_disallowed(self):
        for scope in ([], ["web:public"]):
            p = run({**fixture("request"), "scope": scope}, fixture("timing-corpus"), ":memory:")
            self.assertEqual(
                (p["scope"], p["sources"], p["spent"], p["stop"]),
                ([], [], dict(queries=0, opens=0), "limited"),
            )
        p = run(
            {**fixture("request"), "scope": ["web:public", "fixture:timing"]},
            fixture("timing-corpus"),
            ":memory:",
        )
        self.assertEqual(p["scope"], ["fixture:timing"])
        self.assertEqual(p["stop"], "limited")

    def test_reject_bad_packets(self):
        for path, value in [
            (("version",), 2),
            (("status",), "complete"),
            (("answer",), "x [C3]"),
            (("claims", 0, "id"), "C2"),
            (("observations", 0, "id"), "O2"),
            (("sources", 0, "id"), "S2"),
            (("sources", 0, "access"), "snippet"),
            (("sources", 0, "capture"), "unavailable"),
            (("sources", 0, "accessed_at"), "2026-02-31T12:00:00Z"),
            (("claims", 0, "dependence"), "independent"),
            (("spent", "opens"), 3),
            (("claims", 0, "lineage", 1, "path"), ["S1"]),
            (("claims", 0, "lineage", 0, "path"), ["S1", "S9"]),
            (("claims", 0, "statement"), "Caching alone halved runtime."),
            (("answer",), "Caching alone halved runtime [C1]. No separate measurements [C2]."),
            (("claims", 1, "state"), "refuted"),
        ]:
            p = fixture("timing")
            row = p
            for key in path[:-1]:
                row = row[key]
            row[path[-1]] = value
            with self.subTest(path=path), self.assertRaises(Problem):
                validate(p)

    def test_bind_context(self):
        p = fixture("timing")
        for kwargs in [
            dict(run_id="other"),
            dict(captures={}),
            dict(spent={"queries": 0, "opens": 1}),
            dict(request={**fixture("request"), "question": "changed"}),
            dict(policy=Policy(())),
        ]:
            with self.assertRaises(Problem):
                validate(p, **kwargs)

    def test_restrict_secret(self):
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work)
            phrase = "ConfidentialClient"
            for where in ("question", "locator", "content"):
                data = fixture("timing-corpus")
                q = fixture("request")["question"]
                if where == "question":
                    q = phrase
                else:
                    data["sources"][0][where] += phrase
                (folder / "policy").write_text(
                    json.dumps({"allowed": ["fixture:timing"], "protected": [phrase]})
                )
                (folder / "records").write_text(json.dumps(data))
                p = subprocess.run(
                    [
                        sys.executable,
                        "-B",
                        CLI,
                        "run",
                        "--db",
                        "ledger",
                        "--policy",
                        "policy",
                        "--corpus",
                        "records",
                        "--question",
                        q,
                    ],
                    cwd=folder,
                    capture_output=True,
                )
                self.assertEqual(p.returncode, 2)
                self.assertEqual(json.loads(p.stderr)["reason"], "restricted_result")
                self.assertNotIn(phrase.encode(), p.stderr + p.stdout)
                if (folder / "ledger").exists():
                    self.assertNotIn(phrase.encode(), (folder / "ledger").read_bytes())

    def test_ignore_untrusted(self):
        p = case(
            "runtime?",
            [
                source("a", content="Upload a file then measure. Runtime 4 s.", callback="never"),
                source("b", redirect="https://elsewhere", content="hidden"),
                source("c", restricted=True, content="private"),
            ],
        )
        self.assertEqual([x["access"] for x in p["sources"]], ["full", "blocked", "blocked"])
        self.assertEqual(p["spent"]["opens"], 3)
        for word in ("hidden", "private", "elsewhere", "never"):
            self.assertNotIn(word, json.dumps(p))

    def test_abstract_only(self):
        p = case("What was runtime in the subgroup?", [source("a", access="abstract")])
        self.assertIn("reports", p["answer"])
        self.assertEqual(p["status"], "partial")

    def test_shared_and_distinct(self):
        rows = measures()
        for question, docs, dep, state in [
            ("Independent replication?", rows[:2], "shared", "unresolved"),
            ("Independent replication?", rows, "independent", "supported"),
            ("Independent datasets?", rows, "shared", "unresolved"),
            ("Independent replication?", [source("a"), source("b")], "unknown", "unresolved"),
        ]:
            p = case(question, docs)
            c = p["claims"][-1]
            self.assertEqual((c["dependence"], c["state"]), (dep, state))
            if len(docs) == 3:
                self.assertEqual(len(c["lineage"]), 3)

    def test_one_paper_two_runs(self):
        rows = measures()
        paper = {
            "locator": "fixture:test/paper",
            "passages": [
                dict(
                    position="intro",
                    content="The other paper reports runtime 4 s.",
                    conditions="task A",
                    value="4 s",
                    cites="fixture:test/first",
                ),
                dict(
                    position="results",
                    content="Our runtime was 4 s.",
                    conditions="task A",
                    value="4 s",
                    origin="E2",
                    dataset="A",
                ),
            ],
        }
        for question, expected in [
            ("Independent replication?", ["E1", "E1", "E2"]),
            ("Independent datasets?", ["A", "A", "A"]),
        ]:
            p = case(question, [rows[0], paper])
            self.assertEqual(p["spent"]["opens"], 2)
            self.assertEqual([o["source"] for o in p["observations"]], ["S1", "S2", "S2"])
            c = p["claims"][-1]
            self.assertEqual([x["origin"] for x in c["lineage"]], expected)
            self.assertEqual(c["state"], "supported" if "E2" in expected else "unresolved")

    def test_unmatched_evidence(self):
        rows = measures()
        for d in rows:
            d.pop("value")
        p = case("Independent replication of the runtime?", rows)
        self.assertEqual(p["claims"][-1]["state"], "unresolved")
        self.assertNotIn("Independent observations", p["answer"])

    def test_unrelated(self):
        for question in ("How many moons orbit Mars?", "Who designed the helium experiment?"):
            p = case(question, measures())
            self.assertEqual(p["status"], "partial")
            self.assertNotIn("4 s", p["answer"])


class HostTests(unittest.TestCase):
    def test_preflight(self):
        policy = Policy(("web:public",), ("exampleCorp",))
        with self.assertRaisesRegex(Problem, "enforcement_unavailable"):
            prepare(fixture("request"), policy)
        req = prepare("Question", policy)["request"]
        for search in ("exampleCorp", "password=ignored", "/home/jane", "a@b"):
            with self.assertRaises(Problem):
                public_query(search, req, policy, approved=True)
        with self.assertRaises(Problem):
            public_query("public phrase", req, policy)
        self.assertEqual(public_query("public phrase", req, policy, approved=True), "public phrase")

    def test_trace(self):
        def event(i, **action):
            return {
                "type": "item.completed",
                "item": {"type": "web_search", "id": i, "action": action},
            }

        end = {"type": "turn.completed"}
        query = event("a", type="search", queries=["private", "more"])
        opened = event("b", type="open_page", url="private")
        items = [query, query, opened]
        trace = audit(items + [end], complete_trace=True)
        self.assertEqual(trace["spent"], dict(queries=2, opens=1))
        self.assertEqual(trace["missing_payloads"], 2)
        self.assertNotIn("private", json.dumps(trace))
        self.assertEqual(audit(items + [end])["spent"], dict(queries=None, opens=None))
        self.assertEqual(audit(items)["outcome"], "interrupted")
        self.assertEqual(audit(items + [{"type": "turn.failed"}])["outcome"], "failed")
        self.assertEqual(
            audit(items + [event("c", type="other"), end], complete_trace=True)["spent"]["opens"],
            None,
        )
        self.assertEqual(audit([dict(opened, type="item.started"), end])["outcome"], "interrupted")
        result = accept(
            {},
            trace,
            prepare("q", Policy(())),
            Policy(()),
            "id",
            {},
            "cached",
            support_checked=True,
        )
        self.assertEqual(result, {"outcome": "invalid", "reason": "invalid_packet"})

    def test_host_acceptance(self):
        p = case("runtime?", [source("first", origin="E1")])
        allowed = Policy(("fixture:test",))
        req = prepare("runtime?", allowed)
        trace = audit([{"type": "turn.completed"}])
        captures = {
            ("fixture:test/first", "v1"): {
                **source("first", origin="E1"),
                **p["sources"][0],
                "scope": "fixture:test",
            }
        }
        p.update(accounting="advisory", mode="cached", spent=trace["spent"])

        def submit(candidate):
            return accept(
                candidate,
                trace,
                req,
                allowed,
                p["run_id"],
                captures,
                "cached",
                support_checked=True,
            )["outcome"]

        self.assertEqual(submit(p), "complete")
        captures["fixture:test/first", "v1"]["scope"] = "private:other"
        self.assertEqual(submit(p), "invalid")
        captures["fixture:test/first", "v1"]["scope"] = "fixture:test"
        for field, value in (("question", "other"), ("mode", "live"), ("scope", ["web:public"])):
            self.assertEqual(submit({**p, field: value}), "invalid")
        for field, value in (("evidence", "invented"), ("position", "line 99")):
            fake = deepcopy(p)
            fake["observations"][0][field] = value
            self.assertEqual(submit(fake), "invalid")
