"""Tests for step 6.2. They read the given service and runbook, and small ones written here."""

from pathlib import Path

import pytest

from main import Entry, alerts_in, runbook_entries, runbook_problems

HERE = Path(__file__).parent
SERVICE = (HERE / "service.py").read_text(encoding="utf-8")
RUNBOOK = (HERE / "runbook.md").read_text(encoding="utf-8")
GOOD = Entry(owner="service owner", steps=("1. Check the log.",))


# alerts_in


def test_the_services_alerts_in_order():
    assert alerts_in(SERVICE) == [
        "model-refused",
        "reply-cut-off",
        "model-service-error",
        "model-unreachable",
        "load-refused",
        "gate-blocked",
        "review-queue-old",
    ]


def test_an_alert_raised_twice_is_named_once_at_its_first_place():
    source = 'def f(alert):\n    alert("b", "x")\n    alert("a", "y")\n    alert("b", "z")\n'
    assert alerts_in(source) == ["b", "a"]


def test_an_alert_through_an_attribute_counts_and_other_calls_do_not():
    source = 'def f(pager, log):\n    log.info("not-an-alert")\n    pager.alert("paged", "x")\n    print("x")\n'
    assert alerts_in(source) == ["paged"]


def test_alerts_are_in_the_order_of_the_source_even_when_nested():
    source = 'def f(alert, g):\n    g(alert("outer", "x") or alert("inner", "y"))\n    alert("later", "z")\n'
    assert alerts_in(source) == ["outer", "inner", "later"]


@pytest.mark.parametrize(
    "call",
    ['alert(name, "x")', 'alert(f"gate-{build}", "x")', "alert()", 'alert(42, "x")'],
)
def test_an_alert_whose_name_is_not_written_out_is_refused(call):
    source = f'def f(alert, name, build):\n    alert("fine", "x")\n    {call}\n'
    with pytest.raises(ValueError) as refused:
        alerts_in(source)
    assert str(refused.value) == "line 3: an alert whose name is not written out"


def test_code_without_alerts_has_none():
    assert alerts_in("def f(x):\n    return x\n") == []


# runbook_entries


def test_the_given_runbooks_entries():
    entries = runbook_entries(RUNBOOK)
    assert list(entries) == alerts_in(SERVICE)
    assert entries["load-refused"].owner == "contracts lead"
    assert entries["model-unreachable"] == Entry(
        owner="IT lead",
        steps=(
            "1. Check acme-travel's own network and its proxy first.",
            "2. Check the provider's status page.",
            "3. Tell the contracts lead how long rows will wait; the team types urgent contracts by hand.",
        ),
    )


def test_an_entry_reads_its_first_owner_and_every_numbered_step():
    text = (
        "# Runbook\nOwner: sponsor\n\n## a\nSome words.\nOwner:  IT lead \nOwner: sponsor\n"
        "1. One\n  2. Two\n3.No space\n- a list\n10. Ten\n"
    )
    assert runbook_entries(text) == {"a": Entry(owner="IT lead", steps=("1. One", "2. Two", "10. Ten"))}


def test_an_entrys_name_is_its_heading_without_spaces():
    assert list(runbook_entries("## gate-blocked   \nOwner: IT lead\n1. Stop\n")) == ["gate-blocked"]


def test_an_entry_with_nothing_under_it_is_still_an_entry():
    assert runbook_entries("## a\n## b\n1. Do it\n") == {
        "a": Entry(owner=None, steps=()),
        "b": Entry(owner=None, steps=("1. Do it",)),
    }


def test_a_runbook_with_no_entries_has_none():
    assert runbook_entries("# Runbook\n\nNothing yet.\n") == {}


# runbook_problems


def test_the_given_runbook_matches_the_code():
    assert runbook_problems(alerts_in(SERVICE), runbook_entries(RUNBOOK)) == []


def test_every_gap_is_named_in_order():
    entries = {
        "renamed-alert": GOOD,
        "a": Entry(owner=None, steps=()),
        "b": Entry(owner="forward deployed engineer", steps=GOOD.steps),
        "c": Entry(owner="iCode support", steps=GOOD.steps),
    }
    assert runbook_problems(["new-alert", "a", "b", "c", "other"], entries) == [
        "new-alert: no runbook entry",
        "other: no runbook entry",
        "renamed-alert: an entry for an alert the code never raises",
        "a: no steps",
        "a: no owner",
        "b: owned by the forward deployed engineer, who leaves",
        "c: iCode support is not a role at acme-travel",
    ]


def test_a_new_alert_in_the_code_needs_an_entry():
    source = SERVICE + '\n\ndef on_cost(alert: Alert, pounds: int) -> None:\n    alert("cost-high", str(pounds))\n'
    assert runbook_problems(alerts_in(source), runbook_entries(RUNBOOK)) == ["cost-high: no runbook entry"]


def test_an_alert_removed_from_the_code_leaves_a_stale_entry():
    source = SERVICE.replace('alert("gate-blocked", build)', "pass")
    assert runbook_problems(alerts_in(source), runbook_entries(RUNBOOK)) == [
        "gate-blocked: an entry for an alert the code never raises"
    ]


@pytest.mark.parametrize("owner", ["sponsor", "contracts assistant", "data protection officer", "service owner"])
def test_any_role_at_acme_travel_may_own_an_entry(owner):
    assert runbook_problems(["a"], {"a": Entry(owner=owner, steps=GOOD.steps)}) == []


def test_an_alert_with_two_entries_is_refused():
    text = RUNBOOK + "\n## model-refused\n\nOwner: forward deployed engineer\n\n1. Ask the engineer.\n"
    with pytest.raises(ValueError) as refused:
        runbook_entries(text)
    assert str(refused.value) == "model-refused: two runbook entries"
    with pytest.raises(ValueError):
        runbook_entries("## a\n1. Do it\n## b\n## a  \n1. Again\n")
