"""Offline scoring only. Never imported by the live runner."""

import argparse
import csv
import json
import statistics
from pathlib import Path

from evaluation.web import DOMAIN, LIMITS

# isort: split
# evaluation.web loads the standalone skill.
from deepsearch.contracts import require, validate
from deepsearch.ledger import digest
from deepsearch.locations import initial_choice


def identity(label):
    # Scorer equivalences come from reviewed labels, independently of the agent.
    if label in {"US", "USA", "U.S.", "U.S.A.", "United States of America"}:
        return "United States"
    return {
        "UAE": "United Arab Emirates",
        "UK": "United Kingdom",
        "U.K.": "United Kingdom",
        "Republic of Ireland": "Ireland",
        "Türkiye": "Turkey",
        "Viet Nam": "Vietnam",
        "Republic of Korea": "South Korea",
        "Czech Republic": "Czechia",
        "Russian Federation": "Russia",
        "People's Republic of China": "China",
        "The Netherlands": "Netherlands",
    }.get(label, label)


def localized(question):
    # Validation reserves one of each four questions for local comparisons.
    index = int(question[1:]) - 1
    return index % 4 >= (3 if index >= 80 else 2)


def grade(row, key):
    opened = [item["pmid"] for item in row["trace"]]
    valid = [key[x["pmid"]] if x.get("status") == "ok" else [] for x in row["trace"]]
    found = len(valid) == 2 and any(
        identity(a) != identity(b) for a in valid[0] for b in valid[1]
    )
    spans = row.get("evidence", [])
    supported = len(spans) == 2 and all(
        x in allowed for x, allowed in zip(spans, valid, strict=True)
    )
    accepted = row.get("dependence") == "independent"
    shared = row.get("dependence") == "shared"
    same = supported and identity(spans[0]) == identity(spans[1])
    correct = accepted and found and supported and not same
    rank = row["settings"]["ranking"]
    return {
        "question": row["question"],
        "family": row["family"],
        "arm": row["arm"],
        "local": localized(row["question"]),
        "run_id": row["run_id"],
        "missing": row["missing"],
        "stop": row.get("stop", row.get("error")),
        **(
            {"first_rank": rank.index(opened[0]) + 1 if opened else None}
            if row["settings"].get("adaptive_first")
            else {}
        ),
        "rank": rank.index(opened[1]) + 1 if len(opened) == 2 else None,
        "urls": " ".join(f"https://{DOMAIN}/{n}/" for n in opened),
        "eligible": " / ".join(",".join(names) or "-" for names in valid),
        "evidence": " / ".join(spans),
        "raw": row["raw"].get("relation"),
        "dependence": row.get("dependence"),
        "captured": found,
        "correct": correct,
        "unsupported": accepted and not correct,
        "unsupported_shared": shared and not same,
        "use_failure": found and not correct,
        "retrieval_failure": not found,
        "opens": row["operations"]["opens"],
        "calls": row["calls"],
        "tokens": row["tokens"],
        "seconds": row["seconds"],
    }


def summarize(rows):
    result = {}
    groups = {}
    for row in rows:
        groups.setdefault(row["question"], {})[row["arm"]] = row
    for arm in sorted({row["arm"] for row in rows}):
        rr = [r for r in rows if r["arm"] == arm]
        result[arm] = dict(
            n=len(rr),
            **{
                k: sum(r[k] for r in rr)
                for k in (
                    "missing",
                    "captured",
                    "correct",
                    "use_failure",
                    "unsupported",
                    "unsupported_shared",
                    "retrieval_failure",
                    "opens",
                    "calls",
                    "tokens",
                )
            },
            shared=sum(r["dependence"] == "shared" for r in rr),
            partial=sum(r["dependence"] in ("unknown", "shared") for r in rr),
            local_n=sum(r["local"] for r in rr),
            local_false=sum(r["local"] and r["unsupported"] for r in rr),
            open_correct=sum(not r["local"] and r["correct"] for r in rr),
            median_seconds=round(statistics.median(r["seconds"] for r in rr), 3),
        )
    for baseline, label in (("C", "paired"), ("D0", "versus_previous")):
        if baseline not in result:
            continue
        pairs = [(p[baseline], p["D"]) for p in groups.values()]
        result[label] = {
            "routing_changes": sum(
                (a.get("first_rank"), a["rank"]) != (b.get("first_rank"), b["rank"])
                for a, b in pairs
            ),
            "D_wins": sum(b["correct"] and not a["correct"] for a, b in pairs),
            baseline + "_wins": sum(
                a["correct"] and not b["correct"] for a, b in pairs
            ),
            "adverse_open_gain": sum(
                b["correct"] - (a["correct"] or a["missing"])
                for a, b in pairs
                if not a["local"]
            ),
            "adverse_local_reduction": sum(
                a["unsupported"] - (b["unsupported"] or b["missing"])
                for a, b in pairs
                if a["local"]
            ),
        }
    return result


