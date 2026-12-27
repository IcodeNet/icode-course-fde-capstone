"""Tests for step 6.1. Each test copies the given handover pack to a temporary folder and changes the copy."""

import json
import shutil
from pathlib import Path

import pytest

from main import PARTS, missing_parts, pack_problems

HERE = Path(__file__).parent


@pytest.fixture
def pack(tmp_path: Path) -> Path:
    copy = tmp_path / "handover"
    shutil.copytree(HERE / "handover", copy)
    return copy


def edit(path: Path, old: str, new: str) -> None:
    text = path.read_text(encoding="utf-8")
    assert text.count(old) == 1, old
    path.write_text(text.replace(old, new), encoding="utf-8")


# missing_parts


def test_the_given_pack_has_every_part():
    assert missing_parts(HERE / "handover") == []


def test_an_empty_folder_lacks_every_part(tmp_path):
    assert missing_parts(tmp_path) == [f"{part}: missing, {why}" for part, why in PARTS.items()]


def test_a_blank_file_is_missing(pack):
    (pack / "access.md").write_text("  \n\n", encoding="utf-8")
    assert missing_parts(pack) == ["access.md: missing, who may change prompts, models and permissions"]


def test_a_decisions_folder_with_no_record_is_missing(pack):
    for record in (pack / "decisions").glob("*.md"):
        record.unlink()
    (pack / "decisions" / "notes.txt").write_text("to do", encoding="utf-8")
    assert missing_parts(pack) == ["decisions/: missing, one record for each main choice"]


def test_a_file_where_a_folder_belongs_is_missing(pack):
    shutil.rmtree(pack / "decisions")
    (pack / "decisions").write_text("# decisions\n", encoding="utf-8")
    assert missing_parts(pack) == ["decisions/: missing, one record for each main choice"]


def test_a_folder_where_a_file_belongs_is_missing(pack):
    (pack / "runbook.md").unlink()
    (pack / "runbook.md").mkdir()
    assert missing_parts(pack) == ["runbook.md: missing, each alert and what to do about it"]


# pack_problems


def test_the_given_pack_has_no_problems():
    assert pack_problems(HERE / "handover") == []


def test_a_missing_part_is_named_and_the_rest_still_checked(pack):
    (pack / "evals" / "eval-spec.json").unlink()
    edit(pack / "access.md", "- models: service owner", "- models: forward deployed engineer")
    assert pack_problems(pack) == [
        "evals/eval-spec.json: missing, the signed specification",
        "access.md: who changes the models is the forward deployed engineer, who leaves",
    ]


def test_without_the_specification_the_pass_mark_is_not_compared(pack):
    (pack / "evals" / "eval-spec.json").unlink()
    edit(pack / "evals" / "README.md", "pass mark of 90%", "pass mark of 85%")
    assert pack_problems(pack) == ["evals/eval-spec.json: missing, the signed specification"]


def test_the_readme_needs_its_three_sections(pack):
    edit(pack / "README.md", "## How to run it", "## Notes")
    edit(pack / "README.md", "## What it does\n\n", "## What it does\n\n## Later\n\n")
    assert pack_problems(pack) == ["README.md: no section 'What it does'", "README.md: no section 'How to run it'"]


@pytest.mark.parametrize(
    ("owner", "problem"),
    [
        ("- The service is run by the IT team", "README.md: names no owner"),
        (
            "- Owner: forward deployed engineer, until further notice",
            "README.md: the owner is the forward deployed engineer, who leaves",
        ),
        ("- Owner: iCode, on a support contract", "README.md: iCode is not a role at acme-travel"),
    ],
)
def test_the_owner_is_a_role_at_acme_travel(pack, owner, problem):
    edit(
        pack / "README.md",
        "- Owner: service owner, in acme-travel's IT team, who runs the service and answers its alerts",
        owner,
    )
    assert pack_problems(pack) == [problem]


def test_spaces_around_roles_do_not_count(pack):
    edit(pack / "README.md", "- Owner: service owner, in", "- Owner:  service owner  , in")
    edit(pack / "access.md", "- prompts: service owner", "   - prompts:  service owner   ")
    assert pack_problems(pack) == []


def test_every_owner_line_is_checked(pack):
    edit(
        pack / "README.md", "- The contracts lead owns", "- Owner: forward deployed engineer\n- The contracts lead owns"
    )
    assert pack_problems(pack) == ["README.md: the owner is the forward deployed engineer, who leaves"]


