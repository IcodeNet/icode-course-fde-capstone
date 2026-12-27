"""Tests for step 7.2. Every engagement folder is made in a temporary folder; nothing is written beside the step."""

import json
from pathlib import Path

import pytest

from main import TEMPLATES, fill, name_problems, new_engagement

NAMES = {"customer": "acme-excursions", "project": "excursion supplier contracts", "today": "2027-02-02"}
FILES = [
    "demo-script.md",
    "discovery-brief.md",
    "engagement.json",
    "eval-spec.json",
    "handover/README.md",
    "scope-of-work.md",
]


# fill


def test_each_placeholder_is_filled():
    assert fill("{{customer}}: {{project}} ({{customer}})", NAMES) == (
        "acme-excursions: excursion supplier contracts (acme-excursions)"
    )


def test_text_without_placeholders_is_unchanged():
    assert fill("# Notes\n\nNothing to fill.\n", NAMES) == "# Notes\n\nNothing to fill.\n"


def test_a_placeholder_with_no_value_is_refused():
    with pytest.raises(ValueError) as refused:
        fill("{{customer}} and {{sponsor}} and {{owner}}", NAMES)
    assert str(refused.value) == "no value for {{sponsor}}"


@pytest.mark.parametrize(
    "text",
    [
        "{{ customer }}",
        "{{Customer}}",
        "{{customer}",
        "customer}}",
        "{{}}",
        "{{{customer}}}",
        "{{{customer}}",
        "{{customer}}}",
    ],
)
def test_a_placeholder_written_another_way_is_refused(text):
    with pytest.raises(ValueError) as refused:
        fill(f"# {text}", NAMES)
    assert str(refused.value) == "a placeholder that is not written as {{name}}"


def test_a_value_is_put_in_as_it_is():
    assert fill("{{project}}", {"project": "the {{project}} kit"}) == "the {{project}} kit"


# name_problems


def test_good_names_have_no_problems():
    assert name_problems(NAMES) == []


def test_every_name_problem_is_named_in_order():
    names = {"customer": "Acme Excursions", "today": "2/2/27", "sponsor": "the sponsor", "project": "  "}
    assert name_problems(names) == [
        "customer: Acme Excursions is not lower case words joined by hyphens",
        "project: missing",
        "today: 2/2/27 is not a date such as 2027-02-02",
        "sponsor: not a name the templates use",
    ]


@pytest.mark.parametrize("customer", ["acme-excursions", "acme-ferries-2", "x"])
def test_a_customer_is_lower_case_words_joined_by_hyphens(customer):
    assert name_problems({**NAMES, "customer": customer}) == []


@pytest.mark.parametrize("customer", ["acme_excursions", "-acme", "acme-", "acme--ferries", "../acme", "2acme"])
def test_anything_else_is_not_a_customer(customer):
    assert name_problems({**NAMES, "customer": customer}) == [
        f"customer: {customer} is not lower case words joined by hyphens"
    ]


def test_no_names_at_all():
    assert name_problems({}) == ["customer: missing", "project: missing", "today: missing"]


# new_engagement


def test_a_new_engagement_has_every_template_filled(tmp_path):
    target = tmp_path / "acme-excursions"
    assert new_engagement(target, NAMES) == FILES
    for name in FILES:
        text = (target / name).read_text(encoding="utf-8")
        assert "{{" not in text and "acme-travel" not in text
    assert (
        (target / "discovery-brief.md")
        .read_text(encoding="utf-8")
        .startswith("# Discovery brief: acme-excursions excursion supplier contracts\n")
    )


def test_the_documents_keep_their_headings(tmp_path):
    new_engagement(tmp_path / "e", NAMES)
    for name in FILES:
        if name.endswith(".md"):
            made = (tmp_path / "e" / name).read_text(encoding="utf-8").splitlines()
            given = (TEMPLATES / name).read_text(encoding="utf-8").splitlines()
            assert [line for line in made if line.startswith("## ")] == [
                line for line in given if line.startswith("## ")
            ]


def test_the_specification_is_ready_for_its_golden_set_and_unsigned(tmp_path):
    new_engagement(tmp_path / "e", NAMES)
    spec = json.loads((tmp_path / "e" / "eval-spec.json").read_text(encoding="utf-8"))
    assert (spec["customer"], spec["prepared_on"], spec["cases"]) == ("acme-excursions", "2027-02-02", [])
    assert (spec["signed_off_by"], spec["signed_on"]) == (None, None)
    engagement = json.loads((tmp_path / "e" / "engagement.json").read_text(encoding="utf-8"))
    assert engagement == {"customer": "acme-excursions", "artefacts": []}


def test_an_empty_folder_that_exists_is_used(tmp_path):
    (tmp_path / "e").mkdir()
    assert new_engagement(tmp_path / "e", NAMES) == FILES


def test_a_folder_that_holds_anything_is_refused_and_left_alone(tmp_path):
    target = tmp_path / "acme-excursions"
    target.mkdir()
    (target / "notes.md").write_text("mine", encoding="utf-8")
    with pytest.raises(ValueError) as refused:
        new_engagement(target, NAMES)
    assert str(refused.value) == "acme-excursions already holds files; a new engagement starts in an empty folder"
    assert [p.name for p in target.iterdir()] == ["notes.md"]


def test_bad_names_are_refused_together_and_nothing_written(tmp_path):
    with pytest.raises(ValueError) as refused:
        new_engagement(tmp_path / "e", {"customer": "Acme", "project": "x"})
    assert str(refused.value) == "customer: Acme is not lower case words joined by hyphens; today: missing"
    assert not (tmp_path / "e").exists()