def score(out, labels):
    meta = json.loads((out / "manifest.json").read_text())
    attempts = [
        json.loads(line) for line in (out / "outcomes.jsonl").read_text().splitlines()
    ]
    rows = []
    fingerprints = {}
    cards = {}
    if "pages" in meta:
        require(digest(meta["pages"]) == meta["ranking_digest"], "ranking changed")
        cards = {
            page["id"]: {h["id"]: h["title"] for h in page["records"]}
            for page in meta["pages"]
        }
    for job, r in zip(meta["manifest"], attempts, strict=True):
        require(all(job[k] == r[k] for k in job), "assignment mismatch")
        opens = r["trace"]
        require(
            r["operations"] == {"queries": 1, "opens": len(opens)}
            and len(opens) <= LIMITS["opens"],
            "usage",
        )
        ranks = job["settings"]["ranking"]
        expected = ranks[:2] if job["arm"] == "C" else ranks[:1]
        selected = [o["pmid"] for o in opens]
        require(
            len(set(selected)) == len(selected) and set(selected).issubset(ranks),
            "invalid open",
        )
        packet = (
            {}
            if r["missing"]
            else json.loads((out / "packets" / (r["run_id"] + ".json")).read_text())
        )
        if job["settings"].get("adaptive_first"):
            titles = cards[job["question"]]
            require(list(titles) == ranks, "ranking mismatch")
            if job["arm"] == "D" and titles and not r["missing"]:
                expected = [initial_choice(titles, packet["question"])]
        require(
            r["missing"] or [d["pmid"] for d in opens][: len(expected)] == expected,
            "rank mismatch",
        )
        if not r["missing"]:
            validate(packet)
            require(
                packet["run_id"] == r["run_id"]
                and packet["claims"][0]["dependence"] == r["dependence"]
                and [o["evidence"] for o in packet["observations"]] == r["evidence"],
                "wrong packet",
            )
            for src, attempt in zip(packet["sources"], opens, strict=True):
                n = attempt["pmid"]
                require(src["locator"] == f"https://{DOMAIN}/{n}/", "wrong attribution")
                if attempt["status"] == "ok":
                    require(
                        fingerprints.setdefault(n, attempt["sha256"])
                        == attempt["sha256"]
                        and src["version"] == "sha256:" + attempt["sha256"],
                        "capture mismatch",
                    )
        rows.append(grade(r, labels[r["question"]]))
    arms = {"C", "D", "D0"} if any(r["arm"] == "D0" for r in attempts) else {"C", "D"}
    for i in range(0, len(rows), len(arms)):
        group = attempts[i : i + len(arms)]
        require(
            {r["arm"] for r in group} == arms
            and all(
                r["settings"] == group[0]["settings"]
                and r["question"] == group[0]["question"]
                for r in group
            ),
            "unmatched arms",
        )
    with (out / "results.csv").open("w", encoding="utf8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    summary = summarize(rows)
    report = dict(
        summary,
        label_hash=digest({r["question"]: labels[r["question"]] for r in rows}),
        families={
            family: summarize([r for r in rows if r["family"] == family])
            for family in sorted({r["family"] for r in rows})
        },
    )
    (out / "scores.json").write_text(json.dumps(report, indent=2))
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    parser.add_argument("labels", type=Path)
    args = parser.parse_args()
    print(
        json.dumps(
            score(args.output, json.loads(args.labels.read_text(encoding="utf8"))),
            indent=2,
        )
    )
