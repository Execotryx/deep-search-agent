"""Post-trial field breakdown. Run after web_audit and web_diagnostics."""

import argparse
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

from evaluation.web_diagnostics import bootstrap
from evaluation.web_score import grade, localized

ARMS = ("C", "D0", "D")


def breakdown(questions, jobs, key):
    fields = {q["id"]: q["field"] for q in questions}
    families = {q["id"]: q["family"] for q in questions}
    if len(fields) != len(questions):
        raise ValueError("Duplicate question")
    groups = defaultdict(dict)
    for job in jobs:
        q, arm = job["question"], job["arm"]
        if q not in fields or job["family"] != families[q] or arm in groups[q]:
            raise ValueError("Mismatched or duplicate assignment")
        groups[q][arm] = grade(job, key[q])
    if groups.keys() != fields.keys() or any(
        set(g) != set(ARMS) for g in groups.values()
    ):
        raise ValueError("Incomplete matched groups")
    totals = Counter()
    wins = Counter()
    for q, group in groups.items():
        if not localized(q):
            for arm, row in group.items():
                totals[arm] += row["correct"]
                wins[fields[q], arm] += row["correct"]
    for field in dict.fromkeys(fields.values()):
        ids = [q for q in fields if fields[q] == field]
        open_ids = [q for q in ids if not localized(q)]
        counts = Counter(families[q] for q in open_ids)
        controls = Counter(families[q] for q in ids if localized(q))
        if set(counts.values()) != {3} or controls != Counter(dict.fromkeys(counts, 1)):
            raise ValueError("Unequal family groups")
        for arm in ARMS:
            rows = [groups[q][arm] for q in ids]
            delta = Counter()
            for q in open_ids:
                delta[families[q]] += (
                    groups[q]["D"]["correct"] - groups[q][arm]["correct"]
                )
            estimate, low, high = (
                bootstrap(list(delta.values()), len(open_ids))
                if any(delta.values())
                else (0, 0, 0)
            )
            outside = totals["D"] - wins[field, "D"] - totals[arm] + wins[field, arm]
            yield {
                "field": field,
                "arm": arm,
                "open": len(open_ids),
                "captured": sum(r["captured"] for r in rows if not r["local"]),
                "supported": wins[field, arm],
                "shared_ok": sum(
                    r["dependence"] == "shared" and not r["unsupported_shared"]
                    for r in rows
                ),
                "unsupported_distinct": sum(r["unsupported"] for r in rows),
                "unsupported_shared": sum(r["unsupported_shared"] for r in rows),
                "unknown": sum(r["dependence"] == "unknown" for r in rows),
                "missing": sum(r["missing"] for r in rows),
                "D_minus_arm": estimate,
                "lower": low,
                "upper": high,
                "D_minus_arm_wins_elsewhere": outside,
            }


def report(root: Path):
    questions = json.loads(
        (root / "frozen/evaluation/web_observation.json").read_text(encoding="utf8")
    )
    key = json.loads((root / "live-key.json").read_text(encoding="utf8"))
    jobs = (root / "live/outcomes.jsonl").read_text(encoding="utf8").splitlines()
    rows = list(breakdown(questions, map(json.loads, jobs), key))
    with (root / "fields.csv").open("w", newline="", encoding="utf8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    report(parser.parse_args().root)
