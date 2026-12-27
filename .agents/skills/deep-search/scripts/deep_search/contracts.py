"""Closed v1 contracts, disclosure policy and local structural/evidence checks."""

from __future__ import annotations

import json
import re
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from jsonschema import Draft202012Validator

ENTRY = Path(__file__).resolve().parents[2]
REF = ENTRY / "references"
METHODS = ("identity", "origin", "replication", "challenge", "coverage")
DEFAULTS = {"queries": 6, "opens": 12}
INELIGIBLE = {"snippet", "blocked", "metadata"}


class Problem(ValueError):
    """Only fixed, non-sensitive diagnostic codes may cross the caller boundary."""


def require(ok, code):
    if not ok:
        raise Problem(code)


def loads(raw):
    """Reject duplicate keys and non-JSON numbers before applying defaults."""

    def object_pairs(items):
        data = dict(items)
        require(len(items) == len(data), "duplicate_key")
        return data

    def invalid(_):
        raise Problem("invalid_number")

    try:
        return json.loads(raw, object_pairs_hook=object_pairs, parse_constant=invalid)
    except (json.JSONDecodeError, UnicodeError, RecursionError):
        raise Problem("invalid_json") from None


def read(path):
    return loads(Path(path).read_text(encoding="utf-8"))


def schema(name):
    value = read(REF / "contracts" / (name + ".schema.json"))
    Draft202012Validator.check_schema(value)
    return Draft202012Validator(value)


REQUEST, PACKET = schema("request"), schema("packet")


@dataclass(frozen=True)
class Policy:
    """Trusted host configuration. These values never come from the request."""

    allowed: tuple[str, ...]
    protected: tuple[str, ...] = ()
    disclose: bool = True

    def __post_init__(self):
        require(
            isinstance(self.allowed, (list, tuple))
            and isinstance(self.protected, (list, tuple))
            and all(isinstance(s, str) for s in (*self.allowed, *self.protected))
            and type(self.disclose) is bool,
            "invalid_policy",
        )
        object.__setattr__(self, "allowed", tuple(self.allowed))
        object.__setattr__(self, "protected", tuple(self.protected))

    def guard(self, value):
        require(self.disclose, "restricted_result")
        text = json.dumps(value, ensure_ascii=False).casefold()
        for term in self.protected:
            require(
                not term or json.dumps(term, ensure_ascii=False)[1:-1].casefold() not in text,
                "restricted_result",
            )
        require(
            not re.search(
                r"(?i)\b(?:bearer\s+[\w.-]{8,}|(?:api[_-]?key|password|secret)\s*[:=]\s*\S+|sk-[a-z0-9_-]{12,})",
                text,
            ),
            "restricted_result",
        )


def normalize(request, policy: Policy, *, hosted=False):
    """Omission uses the host's default sets. [] always means no sources."""
    if isinstance(request, str):
        request = {"version": 1, "question": request}
    require(REQUEST.is_valid(request), "invalid_request")
    require(all(type(v) is int for v in request.get("limits", {}).values()), "invalid_request")
    policy.guard(request)
    require(not (hosted and request.get("require_enforcement")), "enforcement_unavailable")
    asked = request.get("scope", policy.allowed)
    scope = list(dict.fromkeys(x for x in asked if x in policy.allowed))
    return {
        **request,
        "scope": scope,
        "output": request.get("output", "brief"),
        "limits": dict(request.get("limits", DEFAULTS)),
        "as_of": request.get("as_of"),
        "require_enforcement": request.get("require_enforcement", False),
    }, bool(set(asked) - set(scope))


def index(rows):
    by_id = {r["id"]: r for r in rows}
    require(len(by_id) == len(rows), "duplicate_id")
    return by_id


def dependence(origins: Iterable[str | None]):
    events = list(origins)
    if not events or None in events:
        return "unknown"
    if len(events) == 1:
        return "single"
    return "independent" if len(set(events)) > 1 else "shared"


