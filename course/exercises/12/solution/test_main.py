"""Tests for step 1.2. They read the given workflow and steps made here: no network."""

from decimal import Decimal

import pytest

from main import Step, Workflow, against_process, hours_per_week, load, minutes_per_contract, typed_by_hand

GIVEN = load()


def step(sid: str = "S1", minutes: str = "10", share: str = "1", typed: tuple[str, ...] = (), documented_as=None):
    return Step(
        id=sid,
        who="contracts assistant",
        tool="catalogue spreadsheet",
        action=f"Do {sid}",
        minutes=Decimal(minutes),
        share=Decimal(share),
        typed=typed,
        documented_as=documented_as,
        cites=("N1",),
    )


def workflow(*steps: Step, documented: tuple[str, ...] = ()) -> Workflow:
    return Workflow(
        customer="acme-travel",
        contracts_per_week=30,
        contracts_per_week_cites=("N1",),
        documented=documented,
        steps=steps,
    )


# minutes_per_contract and hours_per_week


def test_the_given_workflow_takes_23_3_minutes_a_contract():
    assert minutes_per_contract(GIVEN.steps) == Decimal("23.3")


def test_the_given_workflow_takes_11_7_hours_a_week():
    assert hours_per_week(GIVEN.steps, GIVEN.contracts_per_week) == Decimal("11.7")


def test_a_step_for_some_contracts_counts_its_share():
    assert minutes_per_contract((step(minutes="10"), step("S2", minutes="4", share="0.25"))) == Decimal("11")


def test_no_steps_take_no_time():
    assert minutes_per_contract(()) == Decimal(0)


def test_minutes_are_exact_decimals():
    assert minutes_per_contract((step(minutes="0.1"), step("S2", minutes="0.2"))) == Decimal("0.3")


@pytest.mark.parametrize(("minutes", "hours"), [("3", "1.5"), ("1", "0.5"), ("0.17", "0.1"), ("0.19", "0.1")])
def test_hours_are_rounded_to_one_decimal_place(minutes, hours):
    assert hours_per_week((step(minutes=minutes),), 30) == Decimal(hours)


def test_a_half_rounds_up():
    # 0.25 hours: 15 minutes for one contract.
    assert hours_per_week((step(minutes="15"),), 1) == Decimal("0.3")


def test_hours_have_one_decimal_place():
    assert str(hours_per_week((step(minutes="60"),), 2)) == "2.0"


# typed_by_hand


def test_the_release_period_is_typed_twice_in_the_given_workflow():
    found = typed_by_hand(GIVEN.steps)
    assert found["release_days"] == ["S2", "S5"]
    assert [field for field, ids in found.items() if len(ids) > 1] == ["release_days"]


def test_fields_follow_the_catalogues_order_then_others():
    steps = (step("S1", typed=("supplier_name", "cancellation")), step("S2", typed=("currency", "nightly_rate")))
    assert list(typed_by_hand(steps)) == ["nightly_rate", "currency", "cancellation", "supplier_name"]


def test_a_field_nobody_types_is_left_out():
    assert typed_by_hand((step(typed=("currency",)),)) == {"currency": ["S1"]}


def test_step_ids_are_in_step_order():
    steps = (step("S2", typed=("currency",)), step("S1", typed=("currency",)))
    assert typed_by_hand(steps) == {"currency": ["S2", "S1"]}


# against_process


def test_the_given_workflow_against_its_process_document():
    assert against_process(GIVEN) == [
        "Not in the process document: S3 Check a numeric date against the supplier's website (contracts assistant)",
        "Not in the process document: S4 Ask the supplier for a missing release period, and wait (contracts assistant)",
        "Not in the process document: S5 Type the release period again (contracts assistant)",
        "Not in the process document: S6 Read a per-person rate a second time (contracts assistant)",
        "In the process document, not seen: A second person checks every cancellation term",
    ]


def test_work_that_matches_the_document_has_no_gaps():
    assert against_process(workflow(step(documented_as="Enter"), documented=("Enter",))) == []


def test_documented_steps_not_seen_follow_the_documents_order():
    given = workflow(step(documented_as="B"), documented=("C", "B", "A"))
    assert against_process(given) == ["In the process document, not seen: C", "In the process document, not seen: A"]


def test_unofficial_steps_come_before_unseen_ones():
    given = workflow(step("S1"), documented=("A",))
    assert against_process(given) == [
        "Not in the process document: S1 Do S1 (contracts assistant)",
        "In the process document, not seen: A",
    ]
