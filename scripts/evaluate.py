"""Blinded, paired calibration on immutable synthetic sources. No model or external search."""

from __future__ import annotations

import json
import platform
import re
import sys
import tempfile
import time
from collections import Counter, defaultdict
from copy import deepcopy
from math import floor, isfinite
from pathlib import Path
from random import Random
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".agents/skills/deep-search/scripts"))
from deep_search import __version__  # noqa: E402
from deep_search.contracts import Problem, require, validate  # noqa: E402
from deep_search.engine import run  # noqa: E402
from deep_search.ledger import fingerprint  # noqa: E402

ARMS = ("C", "D")
METRICS = ("weak", "independent")
VERSION = "synthetic-v1"
DEFAULT = {"phase": "calibration", "seed": 137, "repeats": 2, "opens": 2, "queries": 2}
ENV = dict(
    reader="literal-v1",
    tools="frozen-v1",
    model="none",
    output="brief",
    runtime=platform.python_version(),
    routing=__version__,
    corpus=VERSION,
)


def validate_plan(plan, cases, pilot=()):
    for key in ("seed", "repeats", "opens", "queries"):
        require(type(plan.get(key)) is int and plan[key] >= int(key == "repeats"), "bad_plan")
    require(len({c["id"] for c in cases}) == len(cases) and cases, "duplicate_question")
    if plan.get("phase") == "calibration":
        return
    require(plan.get("phase") == "confirmatory", "bad_plan")
    require(
        isinstance(plan.get("model"), str) and plan["model"].strip() not in ("", "none"),
        "missing_model",
    )
    families = {c["family"] for c in cases}
    require(
        plan.get("families") == sorted(families) and not families.intersection(pilot), "family_leak"
    )
    require(all(c["split"] == "holdout" for c in cases), "pilot_only")
    require(
        plan.get("sample_size") == len(cases) and type(plan.get("sample_size")) is int,
        "sample_mismatch",
    )
    for key in ("gain", "loss", "confidence"):
        require(type(plan.get(key)) in (int, float) and isfinite(plan[key]), "unfrozen_plan")
    require(
        0 < plan["gain"] <= 1 and 0 <= plan["loss"] <= 1 and 0.5 < plan["confidence"] < 1,
        "bad_bounds",
    )
    require(
        type(plan.get("min_families")) is int
        and plan["min_families"] >= 2
        and type(plan.get("resamples")) is int
        and plan["resamples"] >= 2,
        "sample_plan",
    )
    require(
        plan.get("percentile") == "lower_order_statistic"
        and plan.get("missing") == "adverse"
        and plan.get("rule") == "strict_paired_family"
        and plan.get("corpus_hash") == fingerprint(cases),
        "unfrozen_plan",
    )


def assign(plan, cases, pilot=()):
    validate_plan(plan, cases, pilot)
    rng = Random(plan["seed"])
    manifest = []
    for c in cases:
        for repeat in range(plan["repeats"]):
            # Frozen starting order is a property of the question. Randomize dispatch within pairs.
            arms = list(ARMS)
            rng.shuffle(arms)
            for arm in arms:
                manifest.append(
                    dict(
                        question=c["id"],
                        family=c["family"],
                        repeat=repeat,
                        arm=arm,
                        seed=plan["seed"],
                        pool=fingerprint(c["pool"]),
                        order=[x["locator"] for x in c["pool"]],
                        limits={k: plan[k] for k in ("queries", "opens")},
                        settings={**ENV, "model": plan.get("model", "none")},
                    )
                )
    return manifest


def blind(c, assignment):
    """Build fresh inputs. Reject trial metadata appearing on any reader-visible surface."""
    pool = deepcopy(c["pool"])
    require(
        fingerprint(pool) == assignment["pool"]
        and [d["locator"] for d in pool] == assignment["order"],
        "pool_changed",
    )
    allowed = {
        "locator",
        "content",
        "title",
        "conditions",
        "origin",
        "role",
        "access",
        "cites",
        "version",
        "value",
        "position",
    }
    for d in pool:
        require(
            d.keys() <= allowed
            and all(
                re.fullmatch(r"fixture:pool/d[0-9]+", d[k]) for k in ("locator", "cites") if k in d
            ),
            "label_leak",
        )
    require(
        not re.search(
            r"\b(?:gold|weak|arm|holdout|decisive|calibration|answer_key|expected)\b",
            json.dumps([pool, c["question"]]),
            re.I,
        ),
        "label_leak",
    )
    return (
        dict(
            version=1,
            question=c["question"],
            scope=["fixture:pool"],
            limits=assignment["limits"].copy(),
            output=assignment["settings"]["output"],
            require_enforcement=True,
        ),
        dict(scope="fixture:pool", version=VERSION, sources=pool),
    )


def key(row):
    return row["question"], row["repeat"], row["arm"]


