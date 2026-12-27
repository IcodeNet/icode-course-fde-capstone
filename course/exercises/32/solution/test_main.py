"""Tests for step 3.2. They read the given specification and specifications made here: no network."""

from datetime import date
from decimal import Decimal

import pytest

from main import TRAPS, Cancellation, Case, Reading, Spec, load, spec_problems, trap_coverage

GIVEN = load()
FULL = Reading(
    nightly_rate=Decimal("120.00"),
    currency="GBP",
    season_start=date(2027, 5, 1),
    season_end=date(2027, 9, 30),
    release_days=14,
    cancellation=Cancellation(free_until_days=21, charge_percent=50),
)


def case(cid: str, traps: tuple[str, ...] = (), critical: bool = False, **agreed: object) -> Case:
    """A made-up case whose agreed reading is FULL, with the fields its traps empty, then the changes given."""
    empty = {"no_currency": "currency", "no_release": "release_days", "no_cancellation": "cancellation"}
    changes = {empty[t]: None for t in traps if t in empty} | agreed
    return Case(
        id=cid,
        supplier="Acme Test Hotel, Lindos",
        text="Invented.",
        traps=traps,
        critical=critical,
        agreed=FULL.model_copy(update=changes),
    )


def good_cases() -> list[Case]:
    cases = [case("acme-gs-90"), case("acme-gs-91")]
    n = 92
    for trap in TRAPS:
        for _ in range(2):
            cases.append(case(f"acme-gs-{n}", (trap,), critical=trap in ("no_release", "no_cancellation")))
            n += 1
    return cases


def spec(cases=None, **changes: object) -> Spec:
    base = Spec(
        customer="acme-travel",
        version=1,
        criteria=("C1",),
        pass_mark=0.95,
        prepared_on=date(2027, 1, 19),
        signed_off_by="contracts lead",
        signed_on=date(2027, 1, 20),
        cases=tuple(good_cases() if cases is None else cases),
    )
    return base.model_copy(update=changes)


# trap_coverage


def test_the_given_coverage():
    assert trap_coverage(GIVEN) == {
        "no_currency": 5,
        "per_person": 4,
        "numeric_dates": 6,
        "no_release": 7,
        "no_cancellation": 1,
        "cancellation_in_prose": 6,
        "clean": 6,
    }


def test_coverage_lists_every_trap_and_clean_even_at_zero():
    assert trap_coverage(spec(cases=[])) == dict.fromkeys([*TRAPS, "clean"], 0)


def test_a_case_with_two_traps_counts_for_both():
    assert trap_coverage(spec(cases=[case("acme-gs-90", ("no_release", "per_person"))]))["per_person"] == 1


# spec_problems


def test_the_given_specification_has_five_problems():
    assert spec_problems(GIVEN) == [
        "acme-gs-03: a critical case holds a trap for a costly field",
        "acme-gs-08: no_release, so the agreed release_days is empty",
        "acme-gs-29: the id is used twice",
        "no_cancellation: needs at least 2 cases, has 1",
        "the specification is signed off by the contracts lead, on a date",
    ]


def test_a_good_specification_has_no_problems():
    assert spec_problems(spec()) == []


def test_a_junk_specification_fails():
    junk = spec(cases=[case("acme-gs-90", critical=True)], pass_mark=0.5, signed_off_by="sponsor")
    assert spec_problems(junk) == [
        "acme-gs-90: a critical case holds a trap for a costly field",
        *[f"{trap}: needs at least 2 cases, has 0" for trap in TRAPS],
        "clean: needs at least 2 cases, has 1",
        "the specification needs at least 3 critical cases, has 1",
        "the pass mark must be above 0.5 and at most 1",
        "the specification is signed off by the contracts lead, on a date",
    ]


def test_an_unknown_trap_is_named():
    assert spec_problems(spec(cases=[*good_cases(), case("acme-gs-80", ("free_text",))])) == [
        "acme-gs-80: free_text is not a known trap"
    ]


def test_an_id_used_twice_is_named_at_its_second_use():
    assert spec_problems(spec(cases=[*good_cases(), case("acme-gs-90")])) == ["acme-gs-90: the id is used twice"]


@pytest.mark.parametrize(
    ("trap", "field"),
    [("no_currency", "currency"), ("no_release", "release_days"), ("no_cancellation", "cancellation")],
)
def test_a_trap_that_empties_a_field_and_its_reading_agree(trap, field):
    filled = case("acme-gs-80", (trap,), **{field: getattr(FULL, field)})
    assert spec_problems(spec(cases=[*good_cases(), filled])) == [f"acme-gs-80: {trap}, so the agreed {field} is empty"]
    emptied = case("acme-gs-81", (), **{field: None})
    assert spec_problems(spec(cases=[*good_cases(), emptied])) == [
        f"acme-gs-81: the agreed {field} is empty, so mark the trap {trap}"
    ]


