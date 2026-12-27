"""Tests for step 5.3. The evidence is invented; each test that needs other evidence changes a copy."""

from decimal import Decimal

import pytest

from main import SECTIONS, load_evidence, numbers_in, sections, summary, summary_problems

EVIDENCE = load_evidence()


def page() -> str:
    """The summary of the given evidence."""
    return summary(EVIDENCE)


def edited(old: str, new: str) -> str:
    text = page()
    assert text.count(old) == 1, old
    return text.replace(old, new)


# numbers_in


def test_numbers_are_read_in_order_as_decimals():
    assert numbers_in("6 intended, 4.5 of 11.7 hours, 90%, 6 again") == [
        Decimal("6"),
        Decimal("4.5"),
        Decimal("11.7"),
        Decimal("90"),
        Decimal("6"),
    ]


def test_ids_and_build_labels_are_not_numbers():
    assert numbers_in("acme-ct-117 and acme-gs-07 in build v0.4 and v10.2.1") == []


def test_a_text_without_numbers_has_none():
    assert numbers_in("the build flags it") == []


# summary


def test_the_summary_of_week_three():
    assert page().splitlines()[0] == "# acme-travel: supplier contract and rate extractor, week 3 of the pilot"
    assert list(sections(page())) == list(SECTIONS)
    assert sections(page())["Today's score"] == [
        "- Build v0.4 passes 10 of 10 cases of the signed extract, ten cases of the golden set, against a pass mark "
        "of 90%. [gate report]",
        "- The contracts lead accepted it on its gate report; the whole golden set runs before the roll-out.",
    ]
    assert sections(page())["Adoption"] == [
        "- 6 intended, 5 tried, 2 came back, 2 relied on it. [usage log]",
        "- The biggest drop: tried to came back: 3 of 5 people lost. [usage log]",
        "- 4.1 of 11.7 hours a week saved against typing contracts by hand. [usage log] [baseline]",
        f"- Next: {EVIDENCE.next_step}",
    ]


def test_the_summary_carries_the_outcome_failure_and_decision_as_given():
    found = sections(page())
    assert found["Outcome"] == [EVIDENCE.outcome]
    assert found["The failure we showed"] == [f"- acme-ct-117: {EVIDENCE.failure.what_happens}"]
    assert found["Decision needed"] == [f"- {EVIDENCE.decision}"]


def test_the_summary_has_a_blank_line_after_the_title_and_each_section():
    assert "\n\n## Outcome\n" in page() and "\n\n## Decision needed\n" in page() and page().endswith("?\n")
    assert "\n\n\n" not in page()


def test_the_summary_is_built_from_the_evidence_not_from_this_week():
    other = EVIDENCE.model_copy(
        update={
            "week": 5,
            "gate": EVIDENCE.gate.model_copy(update={"build": "v0.6", "cases_passed": 9, "accepted_by": "IT lead"}),
            "funnel": {"intended": 8, "tried": 7, "came back": 6, "relied on it": 4},
            "hours_saved": "6.2",
        }
    )
    page = summary(other)
    assert "week 5 of the pilot" in page
    assert "- Build v0.6 passes 9 of 10 cases" in page
    assert "- The IT lead accepted it" in page
    assert "- 8 intended, 7 tried, 6 came back, 4 relied on it. [usage log]" in page
    assert "- 6.2 of 11.7 hours a week" in page


def test_the_summary_has_no_problems_and_fits_a_page():
    assert summary_problems(page(), EVIDENCE) == []
    assert len(page().split()) <= 300


# summary_problems


@pytest.mark.parametrize(
    "change",
    [
        ("## Outcome", "## Architecture"),
        ("## Decision needed", "## Features\n- twelve\n\n## Decision needed"),
        ("", None),
    ],
)
def test_the_sections_must_be_exactly_these_in_order(change):
    old, new = change
    text = "" if new is None else page().replace(old, new)
    assert summary_problems(text, EVIDENCE) == [
        "the summary's sections are Outcome, Today's score, The failure we showed, Adoption, Decision needed, "
        "in this order"
    ]


def test_more_than_a_page_is_named():
    text = edited("## Adoption\n", "## Adoption\n" + "- and so on and so forth\n" * 30)
    words = len(text.split())
    assert words > 300
    assert summary_problems(text, EVIDENCE) == [f"the summary is {words} words; one page is 300"]


