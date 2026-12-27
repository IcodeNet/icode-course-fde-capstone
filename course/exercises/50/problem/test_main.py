"""Tests for step 5.1. They check scripts made here, then your own script in demo-script.md: no network."""

from pathlib import Path

import pytest

from main import SECTIONS, load_week, script_problems, sections, timings

HERE = Path(__file__).parent
WEEK = load_week()
GOOD = """# Demo script

## Outcome
Time: 3 min
- The agreed pass mark is 90%, and build v0.4 passes 10 of 10, accepted by the contracts lead.

## Live case
Time: 7 min
- acme-ct-114, read live while everyone watches (chosen by: contracts lead).

## Failure on purpose
Time: 4 min
- acme-ct-117 states no release period at all.
- The build leaves the release period empty and flags it for review.

## Adoption
Time: 4 min
- We report intended users, who tried it, who came back, and who relied on it.

## Decision
Time: 2 min
- Will the sponsor roll it out to the whole contracts team?
"""


def script(**changes: str) -> str:
    """GOOD with the body of each named section replaced: Live_case="..." changes "## Live case"."""
    text = GOOD
    for name, new in changes.items():
        section = name.replace("_", " ")
        start = text.index(f"## {section}\n") + len(f"## {section}\n")
        end = text.find("\n## ", start)
        text = text[:start] + new + ("\n" + text[end:] if end != -1 else "\n")
    return text


# timings


def test_each_sections_minutes_are_read():
    assert timings(sections(GOOD)) == {
        "Outcome": 3,
        "Live case": 7,
        "Failure on purpose": 4,
        "Adoption": 4,
        "Decision": 2,
    }


def test_a_section_without_a_time_line_has_none():
    found = sections(script(Decision="- Will the sponsor roll it out? It takes about 2 min."))
    assert timings(found)["Decision"] is None


def test_the_first_time_line_counts_and_it_must_match_exactly():
    found = sections(script(Outcome="Time: three min\nTime: 5 min\nTime: 6 min\n- words words words words words words"))
    assert timings(found)["Outcome"] == 5


def test_a_missing_section_has_no_time():
    assert timings({})["Adoption"] is None
    assert list(timings({})) == list(SECTIONS)


# script_problems


def test_a_good_script_has_no_problems():
    assert script_problems(GOOD, WEEK) == []


@pytest.mark.parametrize(
    "text",
    [
        GOOD.replace("## Outcome", "## Architecture"),
        GOOD.replace("## Decision", "## Features\n- twelve of them\n\n## Decision"),
        GOOD.replace("## Outcome", "## Swap").replace("## Live case", "## Outcome").replace("## Swap", "## Live case"),
        "",
    ],
)
def test_the_sections_must_be_exactly_these_in_order(text):
    assert script_problems(text, WEEK) == [
        "the script's sections are Outcome, Live case, Failure on purpose, Adoption, Decision, in this order"
    ]


def test_every_section_needs_a_time_and_enough_words():
    text = script(Adoption="- intended tried came back relied on it", Decision="Time: 2 min\n- Sponsor: go?")
    assert script_problems(text, WEEK) == [
        "Adoption: no time line, such as Time: 3 min",
        "Decision: says too little to check",
    ]


def test_six_words_are_enough_for_a_section():
    text = script(Decision="Time: 2 min\n- Sponsor, will you roll it out?")
    assert script_problems(text, WEEK) == []


def test_the_bullet_is_not_a_word():
    text = script(Decision="Time: 2 min\n- Sponsor, will you roll out?")
    assert script_problems(text, WEEK) == ["Decision: says too little to check"]
    text = script(Decision="Time: 2 min\nSponsor, roll - it out - now?")
    assert script_problems(text, WEEK) == []


def test_the_time_line_does_not_count_as_words():
    text = script(Decision="Time: 2 min\n- Sponsor, roll out?")
    assert "Decision: says too little to check" in script_problems(text, WEEK)


def test_a_demo_longer_than_the_slot_is_named():
    text = GOOD.replace("Time: 7 min", "Time: 8 min")
    assert script_problems(text, WEEK) == ["the demo runs 21 minutes; the sponsor has 20"]


