"""Tests for step 6.3. They read the given records, runbook and shadow week, and changed copies of them."""

from pathlib import Path

import pytest

from main import Event, accept_handover, load_week, record_problems, runbook_owners, shadow_problems

HERE = Path(__file__).parent
WEEK = load_week()
OWNERS = runbook_owners((HERE / "runbook.md").read_text(encoding="utf-8"))
RECORDS = sorted((HERE / "decisions").glob("*.md"))
GOOD = """# A person approves every row

Status: accepted

## Chosen

Every proposed row waits for a person to approve it.

## Why

A wrong release period costs real money with real guests.

## Given up

The team still spends a few minutes on each contract.
"""


def event(day=1, alert="gate-blocked", handled_by="service owner", **changes: object) -> Event:
    fields = {"engineer_stepped_in": False, "runbook_followed": True, "entry_fixed": False, **changes}
    return Event(day=day, alert=alert, handled_by=handled_by, **fields)  # type: ignore[arg-type]


def week(*events: Event, days=(1, 2, 3, 4, 5)):
    return WEEK.model_copy(update={"days": days, "events": events})


def every_owner(days=(1, 2, 3, 4, 5)) -> tuple[Event, ...]:
    """Each owner answering one alert alone on the week's days, the last of them a hands-off day."""
    return (
        event(days[0], "gate-blocked", "service owner"),
        event(days[1], "load-refused", "contracts lead"),
        event(days[2], "model-unreachable", "IT lead"),
        event(days[-1], "model-refused", "service owner"),
    )


EVERY_OWNER = every_owner()


# record_problems


def test_the_given_records_have_no_problems():
    assert len(RECORDS) == 4
    assert [p for path in RECORDS for p in record_problems(path.name, path.read_text(encoding="utf-8"))] == []


def test_a_good_record_has_no_problems():
    assert record_problems("0009.md", GOOD) == []


def test_a_status_line_with_spaces_around_it_counts():
    assert record_problems("0009.md", GOOD.replace("Status: accepted", "  Status: accepted  ")) == []


def test_blank_lines_with_spaces_before_the_title_are_skipped():
    assert record_problems("0009.md", "   \n\t\n" + GOOD) == []


def test_a_section_given_twice_is_named():
    text = GOOD.replace("## Given up", "## Why\n\nIt was cheaper for the engagement in the end.\n\n## Given up")
    assert record_problems("0009.md", text) == ["0009.md: section 'Why' appears twice"]
    spaced = GOOD.replace("## Given up", "## Why   \n\nIt was cheaper for the engagement in the end.\n\n## Given up")
    assert record_problems("0009.md", spaced) == ["0009.md: section 'Why' appears twice"]


def test_a_runbook_with_two_entries_for_one_alert_is_refused():
    text = (HERE / "runbook.md").read_text(
        encoding="utf-8"
    ) + "\n## model-refused\n\nOwner: forward deployed engineer\n"
    with pytest.raises(ValueError) as refused:
        runbook_owners(text)
    assert str(refused.value) == "model-refused: two runbook entries"


def test_a_record_superseded_by_another_is_fine():
    assert record_problems("0009.md", GOOD.replace("Status: accepted", "Status: superseded by 0012")) == []


@pytest.mark.parametrize(
    ("old", "new", "problem"),
    [
        ("# A person approves every row", "A person approves every row", "0009.md: no title"),
        ("# A person approves every row", "#  ", "0009.md: no title"),
        ("Status: accepted", "Status: we think so", "0009.md: no status, such as Status: accepted"),
        ("Status: accepted", "Status: superseded", "0009.md: no status, such as Status: accepted"),
        ("## Why", "## Reasons", "0009.md: no section 'Why'"),
        (
            "A wrong release period costs real money with real guests.",
            "It is safer.",
            "0009.md: 'Why' says too little",
        ),
        (
            "The team still spends a few minutes on each contract.",
            "Nothing at all, it is all upside for everyone.",
            "0009.md: every choice gives something up",
        ),
        (
            "The team still spends a few minutes on each contract.",
            "None that we know of, after a long think.",
            "0009.md: every choice gives something up",
        ),
    ],
)
def test_a_record_says_what_was_chosen_why_and_what_was_given_up(old, new, problem):
    assert record_problems("0009.md", GOOD.replace(old, new)) == [problem]


def test_six_words_are_enough():
    text = GOOD.replace(
        "A wrong release period costs real money with real guests.", "A wrong release period costs money."
    )
    assert record_problems("0009.md", text) == []


def test_a_record_with_nothing_names_every_problem():
    assert record_problems("0009.md", "") == [
        "0009.md: no title",
        "0009.md: no status, such as Status: accepted",
        "0009.md: no section 'Chosen'",
        "0009.md: no section 'Why'",
        "0009.md: no section 'Given up'",
    ]


# shadow_problems


def test_the_given_shadow_week_has_no_problems():
    assert shadow_problems(WEEK, OWNERS) == []


def test_a_week_with_every_owner_answering_has_no_problems():
    assert shadow_problems(week(*EVERY_OWNER), OWNERS) == []


def test_a_short_shadow_week_is_named():
    assert shadow_problems(week(*every_owner((1, 2, 3)), days=(1, 2, 3, 3)), OWNERS) == [
        "the shadow week lasts 3 days; it needs 5"
    ]


def test_an_alert_outside_the_runbook_is_named_and_nothing_else_for_it():
    problems = shadow_problems(week(*EVERY_OWNER, event(4, "disk-full", "forward deployed engineer")), OWNERS)
    assert problems == ["day 4, disk-full: not an alert in the runbook"]


