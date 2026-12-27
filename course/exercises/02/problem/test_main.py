"""Tests for step 0.2. They read the given contracts and the prototype's output, and records made here: no network."""

from datetime import date
from decimal import Decimal

import pytest

from main import (
    NEEDED_FIELDS,
    Cancellation,
    Contract,
    Extraction,
    Terms,
    asked_score,
    findings,
    load_contracts,
    load_outputs,
    needed_score,
)

CONTRACTS = load_contracts()
OUTPUTS = load_outputs()

AGREED = Terms(
    nightly_rate=Decimal("120.00"),
    currency="GBP",
    season_start=date(2027, 5, 1),
    season_end=date(2027, 9, 30),
    release_days=14,
    cancellation=Cancellation(free_until_days=21, charge_percent=50),
)


def contract(cid: str = "acme-ct-90", **agreed: object) -> Contract:
    """A made-up contract whose agreed reading is AGREED with the changes given."""
    return Contract(id=cid, supplier="Acme Test Hotel", text="Invented.", agreed=AGREED.model_copy(update=agreed))


def output(cid: str = "acme-ct-90", flagged: tuple[str, ...] = (), **terms: object) -> Extraction:
    """A made-up output that reads AGREED, with the changes given."""
    return Extraction(contract_id=cid, terms=AGREED.model_copy(update=terms), flagged=flagged)


# The given files.


def test_the_given_files_hold_six_contracts_and_one_output_each():
    assert [c.id for c in CONTRACTS] == [f"acme-ct-0{n}" for n in range(1, 7)]
    assert sorted(o.contract_id for o in OUTPUTS) == [c.id for c in CONTRACTS]


# asked_score: what the sponsor asked for.


def test_the_prototype_meets_the_request_in_full():
    assert asked_score(CONTRACTS, OUTPUTS) == 1.0


def test_a_wrong_rate_still_meets_the_request():
    assert asked_score([contract()], [output(nightly_rate=Decimal("1.00"))]) == 1.0


def test_a_missing_rate_does_not_meet_the_request():
    assert asked_score([contract()], [output(nightly_rate=None)]) == 0.0


def test_a_contract_with_no_output_does_not_meet_the_request():
    assert asked_score([contract("acme-ct-90"), contract("acme-ct-91")], [output("acme-ct-90")]) == 0.5


def test_an_output_for_another_contract_is_not_counted():
    assert asked_score([contract("acme-ct-90")], [output("acme-ct-99")]) == 0.0


def test_no_contracts_score_zero_for_the_request():
    assert asked_score([], []) == 0.0


# needed_score: what the contracts team needs.


def test_the_prototype_gets_one_contract_in_six_right():
    assert needed_score(CONTRACTS, OUTPUTS) == pytest.approx(1 / 6)


def test_an_output_that_matches_every_field_is_right():
    assert needed_score([contract()], [output()]) == 1.0


@pytest.mark.parametrize(
    "change",
    [
        {"nightly_rate": Decimal("60.00")},
        {"currency": "EUR"},
        {"season_start": date(2027, 1, 5)},
        {"season_end": None},
        {"release_days": 7},
        {"cancellation": Cancellation(free_until_days=21, charge_percent=25)},
    ],
    ids=NEEDED_FIELDS,
)
def test_one_wrong_field_makes_the_contract_wrong(change):
    assert needed_score([contract()], [output(**change)]) == 0.0


def test_the_same_amount_written_differently_is_right():
    assert needed_score([contract()], [output(nightly_rate=Decimal("120"))]) == 1.0


def test_a_field_not_in_the_contract_is_right_only_when_flagged_and_empty():
    no_release = contract(release_days=None)
    assert needed_score([no_release], [output(release_days=None, flagged=("release_days",))]) == 1.0
    assert needed_score([no_release], [output(release_days=None)]) == 0.0
    assert needed_score([no_release], [output(release_days=7, flagged=("release_days",))]) == 0.0


def test_a_stated_field_that_is_flagged_and_empty_is_still_not_right():
    assert needed_score([contract()], [output(release_days=None, flagged=("release_days",))]) == 0.0


def test_a_contract_with_no_output_is_not_right():
    assert needed_score([contract("acme-ct-90"), contract("acme-ct-91")], [output("acme-ct-90")]) == 0.5


def test_no_contracts_score_zero_for_the_need():
    assert needed_score([], []) == 0.0


# findings: every problem, in order, in plain words.


def test_the_prototypes_findings_name_each_wrong_field():
    assert findings(CONTRACTS, OUTPUTS) == [
        "acme-ct-01 cancellation: missing; the agreed reading is free until 21 days, then 50%",
        "acme-ct-02 nightly_rate: 84.00, but the agreed reading is 168.00",
        "acme-ct-03 release_days: not in the contract, but the prototype filled in 7",
        "acme-ct-04 season_start: 2027-01-06, but the agreed reading is 2027-06-01",
        "acme-ct-05 currency: not in the contract, but the prototype filled in GBP",
    ]


def test_a_right_output_has_no_findings():
    assert findings([contract()], [output()]) == []


def test_a_missing_output_is_one_finding():
    assert findings([contract("acme-ct-90")], []) == ["acme-ct-90: no output from the prototype"]


def test_a_field_not_in_the_contract_and_not_flagged_is_a_finding():
    assert findings([contract(currency=None)], [output(currency=None)]) == [
        "acme-ct-90 currency: not in the contract, and not flagged for a person"
    ]


def test_a_stated_field_flagged_for_a_person_says_so():
    assert findings([contract()], [output(season_end=None, flagged=("season_end",))]) == [
        "acme-ct-90 season_end: flagged for a person; the agreed reading is 2027-09-30"
    ]


def test_a_right_value_that_is_flagged_is_still_a_finding():
    flagged = output(currency="GBP", flagged=("currency",))
    assert findings([contract()], [flagged]) == [
        "acme-ct-90 currency: GBP, the agreed reading, but flagged for a person"
    ]
    assert needed_score([contract()], [flagged]) == 0.0


def test_findings_follow_the_order_of_the_contracts_then_the_fields():
    contracts = [contract("acme-ct-91"), contract("acme-ct-90")]
    outputs = [output("acme-ct-90", currency="EUR", nightly_rate=None), output("acme-ct-91", release_days=3)]
    assert findings(contracts, outputs) == [
        "acme-ct-91 release_days: 3, but the agreed reading is 14",
        "acme-ct-90 nightly_rate: missing; the agreed reading is 120.00",
        "acme-ct-90 currency: EUR, but the agreed reading is GBP",
    ]


def test_an_output_for_a_contract_not_in_the_list_is_ignored():
    assert findings([contract("acme-ct-90")], [output("acme-ct-90"), output("acme-ct-99", currency="EUR")]) == []


def test_a_finding_never_repeats_the_contract_text():
    secret = "Contact Maria Example on 0000 000000 for group rates."
    made = Contract(id="acme-ct-90", supplier="Acme Test Hotel", text=secret, agreed=AGREED)
    lines = findings([made], [output(nightly_rate=Decimal("99.00"), currency=None)])
    assert lines and all("Maria" not in line and "0000" not in line for line in lines)