def test_a_demo_of_exactly_the_slot_passes():
    assert sum(t or 0 for t in timings(sections(GOOD)).values()) == 20
    assert script_problems(GOOD, WEEK) == []


def test_the_outcome_gives_every_fact_of_the_gate():
    text = script(Outcome="Time: 3 min\n- It is very accurate and everyone likes it a lot.")
    assert script_problems(text, WEEK) == [
        "Outcome: does not give the gate score, 10 of 10",
        "Outcome: does not give the pass mark, 90%",
        "Outcome: does not give the build, v0.4",
        "Outcome: does not give who accepted it, the contracts lead",
    ]


def test_another_score_in_the_outcome_is_named():
    text = GOOD.replace("passes 10 of 10,", "passes 10 of 10 (9 of 10 last week),")
    assert script_problems(text, WEEK) == ["Outcome: 9 of 10 is not the gate score"]


@pytest.mark.parametrize(
    ("live", "problem"),
    [
        (
            "- acme-gs-03, from the golden set (chosen by: contracts lead).",
            "acme-gs-03 is in the golden set, which the gate has scored already",
        ),
        (
            "- acme-ct-999, an old contract (chosen by: contracts lead).",
            "acme-ct-999 is not one of this week's contracts",
        ),
        (
            "- acme-ct-114 and acme-ct-113, two cases (chosen by: contracts lead).",
            "names 2 contracts; name the one the customer chose",
        ),
        (
            "- A contract that the team picks on the day (chosen by: contracts lead).",
            "names 0 contracts; name the one the customer chose",
        ),
    ],
)
def test_the_live_case_is_one_of_this_weeks_contracts_not_the_golden_set(live, problem):
    assert script_problems(script(Live_case=f"Time: 7 min\n{live}"), WEEK) == [f"Live case: {problem}"]


def test_the_same_live_case_named_twice_is_one_contract():
    text = script(Live_case="Time: 7 min\n- acme-ct-114 again: acme-ct-114 read live (chosen by: contracts lead).")
    assert script_problems(text, WEEK) == []


@pytest.mark.parametrize(
    ("chosen", "problem"),
    [
        ("", "Live case: does not say who chose it"),
        (
            "(chosen by: forward deployed engineer)",
            "Live case: chosen by forward deployed engineer, not by acme-travel",
        ),
        ("(chosen by:  us )", "Live case: chosen by us, not by acme-travel"),
    ],
)
def test_the_customer_chooses_the_live_case(chosen, problem):
    text = script(Live_case=f"Time: 7 min\n- acme-ct-114, read live while everyone watches {chosen}.")
    assert script_problems(text, WEEK) == [problem]


@pytest.mark.parametrize("role", ["sponsor", "contracts assistant", "IT lead", " contracts lead "])
def test_any_role_at_acme_travel_may_choose(role):
    text = script(Live_case=f"Time: 7 min\n- acme-ct-114, read live while everyone watches (chosen by: {role}).")
    assert script_problems(text, WEEK) == []


@pytest.mark.parametrize(
    ("failure", "problem"),
    [
        (
            "- acme-ct-113 is read and the build flags it for review.",
            "acme-ct-113 is read cleanly; show one the build cannot read",
        ),
        (
            "- acme-gs-07 has its release period flagged by the build.",
            "acme-gs-07 is not one of this week's contracts",
        ),
        ("- Nothing fails today, the build reads every contract.", "names 0 contracts; show one"),
        ("- acme-ct-117 and acme-ct-119 both flag their release period.", "names 2 contracts; show one"),
    ],
)
def test_the_failure_is_one_contract_the_build_cannot_read(failure, problem):
    problems = script_problems(script(Failure_on_purpose=f"Time: 4 min\n{failure}"), WEEK)
    assert problems == [f"Failure on purpose: {problem}"]