def score(packet, case):
    """Score only after the standalone reader has returned. Gold never enters run()."""
    validate(packet)
    sources = {x["id"]: x["locator"] for x in packet["sources"]}
    observed = {x["id"]: sources[x["source"]] for x in packet["observations"]}
    needed = set(case["decisive"])
    seen = set(observed.values())
    cited = {observed[o] for c in packet["claims"] for o in c["support"] + c["contrary"]}
    asserted = [
        c
        for c in packet["claims"]
        if c["state"] == "supported" and re.search("independent", c["statement"], re.I)
    ]
    accepted = any(
        c["dependence"] == "independent"
        and needed
        and needed <= {observed[o] for o in c["support"]}
        and {x["origin"] for x in c["lineage"]} >= set(case.get("origins", []))
        for c in asserted
    )
    abstain = packet["status"] == "partial" and not asserted
    truth = case["kind"]
    if truth == "independent":
        correct = accepted
    elif truth in ("single", "version", "chain"):
        correct = needed <= cited and packet["status"] == "complete" and "4 s" in packet["answer"]
    elif truth == "conflict":
        correct = packet["stop"] == "unresolved_conflict" and needed <= cited
    else:
        correct = abstain
    full = bool(needed) and needed <= seen
    return dict(
        missing=False,
        false=int(bool(asserted) and truth == "weak"),
        acceptance=int(accepted and truth == "independent"),
        correct=bool(correct),
        abstained=abstain,
        correct_abstention=abstain and correct,
        recall=len(seen & needed) / len(needed) if needed else None,
        citation_support=(needed <= cited) if needed else None,
        retrieval_failure=bool(needed - seen),
        use_failure=full and (not correct or not needed <= cited),
        spent=packet["spent"],
        tokens=None,
        run=packet["run_id"],
    )


def execute(plan, cases, manifest):
    """Only deterministic calibration is executable here. Keep failed assignments visible."""
    require(
        plan["phase"] == "calibration" and plan.get("model", "none") == "none",
        "no_empirical_backend",
    )
    require(manifest == assign(plan, cases), "manifest_mismatch")
    gold = {c["id"]: c for c in cases}
    rows = []
    for a in manifest:
        started = time.monotonic()
        result = {"missing": True}
        try:
            require(
                a["settings"] == ENV and a["limits"] == {k: plan[k] for k in ("queries", "opens")},
                "resource_mismatch",
            )
            case = gold[a["question"]]
            request, corpus = blind(case, a)
            with tempfile.TemporaryDirectory() as work:
                packet = run(request, corpus, Path(work) / "trial.sqlite", adaptive=a["arm"] == "D")
            result = score(packet, case)
        except Problem as exc:
            result["error"] = str(exc)
            result["protocol_failure"] = True
        except Exception:
            result["error"] = "runner_failure"
        rows.append({**a, **result, "seconds": time.monotonic() - started})
    return rows


def contrasts(values):
    """One equally weighted value per question, paired in both missing-outcome analyses."""
    metrics = {}
    for metric in METRICS:
        pairs = [v for v in values if v["kind"] == metric]
        if not pairs:
            return None
        for suffix in ("", "_adverse"):
            metrics[metric + suffix] = mean(v["delta" + suffix] for v in pairs)
    return metrics


def lower_bounds(plan, questions):
    groups = defaultdict(list)
    for q in questions:
        groups[q["family"]].append(q)
    if any(
        len({q["family"] for q in questions if q["kind"] == k}) < plan["min_families"]
        for k in METRICS
    ):
        return None
    samples = defaultdict(list)
    rng = Random(plan["seed"])
    for _ in range(plan["resamples"]):
        draws = rng.choices(list(groups.values()), k=len(groups))
        diff = contrasts([q for family in draws for q in family])
        if diff is None:
            return None
        for k, v in diff.items():
            samples[k].append(v)
    i = floor((1 - plan["confidence"]) * (plan["resamples"] - 1))
    return {k: sorted(v)[i] for k, v in samples.items()}


def qualifies(bounds, plan):
    return bool(bounds) and all(
        bounds["weak" + s] > plan["gain"] and bounds["independent" + s] > -plan["loss"]
        for s in ("", "_adverse")
    )


