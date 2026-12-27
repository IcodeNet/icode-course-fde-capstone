"""Tests for step 3.1. They read the given criteria and notes, and criteria made here: no network."""

import pytest

from main import NEEDED_FIELDS, Criterion, criteria_problems, load_criteria, load_notes, vague_words

NOTES = load_notes()
GIVEN = load_criteria()


def criterion(
    cid="C1",
    statement="Every proposed release period matches the agreed reading",
    kind="exact_match",
    fields=("release_days",),
    critical=True,
    cites=("N4",),
    threshold=None,
) -> Criterion:
    return Criterion(
        id=cid, statement=statement, kind=kind, fields=fields, critical=critical, cites=cites, threshold=threshold
    )


def complete(*extra: Criterion) -> list[Criterion]:
    """Criteria that measure every field, with both costly fields critical, plus any given."""
    return [
        criterion("C1", fields=("release_days", "cancellation")),
        criterion(
            "C2",
            statement="Every other catalogue field matches the agreed reading",
            critical=False,
            fields=("nightly_rate", "currency", "season_start", "season_end"),
        ),
        *extra,
    ]


# vague_words


def test_vague_words_are_found_in_order_each_once():
    assert vague_words("Fast and ACCURATE, and fast again") == ["accurate", "fast"]


def test_a_vague_word_inside_another_word_does_not_count():
    assert vague_words("Breakfast is goodwill, not a measure") == []


def test_a_hyphenated_vague_word_is_found():
    assert vague_words("A user-friendly screen") == ["user-friendly"]


@pytest.mark.parametrize(
    ("statement", "found"),
    [
        ("Rates are read accurately", ["accurately"]),
        ("An improved reading of the rates", ["improved"]),
        ("Faster than the team today", ["faster"]),
        ("Good-quality readings for every contract", ["good"]),
        ("A fast-moving season", ["fast"]),
        ("Robustness on long contracts", ["robustness"]),
        ("It works well and is high quality", ["high quality", "works well"]),
        ("Mostly correct readings", ["mostly correct"]),
        ("Quickly, reliably and easily", ["quickly", "reliably", "easily"]),
    ],
)
def test_the_usual_forms_of_a_vague_word_are_found(statement, found):
    assert vague_words(statement) == found


def test_words_are_listed_in_the_order_of_vague_not_of_the_statement():
    assert vague_words("Easy, then quick, then accurate") == ["accurate", "quick", "easy"]


def test_a_vague_word_glued_to_a_letter_or_digit_is_not_a_word():
    assert vague_words("fast2 and xfast and goods") == []


# criteria_problems


def test_the_given_criteria_have_eight_problems():
    assert criteria_problems(GIVEN, NOTES) == [
        "C4: 'better' is not something a test can measure",
        "C4: answers no observed event",
        "C5: 'accurate' is not something a test can measure",
        "C5: 'fast' is not something a test can measure",
        "C5: answers no observed event",
        "currency: no criterion measures it",
        "season_start: no criterion measures it",
        "season_end: no criterion measures it",
    ]


def test_complete_criteria_have_no_problems():
    assert criteria_problems(complete(), NOTES) == []


def test_junk_criteria_fail():
    junk = [criterion("C1", statement="It works", fields=(), cites=("N1",), critical=False)]
    assert criteria_problems(junk, NOTES) == [
        "C1: too short to stand on its own",
        "C1: name the fields it measures",
        "C1: answers no observed event",
        "release_days: no critical criterion measures it",
        "cancellation: no critical criterion measures it",
        *[f"{field}: no criterion measures it" for field in NEEDED_FIELDS],
    ]


def test_an_id_used_twice_is_named():
    assert criteria_problems(complete(criterion("C1")), NOTES) == ["C1: the id is used twice"]


def test_five_words_are_too_short():
    assert criteria_problems(complete(criterion("C3", statement="Release periods match agreed readings")), NOTES) == [
        "C3: too short to stand on its own"
    ]


def test_a_field_listed_twice_is_named():
    assert criteria_problems(complete(criterion("C3", fields=("currency", "currency"))), NOTES) == [
        "C3: currency is listed twice"
    ]


def test_six_words_are_enough():
    assert (
        criteria_problems(complete(criterion("C3", statement="Release periods match the agreed reading")), NOTES) == []
    )


def test_an_unknown_field_is_named():
    assert criteria_problems(complete(criterion("C3", fields=("allocation",))), NOTES) == [
        "C3: allocation is not a catalogue field"
    ]


@pytest.mark.parametrize("kind", ["approval_required", "pass_rate"])
def test_a_criterion_with_no_single_field_lists_none(kind):
    threshold = 0.95 if kind == "pass_rate" else None
    given = criterion("C3", kind=kind, fields=("currency",), threshold=threshold)
    assert criteria_problems(complete(given), NOTES) == ["C3: this kind of criterion measures no single field"]


@pytest.mark.parametrize(("threshold", "ok"), [(None, False), (0.5, False), (0.51, True), (1.0, True), (1.2, False)])
def test_a_pass_rate_needs_a_threshold_above_a_half(threshold, ok):
    given = criterion("C3", kind="pass_rate", fields=(), threshold=threshold, critical=False)
    problems = criteria_problems(complete(given), NOTES)
    assert (problems == []) is ok
    assert ok or problems == ["C3: a pass rate needs a threshold above 0.5 and at most 1"]


def test_only_a_pass_rate_has_a_threshold():
    assert criteria_problems(complete(criterion("C3", threshold=0.9)), NOTES) == [
        "C3: only a pass rate has a threshold"
    ]


@pytest.mark.parametrize("cites", [("N5",), ("sample",), ("N99",), ()])
def test_a_criterion_answers_an_observed_event(cites):
    # N5 is the contracts lead's opinion; the sample and unknown ids are not events.
    assert criteria_problems(complete(criterion("C3", cites=cites)), NOTES) == ["C3: answers no observed event"]


def test_a_costly_field_needs_a_critical_exact_match():
    criteria = [
        criterion("C1", fields=("release_days",)),
        criterion(
            "C2",
            statement="Every other catalogue field matches the agreed reading",
            critical=False,
            fields=("nightly_rate", "currency", "season_start", "season_end", "cancellation"),
        ),
        criterion("C3", kind="flagged_not_guessed", fields=("cancellation",)),
    ]
    assert criteria_problems(criteria, NOTES) == ["cancellation: no critical criterion measures it"]
