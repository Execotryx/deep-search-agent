"""Offline regressions from live routing and attribution failures."""

import pytest
from deepsearch.abstracts import candidates, event_day, priority
from deepsearch.contracts import Diagnostic
from deepsearch.runner import investigate

from evaluation.fetch import parse
from evaluation.live import LIMITS, Reader


def test_public_abstract():
    page = '<meta name="citation_title" content="A &amp; B"><blockquote class="abstract mathjax"><span>Abstract:</span>Example   1.</blockquote> arXiv:1901.12345v2'
    item = parse(page, "1901.12345")
    assert item["abstract"] == "Example 1." and item["title"] == "A & B"
    with pytest.raises(ValueError):
        parse(page, "1901.12346")


def test_dates_and_experiment_names():
    assert event_day("May 23, 2018") == event_day("GW180523")
    assert event_day("GW180524") != event_day("GW180523")
    assert candidates("The NOVA detector measured ZZ at 42 GeV.", "detector experiment") == [
        "NOVA",
        "unknown",
    ]
    assert priority(
        "Combined measurement", "", "Discovery excluding combined studies", "detector experiment"
    )[0]
    assert priority("Event GW180523", "May 23, 2018", "Two mergers?", "merger event")[2]
    assert priority("Radio flux", "", "Two detectors?", "gamma-ray instrument")[1]


def data(texts) -> dict:
    docs = []
    for n, text in zip("abc", texts):
        docs.append(
            dict(
                id=n,
                title=n,
                locator="fixture:lab/" + n,
                access="abstract",
                content=text,
                facts=[
                    dict(
                        evidence=text, value=text, topic="report", position="abstract", conditions="same"
                    )
                ],
            )
        )
    return dict(scope="fixture:lab", version="v1", sources=docs)


class Stub:
    revision = "test"

    def __init__(self, a, b, pick="c"):
        self.names = [a, b]
        self.pick = pick
        self.seen = []

    def select(self, first, titles):
        assert set(titles) == {"b", "c"}
        return self.pick

    def read(self, texts):
        self.seen = texts
        return dict(source1=self.names[0], source2=self.names[1], relation="distinct")


def ask(tmp_path, docs, model, dim, adaptive=True):
    goal = dict(
        kind="replication",
        topic="report",
        dimension=dim,
        statement="Different origins?",
        next="Verify reports.",
    )
    return investigate(
        dict(version=1, question=goal["statement"], limits=LIMITS),
        docs,
        [goal],
        tmp_path,
        "owner",
        adaptive=adaptive,
        pair_reader=model,
    )["packet"]


@pytest.mark.parametrize(
    "dim,left,right,expected",
    [
        ("merger event", "May 23, 2018", "GW180523", "shared"),
        ("merger event", "GW180523_123456", "GW180523_234556", "unknown"),
        ("merger event", "GW180523", "GW180524", "independent"),
        ("dataset family", "TestNet Challenge", "TestNet classification", "shared"),
        ("data year", "2018", "2018", "shared"),
        ("gamma-ray instrument", "CCD gamma-ray", "RAD radio", "unknown"),
    ],
)
def test_reader_boundaries(tmp_path, dim, left, right, expected):
    reader = Stub(
        left.split()[0] if "Challenge" in left or "instrument" in dim else left, right.split()[0]
    )
    p = ask(tmp_path, data([left, "ignored", right]), reader, dim)
    assert reader.seen == [left, right]
    assert p["spent"] == LIMITS and p["claims"][0]["dependence"] == expected
    assert (p["status"] == "complete") == (expected == "independent")


def test_enforced_routing(tmp_path):
    docs = data(["GW180523", "GW180524", "GW180525"])
    reader = Stub("GW180523", "GW180525")
    p = ask(tmp_path, docs, reader, "merger event", False)
    assert reader.seen == ["GW180523", "GW180524"] and p["status"] == "partial"
    with pytest.raises(Diagnostic):
        ask(tmp_path, docs, Stub("x", "y", pick="outside"), "merger event")


def test_position_bias(monkeypatch):
    seen = []

    def reply(self, task, fields):
        seen.append(task)
        return {"pick": "b"}

    monkeypatch.setattr(Reader, "infer", reply)
    r = Reader("Two different reports?", "merger event", "test")
    options = {"b": "Related GW180523", "c": "Other GW180524"}
    assert (
        r.select("May 23, 2018", options)
        == r.select("May 23, 2018", dict(reversed(options.items())))
        == "c"
    )
    assert seen[0] == seen[1]


def test_alias_requires_both_titles():
    from deepsearch.abstracts import same_project

    labels = ["National Astronomy Research Laboratory", "NARLab"]
    assert same_project(labels, ["NARLab study", "First NARLab data"])
    assert not same_project(labels, ["Unrelated study", "NARLab data"])
    assert candidates("The A2B collaboration tests its CD detector.", "accelerator experiment") == [
        "A2B",
        "unknown",
    ]
    assert candidates("New NetModel scores on TestNet classification.", "dataset family") == [
        "TestNet",
        "unknown",
    ]


def test_data_releases_share_mission():
    for release in ["DR2", "EDR3", "Data Release 4"]:
        assert candidates(f"Nova {release} catalog", "satellite mission") == ["Nova", "unknown"]


def test_missing_capture_does_not_reach_adviser(tmp_path):
    docs = data(["GW180523", "GW180524", "GW180525"])
    docs["sources"][0]["read"] = False
    reader = Stub("GW180523", "GW180524", pick="unavailable")
    p = ask(tmp_path, docs, reader, "merger event")
    assert p["status"] == "partial" and not reader.seen
