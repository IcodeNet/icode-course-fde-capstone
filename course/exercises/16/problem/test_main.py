"""Tests for step 1.4. They check briefs made here, then your own brief in discovery-brief.md: no network."""

from pathlib import Path

import pytest

from main import SECTIONS, brief_problems, cited_ids, load_interviews, sections

NOTES = load_interviews()
GOOD = """# Discovery brief

## Stated problem
- Load the rates from the contracts [N1].

## Real problem
- Release periods are typed by hand and mistakes cost money [N4].

## Workflow
- 11.7 hours a week [workflow].

## Data
- 28% state no release period [sample].

## Constraints
- Contracts hold personal data [N17].

## Owner
contracts lead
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


def test_every_missing_section_is_named_in_order():
    assert brief_problems("# Discovery brief\n\n## Owner\ncontracts lead\n", NOTES) == [
        f"{section}: missing" for section in SECTIONS[:-1]
    ]


def test_the_empty_starter_has_six_empty_sections():
    starter = "\n\n".join(f"## {section}" for section in SECTIONS)
    assert brief_problems(starter, NOTES) == [f"{section}: empty" for section in SECTIONS]


def test_a_line_with_no_citation_is_named_with_its_number():
    assert brief_problems(brief(Workflow="- 11.7 hours a week [workflow].\n- Typed twice."), NOTES) == [
        "Workflow, line 2: cites no evidence"
    ]


def test_a_citation_that_is_not_evidence_is_named():
    assert brief_problems(brief(Data="- 28% state no release period [sample, N99, survey]."), NOTES) == [
        "Data, line 1: cites N99, which is not in the evidence",
        "Data, line 1: cites survey, which is not in the evidence",
    ]


def test_the_stated_problem_cites_its_evidence_too():
    assert brief_problems(brief(Stated_problem="- Load the rates."), NOTES) == [
        "Stated problem, line 1: cites no evidence"
    ]


def test_a_real_problem_resting_on_opinions_is_named():
    # N5 is the contracts lead's opinion, N1 the sponsor's: neither is an observed event.
    assert brief_problems(brief(Real_problem="- Release periods cost money [N5, N1]."), NOTES) == [
        "Real problem, line 1: cites no observed event"
    ]


def test_a_real_problem_resting_on_data_alone_is_named():
    assert brief_problems(brief(Real_problem="- Release periods are missing [sample]."), NOTES) == [
        "Real problem, line 1: cites no observed event"
    ]


def test_every_real_problem_line_cites_an_observed_event():
    text = brief(Real_problem="- Release periods are typed by hand [N4].\n- Cancellation terms cost money [N5].")
    assert brief_problems(text, NOTES) == ["Real problem, line 2: cites no observed event"]


def test_the_workflow_cites_the_workflow_map():
    assert brief_problems(brief(Workflow="- 11.7 hours a week [N15]."), NOTES) == ["Workflow: cites no workflow map"]


def test_the_data_cites_the_sample():
    assert brief_problems(brief(Data="- Contracts arrive as PDFs [N14]."), NOTES) == ["Data: cites no sample"]


def test_a_real_problem_that_repeats_the_request_is_named():
    text = brief(Real_problem="- load the  rates from the contracts [N4].")
    assert brief_problems(text, NOTES) == ["Real problem: the same as the stated problem"]


def test_the_owner_may_be_a_bullet():
    assert brief_problems(brief(Owner="- contracts lead"), NOTES) == []


@pytest.mark.parametrize("owner", ["the contracts lead", "contracts lead\nIT lead", "Contracts Lead", "finance"])
def test_the_owner_is_one_role_from_the_stakeholder_map(owner):
    assert brief_problems(brief(Owner=owner), NOTES) == ["Owner: name one role from the stakeholder map"]


def test_problems_follow_the_sections_then_the_lines():
    text = brief(Real_problem="- Costly [N5].\n- Slow.", Stated_problem="- Rates.", Owner="nobody")
    assert brief_problems(text, NOTES) == [
        "Stated problem, line 1: cites no evidence",
        "Real problem, line 1: cites no observed event",
        "Real problem, line 2: cites no evidence",
        "Real problem, line 2: cites no observed event",
        "Owner: name one role from the stakeholder map",
    ]


# Your brief: write discovery-brief.md for acme-travel, then this test checks it.


def test_your_brief_has_no_problems():
    yours = (Path(__file__).parent / "discovery-brief.md").read_text(encoding="utf-8")
    assert brief_problems(yours, NOTES) == []


def yours() -> dict[str, list[str]]:
    return sections((Path(__file__).parent / "discovery-brief.md").read_text(encoding="utf-8"))


def test_your_brief_names_the_real_problem_in_more_than_one_line_of_evidence():
    real = yours().get("Real problem", [])
    events = {note.id for interview in NOTES for note in interview.notes if note.kind == "event"}
    cited = {name for line in real for name in cited_ids(line)}
    assert len(cited & events) >= 2, "cite at least two observed events in the real problem"


def test_your_brief_gives_the_baseline_and_the_clean_share():
    found = yours()
    assert "11.7" in " ".join(found.get("Workflow", [])), "give step 1.2's baseline of 11.7 hours a week in Workflow"
    assert "38%" in " ".join(found.get("Data", [])), "give step 1.3's share of contracts with no trap, 38%, in Data"