def test_filled_fields_against_their_traps_come_before_empty_fields_without_one():
    mixed = case("acme-gs-80", ("no_release",), critical=True, currency=None, release_days=14)
    assert spec_problems(spec(cases=[*good_cases(), mixed])) == [
        "acme-gs-80: no_release, so the agreed release_days is empty",
        "acme-gs-80: the agreed currency is empty, so mark the trap no_currency",
    ]


def test_a_critical_case_holds_a_costly_trap():
    ok = [
        case(f"acme-gs-8{n}", (trap,), critical=True)
        for n, trap in enumerate(("no_release", "no_cancellation", "cancellation_in_prose"))
    ]
    assert spec_problems(spec(cases=[*good_cases(), *ok])) == []
    assert spec_problems(spec(cases=[*good_cases(), case("acme-gs-80", ("per_person",), critical=True)])) == [
        "acme-gs-80: a critical case holds a trap for a costly field"
    ]


def test_a_trap_listed_twice_is_named_and_counts_once():
    twice = case("acme-gs-80", ("per_person", "per_person"))
    assert trap_coverage(spec(cases=[twice]))["per_person"] == 1
    assert spec_problems(spec(cases=[*good_cases(), twice])) == ["acme-gs-80: per_person is listed twice"]


def test_both_cancellation_traps_cannot_hold():
    both = case("acme-gs-80", ("no_cancellation", "cancellation_in_prose"), critical=True)
    assert spec_problems(spec(cases=[*good_cases(), both])) == [
        "acme-gs-80: no_cancellation and cancellation_in_prose cannot both hold",
        "acme-gs-80: cancellation_in_prose, so the agreed cancellation is stated",
    ]


def test_cancellation_terms_in_a_sentence_are_stated():
    prose = case("acme-gs-80", ("cancellation_in_prose",), critical=True, cancellation=None)
    assert spec_problems(spec(cases=[*good_cases(), prose])) == [
        "acme-gs-80: the agreed cancellation is empty, so mark the trap no_cancellation",
        "acme-gs-80: cancellation_in_prose, so the agreed cancellation is stated",
    ]


@pytest.mark.parametrize(
    ("changes", "problem"),
    [
        (
            {"prepared_on": date(2027, 1, 23), "signed_on": date(2027, 1, 23)},
            "the specification is prepared after today, 2027-01-22",
        ),
        ({"signed_on": date(2027, 2, 1)}, "the specification is signed after today, 2027-01-22"),
        ({"signed_on": date(2027, 1, 18)}, "the specification is signed before it was prepared"),
    ],
)
def test_the_dates_are_in_order_and_not_in_the_future(changes, problem):
    problems = spec_problems(spec(**changes))
    assert problem in problems and len(problems) == (2 if "prepared after" in problem else 1)


def test_a_specification_signed_on_the_day_it_is_prepared_and_today_is_fine():
    assert spec_problems(spec(prepared_on=date(2027, 1, 22), signed_on=date(2027, 1, 22))) == []


def test_two_cases_per_trap_are_enough():
    assert trap_coverage(spec())["per_person"] == 2
    assert spec_problems(spec()) == []


def test_three_critical_cases_are_needed():
    critical = [c for c in good_cases() if c.critical][:2]
    rest = [c.model_copy(update={"critical": False}) for c in good_cases() if c not in critical]
    assert spec_problems(spec(cases=[*critical, *rest])) == ["the specification needs at least 3 critical cases, has 2"]


def test_three_critical_cases_are_enough():
    critical = [c for c in good_cases() if c.critical][:3]
    rest = [c.model_copy(update={"critical": False}) for c in good_cases() if c not in critical]
    assert spec_problems(spec(cases=[*critical, *rest])) == []


@pytest.mark.parametrize(("mark", "ok"), [(0.5, False), (0.51, True), (1.0, True), (1.01, False)])
def test_the_pass_mark_is_above_a_half(mark, ok):
    assert (spec_problems(spec(pass_mark=mark)) == []) is ok


@pytest.mark.parametrize("changes", [{"signed_off_by": None}, {"signed_off_by": "sponsor"}, {"signed_on": None}])
def test_the_specification_is_signed_by_the_contracts_lead_on_a_date(changes):
    assert spec_problems(spec(**changes)) == ["the specification is signed off by the contracts lead, on a date"]
