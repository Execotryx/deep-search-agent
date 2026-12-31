"""Controlled search. The router sees cards, query hits and permitted captures only."""

import re
import sqlite3
from copy import deepcopy
from pathlib import Path

from .abstracts import pair_result, passages
from .contracts import Diagnostic, disclose, load_method, render, request, require
from .frozen import Frozen
from .ledger import Ledger
from .locations import initial_choice
from .reader import read, result, review


def prepare(req, plans, cards, allowed):
    goals, methods, missing = [], [], {}
    for i, plan in enumerate(plans, 1):
        g = dict(plan, id=f"C{i}")
        needed = list(g.get("methods", ["origin"]))
        g["unavailable"] = [s for s in req.get("scope", []) if s != allowed]
        if g.get("kind") == "replication":
            needed += ["origin", "replication"]
        if g.get("kind") == "coverage":
            needed.append("coverage")
        if g.get("dispute") or any(c["correction"] and c["listed"] is not False for c in cards.values()):
            needed.append("challenge")
            g["dispute"] = True
        if (
            req.get("as_of")
            or g.get("version")
            or re.search(r"\b(today|current|latest|now)\b", req["question"], re.I)
        ):
            needed.append("identity")
            if req.get("as_of"):
                g["version"] = req["as_of"]
            if not g.get("version") or not any(c["version"] == g["version"] for c in cards.values()):
                g["freshness"] = sorted({c["version"] for c in cards.values() if c["version"]}) or [
                    "unknown"
                ]
        absent = missing[g["id"]] = []
        for name in dict.fromkeys(needed):
            loaded = load_method(name)
            if not loaded:
                absent.append(name)
            elif loaded not in methods:
                methods.append(loaded)
        goals.append(g)
    return goals, methods, missing


def stalled(goal, records):
    """Track changes to this claim, collapsing retries and copies of known events."""
    empty, events, originals = set(), set(), set()
    for op, target, _, data, _, cid in records:
        if op == "queries" and cid == goal["id"]:
            empty.add(target)
        if not data:
            continue
        progress = False
        if op == "opens":
            if goal.get("version") and data["source"]["version"] != goal["version"]:
                continue
            for fact in data["facts"]:
                if fact["topic"] != goal["topic"]:
                    continue
                event = (fact.get("origin"), fact["value"])
                if event not in events or (not fact.get("via") and event not in originals):
                    progress = True
                events.add(event)
                if not fact.get("via"):
                    originals.add(event)
        if progress:
            empty.clear()

    return len(empty) >= 2


def choose(
    goals, claims, missing, records, cards, routes, exhaustive, scope, remaining, adaptive, adviser=None, *, title_first=False
):
    visited = {n for op, n, *_ in records if op == "opens"}
    queried = {n for op, n, *_ in records if op == "queries"}
    known = {n for n, c in cards.items() if c["listed"] is not False}
    refs = set()
    for op, _, _, data, _, _ in records:
        if data:
            if op == "queries":
                known.update(data)
            else:
                refs.update(data["refs"])
    known.update(refs)
    reasons = {}
    unseen = known - visited
    pairs = sorted(
        zip(goals, claims),
        key=lambda p: (
            not (p[0].get("dispute") or p[1]["state"] == "conflicted"),
            p[0].get("optional", False),
        ),
    )
    for g, c in pairs:
        cid = g["id"]
        disputed = g.get("dispute") or c["state"] == "conflicted"
        pending = [
            n
            for n in cards
            if n in unseen and (not g.get("version") or cards[n]["version"] == g["version"])
        ]
        challenge = disputed and "challenge" in routes and "challenge" not in queried
        inaccessible = any(
            status in ("blocked", "metadata", "failed", "interrupted") and label == cid
            for _, _, status, _, _, label in records
        )
        if not c["next_check"] and not (challenge or (disputed and (pending or inaccessible))):
            continue
        if not scope or missing[cid] or g.get("freshness"):
            reasons[cid] = "unresolved_conflict" if c["state"] == "conflicted" else "limited"
            continue
        if challenge and remaining["queries"]:
            return ("queries", cid, "challenge", "challenge"), {}
        stuck = stalled(g, records) and not pending
        if pending and remaining["opens"]:
            suggestion = None
            if adaptive and title_first and not records and g.get("dimension") == "study country":
                suggestion = initial_choice(
                    {n: cards[n].get("title", "") for n in pending}, g["statement"]
                )
            if adviser is not None and len(records) == 1 and records[0][2] == "ok" and len(pending) > 1:
                suggestion = adviser(
                    passages(records)[0], {n: cards[n].get("title", "") for n in pending}
                )
                require(suggestion in pending, "invalid source selection")
            if adaptive:

                def rank(n):
                    card = cards[n]
                    return (
                        not (disputed and card["correction"]),
                        card["topic"] not in (None, g["topic"]),
                        not card["primary"],
                        n not in refs,
                        n != suggestion,
                    )

                first = min(pending, key=rank)
            else:
                first = pending[0]
            purpose = (
                "challenge" if disputed else "coverage" if g.get("kind") == "coverage" else "origin"
            )
            return ("opens", cid, purpose, first), {}
        available = [r for r in routes if r not in queried and (r != "challenge" or disputed)]
        if available and remaining["queries"] and not stuck and (remaining["opens"] or not pending):
            return (
                "queries",
                cid,
                "replication" if g.get("kind") == "replication" else "origin",
                available[0],
            ), {}
        if not c["next_check"]:
            # The known challenge was not inspected. Keep the claim open on the final read.
            g["pending"] = True
        if c["state"] == "conflicted":
            reasons[cid] = "unresolved_conflict"
        elif g.get("kind") == "coverage" and not (g.get("members") and g.get("index") and g.get("rule")):
            reasons[cid] = "limited"
        elif inaccessible:
            reasons[cid] = "inaccessible"
        elif exhaustive and len(visited) == len(cards):
            reasons[cid] = "scope_exhausted"
        elif stuck:
            reasons[cid] = "no_progress"
        elif pending or available or challenge or any(r[2] == "interrupted" for r in records):
            reasons[cid] = "budget"
        else:
            reasons[cid] = "limited"
    return None, reasons


