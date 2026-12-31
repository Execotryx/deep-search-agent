"""Narrow model interface for comparing two reports. No access to unopened texts."""

import re
from datetime import datetime

from .contracts import require
from .locations import country, location_ranker, locations, primary_report
from .support import comparison_support, study_support

DATE = r"\b(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:t(?:ember)?)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?) \d{1,2},? \d{4}\b"
EVENT = r"\bGW\d{6}(?:_\d{6})?\b"


def event_day(anchor):
    if re.fullmatch(EVENT, anchor):
        return anchor[2:8]
    if re.fullmatch(DATE, anchor):
        try:
            month, day, year = anchor.replace(",", "").split()
            return datetime.strptime(f"{month[:3]} {day} {year}", "%b %d %Y").strftime("%y%m%d")
        except ValueError:
            pass
    return None


def candidates(text, dimension):
    """Short exact spans for constrained extraction. Preserve the surface form."""
    if dimension.endswith("country"):
        terms = list(locations(text))
    elif dimension.endswith("year"):
        terms = re.findall(r"\b(?:19|20)\d\d\b", text)
    elif dimension.endswith("event"):
        terms = re.findall(EVENT, text) or re.findall(DATE, text)
    else:
        terms = re.findall(r"\b(?!The |On |We |An |A )([A-Z][\w-]*(?: [A-Z][\w-]*){0,5})\b", text)
        if dimension.endswith("mission"):
            # Releases identify versions of a collection, not separate spacecraft.
            terms = [re.sub(r"\s+(?:E?DR\d+|Data Release.*)$", "", t) for t in terms]
            terms = [t for t in terms if t not in {"This", "Results", "Our", "These", "From", "In"}]
            named = [
                t
                for t in terms
                if re.search(
                    r"\b"
                    + re.escape(t)
                    + r"(?: is a \w+)?\s+(?:satellite|mission|data release|E?DR\d+)\b",
                    text,
                    re.I,
                )
            ]
            terms = named or terms
        else:
            terms = [
                t
                for t in terms
                if len(t) > 1 and (t.isupper() or " " in t or any(c.isupper() for c in t[1:]))
            ]
        if dimension.endswith("experiment"):
            named = [
                t
                for t in terms
                if t.lower().endswith("experiment")
                or re.search(r"\b" + re.escape(t) + r"\s+(?:experiment|collaboration)\b", text, re.I)
            ]
            detectors = [
                t for t in terms if re.search(r"\b" + re.escape(t) + r"\s+detector\b", text, re.I)
            ]
            byline = [
                t
                for t in terms
                if re.search(r"\b(?:results|data) from " + re.escape(t) + r"\b", text, re.I)
            ]
            terms = named or detectors or byline or terms
        if dimension.endswith("dataset family"):
            # An architecture or training method is not evidence of another dataset.
            labels = []
            for t in terms:
                if (
                    re.search(r"\b(?:on|using|from)\s+(?:the )?" + re.escape(t) + r"\b", text, re.I)
                    or re.search(
                        r"\b"
                        + re.escape(t)
                        + r"\s+(?:classification|challenge|dataset|benchmark|corpus)\b",
                        text,
                        re.I,
                    )
                    or "Challenge" in t
                ):
                    labels.append(t.split()[0] if "Challenge" in t else t)
            terms = labels
    return list(dict.fromkeys(t for t in terms if len(t) <= 80))[:32] + ["unknown"]


def excluded(text, question):
    return bool(
        re.search(r"\b(exclud\w*|without|omit\w*)\b.{0,30}\b(combined|joint|pooled)\b", question, re.I)
        and re.search(r"\b(combined|joint|pooled)\s+(data|measurement|analysis|fit|sample)", text, re.I)
    )


def title_ranker(first, question, dimension):
    if dimension.endswith("country"):
        return location_ranker(first, question, supported=study_support(first, question))
    return lambda title: priority(title, first, question, dimension)


def priority(title, first, question, dimension):
    """Penalize inapplicable reports and repeated identities before asking for a tie-break."""
    repeated = False
    if dimension.endswith("event"):
        days = {event_day(x) for x in candidates(first, dimension)} - {None}
        repeated = any(event_day(x) in days for x in re.findall(EVENT, title))
    elif dimension.endswith(("experiment", "array", "mission")):
        names = candidates(first, dimension)
        repeated = any(
            re.search(r"\b" + re.escape(" ".join(t.split()[:2])) + r"\b", title, re.I)
            for t in names
            if t != "unknown" and (" " in t or len(t) > 3)
        )
    band = dimension.split()[0]
    mismatch = (
        dimension.endswith("instrument") and "-" in band and band.casefold() not in title.casefold()
    )
    # A named new experiment is more informative than another anonymous report.
    names_experiment = dimension.endswith("experiment") and any(
        len(token) >= 3 and sum(c.isupper() for c in token) >= 2 and token not in first
        for token in re.findall(r"\b\w+\b", title)
    )
    return (excluded(title, question), mismatch, repeated, not names_experiment)


