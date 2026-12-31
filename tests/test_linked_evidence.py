"""Counterexamples for local attribution. All places and observations are illustrative."""

import pytest
from deepsearch.abstracts import pair_result
from deepsearch.support import comparison_support, study_support

TOPIC = "rental prices"
SAMPLE = "We recruited the Ash cohort in Ghana and the Pine cohort in Kenya. "
REVERSED = "We recruited the Pine cohort in Kenya and the Ash cohort in Ghana. "


@pytest.mark.parametrize("sample", [SAMPLE, REVERSED])
@pytest.mark.parametrize(
    ("reference", "sites"),
    [
        ("the Ash cohort", {"Ghana"}),
        ("the Pine cohort", {"Kenya"}),
        ("both cohorts", {"Ghana", "Kenya"}),
        ("one cohort", set()),
        ("the latter", set()),
        ("a subgroup", set()),
    ],
)
def test_outcome_refers_to_this_cohort_only(sample, reference, sites):
    result = "We measured rental prices in " + reference + "."
    text = sample + result
    proof = study_support(text, TOPIC)
    assert set(proof) == sites
    for name, row in proof.items():
        assert text[slice(*row.site.span())] == name
        assert row.location[0] <= row.site.start() < row.location[1]
        assert result in [text[slice(*x)] for x in row.subject]
    assert set(study_support(text, TOPIC + " in Kenya")) == sites & {"Kenya"}


@pytest.mark.parametrize(
    "text",
    [
        SAMPLE.replace("Pine", "Ash") + "We measured rental prices in the Ash cohort.",
        "We recruited the Oak cohort in Chile and Peru. We measured rental prices in a subset of the Oak cohort.",
        "We enrolled the Ash cohort in Ghana. We also enrolled the Pine cohort. We measured rental prices in the Pine cohort.",
        "We enrolled Ash in Ghana. We also enrolled Pine. We measured rental prices in Pine.",
        "Silver Bay is in Finland. We recorded rental prices in Golden Bay.",
        "Silver Bay is in Finland. Other studies measured rental prices in Silver Bay.",
        "We recorded rental prices. Based on our findings, we propose several recommendations to control rental prices in Spain.",
        "We measured rental prices for cabins, the only way to stay in Peru's highlands.",
    ],
)
def test_ambiguous_or_unrelated(text):
    assert not study_support(text, TOPIC)


def test_joint_action_must_govern_measurement():
    text = (
        SAMPLE
        + "We interviewed both cohorts but measured rental prices only in the Ash cohort."
    )
    assert set(study_support(text, TOPIC)) == {"Ghana"}


def test_list_and_distinct_measurement_methods():
    for text in [
        "SETTING Italy and Portugal. We measured rental prices.",
        "We measured rental prices in Italy and Portugal.",
    ]:
        assert set(study_support(text, TOPIC)) == {"Italy", "Portugal"}
    sample = "We enrolled 54 people in Bangladesh. "
    assert not study_support(
        sample + "We measured activity using sensors and sleep duration using diaries.",
        "sleep duration using sensors",
    )
    assert study_support(
        sample + "We measured sleep duration using sensors and activity using diaries.",
        "sleep duration using sensors",
    )


def test_competing_group_and_explicit_common_coverage():
    text = "We recruited the Ash cohort in Ghana and the Pine cohort in Ghana. We enrolled the Oak cohort in Kenya. "
    assert set(
        study_support(text + "We measured rental prices in all cohorts.", TOPIC)
    ) == {"Ghana", "Kenya"}
    assert not study_support(text + "We measured rental prices in both cohorts.", TOPIC)
    assert not study_support(text + "We measured rental prices.", TOPIC)
    assert not study_support(
        SAMPLE
        + "We also enrolled the Oak cohort. We measured rental prices in all groups.",
        TOPIC,
    )


def test_named_place_reused_as_study_site():
    definition = "Silver Bay, located in eastern Finland, is heavily visited."
    measurement = "We surveyed rental prices in Silver Bay."
    text = definition + " The area covers three settlements. " + measurement
    proof = study_support(text, TOPIC)["Finland"]
    assert text[slice(*proof.location)] == definition
    assert [text[slice(*u)] for u in proof.subject] == [measurement]


