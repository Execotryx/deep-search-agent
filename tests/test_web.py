"""Offline regressions for live host boundaries, routing, extraction and independent scoring."""

import json

import pytest
from deepsearch.abstracts import candidates, title_ranker
from deepsearch.contracts import Diagnostic
from deepsearch.hosted import Hosted
from deepsearch.ledger import digest
from deepsearch.locations import country, locations

from evaluation import web
from evaluation.web_audit import reachable
from evaluation.web_score import grade


def test_ranking_is_bound_to_question_and_scope():
    q = web.QUESTIONS[0]
    page = {
        "id": q["id"],
        "request": {"search_query": [{"q": q["topic"], "domains": [web.DOMAIN]}]},
        "records": [{"id": "12", "title": "A"}, {"id": "13", "title": "B"}],
    }
    assert next(web.cases([page], 0, 1))["input"]["query"] == q["topic"]
    for bad in ("12", "1?redirect=x", "../file", "0"):
        page["records"][1]["id"] = bad
        with pytest.raises(Diagnostic):
            list(web.cases([page], 0, 1))
    with pytest.raises(Diagnostic):
        list(web.cases([], 0, 1))
    with pytest.raises(Diagnostic):
        web.fetch("1%20OR%202")


def test_cache_integrity_and_changed_capture(tmp_path, monkeypatch):
    monkeypatch.setattr(web, "fetch", lambda _: "First abstract.")
    a = web.lookup("1", tmp_path, False)
    monkeypatch.setattr(web, "fetch", lambda _: "Another abstract.")
    assert web.lookup("1", tmp_path, True) == a
    with pytest.raises(Diagnostic):
        web.lookup("1", tmp_path, False)
    (tmp_path / "1.json").write_text(json.dumps(dict(a, text="tampered")))
    with pytest.raises(Diagnostic):
        web.lookup("1", tmp_path, True)


@pytest.mark.parametrize(
    "text",
    [
        "We surveyed Lake Como and the Alps with a GIS tool.",
        "The region stretches from a bay to the North China Plain.",
        "The test passed the water standard of Japan.",
        "The threshold was set by an agency in Canada.",
        "A genus distributed from Peru to Uruguay.",
        "Previous studies in Denmark used another approach.",
        "We surveyed lakes. Clothing sales in Peru were flat.",
        "This systematic review covers studies in Egypt.",
    ],
)
def test_non_site_mentions_are_not_evidence(text):
    assert not locations(text, "Lake survey")


def test_threshold_estimated_at_the_site_is_not_a_foreign_standard():
    text = (
        "We measured a local threshold in two study areas located in Corsica, France."
    )
    assert list(locations(text, "Groundwater contamination")) == ["France"]


def test_location_does_not_override_scope_or_material():
    assert not locations("We sampled farms in Spain.", "Studies in the Rhine Valley?")
    assert not locations(
        "We measured lead in dust collected from four river water plants in Peru.",
        "Reports on lead in river water?",
    )
    assert locations(
        "We measured lead in water collected from several river sites in Peru.",
        "Reports on lead in river water?",
    )


def test_equipment_does_not_establish_its_setting():
    q = "Do two studies of offshore installations name different countries?"
    assert not locations("We surveyed turbine owners in Denmark.", q)
    assert not locations("We surveyed onshore sites in Denmark.", q)
    assert locations("We surveyed off-shore sites in Denmark.", q)


def test_named_method_and_administrative_mentions():
    q = "Are the studies based on isotope ratios?"
    assert not locations("We dated the deposits in Ghana with pollen.", q)
    assert locations("We measured isotopes in Ghana.", q)
    assert not locations("We surveyed the Basin of Mexico.")
    assert not locations("We used a report from Jamaica Fisheries Commission.")
    assert "Sweden" in locations("The study area was Sweden.")


def test_method_sentences_and_canonical_positions():
    assert "Botswana" in locations(
        "The experiment was carried out at Station A, Botswana.", "Grain yields?"
    )
    assert "Iceland" in locations("A case study in Reykjavik (Iceland).", "Cycling?")
    text = "In the United States many people commute. We measured distance in Detroit, USA."
    assert list(locations(text)) == ["USA"]