@pytest.mark.parametrize(
    "line",
    [
        "- acme-ct-117: the release period is not flagged by the build.",
        "- acme-ct-117: the build never flags the release period.",
        "- acme-ct-117: the build flags the rate and shows it to the team.",
        "- acme-ct-117: the release period is shown to the team for review.",
    ],
)
def test_the_failure_says_the_flagged_field_is_flagged(line):
    problems = script_problems(script(Failure_on_purpose=f"Time: 4 min\n{line}"), WEEK)
    assert problems == ["Failure on purpose: does not say that the release period is flagged"]


def test_both_season_dates_flagged_are_said_once():
    good = "- acme-ct-119: the build flags its season dates for a person to check."
    assert script_problems(script(Failure_on_purpose=f"Time: 4 min\n{good}"), WEEK) == []
    bad = "- acme-ct-119: the build sends its dates to a person to check."
    assert script_problems(script(Failure_on_purpose=f"Time: 4 min\n{bad}"), WEEK) == [
        "Failure on purpose: does not say that the season is flagged"
    ]


def test_a_contract_for_a_person_says_so():
    good = "- acme-ct-121: the reply is cut off, so a person reads the whole contract."
    assert script_problems(script(Failure_on_purpose=f"Time: 4 min\n{good}"), WEEK) == []
    for bad in (
        "- acme-ct-121: the reply is cut off and the build flags it.",
        "- acme-ct-121: the reply is cut off and no person reads it.",
    ):
        assert script_problems(script(Failure_on_purpose=f"Time: 4 min\n{bad}"), WEEK) == [
            "Failure on purpose: does not say that acme-ct-121 goes to a person"
        ]


def test_the_adoption_names_every_stage_of_the_funnel():
    text = script(Adoption="Time: 4 min\n- We count the logins of everyone each week and report them.")
    assert script_problems(text, WEEK) == [
        "Adoption: does not name the stage 'intended'",
        "Adoption: does not name the stage 'tried'",
        "Adoption: does not name the stage 'came back'",
        "Adoption: does not name the stage 'relied on it'",
    ]


@pytest.mark.parametrize(
    ("decision", "problems"),
    [
        ("- Roll it out to the whole contracts team, sponsor.", ["Decision: asks 0 questions; ask for one decision"]),
        (
            "- Sponsor: roll it out? And to the hotels team? And add flights?",
            ["Decision: asks 3 questions; ask for one decision"],
        ),
        ("- Will you roll it out to the whole contracts team?", ["Decision: does not say who decides: the sponsor"]),
    ],
)
def test_the_decision_is_one_question_for_the_sponsor(decision, problems):
    assert script_problems(script(Decision=f"Time: 2 min\n{decision}"), WEEK) == problems


def test_a_feature_tour_fails_on_every_section():
    tour = """# Demo

## Outcome
- Architecture diagram, twelve features, and a perfect example.

## Live case
- A rehearsed example, perfect every time.

## Failure on purpose
- None.

## Adoption
- Launched on schedule.

## Decision
- Questions?
"""
    problems = script_problems(tour, WEEK)
    assert len(problems) >= 15
    assert {p.split(":")[0] for p in problems} == set(SECTIONS)


# Your own demo script


def own() -> str:
    return (HERE / "demo-script.md").read_text(encoding="utf-8")


def test_your_script_has_no_problems():
    assert script_problems(own(), WEEK) == []


def test_your_script_uses_the_whole_structure():
    assert list(sections(own())) == list(SECTIONS)
    assert all(timings(sections(own())).values())


def test_a_golden_set_case_outside_the_extract_is_still_the_golden_set():
    text = script(Live_case="Time: 7 min\n- acme-gs-12, read live while everyone watches (chosen by: contracts lead).")
    assert script_problems(text, WEEK) == [
        "Live case: acme-gs-12 is in the golden set, which the gate has scored already"
    ]


def test_the_live_case_is_not_the_failure():
    live = "Time: 7 min\n- acme-ct-117, read live while everyone watches (chosen by: contracts lead)."
    assert script_problems(script(Live_case=live), WEEK) == [
        "Live case: acme-ct-117 is the failure on purpose; show two contracts"
    ]


