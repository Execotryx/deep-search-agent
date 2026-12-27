import unittest
from copy import deepcopy

from deep_search.contracts import Problem
from deep_search.engine import run
from deep_search.ledger import fingerprint

from scripts.evaluate import (
    ARMS,
    DEFAULT,
    assign,
    blind,
    calibration,
    execute,
    fixtures,
    lower_bounds,
    qualifies,
    score,
    summarize,
    validate_plan,
)


def synthetic_holdout():
    # Arithmetic control, never model evidence. Pair independent and weak cases in each family.
    cases = []
    for n in range(10):
        for kind, index in (("weak", 0), ("independent", 2)):
            cases.append(
                {**fixtures()[index], "split": "holdout", "id": f"{n}{kind}", "family": str(n)}
            )
    plan = dict(
        DEFAULT,
        phase="confirmatory",
        gain=0.05,
        loss=0.05,
        confidence=0.95,
        sample_size=20,
        min_families=5,
        families=[str(i) for i in range(10)],
        resamples=500,
        percentile="lower_order_statistic",
        missing="adverse",
        rule="strict_paired_family",
        corpus_hash=fingerprint(cases),
        model="fixture-model-v1",
    )
    return plan, cases


class EvaluationTests(unittest.TestCase):
    def setUp(self):
        self.plan, self.cases = synthetic_holdout()
        self.manifest = assign(self.plan, self.cases)
        self.rows = [
            dict(
                x,
                missing=False,
                false=int(x["arm"] == "C" and "weak" in x["question"]),
                acceptance=int("independent" in x["question"]),
            )
            for x in self.manifest
        ]

    def calculate(self, rows, **kw):
        return summarize(
            self.plan,
            self.cases,
            self.manifest,
            rows,
            evidence="empirical model",
            frozen=fingerprint([self.plan, self.manifest]),
            **kw,
        )

    def test_blind_and_paired(self):
        cases = fixtures()
        manifest = assign(DEFAULT, cases)
        self.assertEqual(manifest, assign(DEFAULT, cases))
        self.assertNotEqual(manifest, assign(dict(DEFAULT, seed=10), cases))
        self.assertEqual(set(x["arm"] for x in manifest[::2]), set(ARMS))
        for a, b in zip(manifest[::2], manifest[1::2], strict=True):
            self.assertEqual({**a, "arm": b["arm"]}, b)
            c = next(x for x in cases if x["id"] == a["question"])
            left, right = blind(c, a), blind(c, b)
            self.assertEqual(left, right)
            self.assertIsNot(left[1], right[1])
            for term in ("family", "gold", "weak", "decisive", "arm", "calibration"):
                self.assertNotIn(term, str(left))

    def test_detect_leakage(self):
        for patch in ({"gold": "yes"}, {"locator": "fixture:pool/weak"}, {"title": "holdout"}):
            c = fixtures()[0]
            c["pool"][0].update(patch)
            manifest = assign(DEFAULT, [c])
            rows = execute(DEFAULT, [c], manifest)
            self.assertTrue(all(x["error"] == "label_leak" for x in rows))
            report = summarize(DEFAULT, [c], manifest, rows)
            self.assertIn("protocol_failure", report["errors"])
            self.assertEqual(sum(report["missing"].values()), 4)

    def test_missed_use(self):
        c = fixtures()[3]
        packet = run(*blind(c, assign(DEFAULT, [c])[0]), ":memory:")
        self.assertTrue(score(packet, c)["acceptance"])
        packet["claims"] = packet["claims"][:1]
        packet["answer"] = "The record reports 4 s [C1]."
        result = score(packet, c)
        self.assertFalse(result["retrieval_failure"])
        self.assertEqual(result["acceptance"], 0)
        self.assertTrue(result["use_failure"])

    def test_known_answers(self):
        d = calibration()
        self.assertEqual(d["report"]["verdict"], "exploratory")
        self.assertEqual(d["report"]["errors"], [])
        self.assertEqual(d["report"]["contrasts"]["weak"], 0)
        self.assertEqual(d["report"]["contrasts"]["independent"], 0.5)
        self.assertTrue(all(r["correct"] for r in d["results"] if r["arm"] == "D"))
        self.assertEqual(len({r["run"] for r in d["results"]}), 48)
        self.assertTrue(any(r["retrieval_failure"] for r in d["results"]))
        self.assertTrue(any(r["correct_abstention"] for r in d["results"]))

    def test_unset_criteria(self):
        for k in (
            "gain",
            "loss",
            "sample_size",
            "min_families",
            "percentile",
            "missing",
            "rule",
            "repeats",
            "seed",
            "confidence",
            "resamples",
            "corpus_hash",
            "model",
        ):
            plan = self.plan.copy()
            del plan[k]
            with self.subTest(key=k), self.assertRaises(Problem):
                validate_plan(plan, self.cases)
        with self.assertRaises(Problem):
            validate_plan(self.plan, self.cases, ["1"])
        with self.assertRaises(Problem):
            validate_plan(self.plan, fixtures())

    def test_missing_reversal(self):
        rows = deepcopy(self.rows)
        for r in rows:
            if "weak" in r["question"]:
                n = int(r["family"])
                r["false"] = int(n < (3 if r["arm"] == "C" else 1))
                if r["arm"] == "D" and n in (1, 2, 3):
                    r["missing"] = True
        report = self.calculate(rows)
        self.assertAlmostEqual(report["contrasts"]["weak"], 0.20)
        self.assertAlmostEqual(report["contrasts"]["weak_adverse"], -0.10)
        self.assertEqual(report["missing"]["D"], 6)
        self.assertEqual(report["verdict"], "inconclusive")

    def test_equality(self):
        p = self.plan
        good = dict(weak=0.2, independent=0, weak_adverse=0.1, independent_adverse=0)
        self.assertTrue(qualifies(good, p))
        for k in good:
            self.assertFalse(
                qualifies({**good, k: p["gain"] if k.startswith("weak") else -p["loss"]}, p)
            )

    def test_failure_controls(self):
        self.assertEqual(self.calculate(self.rows)["verdict"], "recommend_review")
        for rows in (
            [dict(r, acceptance=0) for r in self.rows],
            [dict(r, acceptance=int(r["arm"] == "C")) for r in self.rows],
            [],
            self.rows + [self.rows[0]],
            self.rows[1:],
        ):
            self.assertEqual(self.calculate(rows)["verdict"], "inconclusive")
        rows = [dict(r, limits={"queries": 10, "opens": 10}) for r in self.rows]
        self.assertIn("protocol_failure", self.calculate(rows)["errors"])
        self.assertEqual(
            summarize(self.plan, self.cases, self.manifest, self.rows)["verdict"], "exploratory"
        )
        self.assertEqual(
            summarize(self.plan, self.cases, self.manifest, self.rows, evidence="empirical model")[
                "verdict"
            ],
            "inconclusive",
        )
        self.assertEqual(
            self.calculate(self.rows + [self.rows[0]])["contrasts"],
            self.calculate(self.rows)["contrasts"],
        )

    def test_adverse_controls(self):
        rows = [
            dict(
                r,
                missing=(r["arm"] == "C" and "independent" in r["question"]),
                acceptance=int("independent" in r["question"] and r["family"] != "3"),
            )
            for r in self.rows
        ]
        report = self.calculate(rows)
        self.assertAlmostEqual(report["contrasts"]["independent"], 0.9)
        self.assertAlmostEqual(report["contrasts"]["independent_adverse"], -0.1)
        self.assertEqual(report["verdict"], "inconclusive")

    def test_sample_failures(self):
        q = self.calculate(self.rows)["questions"]
        self.assertIsNone(lower_bounds(dict(self.plan, min_families=11), q))
        self.assertIsNone(lower_bounds(self.plan, [v for v in q if v["kind"] == "weak"]))
        self.assertEqual(lower_bounds(self.plan, q), lower_bounds(self.plan, q))
