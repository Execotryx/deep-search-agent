"""SQLite accounting for controlled runs. Only opaque IDs and bounded event types persist."""

from __future__ import annotations

import hashlib
import json
import re
import sqlite3
import uuid
from collections import Counter
from contextlib import contextmanager
from pathlib import Path

from .contracts import require

ROUTES = {
    "identity",
    "origin",
    "replication",
    "challenge",
    "coverage",
    "direct",
    "method",
    "outcome",
}
TERMINAL = {"complete", "partial", "failed", "invalid", "cancelled", "unavailable"}
OUTCOMES = {"ok", "blocked", "failed", "interrupted"}


def fingerprint(value):
    data = json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False).encode()
    return hashlib.sha256(data).hexdigest()


class Ledger:
    """One writer generation per run. Each worker uses its own connection."""

    def __init__(self, path, owner):
        self.owner = fingerprint(owner)
        self.id = None
        self.epoch = None
        if str(path) != ":memory:":
            path = Path(path)
            path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        self.db = sqlite3.connect(path, isolation_level=None, timeout=10)
        self.db.row_factory = sqlite3.Row
        self.db.executescript("""
        PRAGMA synchronous=FULL;
        CREATE TABLE IF NOT EXISTS runs(
          id TEXT PRIMARY KEY, owner TEXT, binding TEXT, epoch INTEGER,
          queries INTEGER, opens INTEGER, state TEXT, result TEXT);
        CREATE TABLE IF NOT EXISTS attempts(
          run TEXT, token TEXT, kind TEXT, target TEXT, claim TEXT, purpose TEXT,
          state TEXT, result TEXT, PRIMARY KEY(run,token));
        CREATE TABLE IF NOT EXISTS anomalies(run TEXT, token TEXT, reason TEXT);
        """)

    def close(self):
        self.db.close()

    @contextmanager
    def transaction(self):
        self.db.execute("BEGIN IMMEDIATE")
        try:
            yield
            self.db.commit()
        except BaseException:
            self.db.rollback()
            raise

    def start(self, binding, limits, resume=None):
        """Starting and resuming are distinct host operations, never request fields."""
        key = fingerprint(binding)
        run_id = resume if resume is not None else "run-" + uuid.uuid4().hex
        with self.transaction():
            if resume is None:
                epoch = 0
                self.db.execute(
                    "INSERT INTO runs VALUES (?,?,?,?,?,?,?,NULL)",
                    (run_id, self.owner, key, epoch, limits["queries"], limits["opens"], "active"),
                )
            else:
                r = self.db.execute("SELECT * FROM runs WHERE id=?", (run_id,)).fetchone()
                require(
                    r
                    and r["owner"] == self.owner
                    and r["binding"] == key
                    and r["state"] == "active"
                    and all(r[k] == limits[k] for k in ("queries", "opens")),
                    "resume_denied",
                )
                epoch = r["epoch"] + 1
                self.db.execute("UPDATE runs SET epoch=? WHERE id=?", (epoch, run_id))
                self.db.execute(
                    "UPDATE attempts SET state='interrupted' WHERE run=? AND state='reserved'",
                    (run_id,),
                )
        self.id, self.epoch = run_id, epoch
        return run_id

    def _run(self, active=True):
        r = self.db.execute(
            "SELECT * FROM runs WHERE id=? AND owner=? AND epoch=?",
            (self.id, self.owner, self.epoch),
        ).fetchone()
        require(r and (not active or r["state"] == "active"), "stale_writer")
        return r

    def history(self):
        self._run(False)
        return [
            dict(row)
            for row in self.db.execute(
                "SELECT * FROM attempts WHERE run=? ORDER BY rowid", (self.id,)
            )
        ]

    def spent(self):
        n = Counter(row["kind"] for row in self.history())
        return {k: n[k] for k in ("queries", "opens")}

    def reserve(self, operations):
        """Atomically admit (token, kind, opaque target, claim ID, purpose) tuples."""
        operations = list(operations)
        with self.transaction():
            run = self._run()
            spent = self.spent()
            added = Counter()
            for token, kind, target, claim, purpose in operations:
                require(
                    re.fullmatch(r"[a-f0-9]{32}", token)
                    and kind in spent
                    and re.fullmatch(r"[DQ]\d+", target)
                    and re.fullmatch(r"C\d+", claim)
                    and purpose in ROUTES,
                    "invalid_attempt",
                )
                require(
                    not self.db.execute(
                        "SELECT 1 FROM attempts WHERE run=? AND token=?", (self.id, token)
                    ).fetchone(),
                    "duplicate_attempt",
                )
                added[kind] += 1
                require(spent[kind] + added[kind] <= run[kind], "budget_exhausted")
                self.db.execute(
                    "INSERT INTO attempts VALUES(?,?,?,?,?,?,'reserved',NULL)",
                    (self.id, token, kind, target, claim, purpose),
                )

    def record(self, token, state, result=None):
        """Terminal deliveries are idempotent. Return False for quarantined deliveries."""
        require(state in OUTCOMES, "invalid_outcome")
        signature = fingerprint(result)
        with self.transaction():
            run = self._run(False)
            old = self.db.execute(
                "SELECT * FROM attempts WHERE run=? AND token=?", (self.id, token)
            ).fetchone()
            require(old, "unknown_attempt")
            if old["state"] != "reserved":
                if old["state"] == state and old["result"] == signature:
                    return True
                self.db.execute(
                    "INSERT INTO anomalies VALUES(?,?,'late_or_conflicting')", (self.id, token)
                )
                return False
            require(run["state"] == "active", "stale_writer")
            self.db.execute(
                "UPDATE attempts SET state=?,result=? WHERE run=? AND token=?",
                (state, signature, self.id, token),
            )
            return True

    def dispatch(self, kind, target, claim, purpose, operation):
        token = uuid.uuid4().hex
        self.reserve([(token, kind, target, claim, purpose)])
        try:
            value = operation()
        except BaseException as exc:
            self.record(
                token, "interrupted" if isinstance(exc, (KeyboardInterrupt, EOFError)) else "failed"
            )
            raise
        state = "blocked" if isinstance(value, dict) and value.get("access") == "blocked" else "ok"
        require(self.record(token, state, value), "late_delivery")
        return value

    def finish(self, state, packet=None, *, binding=None, captures=None):
        require(state in TERMINAL, "invalid_outcome")
        with self.transaction():
            run = self._run()
            if state in {"complete", "partial"}:
                from .contracts import validate

                require(
                    binding and fingerprint(binding) == run["binding"] and captures is not None,
                    "unverified_session",
                )
                require(
                    packet["mode"] == "local"
                    and packet["accounting"] == "enforced"
                    and packet["methods"] == ["deep-search-" + name for name in binding[-1]],
                    "mode_mismatch",
                )
                confirmed = [
                    event["result"]
                    for event in self.history()
                    if event["kind"] == "opens" and event["state"] in ("ok", "blocked")
                ]
                require(
                    [fingerprint(d) for d in captures] == confirmed
                    and [(d["locator"], d["version"]) for d in captures]
                    == [(s["locator"], s["version"]) for s in packet["sources"]],
                    "capture_mismatch",
                )
                validate(
                    packet,
                    request=binding[0],
                    run_id=self.id,
                    spent=self.spent(),
                    captures={(d["locator"], d["version"]): d for d in captures},
                )
                require(
                    packet["status"] == state
                    and not any(r["state"] == "reserved" for r in self.history()),
                    "incomplete_run",
                )
            self.db.execute(
                "UPDATE attempts SET state='interrupted' WHERE run=? AND state='reserved'",
                (self.id,),
            )
            self.db.execute(
                "UPDATE runs SET state=?,result=? WHERE id=?",
                (state, fingerprint(packet) if packet else None, self.id),
            )
