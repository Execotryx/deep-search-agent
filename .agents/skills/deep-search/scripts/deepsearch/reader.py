"""Arm-blind reader for typed observations. No access to uninspected records."""

from .contracts import dependence, readable, require

ORDER = ("unresolved_conflict", "limited", "inaccessible", "scope_exhausted", "no_progress", "budget")


def capture(records):
    sources, observations, facts, ids, refs = [], [], {}, {}, {}
    for op, name, status, data, stamp, _ in records:
        if op != "opens" or not data:
            continue
        sid = ids[name] = f"S{len(sources) + 1}"
        source = dict(data["source"], id=sid, accessed_at=stamp)
        sources.append(source)
        if not readable(source):
            continue
        refs[name] = set(data["refs"])
        for f in data["facts"]:
            oid = f"O{len(observations) + 1}"
            observations.append(
                dict(id=oid, source=sid, **{k: f[k] for k in ("position", "evidence", "conditions")})
            )
            facts[oid] = dict(
                f, name=name, version=source["version"], access=source["access"], refs=data["refs"]
            )
    return sources, observations, facts, ids, refs


def lineage(oid, f, originals, ids, refs, dimension):
    via = f.get("via", [])
    origin = f.get(dimension)
    path = [f["name"]]
    for hop in via:
        if hop not in refs or hop in path or hop not in refs[path[-1]]:
            origin = None
            break
        path.append(hop)
    if via and (path[-1], origin, f["value"]) not in originals:
        origin = None
    basis = "Origin unverified."
    if origin:
        basis = ("Cites the inspected record " if via else "Direct record of ") + origin + "."
    if f.get("dataset"):
        basis += " Dataset " + f["dataset"] + "."
    return dict(observation=oid, origin=origin, path=[ids[n] for n in path], basis=basis)


def assess(goal, facts, ids, refs, missing):
    kind = goal.get("kind", "fact")
    dim = goal.get("dimension", "origin")
    relevant = {
        oid: f
        for oid, f in facts.items()
        if f["topic"] == goal["topic"]
        and (not goal.get("version") or goal["version"] == f["version"])
        and (f["access"] != "abstract" or kind == "report")
        and (not goal.get("conditions") or goal["conditions"] == f["conditions"])
    }
    contexts = {(f["conditions"], f["version"]) for f in relevant.values()}
    ambiguous = len(contexts) > 1 and kind not in ("coverage", "report")
    if ambiguous:
        relevant = {}
    corrections = {
        f["replaces"]: (oid, f["date"])
        for oid, f in relevant.items()
        if f.get("replaces") and f.get("date") and f.get("applicable") is True
    }
    superseded = {oid: corrections[f["name"]] for oid, f in relevant.items() if f["name"] in corrections}
    current = {oid: f for oid, f in relevant.items() if oid not in superseded}
    originals = {(f["name"], f.get(dim), f["value"]) for f in current.values() if not f.get("via")}
    paths = [lineage(oid, f, originals, ids, refs, dim) for oid, f in current.items()]
    dep = dependence(paths)
    values = list(dict.fromkeys(f["value"] for f in current.values()))
    expected = goal.get("expected", next(iter(values), None))
    support = [oid for oid, f in current.items() if f["value"] == expected]
    contrary = [oid for oid in current if oid not in support]
    notes = [
        f"{date} correction {new} replaces {old} ({facts[old]['value']})."
        for old, (new, date) in superseded.items()
    ]
    verified = {p["origin"] for p in paths if p["origin"]}
    settled = bool(current) and (kind == "report" or bool(verified))
    if kind == "replication":
        settled = dep == "independent"
        notes.append(f"{len(verified)} verified distinct events in the requested dimension.")
    if kind == "coverage":
        universe = goal.get("members", [])
        checked = {f["value"] for f in current.values()}
        covered = bool(universe and goal.get("rule") and goal.get("index") in refs)
        settled = covered and set(universe) == checked
        absent = ", ".join(sorted(set(universe) - checked)) or "none"
        notes.append(
            f"Rule {goal.get('rule', 'unknown')}. Index {ids.get(goal.get('index'), 'unknown')}. "
            f"Checked {', '.join(sorted(checked)) or 'none'}. Missing {absent if covered else 'unknown universe'}."
        )
        support, contrary = list(current), []
    if ambiguous:
        notes.append("Versions or test conditions differ. Check matched observations.")
    if goal["topic"] == "isolated" and not current:
        notes.append("No comparison isolates caching or batching.")
    if goal.get("unavailable"):
        notes.append("Unavailable sets " + ", ".join(goal["unavailable"]) + ".")
    if missing:
        notes.extend("Unavailable method deep-search-" + m + "." for m in missing)
    if any(f.get("replaces") and f["replaces"] not in ids for f in current.values()):
        settled = False
        notes.append("The earlier record needs inspection.")
    if goal.get("pending"):
        notes.append("A correction or challenge remains unchecked.")
        settled = False
    if goal.get("freshness"):
        notes.append(
            "Current behavior requires a fresh source. Available versions "
            + ", ".join(goal["freshness"])
            + "."
        )
    if support and contrary:
        state = "conflicted"
    elif settled and not missing and not goal.get("freshness"):
        state = "supported" if support else "refuted"
    else:
        state = "unresolved"
    statement = goal["statement"]
    if values:
        if goal["topic"] == "joint":
            notes.insert(
                0,
                "With caching and batching changed together, runtime went from "
                + " / ".join(values)
                + ".",
            )
        else:
            notes.insert(0, "Recorded " + " / ".join(values) + ".")
    if not notes:
        notes.append("No applicable observation verified.")
    return dict(
        id=goal["id"],
        statement=statement,
        state=state,
        support=support,
        contrary=contrary,
        lineage=paths,
        dependence=dep,
        dimension="experimental run" if dim == "origin" else dim,
        assessment=" ".join(notes),
        next_check=goal["next"] if state in ("unresolved", "conflicted") else None,
    )


def read(goals, records, missing):
    sources, observations, facts, ids, refs = capture(records)
    claims = [assess(g, facts, ids, refs, missing[g["id"]]) for g in goals]
    return sources, observations, claims


def result(goals, records, missing, reasons):
    sources, observations, claims = read(goals, records, missing)
    gaps = []
    answer = []
    for c in claims:
        if c["next_check"]:
            gaps.append(f"{c['id']} {reasons[c['id']]}. {c['assessment']} {c['next_check']}")
        answer.append(f"{c['statement']} — {c['state']}. {c['assessment']} [{c['id']}]")
    stop = next((r for r in ORDER if r in reasons.values()), "sufficient")
    return dict(
        status="partial" if gaps else "complete",
        stop=stop,
        gaps=gaps,
        sources=sources,
        observations=observations,
        claims=claims,
        answer=("Partial. " if gaps else "") + " ".join(answer),
    )


def review(packet, goals, records, missing, reasons):
    """Rebuild attribution and prose from accepted captures, independently of candidate fields."""
    expected = result(goals, records, missing, reasons)
    require(all(packet[k] == v for k, v in expected.items()), "capture or support mismatch")
    for goal, claim in zip(goals, packet["claims"], strict=True):
        if claim["state"] == "supported" and goal.get("kind") == "replication":
            require(claim["dependence"] == "independent", "unverified replication")
