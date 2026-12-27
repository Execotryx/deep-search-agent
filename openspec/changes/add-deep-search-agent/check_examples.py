"""Exercise the proposed JSON contracts. No search agent or model is involved."""

from copy import deepcopy
import json
from pathlib import Path
import unittest

from jsonschema import Draft202012Validator, FormatChecker


ROOT = Path(__file__).resolve().parent


def read(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def validator(name):
    schema = read(f"contracts/{name}.schema.json")
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema, format_checker=FormatChecker())


REQUEST = validator("request")
PACKET = validator("packet")
MINIMAL = {"version": 1, "question": "Did another team reproduce E1?"}
PARTIAL = read("examples/timing.json")
COMPLETE = read("examples/complete.json")


class ContractExamples(unittest.TestCase):
    def test_allowed_requests(self):
        for item in (MINIMAL, dict(MINIMAL, scope=[]), read("examples/request.json"),
                     dict(MINIMAL, require_enforcement=True),
                     dict(MINIMAL, limits={"queries": 0, "opens": 0})):
            with self.subTest(item=item):
                REQUEST.validate(item)

    def test_invalid_requests(self):
        for change in (
            {"version": 2}, {"question": " "}, {"scope": ["*"]},
            {"scope": ["fixture:timing", "fixture:timing"]},
            {"limits": {"queries": -1, "opens": 1}}, {"limits": {"queries": 1}},
            {"caller_id": "agent"}, {"run_id": "existing"},
            {"callback": "https://example.invalid/"},
        ):
            with self.subTest(change=change):
                self.assertFalse(REQUEST.is_valid({**MINIMAL, **change}))

    def test_result_examples(self):
        PACKET.validate(PARTIAL)
        PACKET.validate(COMPLETE)
        self.assertEqual(PARTIAL["sources"], COMPLETE["sources"])
        self.assertEqual(PARTIAL["observations"], COMPLETE["observations"])
        advisory = dict(PARTIAL, accounting="advisory", spent={"queries": None, "opens": 1})
        PACKET.validate(advisory)

    def test_example_request_and_sources_agree(self):
        request = read("examples/request.json")
        corpus = read("examples/timing-corpus.json")
        for key in ("question", "scope", "limits"):
            self.assertEqual(PARTIAL[key], request[key])
        self.assertEqual(PARTIAL["scope"], [corpus["scope"]])
        self.assertEqual(PARTIAL["spent"]["opens"], len(corpus["sources"]))
        by_location = {s["locator"]: s for s in corpus["sources"]}
        by_id = {s["id"]: s for s in PARTIAL["sources"]}
        for observation in PARTIAL["observations"]:
            source = by_id[observation["source"]]
            original = by_location[source["locator"]]
            self.assertEqual(source["version"], corpus["version"])
            self.assertEqual(observation["position"], original["position"])
            self.assertIn("E1", original["content"])

    def test_inconsistent_results(self):
        for change in (
            {"status": "complete"}, {"gaps": []}, {"version": 2},
            {"observations": []}, {"stop": "sufficient"}, {"stop": "unresolved_conflict"},
            {"spent": {"queries": None, "opens": 1}}, {"unsupported_field": True},
            {"claims": [dict(PARTIAL["claims"][1], state="supported")]},
            {"claims": [dict(PARTIAL["claims"][1], state="refuted")]},
            {"claims": [dict(PARTIAL["claims"][1], state="conflicted")]},
            {"claims": [dict(PARTIAL["claims"][1], next_check=None)]},
        ):
            with self.subTest(change=change):
                self.assertFalse(PACKET.is_valid({**PARTIAL, **change}))

    def test_access_and_accounting(self):
        for change in (
            {"scope": []}, {"mode": "live"},
            {"sources": [dict(s, access="blocked", capture="unavailable")
                         for s in COMPLETE["sources"]]},
        ):
            with self.subTest(change=change):
                self.assertFalse(PACKET.is_valid({**COMPLETE, **change}))
        limited = dict(PARTIAL, scope=[], sources=[], observations=[],
                       stop="limited", spent={"queries": 0, "opens": 0},
                       answer="The effect is unknown [C2].", claims=PARTIAL["claims"][1:],
                       gaps=["No permitted sources."])
        PACKET.validate(limited)
        self.assertFalse(PACKET.is_valid(dict(limited, spent={"queries": 0, "opens": 1})))

    def test_valid_shape_does_not_prove_independence(self):
        # Both paths still identify E1. The future semantic checker must reject this.
        counterfeit = deepcopy(COMPLETE)
        claim = counterfeit["claims"][0]
        claim["dependence"] = "independent"
        PACKET.validate(counterfeit)
        self.assertEqual(len({edge["origin"] for edge in claim["lineage"]}), 1)


if __name__ == "__main__":
    unittest.main()
