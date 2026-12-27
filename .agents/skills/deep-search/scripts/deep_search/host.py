"""Advisory guardrails for one native Codex turn. No network client or transcript store."""

from __future__ import annotations

import re

from .contracts import Problem, normalize, require, validate
from .ledger import fingerprint


def prepare(request, policy):
    req, excluded = normalize(request, policy, hosted=True)
    return dict(request=req, limited=excluded or not req["scope"], accounting="advisory")


def public_query(text, req, policy, *, approved=False):
    """Only the host can approve exact public wording. Never forward a question implicitly."""
    require(
        approved
        and "web:public" in req["scope"]
        and "web:public" in policy.allowed
        and req["limits"]["queries"]
        and isinstance(text, str)
        and text.strip(),
        "query_denied",
    )
    policy.guard(text)
    require(not re.search(r"@|[/\\]|[\x00-\x1f]|\bfile:", text, re.I), "query_denied")
    return text


def audit(events, *, complete_trace=False):
    """Reduce one turn to counts and outcomes. Trust completeness only by explicit host attestation."""
    seen = {}
    pending = set()
    counts = {"queries": 0, "opens": 0}
    uncertain = set()
    done = False
    failed = False
    missing = 0
    for event in events:
        kind = event.get("type")
        require(not done and not failed, "multiple_turns")
        if kind in {"error", "turn.failed", "turn.cancelled"}:
            failed = True
        elif kind == "turn.completed":
            done = True
        elif kind in ("item.started", "item.completed"):
            item = event.get("item", {})
            if item.get("type") != "web_search":
                continue
            key = item.get("id")
            if not key:
                uncertain.update(counts)
                continue
            if kind == "item.started":
                pending.add(key)
                continue
            pending.discard(key)
            digest = fingerprint(item)
            if key in seen:
                if digest != seen[key]:
                    uncertain.update(counts)
                continue
            seen[key] = digest
            missing += int(not item.get("results"))
            action = item.get("action") or {}
            typ = action.get("type")
            if typ == "search":
                terms = action.get("queries")
                if (
                    isinstance(terms, list)
                    and terms
                    and all(isinstance(t, str) and t.strip() for t in terms)
                ):
                    counts["queries"] += len(terms)
                elif terms is None and (action.get("query") or item.get("query")):
                    counts["queries"] += 1
                else:
                    uncertain.add("queries")
            elif typ in ("open_page", "find_in_page"):
                counts["opens"] += 1
            else:
                uncertain.update(counts)
    if not done or pending or not complete_trace:
        uncertain.update(counts)
    return dict(
        accounting="advisory",
        outcome="failed" if failed else "interrupted" if not done or pending else "completed_event",
        spent={k: None if k in uncertain else n for k, n in counts.items()},
        completed_items=len(seen),
        unfinished=len(pending),
        missing_payloads=missing,
        replay="unavailable",
    )


def accept(candidate, trace, prepared, policy, run_id, captures, mode, *, support_checked=False):
    """Require independent, permitted captures and host review before releasing a provider result."""
    if trace["outcome"] != "completed_event":
        return {"outcome": trace["outcome"]}
    try:
        require(support_checked, "support_review_required")
        req = prepared["request"]
        require(not req["require_enforcement"], "enforcement_unavailable")
        require(captures is not None, "missing_captures")
        validate(
            candidate,
            request=req,
            policy=policy,
            run_id=run_id,
            spent=trace["spent"],
            captures=captures,
        )
        for s in candidate["sources"]:
            capture = captures[s["locator"], s["version"]]
            require(capture.get("scope") in req["scope"], "source_out_of_scope")
        require(
            candidate["accounting"] == "advisory" and candidate["mode"] == mode, "mode_mismatch"
        )
        require(not prepared["limited"] or candidate["status"] == "partial", "scope_mismatch")
        return {"outcome": candidate["status"], "packet": candidate}
    except Problem as exc:
        return {"outcome": "invalid", "reason": str(exc)}