def test_a_page_of_exactly_three_hundred_words_passes():
    padding = 300 - len(page().split())
    text = edited("## Adoption\n", "## Adoption\n- " + "word " * (padding - 1) + "\n")
    assert len(text.split()) == 300
    assert summary_problems(text, EVIDENCE) == []


def test_a_number_from_nowhere_is_named_once():
    text = edited("2 relied on it. [usage log]", "2 relied on it, 95% of the team happy, 95% again. [usage log]")
    assert summary_problems(text, EVIDENCE) == ["95 is not in the evidence"]


def test_a_rounded_number_is_not_the_evidences():
    text = edited("4.1 of 11.7 hours", "4.1 of 12 hours")
    assert summary_problems(text, EVIDENCE) == [
        "12 is not in the evidence",
        "Adoption: does not give the hours saved, 4.1 of 11.7",
    ]


def test_the_same_number_written_with_a_trailing_zero_is_the_same():
    text = edited("[usage log] [baseline]", "(4.10 hours) [usage log] [baseline]")
    assert summary_problems(text, EVIDENCE) == []


def test_every_line_with_a_number_cites_its_source():
    text = edited(" against a pass mark of 90%. [gate report]", " against a pass mark of 90%.")
    assert summary_problems(text, EVIDENCE) == [
        "a number with no source: - Build v0.4 passes 10 of 10 cases of the signed extract, ten cases of the golden "
        "set, against a pass mark of 90%."
    ]


def test_a_source_that_is_not_on_the_list_does_not_count():
    text = edited("[usage log]\n- The biggest", "[trust me]\n- The biggest")
    assert summary_problems(text, EVIDENCE) == [
        "a number with no source: - 6 intended, 5 tried, 2 came back, 2 relied on it. [trust me]"
    ]


def test_a_line_without_numbers_needs_no_source():
    text = edited(
        "- The contracts lead accepted it on its gate report; the whole", "- The contracts lead accepted it; the whole"
    )
    assert summary_problems(text, EVIDENCE) == []


def test_a_better_score_than_the_gate_is_named():
    worse = EVIDENCE.model_copy(update={"gate": EVIDENCE.gate.model_copy(update={"cases_passed": 9})})
    assert summary_problems(page(), worse) == ["Today's score: does not give 9 of 10"]


def test_the_failure_names_its_case():
    text = edited("- acme-ct-117: the contract", "- One contract: the contract")
    assert summary_problems(text, EVIDENCE) == ["The failure we showed: does not name acme-ct-117"]


def test_the_failure_shown_must_be_the_evidences():
    text = edited("- acme-ct-117: the contract", "- acme-ct-112: the contract")
    assert summary_problems(text, EVIDENCE) == ["The failure we showed: does not name acme-ct-117"]


@pytest.mark.parametrize(
    ("decision", "problems"),
    [
        ("- The sponsor rolls it out.", ["Decision needed: ask for one decision"]),
        ("- Will the sponsor roll it out? And to the hotels?", ["Decision needed: ask for one decision"]),
        ("- Will you roll it out to the whole team?", ["Decision needed: does not say who decides: the sponsor"]),
    ],
)
def test_one_decision_asked_of_the_decider(decision, problems):
    text = edited(f"- {EVIDENCE.decision}", decision)
    assert summary_problems(text, EVIDENCE) == problems


def test_a_page_with_every_fact_taken_out_names_every_one():
    bare = "\n\n".join(f"## {name}\n- Very good." for name in SECTIONS) + "\n"
    assert summary_problems(bare, EVIDENCE) == [
        "Today's score: does not give 10 of 10",
        "The failure we showed: does not name acme-ct-117",
        "Adoption: does not give the hours saved, 4.1 of 11.7",
        "Decision needed: ask for one decision",
        "Decision needed: does not say who decides: the sponsor",
    ]


def test_a_number_is_checked_against_the_source_its_line_cites():
    text = edited("- Next: ", "- 90% of the team relied on it, saving 6 hours a week. [usage log]\n- Next: ")
    assert summary_problems(text, EVIDENCE) == [
        "90 does not come from [usage log]: - 90% of the team relied on it, saving 6 hours a week. [usage log]"
    ]


