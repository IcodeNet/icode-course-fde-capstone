"""The shape of every step: shared tests and given files, starters that say "Not implemented", module blocks and
recaps, sizes, costs, synthetic data and no secrets."""

import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
EXERCISES = ROOT / "course" / "exercises"
HANDS_ON = sorted(path.name for path in EXERCISES.iterdir() if (path / "problem" / "test_main.py").exists())
# Each file in a step stays under this size, so the workshop's editor and the engine's checks handle it.
MAX_FILE_BYTES = 100_000
# Text that looks like a real key: Anthropic keys start "sk-ant-", OpenAI keys "sk-" and then a long run of letters and
# digits. Test placeholders are short on purpose.
KEY_PATTERN = re.compile(r"sk-(?:ant-|proj-)?[A-Za-z0-9_-]{24,}")
# The credentials a provider's SDK reads from the environment. A step that names one can reach a paid provider.
CREDENTIAL_NAMES = ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "OPENAI_API_KEY", "OPENAI_ADMIN_KEY")
# Given JSON files that are records the step's models read as they are (extra fields are refused), so they carry no
# `_about` note. Every other given JSON file says in `_about` that it is invented.
RECORDS = {"engagement.json"}
# Engagement documents that the learner writes in a step, by step: the starter holds the headings and the solution a
# finished example, so they differ, like main.py. Every other file is the same in both.
LEARNER_DOCUMENTS: dict[str, set[str]] = {}


def course():
    return json.loads((ROOT / "course" / "course.json").read_text(encoding="utf-8"))


def listed_steps():
    return [step for module in course()["modules"] for exercise in module["exercises"] for step in exercise["steps"]]


def lab(step):
    return json.loads((EXERCISES / step / "lab.json").read_text(encoding="utf-8"))


def test_every_listed_step_that_is_not_a_recap_has_tests():
    recaps = [step for step in listed_steps() if lab(step).get("isRecap")]
    assert sorted(set(listed_steps()) - set(recaps)) == HANDS_ON


def test_each_module_owns_its_block_of_ids_and_ends_with_its_recap():
    for number, module in enumerate(course()["modules"]):
        assert module["title"].startswith(f"Module {number} · "), module["title"]
        steps = [step for exercise in module["exercises"] for step in exercise["steps"]]
        assert all(step[0] == str(number) for step in steps), module["title"]
        assert steps == sorted(steps) and steps[-1] == f"{number}9", module["title"]
        assert lab(steps[-1]).get("isRecap") is True


@pytest.mark.parametrize("step", HANDS_ON)
def test_problem_and_solution_share_their_tests_and_given_files(step):
    problem, solution = EXERCISES / step / "problem", EXERCISES / step / "solution"
    assert sorted(path.name for path in problem.iterdir() if path.is_file()) == sorted(
        path.name for path in solution.iterdir() if path.is_file()
    )
    for path in problem.iterdir():
        if path.is_file() and path.name != "main.py" and path.name not in LEARNER_DOCUMENTS.get(step, set()):
            assert path.read_bytes() == (solution / path.name).read_bytes(), f"{step}: {path.name}"


@pytest.mark.parametrize("step", HANDS_ON)
def test_every_starter_function_says_not_implemented(step):
    source = (EXERCISES / step / "problem" / "main.py").read_text(encoding="utf-8")
    names = re.findall(r'raise NotImplementedError\("Not implemented: (\w+)"\)', source)
    assert names
    for name in names:
        assert re.search(rf"def {name}[\[(]", source), name  # a generic function has [T] before its arguments


def test_every_file_in_a_step_is_under_the_size_limit():
    for path in EXERCISES.rglob("*"):
        if path.is_file() and not any(part.startswith((".", "__")) for part in path.relative_to(EXERCISES).parts):
            assert path.stat().st_size < MAX_FILE_BYTES, path.relative_to(ROOT)


def test_no_file_holds_something_that_looks_like_a_real_key():
    for folder in ("course/exercises", "docs", "tests"):
        for path in (ROOT / folder).rglob("*"):
            if path.is_file() and path.suffix in {".py", ".json", ".md", ".ini", ".toml"}:
                assert not KEY_PATTERN.search(path.read_text(encoding="utf-8")), path.relative_to(ROOT)


def test_a_step_that_names_a_provider_credential_says_it_can_cost_money():
    for step in HANDS_ON:
        for path in sorted((EXERCISES / step).glob("*/*.py")):
            source = path.read_text(encoding="utf-8")
            if any(name in source for name in CREDENTIAL_NAMES):
                cost = lab(step).get("cost")
                kind = cost.get("kind") if isinstance(cost, dict) else cost
                assert kind == "paid-optional", f"{step}: {path.relative_to(EXERCISES / step)}"


def given_json(step):
    return [path for path in sorted((EXERCISES / step / "problem").glob("*.json"))]


@pytest.mark.parametrize("step", HANDS_ON)
def test_every_given_data_file_says_it_is_invented(step):
    for path in given_json(step):
        if path.name not in RECORDS:
            about = json.loads(path.read_text(encoding="utf-8")).get("_about", "")
            assert about.startswith("Invented"), f"{step}: {path.name} has no _about note that starts 'Invented'"


def names_in(value, keys=("customer", "supplier")):
    """Every customer and supplier named anywhere in a JSON value."""
    if isinstance(value, dict):
        for key, item in value.items():
            if key in keys and isinstance(item, str):
                yield item
            else:
                yield from names_in(item, keys)
    elif isinstance(value, list):
        for item in value:
            yield from names_in(item, keys)


@pytest.mark.parametrize("step", HANDS_ON)
def test_every_customer_and_supplier_is_synthetic(step):
    # Customers are acme-… and suppliers Acme …: no real business appears in the course's data.
    for path in given_json(step):
        for name in names_in(json.loads(path.read_text(encoding="utf-8"))):
            assert name.lower().startswith("acme"), f"{step}: {path.name} names {name!r}"
