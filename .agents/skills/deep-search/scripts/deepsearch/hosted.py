"""Advisory boundary for host-mediated search. No raw event persistence."""

from .contracts import Diagnostic, request, require, validate
from .ledger import key


class Hosted:
    def __init__(self, value, allowed, public=True, mode="unknown"):
        self.run_id = "r" + key()
        self.mode = mode
        self.req = request(value)
        if self.req["require_enforcement"]:
            raise Diagnostic("host cannot enforce limits", "unavailable")
        self.scope = [s for s in self.req.get("scope", allowed) if s in allowed]
        self.public = public
        self.used = {"queries": 0, "opens": 0}
        self.unknown = set()
        self.events = []

    def admit(self, scope, op, targets, permitted):
        # The host checks every term, locator and redirect before sending it.
        require(
            scope in self.scope and op in self.used and targets and isinstance(targets, list),
            "out of scope",
        )
        require(not scope.startswith("web:") or self.public, "private request")
        require(all(permitted(t) for t in targets), "restricted target")
        require(self.used[op] + len(targets) <= self.req["limits"][op], "budget")
        self.used[op] += len(targets)

    def observe(self, op, completed, captured=False, opaque=True):
        require(op in self.used, "unknown operation")
        if opaque:
            self.unknown.add(op)
        self.events.append(
            (op, "interrupted" if not completed else "captured" if captured else "metadata")
        )

    def accounting(self):
        return {
            "scope": self.scope,
            "accounting": "advisory",
            "mode": self.mode,
            "run_id": self.run_id,
            "spent": {k: None if k in self.unknown and self.scope else n for k, n in self.used.items()},
        }

    def accept(self, packet, completed, review):
        if not completed:
            raise Diagnostic("stream interrupted", "failed")
        validate(packet)
        expected = dict(
            self.accounting(),
            limits=self.req["limits"],
            question=self.req["question"],
            as_of=self.req.get("as_of"),
        )
        require(all(packet[k] == v for k, v in expected.items()), "host mismatch")
        require(
            not packet["observations"] or any(s == "captured" for _, s in self.events),
            "no captured payload",
        )
        review(packet)
