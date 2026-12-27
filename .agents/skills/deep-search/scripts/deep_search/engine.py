"""Deterministic frozen-source runner. The native skill handles open-ended prose."""

from __future__ import annotations

import re
import sqlite3
from datetime import UTC, datetime

from .contracts import (
    INELIGIBLE,
    Policy,
    Problem,
    dependence,
    normalize,
    require,
    validate,
)
from .ledger import Ledger, fingerprint
from .routing import (
    Corpus,
    Progress,
    load_method,
    priority,
    requested_methods,
    stop_reason,
    walk,
    words,
)


def clock():
    return datetime.now(UTC).isoformat()


def version_for(request):
    if request["as_of"]:
        return request["as_of"]
    match = re.search(r"\b(?:v|version\s+)(\d+(?:\.\d+)*)\b", request["question"], re.I)
    return "v" + match.group(1) if match else None


def collect(request, corpus, ledger, methods, adaptive):
    """The controller only sees public cards until a reservation commits."""
    limits = request["limits"]
    version = version_for(request)
    q = request["question"]
    order = list(corpus.cards)
    opened = {}
    records = []
    captures = []
    queries = set()
    progress = Progress()
    stops = set()
    pending = ["C1"]
    if "replication" in methods:
        pending.append("C2")
    failed = set()

    def remember(key, doc):
        captures.append(doc.copy())
        opened[key] = doc
        doc["id"] = f"S{len(records) + 1}"
        if doc["access"] in INELIGIBLE:
            stops.add("inaccessible")
        if doc.get("cites"):
            doc["target"] = corpus.lookup(doc["cites"], doc["version"])
        records.append(doc)

    # Reconstitute prior successful captures from the identical frozen input.
    for event in ledger.history():
        k = event["target"]
        if event["kind"] == "queries":
            queries.add(event["purpose"])
            if event["state"] == "ok":
                extra = {
                    "outcome": "",
                    "method": " replication independent measurement",
                    "challenge": " erratum correction contradiction",
                }[event["purpose"]]
                ranked = corpus.search(q + extra)
                require(fingerprint(ranked) == event["result"], "replay_mismatch")
                if adaptive or event["purpose"] == "outcome":
                    order = ranked
            else:
                stops.add("inaccessible")
        elif event["state"] in ("ok", "blocked"):
            doc = corpus.open(k)
            require(fingerprint(doc) == event["result"], "replay_mismatch")
            remember(k, doc)
        else:
            failed.add(k)
            stops.add("inaccessible")

    def remaining(kind):
        return limits[kind] - ledger.spent()[kind]

    def query(purpose, phrase, claim):
        queries.add(purpose)
        return ledger.dispatch(
            "queries", f"Q{len(queries)}", claim, purpose, lambda: corpus.search(phrase)
        )

    if (
        order
        and "outcome" not in queries
        and remaining("opens")
        and remaining("queries") > int("challenge" in methods)
    ):
        order = query("outcome", q, "C1")
    if (
        order
        and "challenge" in methods
        and remaining("queries")
        and remaining("opens")
        and "challenge" not in queries
    ):
        revised = query("challenge", q + " erratum correction contradiction", "C1")
        order = revised if adaptive else order

    while pending:
        candidates = priority(
            corpus.cards, order, opened | {key: {} for key in failed}, version, methods, adaptive
        )
        if not candidates:
            stops.add("scope_exhausted")
            break
        if not remaining("opens"):
            stops.add("budget")
            break
        claim = pending[0]
        if claim == "C2" and remaining("queries") and "method" not in queries:
            extra = query("method", q + " replication independent measurement", "C2")
            if adaptive:
                order = extra
                candidates = priority(
                    corpus.cards,
                    order,
                    opened | {key: {} for key in failed},
                    version,
                    methods,
                    adaptive,
                )
        k = candidates[0]
        card = corpus.cards[k]
        route = (
            "identity"
            if version and card.version != version
            else "challenge"
            if card.role == "correction"
            else "coverage"
            if card.role == "registry"
            else "replication"
            if claim == "C2" and card.role == "primary"
            else "origin"
            if card.role == "summary"
            else "direct"
        )
        before = {r.get("origin") for r in records if r.get("origin")}
        seen_values = {(r.get("conditions"), r.get("value")) for r in records}
        doc = ledger.dispatch("opens", k, claim, route, lambda key=k: corpus.open(key))
        remember(k, doc)
        eligible = doc["access"] not in INELIGIBLE and (not version or card.version == version)
        new = eligible and (
            (doc.get("origin") and doc["origin"] not in before)
            or (doc.get("value") and (doc.get("conditions"), doc.get("value")) not in seen_values)
            or doc.get("target") in candidates[1:]
            or doc.get("supersedes")
            or doc.get("universe")
            or doc.get("members")
        )
        if progress.observe(claim, route, new):
            stops.add("no_progress")
            pending.pop(0)
        elif eligible and claim == "C1" and doc.get("origin") and "replication" in methods:
            pending.pop(0)
        elif (
            eligible
            and card.role == "primary"
            and doc.get("value")
            and doc["value"] in doc["content"]
            and words(q) & words(doc["content"])
            and version
            and set(methods) <= {"identity", "origin"}
            and not any(
                corpus.cards[j].version == version
                and corpus.cards[j].role in ("primary", "correction")
                for j in candidates[1:]
            )
        ):
            break
    if len(opened) + len(failed) == len(order):
        stops.add("scope_exhausted")
    return records, stops, captures


