"""Run-scoped SQLite journal. Only the trusted host has access to this file."""

import hashlib
import json
import re
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from uuid import uuid4

from .contracts import METHODS, Diagnostic, require, validate


def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, allow_nan=False).encode()).hexdigest()


def key():
    return uuid4().hex


class Ledger:
    def __init__(self, directory, owner, inputs, limits, resume=None):
        require(owner, "owner required")
        directory.mkdir(mode=0o700, parents=True, exist_ok=True)
        self.run = resume or "r" + key()
        self.writer = key()
        self.limits = limits.copy()
        self.db = sqlite3.connect(directory / "runs.sqlite", timeout=10)
        try:
            self.initialize(owner, inputs, limits, resume)
        except BaseException:
            self.db.close()
            raise

    def initialize(self, owner, inputs, limits, resume):
        self.db.row_factory = sqlite3.Row
        self.db.executescript("""
          CREATE TABLE IF NOT EXISTS runs(
            run TEXT PRIMARY KEY, owner TEXT, inputs TEXT, limits TEXT, writer TEXT, state TEXT, reason TEXT);
          CREATE TABLE IF NOT EXISTS attempts(
            run TEXT, id TEXT, op TEXT, claim TEXT, purpose TEXT, target TEXT,
            status TEXT, result TEXT, stamp TEXT, PRIMARY KEY(run,id));
          CREATE TABLE IF NOT EXISTS anomalies(run TEXT, id TEXT, kind TEXT);
        """)
        identity = (digest(owner), digest(inputs), json.dumps(limits, sort_keys=True))
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            if resume is None:
                self.db.execute(
                    "INSERT INTO runs VALUES(?,?,?,?,?,'active',NULL)",
                    (self.run, *identity, self.writer),
                )
            else:
                changed = self.db.execute(
                    """UPDATE runs SET writer=? WHERE run=? AND owner=? AND inputs=?
                    AND limits=? AND state='active'""",
                    (self.writer, self.run, *identity),
                )
                require(changed.rowcount == 1, "resume denied")
                self.db.execute(
                    "UPDATE attempts SET status='interrupted' WHERE run=? AND status='reserved'",
                    (self.run,),
                )

    @contextmanager
    def active(self):
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            require(
                self.db.execute(
                    "SELECT 1 FROM runs WHERE run=? AND writer=? AND state='active'",
                    (self.run, self.writer),
                ).fetchone(),
                "inactive writer",
            )
            yield

    def history(self):
        return self.db.execute(
            "SELECT * FROM attempts WHERE run=? ORDER BY rowid", (self.run,)
        ).fetchall()

    def spent(self):
        counts = {"queries": 0, "opens": 0}
        counts.update(
            self.db.execute("SELECT op,count(*) FROM attempts WHERE run=? GROUP BY op", (self.run,))
        )
        return counts

    def reserve(self, operations):
        """Operations are (key, op, claim, purpose, opaque target). Reject replay."""
        with self.active():
            used = self.spent()
            for attempt, op, claim, purpose, target in operations:
                require(
                    op in used
                    and purpose in METHODS
                    and re.fullmatch("C[0-9]+", claim)
                    and re.fullmatch("[a-f0-9]{32}", attempt),
                    "invalid operation",
                )
                used[op] += 1
                require(used[op] <= self.limits[op], "budget")
                new = self.db.execute(
                    """INSERT OR IGNORE INTO attempts VALUES(?,?,?,?,?,?,
                        'reserved',NULL,?)""",
                    (
                        self.run,
                        attempt,
                        op,
                        claim,
                        purpose,
                        digest(target),
                        datetime.now(timezone.utc).isoformat(),
                    ),
                )
                require(new.rowcount, "duplicate attempt")

    def deliver(self, attempt, status, result=None):
        require(status in ("ok", "blocked", "failed", "interrupted", "metadata"), "invalid outcome")
        fingerprint = digest(result)
        with self.active():
            row = self.db.execute(
                "SELECT status,result FROM attempts WHERE run=? AND id=?", (self.run, attempt)
            ).fetchone()
            require(row, "unknown attempt")
            if row[0] != "reserved":
                if tuple(row) != (status, fingerprint):
                    self.db.execute(
                        "INSERT INTO anomalies VALUES(?,?,'late or conflicting')", (self.run, attempt)
                    )
                return False
            self.db.execute(
                "UPDATE attempts SET status=?,result=? WHERE run=? AND id=?",
                (status, fingerprint, self.run, attempt),
            )
            return True

    def dispatch(self, op, claim, purpose, target, read):
        attempt = key()
        self.reserve([(attempt, op, claim, purpose, target)])
        try:
            status, data = read(target)
        except Exception:
            self.deliver(attempt, "failed")
            raise Diagnostic("adapter failed", "failed") from None
        require(self.deliver(attempt, status, data), "late delivery")
        row = self.db.execute(
            "SELECT stamp FROM attempts WHERE run=? AND id=?", (self.run, attempt)
        ).fetchone()
        return op, target, status, data, row[0], claim

    def fail(self, status):
        require(status in ("cancelled", "failed", "invalid", "unavailable"), "invalid failure")
        with self.active():
            self.db.execute(
                "UPDATE attempts SET status='interrupted' WHERE run=? AND status='reserved'", (self.run,)
            )
            self.db.execute(
                "UPDATE runs SET state=?,reason=? WHERE run=?",
                (status, "investigation " + status, self.run),
            )

    def finish(self, packet, trusted, review):
        with self.active():
            validate(packet)
            expected = dict(
                trusted,
                run_id=self.run,
                limits=self.limits,
                spent=self.spent(),
                mode="local",
                accounting="enforced",
            )
            require(all(packet[k] == v for k, v in expected.items()), "run mismatch")
            require(all(r["status"] != "reserved" for r in self.history()), "unfinished attempts")
            review(packet)
            self.db.execute("UPDATE runs SET state=? WHERE run=?", (packet["status"], self.run))
