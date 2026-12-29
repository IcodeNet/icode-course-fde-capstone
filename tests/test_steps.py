"""The shape of every step: shared tests and given files, starters that say "Not implemented", module blocks and
recaps, sizes, costs, synthetic data and no secrets."""

import ast
import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
EXERCISES = ROOT / "course" / "exercises"
# A module, course, step or project is never called "planned" or "coming soon" (the wording rule in AGENTS.md);
# one pattern serves the module titles and the text check. The words are matched whole, so "Unplanned" passes.
NOT_WRITTEN = re.compile(r"\b(planned|coming\s+soon)\b", re.IGNORECASE)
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
LEARNER_DOCUMENTS: dict[str, set[str]] = {
    "16": {"discovery-brief.md"},
    "20": {"scope-of-work.md"},
    "50": {"demo-script.md"},
    "70": {"pattern.md"},
    "80": {"discovery-brief.md"},
    "82": {"scope-of-work.md"},
    "86": {"pattern.md", "demo-script.md", "handover/README.md"},
}
# The functions the learner writes in each hands-on step. Each one's body in the starter is its docstring and one
# `raise NotImplementedError("Not implemented: <name>")`, and no other function in the starter raises it.
LEARNER_FUNCTIONS = {
    "01": {"done_stages", "next_action", "out_of_order"},
    "02": {"asked_score", "findings", "needed_score"},
    "10": {"note_problems", "evidence_by_role", "opinion_only"},
    "12": {"minutes_per_contract", "hours_per_week", "typed_by_hand", "against_process"},
    "14": {"traps_in", "trap_counts", "report"},
    "16": {"cited_ids", "brief_problems"},
    "20": {"confirmer", "scope_problems"},
    "22": {"risk_problems", "ranked", "data_map_problems", "dpo_questions"},
    "24": {"milestone_problems", "total_estimate", "apply_change"},
    "30": {"vague_words", "criteria_problems"},
    "32": {"trap_coverage", "spec_problems"},
    "34": {"failed_fields", "gate", "report"},
    "40": {"read_money", "read_date", "read_terms"},
    "42": {"reply_text", "extract"},
    "44": {"unit_rate", "rule_flags", "review_queue"},
    "46": {"not_ready", "diff", "load"},
    "48": {"run_build", "gate_report", "accept"},
    "50": {"timings", "script_problems"},
    "52": {"funnel", "biggest_drop", "hours_saved"},
    "54": {"numbers_in", "summary", "summary_problems"},
    "60": {"missing_parts", "pack_problems"},
    "62": {"alerts_in", "runbook_entries", "runbook_problems"},
    "64": {"record_problems", "shadow_problems", "accept_handover"},
    "70": {"trap_problems", "pattern_problems"},
    "72": {"fill", "name_problems", "new_engagement"},
    "74": {"need_counts", "recurring", "report"},
    "80": {"trap_shares", "brief_problems"},
    "82": {"coverage", "spec_problems"},
    "84": {"read_bands", "read_output", "party_price"},
    "86": {"pattern_changes", "update_problems"},
}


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
        # Only written modules are listed; a module not yet written is described in the course plan.
        assert steps and not NOT_WRITTEN.search(module["title"]), module["title"]
        assert all(step[0] == str(number) for step in steps), module["title"]
        assert steps == sorted(steps) and steps[-1] == f"{number}9", module["title"]
        assert lab(steps[-1]).get("isRecap") is True


CACHES = {"__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache"}


def given_files(folder):
    """Every file in a step's folder, in its subfolders too (a handover pack, decision records), as paths relative to
    the folder, leaving out the tools' caches."""
    return sorted(
        path.relative_to(folder).as_posix()
        for path in folder.rglob("*")
        if path.is_file() and not CACHES & set(path.relative_to(folder).parts)
    )