def test_citations_do_not_jump_to_the_other_country():
    a = "We measured rental prices in Peru."
    b = "We recorded rental prices in Chile."
    text = a + " " + b
    proof = study_support(text, TOPIC)
    for place, sentence in [("Chile", b), ("Peru", a)]:
        assert [text[slice(*u)] for u in proof[place].subject] == [sentence]
    assert set(study_support("We surveyed commuters in Spain. " + a, TOPIC)) == {"Peru"}
    assert set(
        study_support(
            "We measured rental prices in Peru and crop yields in Chile.", TOPIC
        )
    ) == {"Peru"}


def test_competing_site_occurrences_and_subject_constraints():
    text = (
        "We recruited 320 participants in Canada. We studied rental prices in Canada."
    )
    proof = study_support(text, TOPIC)["Canada"]
    assert proof.site.start() == text.rindex("Canada")
    assert not study_support(
        "We measured summer prices in Peru. We measured winter prices in Chile.",
        "summer prices in Chile",
    )


@pytest.mark.parametrize("first", [True, False])
def test_reciprocal_word_is_checked_at_its_own_site(first):
    topic = "prices of imported toys"
    lines = [
        "We measured costs of imported toys in Norway.",
        "We measured costs of local toys in Spain.",
    ]
    if first:
        lines.reverse()
    source = " ".join(lines)
    original = "We measured prices of imported toys in Spain."
    calls = []

    def suggest(term, _):
        calls.append(term)
        return {"prices": ["costs"], "costs": ["prices"]}[term]

    a, b = comparison_support([original, source], topic, suggest)
    assert list(a) == ["Spain"]
    assert list(b) == ["Norway"]
    assert calls == ["prices", "costs"]
    records = [
        (
            "opens",
            str(i),
            "ok",
            {"source": {"access": "abstract"}, "facts": [{"evidence": t}]},
            "now",
            "C1",
        )
        for i, t in enumerate([original, source])
    ]
    goal = {"statement": topic, "dimension": "study country", "next": "Read more."}
    for other, relation, expected in [
        ("Spain", "shared", "unknown"),
        ("Norway", "distinct", "independent"),
    ]:
        result = pair_result(
            goal,
            records,
            {"source1": "Spain", "source2": other, "relation": relation},
            "budget",
            wording={"prices": ["costs"], "costs": ["prices"]},
        )
        assert result["claims"][0]["dependence"] == expected


def test_narrower_scope_requires_a_link_to_the_method():
    sample = "We recruited the Ash cohort in Ghana and the Pine cohort in Ghana."
    text = (
        sample
        + " The Ash cohort used trackers. We measured sleep duration in the Pine cohort."
    )
    assert study_support(text, "sleep duration")
    assert not study_support(text, "sleep duration using trackers")
    assert not study_support(
        "We measured sleep quality and exercise duration in Chile.", "sleep duration"
    )


def test_qualified_site_and_clauses():
    s = "We measured food expenses in response to disruptions experienced by families in Ecuador."
    assert study_support(s, "food expenses")
    assert not study_support(s, "disruptions")
    assert not study_support(
        "We measured food expenses in response to policy changes in Ecuador.",
        "food expenses",
    )
    assert not study_support(
        "We measured visitor numbers using a scale validated in Kenya.",
        "visitor numbers",
    )


def test_form_variation_does_not_remove_constraints():
    assert study_support(
        "We analysed neighborhood changes in France.", "neighbourhood changes"
    )
    assert not study_support(
        "We analysed neighborhood changes in France.", "rural neighbourhood changes"
    )


def test_repeated_country_and_shared_study_population():
    assert study_support(
        "We surveyed rental prices in Italy. We recruited households in rural and urban Italy.",
        "rental prices among households",
    )
    assert not study_support(
        "We surveyed rental prices in Italy. We recruited households in rural and urban Germany.",
        "rental prices among households",
    )
    assert set(
        study_support(
            "We surveyed households in three regions. We measured rental prices in Argentina and in Uruguay.",
            "rental prices among households",
        )
    ) == {"Argentina", "Uruguay"}


def test_wording_must_be_part_of_the_observation():
    first = "We measured rental prices in city markets in Spain."
    second = "We surveyed costs in Portugal. We conducted a survey in Finland. The costs of rental in city markets are important."
    a, b = comparison_support(
        [first, second],
        "rental prices in city markets",
        lambda w, q: ["costs"] if w == "prices" else ["prices"],
    )
    assert a and not b
