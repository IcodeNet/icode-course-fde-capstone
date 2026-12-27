"""Tests for step 1.1. They read the given notes and notes made here: no network."""

from datetime import date
from pathlib import Path

import pytest

from main import Interview, Note, evidence_by_role, note_problems, opinion_only, read_interviews

GIVEN = read_interviews((Path(__file__).parent / "interviews.md").read_text(encoding="utf-8"))
HELD = date(2027, 1, 12)


def event(nid: str, happened: date, quote: str = "Yesterday I typed a contract.") -> Note:
    return Note(nid, "event", happened, quote)


def opinion(nid: str, quote: str = "It takes too long.") -> Note:
    return Note(nid, "opinion", None, quote)


def interview(iid: str, role: str, *notes: Note, held: date = HELD) -> Interview:
    return Interview(iid, role, held, notes)


# The given notes.


def test_the_given_notes_hold_six_interviews_and_eighteen_notes():
    assert [i.role for i in GIVEN] == [
        "sponsor",
        "contracts lead",
        "contracts assistant",
        "contracts assistant",
        "IT lead",
        "data protection officer",
    ]
    assert sum(len(i.notes) for i in GIVEN) == 18


def test_the_given_notes_have_an_old_event_and_a_phone_number():
    assert note_problems(GIVEN) == [
        "N11: the event is 53 days before the interview; ask about the last time it happened",
        "N13: the quote holds contact details; remove them",
    ]


# note_problems


def test_good_notes_have_no_problems():
    assert note_problems([interview("I1", "contracts lead", event("N1", date(2027, 1, 11)), opinion("N2"))]) == []


def test_a_role_off_the_stakeholder_map_is_named():
    assert note_problems([interview("I1", "finance director", opinion("N1"))]) == [
        "I1: finance director is not on the stakeholder map"
    ]


def test_the_stakeholder_map_can_be_given():
    assert note_problems([interview("I1", "finance director", opinion("N1"))], stakeholders=("finance director",)) == []


def test_an_id_used_twice_is_named_at_its_second_use():
    given = [interview("I1", "sponsor", opinion("N1")), interview("I2", "IT lead", opinion("N1"), opinion("N2"))]
    assert note_problems(given) == ["N1: the id is used twice"]


def test_an_event_after_the_interview_is_named():
    assert note_problems([interview("I1", "IT lead", event("N1", date(2027, 1, 13)))]) == [
        "N1: the event is dated after the interview"
    ]


@pytest.mark.parametrize(("happened", "problems"), [(date(2026, 12, 13), 0), (date(2026, 12, 12), 1), (HELD, 0)])
def test_an_event_up_to_thirty_days_old_is_recent(happened, problems):
    assert len(note_problems([interview("I1", "IT lead", event("N1", happened))])) == problems


def test_an_old_event_says_how_old_and_what_to_ask():
    assert note_problems([interview("I1", "IT lead", event("N1", date(2026, 12, 1)))]) == [
        "N1: the event is 42 days before the interview; ask about the last time it happened"
    ]


@pytest.mark.parametrize(
    "quote",
    [
        "I emailed contracts@acme-harbour.example about it.",
        "Ring the desk on 0000 111 2222.",
        "Ring the desk on +440001112222.",
        "Ring the desk on 000-111-2222.",
        "Ring the desk on (0000) 111 2222.",
        "Ring the desk on +44 (0) 000 111 2222.",
    ],
)
def test_contact_details_in_a_quote_are_named(quote):
    assert note_problems([interview("I1", "IT lead", opinion("N1", quote))]) == [
        "N1: the quote holds contact details; remove them"
    ]


@pytest.mark.parametrize(
    "quote",
    [
        "It cost us £380.",
        "142 contracts so far.",
        "The export runs at 02:00.",
        "1/6/27",
        "Two (2) contracts, 12 rooms.",
    ],
)
def test_money_counts_times_and_dates_are_not_contact_details(quote):
    assert note_problems([interview("I1", "IT lead", opinion("N1", quote))]) == []


def test_problems_follow_the_interviews_then_the_notes_then_the_checks():
    old = event("N2", date(2026, 11, 1), "Ring me on 0000 111 2222.")
    given = [interview("I1", "auditor", opinion("N1"), old), interview("I2", "sponsor", opinion("N2"))]
    assert note_problems(given) == [
        "I1: auditor is not on the stakeholder map",
        "N2: the event is 72 days before the interview; ask about the last time it happened",
        "N2: the quote holds contact details; remove them",
        "N2: the id is used twice",
    ]


# evidence_by_role and opinion_only


def test_the_given_evidence_by_role():
    assert evidence_by_role(GIVEN) == {
        "sponsor": (0, 2),
        "contracts lead": (3, 1),
        "contracts assistant": (7, 0),
        "IT lead": (2, 1),
        "data protection officer": (1, 1),
    }


def test_two_interviews_with_one_role_are_added_together():
    given = [interview("I1", "IT lead", opinion("N1")), interview("I2", "IT lead", event("N2", HELD), opinion("N3"))]
    assert evidence_by_role(given) == {"IT lead": (1, 2)}


def test_roles_are_in_the_order_first_interviewed():
    given = [interview("I1", "sponsor"), interview("I2", "IT lead"), interview("I3", "sponsor")]
    assert list(evidence_by_role(given)) == ["sponsor", "IT lead"]


def test_the_sponsor_has_only_opinions_so_far():
    assert opinion_only(GIVEN) == ["sponsor"]


def test_a_role_with_no_notes_is_not_opinion_only():
    assert opinion_only([interview("I1", "sponsor")]) == []


# read_interviews: given.


def test_a_line_that_is_not_a_note_is_refused_with_its_number():
    with pytest.raises(ValueError, match="line 2"):
        read_interviews("## I1 · sponsor · 2027-01-11\n- N1 it takes too long\n")