@pytest.mark.parametrize("contract", ["acme-ct-119", "acme-ct-121"])
def test_the_live_case_is_one_the_build_reads_cleanly(contract):
    live = f"Time: 7 min\n- {contract}, read live while everyone watches (chosen by: contracts lead)."
    assert script_problems(script(Live_case=live), WEEK) == [
        f"Live case: {contract} is not read cleanly; the live case shows the build working"
    ]


def test_another_percentage_in_the_outcome_is_named():
    text = GOOD.replace(
        "accepted by the contracts lead.",
        "accepted by the contracts lead, with 99% accuracy and 97 percent of fields right.",
    )
    assert script_problems(text, WEEK) == ["Outcome: 99% is not the pass mark", "Outcome: 97% is not the pass mark"]


def test_the_pass_mark_written_as_per_cent_is_the_pass_mark():
    text = GOOD.replace("is 90%,", "is 90%, and 90 per cent it stays,")
    assert script_problems(text, WEEK) == []


@pytest.mark.parametrize(
    ("old", "new", "what"),
    [
        ("v0.4", "v0.41", "the build, v0.4"),
        ("90%", "190%", "the pass mark, 90%"),
        ("10 of 10", "110 of 100", "the gate score, 10 of 10"),
    ],
)
def test_a_fact_inside_a_longer_one_does_not_count(old, new, what):
    problems = script_problems(GOOD.replace(old, new), WEEK)
    assert f"Outcome: does not give {what}" in problems


def test_every_flagged_field_is_said():
    contracts = tuple(
        c.model_copy(update={"flagged": ("release_days", "currency")}) if c.id == "acme-ct-117" else c
        for c in WEEK.contracts
    )
    week = WEEK.model_copy(update={"contracts": contracts})
    assert script_problems(GOOD, week) == ["Failure on purpose: does not say that the currency is flagged"]


def test_the_stages_may_be_written_with_capitals():
    text = script(Adoption="Time: 4 min\n- Intended users, those who Tried it, who Came Back, and who Relied On It.")
    assert script_problems(text, WEEK) == []


def test_a_section_heading_given_twice_is_named():
    text = GOOD + "\n## Outcome\nTime: 5 min\n- And here the architecture, in great detail.\n"
    assert script_problems(text, WEEK) == [
        "the script's sections are Outcome, Live case, Failure on purpose, Adoption, Decision, in this order"
    ]


@pytest.mark.parametrize(
    ("old", "new", "what"),
    [("v0.4", "v0.4.1", "the build, v0.4"), ("10 of 10", "10 of 10.5", "the gate score, 10 of 10")],
)
def test_a_fact_followed_by_more_decimals_does_not_count(old, new, what):
    assert f"Outcome: does not give {what}" in script_problems(GOOD.replace(old, new), WEEK)


def test_a_word_that_only_ends_in_flag_does_not_count():
    failure = "Time: 4 min\n- acme-ct-117: the build leaves the release period unflagged for review."
    assert script_problems(script(Failure_on_purpose=failure), WEEK) == [
        "Failure on purpose: does not say that the release period is flagged"
    ]


def test_the_sponsor_is_a_word_of_its_own():
    text = script(Decision="Time: 2 min\n- Will the sponsorship committee roll it out to everyone?")
    assert script_problems(text, WEEK) == ["Decision: does not say who decides: the sponsor"]


@pytest.mark.parametrize("word", ["unflagged", "flagless", "flagship"])
def test_only_the_whole_forms_of_flag_count(word):
    failure = f"Time: 4 min\n- acme-ct-117: the build leaves the release period {word} for review."
    assert script_problems(script(Failure_on_purpose=failure), WEEK) == [
        "Failure on purpose: does not say that the release period is flagged"
    ]


@pytest.mark.parametrize("word", ["flag", "flags", "flagged"])
def test_the_whole_forms_of_flag_count(word):
    failure = f"Time: 4 min\n- acme-ct-117: the build will {word} the release period for review today."
    assert script_problems(script(Failure_on_purpose=failure), WEEK) == []