@pytest.mark.parametrize("step", HANDS_ON)
def test_problem_and_solution_share_their_tests_and_given_files(step):
    problem, solution = EXERCISES / step / "problem", EXERCISES / step / "solution"
    assert given_files(problem) == given_files(solution), step
    for name in given_files(problem):
        if name != "main.py" and name not in LEARNER_DOCUMENTS.get(step, set()):
            assert (problem / name).read_bytes() == (solution / name).read_bytes(), f"{step}: {name}"


PREFIX = "Not implemented: "


def not_implemented_name(function):
    """The name in a body that is only a docstring and `raise NotImplementedError("Not implemented: <name>")`."""
    body = function.body
    if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant):
        body = body[1:]
    if len(body) != 1 or not isinstance(body[0], ast.Raise) or not isinstance(body[0].exc, ast.Call):
        return None
    call = body[0].exc
    if getattr(call.func, "id", None) != "NotImplementedError" or len(call.args) != 1:
        return None
    message = call.args[0].value if isinstance(call.args[0], ast.Constant) else None
    if not isinstance(message, str) or not message.startswith(PREFIX):
        return None
    return message[len(PREFIX) :]


def functions(path):
    return functions_in(path.read_text(encoding="utf-8"))


def starter_function(body):
    return functions_in(f'def done_stages(record):\n    """Doc."""\n    {body}\n')["done_stages"]


def functions_in(source):
    tree = ast.parse(source)
    return {node.name: node for node in ast.walk(tree) if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))}


@pytest.mark.parametrize(
    "body",
    [
        'raise NotImplementedError("done_stages")',
        'raise NotImplementedError("not implemented: done_stages")',
        'raise NotImplementedError("Not implemented:done_stages")',
        'raise ValueError("Not implemented: done_stages")',
        'raise NotImplementedError("Not implemented: done_stages")\n    return []',
    ],
)
def test_a_starter_body_without_the_exact_message_is_not_counted(body):
    assert not_implemented_name(starter_function(body)) is None


def test_the_exact_message_is_counted():
    assert not_implemented_name(starter_function('raise NotImplementedError("Not implemented: done_stages")')) == (
        "done_stages"
    )


def test_every_hands_on_step_lists_its_learner_functions():
    assert sorted(LEARNER_FUNCTIONS) == HANDS_ON


@pytest.mark.parametrize("step", HANDS_ON)
def test_every_learner_function_says_not_implemented_in_the_starter_and_is_written_in_the_solution(step):
    starter = functions(EXERCISES / step / "problem" / "main.py")
    solution = functions(EXERCISES / step / "solution" / "main.py")
    expected = LEARNER_FUNCTIONS[step]
    for name in expected:
        assert name in starter and not_implemented_name(starter[name]) == name, f"{step}: {name} in the starter"
        assert name in solution and not_implemented_name(solution[name]) is None, f"{step}: {name} in the solution"
    raising = {name for name, node in starter.items() if not_implemented_name(node) is not None}
    assert raising == expected, f"{step}: the starter's unwritten functions are {sorted(raising)}"


def test_every_file_in_a_step_is_under_the_size_limit():
    for path in EXERCISES.rglob("*"):
        if path.is_file() and not any(part.startswith((".", "__")) for part in path.relative_to(EXERCISES).parts):
            assert path.stat().st_size < MAX_FILE_BYTES, path.relative_to(ROOT)


def test_no_file_holds_something_that_looks_like_a_real_key():
    for folder in ("course/exercises", "docs", "tests"):
        for path in (ROOT / folder).rglob("*"):
            if path.is_file() and path.suffix in {".py", ".json", ".md", ".ini", ".toml"}:
                assert not KEY_PATTERN.search(path.read_text(encoding="utf-8")), path.relative_to(ROOT)


def reads_a_credential(source):
    """True when the code names a provider credential in any way: os.environ[...], os.environ.get(...), os.getenv(...)
    or a constant. Words in a comment count too, which errs on the side of the notice."""
    return any(name in source for name in CREDENTIAL_NAMES)


