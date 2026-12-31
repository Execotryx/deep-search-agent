"""Invented positive/negative contrasts for study roles and source positions."""

import pytest
from deepsearch.locations import primary_report
from deepsearch.support import study_support


@pytest.mark.parametrize(
    "line",
    [
        "SETTING Peru.",
        "We interviewed people living in Peru.",
        "A survey was conducted in Peru.",
    ],
)
def test_separate_site_and_contained_negation(line):
    text = line + " Counts did not vary, indicating that ferry fares increased."
    result = study_support(text, "ferry fares")["Peru"]
    assert text[slice(*result.location)] == line
    assert text[slice(*result.subject[-1])].endswith("fares increased.")
    assert not study_support(
        text.replace("increased", "were not studied"), "ferry fares"
    )
    assert not study_support(text.replace("ferry fares", "bus fares"), "ferry fares")


@pytest.mark.parametrize(
    "origin",
    [
        "PURPOSE In Peru, a program was developed to increase ferry fares.",
        "BACKGROUND In Peru, ferry fares increased by 15%.",
        "We asked whether parents were born in Peru.",
    ],
)
def test_background_and_origins_are_not_study_sites(origin):
    text = origin + " We measured ferry fares."
    assert not study_support(text, "ferry fares")


def test_constraints_and_multiple_study_countries():
    text = "We surveyed ferry fares in Mexico. We measured ferry fares in Spain."
    assert set(study_support(text, "ferry fares in Mexico")) == {"Mexico"}
    assert set(study_support(text, "ferry fares in Mexico and Spain")) == {
        "Mexico",
        "Spain",
    }
    assert not study_support(text, "summer ferry fares")
    assert not study_support(text, "ferry fares and delays")
    assert not study_support(
        "We studied ferry routes in Spain. We recorded rail fares.",
        "ferry fares in Spain",
    )


def test_definition_has_its_own_evidence_offsets():
    intro = "Solar panel (SP) power is a concern."
    result = "We measured SP output in Portugal."
    text = intro + " " + result
    topic = "solar panel output"
    evidence = study_support(text, topic)["Portugal"]
    assert [text[slice(*span)] for span in evidence.subject] == [
        "Solar panel (SP)",
        result,
    ]
    assert not study_support(result, topic)
    assert not study_support(
        intro + " Signal processing (SP) is helpful. " + result, topic
    )
    assert not study_support(result + " " + intro, topic)


def test_compounds_and_secondary_sources():
    text = "We studied self-regulation of workers in Italy."
    assert study_support(text, "worker self-regulation")
    assert study_support("We measured riverbank erosion in Peru.", "river bank erosion")
    assert not primary_report("Riverbank erosion. A review", text)
    assert not study_support(
        "In this review we measured ferry fares in Italy.", "ferry fares"
    )


@pytest.mark.parametrize(
    "value,valid",
    [
        ("We found that walkers covered 6.5 km in Chile.", True),
        ("We found that walkers covered 6.5 km/h in Chile.", False),
        ("We observed walkers in Chile, roads covered 6 km.", False),
        ("We observed walkers. We measured 6 km in Chile.", False),
        ("We observed riders covering 6 km in Chile.", False),
    ],
)
def test_unit_requires_the_right_subject_in_its_clause(value, valid):
    assert bool(study_support(value, "distance of walkers in Chile")) is valid
