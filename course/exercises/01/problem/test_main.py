"""Tests for step 0.1. They read records made here and the packages installed in course/.venv: no network, no key."""

import json
from pathlib import Path

import pytest

from main import STAGES, Artefact, Engagement, done_stages, load, missing_packages, next_action, out_of_order


def record(*artefacts: tuple[str, str | None]) -> Engagement:
    """An acme-travel record with one artefact for each (stage, signed off by) pair."""
    return Engagement(
        customer="acme-travel",
        artefacts=tuple(Artefact(stage=stage, signed_off_by=signer) for stage, signer in artefacts),
    )


def signed(*names: str) -> list[tuple[str, str | None]]:
    """Each named stage's artefact, signed off by that stage's own signer."""
    signers = {stage.name: stage.signer for stage in STAGES}
    return [(name, signers[name]) for name in names]


ALL = [stage.name for stage in STAGES]

# done_stages: a stage is done when its own signer has signed its artefact off, and counting stops at the first gap.


def test_a_new_engagement_has_nothing_done():
    assert done_stages(record()) == []


def test_a_stage_signed_off_by_its_own_signer_is_done():
    assert done_stages(record(("discovery", "sponsor"))) == ["discovery"]


def test_an_artefact_nobody_has_signed_is_not_done():
    assert done_stages(record(("discovery", None))) == []


def test_a_sign_off_by_another_role_does_not_count():
    # The scope of work is the sponsor's to agree: the contracts lead cannot sign it off for them.
    assert done_stages(record(("discovery", "sponsor"), ("scope", "contracts lead"))) == ["discovery"]


def test_counting_stops_at_the_first_stage_that_is_not_done():
    # The success criteria are signed, but the scope is not, so the criteria do not count yet.
    assert done_stages(record(*signed("discovery", "criteria"))) == ["discovery"]


def test_one_signed_artefact_is_enough_for_its_stage():
    assert done_stages(record(("discovery", None), ("discovery", "sponsor"), ("scope", "sponsor"))) == [
        "discovery",
        "scope",
    ]


def test_the_order_of_the_artefacts_in_the_record_does_not_matter():
    assert done_stages(record(*reversed(signed("discovery", "scope", "criteria")))) == [
        "discovery",
        "scope",
        "criteria",
    ]


def test_every_stage_signed_off_is_every_stage_done():
    assert done_stages(record(*signed(*ALL))) == ALL


# next_action: one sentence for the first stage that is not done.


def test_a_new_engagement_starts_with_the_discovery_brief():
    assert next_action(record()) == "Next: Discovery. Write discovery-brief.md."


def test_a_missing_artefact_says_which_document_to_write():
    assert (
        next_action(record(*signed("discovery", "scope"))) == "Next: Success criteria as evals. Write eval-spec.json."
    )


def test_an_unsigned_artefact_says_who_signs_it_off():
    assert next_action(record(*signed("discovery"), ("scope", None))) == (
        "Next: Scope of work. Ask the sponsor to sign off scope-of-work.md."
    )


def test_a_sign_off_by_another_role_is_named_and_does_not_count():
    assert next_action(record(*signed("discovery"), ("scope", "contracts lead"))) == (
        "Next: Scope of work. Ask the sponsor to sign off scope-of-work.md: "
        "a sign-off by the contracts lead does not count for this stage."
    )


def test_two_other_roles_are_sorted_and_joined():
    artefacts = [*signed("discovery", "scope", "criteria", "build", "demo"), ("handover", "sponsor")]
    artefacts += [("handover", "contracts lead"), ("handover", None)]
    assert next_action(record(*artefacts)) == (
        "Next: Handover. Ask the service owner to sign off handover/README.md: "
        "a sign-off by the contracts lead and the sponsor does not count for this stage."
    )


def test_the_next_action_is_for_the_first_gap_even_when_later_stages_are_signed():
    assert next_action(record(*signed("discovery", "criteria", "build"))) == (
        "Next: Scope of work. Write scope-of-work.md."
    )


def test_a_complete_engagement_says_so():
    assert next_action(record(*signed(*ALL))) == "The engagement is complete: every stage is signed off."


# out_of_order: work on a later stage while an earlier one is still open.


def test_work_in_order_has_no_warnings():
    assert out_of_order(record(*signed("discovery"), ("scope", None))) == []


def test_a_later_artefact_is_flagged_against_the_open_stage():
    assert out_of_order(record(*signed("discovery"), ("scope", "contracts lead"), ("build", None))) == [
        "gate-report.json is written while scope of work is open: check it again once scope of work is signed off."
    ]


def test_signed_later_stages_are_still_out_of_order():
    assert out_of_order(record(("criteria", "contracts lead"))) == [
        "eval-spec.json is written while discovery is open: check it again once discovery is signed off."
    ]


def test_each_later_stage_is_named_once_in_stage_order():
    warnings = out_of_order(record(("pattern", None), ("demo", "sponsor"), ("demo", None), ("criteria", None)))
    assert [warning.split(" ")[0] for warning in warnings] == ["eval-spec.json", "decision.md", "pattern.md"]


def test_the_open_stage_itself_is_not_out_of_order():
    assert out_of_order(record(("discovery", None))) == []


def test_a_complete_engagement_has_no_warnings():
    assert out_of_order(record(*signed(*ALL))) == []


# The record on disk, and this computer.


def test_the_given_record_reads_and_says_what_comes_next():
    given = load(Path(__file__).with_name("engagement.json"))
    assert given.customer == "acme-travel"
    assert done_stages(given) == ["discovery"]
    assert next_action(given).startswith("Next: Scope of work. Ask the sponsor")


def test_a_record_with_an_unknown_stage_is_refused(tmp_path):
    path = tmp_path / "engagement.json"
    path.write_text(json.dumps({"customer": "acme-travel", "artefacts": [{"stage": "kickoff"}]}), encoding="utf-8")
    with pytest.raises(ValueError):
        load(path)


def test_this_computer_is_ready():
    problems = missing_packages()
    assert problems == [], "\n".join(problems)