def timing(text):
    """Return observed durations for an explicitly joint before/after contrast."""
    if not re.search(
        r"(?i)caching off,\s*batching off.*caching on,\s*batching on|both off.*both on", text
    ):
        return None
    periods = re.findall(r"\b(\d+(?:\.\d+)?)\s*(?:s|seconds)\b", text)
    return periods if len(periods) == 2 else None


def synthesize(req, records, methods, gaps, stops):
    """Work solely from permitted opens. Do not infer copying from domain counts."""
    question = req["question"]
    target = version_for(req)
    eligible = [
        {**r, **part}
        for r in records
        if r["access"] not in INELIGIBLE
        for part in r.get("passages", [{}])
    ]
    # A document-level link cannot identify a specific observation in a multi-passage target.
    by_key = {(r["locator"], r["version"]): r for r in eligible if "passages" not in r}
    origins = {(d["origin"], d["version"]): d for d in eligible if d.get("origin")}
    for doc in eligible:
        if not doc.get("origin") and not doc.get("cites"):
            ids = set(re.findall(r"\bE\d+\b", doc["content"])) & {
                key for key, version in origins if version == doc["version"]
            }
            if len(ids) == 1:
                root = origins[next(iter(ids)), doc["version"]]
                doc["cites"] = root["locator"]
    observations = []
    claims = []
    lines = []
    valid = {}
    changes = set()
    revisions = []
    for doc in eligible:
        oid = "O" + str(len(observations) + 1)
        observations.append(
            {
                "id": oid,
                "source": doc["id"],
                "position": doc["position"],
                "evidence": doc["content"],
                "conditions": doc.get("conditions", "As recorded in " + doc["version"]),
            }
        )
        if target and doc["version"] != target:
            continue
        valid[oid] = doc
    for oid, doc in valid.items():
        old = doc.get("supersedes")
        if not old:
            continue
        earlier = next(
            (k for k, d in valid.items() if d["locator"] == old and d["version"] == doc["version"]),
            None,
        )
        if (
            earlier
            and earlier != oid
            and doc.get("role") == "correction"
            and doc.get("conditions")
            and valid[earlier].get("conditions") == doc["conditions"]
            and all(d.get("value") and d["value"] in d["content"] for d in (valid[earlier], doc))
        ):
            changes.add(earlier)
            revisions.append((earlier, oid))
        else:
            gaps.append("Verify whether the correction applies to the earlier record.")
    active = {key: d for key, d in valid.items() if key not in changes}
    if any(d["access"] == "abstract" for d in active.values()) and not re.search(
        "abstract", question, re.I
    ):
        gaps.append(
            "Only the abstract's reported result can be attributed. Verify the requested detail in the full text."
        )
    if not active and "inaccessible" in stops:
        gaps.append("The identified source could not be read.")
    if "budget" in stops and not records:
        gaps.append("No open was available within the retrieval budget.")
    if re.search(r"\b(latest|today|current)\b", question, re.I):
        gaps.append("Only frozen material was inspected. Verify the current version.")
        stops.add("limited")
    if target and not active:
        gaps.append("No applicable record for the requested cutoff or version.")
        stops.add("limited")
    if any(k in changes for _, k in revisions):
        gaps.append("Check the full correction history.")

    def add(
        statement,
        links,
        state="supported",
        contrary=(),
        note="",
        next_check=None,
        dimension="experimental run",
    ):
        lineage = []
        for oid in [*links, *contrary]:
            doc = valid[oid]
            path, root = walk(doc, by_key)
            if dimension == "dataset":
                root = origins[(root, doc["version"])].get("dataset") if root else None
            detail = "No verified origin in the accessible records."
            if root:
                detail = f"{dimension.capitalize()} {root} at {path[-1]}."
                if dimension == "experimental run":
                    dataset = origins[(root, doc["version"])].get("dataset")
                    if dataset:
                        detail += f" Dataset {dataset}."
            lineage.append(dict(observation=oid, origin=root, path=path, basis=detail))
        dep = dependence(edge["origin"] for edge in lineage)
        cid = "C" + str(len(claims) + 1)
        if state in ("unresolved", "conflicted"):
            gaps.append(note)
            if state == "conflicted":
                stops.add("unresolved_conflict")
        claims.append(
            dict(
                id=cid,
                statement=statement,
                state=state,
                support=list(links),
                contrary=list(contrary),
                lineage=lineage,
                dependence=dep,
                dimension=dimension,
                assessment=note or "Based on the cited version and conditions.",
                next_check=next_check,
            )
        )
        prefix = {
            "supported": "",
            "unresolved": "Unresolved — ",
            "conflicted": "Conflicting evidence — ",
        }[state]
        lines.append(f"{prefix}{statement.rstrip('.')} [{cid}].")
        return dep

    runs = {}
    for oid, d in active.items():
        _, event = walk(d, by_key)
        if event and origins.get((event, d["version"])) in active.values():
            runs.setdefault((event, d["version"]), []).append(oid)
    contrasts = [(eid, timing(origins[eid]["content"])) for eid in runs if eid in origins]
    contrasts = [(eid, values) for eid, values in contrasts if values]
    # Restrict literal conclusions to the requested subject. Unknown prose stays partial.
    subject = words(question) - set(
        "independent independently replication replicated replicate corroborated corroboration reproduce reproduced dataset datasets data observations result results corrected correction corrected erratum disputed conflict reported record records value measurement measured only were its same v1 v2 v3 number about".split()
    )
    subject = {x for x in subject if not re.fullmatch(r"v\d+", x)}

    def relevant(d):
        return not subject or bool(
            subject
            & words(d.get("content", "") + " " + d.get("conditions", "") + " " + d.get("title", ""))
        )

    if "coverage" in methods:
        found = [
            k for k, d in active.items() if relevant(d) and ("members" in d or "universe" in d)
        ]
        members = {
            x for k in found for x in active[k].get("members", []) if x in active[k]["content"]
        }
        refs = [
            active[k]
            for k in found
            if active[k].get("role") == "registry"
            and active[k].get("criteria")
            and "universe" in active[k]
            and all(x in active[k]["content"] for x in active[k]["universe"])
        ]
        universe = [set(d["universe"]) for d in refs]
        if (
            universe
            and all(u == members for u in universe)
            and members
            and len({(d["criteria"], d["version"]) for d in refs}) == 1
        ):
            add(
                "Verified members: " + ", ".join(sorted(members)),
                found,
                note="Coverage checked against the registry for " + refs[0]["criteria"] + ".",
                dimension="registry",
            )
        else:
            missing = {x for k in found for x in active[k].get("universe", [])} - members
            note = "Membership or denominator remains unverified."
            if missing:
                note += " Missing entries to check: " + ", ".join(sorted(missing)) + "."
            if not refs:
                stops.add("limited")
            add(
                "Located members: " + (", ".join(sorted(members)) or "none confirmed"),
                found,
                "unresolved",
                note=note,
                next_check="Check the registry and reconcile missing entries.",
                dimension="registry",
            )
    elif contrasts and re.search("cach|batch|time|speed|latency|change|timing", question, re.I):
        for eid, (a, b) in contrasts:
            add(
                f"With caching and batching changed together, runtime went from {a} s to {b} s",
                runs[eid],
                note="A joint comparison. Accounts of the same experiment count once.",
            )
        if re.search(r"\balone\b|\bsolely\b|\bcaus", question, re.I):
            add(
                "The individual effect cannot be assigned from the combined change",
                [],
                "unresolved",
                note="The joint measurements do not identify a single cause.",
                next_check="Measure caching only and batching only on the same workload.",
            )
    elif active:
        # Structured values are exact quotations, limited to a comparable scope.
        direct = {
            k: d
            for k, d in active.items()
            if relevant(d) and d.get("value") and d["value"] in d["content"]
        }
        if direct:
            first = next(iter(direct.values()))
            if all(d.get("cites") and not walk(d, by_key)[1] for d in direct.values()):
                gaps.append(
                    "Only derivative records were accessible. Check the original measurement."
                )
            comparable = {
                k: d
                for k, d in direct.items()
                if (d.get("conditions"), d["version"])
                == (first.get("conditions"), first["version"])
            }
            yes = [k for k, d in comparable.items() if d["value"] == first["value"]]
            no = [k for k in comparable if k not in yes]
            statement = "The record reports " + first["value"] + " (" + first["version"] + ")"
            for old, new in revisions:
                if new in direct:
                    add(
                        "The earlier figure of "
                        + valid[old]["value"]
                        + " was corrected to "
                        + valid[new]["value"]
                        + " in "
                        + valid[new]["version"],
                        [old, new],
                        note="Same version and measurement conditions.",
                    )
            if no:
                alternatives = ", ".join(sorted({comparable[k]["value"] for k in no}))
                add(
                    statement + " while other records report " + alternatives,
                    yes,
                    "conflicted",
                    no,
                    "Applicable records disagree.",
                    "Check the original and any corrections.",
                )
            else:
                add(
                    statement,
                    yes,
                    note="Correction applied." if changes else "Quoted from the applicable record.",
                )
            if len(comparable) != len(direct):
                gaps.append("Different versions or conditions require a separate comparison.")
        else:
            # Quote only directly relevant text. Free-form interpretation stays with the host.
            match = [k for k, d in active.items() if words(question) & words(d["content"])]
            if match:
                key = match[0]
                text = active[key]["content"][:220].replace("[", "(").replace("]", ")")
                add("The source reports “" + text + "” (" + active[key]["version"] + ")", [key])
                gaps.append("A passage was located. Check its meaning against the question.")
    if (
        "replication" in methods
        and "origin" in methods
        and re.search(r"independen|replic|reproduc|corroborat", question, re.I)
    ):
        dataset = bool(re.search("dataset", question, re.I))
        dimension = "dataset" if dataset else "experimental run"
        roots = [origins[e] for e in runs if e in origins]
        ids = {x.get("dataset") if dataset else x.get("origin") for x in roots} - {None}
        matched = len({(x.get("conditions"), x.get("value"), x["version"]) for x in roots}) == 1
        independent = (
            len(ids) > 1
            and matched
            and all(
                relevant(d)
                and d.get("conditions")
                and d.get("value")
                and d["value"] in d["content"]
                and d["access"] == "full"
                and (not dataset or d.get("dataset"))
                for d in roots
            )
        )
        links = [
            k
            for k, d in active.items()
            if walk(d, by_key)[1] and (walk(d, by_key)[1], d["version"]) in runs
        ]
        if independent:
            add(
                f"Independent observations are documented by {dimension}",
                links,
                dimension=dimension,
                note="Distinct records with matching reported conditions. Other dimensions may be shared.",
            )
        else:
            add(
                "Independent replication is unresolved",
                links,
                "unresolved",
                dimension=dimension,
                note="Distinct, comparable origins were not established.",
                next_check="Seek a separately measured result and compare the methods.",
            )
    if (
        "replication" in methods
        and not contrasts
        and re.search(r"\balone\b|\bsolely\b|\bcaus", question, re.I)
    ):
        gaps.append("An isolated comparison is needed to attribute this effect.")
    if not claims:
        gaps.append("No applicable observation established the answer.")
    if gaps and not any(c["state"] in ("unresolved", "conflicted") for c in claims):
        add(
            "The requested conclusion remains open",
            [],
            "unresolved",
            note=gaps[0],
            next_check="Check an authorized primary source for the outstanding question.",
        )
    return claims, observations, list(dict.fromkeys(gaps)), " ".join(lines)


