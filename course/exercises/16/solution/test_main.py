"""Tests for step 1.4. They check briefs made here, then your own brief in discovery-brief.md: no network."""

from pathlib import Path

import pytest

from main import SECTIONS, brief_problems, cited_ids, load_interviews, sections

NOTES = load_interviews()
GOOD = """# Discovery brief

## Stated problem
- An AI that loads the rates from the supplier contracts [N1].

## Real problem
- Release periods are typed by hand, and the mistakes cost money [N4].

## Workflow
- The work takes about 11.7 hours of people's time a week [workflow].

## Data
- About 28% of the sampled contracts state no release period [sample].

## Constraints
- The three inspected contracts each name the supplier's contact, which is personal data [N17].

## Owner
contracts lead
"""
LONG = "- The release period is typed again into the tracker"
JUNK = """# Discovery brief

## Stated problem
- x [N1]

## Real problem
- y [N3, N4]

## Workflow
- 11.7 z [workflow]

## Data
- 38% z [sample]

## Constraints
- z [N2]

## Owner
sponsor
"""


def brief(**changes: str) -> str:
    """GOOD with the body of each named section replaced: Real_problem="..." changes "## Real problem"."""
    text = GOOD
    for name, body in changes.items():
        section = name.replace("_", " ")
        start = text.index(f"## {section}\n") + len(f"## {section}\n")
        end = text.find("\n## ", start)
        text = text[:start] + body + ("\n" + text[end:] if end != -1 else "\n")
    return text


# cited_ids


def test_one_citation():
    assert cited_ids("Typed twice [N7].") == ["N7"]


def test_several_citations_in_order_each_once():
    assert cited_ids("Typed twice [N7, N12] and slow [N8,N7] [ workflow ]") == ["N7", "N12", "N8", "workflow"]


def test_a_line_with_no_brackets_cites_nothing():
    assert cited_ids("Typed twice.") == []


def test_empty_brackets_cite_nothing():
    assert cited_ids("Typed twice [ , ].") == []


# brief_problems


def test_a_good_brief_has_no_problems():
    assert brief_problems(GOOD, NOTES) == []


def test_a_junk_brief_fails():
    assert brief_problems(JUNK, NOTES) == [
        "Stated problem, line 1: too short to stand on its own",
        "Real problem, line 1: too short to stand on its own",
        "Workflow, line 1: too short to stand on its own",
        "Data, line 1: too short to stand on its own",
        "Constraints, line 1: too short to stand on its own",
        "Owner: sponsor does not own the business result",
    ]


def test_every_missing_section_is_named_in_order():
    assert brief_problems("# Discovery brief\n\n## Owner\ncontracts lead\n", NOTES) == [
        f"{section}: missing" for section in SECTIONS[:-1]
    ]


def test_the_empty_starter_has_six_empty_sections():
    starter = "\n\n".join(f"## {section}" for section in SECTIONS)
    assert brief_problems(starter, NOTES) == [f"{section}: empty" for section in SECTIONS]


def test_a_line_with_no_citation_is_named_with_its_number():
    text = brief(Workflow="- The work takes about 11.7 hours a week [workflow].\n" + LONG + ".")
    assert brief_problems(text, NOTES) == ["Workflow, line 2: cites no evidence"]


def test_a_citation_that_is_not_evidence_is_named():
    text = brief(Data="- About 28% of the sampled contracts state no release period [sample, N99, survey].")
    assert brief_problems(text, NOTES) == [
        "Data, line 1: cites N99, which is not in the evidence",
        "Data, line 1: cites survey, which is not in the evidence",
    ]


def test_the_stated_problem_cites_its_evidence_too():
    assert brief_problems(brief(Stated_problem="- An AI that loads the rates from the contracts."), NOTES) == [
        "Stated problem, line 1: cites no evidence"
    ]


@pytest.mark.parametrize(
    ("line", "short"),
    [
        ("- Release periods cost money [N4].", True),
        ("- Five words is not enough [N4].", True),
        ("- Six words before the citation count [N4].", False),
        ("Six words without a bullet count too [N4].", False),
        ("- Release periods are typed by hand [N4] and cost money.", False),
    ],
)
def test_a_line_needs_six_words_before_its_citation(line, short):
    problems = brief_problems(brief(Real_problem=line), NOTES)
    assert ("Real problem, line 1: too short to stand on its own" in problems) is short


def test_a_real_problem_resting_on_opinions_is_named():
    # N5 is the contracts lead's opinion: not an observed event.
    text = brief(Real_problem="- Release periods are where the money is lost [N5].")
    assert brief_problems(text, NOTES) == ["Real problem, line 1: cites no observed event"]


def test_a_real_problem_resting_on_data_alone_is_named():
    text = brief(Real_problem="- Many contracts state no release period at all [sample].")
    assert brief_problems(text, NOTES) == ["Real problem, line 1: cites no observed event"]


