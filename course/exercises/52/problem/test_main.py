"""Tests for step 5.2. The usage log is invented; each test that needs another log builds a small one."""

from decimal import Decimal

import pytest

from main import STAGES, Event, UsageLog, User, biggest_drop, funnel, hours_saved, load_log

LOG = load_log()


def log(*events: tuple[str, int, str, str | None], intended: tuple[str, ...] = ("u1", "u2", "u3")) -> UsageLog:
    """A small log: each event is (user, week, kind, minutes)."""
    return UsageLog(
        customer="acme-travel",
        intended=tuple(User(id=u, role="contracts assistant") for u in intended),
        events=tuple(
            Event(user=u, week=w, kind=k, case_id=None if m is None else f"acme-ct-{i}", minutes=m)  # type: ignore[arg-type]
            for i, (u, w, k, m) in enumerate(events)
        ),
    )


# funnel


def test_the_pilots_funnel_at_week_three():
    assert funnel(LOG, 3) == {"intended": 6, "tried": 5, "came back": 2, "relied on it": 2}


def test_the_funnel_keeps_the_stages_in_order():
    assert list(funnel(LOG, 3)) == list(STAGES)


def test_the_funnel_at_week_one_has_nobody_back_yet():
    assert funnel(LOG, 1) == {"intended": 6, "tried": 5, "came back": 0, "relied on it": 0}


def test_someone_not_intended_never_counts():
    small = log(("sponsor", 1, "opened", None), ("sponsor", 2, "row_accepted_unchanged", "3.0"))
    assert funnel(small, 2) == {"intended": 3, "tried": 0, "came back": 0, "relied on it": 0}


def test_events_after_this_week_do_not_count():
    small = log(("u1", 1, "opened", None), ("u1", 2, "row_accepted_unchanged", "4.0"), ("u2", 2, "opened", None))
    assert funnel(small, 1) == {"intended": 3, "tried": 1, "came back": 0, "relied on it": 0}


def test_two_events_in_one_week_are_not_coming_back():
    small = log(("u1", 2, "opened", None), ("u1", 2, "row_accepted_unchanged", "4.0"))
    assert funnel(small, 2)["came back"] == 0


def test_relying_needs_coming_back():
    small = log(("u1", 2, "row_accepted_unchanged", "4.0"))
    assert funnel(small, 2) == {"intended": 3, "tried": 1, "came back": 0, "relied on it": 0}


def test_relying_needs_a_row_accepted_unchanged_this_week():
    small = log(
        ("u1", 1, "row_accepted_unchanged", "4.0"),
        ("u1", 2, "row_edited", "9.0"),
        ("u2", 1, "opened", None),
        ("u2", 2, "row_accepted_unchanged", "4.0"),
    )
    assert funnel(small, 2) == {"intended": 3, "tried": 2, "came back": 2, "relied on it": 1}


def test_a_week_in_between_still_counts_as_coming_back():
    small = log(("u1", 1, "opened", None), ("u1", 3, "row_accepted_unchanged", "4.0"))
    assert funnel(small, 3) == {"intended": 3, "tried": 1, "came back": 1, "relied on it": 1}


def test_a_person_counts_once_at_each_stage():
    small = log(*[("u1", w, "row_accepted_unchanged", "4.0") for w in (1, 1, 2, 2, 2)])
    assert funnel(small, 2) == {"intended": 3, "tried": 1, "came back": 1, "relied on it": 1}


# biggest_drop


def test_the_pilots_biggest_drop():
    assert biggest_drop(funnel(LOG, 3)) == "tried to came back: 3 of 5 people lost"


@pytest.mark.parametrize(
    ("counts", "words"),
    [
        ((6, 2, 2, 2), "intended to tried: 4 of 6 people lost"),
        ((6, 6, 6, 1), "came back to relied on it: 5 of 6 people lost"),
        ((6, 4, 2, 2), "intended to tried: 2 of 6 people lost"),
        ((6, 6, 4, 2), "tried to came back: 2 of 6 people lost"),
        ((5, 5, 5, 5), "no one is lost"),
        ((0, 0, 0, 0), "no one is lost"),
    ],
)
def test_the_biggest_drop_names_its_stages_and_the_earlier_on_a_tie(counts, words):
    assert biggest_drop(dict(zip(STAGES, counts, strict=True))) == words


# hours_saved


def test_the_pilots_hours_saved_in_week_three():
    # 8 x (23.30 - 5.0) + (23.30 - 14.0) + (23.30 - 12.0) - 2.0 + (23.30 - 11.0) + 4 x (23.30 - 5.5) = 248.5 minutes
    assert hours_saved(LOG, 3) == Decimal("4.1")


@pytest.mark.parametrize(
    ("kind", "case_id", "minutes"),
    [
        ("opened", "acme-ct-1", "3.0"),
        ("opened", None, "3.0"),
        ("row_edited", "acme-ct-1", None),
        ("row_edited", None, "3.0"),
    ],
)
def test_minutes_and_a_contract_go_with_row_events_only(kind, case_id, minutes):
    with pytest.raises(ValueError):
        Event(user="u1", week=1, kind=kind, case_id=case_id, minutes=minutes)


def test_the_pilots_hours_saved_in_week_one():
    # 23.30 - 12.0 + 23.30 - 6.5 - 3.0 + 23.30 - 15.0 + 23.30 - 5.0 = 51.7 minutes
    assert hours_saved(LOG, 1) == Decimal("0.9")


def test_a_rejected_row_costs_its_minutes():
    small = log(("u1", 1, "row_rejected", "6.0"))
    assert hours_saved(small, 1) == Decimal("-0.1")


def test_an_edited_row_saves_less_than_an_accepted_one():
    accepted = log(*[("u1", 1, "row_accepted_unchanged", "5.0")] * 10)
    edited = log(*[("u1", 1, "row_edited", "11.0")] * 10)
    # 10 x 18.30 = 183.0 minutes is 3.05 hours, half up to 3.1; 10 x 12.30 = 123.0 minutes is 2.05, to 2.1
    assert (hours_saved(accepted, 1), hours_saved(edited, 1)) == (Decimal("3.1"), Decimal("2.1"))


def test_only_this_weeks_rows_and_intended_users_count():
    small = log(("u1", 1, "row_accepted_unchanged", "3.30"), ("sponsor", 2, "row_accepted_unchanged", "3.30"))
    assert hours_saved(small, 2) == Decimal("0.0")
    assert hours_saved(small, 1) == Decimal("0.3")


def test_opening_the_screen_saves_nothing():
    assert hours_saved(log(*[("u1", 1, "opened", None)] * 5), 1) == Decimal("0.0")


def test_the_minutes_add_up_exactly_before_rounding():
    # Three rows of 23.30 - 20.30 = 3.00 minutes: 9 minutes, 0.15 hours, half up to 0.2. Rounding each row first
    # (0.05 hours, to 0.1 or to 0.0) gives 0.3 or 0.0.
    assert hours_saved(log(*[("u1", 1, "row_edited", "20.30")] * 3), 1) == Decimal("0.2")