def test_a_gate_figure_cited_to_the_baseline_is_named():
    text = edited("pass mark of 90%. [gate report]", "pass mark of 90%. [baseline]")
    assert summary_problems(text, EVIDENCE) == [
        "10 does not come from [baseline]: - Build v0.4 passes 10 of 10 cases of the signed extract, ten cases of the "
        "golden set, against a pass mark of 90%. [baseline]",
        "10 does not come from [baseline]: - Build v0.4 passes 10 of 10 cases of the signed extract, ten cases of the "
        "golden set, against a pass mark of 90%. [baseline]",
        "90 does not come from [baseline]: - Build v0.4 passes 10 of 10 cases of the signed extract, ten cases of the "
        "golden set, against a pass mark of 90%. [baseline]",
    ]


def test_a_line_may_cite_two_sources():
    text = edited("[usage log] [baseline]", "[baseline] [usage log]")
    assert summary_problems(text, EVIDENCE) == []


def test_a_number_in_the_decision_needs_its_source_too():
    text = edited(f"- {EVIDENCE.decision}", "- Will the sponsor roll it out to all 6 people?")
    assert summary_problems(text, EVIDENCE) == [
        "a number with no source: - Will the sponsor roll it out to all 6 people?"
    ]


def test_numbers_written_in_words_are_not_read():
    text = edited("4.1 of 11.7 hours a week saved", "4.1 of 11.7 hours a week saved, about five in all,")
    assert summary_problems(text, EVIDENCE) == []


def test_a_score_inside_a_longer_one_does_not_count():
    text = edited("passes 10 of 10 cases", "passes 110 of 100 cases")
    assert "Today's score: does not give 10 of 10" in summary_problems(text, EVIDENCE)


def test_a_section_heading_given_twice_is_named():
    text = page() + "\n## Outcome\nIt is a great success, everyone agrees.\n"
    assert summary_problems(text, EVIDENCE) == [
        "the summary's sections are Outcome, Today's score, The failure we showed, Adoption, Decision needed, "
        "in this order"
    ]


def test_a_minus_sign_is_part_of_the_number():
    assert numbers_in("saved -4.1 hours, weeks 1-3, item - 6") == [
        Decimal("-4.1"),
        Decimal("1"),
        Decimal("3"),
        Decimal("6"),
    ]
    text = edited("- 4.1 of 11.7 hours", "- -4.1 of 11.7 hours")
    assert summary_problems(text, EVIDENCE) == [
        "-4.1 is not in the evidence",
        "Adoption: does not give the hours saved, 4.1 of 11.7",
    ]


def test_the_hours_are_compared_as_values():
    assert summary_problems(edited("4.1 of 11.7 hours", "4.10 of 11.70 hours"), EVIDENCE) == []


def test_the_titles_week_is_the_evidences():
    text = edited("week 3 of the pilot", "week 4 of the pilot")
    assert summary_problems(text, EVIDENCE) == [
        "the title's 4 is not the week of the pilot, 3",
        "4 is not in the evidence",
    ]
    other = edited("week 3 of the pilot", "week 5 of the pilot")
    assert summary_problems(other, EVIDENCE) == ["the title's 5 is not the week of the pilot, 3"]


def test_a_longer_id_is_not_the_failures():
    text = edited("- acme-ct-117: the contract", "- acme-ct-1170: the contract")
    assert summary_problems(text, EVIDENCE) == ["The failure we showed: does not name acme-ct-117"]


def test_the_decider_is_a_word_of_its_own():
    text = edited(f"- {EVIDENCE.decision}", "- Will the sponsorship committee roll it out to everyone?")
    assert summary_problems(text, EVIDENCE) == ["Decision needed: does not say who decides: the sponsor"]


def test_text_between_the_title_and_the_first_section_is_checked_too():
    text = edited("\n\n## Outcome", "\n\n   It saves 6 hours a week, and 4.1 of them are real.  \n\n## Outcome")
    assert summary_problems(text, EVIDENCE) == [
        "a number with no source: It saves 6 hours a week, and 4.1 of them are real."
    ]
    sourced = edited("\n\n## Outcome", "\n\nWeek 3 of 3 so far. [usage log]\n\n## Outcome")
    assert summary_problems(sourced, EVIDENCE) == []


def test_the_title_cites_nothing_and_is_checked_against_the_week():
    assert page().splitlines()[0].endswith("week 3 of the pilot")
    assert summary_problems(page(), EVIDENCE) == []


def test_blank_lines_before_the_title_are_skipped():
    assert summary_problems("\n  \n" + page(), EVIDENCE) == []
    assert summary_problems("\n" + page().replace("week 3 of the pilot", "week 4 of the pilot"), EVIDENCE)[0] == (
        "the title's 4 is not the week of the pilot, 3"
    )