def run(
    request, dataset, db, *, owner="local", policy=None, resume=None, adaptive=True, skill_root=None
):
    """Run on a supplied immutable corpus. Never contact an external service."""
    policy = policy or Policy((dataset["scope"],))
    allowed = (dataset["scope"],) if dataset["scope"] in policy.allowed else ()
    policy = Policy(allowed, policy.protected, policy.disclose)
    req, excluded = normalize(request, policy)
    require(load_method("entry", skill_root), "entry_unavailable")
    chosen = requested_methods(req["question"], req["as_of"])
    loaded = [m for m in chosen if load_method(m, skill_root)]
    gaps = ["Missing bundled method deep-search-" + m + "." for m in chosen if m not in loaded]
    if excluded or not req["scope"]:
        gaps.append(
            "One or more requested source sets are unavailable."
            if excluded
            else "No sources were permitted."
        )
    ledger = Ledger(db, owner)
    try:
        binding = [
            req,
            dataset,
            policy.allowed,
            policy.protected,
            policy.disclose,
            adaptive,
            loaded,
        ]
        rid = ledger.start(binding, req["limits"], resume)
        try:
            corpus = Corpus(dataset, req["scope"], policy)
            records, stops, captures = collect(req, corpus, ledger, loaded, adaptive)
            if gaps:
                stops.add("limited")
            if any(row["state"] == "interrupted" for row in ledger.history()):
                gaps.append(
                    "An interrupted attempt remains charged. Recheck the missing observation if authorized."
                )
            claims, observations, gaps, answer = synthesize(req, records, loaded, gaps, stops)
            now = clock()
            sources = [
                dict(
                    {k: d[k] for k in ("id", "locator", "version", "access", "capture")},
                    accessed_at=now,
                )
                for d in records
            ]
            status = "partial" if gaps else "complete"
            packet = dict(
                version=1,
                run_id=rid,
                question=req["question"],
                as_of=req["as_of"],
                scope=req["scope"],
                mode="local",
                accounting="enforced",
                limits=req["limits"],
                spent=ledger.spent(),
                methods=["deep-search-" + m for m in loaded],
                status=status,
                stop=stop_reason(stops) if gaps else "sufficient",
                answer=answer,
                sources=sources,
                observations=observations,
                claims=claims,
                gaps=gaps,
            )
            validate(
                packet,
                request=req,
                policy=policy,
                run_id=rid,
                spent=ledger.spent(),
                captures={(d["locator"], d["version"]): d for d in records},
            )
            ledger.finish(status, packet, binding=binding, captures=captures)
            return packet
        except BaseException as exc:
            status = (
                "cancelled"
                if isinstance(exc, KeyboardInterrupt)
                else "invalid"
                if isinstance(exc, Problem)
                else "failed"
            )
            try:
                ledger.finish(status)
            except (Problem, sqlite3.Error):
                pass
            raise
    finally:
        ledger.close()