def test_a_section_given_twice_is_named(pack):
    text = (pack / "README.md").read_text(encoding="utf-8")
    (pack / "README.md").write_text(text + "\n## Who owns it  \n\n- Owner: service owner\n", encoding="utf-8")
    assert pack_problems(pack) == ["README.md: section 'Who owns it' appears twice"]


def test_an_owner_line_outside_its_section_does_not_count(pack):
    edit(
        pack / "README.md",
        "- Owner: service owner, in acme-travel's IT team, who runs the service and answers its alerts",
        "- The IT team runs the service",
    )
    edit(pack / "README.md", "## How to run it\n\n", "## How to run it\n\n- Owner: service owner\n")
    assert pack_problems(pack) == ["README.md: names no owner"]


def test_the_readme_links_the_signed_specification(pack):
    edit(pack / "README.md", "[evals/eval-spec.json](evals/eval-spec.json)", "the specification")
    assert pack_problems(pack) == ["README.md: does not link the signed specification"]


def test_a_link_written_from_this_folder_counts(pack):
    edit(pack / "README.md", "(evals/eval-spec.json)", "(./evals/eval-spec.json)")
    assert pack_problems(pack) == []


@pytest.mark.parametrize("change", [{"signed_off_by": "sponsor"}, {"signed_on": None}, {"signed_off_by": None}])
def test_the_specification_is_signed_by_the_contracts_lead(pack, change):
    path = pack / "evals" / "eval-spec.json"
    spec = json.loads(path.read_text(encoding="utf-8"))
    path.write_text(json.dumps({**spec, **change}), encoding="utf-8")
    assert pack_problems(pack) == ["evals/eval-spec.json: not signed by the contracts lead"]


def test_the_evals_readme_says_how_to_run_them(pack):
    edit(pack / "evals" / "README.md", "python -m pytest evals", "ask the engineer")
    assert pack_problems(pack) == ["evals/README.md: does not say how to run the evals"]


def test_the_evals_readme_gives_the_specifications_pass_mark(pack):
    edit(pack / "evals" / "README.md", "a pass mark of 90%", "a pass mark of 85%")
    assert pack_problems(pack) == ["evals/README.md: gives a pass mark of 85%; the signed specification's is 90%"]
    edit(pack / "evals" / "README.md", "a pass mark of 85%", "a good score")
    assert pack_problems(pack) == ["evals/README.md: does not give the pass mark"]


def test_the_pass_mark_follows_the_specification(pack):
    path = pack / "evals" / "eval-spec.json"
    spec = json.loads(path.read_text(encoding="utf-8"))
    path.write_text(json.dumps({**spec, "pass_mark": 0.85}), encoding="utf-8")
    assert pack_problems(pack) == ["evals/README.md: gives a pass mark of 90%; the signed specification's is 85%"]


@pytest.mark.parametrize(
    ("old", "new", "problem"),
    [
        ("- prompts: service owner\n", "", "access.md: does not say who may change the prompts"),
        ("- permissions: IT lead", "- permissions: anyone", "access.md: anyone is not a role at acme-travel"),
        (
            "- permissions: IT lead",
            "- permissions: forward deployed engineer",
            "access.md: who changes the permissions is the forward deployed engineer, who leaves",
        ),
        ("- models: service owner", "Models: service owner", "access.md: does not say who may change the models"),
    ],
)
def test_access_names_a_role_at_acme_travel_for_each_change(pack, old, new, problem):
    edit(pack / "access.md", old, new)
    assert pack_problems(pack) == [problem]


def test_two_lines_for_one_change_are_named(pack):
    edit(pack / "access.md", "- permissions: IT lead", "- permissions: IT lead\n- permissions: IT lead")
    assert pack_problems(pack) == ["access.md: names two roles for the permissions"]


def test_the_command_is_given_in_full(pack):
    edit(pack / "evals" / "README.md", "python -m pytest evals", "pytest evals")
    assert pack_problems(pack) == ["evals/README.md: does not say how to run the evals"]


def test_every_pass_mark_given_is_compared(pack):
    edit(pack / "evals" / "README.md", "a pass mark of 90%.", "a pass mark of 90% (in practice a pass mark of 82.5%).")
    assert pack_problems(pack) == ["evals/README.md: gives a pass mark of 82.5%; the signed specification's is 90%"]


def test_a_pass_mark_written_with_decimals_is_read(pack):
    edit(pack / "evals" / "README.md", "a pass mark of 90%", "a pass mark of 90.0%")
    assert pack_problems(pack) == []


def test_an_empty_pack_names_every_part_and_nothing_else(tmp_path):
    assert pack_problems(tmp_path) == missing_parts(tmp_path)
