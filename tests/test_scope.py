"""Invented contrasts for geographic selection and release. No benchmark IDs."""

from deepsearch.locations import (
    covers_subject,
    initial_choice,
    location_ranker,
    locations,
    primary_report,
)
from deepsearch.runner import choose


def test_require_subject_setting_and_method_separately():
    q = "Frog density in wet meadows from acoustic sensors"
    text = "We estimated frog density in wet meadows. Acoustic sensors recorded calls."
    assert covers_subject(text, q)
    for old, new in [("frog", "beetle"), ("meadows", "forests"), ("sensors", "models")]:
        assert not covers_subject(text.replace(old, new), q)
    assert not covers_subject("Water levels in Oslo.", "Garden irrigation?")
    assert not covers_subject("We ran a survey in Spain.", "Two countries?")


def test_modifiers_restrict_scope_even_when_the_head_is_correct():
    q = "Tool use among novice artisans"
    t = "We examined tool use among artisans in Iceland."
    assert not covers_subject(t, q)
    assert covers_subject(t.replace("artisans", "novice artisans"), q)
    assert not covers_subject(
        "We counted moths with cameras.", "Moths with infrared cameras"
    )
    assert covers_subject(
        "We counted moths with infrared cameras.", "Moths with infrared cameras"
    )
    assert covers_subject("Sledding in winter", "Sledding in winter")


def test_named_data_source_does_not_establish_geography():
    q = "Transit use"
    intro = "We studied transit use in the Brazil Household Panel."
    assert not locations(intro, q, for_evidence=True)
    text = intro + " We measured transit use in Brazil."
    match = locations(text, q, for_evidence=True)["Brazil"]
    assert match.start() == text.rindex("Brazil")
    assert not locations(
        "We examined the data from the US Coastal Survey.", q, for_evidence=True
    )


def test_secondary_accounts_and_original_measurements():
    assert not primary_report("A review of color terms", "We discuss data.")
    assert not primary_report("Color terms", "A history of changes in language.")
    assert primary_report(
        "Color terms", "We designed a survey based on a literature review."
    )


def test_named_project_alone_and_real_participation():
    q = "Winter pollen dispersal using cameras"
    first = "We calibrated cameras during the Winter Pollen Project."
    assert not covers_subject(first, q)
    assert covers_subject(first + " We measured pollen dispersal.", q)
    assert covers_subject("Trapping was used in forests.", "Trap use in forests")
    assert not covers_subject("Spring levels in Canada.", "Spring runoff")


def test_keep_web_order_unless_the_new_title_covers_constraints():
    titles = {
        "a": "Root growth in clay soils",
        "b": "Root growth in Spain",
        "c": "Root growth in clay soils in Kenya",
    }
    q = "Root growth in clay soils"
    assert initial_choice(dict(list(titles.items())[:2]), q) == "a"
    assert initial_choice(titles, q) == "c"
    assert initial_choice({"z": titles["c"], **titles}, q) == "z"
    assert initial_choice({"a": "A review of root growth", "b": titles["a"]}, q) == "b"
    assert initial_choice(titles, "Unrelated phrase") == "a"


def test_chooser_exposes_first_selection_only_for_opted_in_adaptive_country():
    cards = {
        k: {
            "title": t,
            "listed": True,
            "primary": False,
            "topic": None,
            "correction": False,
        }
        for k, t in [("a", "A review of rain gauges"), ("b", "Rain gauges in France")]
    }
    goal = {
        "id": "C1",
        "dimension": "study country",
        "statement": "Rain gauges",
        "topic": "report",
        "kind": "replication",
    }

    def first(adaptive, enabled):
        action, _ = choose(
            [goal],
            [{"state": "unresolved", "next_check": "more"}],
            {"C1": []},
            [],
            cards,
            [],
            False,
            ["scope"],
            {"queries": 0, "opens": 2},
            adaptive,
            title_first=enabled,
        )
        assert action
        return action[-1]

    assert first(True, True) == "b"
    assert first(False, True) == first(True, False) == "a"
    goal["dimension"] = "experiment"
    assert first(True, True) == "a"


def test_an_isolated_geographic_keyword_does_not_dominate_the_subject():
    rank = location_ranker(
        "We recorded mountain runoff in Laos.", "Mountain runoff and river flow"
    )
    assert rank("Mountain runoff near the western border of Canada") < rank(
        "River in Belgium"
    )


def test_country_list_and_first_abstract_vocabulary_are_not_independent_votes():
    rank = location_ranker("We mapped seagrass meadows in Canada.", "Seagrass meadows")
    assert rank("Seagrass meadows in Italy") < rank(
        "Seagrass meadows in France, Spain and Chile"
    )