def timestamp(value):
    require(
        re.fullmatch(r"\d{4}-\d\d-\d\d[Tt]\d\d:\d\d:\d\d(?:\.\d+)?(?:Z|z|[+-]\d\d:\d\d)", value),
        "invalid_timestamp",
    )
    try:
        return datetime.fromisoformat(value.upper().replace("Z", "+00:00"))
    except ValueError:
        raise Problem("invalid_timestamp") from None


def review_support(claim, observations, sources):
    """Conservative contradictions detectable without a language model.

    The host still checks unrestricted prose against original passages.
    """
    if claim["state"] not in ("supported", "refuted"):
        return
    statement = claim["statement"].casefold()
    ids = claim["support"] + claim["contrary"]
    excerpts = " ".join(
        observations[i]["evidence"] + " " + observations[i]["conditions"] for i in ids
    ).casefold()
    if re.search(r"\b(?:alone|solely|in isolation|only cause)\b", statement):
        joint = re.search(
            r"\b(?:both|together|jointly|combined)\b|caching off,\s*batching off", excerpts
        )
        isolated = re.search(
            r"\b(?:caching|batching)[- ]only (?:measured|recorded|took)|\bon,\s*batching off|\boff,\s*batching on",
            excerpts,
        )
        require(not joint or isolated, "confounded_attribution")
    if claim["state"] == "supported" and re.search(
        r"independent(?:ly)? (?:replicat|reproduc|confirm|corroborat)", statement
    ):
        require(claim["dependence"] == "independent", "unverified_replication")
    if all(sources[observations[i]["source"]]["access"] == "abstract" for i in ids):
        require("abstract" in statement or "report" in statement, "unattributed_abstract")


def review_answer(packet, claims, observations, sources):
    """Apply the attribution guard to the actual answer, even when claims look sound."""
    previous = 0
    for hit in re.finditer(r"\[([^\[\]]+)\]", packet["answer"]):
        c = claims[hit.group(1)]
        snippet = packet["answer"][previous : hit.start()]
        previous = hit.end()
        if c["state"] in {"supported", "refuted"}:
            review_support({**c, "statement": snippet}, observations, sources)
    answer = packet["answer"].casefold()
    if re.search(
        r"\b(?:caching|batching) (?:alone |by itself )?(?:caused|halved|reduced|cut|explains?)\b",
        answer,
    ):
        joint = " ".join(
            x["evidence"] + " " + x["conditions"] for x in observations.values()
        ).casefold()
        if re.search(r"\bboth\b|\btogether\b|caching off,\s*batching off", joint):
            require(
                bool(re.search(r"\bon,\s*batching off|\boff,\s*batching on", joint)),
                "confounded_attribution",
            )


def passage(record, position):
    if "passages" not in record:
        return record
    matches = [p for p in record["passages"] if p["position"] == position]
    require(len(matches) == 1, "evidence_mismatch")
    return {**record, **matches[0]}


