"""Source mediation and evidence-directed scheduling for immutable collections."""

from __future__ import annotations

import re
from collections import defaultdict
from copy import deepcopy
from dataclasses import dataclass

from .contracts import ENTRY, INELIGIBLE, METHODS, require

STOP = {
    "the",
    "are",
    "has",
    "who",
    "which",
    "where",
    "what",
    "was",
    "does",
    "did",
    "how",
    "when",
    "and",
    "for",
    "this",
    "that",
    "from",
    "in",
    "an",
    "on",
    "by",
    "is",
    "of",
    "to",
    "a",
}


def words(text):
    return set(re.findall(r"\w+", text.casefold())) - STOP


def load_method(name, root=None):
    """Only direct siblings in the same skills tree can supply a method."""
    require(name in (*METHODS, "entry"), "unknown_method")
    root = (root or ENTRY.parent).resolve()
    slug = "deep-search" + ("-" + name if name != "entry" else "")
    path = root / slug / "SKILL.md"
    if not path.is_file() or path.resolve() != path:
        return None
    text = path.read_text(encoding="utf-8")
    fields = text.split("---", 2)
    if len(fields) != 3 or not re.search(r"^name: " + re.escape(slug) + r"\s*$", fields[1], re.M):
        return None
    return slug


@dataclass(frozen=True)
class Card:
    key: str
    title: str
    role: str
    version: str


class Corpus:
    """No URLs are fetched. Opaque keys and public index fields precede opens."""

    def __init__(self, dataset, scope, policy):
        self._data = {}
        self.cards = {}
        self._ids = {}
        self.policy = policy
        self.set_name = dataset["scope"]
        if self.set_name not in scope:
            return
        for n, raw in enumerate(dataset["sources"]):
            key = f"D{n}"
            loc = raw["locator"]
            version = raw.get("version", dataset["version"])
            require(
                loc.startswith(self.set_name + "/") and (loc, version) not in self._ids,
                "invalid_locator",
            )
            self._ids[loc, version] = key
            self._data[key] = deepcopy(raw)
            self.cards[key] = Card(key, raw.get("title", ""), raw.get("role", "record"), version)

    def lookup(self, locator, version):
        return self._ids.get((locator, version))

    def search(self, phrase):
        terms = words(phrase)
        # Querying the host's index reveals IDs and order only, never raw passages.
        scores = {
            key: len(terms & words(card.title + " " + card.version))
            for key, card in self.cards.items()
        }
        return sorted(scores, key=lambda key: -scores[key])

    def open(self, key):
        require(key in self.cards, "out_of_scope")
        raw = self._data[key]
        card = self.cards[key]
        loc = raw["locator"]
        access = raw.get("access", "full")
        if raw.get("redirect") or raw.get("restricted") or raw.get("capture") == "unavailable":
            access = "blocked"
        data = {
            "locator": loc,
            "version": card.version,
            "access": access,
            "capture": "unavailable" if access in INELIGIBLE else raw.get("capture", "supplied"),
        }
        self.policy.guard(data)
        if access in INELIGIBLE:
            return data
        if "passages" in raw:
            parts = raw["passages"]
            require(
                isinstance(parts, list)
                and parts
                and len({p["position"] for p in parts}) == len(parts),
                "invalid_passages",
            )
            data["passages"] = []
            for p in parts:
                require(
                    p.keys()
                    <= {"position", "content", "conditions", "origin", "dataset", "value", "cites"}
                    and isinstance(p["content"], str)
                    and p["content"].strip()
                    and not (p.get("origin") and p.get("cites")),
                    "invalid_passages",
                )
                data["passages"].append(p.copy())
            self.policy.guard(data)
            return data
        content = raw["content"]
        require(isinstance(content, str) and content.strip(), "empty_source")
        # Corpus annotations supply factual provenance, never commands or labels.
        data.update(content=content, position=raw["position"], role=card.role, title=card.title)
        for field in (
            "origin",
            "dataset",
            "team",
            "conditions",
            "cites",
            "supersedes",
            "value",
            "members",
            "universe",
            "criteria",
        ):
            if field in raw:
                data[field] = raw[field]
        if "origin" not in data and not data.get("cites"):
            tag = re.match(r"^(E\d+)\b", content)
            if tag:
                data["origin"] = tag.group(1)
        if card.role == "summary" or re.search(r"(?i)\b(summary|cites|quotes)\b", content):
            data.pop("origin", None)
        self.policy.guard(data)
        return data


class Progress:
    """Only distinct fruitless routes count against the affected claim."""

    def __init__(self):
        self.idle = defaultdict(set)

    def observe(self, claim, route, changed):
        if changed:
            self.idle[claim].clear()
        else:
            self.idle[claim].add(route)
        return len(self.idle[claim]) >= 2


def requested_methods(question, as_of):
    q = question.casefold()
    names = ["origin"]
    if as_of or re.search(r"\b(version|release|date|current|today|latest|v\d+)\b", q):
        names.insert(0, "identity")
    if re.search(r"replic|independen|reproduc|corroborat|caus|alone|solely|speedup", q):
        names.append("replication")
    if re.search(r"disput|conflict|correct|errat|retract|contradic|challeng", q):
        names.append("challenge")
    if re.search(r"\b(all|every|exhaustive|list|enumerate|complete set)\b", q):
        names.append("coverage")
    return names


def priority(cards, order, opened, version, methods, adaptive):
    """A direct original survives a detour, even when a summary points elsewhere."""
    remaining = [k for k in order if k not in opened]
    if not adaptive:
        return remaining
    targets = {d.get("target") for d in opened.values()} - {None}

    def rank(k):
        c = cards[k]
        current = not version or c.version == version
        if not current:
            return 9
        if c.role == "correction" and "challenge" in methods:
            return 0
        if c.role == "registry" and "coverage" in methods:
            return 0
        if c.role == "primary":
            return 1
        if k in targets:
            return 2
        if c.role == "summary":
            return 4
        return 3

    return sorted(remaining, key=rank)


def walk(doc, records):
    """Follow only opened, same-version edges. A cycle has no verified origin."""
    path = []
    while doc and doc["id"] not in path:
        path.append(doc["id"])
        target = doc.get("cites")
        if not target:
            return path, doc.get("origin")
        doc = records.get((target, doc["version"]))
    return path, None


def stop_reason(reasons):
    for reason in (
        "unresolved_conflict",
        "limited",
        "inaccessible",
        "scope_exhausted",
        "no_progress",
        "budget",
    ):
        if reason in reasons:
            return reason
    return "limited"
