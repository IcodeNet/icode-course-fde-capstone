"""Tests for step 2.3. They read the given plan and records made here: no network."""

import pytest

from main import Change, Milestone, Scope, apply_change, load, milestone_problems, total_estimate

PLAN = load()
SCOPE = Scope(
    version=3,
    items={"S1": "Read each contract", "S2": "Flag every gap"},
    signed_off_by="sponsor",
    history=("v3: signed",),
)
CRITERIA = {"C1": "Release periods match", "C2": "Gaps are flagged"}
REASON = "The team types the allocation from the same contracts"


def milestone(mid="M1", delivers=("S1", "S2"), accepted_by=("C1",), days=(2, 4)) -> Milestone:
    return Milestone(id=mid, slice="A slice", delivers=delivers, accepted_by=accepted_by, days=days)


ADDED = "Read the allocation of every contract for the tracker"


def change(add=None, remove=(), reason=REASON, requested_by="contracts lead", cid="CR7") -> Change:
    return Change(
        id=cid,
        add={"S3": ADDED} if add is None else add,
        remove=remove,
        reason=reason,
        requested_by=requested_by,
    )


# milestone_problems


def test_the_given_milestones_have_four_problems():
    assert milestone_problems(PLAN.milestones, PLAN.scope, PLAN.criteria) == [
        "M3: C9 is not a draft criterion",
        "M3: the range is too wide to plan with; split the slice",
        "M4: delivers no item in scope",
        "M4: give the estimate as a range of whole days, low to high",
    ]


def test_good_milestones_have_no_problems():
    assert milestone_problems((milestone(accepted_by=("C1", "C2")),), SCOPE, CRITERIA) == []


def test_a_milestone_id_used_twice_is_named():
    two = (
        milestone("M1", delivers=("S1",), accepted_by=("C1",)),
        milestone("M1", delivers=("S2",), accepted_by=("C2",)),
    )
    assert milestone_problems(two, SCOPE, CRITERIA) == ["M1: the id is used twice"]


def test_a_milestone_with_no_slice_is_named():
    blank = Milestone(id="M1", slice=" ", delivers=("S1", "S2"), accepted_by=("C1", "C2"), days=(2, 4))
    assert milestone_problems((blank,), SCOPE, CRITERIA) == ["M1: describe the slice"]


def test_a_criterion_no_milestone_uses_is_named():
    assert milestone_problems((milestone(accepted_by=("C1",)),), SCOPE, CRITERIA) == [
        "C2: no milestone is accepted by it"
    ]


def test_a_milestone_accepted_by_nothing_still_delivers_its_items():
    given = (milestone(accepted_by=()), milestone("M2", delivers=("S1",), accepted_by=("C1", "C2")))
    assert milestone_problems(given, SCOPE, CRITERIA) == ["M1: accepted by no criterion"]


def test_a_junk_plan_fails():
    junk = (milestone(delivers=("S9",), accepted_by=(), days=(5, 1)),)
    assert milestone_problems(junk, SCOPE, CRITERIA) == [
        "M1: S9 is not in the scope",
        "M1: accepted by no criterion",
        "M1: give the estimate as a range of whole days, low to high",
        "S1: no milestone delivers it",
        "S2: no milestone delivers it",
        "C1: no milestone is accepted by it",
        "C2: no milestone is accepted by it",
    ]


def test_an_unknown_criterion_is_named():
    given = (milestone(accepted_by=("C1", "C2", "C7")),)
    assert milestone_problems(given, SCOPE, CRITERIA) == ["M1: C7 is not a draft criterion"]


@pytest.mark.parametrize(
    ("days", "problem"), [((0, 2), "range"), ((3, 2), "range"), ((2, 6), None), ((2, 7), "wide"), ((1, 1), None)]
)
def test_an_estimate_is_a_usable_range(days, problem):
    problems = milestone_problems((milestone(days=days, accepted_by=("C1", "C2")),), SCOPE, CRITERIA)
    expected = {
        None: [],
        "range": ["M1: give the estimate as a range of whole days, low to high"],
        "wide": ["M1: the range is too wide to plan with; split the slice"],
    }
    assert problems == expected[problem]


def test_coverage_follows_the_scopes_order():
    given = Scope(version=1, items={"S2": "b", "S1": "a", "S3": "c"}, signed_off_by=None, history=())
    assert milestone_problems((milestone(delivers=("S1",), accepted_by=("C1", "C2")),), given, CRITERIA) == [
        "S2: no milestone delivers it",
        "S3: no milestone delivers it",
    ]


def test_an_item_delivered_twice_is_covered_once():
    two = (
        milestone("M1", delivers=("S1",), accepted_by=("C1",)),
        milestone("M2", delivers=("S1", "S2"), accepted_by=("C2",)),
    )
    assert milestone_problems(two, SCOPE, CRITERIA) == []


# total_estimate


def test_the_given_plan_takes_12_to_34_days():
    assert total_estimate(PLAN.milestones) == (12, 34)


def test_estimates_are_added_as_given_even_when_inverted():
    # milestone_problems reports an inverted range; the total adds what is written, so the report and the sum agree.
    assert total_estimate((milestone(days=(5, 1)), milestone("M2", days=(2, 4)))) == (7, 5)


def test_no_milestones_take_no_days():
    assert total_estimate(()) == (0, 0)


# apply_change


def test_the_given_change_makes_version_two_and_clears_the_sign_off():
    changed = apply_change(PLAN.scope, PLAN.change)
    assert changed.version == 2
    assert changed.signed_off_by is None
    assert list(changed.items) == ["S1", "S2", "S3", "S4", "S5", "S6"]
    assert changed.history[-1] == (
        "v2: CR1 from the contracts lead: The contracts assistants type the allocation from the same contracts, "
        "beside the release period"
    )


def test_the_scope_passed_in_is_not_changed():
    before = SCOPE.model_copy(deep=True)
    apply_change(SCOPE, change())
    assert SCOPE == before


def test_removals_go_and_additions_come_at_the_end():
    changed = apply_change(SCOPE, change(add={"S9": ADDED}, remove=("S1",)))
    assert changed.items == {"S2": "Flag every gap", "S9": ADDED}
    assert changed.history == ("v3: signed", f"v4: CR7 from the contracts lead: {REASON}")


def test_a_removal_alone_is_a_change():
    assert apply_change(SCOPE, change(add={}, remove=("S2",))).items == {"S1": "Read each contract"}


@pytest.mark.parametrize(
    ("bad", "message"),
    [
        ({"reason": "Because the team asked"}, "CR7: a change needs a reason of six words or more"),
        ({"requested_by": "finance"}, "CR7: requested by a role off the stakeholder map"),
        ({"remove": ("S8",)}, "CR7: S8 is not in the scope"),
        ({"add": {"S1": "Again"}}, "CR7: S1 is already in the scope"),
        ({"add": {"X1": ADDED}}, "CR7: X1 is not a scope id such as S7"),
        ({"add": {"S": ADDED}}, "CR7: S is not a scope id such as S7"),
        ({"add": {"S4": "Read it"}}, "CR7: S4 needs six words or more"),
        ({"add": {}}, "CR7: changes nothing"),
    ],
)
def test_a_change_that_cannot_apply_is_refused(bad, message):
    with pytest.raises(ValueError) as refused:
        apply_change(SCOPE, change(**bad))
    assert str(refused.value) == message


def test_the_checks_come_in_order():
    with pytest.raises(ValueError, match="reason"):
        apply_change(SCOPE, change(reason="x", requested_by="finance", add={}))