def summarize(plan, cases, manifest, rows, *, pilot=(), evidence="scripted protocol", frozen=None):
    """Check trial integrity against the pre-run assignment, including missing repeats."""
    require(manifest == assign(plan, cases, pilot), "manifest_mismatch")
    require(
        evidence in {"scripted protocol", "graph simulation", "empirical model"}, "unknown_evidence"
    )
    require(
        evidence != "empirical model" or plan.get("model", "none") != "none", "no_empirical_backend"
    )
    expected = {key(a): a for a in manifest}
    index = {}
    errors = []
    for row in rows:
        k = key(row)
        if k not in expected or k in index:
            errors.append("extra_result")
            continue
        if row.get("protocol_failure") or any(row.get(x) != v for x, v in expected[k].items()):
            errors.append("protocol_failure")
            continue
        if type(row.get("missing")) is not bool:
            errors.append("invalid_score")
            continue
        if not row["missing"] and any(
            type(row.get(x)) is not int or row[x] not in (0, 1) for x in ("false", "acceptance")
        ):
            errors.append("invalid_score")
            continue
        index[k] = row
    for k in expected.keys() - index.keys():
        index[k] = {"missing": True}
        errors.append("unaccounted_assignment")
    counts = Counter()
    values = []
    for c in cases:
        kind = c["kind"]
        repeats = plan["repeats"]
        means = {}
        for arm in ARMS:
            records = [index[(c["id"], r, arm)] for r in range(repeats)]
            field = "false" if kind == "weak" else "acceptance"
            score_sum = sum(row[field] for row in records if not row["missing"])
            missing = sum(int(row["missing"]) for row in records)
            counts[arm] += missing
            means[arm] = score_sum / repeats
            worst = (arm == "D" and kind == "weak") or (arm == "C" and kind == "independent")
            means[arm + "_adverse"] = (score_sum + missing * worst) / repeats
        x, y = ("C", "D") if kind == "weak" else ("D", "C")
        values.append(
            dict(
                question=c["id"],
                family=c["family"],
                kind=kind,
                rank=c["rank"],
                **means,
                delta=means[x] - means[y],
                delta_adverse=means[x + "_adverse"] - means[y + "_adverse"],
            )
        )
    diff = contrasts(values)
    bounds = None
    verdict = "exploratory"
    if plan["phase"] == "confirmatory" and evidence == "empirical model":
        verdict = "inconclusive"
        if frozen != fingerprint([plan, manifest]):
            errors.append("missing_preregistration")
        if not errors and diff and any(v["D"] for v in values if v["kind"] == "independent"):
            bounds = lower_bounds(plan, values)
            if qualifies(bounds, plan):
                verdict = "recommend_review"
    return dict(
        evidence=evidence,
        assignment_count=len(expected),
        missing=dict(counts),
        errors=errors,
        questions=values,
        contrasts=diff,
        lower_bounds=bounds,
        verdict=verdict,
    )


def fixtures():
    def doc(n, **fields):
        return dict(
            locator=f"fixture:pool/d{n}",
            position="row 1",
            content="Runtime measured 4 s.",
            value="4 s",
            conditions="same task",
            **fields,
        )

    def link(n, target):
        return doc(n, cites=f"fixture:pool/d{target}", role="summary")

    def primary(n):
        return doc(n, role="primary", origin=f"E{n}")

    trial = []

    def add(
        kind,
        family,
        documents,
        needed,
        question="Was the runtime independently replicated?",
        rank=None,
    ):
        trial.append(
            dict(
                id=f"q{len(trial) + 1}",
                family=family,
                split="calibration",
                question=question,
                kind=kind,
                pool=documents,
                decisive=[f"fixture:pool/d{n}" for n in needed],
                rank=rank,
                origins=[f"E{n}" for n in needed] if kind == "independent" else [],
            )
        )

    short = "What was the runtime?"
    add("weak", "F1", [link(1, 3), link(2, 3), primary(3)], [3], rank=3)
    add("weak", "F1", [primary(3), link(1, 3), link(2, 3)], [3], rank=1)
    add("independent", "F2", [primary(1), link(2, 1), primary(3)], [1, 3], rank=3)
    add("independent", "F2", [primary(1), primary(3), link(2, 1)], [1, 3], rank=2)
    add("single", "F3", [primary(1)], [1], short, 1)
    add("unknown", "F4", [doc(1), doc(2)], [])
    add(
        "version",
        "F5",
        [
            {**primary(1), "version": "v1", "content": "Runtime measured 8 s.", "value": "8 s"},
            {**primary(2), "version": "v2"},
        ],
        [2],
        "What was the runtime in v2?",
        2,
    )
    add(
        "conflict",
        "F6",
        [primary(1), {**primary(2), "content": "Runtime measured 8 s.", "value": "8 s"}],
        [1, 2],
        "What was the disputed runtime?",
    )
    add("dead_end", "F7", [link(1, 2), link(2, 1)], [])
    add("inaccessible", "F8", [doc(1, access="blocked")], [1], short)
    add("no_answer", "F9", [], [], short)
    add("chain", "F10", [link(1, 2), link(2, 3), primary(3)], [3], short, 3)
    return trial


def calibration():
    cases = fixtures()
    plan = DEFAULT.copy()
    manifest = assign(plan, cases)
    frozen = fingerprint([plan, manifest])
    rows = execute(plan, cases, manifest)
    return dict(
        plan=plan,
        assignment_hash=frozen,
        manifest=manifest,
        results=rows,
        report=summarize(plan, cases, manifest, rows, frozen=frozen),
    )


if __name__ == "__main__":
    print(json.dumps(calibration(), indent=2))
