"""Contrasts for affirmative methods and bounded wording checks on invented studies."""

import pytest
from deepsearch.abstracts import pair_result
from deepsearch.support import comparison_support, study_support

QUESTION = "prices of imported apples"
FIRST = "We measured prices of imported apples in France."
SECOND = "We measured costs of imported apples in Spain."


@pytest.mark.parametrize(
    ("phrase", "name"),
    [
        ("We enrolled 400 participants in Peru.", "Peru"),
        ("We sampled markets in North-Italy.", "Italy"),
        ("The sites were selected in St. Denis, France.", "France"),
        ("We conducted an observational study in Belgium.", "Belgium"),
    ],
)
def test_separate_methods_and_measured_subject(phrase, name):
    text = phrase + " We recorded prices of imported apples."
    site = study_support(text, QUESTION)[name]
    assert text[slice(*site.location)] == phrase
    assert text[slice(*site.subject[0])] == "We recorded prices of imported apples."
    assert text[site.site.start() : site.site.end()] == name


def test_passive_before_later_objective_and_mixed_negation():
    text = (
        "Walking routes were mapped in Niger. This study measured walking routes "
        "and travel time but did not measure fatigue."
    )
    assert study_support(text, "walking routes and travel time")
    assert not study_support(text, "walking routes and fatigue")
    assert not study_support(
        "This narrative review describes walking routes in Niger. " + text,
        "walking routes",
    )


def test_pronoun_requires_an_adjacent_measurement():
    sample = "We surveyed vegetable sellers in Brazil. "
    assert study_support(
        sample + "Their wages increased by 12%.", "wages of vegetable sellers"
    )
    assert not study_support(
        sample + "The economy grew. Their wages increased by 12%.",
        "wages of vegetable sellers",
    )
    assert not study_support(
        sample + "They discussed wages.", "wages of vegetable sellers"
    )


@pytest.mark.parametrize(
    "text",
    [
        "We reported prices of imported apples as 33% of Norway's national targets.",
        "We measured prices of imported apples for a survey on the France-Spain border.",
        "We measured prices of imported apples at local stores. We recommend lower prices in Italy.",
        "We enrolled people in France. We did not measure prices of imported apples.",
    ],
)
def test_incidental_or_negative_mentions_are_not_sites(text):
    assert not study_support(text, QUESTION)


def test_round_trip_is_bounded_and_has_no_abstract_input():
    calls = []

    def suggest(term, question):
        calls.append((term, question))
        return {
            "prices": ["none", "France", "two words", "costs"],
            "costs": ["prices"],
        }[term]

    pair = comparison_support([FIRST, SECOND], QUESTION, suggest)
    assert calls == [("prices", QUESTION), ("costs", "costs of imported apples")]
    assert "prices matched costs" in pair[1]["Spain"].conditions()


def test_no_rewrite_of_absent_setting_negated_term_or_two_missing_words():
    def unexpected(*args):
        pytest.fail(str(args))

    for other, topic in [
        (SECOND, "prices of local pears"),
        (SECOND + " We did not measure prices.", QUESTION),
        (SECOND.replace("costs", "prices"), QUESTION + " in France"),
        ("We measured prices of pears in Spain.", QUESTION),
        (FIRST, QUESTION),
    ]:
        comparison_support([FIRST, other], topic, unexpected)


@pytest.mark.parametrize("relation,site", [("shared", "France"), ("distinct", "Spain")])
def test_release_replays_approved_terms_and_still_requires_evidence(relation, site):
    records = [
        (
            "opens",
            str(i),
            "ok",
            {"source": {"access": "abstract"}, "facts": [{"evidence": t}]},
            "now",
            "C1",
        )
        for i, t in enumerate([FIRST, SECOND.replace("Spain", site)])
    ]
    goal = {
        "statement": QUESTION,
        "dimension": "study country",
        "next": "Check other reports.",
    }
    verdict = {"relation": relation, "source1": "France", "source2": site}

    def check(wording):
        return pair_result(goal, records, verdict, "budget", wording=wording)["claims"][
            0
        ]["dependence"]

    assert check({}) == "unknown"
    assert check({"prices": ["costs"], "costs": ["profits"]}) == "unknown"
    assert check({"prices": ["losses"], "losses": ["prices"]}) == "unknown"
    assert check({"prices": ["costs"], "costs": ["prices"]}) == (
        "shared" if site == "France" else "independent"
    )