def investigate(
    value,
    corpus,
    plans,
    directory: Path,
    owner,
    *,
    resume=None,
    adaptive=True,
    forbidden=(),
    disclose_result=True,
    provider=None,
    pair_reader=None,
):
    req = request(value)
    require(plans, "missing claim criteria")
    scope = [corpus["scope"]] if corpus["scope"] in req.get("scope", [corpus["scope"]]) else []
    adapter = Frozen(corpus, scope)
    goals, methods, missing = prepare(req, plans, adapter.cards, corpus["scope"])
    header = dict(
        version=1, question=req["question"], as_of=req.get("as_of"), scope=scope, methods=methods
    )
    forbidden = tuple(forbidden)
    inputs = [req, adapter.revision, goals, methods, scope, adaptive, forbidden, disclose_result]
    if pair_reader is not None:
        require(
            len(goals) == 1
            and goals[0].get("kind") == "replication"
            and req["limits"] == {"queries": 0, "opens": 2}
            and not resume,
            "pair reader requires a fresh two-open run",
        )
        require(not forbidden and disclose_result, "pair reader requires public inputs")
        inputs.append(pair_reader.revision)
    journal = Ledger(directory, owner, inputs, req["limits"], resume)
    try:
        disclose(header, forbidden, disclose_result)
        history = journal.history()
        records = adapter.replay(history) if history else []
        while True:
            spent = journal.spent()
            remaining = {k: n - spent[k] for k, n in req["limits"].items()}
            _, _, claims = read(goals, records, missing)
            for claim in claims:
                if claim["state"] == "conflicted" and "deep-search-challenge" not in methods:
                    method = load_method("challenge")
                    if method:
                        methods.append(method)
                    elif "challenge" not in missing[claim["id"]]:
                        missing[claim["id"]].append("challenge")
            action, reasons = choose(
                goals,
                claims,
                missing,
                records,
                adapter.cards,
                list(adapter.routes),
                adapter.exhaustive,
                scope,
                remaining,
                adaptive,
                pair_reader.select if pair_reader is not None else None,
                title_first=pair_reader is not None,
            )
            if not action:
                break
            op, cid, purpose, target = action
            records.append(
                journal.dispatch(
                    op, cid, purpose, target, adapter.open if op == "opens" else adapter.query
                )
            )
        verdict = None
        if pair_reader is not None and len(records) == 2:
            texts = passages(records)
            if len(texts) == 2:
                verdict = pair_reader.read(texts)

        def findings(captures):
            if verdict is not None:
                return pair_result(
                    goals[0], captures, verdict, reasons["C1"],
                    wording=getattr(pair_reader, "wording", None),
                )
            return result(goals, captures, missing, reasons)

        packet = dict(
            header,
            run_id=journal.run,
            limits=req["limits"],
            spent=spent,
            mode="local",
            accounting="enforced",
            **findings(records),
        )
        if provider:
            packet = provider(deepcopy(packet))
        require(isinstance(packet, dict), "invalid final object")

        def verify(candidate):
            replay = adapter.replay(journal.history())
            if verdict is None:
                review(candidate, goals, replay, missing, reasons)
            else:
                require(
                    all(candidate[k] == v for k, v in findings(replay).items()), "model capture mismatch"
                )

        output = {
            "packet": packet,
            "answer": render(packet, req["output"] == "detailed"),
            "validation": "model interpretation, spans checked only"
            if verdict is not None
            else "checked against frozen observations",
        }
        disclose(output, forbidden)
        journal.finish(packet, header, verify)
        return output
    except Diagnostic as error:
        journal.fail(error.status)
        raise
    except KeyboardInterrupt:
        journal.fail("cancelled")
        raise Diagnostic("cancelled", "cancelled") from None
    except (sqlite3.Error, OSError):
        raise
    except Exception:
        journal.fail("failed")
        raise Diagnostic("controlled run failed", "failed") from None
    finally:
        journal.db.close()
