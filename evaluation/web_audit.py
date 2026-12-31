"""Offline, post-trial audit of every geographically open question. No model inputs."""

import argparse
import csv
import json
from itertools import combinations
from pathlib import Path

from evaluation.web_score import identity, localized


def reachable(ranking, labels):
    """Find eligible pairs of document ranks. Never count two locations in a single paper."""
    sites = [{identity(s) for s in labels[d["id"]]} for d in ranking]
    return [
        (a + 1, b + 1)
        for a, b in combinations(range(len(sites)), 2)
        if any(x != y for x in sites[a] for y in sites[b])
    ]


def audit(directory, validation=False):
    def load(name):
        return json.loads((directory / (name + ".json")).read_text(encoding="utf8"))

    keys = load("audit-key")
    with (directory / "availability.csv").open("w", encoding="utf8", newline="") as f:
        table = csv.writer(f)
        table.writerow(
            [
                "question",
                "topic",
                "eligible rank pairs",
                "available from first",
                "in pool",
            ]
        )
        pages = (
            load("validation")
            if validation
            else load("wave") + load("reserve") + load("extension")
        )
        for page in pages:
            q = page["id"]
            if localized(q):
                continue
            pairs = reachable(page["records"], keys[q])
            table.writerow(
                [
                    q,
                    page["request"]["search_query"][0]["q"],
                    " ".join(f"{a}+{b}" for a, b in pairs),
                    any(a == 1 for a, _ in pairs),
                    bool(pairs),
                ]
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path)
    parser.add_argument("--validation", action="store_true")
    args = parser.parse_args()
    audit(args.directory, args.validation)
