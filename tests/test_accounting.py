import sqlite3
from concurrent.futures import ThreadPoolExecutor
from copy import copy
from threading import Barrier

import pytest
from deepsearch.contracts import Diagnostic
from deepsearch.frozen import Frozen, timing
from deepsearch.hosted import Hosted
from deepsearch.ledger import Ledger, key
from deepsearch.runner import investigate, stalled

LIMITS = dict(queries=2, opens=1)


def operation(op="opens"):
    return key(), op, "C1", "origin", "a"


def test_batch_failure_and_duplicates(tmp_path):
    j = Ledger(tmp_path, "a", "input", LIMITS)
    with pytest.raises(Diagnostic):
        j.reserve([operation("queries"), operation(), operation()])
    assert j.spent() == dict(queries=0, opens=0)
    attempt = operation()
    j.reserve([attempt])
    assert j.deliver(attempt[0], "ok", "source")
    assert not j.deliver(attempt[0], "ok", "source")
    assert not j.deliver(attempt[0], "ok", "changed")
    assert j.db.execute("select count(*) from anomalies").fetchone()[0] == 1
    assert len(j.history()) == 1
    j.db.close()


def test_atomic_last_unit_and_isolation(tmp_path):
    j = Ledger(tmp_path, "a", "input", LIMITS)
    barrier = Barrier(2)
    calls = []

    def worker(_):
        session = copy(j)
        session.db = sqlite3.connect(tmp_path / "runs.sqlite")
        barrier.wait()
        try:
            session.dispatch("opens", "C1", "origin", "a", lambda n: ("ok", calls.append(n)))
        except Diagnostic as exc:
            assert str(exc) == "budget"
        finally:
            session.db.close()

    with ThreadPoolExecutor(2) as pool:
        list(pool.map(worker, range(2)))
    other = Ledger(tmp_path, "b", "input", LIMITS)
    assert calls == ["a"] and not other.history()
    other.reserve([operation()])
    assert other.run != j.run and len(other.history()) == len(j.history()) == 1
    j.db.close()
    other.db.close()


def test_crash_and_fencing(tmp_path):
    j = Ledger(tmp_path, "a", "input", LIMITS)
    op = operation("queries")
    j.reserve([op])
    for owner, data in [("b", "input"), ("a", "wrong")]:
        with pytest.raises(Diagnostic):
            Ledger(tmp_path, owner, data, LIMITS, j.run)
    k = Ledger(tmp_path, "a", "input", LIMITS, j.run)
    with pytest.raises(Diagnostic):
        j.deliver(op[0], "ok")
    assert not k.deliver(op[0], "ok")
    assert k.spent()["queries"] == 1 and k.history()[0]["status"] == "interrupted"
    with pytest.raises(Diagnostic):
        k.reserve([op])
    k.reserve([operation("queries")])
    assert k.spent()["queries"] == 2
    k.fail("cancelled")
    with pytest.raises(Diagnostic):
        Ledger(tmp_path, "a", "input", LIMITS, j.run)
    j.db.close()
    k.db.close()


def test_crash_during_open(tmp_path, monkeypatch):
    original = Frozen.open

    def crash(self, name):
        raise SystemExit

    monkeypatch.setattr(Frozen, "open", crash)
    q = "Did caching alone halve runtime?"
    with pytest.raises(SystemExit):
        investigate(q, *timing(q), tmp_path, "owner")
    db = sqlite3.connect(tmp_path / "runs.sqlite")
    run = db.execute("SELECT run FROM runs").fetchone()[0]
    monkeypatch.setattr(Frozen, "open", original)
    p = investigate(q, *timing(q), tmp_path, "owner", resume=run)["packet"]
    assert p["spent"]["opens"] == 2 and len(p["sources"]) == 1
    assert db.execute("SELECT status FROM attempts ORDER BY rowid").fetchall() == [
        ("interrupted",),
        ("ok",),
    ]
    db.close()


def test_no_dispatch_on_failed_storage(tmp_path):
    j = Ledger(tmp_path, "a", "input", LIMITS)
    j.db.execute("PRAGMA query_only=ON")
    with pytest.raises(sqlite3.Error):
        j.dispatch("opens", "C1", "origin", "a", lambda _: pytest.fail("dispatched"))
    assert not j.history()
    j.db.close()


def test_host_scope_and_stream():
    web = "web:public"
    req = dict(version=1, question="secret", limits=LIMITS)
    with pytest.raises(Diagnostic):
        Hosted(dict(req, require_enforcement=True), [web])
    with pytest.raises(Diagnostic):
        Hosted(req, [web], public=False).admit(web, "queries", ["secret"], bool)
    h = Hosted(req, [web])
    with pytest.raises(Diagnostic):
        h.admit(web, "queries", ["a", "b", "c"], bool)
    h.admit(web, "queries", ["a", "b"], bool)
    h.observe("queries", True)
    h.observe("opens", False)
    assert h.events == [("queries", "metadata"), ("opens", "interrupted")]
    assert h.accounting()["spent"] == dict(queries=None, opens=None)
    with pytest.raises(Diagnostic):
        h.admit(web, "queries", ["c"], bool)
    with pytest.raises(Diagnostic):
        h.accept({}, False, bool)


def test_retry_and_progress():
    goal = dict(id="C1", topic="speed")
    q = ("queries", "method", "ok", [], None, "C1")
    r = ("queries", "result", "ok", [], None, "C1")
    doc = ("opens", "a", "ok", dict(facts=[dict(topic="speed", origin="E1", value="4")]), None, "C1")
    assert not stalled(goal, [q, q])
    assert stalled(goal, [q, r])
    assert not stalled(goal, [q, r, doc, q])
    assert stalled(dict(goal, topic="volume"), [q, r, doc])
