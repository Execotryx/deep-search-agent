"""Preassigned paired trials and family-level decision rule. Gold stays in the scorer."""

import math
import platform
import random
import sqlite3
import statistics
import time
from collections import defaultdict
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory

from deepsearch.contracts import Diagnostic, require
from deepsearch.ledger import digest
from deepsearch.runner import investigate


def assign(cases, seed, repeats, limits, holdout=(), *, arms=("C", "D")):
    require(type(seed) is int and type(repeats) is int and repeats > 0, "invalid assignment")
    require(not set(holdout).intersection(c["family"] for c in cases), "family leakage")
    require(len({c["id"] for c in cases}) == len(cases), "duplicate question")
    rng = random.Random(seed)
    rows = []
    for case in cases:
        corpus = case["input"]["corpus"]
        settings = dict(
            limits=limits,
            model="deterministic",
            reader="v1",
            tools="frozen",
            output="brief",
            revision=digest(case["input"]),
            ranking=[d["id"] for d in corpus["sources"]],
            environment=platform.platform(),
            routing="v1",
        )
        for i in range(repeats):
            for order, arm in enumerate(rng.sample(arms, len(arms))):
                rows.append(
                    dict(
                        question=case["id"],
                        family=case["family"],
                        repeat=i,
                        seed=seed,
                        order=order,
                        arm=arm,
                        settings=deepcopy(settings),
                    )
                )
    return rows


def score(gold, packet):
    missing = not packet
    claim = packet["claims"][0] if packet else {}
    retrieved = set()
    linked = set()
    if packet:
        names = {s["id"]: s["locator"].rsplit("/", 1)[-1] for s in packet["sources"]}
        for obs in packet["observations"]:
            name = names[obs["source"]]
            retrieved.add(name)
            if obs["id"] in claim["support"] + claim["contrary"]:
                linked.add(name)
    decisive = set(gold["decisive"])
    found = decisive <= retrieved
    cited = decisive <= linked
    independent = claim.get("dependence") == "independent" and claim.get("state") == "supported"
    correct = claim.get("state") == gold["state"] and (gold["stratum"] != "control" or independent)
    return dict(
        missing=missing,
        abstention=claim.get("state") == "unresolved",
        recall=len(retrieved & decisive) / len(decisive) if decisive else None,
        citation_support=cited and correct,
        retrieval_failure=not found,
        use_failure=found and not (cited and correct),
        decision=correct,
        F=int(independent),
        T=int(independent and cited and correct),
        operations=packet["spent"] if packet else None,
        tokens=None,
    )


def run(manifest, cases, keys):
    inputs = {case["id"]: case["input"] for case in cases}
    rows = []
    pairs = {}
    for row in manifest:
        pairs.setdefault((row["question"], row["repeat"]), []).append(row)
    for row in manifest:
        q = row["question"]
        data = inputs[q]
        pair = pairs[q, row["repeat"]]
        resources = row["settings"]
        valid = (
            len(pair) == 2
            and {r["arm"] for r in pair} == {"C", "D"}
            and pair[0]["settings"] == pair[1]["settings"]
            and digest(data) == resources["revision"]
            and resources["ranking"] == [d["id"] for d in data["corpus"]["sources"]]
            and not leaked(data)
        )
        packet = None
        start = time.perf_counter()
        if valid:
            try:
                with TemporaryDirectory() as directory:
                    req = dict(version=1, question=data["question"], limits=resources["limits"])
                    packet = investigate(
                        req,
                        data["corpus"],
                        data["goals"],
                        Path(directory),
                        "trial",
                        adaptive=row["arm"] == "D",
                    )["packet"]
            except (Diagnostic, OSError, sqlite3.Error):
                pass
        rows.append(
            dict(
                row,
                valid=valid,
                seconds=time.perf_counter() - start,
                stratum=keys[q]["stratum"],
                **score(keys[q], packet),
            )
        )
    return rows


def leaked(obj):
    if isinstance(obj, dict):
        return any(
            k
            in {
                "gold",
                "answer",
                "expected_answer",
                "stratum",
                "family",
                "arm",
                "label",
                "decisive",
                "score",
            }
            or leaked(v)
            for k, v in obj.items()
        )
    if isinstance(obj, list):
        return any(map(leaked, obj))
    if isinstance(obj, str):
        return any(
            token in obj.lower() for token in ("weak/", "control/", "gold/", "holdout/", "label=")
        )
    return False


