"""Tests for step 7.1. They check patterns made here, then your own pattern in pattern.md: no network."""

from pathlib import Path

import pytest

from main import SECTIONS, load_findings, pattern_problems, sections, trap_problems

HERE = Path(__file__).parent
FINDINGS = load_findings()
GOOD = """# Pattern

## Problem
A team types supplier contract terms into a catalogue by hand, and the costly mistakes hide in the hardest terms.

## Context
Contracts arrive in many shapes, a few hundred a season, and the catalogue prices what customers are quoted.

## Design
A model reads each contract into a strict shape, rules in code check it, and a person approves every row.

## Traps
- T1: Building what the sponsor asks for instead of what the team needs [F4]
- T2: Letting the model guess a release period the contract does not state [F1, F5]
- T3: Reading a rate per person as the rate for a whole room [F2]

## Evidence
- The first prototype scored 17% on the team's needs [F4].

## Template
discovery-brief.md, scope-of-work.md, eval-spec.json, demo-script.md and handover/README.md.

## Review
Reviewed by: practice lead
"""


def pattern(**changes: str) -> str:
    """GOOD with the body of each named section replaced."""
    text = GOOD
    for name, new in changes.items():
        start = text.index(f"## {name}\n") + len(f"## {name}\n")
        end = text.find("\n## ", start)
        text = text[:start] + new + ("\n" + text[end:] if end != -1 else "\n")
    return text


TRAPS = sections(GOOD)["Traps"]


# trap_problems


def test_good_traps_have_no_problems():
    assert trap_problems(TRAPS, FINDINGS) == []


def test_every_trap_problem_is_named_in_order():
    lines = [
        "Not a trap at all, just words",
        "- T1: Building what the sponsor asks for instead [F4]",
        "- T1: Guessing a release period the contract does not state [F1]",
        "- T2: Too short [F2]",
        "- T3: Reading a rate per person as a room rate",
        "- T4: Accepting dates that read both ways, day or month first [F3, F99, Z1]",
    ]
    assert trap_problems(lines, FINDINGS) == [
        "Traps, line 1: start with an id such as T1:",
        "T1: the id is used twice",
        "T2: too short to stand on its own",
        "T3: ties to no finding",
        "T4: cites F99, which is not a finding of this engagement",
        "T4: cites Z1, which is not a finding of this engagement",
    ]


def test_fewer_than_three_traps_are_named():
    assert trap_problems(TRAPS[:2], FINDINGS) == ["Traps: name at least 3"]
    assert trap_problems([], FINDINGS) == ["Traps: name at least 3"]


def test_a_trap_used_twice_counts_once_towards_three():
    assert trap_problems([TRAPS[0], TRAPS[0], TRAPS[1]], FINDINGS) == [
        "T1: the id is used twice",
        "Traps: name at least 3",
    ]


def test_six_words_are_enough_and_citations_do_not_count():
    lines = [*TRAPS[:2], "- T3: one two three four five six [F2]"]
    assert trap_problems(lines, FINDINGS) == []
    lines = [*TRAPS[:2], "- T3: one two three four five [F2] [F3]"]
    assert trap_problems(lines, FINDINGS) == ["T3: too short to stand on its own"]


# pattern_problems


def test_a_good_pattern_has_no_problems():
    assert pattern_problems(GOOD, FINDINGS) == []


@pytest.mark.parametrize(
    "text",
    [
        GOOD.replace("## Evidence", "## Swap").replace("## Template", "## Evidence").replace("## Swap", "## Template"),
        GOOD.replace("## Evidence", "## Proof"),
        GOOD.replace("## Review\n", "## Notes\n- later\n\n## Review\n"),
        "",
    ],
)
def test_the_sections_must_be_exactly_these_in_order(text):
    assert pattern_problems(text, FINDINGS) == [
        "the pattern's sections are Problem, Context, Design, Traps, Evidence, Template, Review, in this order"
    ]


def test_problem_context_and_design_stand_on_their_own():
    text = pattern(Problem="It is slow.", Design="Use AI for it and check the results somehow later.")
    assert pattern_problems(text, FINDINGS) == [
        "Problem: too short to stand on its own",
        "Design: too short to stand on its own",
    ]


def test_twelve_words_are_enough():
    text = pattern(Context="one two three four five six seven eight nine ten eleven twelve")
    assert pattern_problems(text, FINDINGS) == []


