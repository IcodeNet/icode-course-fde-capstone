"""Tests for step 8.2. They check changed copies of the signed specification, then your own scope of work."""

import json
from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest
from pydantic import ValidationError

from main import TRAPS, Band, coverage, load_spec, scope_problems, sections, spec_problems

HERE = Path(__file__).parent
SPEC = load_spec()
BRIEF = (HERE / "discovery-brief.md").read_text(encoding="utf-8")


def case(cid: str):
    return next(c for c in SPEC.cases if c.id == cid)


def change(cid: str, **fields: object):
    """SPEC with one case changed: traps=..., critical=..., or a field of its agreed reading."""
    cases = []
    for c in SPEC.cases:
        if c.id == cid:
            top = {k: v for k, v in fields.items() if k in ("traps", "critical", "id")}
            agreed = c.agreed.model_copy(update={k: v for k, v in fields.items() if k not in top})
            c = c.model_copy(update={**top, "agreed": agreed})
        cases.append(c)
    return SPEC.model_copy(update={"cases": tuple(cases)})


# coverage


def test_the_signed_specifications_coverage():
    assert coverage(SPEC) == {"age bands": 5, "child free": 3, "no cut-off": 3, "cancellation in a sentence": 2}


def test_coverage_counts_only_the_known_traps_in_order():
    spec = change("acme-xs-01", traps=("dinosaurs",))
    assert list(coverage(spec)) == list(TRAPS) and "dinosaurs" not in coverage(spec)


# spec_problems


def test_the_signed_specification_has_no_problems():
    assert spec_problems(SPEC) == []


def test_a_trap_covered_once_is_named():
    spec = change("acme-xs-06", traps=("age bands", "child free"))
    assert spec_problems(spec) == ["cancellation in a sentence: covered by 1 cases; it needs 2"]


def test_a_specification_with_no_clean_case_is_named():
    cases = tuple(c for c in SPEC.cases if c.traps)
    assert spec_problems(SPEC.model_copy(update={"cases": cases})) == ["no clean case"]


def test_an_id_used_twice_and_an_unknown_trap_are_named():
    spec = change("acme-xs-08", id="acme-xs-01", traps=("weather",))
    assert spec_problems(spec) == [
        "acme-xs-01: the id is used twice",
        "acme-xs-01: weather is not a trap of acme-excursions",
    ]


@pytest.mark.parametrize(
    ("cid", "fields", "problem"),
    [
        ("acme-xs-09", {"traps": ()}, "acme-xs-09: more than one band without the age bands trap"),
        ("acme-xs-01", {"traps": ("age bands",)}, "acme-xs-01: age bands without more than one band"),
        ("acme-xs-08", {"traps": ("child free",)}, "acme-xs-08: child free without a band priced 0"),
        ("acme-xs-01", {"cut_off_days": None}, "acme-xs-01: no cut-off agreed without the no cut-off trap"),
        ("acme-xs-10", {"cut_off_days": 2}, "acme-xs-10: no cut-off with a cut-off agreed"),
        ("acme-xs-08", {"critical": True}, "acme-xs-08: critical without a costly trap"),
    ],
)
def test_each_reading_agrees_with_its_traps(cid, fields, problem):
    assert spec_problems(change(cid, **fields)) == [problem]


def test_a_free_band_needs_its_trap():
    bands = (Band(from_age=0, to_age=None, price=Decimal("0.00")),)
    assert spec_problems(change("acme-xs-08", price_bands=bands)) == [
        "acme-xs-08: a band priced 0 without the child free trap"
    ]


def test_a_costly_trap_makes_a_case_fit_to_be_critical():
    assert spec_problems(change("acme-xs-09", critical=True)) == []
    assert spec_problems(change("acme-xs-10", critical=True)) == []


def test_too_few_critical_cases_are_named():
    cases = tuple(c.model_copy(update={"critical": c.id == "acme-xs-02"}) for c in SPEC.cases)
    assert spec_problems(SPEC.model_copy(update={"cases": cases})) == ["name at least 2 critical cases"]


@pytest.mark.parametrize(("mark", "ok"), [("0.5", False), ("0.51", True), ("1", True), ("1.01", False), ("0.9", True)])
def test_the_pass_mark_is_above_a_half_and_at_most_1(mark, ok):
    problems = spec_problems(SPEC.model_copy(update={"pass_mark": Decimal(mark)}))
    assert problems == ([] if ok else ["the pass mark must be above a half, and at most 1"])


@pytest.mark.parametrize(
    ("fields", "problems"),
    [
        ({"signed_off_by": "sponsor"}, ["not signed by the contracts lead"]),
        ({"signed_on": None}, ["not signed by the contracts lead"]),
        ({"signed_on": date(2027, 2, 14)}, ["signed before it was prepared"]),
        ({"signed_on": date(2027, 2, 20)}, ["dated after today, 2027-02-19"]),
        ({"prepared_on": date(2027, 2, 20), "signed_on": date(2027, 2, 20)}, ["dated after today, 2027-02-19"]),
        (
            {"prepared_on": date(2027, 2, 20), "signed_on": None},
            ["not signed by the contracts lead", "dated after today, 2027-02-19"],
        ),
    ],
)
def test_the_contracts_lead_signs_on_a_date_that_makes_sense(fields, problems):
    assert spec_problems(SPEC.model_copy(update=fields)) == problems


def test_signed_on_the_day_it_was_prepared_and_today_is_fine():
    spec = SPEC.model_copy(update={"prepared_on": date(2027, 2, 19), "signed_on": date(2027, 2, 19)})
    assert spec_problems(spec) == []


@pytest.mark.parametrize(
    ("field", "value"),
    [("signed_on", "2027-02-17T00:00:00"), ("prepared_on", "20270215"), ("version", "1")],
)
def test_dates_and_the_version_are_read_strictly(field, value, tmp_path):
    data = json.loads((HERE / "eval-spec.json").read_text(encoding="utf-8"))
    data[field] = value
    path = tmp_path / "eval-spec.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(ValidationError):
        load_spec(path)


def test_today_can_be_given():
    assert spec_problems(SPEC, today=date(2027, 2, 16)) == ["dated after today, 2027-02-16"]


# Your own scope of work, checked with step 2.1's rules


def own() -> str:
    return (HERE / "scope-of-work.md").read_text(encoding="utf-8")


def test_your_scope_has_no_problems():
    assert scope_problems(own(), BRIEF) == []


def test_your_scope_has_items_in_every_list():
    found = sections(own())
    assert len(found["In scope"]) >= 3 and len(found["Out of scope"]) >= 2 and len(found["Assumptions"]) >= 1


UNTRACED = """# Scope of work: acme-excursions excursion supplier contracts

## Goal
- Cut the hand typing of age bands from supplier contracts.

## In scope
- S1: An AI that reads the suppliers' contracts and loads the prices [E8].
- S2: Read every age band of a contract, its ages and its price [E2, E7].

## Out of scope
- O1: Writing to the booking system.
- O2: Chasing suppliers for missing terms.

## Assumptions
- A1: The contracts mailbox can be read by a service account (confirmed by: IT lead).
"""


def test_the_given_scope_check_catches_a_scope_that_traces_to_nothing():
    assert scope_problems(UNTRACED, BRIEF) == ["S1: traces to nothing in the real problem"]


def test_two_critical_cases_are_enough():
    cases = tuple(c.model_copy(update={"critical": c.id in ("acme-xs-02", "acme-xs-04")}) for c in SPEC.cases)
    assert spec_problems(SPEC.model_copy(update={"cases": cases})) == []