@pytest.mark.parametrize(
    "source",
    [
        'os.getenv("ANTHROPIC_API_KEY")',
        'os.environ.get("OPENAI_API_KEY", "")',
        'os.environ["ANTHROPIC_AUTH_TOKEN"]',
        'KEY = "OPENAI_ADMIN_KEY"',
    ],
)
def test_the_credential_check_finds_every_way_of_reading_a_key(source):
    assert reads_a_credential(source)


def test_the_credential_check_lets_other_settings_through():
    assert not reads_a_credential('os.getenv("COURSE_CHAT_MODEL")')


def test_a_step_that_names_a_provider_credential_says_it_can_cost_money():
    for step in HANDS_ON:
        for path in sorted((EXERCISES / step).glob("*/*.py")):
            source = path.read_text(encoding="utf-8")
            if reads_a_credential(source):
                cost = lab(step).get("cost")
                kind = cost.get("kind") if isinstance(cost, dict) else cost
                assert kind == "paid-optional", f"{step}: {path.relative_to(EXERCISES / step)}"


@pytest.mark.parametrize(
    ("step", "name"), [(step, name) for step, names in LEARNER_DOCUMENTS.items() for name in names]
)
def test_a_learner_documents_starter_holds_only_its_title_and_the_solutions_headings(step, name):
    starter = [
        line for line in (EXERCISES / step / "problem" / name).read_text(encoding="utf-8").splitlines() if line.strip()
    ]
    solution = (EXERCISES / step / "solution" / name).read_text(encoding="utf-8").splitlines()
    assert starter and starter[0].startswith("# "), f"{step}: {name} starts with its title"
    assert all(line.startswith("## ") for line in starter[1:]), f"{step}: {name}'s starter holds only headings"
    assert starter[0] == solution[0], f"{step}: {name} has the same title in both"
    assert starter[1:] == [line for line in solution if line.startswith("## ")], f"{step}: {name} has the same headings"


def test_learner_documents_are_the_narrow_exception():
    assert LEARNER_DOCUMENTS == {
        "16": {"discovery-brief.md"},
        "20": {"scope-of-work.md"},
        "50": {"demo-script.md"},
        "70": {"pattern.md"},
        "80": {"discovery-brief.md"},
        "82": {"scope-of-work.md"},
        "86": {"pattern.md", "demo-script.md", "handover/README.md"},
    }


def given_json(step):
    return [path for path in sorted((EXERCISES / step / "problem").glob("*.json"))]


@pytest.mark.parametrize("step", HANDS_ON)
def test_every_given_data_file_says_it_is_invented(step):
    for path in given_json(step):
        if path.name not in RECORDS:
            about = json.loads(path.read_text(encoding="utf-8")).get("_about", "")
            assert about.startswith("Invented"), f"{step}: {path.name} has no _about note that starts 'Invented'"


def names_in(value, keys=("customer", "supplier")):
    """Every (key, name) pair for a customer or a supplier named anywhere in a JSON value."""
    if isinstance(value, dict):
        for key, item in value.items():
            if key in keys and isinstance(item, str):
                yield key, item
            else:
                yield from names_in(item, keys)
    elif isinstance(value, list):
        for item in value:
            yield from names_in(item, keys)


@pytest.mark.parametrize("step", HANDS_ON)
def test_every_customer_and_supplier_is_synthetic(step):
    # Customers are acme-… and suppliers Acme …, exactly: no real business appears in the course's data.
    prefixes = {"customer": "acme-", "supplier": "Acme "}
    for path in given_json(step):
        for key, name in names_in(json.loads(path.read_text(encoding="utf-8"))):
            assert name.startswith(prefixes[key]), f"{step}: {path.name} names the {key} {name!r}"


