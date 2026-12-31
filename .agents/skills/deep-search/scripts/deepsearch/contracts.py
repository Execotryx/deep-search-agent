"""Public shapes, cross-record checks and rendering. Never echo rejected input."""

import json
import re
from functools import cache
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[2]
REF = ROOT / "references"
DEFAULT = {"queries": 6, "opens": 12}
METHODS = ("identity", "origin", "replication", "challenge", "coverage")


class Diagnostic(Exception):
    def __init__(self, reason: str, status: str = "invalid"):
        super().__init__(reason)
        self.status = status


def require(ok, reason):
    if not ok:
        raise Diagnostic(reason)


@cache
def schema(kind):
    data = json.loads((REF / f"{kind}.schema.json").read_text(encoding="utf8"))
    return Draft202012Validator(data, format_checker=FormatChecker())


def shape(kind, obj):
    error = next(schema(kind).iter_errors(obj), None)
    if error:
        raise Diagnostic(f"{kind} schema violation ({error.validator})")


def request(value):
    if isinstance(value, str):
        value = {"question": value, "version": 1}
    shape("request", value)
    limits = value.get("limits", DEFAULT)
    require(all(type(n) is int for n in limits.values()), "limits must be integers")
    return {"output": "brief", "require_enforcement": False, **value, "limits": limits.copy()}


def load_method(name):
    require(name in METHODS, "unknown method")
    key = "deep-search-" + name
    path = ROOT.parent / key / "SKILL.md"
    try:
        if path.resolve() == path and f"name: {key}\n" in path.read_text(encoding="utf8"):
            return key
    except OSError:
        pass
    return None


def unique(rows):
    index = {row["id"]: row for row in rows}
    require(len(rows) == len(index), "duplicate identifier")
    return index


def readable(source):
    return source["access"] in ("full", "excerpt", "abstract") and source["capture"] != "unavailable"


def dependence(paths):
    origins = {p["origin"] for p in paths}
    if not origins or None in origins:
        return "unknown"
    if len(origins) > 1:
        return "independent"
    return "single" if len(paths) == 1 else "shared"


def validate(packet):
    """Necessary structural checks. Does not certify prose or claimed enforcement."""
    shape("packet", packet)
    for op, n in packet["spent"].items():
        require(n is None or n <= packet["limits"][op], "budget exceeded")
    sources = unique(packet["sources"])
    observations = unique(packet["observations"])
    claims = unique(packet["claims"])
    citations = re.findall(r"\[([^\[\]]*)\]", packet["answer"])
    require(set(citations) == set(claims), "answer citations do not match claims")
    for obs in observations.values():
        require(
            obs["source"] in sources and readable(sources[obs["source"]]),
            "observation lacks readable evidence",
        )
    for claim in claims.values():
        links = claim["support"] + claim["contrary"]
        paths = claim["lineage"]
        require(len(set(links)) == len(links), "overlapping sides")
        require(
            not (claim["support"] and claim["contrary"]) or claim["state"] == "conflicted",
            "undeclared conflict",
        )
        require(sorted(links) == sorted(p["observation"] for p in paths), "lineage mismatch")
        for p in paths:
            oid, path = p["observation"], p["path"]
            require(
                oid in observations and observations[oid]["source"] == path[0], "bad provenance start"
            )
            require(all(s in sources and readable(sources[s]) for s in path), "broken provenance")
        require(claim["dependence"] in ("unknown", dependence(paths)), "inconsistent independence")
        if claim["dependence"] == "independent":
            require(
                all(p["basis"].strip().lower() not in ("unknown", "?", "n/a") for p in paths),
                "no independence basis",
            )


def render(packet, detailed=False):
    validate(packet)
    lines = [
        f"{packet['status'].capitalize()} ({packet['stop']}). {packet['answer'].removeprefix('Partial. ')}"
    ]
    sources = unique(packet["sources"])
    observations = unique(packet["observations"])
    for claim in packet["claims"]:
        refs = []
        for path in claim["lineage"]:
            obs = observations[path["observation"]]
            refs.append(f"{sources[obs['source']]['locator']} ({obs['position']})")
        lines.append(f"[{claim['id']}] {claim['state']}, {claim['dependence']}. " + ", ".join(refs))
        if detailed:
            lines.append(claim["assessment"])
            lines.extend(
                f"{p['observation']} → {p['origin'] or 'unknown'}. {p['basis']}"
                for p in claim["lineage"]
            )
        if claim["next_check"]:
            lines.append("Next check — " + claim["next_check"])
    if detailed:
        lines.extend(f"{o['id']} {o['conditions']} {o['evidence']}" for o in observations.values())
    return "\n".join(lines)


def disclose(data, forbidden=(), allowed=True):
    def strings(obj):
        if isinstance(obj, str):
            yield obj.casefold()
        elif isinstance(obj, dict):
            for v in obj.values():
                yield from strings(v)
        elif isinstance(obj, list):
            for v in obj:
                yield from strings(v)

    if not allowed or (
        forbidden and any(word and word.casefold() in s for s in strings(data) for word in forbidden)
    ):
        raise Diagnostic("disclosure restricted", "unavailable")
    return data