@pytest.mark.parametrize(
    ("section", "line"),
    [
        ("Context", "At acme-travel contracts arrive in many shapes, a few hundred a season, and more."),
        ("Traps", "- T4: Trusting Acme Harbour Hotel's dates without reading them [F3]"),
        (
            "Template",
            "acme-travel's discovery-brief.md, scope-of-work.md, eval-spec.json, demo-script.md, handover/README.md",
        ),
    ],
)
def test_the_general_sections_name_no_customer_or_supplier(section, line):
    body = "\n".join([*TRAPS, line]) if section == "Traps" else line
    text = pattern(**{section: body})
    assert pattern_problems(text, FINDINGS) == [
        f"{section}: names a customer or a supplier; write it for the next customer"
    ]


def test_the_evidence_may_name_the_customer():
    text = pattern(Evidence="- At acme-travel the first prototype scored 17% on the team's needs [F4].")
    assert pattern_problems(text, FINDINGS) == []


def test_the_evidence_cites_real_findings():
    text = pattern(Evidence="- The prototype was poor.\n- A build was blocked [F5, F12].")
    assert pattern_problems(text, FINDINGS) == [
        "Evidence, line 1: cites no finding",
        "Evidence, line 2: cites F12, which is not a finding of this engagement",
    ]


def test_empty_evidence_is_named():
    text = GOOD.replace("- The first prototype scored 17% on the team's needs [F4].\n", "")
    assert pattern_problems(text, FINDINGS) == ["Evidence: cite the findings behind the traps"]


def test_the_template_names_every_document():
    text = pattern(Template="discovery-brief.md and scope-of-work.md, and the rest later.")
    assert pattern_problems(text, FINDINGS) == [
        "Template: does not name eval-spec.json",
        "Template: does not name demo-script.md",
        "Template: does not name handover/README.md",
    ]


@pytest.mark.parametrize(
    ("review", "problem"),
    [
        ("Looks fine to me.", "Review: not reviewed by the practice lead"),
        ("Reviewed by: sponsor", "Review: reviewed by the sponsor; the practice lead reviews a pattern"),
        (
            "Reviewed by: forward deployed engineer",
            "Review: reviewed by the forward deployed engineer; the practice lead reviews a pattern",
        ),
    ],
)
def test_the_practice_lead_reviews_the_pattern(review, problem):
    assert pattern_problems(pattern(Review=review), FINDINGS) == [problem]


def test_the_first_review_line_counts():
    text = pattern(Review="Reviewed by:  practice lead \nReviewed by: sponsor")
    assert pattern_problems(text, FINDINGS) == []


def test_the_trap_problems_come_between_the_names_and_the_evidence():
    text = pattern(Context="At acme-travel " + "word " * 12, Traps="- T1: Too short [F4]", Evidence="- Nothing cited.")
    assert pattern_problems(text, FINDINGS) == [
        "Context: names a customer or a supplier; write it for the next customer",
        "T1: too short to stand on its own",
        "Traps: name at least 3",
        "Evidence, line 1: cites no finding",
    ]


# Your own pattern


def own() -> str:
    return (HERE / "pattern.md").read_text(encoding="utf-8")


def test_your_pattern_has_no_problems():
    assert pattern_problems(own(), FINDINGS) == []


def test_your_pattern_uses_the_whole_structure_and_ties_traps_to_findings():
    found = sections(own())
    assert list(found) == list(SECTIONS)
    assert len([line for line in found["Traps"] if line.startswith("- T")]) >= 3


def test_a_section_heading_given_twice_is_named():
    text = GOOD + "\n## Traps\n- T9: An extra trap with nothing behind it at all\n"
    assert pattern_problems(text, FINDINGS) == [
        "the pattern's sections are Problem, Context, Design, Traps, Evidence, Template, Review, in this order"
    ]


@pytest.mark.parametrize("name", ["ACME Travel", "Acme's contracts team", "the acme-travel team", "Acme-travel"])
def test_the_name_is_caught_in_any_case_and_form(name):
    text = pattern(Context=f"At {name} contracts arrive in many shapes, a few hundred a season, and more.")
    assert pattern_problems(text, FINDINGS) == [
        "Context: names a customer or a supplier; write it for the next customer"
    ]


def test_a_word_that_only_contains_the_name_is_not_caught():
    text = pattern(
        Context="Contracts reach their acme of volume in spring, a few hundred a season, and more.".replace(
            "acme ", "acmes "
        )
    )
    assert pattern_problems(text, FINDINGS) == []
