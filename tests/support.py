from deep_search.contracts import REF, read
from deep_search.engine import run


def fixture(name):
    return read(REF / "examples" / (name + ".json"))


def source(name, **fields):
    return {
        "locator": "fixture:test/" + name,
        "position": "line 1",
        "content": "Measured runtime 4 s.",
        "value": "4 s",
        "conditions": "task A",
        **fields,
    }


def case(question, rows, *, queries=6, opens=12, **options):
    req = {"version": 1, "question": question, "limits": {"queries": queries, "opens": opens}}
    return run(
        req, {"scope": "fixture:test", "version": "v1", "sources": rows}, ":memory:", **options
    )


def measures():
    return [
        source("first", origin="E1", dataset="A", role="primary"),
        source("copy", role="summary", cites="fixture:test/first"),
        source("second", origin="E2", dataset="A", role="primary"),
    ]
