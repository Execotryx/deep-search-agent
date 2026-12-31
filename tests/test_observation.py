"""Cross-field contrasts. All observations and publications here are invented."""

import pytest
from deepsearch.locations import initial_choice, location_ranker
from deepsearch.support import study_support


@pytest.mark.parametrize(
    "modifier,noun,other",
    [
        ("festival", "tickets", "traffic"),
        ("winter", "arrivals", "temperatures"),
        ("wooden", "spoons", "benches"),
        ("outdoor", "workshops", "seating"),
    ],
)
def test_modifier_belongs_to_the_observation(modifier, noun, other):
    topic = f"{modifier} {noun}"
    assert study_support(f"We measured {topic} in Peru.", topic)
    for marker in (
        "adjusted for",
        "controlling for",
        "stratified by",
        "independent of",
    ):
        assert not study_support(
            f"We measured {noun} in Peru, {marker} {modifier} {other}.", topic
        )
    assert not study_support(
        f"We measured {modifier} {other} and {noun} in Peru.", topic
    )
    assert not study_support(
        f"We studied {modifier} {other}, recording {noun} in Peru.", topic
    )
    assert not study_support(
        f"We measured {noun} in Peru, adjusting for {modifier} {other}.",
        topic + " in Peru",
    )


@pytest.mark.parametrize(
    "topic,description",
    [
        ("evening classes", "classes held in the evening"),
        ("studio attendance", "attendance at the studio"),
        ("road closures", "closures of roads"),
        ("route comparisons", "compared routes"),
        ("ticket production", "produced tickets"),
        ("seasonal rainfall", "rainfall by season"),
    ],
)
def test_reordered_or_inflected_observation(topic, description):
    verb = "" if description.startswith(("compared", "produced")) else "measured "
    line = f"We {verb}{description} in Ghana."
    proof = study_support(line, topic)["Ghana"]
    assert [line[slice(*span)] for span in proof.subject] == [line]
    assert not study_support(line.replace("We ", "We never "), topic)


@pytest.mark.parametrize(
    "place",
    [
        "over northern",
        "in South-central",
        "in upper north-western",
        "across south eastern",
    ],
)
def test_site_and_exact_offsets(place):
    line = f"We mapped parcel deliveries {place} Finland."
    proof = study_support(line, "parcel deliveries")["Finland"]
    assert line[slice(*proof.site.span())] == "Finland"
    assert line[slice(*proof.location)] == line
    assert not study_support(line, "parcel deliveries in Mexico")


def test_location_inside_another_name_is_not_a_site():
    for feature in ("Valley", "Strait", "Heights", "Design Studio"):
        text = f"We measured parcel deliveries in Guinea {feature}."
        assert not study_support(text, "parcel deliveries")
        assert list(study_support(text[:-1] + ", Chile.", "parcel deliveries")) == [
            "Chile"
        ]


def test_cross_group_and_control_in_a_definition():
    text = "We measured school trips in Peru, controlling for bus fares (BF). "
    assert not study_support(text, "bus fares")
    assert not study_support(text + "In Chile we measured BF.", "bus fares in Peru")
    assert not study_support(
        "We surveyed prices in Peru, adjusting for winter heating. We measured winter prices in Spain.",
        "winter prices in Peru",
    )


def test_credit_an_affirmative_separate_deployment():
    setup = "We deployed instruments in north-eastern Poland."
    result = "We measured surface reflectance."
    text = setup + " " + result
    proof = study_support(text, "surface reflectance")["Poland"]
    assert text[slice(*proof.location)] == setup
    assert [text[slice(*span)] for span in proof.subject] == [result]
    assert not study_support(
        setup.replace("deployed", "never deployed") + " " + result,
        "surface reflectance",
    )


def test_title_preserves_constraints_before_looking_for_site():
    titles = {
        "early": "Winter attendance at libraries",
        "distractor": "Winter attendance at museums in Portugal",
        "place": "Winter attendance at libraries in Ghana",
    }
    question = "winter attendance at libraries"
    assert initial_choice(titles, question) == "place"
    rank = location_ranker(
        "We studied winter attendance at libraries in Chile.", question
    )
    assert rank(titles["place"]) < rank(titles["distractor"])
    assert rank(titles["early"]) < rank(titles["distractor"])


def test_dont_displace_for_incidental_country_or_weak_overlap():
    lead = "Annual sales of concert tickets"
    for weak in [
        "Concert tickets in Peru",
        "Annual sales of concert tickets in Peru Valley",
        "Annual sales of concert tickets from the Peru Transport Office",
    ]:
        assert initial_choice({"a": lead, "b": weak}, lead) == "a"


def test_location_gap_with_partial_first_title_and_better_partner():
    titles = {
        "lead": "Winter attendance",
        "place": "Winter attendance at libraries in Italy",
        "other": "Winter attendance at libraries in Egypt",
    }
    assert initial_choice(titles, "winter attendance at libraries") == "place"
    rank = location_ranker(
        "We measured winter attendance at libraries in Italy.",
        "winter attendance at libraries",
    )
    assert rank(titles["other"]) < rank(titles["place"])


def test_local_definition_stays_at_the_occurrence():
    definition = "Night market (NM)"
    lead = definition + " activity varies."
    correct = "We measured NM prices and surveyed commuters in Ghana."
    text = lead + " " + correct
    proof = study_support(text, "market prices")["Ghana"]
    assert [text[slice(*span)] for span in proof.subject] == [definition, correct]
    assert not study_support(
        lead + " We measured NM traffic and food prices in Ghana.", "market prices"
    )


def test_model_tie_preserves_provider_order_only_for_revised_policy(monkeypatch):
    from evaluation.web import DIMENSION, PreviousReader, Reader

    monkeypatch.setattr(Reader, "infer", lambda *args: {"pick": "weak"})
    titles = {
        "first": "Winter sales in Zambia",
        "second": "Winter sales in Belize",
        "weak": "Other",
    }
    for reader, expected in ((Reader, "first"), (PreviousReader, "second")):
        model = reader("Winter sales", DIMENSION, "test")
        assert model.select("We measured winter sales in Canada.", titles) == expected


def test_preserve_affirmative_coordinated_modifiers():
    assert study_support(
        "We measured summer and winter bookings in Peru.", "summer bookings"
    )
    assert not study_support(
        "We measured summer temperatures and winter bookings in Peru.",
        "summer bookings",
    )


def test_exact_phrase_retains_the_relation():
    rank = location_ranker(
        "We measured wind damage in orchards in Ireland.", "wind damage in orchards"
    )
    assert rank("Wind damage in orchards") < rank("Wind damage orchard reports")
