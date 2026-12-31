"""Host-side immutable corpus gateway and a reader for the supplied timing format."""

import json
import re
from copy import deepcopy

from .contracts import REF, require
from .ledger import digest


def timing(question):
    """Interpret the synthetic two-feature experiment, without loading an answer key."""
    corpus = json.loads((REF / "timing-corpus.json").read_text(encoding="utf8"))
    q = question.lower()
    comparison = {
        "topic": "joint",
        "statement": "Runtime with both features enabled",
        "next": "Inspect both configurations in the measurement log.",
        "methods": ["origin"],
    }
    goals = [comparison]
    if re.search(r"replicat|independent|reproduc", q):
        goals.append(
            dict(
                comparison,
                kind="replication",
                statement="Independent runs confirm the joint change",
                next="Find a separately executed run on this workload.",
                methods=["origin", "replication"],
            )
        )
    elif re.search(r"alone|only|isolat|caus|attribut|by itself", q) or (
        "caching" in q and "batching" not in q and "both" not in q
    ):
        goals.append(
            {
                "topic": "isolated",
                "statement": "The single-feature effect",
                "methods": ["replication"],
                "next": "Measure caching only and batching only on the same workload.",
            }
        )
    elif not re.search(r"timing|runtime|speedup|both|togeth", q):
        goals = [
            {
                "topic": "unmatched",
                "statement": "Requested observation",
                "next": "Supply a relevant primary record.",
            }
        ]
    return corpus, goals


def timing_fact(doc):
    text = doc["content"]
    log = re.fullmatch(
        r"(\w+) on the same workload\. Caching off, batching off, (\d+) s\. Caching on, batching on, (\d+) s\.",
        text,
    )
    report = re.fullmatch(
        r"The (\d+) s and (\d+) s figures are from (\w+) in the timing log\. No further run was performed for this summary\.",
        text,
    )
    if log:
        event, before, after = log.groups()
    elif report:
        before, after, event = report.groups()
    else:
        return []
    return [
        dict(
            topic="joint",
            origin=event,
            value=f"{before} s to {after} s",
            evidence=text,
            conditions="Same workload, caching and batching changed together.",
            position=doc["position"],
            via=[] if log else ["log"],
        )
    ]


class Frozen:
    """Only rank cards are visible before an open. All links are opaque local IDs."""

    def __init__(self, corpus, scope):
        self.scope = scope
        self.revision = digest(corpus)
        self.docs = {}
        self.cards = {}
        self.routes = {}
        self.exhaustive = corpus.get("exhaustive", True)
        if not scope:
            return
        require(scope == [corpus["scope"]], "scope mismatch")
        self.routes = deepcopy(corpus.get("routes", {}))
        seen = {}
        self.alias = {}
        for raw in corpus["sources"]:
            doc = deepcopy(raw)
            doc.setdefault("version", corpus["version"])
            locator = doc["locator"]
            name = doc.get("id", locator.rsplit("/", 1)[-1])
            require(
                name not in self.alias and re.fullmatch(r"[\w.-]+", name) and name not in (".", ".."),
                "bad document ID",
            )
            canonical = (locator, doc["version"])
            self.alias[name] = seen.setdefault(canonical, name)
            if self.alias[name] != name:
                continue
            self.docs[name] = doc
            self.cards[name] = {
                k: doc.get(k) for k in ("version", "primary", "listed", "topic", "correction")
            }
            if self.allowed(doc) and "title" in doc:
                self.cards[name]["title"] = doc["title"]

    def allowed(self, doc):
        return (
            doc["locator"].startswith(self.scope[0] + "/")
            and not doc.get("redirect")
            and doc.get("read", True)
            and doc.get("share", True)
        )

    def query(self, route):
        return "ok", self.resolve(self.routes.get(route, []))

    def resolve(self, names):
        return list(dict.fromkeys(self.alias[n] for n in names if n in self.alias))

    def open(self, name):
        return self.capture(name)

    def capture(self, name):
        doc = self.docs[name]
        if not self.allowed(doc):
            return "blocked", None
        source = {k: doc[k] for k in ("version", "locator")}
        source.update(access=doc.get("access", "full"), capture=doc.get("capture", "supplied"))
        facts = doc.get("facts", [])
        if self.scope == ["fixture:timing"]:
            facts = timing_fact(doc)
        if source["access"] in ("metadata", "blocked", "snippet") or source["capture"] == "unavailable":
            return "metadata", dict(source=source, facts=[], refs=[])
        for fact in facts:
            require(
                fact["evidence"] in doc["content"]
                and (fact["value"] in fact["evidence"] or self.scope == ["fixture:timing"]),
                "uncaptured observation",
            )
            if fact.get("origin"):
                require(
                    re.search(r"(?<!\w)" + re.escape(fact["origin"]) + r"(?!\w)", fact["evidence"]),
                    "origin missing from passage",
                )
        refs = self.resolve(
            doc.get("refs", [])
            + [f["via"][0] for f in facts if f.get("via")]
            + [f.get("replaces") for f in facts]
        )
        capture = dict(source=source, facts=deepcopy(facts), refs=refs)
        if "title" in doc:
            capture["title"] = doc["title"]
        return "ok", capture

    def replay(self, history):
        """Reconstruct permitted captures from matching, resupplied immutable input."""
        docs = {digest(n): n for n in self.docs}
        routes = {digest(n): n for n in self.routes}
        records = []
        for row in history:
            op = row["op"]
            target = (docs if op == "opens" else routes)[row["target"]]
            status = row["status"]
            data = None
            if status in ("ok", "metadata"):
                restored, data = (
                    self.capture(target) if op == "opens" else ("ok", self.resolve(self.routes[target]))
                )
                require(status == restored and digest(data) == row["result"], "capture mismatch")
            records.append((op, target, status, data, row["stamp"], row["claim"]))
        return records