def validate(packet, *, request=None, policy=None, run_id=None, spent=None, captures=None):
    """Validate form, cross-record references and optional trusted context.

    This cannot replace the reader's separate review of factual entailment.
    """
    require(PACKET.is_valid(packet), "invalid_packet")
    (policy or Policy(())).guard(packet)
    if request is not None:
        for field in ("question", "as_of", "limits", "scope"):
            require(packet[field] == request.get(field), "request_mismatch")
        if request.get("require_enforcement"):
            require(packet["accounting"] == "enforced", "enforcement_unavailable")
    if policy:
        require(set(packet["scope"]) <= set(policy.allowed), "scope_mismatch")
    if run_id is not None:
        require(packet["run_id"] == run_id, "run_mismatch")
    if spent is not None:
        require(packet["spent"] == spent, "attempt_mismatch")
    for kind, count in packet["spent"].items():
        require(count is None or count <= packet["limits"][kind], "over_budget")
    sources = index(packet["sources"])
    observations = index(packet["observations"])
    claims = index(packet["claims"])
    citations = set(re.findall(r"\[([^\[\]]+)\]", packet["answer"]))
    require(citations == set(claims), "bad_answer_reference")
    require(
        len({(s["locator"], s["version"]) for s in sources.values()}) == len(sources),
        "duplicate_source",
    )
    for source in sources.values():
        timestamp(source["accessed_at"])
        if captures is not None:
            key = (source["locator"], source["version"])
            require(key in captures, "source_not_opened")
            recorded = captures[key]
            if "scope" in recorded:
                require(recorded["scope"] in packet["scope"], "source_out_of_scope")
            require(
                all(source[k] == recorded[k] for k in ("access", "version", "capture")),
                "capture_mismatch",
            )
    for item in observations.values():
        src = sources.get(item["source"])
        require(
            src and src["access"] not in INELIGIBLE and src["capture"] != "unavailable",
            "inadmissible_observation",
        )
        if captures is not None:
            original = passage(captures[src["locator"], src["version"]], item["position"])
            require(
                item["position"] == original["position"]
                and item["evidence"] in original["content"]
                and ("conditions" not in original or item["conditions"] == original["conditions"]),
                "evidence_mismatch",
            )
    for claim in claims.values():
        pos, neg = set(claim["support"]), set(claim["contrary"])
        require(not pos & neg and (pos | neg) <= observations.keys(), "bad_observation_link")
        require(not (pos and neg) or claim["state"] == "conflicted", "hidden_conflict")
        links = claim["lineage"]
        require(
            {edge["observation"] for edge in links} == pos | neg and len(links) == len(pos | neg),
            "lineage_mismatch",
        )
        for edge in links:
            path = edge["path"]
            item = observations[edge["observation"]]
            require(path[0] == item["source"] and set(path) <= sources.keys(), "broken_path")
            if edge["origin"]:
                require(
                    all(
                        sources[x]["access"] not in INELIGIBLE
                        and sources[x]["capture"] != "unavailable"
                        for x in path
                    ),
                    "unverified_path",
                )
            if captures is not None:
                chain = [captures[sources[x]["locator"], sources[x]["version"]] for x in path]
                chain[0] = passage(chain[0], item["position"])
                for left, right in zip(chain, chain[1:], strict=False):
                    named = (
                        not left.get("cites")
                        and not left.get("origin")
                        and right.get("origin")
                        in set(re.findall(r"\bE\d+\b", left.get("content", "")))
                    )
                    require(
                        (left.get("cites") == right["locator"] or named)
                        and left["version"] == right["version"],
                        "invented_path",
                    )
                if edge["origin"] is not None:
                    field = "dataset" if claim["dimension"] == "dataset" else "origin"
                    require(
                        not chain[-1].get("cites") and chain[-1].get(field) == edge["origin"],
                        "invented_origin",
                    )
        expected = dependence(edge["origin"] for edge in links)
        require(claim["dependence"] in {expected, "unknown"}, "false_independence")
        review_support(claim, observations, sources)
    review_answer(packet, claims, observations, sources)
    return packet


def render(packet, length="brief"):
    """Keep the same claim identifiers at either requested length."""
    out = [packet["status"].capitalize() + ": " + packet["answer"]]
    if length == "detailed":
        obs = index(packet["observations"])
        src = index(packet["sources"])
        for c in packet["claims"]:
            out.append(f"[{c['id']}] {c['assessment']} ({c['dependence']}, {c['dimension']})")
            for key in c["support"] + c["contrary"]:
                item = obs[key]
                out.append(f"- {src[item['source']]['locator']} · {item['position']}")
    out.extend("Gap: " + gap for gap in packet["gaps"])
    out.extend("Next: " + c["next_check"] for c in packet["claims"] if c["next_check"])
    return "\n".join(out)
