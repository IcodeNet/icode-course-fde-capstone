"""Tests for step 2.1. They check scopes made here, then your own scope in scope-of-work.md: no network."""

import re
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


def test_six_words_are_enough():
    assert scope_problems(scope(In_scope="- S1: Propose every release period for checking [N4]."), BRIEF) == []


def test_a_malformed_out_of_scope_line_is_named():
    text = scope(
        Out_of_scope="- O1: Writing to the booking system, which the nightly export does.\n"
        "- Pricing holidays, which the itinerary builder does."
    )
    assert scope_problems(text, BRIEF) == ["Out of scope, line 2: start with an id such as O1:"]


def test_a_second_item_in_and_out_of_scope_is_named():
    text = scope(
        In_scope="- S1: Propose the release period of every contract for a person to check [N4].\n"
        "- S2: Flag every field a contract does not state for a person [N4].",
        Out_of_scope="- O1: Writing to the booking system, which the nightly export does.\n"
        "- O2: Flag every field a contract does not state, for a person.",
    )
    assert scope_problems(text, BRIEF) == ["S2 and O2: the same item is in and out of scope"]


def test_an_item_reworded_a_little_is_still_the_same_item():
    text = scope(
        Out_of_scope="- O1: Propose the release period of each contract for a person to check.\n"
        "- O2: Chasing suppliers for missing terms, which stays with the team."
    )
    assert scope_problems(text, BRIEF) == ["S1 and O1: the same item is in and out of scope"]


def test_different_items_that_share_some_words_are_not_the_same():
    text = scope(
        Out_of_scope="- O1: Propose the price of every holiday for a customer to book.\n"
        "- O2: Chasing suppliers for missing terms, which stays with the team."
    )
    assert scope_problems(text, BRIEF) == []


def test_words_are_counted_without_the_id_citations_and_confirmer():
    text = scope(In_scope="- S1: Release period, every contract [N3, N4, N5, N6, N8].")
    assert scope_problems(text, BRIEF) == ["S1: too short to stand on its own"]


# Your scope: write scope-of-work.md for acme-travel, then these tests check it, line by line.

# A line that states a fact and then reverses it does not count: "nobody approves", "never flag", "anything other than
# the booking system", "a default value".
REVERSED = re.compile(r"\b(nobody|no one|default|anything other than)\b")


def states(line: str, fact: str) -> bool:
    """True when a line names the fact and does not reverse it."""
    text = line.lower()
    if fact not in text or REVERSED.search(text):
        return False
    return not re.search(rf"\b(never|not|no)\s+(\w+\s+)?{re.escape(fact)}", text)


def dpa_assumed(lines: list[str]) -> bool:
    """True when one assumption names the data processing agreement, says it is in place, and is confirmed by the data
    protection officer."""
    for line in lines:
        text = line.lower()
        if (
            "data processing agreement" in text
            and confirmer(line) == "data protection officer"
            and not re.search(r"\b(no|without|not needed|unnecessary)\b", text)
        ):
            return True
    return False


FACTS = [
    ("In scope", "release period", "cover the release period, where the costly mistakes are"),
    ("In scope", "flag", "flag the fields a contract does not state, rather than guess them"),
    ("In scope", "approve", "keep a person's approval before anything enters the catalogue"),
    ("Out of scope", "booking system", "keep writes to the booking system out of scope, as the IT lead asks"),
]
JUNK_SCOPE = """# Scope of work

## Goal
- Load every supplier contract into the catalogue straight away.

## In scope
- S1: Nobody needs to approve a proposed row before the catalogue [N3].
- S2: Never flag anything, and fill every gap with a default value [N4].
- S3: Load each release period into the catalogue with no checks [N4].
- S4: Read the six fields from every contract in the mailbox [N8].

## Out of scope
- O1: Anything other than the booking system is out of scope here.
- O2: Chasing suppliers for missing terms stays with the team.

## Assumptions
- A1: The DPO says no data processing agreement is needed here (confirmed by: sponsor).
- A2: A service account can read the contracts mailbox for us (confirmed by: IT lead).
- A3: The contracts team will not check the proposed rows at all (confirmed by: contracts lead).
"""


def yours() -> str:
    return (HERE / "scope-of-work.md").read_text(encoding="utf-8")


def test_your_scope_has_no_problems():
    assert scope_problems(yours(), BRIEF) == []


def test_your_scope_has_at_least_four_items_in_scope_and_three_assumptions():
    found = sections(yours())
    assert len(found.get("In scope", [])) >= 4, "In scope: name at least four items"
    assert len(found.get("Assumptions", [])) >= 3, "Assumptions: name at least three"


@pytest.mark.parametrize(("section", "fact", "why"), FACTS)
def test_your_scope_states_what_the_brief_requires(section, fact, why):
    assert any(states(line, fact) for line in sections(yours()).get(section, [])), f"{section}: {why}"


def test_your_scope_assumes_a_data_processing_agreement_confirmed_by_the_data_protection_officer():
    assert dpa_assumed(sections(yours()).get("Assumptions", [])), (
        "Assumptions: assume a data processing agreement for contract text, confirmed by the data protection officer"
    )


def test_a_scope_that_reverses_every_rule_passes_the_code_and_fails_these_checks():
    # The form is right, so scope_problems finds nothing: only the checks on the content catch it.
    assert scope_problems(JUNK_SCOPE, BRIEF) == []
    found = sections(JUNK_SCOPE)
    failed = [fact for section, fact, _ in FACTS if not any(states(line, fact) for line in found[section])]
    assert failed == ["flag", "approve", "booking system"]
    assert not dpa_assumed(found["Assumptions"])


@pytest.mark.parametrize(
    ("line", "fact", "stated"),
    [
        ("- S2: Flag for a person every field a contract does not state, and never guess one [N4].", "flag", True),
        ("- S2: Never flag a field [N4].", "flag", False),
        ("- S5: A person must approve every row [N3].", "approve", True),
        ("- S5: No one has to approve the rows [N3].", "approve", False),
        ("- O1: Writing to the booking system [N16].", "booking system", True),
        ("- O1: Not the booking system, but everything else [N16].", "booking system", False),
    ],
)
def test_a_fact_counts_only_when_it_is_not_reversed(line, fact, stated):
    assert states(line, fact) is stated