def test_aliases_and_location_routing():
    first = "We studied lakes in Oregon, USA."
    assert candidates(first, web.DIMENSION) == ["USA", "unknown"]
    assert country("U.S.A.") == country("United States")

    rank = title_ranker(first, "Two countries for lake surveys?", web.DIMENSION)

    assert rank("Lake survey in Finland") < rank("Lake survey in the United States")
    assert rank("Lake survey in Finland") < rank(
        "Lake survey systematic review in Norway"
    )
    assert rank("Lake survey in Finland") < rank("Wine sales in Finland")


class Model:
    def select(self, first, titles):
        assert first.endswith("USA.") and titles == {"2": "Second", "3": "Third"}
        return "3"

    def read(self, texts):
        a, b = [candidates(t, web.DIMENSION)[0] for t in texts]
        return {"source1": a, "source2": b, "relation": "distinct"}


def run_pair(adaptive, texts):
    q = web.QUESTIONS[0]
    data = {
        "query": q["topic"],
        "question": "Two countries for lake sampling?",
        "corpus": {
            "sources": [
                {"id": str(i + 1), "title": t}
                for i, t in enumerate(["First", "Second", "Third"][: len(texts)])
            ]
        },
    }
    host = Hosted(
        {"version": 1, "question": data["question"], "limits": web.LIMITS},
        [web.SCOPE],
        mode="live",
    )
    trace = []

    def open_record(pmid):
        text = texts[int(pmid) - 1]
        return {
            "text": text,
            "status": "ok" if text else "metadata",
            "accessed_at": "2026-12-01T00:00:00Z",
            "sha256": digest(text),
        }

    p = web.investigate_web(data, host, Model(), adaptive, open_record, trace)
    assert p["spent"] == {"queries": None, "opens": min(len(texts), 2)}
    assert host.used["queries"] == 1
    return p, [t["pmid"] for t in trace]


def test_only_second_route_changes_and_best_site_is_cited():
    texts = [
        "We sampled lakes in Oregon, USA.",
        "We sampled lakes in the U.S.",
        "Previous studies in Sweden were limited. We sampled lakes in Sweden.",
    ]
    c, opened = run_pair(False, texts)
    assert opened == ["1", "2"] and c["claims"][0]["dependence"] == "shared"
    d, opened = run_pair(True, texts)
    assert opened == ["1", "3"] and d["status"] == "complete"
    assert d["observations"][1]["position"].startswith(
        f"abstract characters {texts[2].rindex('Sweden') + 1}–"
    )


@pytest.mark.parametrize(
    "texts",
    [
        [],
        [""],
        ["We studied lakes in Canada."],
        ["", "We studied lakes in New Zealand."],
    ],
)
def test_incomplete_search_and_inaccessible_text_fail_closed(texts):
    p, _ = run_pair(True, texts)
    assert p["status"] == "partial" and p["observations"] == []
    assert p["stop"] == ("inaccessible" if "" in texts else "limited")


def test_reachability_needs_two_documents_and_an_eligible_first():
    cards = [{"id": n} for n in "abc"]
    assert reachable(cards, {"a": [], "b": ["USA", "Canada"], "c": []}) == []
    assert reachable(cards, {"a": [], "b": ["USA", "Canada"], "c": ["US"]}) == [(2, 3)]


@pytest.mark.parametrize(
    ("a", "b"), [("Turkey", "Türkiye"), ("Republic of Ireland", "Ireland"), ("UK", "U.K.")]
)
def test_offline_aliases_do_not_create_spurious_retrieval_opportunities(a, b):
    cards = [{"id": "1"}, {"id": "2"}]
    assert reachable(cards, {"1": [a], "2": [b]}) == []
    assert reachable(cards, {"1": [a], "2": [b, "Japan"]}) == [(1, 2)]


def test_scorer_does_not_credit_alias_or_wrong_evidence():
    row = {
        "question": "W01",
        "family": "test",
        "arm": "C",
        "missing": False,
        "run_id": "u",
        "settings": {"ranking": ["12", "13"]},
        "trace": [{"pmid": n, "status": "ok"} for n in ("12", "13")],
        "raw": {},
        "dependence": "independent",
        "operations": web.LIMITS,
        "calls": 2,
        "tokens": 1,
        "seconds": 1,
        "evidence": ["USA", "U.S."],
    }
    duplicate = grade(row, {"12": ["USA"], "13": ["U.S."]})
    assert duplicate["unsupported"] and duplicate["retrieval_failure"]
    ignored = grade(row, {"12": ["USA"], "13": ["Canada"]})
    assert ignored["use_failure"] and not ignored["correct"]