def test_a_template_that_fails_writes_nothing_at_all(tmp_path):
    templates = tmp_path / "templates"
    (templates / "z").mkdir(parents=True)
    (templates / "a.md").write_text("# {{customer}}\n", encoding="utf-8")
    (templates / "z" / "late.md").write_text("# {{sponsor}}\n", encoding="utf-8")
    with pytest.raises(ValueError) as refused:
        new_engagement(tmp_path / "e", NAMES, templates)
    assert str(refused.value) == "no value for {{sponsor}}"
    assert not (tmp_path / "e").exists()


def test_json_that_breaks_once_filled_is_refused(tmp_path):
    templates = tmp_path / "templates"
    templates.mkdir()
    (templates / "a.md").write_text("# {{customer}}\n", encoding="utf-8")
    (templates / "b.json").write_text('{"project": {{project}} }', encoding="utf-8")
    with pytest.raises(ValueError) as refused:
        new_engagement(tmp_path / "e", NAMES, templates)
    assert str(refused.value) == "b.json: not valid JSON once filled"
    assert not (tmp_path / "e").exists()


def test_a_markdown_file_is_not_read_as_json(tmp_path):
    templates = tmp_path / "templates"
    templates.mkdir()
    (templates / "a.md").write_text("{ not json: {{customer}}", encoding="utf-8")
    assert new_engagement(tmp_path / "e", NAMES, templates) == ["a.md"]


def test_files_in_subfolders_keep_their_place(tmp_path):
    templates = tmp_path / "templates"
    (templates / "x" / "y").mkdir(parents=True)
    (templates / "x" / "y" / "deep.md").write_text("{{today}}", encoding="utf-8")
    (templates / "top.md").write_text("{{customer}}", encoding="utf-8")
    assert new_engagement(tmp_path / "e", NAMES, templates) == ["top.md", "x/y/deep.md"]
    assert (tmp_path / "e" / "x" / "y" / "deep.md").read_text(encoding="utf-8") == "2027-02-02"


def test_the_files_written_are_sorted_whatever_order_the_folder_lists_them_in(tmp_path):
    templates = tmp_path / "templates"
    templates.mkdir()
    names = [f"{number:02d}.md" for number in range(20)]
    for name in reversed(names):
        (templates / name).write_text("{{customer}}", encoding="utf-8")
    assert new_engagement(tmp_path / "e", NAMES, templates) == names


@pytest.mark.parametrize("order", [("project", "today"), ("today", "project")])
def test_a_value_naming_another_placeholder_is_not_filled_whatever_the_order(order):
    values = {"project": "the {{today}} kit", "today": "2027-02-02"}
    names = {key: values[key] for key in order}
    assert fill("{{project}} on {{today}}", names) == "the {{today}} kit on 2027-02-02"


@pytest.mark.parametrize("today", ["20270202", "2027-W05-2", "2027-02-02T09:00", "2027-2-2"])
def test_a_date_is_written_exactly_yyyy_mm_dd(today):
    assert name_problems({**NAMES, "today": today}) == [f"today: {today} is not a date such as 2027-02-02"]


def test_a_target_that_is_a_file_is_refused(tmp_path):
    target = tmp_path / "e"
    target.write_text("notes", encoding="utf-8")
    with pytest.raises(ValueError) as refused:
        new_engagement(target, NAMES)
    assert str(refused.value) == "e is a file; a new engagement starts in an empty folder"
    assert target.read_text(encoding="utf-8") == "notes"


def test_a_write_that_fails_leaves_nothing_behind_and_a_retry_works(tmp_path, monkeypatch):
    real = Path.write_text
    calls = []

    def failing(self, *args, **kwargs):
        calls.append(self)
        if len(calls) == 3:
            raise OSError("disk full")
        return real(self, *args, **kwargs)

    monkeypatch.setattr(Path, "write_text", failing)
    target = tmp_path / "acme-excursions"
    with pytest.raises(OSError):
        new_engagement(target, NAMES)
    assert not target.exists()
    assert list(tmp_path.iterdir()) == []
    monkeypatch.setattr(Path, "write_text", real)
    assert new_engagement(target, NAMES) == FILES


def test_a_failed_write_into_an_empty_folder_leaves_it_empty(tmp_path, monkeypatch):
    target = tmp_path / "e"
    target.mkdir()

    def failing(self, *args, **kwargs):
        raise OSError("disk full")

    monkeypatch.setattr(Path, "write_text", failing)
    with pytest.raises(OSError):
        new_engagement(target, NAMES)
    assert [p.name for p in tmp_path.iterdir()] == ["e"] and list(target.iterdir()) == []
    monkeypatch.undo()
    assert new_engagement(target, NAMES) == FILES


def test_an_empty_target_folder_is_taken_away_before_the_rename(tmp_path, monkeypatch):
    # On Windows a rename onto an existing folder fails, even an empty one; this plays that rule here.
    real = Path.replace

    def strict(self, target):
        if Path(target).exists():
            raise FileExistsError(target)
        return real(self, target)

    monkeypatch.setattr(Path, "replace", strict)
    target = tmp_path / "e"
    target.mkdir()
    try:
        made = new_engagement(target, NAMES)
    except FileExistsError:
        pytest.fail("the empty target folder was in the way of the rename")
    assert made == FILES
    assert new_engagement(tmp_path / "f", NAMES) == FILES