def same_project(labels, titles):
    """An acronym prefix needs corroboration from BOTH bibliographic titles."""
    for long, short in (labels, labels[::-1]):
        initials = "".join(w[0] for w in long.split())
        if (
            len(initials) >= 4
            and short.startswith(initials)
            and all(re.search(r"\b" + re.escape(short) + r"\b", title) for title in titles)
        ):
            return True
    return False


def passages(records):
    result = []
    for op, name, status, data, _, _ in records:
        if op == "opens" and status == "ok":
            require(
                data["source"]["access"] == "abstract" and len(data["facts"]) == 1,
                "one permitted abstract required per open",
            )
            result.append(data["facts"][0]["evidence"])
    return result


def pair_result(goal, records, verdict, reason, *, wording=None):
    """Bind reader-selected origin spans to captures. Never publish unconstrained model prose."""
    texts = passages(records)
    require(
        len(texts) == 2 and verdict["relation"] in ("distinct", "shared", "unknown"),
        "invalid comparison",
    )
    by_country = goal["dimension"].endswith("country")
    proofs = (
        comparison_support(
            texts, goal["statement"], (lambda term, _: wording.get(term, [])) if wording else None
        )
        if by_country else []
    )
    sources, observations, paths, labels = [], [], [], []
    out_of_scope = []
    for i, (record, text) in enumerate(zip(records, texts, strict=True), 1):
        sid, oid = f"S{i}", f"O{i}"
        sources.append(dict(record[3]["source"], id=sid, accessed_at=record[4]))
        anchor = verdict[f"source{i}"].strip()
        conditions = "Reported " + goal["dimension"]
        if by_country:
            support = proofs[i - 1]
            if not primary_report(record[3].get("title", ""), text) or not support:
                out_of_scope.append(sid)
                continue
            proof = support.get(anchor)
            if proof is None:
                continue
            match = proof.site
            conditions = proof.conditions()
        else:
            match = (
                re.search(r"(?<!\w)" + re.escape(anchor) + r"(?!\w)", text, re.I)
                if 0 < len(anchor) <= 80
                else None
            )
        if (
            not match
            or anchor.casefold() == "unknown"
            or (not by_country and anchor not in candidates(text, goal["dimension"]))
        ):
            continue
        if excluded(text, goal["statement"]):
            continue
        if goal["dimension"].endswith("instrument"):
            band = goal["dimension"].split()[0].casefold()
            nearby = text[max(0, match.start() - 140) : match.end() + 140].casefold()
            if "-" in band and band not in nearby:
                continue
        labels.append(match[0])
        observations.append(
            dict(
                id=oid,
                source=sid,
                position=f"abstract characters {match.start() + 1}–{match.end()}",
                evidence=match[0],
                conditions=conditions,
            )
        )
    relation = verdict["relation"]
    if len(labels) != 2:
        relation = "unknown"
    elif by_country:
        if relation != "unknown" and country(labels[0]) == country(labels[1]):
            relation = "shared"
        elif relation == "shared":
            relation = "unknown"
    elif labels[0].casefold() == labels[1].casefold() or same_project(
        labels, [r[3].get("title", "") for r in records]
    ):
        relation = "shared"
    elif goal["dimension"].endswith("event"):
        days = [event_day(label) for label in labels]
        if None in days:
            relation = "unknown"
        elif days[0] == days[1]:
            relation = "unknown" if all("_" in label for label in labels) else "shared"
    for i, obs in enumerate(observations, 1):
        event = None if relation == "unknown" else "E1" if relation == "shared" else f"E{i}"
        paths.append(
            dict(
                observation=obs["id"],
                path=[obs["source"]],
                origin=event,
                basis="The abstract identifies " + obs["evidence"] + ".",
            )
        )
    settled = relation == "distinct"
    assessment = {
        "distinct": "The reports identify different origins.",
        "shared": "The reports refer to the same origin.",
        "unknown": "Two distinct origins could not be established.",
    }[relation]
    if by_country:
        assessment = {
            "distinct": "The abstracts report study locations in different countries.",
            "shared": "The abstracts identify the same study country.",
            "unknown": "Two different study countries could not be established.",
        }[relation]
    if out_of_scope:
        assessment += " Missing direct study-site or subject evidence in " + ", ".join(out_of_scope) + "."
    if labels:
        if by_country and relation == "unknown":
            assessment += " Unconfirmed country mentions — " + ", ".join(labels) + "."
            for obs in observations:
                obs["conditions"] = "Country mentioned in abstract, study role unconfirmed"
        else:
            assessment += " Reported identifiers — " + ", ".join(labels) + "."
    assessment += " Comparison by " + goal["dimension"] + "."
    claim = dict(
        id="C1",
        statement=goal["statement"],
        assessment=assessment,
        dimension=goal["dimension"],
        state="supported" if settled else "unresolved",
        support=[o["id"] for o in observations],
        contrary=[],
        lineage=paths,
        dependence="independent" if settled else relation,
        next_check=None if settled else goal["next"],
    )
    return dict(
        status="complete" if settled else "partial",
        stop="sufficient" if settled else reason,
        answer=("" if settled else "Partial. ") + assessment + " [C1]",
        sources=sources,
        observations=observations,
        claims=[claim],
        gaps=[] if settled else [goal["next"]],
    )
