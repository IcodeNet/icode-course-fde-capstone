"""Tests for step 8.4. They compare patterns made here, then check your own updated pattern in pattern.md."""

from pathlib import Path

from main import SECTIONS, load_findings, pattern_changes, sections, traps, update_problems

HERE = Path(__file__).parent
FINDINGS, CUSTOMERS = load_findings()
V1 = (HERE / "pattern-v1.md").read_text(encoding="utf-8")


def with_traps(text: str, lines: str) -> str:
    start = text.index("## Traps\n") + len("## Traps\n")
    end = text.index("\n## Evidence", start)
    return text[:start] + "\n" + lines + "\n" + text[end:]


def with_evidence(text: str, lines: str) -> str:
    start = text.index("## Evidence\n") + len("## Evidence\n")
    end = text.index("\n## Template", start)
    return text[:start] + "\n" + lines + "\n" + text[end:]


UPDATED = with_evidence(
    with_traps(
        V1,
        "- T1: Building what the sponsor's sentence asks for instead of what the team needs [F4]\n"
        "- T2: Letting the model guess a term the contract does not state, such as a release period [F1, F5]\n"
        "- T3: Reading a rate per person as the rate for a room, or a child's price as an adult's [F2, X2]\n"
        "- T6: Assuming one price per unit or per person, when suppliers draw age bands their own way [X1]",
    ),
    "- The first prototype scored 17% on the team's needs [F4].\n- Every supplier drew its bands differently [X1].",
)


# pattern_changes


def test_the_changes_name_removed_changed_and_added_traps_in_order():
    assert pattern_changes(V1, UPDATED) == ["T3: changed", "T4: removed", "T5: removed", "T6: added"]


def test_the_same_pattern_has_no_changes():
    assert pattern_changes(V1, V1) == []


def test_spacing_is_not_a_change():
    respaced = V1.replace("instead of what the team needs [F4]", "instead of  what the team   needs [F4]")
    assert pattern_changes(V1, respaced) == []


def test_a_changed_citation_is_a_change():
    assert pattern_changes(V1, V1.replace("[F2]", "[F2, X2]")) == ["T3: changed"]


def test_added_traps_come_in_the_new_versions_order():
    lines = [f"- T{n}: A trap of six words or more here [F1]" for n in (9, 7, 8)]
    changes = pattern_changes(V1, with_traps(V1, "\n".join(lines)))
    assert [c for c in changes if c.endswith("added")] == ["T9: added", "T7: added", "T8: added"]


def test_a_trap_given_twice_counts_by_its_first_line():
    new = V1.replace("- T5:", "- T1: Something else entirely, written later in the list [F1]\n- T5:")
    assert traps(new)["T1"].startswith("Building what the sponsor")


def test_an_update_like_the_finished_one_changes_t3_and_adds_two():
    t5 = "- T5: Counting a launch as success when people try the tool once and never come back [F6]"
    new = V1.replace(
        "as the rate for a room [F2]", "as the rate for a room, or a child's price as an adult's [F2, X2]"
    ).replace(
        t5,
        t5 + "\n- T6: Assuming one price per unit or per person, when suppliers draw age bands their own way [X1, X5]"
        "\n- T7: Pricing a party without checking that every age falls in a band [X3, X4]",
    )
    assert pattern_changes(V1, new) == ["T3: changed", "T6: added", "T7: added"]


# update_problems


def test_a_good_update_has_no_problems():
    assert update_problems(UPDATED, FINDINGS, CUSTOMERS) == []


def test_the_first_version_has_nothing_from_the_second_engagement():
    assert update_problems(V1, FINDINGS, CUSTOMERS) == [
        "Traps: no trap ties to what acme-excursions taught",
        "Evidence: cites nothing from acme-excursions",
    ]


def test_the_evidence_keeps_the_first_engagement_too():
    new = with_evidence(UPDATED, "- Every supplier drew its bands differently [X1].")
    assert update_problems(new, FINDINGS, CUSTOMERS) == ["Evidence: cites nothing from acme-travel"]


def test_step_7_1s_check_comes_first_and_alone():
    new = UPDATED.replace("## Review\n", "## Review\nReviewed by: sponsor\n").replace("Reviewed by: practice lead", "")
    assert update_problems(new, FINDINGS, CUSTOMERS) == [
        "Review: reviewed by the sponsor; the practice lead reviews a pattern"
    ]
    named = UPDATED.replace("A team types the terms", "acme-excursions types the terms")
    assert update_problems(named, FINDINGS, CUSTOMERS) == [
        "Problem: names a customer or a supplier; write it for the next customer"
    ]


def test_a_trap_citing_an_unknown_second_engagement_finding_is_step_7_1s_problem():
    new = UPDATED.replace("their own way [X1]", "their own way [X9]")
    assert update_problems(new, FINDINGS, CUSTOMERS) == ["T6: cites X9, which is not a finding of this engagement"]


# Your own updated pattern


def own() -> str:
    return (HERE / "pattern.md").read_text(encoding="utf-8")


def test_your_update_has_no_problems():
    assert update_problems(own(), FINDINGS, CUSTOMERS) == []


def test_your_update_changes_the_pattern_and_keeps_its_structure():
    assert list(sections(own())) == list(SECTIONS)
    assert any(change.endswith("added") or change.endswith("changed") for change in pattern_changes(V1, own()))
