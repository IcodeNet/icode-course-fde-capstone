"""Tests for step 8.1. They check briefs made here, then your own brief in discovery-brief.md: no network."""

from pathlib import Path

import pytest

from main import SECTIONS, Profile, brief_problems, load_profile, read_notes, sections, trap_shares

HERE = Path(__file__).parent
NOTES = read_notes((HERE / "interviews.md").read_text(encoding="utf-8"))
SHARES = {"age bands": 55, "child free": 23}
GOOD = """# Discovery brief

## Stated problem
- An AI that reads the contracts [E8].

## Real problem
- A child price went in as the adult price [E2, E10].

## Workflow
- Half an hour a contract [E11].

## Data
- 55% price by age band and 23% let a child go free [profile].

## Constraints
- Contracts carry skippers' mobile numbers [E12].

## Owner
contracts lead
"""


def brief(**changes: str) -> str:
    text = GOOD
    for name, new in changes.items():
        section = name.replace("_", " ")
        start = text.index(f"## {section}\n") + len(f"## {section}\n")
        end = text.find("\n## ", start)
        text = text[:start] + new + ("\n" + text[end:] if end != -1 else "\n")
    return text


# trap_shares


def test_the_profiles_shares():
    assert trap_shares(load_profile()) == {
        "age bands": 55,
        "cancellation in a sentence": 25,
        "child free": 23,
        "no cut-off": 18,
        "no currency": 10,
    }


@pytest.mark.parametrize(
    ("count", "total", "share"), [(9, 40, 23), (7, 40, 18), (1, 3, 33), (2, 3, 67), (1, 8, 13), (0, 5, 0)]
)
def test_a_share_is_a_whole_percentage_rounded_half_up(count, total, share):
    assert trap_shares(Profile(customer="acme-x", contracts=total, traps={"t": count})) == {"t": share}


def test_the_shares_keep_the_profiles_order():
    profile = Profile(customer="acme-x", contracts=10, traps={"z": 1, "a": 2})
    assert list(trap_shares(profile)) == ["z", "a"]


# brief_problems


def test_a_good_brief_has_no_problems():
    assert brief_problems(GOOD, NOTES, SHARES) == []


@pytest.mark.parametrize(
    "text",
    [
        GOOD.replace("## Data", "## Numbers"),
        GOOD + "\n## Owner\nsponsor\n",
        GOOD.replace("## Workflow", "## Swap").replace("## Data", "## Workflow").replace("## Swap", "## Data"),
        "",
    ],
)
def test_the_sections_are_the_kits_in_order_each_once(text):
    assert brief_problems(text, NOTES, SHARES) == [
        "the brief's sections are Stated problem, Real problem, Workflow, Data, Constraints, Owner, in this order"
    ]


def test_an_empty_section_is_named():
    assert brief_problems(brief(Constraints=""), NOTES, SHARES) == ["Constraints: empty"]


def test_a_citation_that_is_not_a_note_is_named_once():
    text = brief(Workflow="- Half an hour [E11, E99].\n- Again [E99, sample].")
    assert brief_problems(text, NOTES, SHARES) == ["E99: not a note", "sample: not a note"]


def test_the_stated_problem_cites_a_note():
    assert brief_problems(brief(Stated_problem="- An AI that reads contracts [profile]."), NOTES, SHARES) == [
        "Stated problem: cites no note"
    ]


def test_each_real_problem_line_rests_on_an_event():
    text = brief(
        Real_problem="- Children's prices lose money [E10].\n- A child price went in as adult [E2].\n- Nothing cited."
    )
    assert brief_problems(text, NOTES, SHARES) == [
        "Real problem, line 1: cites no event",
        "Real problem, line 3: cites no event",
    ]


def test_the_data_gives_every_share_as_a_whole_number():
    text = brief(Data="- 155% price by age band and 23.5% let a child go free [profile].")
    assert brief_problems(text, NOTES, SHARES) == [
        "Data: does not give the share for age bands, 55%",
        "Data: does not give the share for child free, 23%",
    ]
    assert brief_problems(brief(Data="- Most price by age band [profile]."), NOTES, SHARES) == [
        "Data: does not give the share for age bands, 55%",
        "Data: does not give the share for child free, 23%",
    ]


def test_a_minus_sign_is_part_of_the_number_but_a_bullet_is_not():
    text = brief(Data="- In a sample of 40: -55% price by age band, 23% let a child go free [profile].")
    assert brief_problems(text, NOTES, SHARES) == ["Data: does not give the share for age bands, 55%"]
    assert (
        brief_problems(brief(Data="- 55% price by age band, and 23% let a child go free [profile]."), NOTES, SHARES)
        == []
    )


@pytest.mark.parametrize(
    ("owner", "problems"),
    [
        ("", ["Owner: empty", "Owner: name one role"]),
        ("contracts lead\nsponsor", ["Owner: name one role"]),
        ("forward deployed engineer", ["Owner: the forward deployed engineer leaves; name a role at acme-excursions"]),
        ("the skipper", ["Owner: the skipper is not a role at acme-excursions"]),
        ("- contracts lead", []),
        (
            "- forward deployed engineer",
            ["Owner: the forward deployed engineer leaves; name a role at acme-excursions"],
        ),
        ("- the skipper", ["Owner: the skipper is not a role at acme-excursions"]),
    ],
)
def test_one_owner_at_acme_excursions(owner, problems):
    assert brief_problems(brief(Owner=owner), NOTES, SHARES) == problems


def test_the_notes_are_read_with_their_kinds():
    assert NOTES["E2"] == "event" and NOTES["E10"] == "opinion" and len(NOTES) == 12


# Your own brief


def own() -> str:
    return (HERE / "discovery-brief.md").read_text(encoding="utf-8")


def test_your_brief_has_no_problems():
    assert brief_problems(own(), NOTES, trap_shares(load_profile())) == []


def test_your_brief_uses_the_kits_structure():
    assert list(sections(own())) == list(SECTIONS)
