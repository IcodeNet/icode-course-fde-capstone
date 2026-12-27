"""Tests for step 2.1. They check scopes made here, then your own scope in scope-of-work.md: no network."""

from pathlib import Path

import pytest

from main import SECTIONS, confirmer, scope_problems, sections

HERE = Path(__file__).parent
BRIEF = (HERE / "discovery-brief.md").read_text(encoding="utf-8")
GOOD = """# Scope of work

## Goal
- Cut the hand typing of supplier contracts for the contracts team.

## In scope
- S1: Propose the release period of every contract for a person to check [N4].

## Out of scope
- O1: Writing to the booking system, which the nightly export does [N16].
- O2: Chasing suppliers for missing terms, which stays with the team.

## Assumptions
- A1: Contract text may go to a provider in the UK or the EU (confirmed by: data protection officer).
"""
JUNK = """# Scope of work

## Goal
- AI.

## In scope
- S1: x [N4]

## Out of scope
- O1: y
- O2: z

## Assumptions
- A1: w (confirmed by: sponsor)
"""


def scope(**changes: str) -> str:
    """GOOD with the body of each named section replaced: In_scope="..." changes "## In scope"."""
    text = GOOD
    for name, new in changes.items():
        section = name.replace("_", " ")
        start = text.index(f"## {section}\n") + len(f"## {section}\n")
        end = text.find("\n## ", start)
        text = text[:start] + new + ("\n" + text[end:] if end != -1 else "\n")
    return text


# confirmer


def test_the_confirmer_is_read_from_its_brackets():
    assert confirmer("- A1: The mailbox can be read (confirmed by:  IT lead )") == "IT lead"


def test_a_line_with_no_confirmer_has_none():
    assert confirmer("- A1: The mailbox can be read by a service account") is None


# scope_problems


def test_a_good_scope_has_no_problems():
    assert scope_problems(GOOD, BRIEF) == []


def test_a_junk_scope_fails():
    assert scope_problems(JUNK, BRIEF) == [
        "Goal, line 1: too short to stand on its own",
        "S1: too short to stand on its own",
        "O1: too short to stand on its own",
        "O2: too short to stand on its own",
        "A1: too short to stand on its own",
    ]


def test_every_missing_section_is_named_in_order():
    assert scope_problems("# Scope of work\n", BRIEF) == [f"{section}: missing" for section in SECTIONS]


def test_the_empty_starter_has_four_empty_sections():
    starter = "\n\n".join(f"## {section}" for section in SECTIONS)
    assert scope_problems(starter, BRIEF) == [f"{section}: empty" for section in SECTIONS]


@pytest.mark.parametrize(
    ("section", "line", "letter"),
    [
        ("In_scope", "- Propose the release period of every contract for a person [N4].", "S"),
        ("In_scope", "- O3: Propose the release period of every contract for a person [N4].", "S"),
        ("Assumptions", "- A1 Contract text may go to a provider (confirmed by: IT lead)", "A"),
    ],
)
def test_an_item_needs_its_sections_id(section, line, letter):
    name = section.replace("_", " ")
    assert scope_problems(scope(**{section: line}), BRIEF) == [f"{name}, line 1: start with an id such as {letter}1:"]


def test_an_id_used_twice_is_named_at_its_second_use():
    text = scope(
        In_scope=GOOD.split("## In scope\n")[1].split("\n")[0]
        + "\n- S1: Flag for a person every field a contract leaves out [N4]."
    )
    assert scope_problems(text, BRIEF) == ["S1: the id is used twice"]


def test_an_in_scope_item_traces_to_the_real_problem():
    # N7 and N16 are real notes, but the brief's real problem does not cite them.
    text = scope(In_scope="- S1: Propose the release period of every contract for a person [N7, N16].")
    assert scope_problems(text, BRIEF) == ["S1: traces to nothing in the real problem"]


def test_an_in_scope_item_with_no_citation_traces_to_nothing():
    text = scope(In_scope="- S1: Propose the release period of every contract for a person.")
    assert scope_problems(text, BRIEF) == ["S1: traces to nothing in the real problem"]


@pytest.mark.parametrize(
    "line",
    [
        "- A1: Contract text may go to a provider in the UK or the EU",
        "- A1: Contract text may go to a provider in the UK or the EU (confirmed by: finance)",
        "- A1: Contract text may go to a provider in the UK or the EU (confirmed by: )",
    ],
)
def test_an_assumption_names_a_role_that_confirms_it(line):
    assert scope_problems(scope(Assumptions=line), BRIEF) == ["A1: name the role that confirms it"]


def test_one_exclusion_is_not_enough():
    text = scope(Out_of_scope="- O1: Writing to the booking system, which the nightly export does [N16].")
    assert scope_problems(text, BRIEF) == ["Out of scope: name at least two exclusions"]


def test_the_same_item_in_and_out_of_scope_is_named():
    text = scope(
        Out_of_scope="- O1: propose the release period of every contract for a person to check.\n"
        "- O2: Chasing suppliers for missing terms, which stays with the team."
    )
    assert scope_problems(text, BRIEF) == ["S1 and O1: the same item is in and out of scope"]


def test_words_are_counted_without_the_id_citations_and_confirmer():
    text = scope(In_scope="- S1: Release period, every contract [N3, N4, N5, N6, N8].")
    assert scope_problems(text, BRIEF) == ["S1: too short to stand on its own"]


# Your scope: write scope-of-work.md for acme-travel, then these tests check it.


def yours() -> str:
    return (HERE / "scope-of-work.md").read_text(encoding="utf-8")


def test_your_scope_has_no_problems():
    assert scope_problems(yours(), BRIEF) == []


def test_your_scope_has_at_least_four_items_in_scope_and_three_assumptions():
    found = sections(yours())
    assert len(found.get("In scope", [])) >= 4, "In scope: name at least four items"
    assert len(found.get("Assumptions", [])) >= 3, "Assumptions: name at least three"


@pytest.mark.parametrize(
    ("section", "fact", "why"),
    [
        ("In scope", "release period", "cover the release period, where the costly mistakes are"),
        ("In scope", "flag", "flag the fields a contract does not state, rather than guess them"),
        ("In scope", "approve", "keep a person's approval before anything enters the catalogue"),
        ("Out of scope", "booking system", "keep writes to the booking system out of scope, as the IT lead asks"),
        ("Assumptions", "data processing agreement", "assume a data processing agreement for contract text"),
        ("Assumptions", "data protection officer", "have the data protection officer confirm it"),
    ],
)
def test_your_scope_names_what_the_brief_requires(section, fact, why):
    assert fact in " ".join(sections(yours()).get(section, [])).lower(), f"{section}: {why}"
