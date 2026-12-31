"""Synthetic contrasts for site and subject evidence. No live records or keys."""

import pytest
from deepsearch.abstracts import pair_result, title_ranker
from deepsearch.locations import covers_subject
from deepsearch.support import study_support

TOPIC = "spring flower counts"
DIRECT = "We measured spring flower counts in Brazil."


@pytest.mark.parametrize(
    "text",
    [
        "We measured spring seed counts in Brazil.",
        "Spring flower counts declined. We studied fuel prices in Brazil.",
        "We studied prices in Brazil in the context of spring flower counts.",
        "We did not measure spring flower counts in Brazil.",
        "We measured spring flower counts from the Brazil Weather Office database.",
        "Spring flower counts concern many in Brazil. We used national records.",
        "We estimated spring flower counts using data from the Brazil Weather Survey.",
        "We measured spring flower counts in Panama City.",
        "Previous studies measured spring flower counts in Brazil.",
    ],
)
def test_contrasts_do_not_supply_study_support(text):
    assert not study_support(text, TOPIC)


def test_distinguishing_modifier_cannot_be_omitted_even_in_longer_phrases():
    assert not covers_subject(
        "We measured winter river flows.", "winter river peak flows"
    )
    assert covers_subject("We counted spring flowers.", TOPIC)


def test_nonadjacent_site_and_result_have_exact_bounded_positions():
    a = "Data were collected from three sites in Peru."
    b = "The district covers a large valley."
    c = "We measured spring flower counts there."
    text = f"{a} {b} {c}"
    proof = study_support(text, TOPIC)["Peru"]
    assert text[slice(*proof.location)] == a
    assert [text[slice(*span)] for span in proof.subject] == [c]
    assert proof.site.start() == text.index("Peru")
    assert proof.site[0] == "Peru"


def test_role_is_checked_per_mention_and_per_source():
    text = "We used the Brazil Weather Office archive. " + DIRECT
    assert study_support(text, TOPIC)["Brazil"].site.start() == text.rindex("Brazil")
    other = "We studied rainfall in Chile. The Brazil Weather Office provided data."
    assert set(study_support(other, "Rainfall")) == {"Chile"}


def _pair(other, country, relation):
    goal = {
        "dimension": "study country",
        "statement": TOPIC,
        "next": "Inspect another sample.",
    }
    records = [
        (
            "opens",
            str(i),
            "ok",
            {"source": {"access": "abstract"}, "facts": [{"evidence": t}]},
            "now",
            "C1",
        )
        for i, t in enumerate([DIRECT, other])
    ]
    verdict = {"source1": "Brazil", "source2": country, "relation": relation}
    return pair_result(goal, records, verdict, "budget")


@pytest.mark.parametrize(
    ("site", "kind"), [("Brazil", "shared"), ("Chile", "distinct")]
)
def test_disputed_or_shared_reports_need_both_supports(site, kind):
    bad = _pair(f"We measured spring pollen counts in {site}.", site, kind)
    assert bad["claims"][0]["dependence"] == "unknown"
    assert len(bad["observations"]) == 1
    good = _pair(DIRECT.replace("Brazil", site), site, kind)
    assert good["claims"][0]["dependence"] == (
        "shared" if kind == "shared" else "independent"
    )
    assert all("Subject evidence" in o["conditions"] for o in good["observations"])


def test_country_in_office_does_not_steer_second_open():
    rank = title_ranker(
        "We used figures from the Peru Transport Office.",
        "Bicycle counts",
        "study country",
    )
    assert rank("Bicycle counts in Peru") == rank("Bicycle counts in Spain")
    assert rank("Bicycle counts in Peru") < rank(
        "Bicycle counts from the Peru Transport Office"
    )
