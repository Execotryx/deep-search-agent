"""Title routing contracts. No live questions, rankings or evaluation keys."""

from itertools import permutations

from deepsearch.locations import applicable, covers_subject, location_ranker, locations

from evaluation.compare import assign
from evaluation.web import DIMENSION, LIMITS, PreviousReader, Reader
from evaluation.web_score import localized, summarize


def test_site_near_the_claim_beats_extra_distant_search_terms():
    rank = location_ranker(
        "We sampled lakes in Canada.", "Water acidity in alpine lakes?"
    )
    direct = "Lake acidity in Chile"
    diffuse = (
        "Alpine lake water acidity and an appendix on municipal regulations in Chile"
    )
    assert rank(direct) < rank(diffuse)
    assert rank(direct) == rank(
        "Lake acidity in Chile and a discussion of lake acidity"
    )
    assert rank(direct) < rank("A review of lake acidity in Chile")
    assert rank(direct) < rank("Lake acidity in Canada")
    assert rank("Lake acidity in Canada") > rank("Lake acidity across three watersheds")


def test_country_aliases_have_equal_distance_and_titles_cannot_inject_markers():
    rank = location_ranker("We studied turtles in the UK.", "Turtle habitat?")
    assert rank("Turtle habitat in United States") == rank("Turtle habitat in U.S.")
    assert rank("Turtle habitat in Canada") < rank("Turtle habitat in United Kingdom")
    assert rank("Turtle habitat @") == rank("Turtle habitat")
    assert rank("Fish stocks in France") > rank("Turtle habitat in slow streams")


def test_context_feedback_changes_the_choice_when_countries_are_hidden():
    a = "Fish abundance in mountain streams"
    b = "Fish abundance in lake sediments"
    question = "Fish abundance?"
    streams = location_ranker(
        "We measured fish abundance in mountain streams in Spain.", question
    )
    lake = location_ranker(
        "We measured fish abundance in lake sediments in Spain.", question
    )
    unrelated = location_ranker("We sampled lake sediments in Spain.", question)
    assert unrelated(a) == unrelated(b)
    assert streams(a) < streams(b)
    assert lake(b) < lake(a)
    empty = location_ranker("Lake sediments without a study site.", question)
    assert empty(a) == empty(b)


def test_distinct_words_and_nearest_site_not_keyword_repetition():
    rank = location_ranker("We measured tides in Ireland.", "Tides?")
    assert rank("Tides in Italy") == rank("Tides in Italy and more tides")
    assert rank("Tides in Italy") < rank(
        "France and Spain with tidal data and tides in Italy"
    )
    assert rank("Tides in Italy") < rank("Tides and long historical context in Italy")


def test_policy_uses_title_content_ignoring_ids_and_order(monkeypatch):
    monkeypatch.setattr(Reader, "infer", lambda self, task, fields: {"pick": "bad"})
    previous = PreviousReader("Snow cover?", DIMENSION, "test")
    revised = Reader("Snow cover?", DIMENSION, "test")
    first = "We studied snow in France."
    pairs = [
        ("good", "Snow cover in Peru"),
        ("bad", "Snow cover and air quality regulations in Laos"),
    ]
    for order in permutations(pairs):
        assert previous.select(first, dict(order)) == "bad"
        assert revised.select(first, dict(order)) == "good"
    assert revised.select(first, {"bad": pairs[0][1], "good": pairs[1][1]}) == "bad"


def test_full_subject_can_beat_a_country_on_an_adjacent_subject():
    rank = location_ranker("We studied forests in Laos.", "Forest canopy density?")
    assert rank("Forest canopy density across habitats") < rank("Canopy height in Peru")
    assert rank("Forest canopy density in Laos") > rank("Forest canopy density")


def test_specificity_and_requested_joint_outcomes():
    assert not covers_subject(
        "Garden yield was high.", "Rainfall and garden irrigation?"
    )
    assert not covers_subject(
        "Garden design in cities.", "Garden design and drainage in cities?"
    )
    assert not covers_subject(
        "Drainage and garden design.", "Garden design and drainage in cities?"
    )
    assert covers_subject(
        "Drainage and garden design in three cities.",
        "Garden design and drainage in cities?",
    )
    assert not applicable("We used cost models.", "Based on hourly labor cost models?")
    assert applicable(
        "We measured hourly labor cost.", "Based on hourly labor cost models?"
    )


def test_distinguish_background_from_study_results():
    background = (
        "Orchards in Ghana are widespread. In this study we surveyed local orchards."
    )
    assert not locations(background, "Orchards?")
    finding = "Our analyses reveal a decline in crop yields in Ghana."
    assert "Ghana" in locations(finding, "Orchards?")


def test_three_arm_assignment_and_differences():
    case = {"id": "test", "family": "f", "input": {"corpus": {"sources": []}}}
    jobs = assign([case], 42, 1, LIMITS, arms=("C", "D0", "D"))
    assert {j["arm"] for j in jobs} == {"C", "D0", "D"}
    assert all(j["settings"] == jobs[0]["settings"] for j in jobs)
    assert [localized(f"W{x}") for x in (1, 2, 3, 4)] == [False, False, True, True]
    assert [localized(f"W{x}") for x in (81, 82, 83, 84)] == [False, False, False, True]
    rows = []
    for j in jobs:
        win = j["arm"] == "D"
        rows.append(
            {
                **j,
                "rank": 3 if win else 2,
                "local": False,
                "missing": False,
                "correct": win,
                "captured": win,
                "use_failure": False,
                "unsupported": False,
                "unsupported_shared": False,
                "retrieval_failure": not win,
                "dependence": "independent" if win else "unknown",
                "opens": 2,
                "calls": 2,
                "tokens": 100,
                "seconds": 1,
            }
        )
    stats = summarize(rows)
    assert stats["versus_previous"]["D_wins"] == stats["paired"]["D_wins"] == 1
