import sqlite3
import tempfile
import threading
import unittest
import uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

from deep_search.contracts import Policy, Problem
from deep_search.engine import run
from deep_search.ledger import Ledger
from deep_search.routing import Corpus

from tests.support import fixture


def operation(kind="opens"):
    return (uuid.uuid4().hex, kind, "Q1" if kind == "queries" else "D0", "C1", "direct")


class Accounting(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "runs.sqlite"
        self.limits = {"queries": 2, "opens": 1}
        self.ledger = self.connect()
        self.rid = self.ledger.start("input", self.limits)

    def connect(self, owner="alice"):
        handle = Ledger(self.path, owner)
        self.addCleanup(handle.close)
        return handle

    def test_batch(self):
        for batch in [
            [operation("queries") for _ in range(3)],
            [operation(), operation("queries"), operation()],
            [operation()] * 2,
        ]:
            with self.assertRaises(Problem):
                self.ledger.reserve(batch)
            self.assertEqual(self.ledger.spent(), dict(queries=0, opens=0))
        op = operation()
        self.ledger.reserve([op, operation("queries")])
        self.assertEqual(self.ledger.spent(), dict(queries=1, opens=1))
        with self.assertRaisesRegex(Problem, "duplicate_attempt"):
            self.ledger.reserve([op])

    def test_failures_charged(self):
        def stop():
            raise OSError("no read")

        with self.assertRaises(OSError):
            self.ledger.dispatch(*operation()[1:], stop)
        with self.assertRaisesRegex(Problem, "budget_exhausted"):
            self.ledger.dispatch(*operation()[1:], self.fail)
        self.assertEqual(self.ledger.history()[0]["state"], "failed")

    def test_last_open_race(self):
        ready = threading.Barrier(2)
        calls = []

        def race(n):
            handle = Ledger(self.path, "alice")
            handle.id, handle.epoch = self.rid, self.ledger.epoch
            try:
                ready.wait(timeout=10)
                handle.dispatch(*operation()[1:], lambda: calls.append(n))
                return "ok"
            except Problem as exc:
                return str(exc)
            finally:
                handle.close()

        with ThreadPoolExecutor(2) as pool:
            self.assertCountEqual(pool.map(race, [1, 2]), ["ok", "budget_exhausted"])
        self.assertEqual(len(calls), 1)
        self.assertEqual(self.ledger.spent()["opens"], 1)

    def test_storage(self):
        self.ledger.db.execute("PRAGMA query_only=ON")
        with self.assertRaises(sqlite3.Error):
            self.ledger.dispatch(*operation()[1:], self.fail)
        self.assertEqual(self.ledger.history(), [])

    def test_duplicate_delivery(self):
        op = operation()
        self.ledger.reserve([op])
        for _ in range(2):
            self.assertTrue(self.ledger.record(op[0], "ok", "visible only to reader"))
        original = self.ledger.history()
        self.assertFalse(self.ledger.record(op[0], "ok", "other"))
        self.assertEqual(original, self.ledger.history())
        self.assertEqual(self.ledger.db.execute("select count(*) from anomalies").fetchone()[0], 1)
        self.assertNotIn(b"visible only", self.path.read_bytes())

    def test_resume_fencing(self):
        op = operation("queries")
        self.ledger.reserve([op])
        for owner, binding in [("bob", "input"), ("alice", "other")]:
            with self.assertRaisesRegex(Problem, "resume_denied"):
                self.connect(owner).start(binding, self.limits, self.rid)
        new = self.connect()
        new.start("input", self.limits, self.rid)
        self.assertEqual(new.history()[0]["state"], "interrupted")
        self.assertFalse(new.record(op[0], "ok", "late"))
        with self.assertRaisesRegex(Problem, "stale_writer"):
            self.ledger.record(op[0], "ok", "late")
        with self.assertRaisesRegex(Problem, "stale_writer"):
            self.ledger.reserve([operation()])
        new.dispatch(*operation("queries")[1:], lambda: [])
        self.assertEqual(new.spent()["queries"], 2)
        self.assertEqual(len({x["token"] for x in new.history()}), 2)
        new.finish("cancelled")
        with self.assertRaisesRegex(Problem, "resume_denied"):
            self.connect().start("input", self.limits, self.rid)

    def test_two_runs(self):
        def search(n):
            p = run(f"runtime? {n}", fixture("timing-corpus"), self.path)
            return p["run_id"], p["spent"]

        with ThreadPoolExecutor(2) as pool:
            a, b = list(pool.map(search, [1, 2]))
        self.assertNotEqual(a[0], b[0])
        self.assertEqual(a[1], b[1])
        self.assertEqual(self.ledger.history(), [])
        self.assertNotIn(b"runtime?", self.path.read_bytes())

    def test_terminal_failures(self):
        for failure, expected in [
            (KeyboardInterrupt, "cancelled"),
            (OSError, "failed"),
            (Problem("bad_capture"), "invalid"),
        ]:
            with patch.object(Corpus, "open", side_effect=failure):
                with self.assertRaises(
                    type(failure) if isinstance(failure, Exception) else failure
                ):
                    run(fixture("request"), fixture("timing-corpus"), self.path)
            self.assertEqual(
                self.ledger.db.execute("select state from runs order by rowid desc").fetchone()[0],
                expected,
            )

    def test_lost_process(self):
        # Simulate the process disappearing after a debit and before delivery.
        original = Ledger.dispatch

        def lose(ledger, *args):
            if args[0] == "opens" and args[1] == "D1":
                ledger.reserve([(uuid.uuid4().hex, *args[:4])])
                raise SystemExit
            return original(ledger, *args)

        req = fixture("request")
        data = fixture("timing-corpus")
        with patch.object(Ledger, "dispatch", lose), patch.object(Ledger, "finish"):
            with self.assertRaises(SystemExit):
                run(req, data, self.path, owner="alice")
        rid = self.ledger.db.execute("select id from runs order by rowid desc").fetchone()[0]
        with self.assertRaisesRegex(Problem, "resume_denied"):
            run(req, data, self.path, resume=rid, owner="alice", policy=Policy(()))
        with self.assertRaisesRegex(Problem, "resume_denied"):
            run(req, {**data, "version": "v2"}, self.path, resume=rid, owner="alice")
        p = run(req, data, self.path, resume=rid, owner="alice")
        self.assertEqual(p["run_id"], rid)
        self.assertEqual(p["spent"]["opens"], 2)
        self.assertEqual(len(p["sources"]), 1)
        self.assertEqual(p["stop"], "inaccessible")
        self.assertIn("interrupt", str(p["gaps"]).lower())

    def test_fake_finalization(self):
        # Matching the counter alone cannot authorize an answer.
        forged = {**fixture("complete"), "run_id": self.rid, "spent": dict(queries=0, opens=0)}
        with self.assertRaises(Problem):
            self.ledger.finish("complete", forged)
