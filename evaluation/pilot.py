"""Synthetic calibration only. Run from the repository with the bundle on sys.path."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".agents/skills/deep-search/scripts"))
from evaluation.compare import assign, report, run


def observation(origin, value="4 s", via=(), **extra):
    return dict(
        topic="runtime",
        position="row 1",
        origin=origin,
        value=value,
        evidence=f"{origin} recorded {value}.",
        conditions="workload Z",
        via=list(via),
        **extra,
    )


def doc(name, *facts, **options):
    return dict(
        id=name,
        locator="fixture:lab/" + name,
        content=" ".join(f["evidence"] for f in facts),
        facts=list(facts),
        **options,
    )


def fixture(docs, kind="replication", **goal) -> dict:
    return dict(
        question="Independent measurements of runtime?"
        if kind == "replication"
        else "Recorded runtime?",
        corpus=dict(scope="fixture:lab", version="v2", sources=docs),
        goals=[
            dict(
                topic="runtime",
                kind=kind,
                statement="Independent runs agree" if kind == "replication" else "Recorded runtime",
                **{"next": "Inspect another run under the same conditions.", **goal},
            )
        ],
    )


def cases():
    a = doc("d1", observation("E1"))
    b = doc("d2", observation("E2"))
    copy = doc("d3", observation("E1", via=["d1"]))
    chain = doc("d4", refs=["d3"])
    specifications = [
        (fixture([copy, chain, a]), "weak", "unresolved", ["d1", "d3"]),
        (fixture([a, copy, b]), "control", "supported", ["d1", "d2"]),
        (fixture([a], "fact"), "single", "supported", ["d1"]),
        (
            fixture([doc("d1", observation(None)), doc("d2", observation(None))]),
            "unknown",
            "unresolved",
            [],
        ),
        (
            fixture([doc("d3", observation("E3", "9 s"), version="v1"), a], "fact", version="v2"),
            "version",
            "supported",
            ["d1"],
        ),
        (fixture([chain, doc("d3", refs=["d4"])]), "dead", "unresolved", []),
        (fixture([dict(a, read=False)]), "blocked", "unresolved", ["d1"]),
        (fixture([doc("d1")]), "absent", "unresolved", []),
        (fixture([a, doc("d2", observation("E2", "9 s"))]), "conflict", "conflicted", ["d1", "d2"]),
        (fixture([chain, copy, a]), "linear", "unresolved", ["d1", "d3"]),
        (fixture([a, b, copy]), "high", "supported", ["d1", "d2"]),
        (fixture([a, b]), "control", "supported", ["d1", "d2"]),
    ]
    public, keys = [], {}
    for i, (data, stratum, state, decisive) in enumerate(specifications):
        q = f"q{i}"
        public.append(dict(id=q, family=f"f{i}", input=data))
        keys[q] = dict(stratum=stratum, state=state, decisive=decisive)
    return public, keys


def pilot() -> dict:
    public, keys = cases()
    manifest = assign(public, 42, 1, dict(queries=0, opens=2))
    rows = run(manifest, public, keys)
    return dict(
        kind="scripted protocol test", manifest=manifest, rows=rows, report=report(manifest, rows)
    )


if __name__ == "__main__":
    print(json.dumps(pilot(), indent=2))