def test_every_real_problem_line_cites_an_observed_event():
    text = brief(Real_problem="- Release periods are typed by hand and cost money [N4].\n" + LONG + " [N5].")
    assert brief_problems(text, NOTES) == ["Real problem, line 2: cites no observed event"]


def test_a_real_problem_that_repeats_the_request_is_named():
    text = brief(
        Stated_problem="- Release periods are typed by hand, with mistakes [N1].",
        Real_problem="- release periods are  typed by hand, with mistakes [N4].",
    )
    assert brief_problems(text, NOTES) == ["Real problem: the same as the stated problem"]


def test_a_bullet_and_a_plain_line_with_the_same_words_are_the_same():
    text = brief(
        Stated_problem="Release periods are typed by hand, with mistakes [N1].",
        Real_problem="- Release periods are typed by hand, with mistakes [N4].",
    )
    assert brief_problems(text, NOTES) == ["Real problem: the same as the stated problem"]


def test_a_real_problem_that_cites_only_the_stated_problems_notes_is_named():
    text = brief(
        Stated_problem="- An AI that loads the rates from the supplier contracts [N1, N4].",
        Real_problem="- Release periods are typed by hand, and the mistakes cost money [N4].",
    )
    assert brief_problems(text, NOTES) == ["Real problem: cites only what the stated problem cites"]


def test_the_workflow_cites_the_workflow_map():
    text = brief(Workflow="- The work takes about 11.7 hours of time a week [N15].")
    assert brief_problems(text, NOTES) == ["Workflow: cites no workflow map"]


def test_the_data_cites_the_sample():
    text = brief(Data="- Contracts arrive as PDF attachments in the mailbox [N14].")
    assert brief_problems(text, NOTES) == ["Data: cites no sample"]


def test_the_owner_may_be_a_bullet():
    assert brief_problems(brief(Owner="- contracts lead"), NOTES) == []


@pytest.mark.parametrize("owner", ["the contracts lead", "contracts lead\nIT lead", "Contracts Lead", "finance"])
def test_the_owner_is_one_role_from_the_stakeholder_map(owner):
    assert brief_problems(brief(Owner=owner), NOTES) == ["Owner: name one role from the stakeholder map"]


@pytest.mark.parametrize("owner", ["sponsor", "IT lead", "- sponsor"])
def test_the_owner_owns_the_business_result(owner):
    role = owner.removeprefix("- ")
    assert brief_problems(brief(Owner=owner), NOTES) == [f"Owner: {role} does not own the business result"]


def test_problems_follow_the_sections_then_the_lines():
    text = brief(Real_problem="- Costly [N5].\n- Slow.", Stated_problem="- Rates.", Owner="nobody")
    assert brief_problems(text, NOTES) == [
        "Stated problem, line 1: cites no evidence",
        "Stated problem, line 1: too short to stand on its own",
        "Real problem, line 1: too short to stand on its own",
        "Real problem, line 1: cites no observed event",
        "Real problem, line 2: cites no evidence",
        "Real problem, line 2: too short to stand on its own",
        "Real problem, line 2: cites no observed event",
        "Owner: name one role from the stakeholder map",
    ]


# Your brief: write discovery-brief.md for acme-travel, then these tests check it.


def yours() -> dict[str, list[str]]:
    return sections((Path(__file__).parent / "discovery-brief.md").read_text(encoding="utf-8"))


def test_your_brief_has_no_problems():
    text = (Path(__file__).parent / "discovery-brief.md").read_text(encoding="utf-8")
    assert brief_problems(text, NOTES) == []


def test_your_brief_names_the_real_problem_in_more_than_one_line_of_evidence():
    real = yours().get("Real problem", [])
    events = {note.id for interview in NOTES for note in interview.notes if note.kind == "event"}
    cited = {name for line in real for name in cited_ids(line)}
    assert len(cited & events) >= 2, "cite at least two observed events in the real problem"


@pytest.mark.parametrize(
    ("section", "fact", "why"),
    [
        ("Real problem", "release period", "name the release period, where the costly mistakes are"),
        ("Workflow", "11.7", "give step 1.2's baseline of 11.7 hours a week"),
        ("Workflow", "twice", "say that the release period is typed twice"),
        ("Data", "pdf", "say that contracts arrive as PDF attachments"),
        ("Data", "28%", "give step 1.3's share of contracts with no release period, 28%"),
        ("Data", "38%", "give step 1.3's share of contracts with no trap, 38%"),
        ("Constraints", "personal data", "name the personal data in the contracts"),
    ],
)
def test_your_brief_names_the_facts_week_one_found(section, fact, why):
    assert fact in " ".join(yours().get(section, [])).lower(), f"{section}: {why}"