def test_one_supplier_list_agrees_with_the_signed_golden_set():
    """Step 4.3's supplier list, step 4.5's PAID_IN and the golden set of step 3.2 tell one story."""
    listed = json.loads((EXERCISES / "44" / "solution" / "extractions.json").read_text(encoding="utf-8"))["currencies"]
    paid_in = {entry["supplier"]: tuple(entry["paid_in"]) for entry in listed}
    source = (EXERCISES / "48" / "solution" / "main.py").read_text(encoding="utf-8")
    tree = ast.parse(source)
    build = next(
        ast.literal_eval(node.value)
        for node in tree.body
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", None) == "PAID_IN"
    )
    assert all(paid_in[supplier] == currencies for supplier, currencies in build.items())
    spec = json.loads((EXERCISES / "32" / "solution" / "eval-spec.json").read_text(encoding="utf-8"))
    for case in spec["cases"]:
        currency = case["agreed"].get("currency")
        assert currency is None or currency in paid_in[case["supplier"]], case["id"]


def test_the_pilot_week_the_usage_log_and_the_golden_set_tell_one_story():
    """Step 5.1's week, step 5.2's log and step 3.2's golden set agree: the same week-3 contracts, none that the
    build flagged or sent to a person accepted unchanged, and the full golden set listed."""
    week = json.loads((EXERCISES / "50" / "solution" / "pilot-week.json").read_text(encoding="utf-8"))
    log = json.loads((EXERCISES / "52" / "solution" / "usage-log.json").read_text(encoding="utf-8"))
    spec = json.loads((EXERCISES / "32" / "solution" / "eval-spec.json").read_text(encoding="utf-8"))
    intended = {user["id"] for user in log["intended"]}
    rows = {e["case_id"]: e["kind"] for e in log["events"] if e["week"] == 3 and e["case_id"] and e["user"] in intended}
    contracts = {c["id"]: c for c in week["contracts"]}
    assert set(contracts) == set(rows)
    for case_id, contract in contracts.items():
        if contract["flagged"] or contract["for_person"]:
            assert rows[case_id] != "row_accepted_unchanged", case_id
        if contract["for_person"]:
            assert rows[case_id] == "row_rejected", case_id
    # Step 3.2's draft uses acme-gs-29 twice on purpose; the signed set numbers the second one acme-gs-30.
    signed = list(dict.fromkeys(case["id"] for case in spec["cases"])) + ["acme-gs-30"]
    assert len(signed) == len(spec["cases"])
    assert week["golden_set"] == signed
    assert log["events"] and all(e["kind"] == "opened" for e in log["events"] if e["user"] not in intended)


def function_code(step: str, name: str, side: str = "solution") -> str:
    """A function in a step's `side` ("problem" or "solution"), as its arguments and body without the docstring,
    written by `ast.dump`."""
    tree = ast.parse((EXERCISES / step / side / "main.py").read_text(encoding="utf-8"))
    function = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == name)
    body = function.body
    if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant):
        body = body[1:]
    return ast.dump(function.args) + ast.dump(function.returns) + "".join(ast.dump(node) for node in body)


@pytest.mark.parametrize("side", ["problem", "solution"])
@pytest.mark.parametrize("name", ["unit_rate", "rule_flags"])
def test_step_4_5_gives_step_4_3s_rules_as_they_are(name, side):
    """Both copies of step 4.5's given unit_rate and rule_flags, in the starter and the solution, are step 4.3's
    solution, so a fix to one reaches the other."""
    assert function_code("48", name, side) == function_code("44", name)


def text_files():
    for folder in ("course/exercises", "docs", "tests", "README.md", "AGENTS.md"):
        base = ROOT / folder
        for path in [base] if base.is_file() else base.rglob("*"):
            if (
                path.is_file()
                and path.suffix in {".py", ".json", ".md", ".ini", ".toml"}
                and "__pycache__" not in path.parts
            ):
                yield path


def test_no_text_names_a_course_or_module_planned_or_coming_soon():
    # The wording rule in AGENTS.md: never "planned" or "coming soon"; link the course, module or step instead.
    # The root AGENTS.md and this file state the rule, so they are the only files that may hold the words.
    exempt = {ROOT / "AGENTS.md", ROOT / "tests" / "test_steps.py"}
    for path in text_files():
        if path in exempt:
            continue
        assert not NOT_WRITTEN.search(path.read_text(encoding="utf-8")), path.relative_to(ROOT)