def freeze(plan, manifest, pilot_families):
    """Call before opening holdout. Persist returned fingerprints with the plan."""
    required = {
        "gain",
        "loss",
        "questions",
        "families",
        "repeats",
        "seed",
        "confidence",
        "resamples",
        "percentile",
        "missing",
        "holdout",
        "phase",
    }
    require(required <= plan.keys() and plan["phase"] == "confirmatory", "incomplete plan")
    for k in ("questions", "families", "repeats", "seed", "resamples"):
        require(type(plan[k]) is int and (k == "seed" or plan[k] > 0), "invalid sample plan")
    require(
        all(
            type(plan[k]) in (float, int) and math.isfinite(plan[k])
            for k in ("gain", "loss", "confidence")
        )
        and 0 < plan["gain"] <= 1
        and 0 <= plan["loss"] <= 1
        and 0 < plan["confidence"] < 1
        and plan["missing"] == "adverse"
        and plan["percentile"] == "lower",
        "invalid boundaries",
    )
    families = {r["family"] for r in manifest}
    questions = {r["question"] for r in manifest}
    require(
        isinstance(plan["holdout"], list)
        and families == set(plan["holdout"])
        and not families.intersection(pilot_families)
        and len(families) >= plan["families"]
        and len(questions) == plan["questions"],
        "invalid holdout",
    )
    expected = {(q, i, a) for q in questions for i in range(plan["repeats"]) for a in "CD"}
    require(
        len(manifest) == len(expected)
        and {identity(r) for r in manifest} == expected
        and all(r["seed"] == plan["seed"] for r in manifest),
        "assignment mismatch",
    )
    return digest([plan, manifest])


def identity(r):
    return r["question"], r["repeat"], r["arm"]


def estimates(rows):
    """Each question contributes one paired effect, irrespective of repeat count."""
    groups = defaultdict(list)
    for row in rows:
        groups[row["question"]].append(row)
    effects = defaultdict(list)
    for trials in groups.values():
        stratum = trials[0]["stratum"]
        if stratum not in ("weak", "control"):
            continue
        weak = stratum == "weak"

        def mean(arm, adverse):
            scores = [
                int(adverse and arm == ("D" if weak else "C"))
                if t["missing"]
                else t["F" if weak else "T"]
                for t in trials
                if t["arm"] == arm
            ]
            return statistics.mean(scores)

        for adverse in (False, True):
            effect = (mean("C", adverse) - mean("D", adverse)) * (1 if weak else -1)
            effects[trials[0]["family"]].append((stratum + ("_adverse" if adverse else ""), effect))
    return effects


def aggregate(effects, families):
    bins = defaultdict(list)
    for family in families:
        for metric, value in effects[family]:
            bins[metric].append(value)
    return {k: statistics.mean(v) for k, v in bins.items()}


def rates(rows):
    by_question = defaultdict(list)
    for r in rows:
        if r["stratum"] in ("weak", "control"):
            metric = "F" if r["stratum"] == "weak" else "T"
            by_question[metric + r["arm"], r["question"]].append(0 if r["missing"] else r[metric])
    groups = defaultdict(list)
    for (label, _), values in by_question.items():
        groups[label].append(statistics.mean(values))
    return {label: statistics.mean(v) for label, v in groups.items()}


def report(manifest, rows, plan=None, seal=None) -> dict:
    # Extra retries never increase the denominator. Missing rows remain visible.
    actual = {}
    for row in rows:
        actual.setdefault(identity(row), row)
    assigned = []
    for job in manifest:
        r = actual.get(identity(job))
        if not r or any(r.get(k) != v for k, v in job.items()):
            return dict(decision="inconclusive", reason="unaccounted assignment", assignments=manifest)
        assigned.append(r)
    effects = estimates(assigned)
    families = sorted(effects)
    output: dict = dict(
        decision="exploratory",
        assigned=len(assigned),
        missing=sum(r["missing"] for r in assigned),
        contrasts=aggregate(effects, families),
        family_effects=effects,
        disagreements={
            k: sum(v != 0 for values in effects.values() for m, v in values if m == k)
            for k in ("weak", "control")
        },
    )
    output["protocol_failures"] = [identity(r) for r in assigned if not r["valid"]]
    output["rates"] = rates(assigned)
    if not plan or plan.get("phase") != "confirmatory":
        return output
    output["decision"] = "inconclusive"
    if not seal or seal != freeze(plan, manifest, []) or output["protocol_failures"]:
        return output
    if len(families) < plan["families"] or len(output["contrasts"]) != 4:
        return output
    rng = random.Random(plan["seed"])
    samples = defaultdict(list)
    for _ in range(plan["resamples"]):
        values = aggregate(effects, rng.choices(families, k=len(families)))
        if len(values) != 4:
            return output
        for k, v in values.items():
            samples[k].append(v)
    idx = math.floor((1 - plan["confidence"]) * (plan["resamples"] - 1))
    bounds = {k: sorted(v)[idx] for k, v in samples.items()}
    output["lower"] = bounds
    if any(
        r["T"] and r["stratum"] == "control" and r["arm"] == "D" and not r["missing"] for r in assigned
    ) and all(v > (plan["gain"] if k.startswith("weak") else -plan["loss"]) for k, v in bounds.items()):
        output["decision"] = "recommend review"
    return output