@pytest.mark.parametrize(
    ("handled_by", "problem"),
    [
        ("forward deployed engineer", "day 1, gate-blocked: answered by the forward deployed engineer"),
        ("contracts lead", "day 1, gate-blocked: answered by the contracts lead, not its owner, the service owner"),
    ],
)
def test_each_alert_is_answered_by_its_owner(handled_by, problem):
    problems = shadow_problems(week(event(1, "gate-blocked", handled_by), *EVERY_OWNER[1:]), OWNERS)
    assert problems == [problem]


@pytest.mark.parametrize(("day", "named"), [(3, False), (4, True), (5, True)])
def test_the_engineer_only_watches_in_the_last_two_days(day, named):
    problems = shadow_problems(week(*EVERY_OWNER, event(day, engineer_stepped_in=True)), OWNERS)
    assert problems == (
        [f"day {day}, gate-blocked: the engineer stepped in during the hands-off days"] if named else []
    )


def test_the_hands_off_days_are_the_last_two_of_the_week():
    days = (2, 3, 6, 7, 9)
    owners = every_owner(days)
    stepped_in = shadow_problems(week(*owners, event(7, engineer_stepped_in=True), days=days), OWNERS)
    assert stepped_in == ["day 7, gate-blocked: the engineer stepped in during the hands-off days"]
    assert shadow_problems(week(*owners, event(6, engineer_stepped_in=True), days=days), OWNERS) == []
    owners = every_owner((2, 3, 4, 5, 33))
    last = shadow_problems(week(*owners, event(33, engineer_stepped_in=True), days=(33, 2, 3, 4, 5)), OWNERS)
    assert last == ["day 33, gate-blocked: the engineer stepped in during the hands-off days"]


def test_a_runbook_not_followed_needs_its_entry_fixed():
    unfixed = shadow_problems(week(*EVERY_OWNER, event(2, runbook_followed=False)), OWNERS)
    assert unfixed == ["day 2, gate-blocked: the runbook was not followed and its entry is not fixed"]
    fixed = shadow_problems(week(*EVERY_OWNER, event(2, runbook_followed=False, entry_fixed=True)), OWNERS)
    assert fixed == []


def test_every_owner_answers_at_least_one_alert_named_once_in_runbook_order():
    assert shadow_problems(week(event(1, "gate-blocked", "service owner"), event(5, "gate-blocked")), OWNERS) == [
        "the IT lead answered no alert alone in the shadow week",
        "the contracts lead answered no alert alone in the shadow week",
    ]


def test_an_event_on_a_day_outside_the_week_is_named_and_nothing_else_for_it():
    stray = event(9, "gate-blocked", "forward deployed engineer", engineer_stepped_in=True)
    assert shadow_problems(week(*EVERY_OWNER, stray), OWNERS) == ["day 9, gate-blocked: not a day of the shadow week"]


def test_an_owner_counts_only_when_the_engineer_did_not_step_in():
    helped = (
        event(1, "gate-blocked", "service owner"),
        event(2, "load-refused", "contracts lead", engineer_stepped_in=True),
        event(3, "model-unreachable", "IT lead"),
        event(5, "model-refused", "service owner"),
    )
    assert shadow_problems(week(*helped), OWNERS) == ["the contracts lead answered no alert alone in the shadow week"]


def test_an_owner_answers_alone_on_the_hands_off_days():
    early = EVERY_OWNER[:3]
    assert shadow_problems(week(*early), OWNERS) == ["no alert was answered alone on the hands-off days"]
    helped = shadow_problems(week(*early, event(4, "gate-blocked", engineer_stepped_in=True)), OWNERS)
    assert helped == [
        "day 4, gate-blocked: the engineer stepped in during the hands-off days",
        "no alert was answered alone on the hands-off days",
    ]
    wrong = shadow_problems(week(*early, event(4, "gate-blocked", "contracts lead")), OWNERS)
    assert wrong == [
        "day 4, gate-blocked: answered by the contracts lead, not its owner, the service owner",
        "no alert was answered alone on the hands-off days",
    ]


def test_one_event_can_break_several_rules():
    bad = event(5, "gate-blocked", "forward deployed engineer", engineer_stepped_in=True, runbook_followed=False)
    assert shadow_problems(week(*EVERY_OWNER, bad), OWNERS) == [
        "day 5, gate-blocked: answered by the forward deployed engineer",
        "day 5, gate-blocked: the engineer stepped in during the hands-off days",
        "day 5, gate-blocked: the runbook was not followed and its entry is not fixed",
    ]


# accept_handover


def test_the_service_owner_accepts_a_handover_with_no_problems():
    assert accept_handover([], "service owner") == {"stage": "handover", "signed_off_by": "service owner"}


@pytest.mark.parametrize("role", ["sponsor", "IT lead", "forward deployed engineer"])
def test_only_the_service_owner_accepts(role):
    with pytest.raises(ValueError) as refused:
        accept_handover([], role)
    assert str(refused.value) == "only the service owner accepts the handover"


def test_problems_block_the_acceptance_and_are_all_named():
    with pytest.raises(ValueError) as refused:
        accept_handover(["a: one", "b: two"], "service owner")
    assert str(refused.value) == "the handover cannot be accepted: a: one; b: two"


def test_the_wrong_role_is_named_before_the_problems():
    with pytest.raises(ValueError) as refused:
        accept_handover(["a: one"], "sponsor")
    assert str(refused.value) == "only the service owner accepts the handover"
