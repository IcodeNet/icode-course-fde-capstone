"""Tests for step 7.3. The engagements are invented; tests that need others build small ones."""

import pytest

from main import Engagement, Note, load_engagements, need_counts, recurring, report

ENGAGEMENTS = load_engagements()


def note(id: str, *needs: str, kind: str = "event") -> Note:
    return Note(id=id, kind=kind, needs=needs, quote="Invented.")  # type: ignore[arg-type]


def engagement(customer: str, *notes: Note) -> Engagement:
    return Engagement(customer=customer, notes=notes)


# need_counts


def test_the_three_engagements_needs():
    assert need_counts(ENGAGEMENTS) == {
        "release period": [("acme-travel", "N4"), ("acme-cruises", "C1"), ("acme-ferries", "R2")],
        "chasing missing terms": [("acme-travel", "N9"), ("acme-cruises", "C4")],
        "numeric dates": [("acme-travel", "N10"), ("acme-ferries", "R1")],
        "per-person rate": [("acme-travel", "N6"), ("acme-cruises", "C2")],
        "child prices": [("acme-cruises", "C2")],
        "currency": [("acme-cruises", "C5")],
        "fuel surcharge": [("acme-ferries", "R4")],
    }


def test_the_needs_are_ordered_by_engagements_then_name():
    assert list(need_counts(ENGAGEMENTS))[:4] == [
        "release period",
        "chasing missing terms",
        "numeric dates",
        "per-person rate",
    ]


def test_opinions_do_not_count():
    counts = need_counts([engagement("acme-a", note("A1", "dashboards", kind="opinion"), note("A2", "dates"))])
    assert counts == {"dates": [("acme-a", "A2")]}


def test_a_need_counts_once_per_engagement_with_its_first_event():
    counts = need_counts(
        [
            engagement("acme-a", note("A1", "dates", kind="opinion"), note("A2", "dates"), note("A3", "dates")),
            engagement("acme-b", note("B1", "dates")),
        ]
    )
    assert counts == {"dates": [("acme-a", "A2"), ("acme-b", "B1")]}


def test_needs_are_counted_in_one_form():
    counts = need_counts(
        [engagement("acme-a", note("A1", " Release  Period ")), engagement("acme-b", note("B1", "release period"))]
    )
    assert counts == {"release period": [("acme-a", "A1"), ("acme-b", "B1")]}


def test_one_note_may_show_several_needs():
    counts = need_counts([engagement("acme-a", note("A1", "rates", "dates"))])
    assert counts == {"dates": [("acme-a", "A1")], "rates": [("acme-a", "A1")]}


def test_the_same_need_twice_in_one_note_counts_once():
    assert need_counts([engagement("acme-a", note("A1", "dates", "Dates"))]) == {"dates": [("acme-a", "A1")]}


def test_more_engagements_come_before_the_alphabet():
    counts = need_counts(
        [engagement("acme-a", note("A1", "zebra", "apple")), engagement("acme-b", note("B1", "zebra"))]
    )
    assert list(counts) == ["zebra", "apple"]


def test_no_engagements_have_no_needs():
    assert need_counts([]) == {}


# recurring


def test_the_recurring_needs():
    assert recurring(need_counts(ENGAGEMENTS)) == [
        "release period",
        "chasing missing terms",
        "numeric dates",
        "per-person rate",
    ]


@pytest.mark.parametrize(("at_least", "count"), [(1, 7), (2, 4), (3, 1), (4, 0)])
def test_the_threshold_is_at_least(at_least, count):
    assert len(recurring(need_counts(ENGAGEMENTS), at_least)) == count


# report


def test_the_report_for_the_product_team():
    assert report(ENGAGEMENTS) == (
        "# Needs that keep coming back: 3 engagements\n"
        "\n"
        "## Recurring\n"
        "- release period: 3 of 3 engagements [acme-travel N4, acme-cruises C1, acme-ferries R2]\n"
        "- chasing missing terms: 2 of 3 engagements [acme-travel N9, acme-cruises C4]\n"
        "- numeric dates: 2 of 3 engagements [acme-travel N10, acme-ferries R1]\n"
        "- per-person rate: 2 of 3 engagements [acme-travel N6, acme-cruises C2]\n"
        "\n"
        "## Not recurring yet\n"
        "- child prices [acme-cruises C2]\n"
        "- currency [acme-cruises C5]\n"
        "- fuel surcharge [acme-ferries R4]\n"
        "\n"
        "## How it is counted\n"
        "Only events count, once per engagement; 3 opinions are left out.\n"
    )


def test_the_report_fits_a_page():
    assert len(report(ENGAGEMENTS).split()) <= 300


def test_a_section_with_no_needs_says_none():
    text = report([engagement("acme-a", note("A1", "dates"), note("A2", "rates", kind="opinion"))])
    assert "## Recurring\n- none\n" in text
    assert "## Not recurring yet\n- dates [acme-a A1]\n" in text
    assert text.startswith("# Needs that keep coming back: 1 engagement\n")
    assert text.endswith("1 opinion is left out.\n")


def test_the_threshold_moves_needs_between_sections():
    text = report(ENGAGEMENTS, at_least=3)
    assert "## Recurring\n- release period: 3 of 3 engagements" in text
    assert "- numeric dates [acme-travel N10, acme-ferries R1]\n" in text


def test_two_engagements_and_two_opinions_are_plural():
    text = report(
        [
            engagement("acme-a", note("A1", "dates"), note("A2", "x", kind="opinion")),
            engagement("acme-b", note("B1", "dates"), note("B2", "y", kind="opinion")),
        ]
    )
    assert "- dates: 2 of 2 engagements [acme-a A1, acme-b B1]" in text
    assert text.startswith("# Needs that keep coming back: 2 engagements\n") and text.endswith(
        "2 opinions are left out.\n"
    )
