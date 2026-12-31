"""Analyze the three-policy wave offline, without fetching abstracts or rerunning the model."""

import argparse
import csv
import json
import random
from collections import Counter, defaultdict
from pathlib import Path

from evaluation.web import SEED
from evaluation.web_audit import reachable
from evaluation.web_score import grade, localized, score

# isort: split
# evaluation.web adds the standalone skill to the module search path.
from deepsearch.contracts import require


def bootstrap(effects, denominator, repetitions=10_000):
    """Paired percentile interval. Each family has the same number of assignments."""
    rng = random.Random(SEED)
    totals = sorted(
        sum(rng.choices(effects, k=len(effects))) for _ in range(repetitions)
    )
    return [
        round(value / denominator, 4)
        for value in (
            sum(effects),
            totals[repetitions // 40],
            totals[-1 - repetitions // 40],
        )
    ]


def analyze(root):
    def load(name):
        return json.loads((root / name).read_text(encoding="utf8"))

    key = load("live-key.json")
    audit = load("audit-key.json")
    meta = load("live/manifest.json")
    freeze = load("freeze.json")
    require(meta["pages"] == load("validation.json"), "different rankings")
    require(
        meta["model"] == freeze["model"] and meta["options"] == freeze["options"],
        "model",
    )
    if "model_digest" in freeze:
        require(meta["model_digest"] == freeze["model_digest"], "model version")
    summary = score(root / "live", key)
    trials = defaultdict(dict)
    counts = Counter()
    checked = set()
    for line in (root / "live/outcomes.jsonl").read_text().splitlines():
        job = json.loads(line)
        q, arm = job["question"], job["arm"]
        require(arm == freeze["order"][q][job["order"]], "assignment")
        require(arm not in trials[q], "duplicate")
        trials[q][arm] = grade(job, key[q])
        for trace in job["trace"]:
            counts[trace["status"]] += 1
            checked.add(trace["pmid"])
    require(set(trials) == set(freeze["order"]), "missing assignments")
    pages = {page["id"]: page for page in meta["pages"]}
    fixed = load("locked-first.json")
    table = []
    for q, arms in trials.items():
        require(set(arms) == {"C", "D0", "D"}, "incomplete group")
        require(all(audit[q][n] == v for n, v in key[q].items()), "key changed")
        if localized(q):
            continue
        eligible = reachable(pages[q]["records"], audit[q])
        first = arms["D"]["first_rank"]
        alternative = fixed[q]
        require(
            alternative is None or 2 <= alternative <= len(pages[q]["records"]),
            "invalid locked choice",
        )
        table.append(
            {
                "question": q,
                "family": arms["D"]["family"],
                "pool": bool(eligible),
                "rank_one": any(1 in pair for pair in eligible),
                "adaptive_first": first,
                "reachable_adaptive": any(first in pair for pair in eligible),
                "locked_second": alternative,
                "locked_capture": (1, alternative) in eligible,
                "adaptive_capture": arms["D"]["captured"],
                "adaptive_supported": arms["D"]["correct"],
            }
        )
    with (root / "opportunities.csv").open("w", newline="", encoding="utf8") as f:
        out = csv.DictWriter(f, fieldnames=list(table[0]))
        out.writeheader()
        out.writerows(table)
    effects = {}
    design = Counter((arms["D"]["family"], localized(q)) for q, arms in trials.items())
    groups = {family for family, _ in design}
    require(
        groups and all(design[f, False] == 3 and design[f, True] == 1 for f in groups),
        "expected three open and one localized question per family",
    )
    fields = ["correct", "unsupported"]
    if "evaluation/web_binding.json" in freeze["files"]:
        fields.append("unsupported_shared")
    for baseline in ("C", "D0"):
        for field in fields:
            families = defaultdict(int)
            denominator = 0
            for q, arms in trials.items():
                if field == "correct" and localized(q):
                    continue
                winner, other = arms["D"], arms[baseline]
                families[winner["family"]] += int(winner[field]) - int(other[field])
                denominator += 1
            require(set(families) == groups, "missing family")
            effects[baseline + "_" + field] = bootstrap(
                list(families.values()), denominator
            )
    diagnostics = {
        "summary": summary,
        "availability": {
            k: sum(x[k] for x in table)
            for k in (
                "pool",
                "rank_one",
                "reachable_adaptive",
                "locked_capture",
                "adaptive_capture",
                "adaptive_supported",
            )
        },
        "first_changes_open": sum(x["adaptive_first"] not in (1, None) for x in table),
        "first_gained": sum(
            x["reachable_adaptive"] and not x["rank_one"] for x in table
        ),
        "first_lost": sum(x["rank_one"] and not x["reachable_adaptive"] for x in table),
        "D_minus_baseline_estimate_lower_upper": effects,
        "open_status": counts,
        "unique_trial_pmids": len(checked),
    }
    (root / "diagnostics.json").write_text(json.dumps(diagnostics, indent=2))
    return diagnostics


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    print(json.dumps(analyze(parser.parse_args().root), indent=2))
