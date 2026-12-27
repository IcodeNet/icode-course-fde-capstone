"""Tests for step 2.2. They read the given register and data map, and records made here: no network."""

import pytest

from main import Flow, Risk, data_map_problems, dpo_questions, load_flows, load_risks, ranked, risk_problems

RISKS = load_risks()
FLOWS = load_flows()


def risk(rid="R1", likelihood=3, impact=4, owner="contracts lead", cites=("N4",), mitigation=None, text=None) -> Risk:
    words = "Show every proposed release period to a person before it is used"
    return Risk(
        id=rid,
        risk="A proposed release period is wrong and trusted" if text is None else text,
        likelihood=likelihood,
        impact=impact,
        owner=owner,
        mitigation=words if mitigation is None else mitigation,
        cites=cites,
    )


def flow(fid="F1", operator="Acme Model Cloud", region="EU", contact=True, agreement=False) -> Flow:
    return Flow(
        id=fid,
        data="contract text",
        to="the model API",
        operator=operator,
        region=region,
        contact_details=contact,
        agreement=agreement,
    )


# risk_problems


def test_the_given_register_has_three_gaps():
    assert risk_problems(RISKS) == [
        "R3: a high risk needs a mitigation",
        "R4: name an owner from the stakeholder map",
        "R5: cites no evidence",
    ]


def test_a_complete_risk_has_no_problems():
    assert risk_problems([risk()]) == []


def test_a_junk_register_fails_every_rule():
    junk = [
        risk(owner="", cites=(), mitigation="fix", text="Bad"),
        risk(owner="team", cites=("N99",), mitigation=""),
        risk("R2", owner="IT lead", cites=("N17",), text="x"),
    ]
    assert risk_problems(junk) == [
        "R1: say what the risk is in six words or more",
        "R1: name an owner from the stakeholder map",
        "R1: cites no evidence",
        "R1: a high risk needs a mitigation",
        "R1: the id is used twice",
        "R1: name an owner from the stakeholder map",
        "R1: cites no evidence",
        "R1: a high risk needs a mitigation",
        "R2: say what the risk is in six words or more",
        "R2: a risk to personal data is owned by the data protection officer",
    ]


@pytest.mark.parametrize(
    ("text", "short"), [("Rates go wrong", True), ("A release period proposed wrongly is trusted", False)]
)
def test_a_risk_says_what_it_is(text, short):
    assert (risk_problems([risk(text=text)]) == ["R1: say what the risk is in six words or more"]) is short


@pytest.mark.parametrize(
    ("cites", "owner", "flagged"),
    [
        (("N17",), "IT lead", True),
        (("N4", "N18"), "sponsor", True),
        (("N17",), "data protection officer", False),
        (("N4",), "IT lead", False),
    ],
)
def test_a_risk_to_personal_data_is_owned_by_the_data_protection_officer(cites, owner, flagged):
    problems = risk_problems([risk(cites=cites, owner=owner)])
    assert (problems == ["R1: a risk to personal data is owned by the data protection officer"]) is flagged
    assert problems == [] or flagged


@pytest.mark.parametrize(
    ("likelihood", "impact", "flagged"), [(3, 4, True), (4, 3, True), (2, 5, False), (5, 2, False), (1, 5, False)]
)
def test_only_a_high_risk_needs_a_mitigation(likelihood, impact, flagged):
    problems = risk_problems([risk(likelihood=likelihood, impact=impact, mitigation="Watch it")])
    assert (problems == ["R1: a high risk needs a mitigation"]) is flagged
    assert problems == [] or flagged


def test_a_mitigation_of_six_words_is_enough():
    assert risk_problems([risk(mitigation="Show each release period to someone")]) == []


def test_a_cite_of_the_workflow_or_the_sample_is_evidence():
    assert risk_problems([risk(cites=("workflow",)), risk("R2", cites=("sample",))]) == []


def test_the_old_note_n11_is_not_evidence():
    assert risk_problems([risk(cites=("N11",))]) == ["R1: cites no evidence"]


# ranked


def test_the_given_register_ranked():
    assert ranked(RISKS) == [
        "R4 16 high: The contracts team stops checking proposed rows once the tool seems right (owner: nobody)",
        "R3 15 high: A proposed release period is wrong, and a room is sold after its release date"
        " (owner: contracts lead)",
        "R1 12 high: A rate per person is proposed as a room rate, at half the price (owner: contracts lead)",
        "R2 10 medium: The model provider keeps contract text that names supplier contacts (owner:"
        " data protection officer)",
        "R5 4 low: Suppliers change the layout of their contracts during the season (owner: IT lead)",
    ]


def test_ties_are_in_id_order_and_levels_follow_the_score():
    given = [risk("R2", 2, 3), risk("R1", 3, 2), risk("R3", 1, 5)]
    assert [line.split(":")[0] for line in ranked(given)] == ["R1 6 medium", "R2 6 medium", "R3 5 low"]


# data_map_problems


def test_the_given_map_sends_contact_details_to_the_us_with_no_agreement():
    assert data_map_problems(FLOWS) == ["F3: contact details leave the UK and the EU with no data processing agreement"]


@pytest.mark.parametrize(
    "safe",
    [
        flow(region="US", agreement=True),
        flow(region="US", contact=False),
        flow(region="US", operator="acme-travel"),
        flow(region="UK"),
        flow(region="EU"),
    ],
)
def test_the_rule_needs_all_four_conditions(safe):
    assert data_map_problems([safe]) == []


@pytest.mark.parametrize("region", ["United Kingdom", "uk", "Europe"])
def test_regions_are_written_exactly_uk_or_eu(region):
    # Anything but "UK" or "EU" counts as outside them, so a map written loosely is flagged, not trusted.
    assert data_map_problems([flow(region=region)]) == [
        "F1: contact details leave the UK and the EU with no data processing agreement"
    ]


def test_a_flow_with_no_region_is_named():
    assert data_map_problems([flow(region=" ")]) == ["F1: say where the data is held"]


def test_every_flow_is_checked_in_order():
    given = [flow("F1", region="US"), flow("F2", region=""), flow("F3", region="CA", contact=True)]
    assert data_map_problems(given) == [
        "F1: contact details leave the UK and the EU with no data processing agreement",
        "F2: say where the data is held",
        "F3: contact details leave the UK and the EU with no data processing agreement",
    ]


# dpo_questions


def test_the_given_map_has_two_questions_for_the_data_protection_officer():
    assert dpo_questions(FLOWS) == [
        "F2: may contract text with supplier contacts' details go to Acme Model Cloud in EU, under"
        " a data processing agreement?",
        "F3: may contract text with supplier contacts' details go to Acme Fallback AI in US?",
    ]


def test_no_question_for_our_own_systems_or_data_without_contacts():
    assert dpo_questions([flow(operator="acme-travel"), flow("F2", contact=False)]) == []
