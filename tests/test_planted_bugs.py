"""Each lesson's tests catch the mistakes a learner is likely to make.

Every case copies a step's solution, plants one bug in its main.py, runs the step's own tests on the copy and expects
them to fail on a check of their own. A planted bug that the tests do not catch is a gap in the specification.
"""

import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

EXERCISES = Path(__file__).resolve().parents[1] / "course" / "exercises"
# A line of pytest's report for a test that failed on its own check (an assert, pytest.fail or pytest.raises), not
# on an exception from the code: "E   assert ...", "E   AssertionError: ..." or "E   Failed: ...".
CAUGHT = re.compile(r"^E\s+(assert\b|AssertionError\b|Failed:)", re.MULTILINE)

# (step, what the bug is, text in the solution's main.py, the text that replaces it)
PLANTED = [
    (
        "01",
        "a sign-off by any role counts",
        "if not any(a.stage == stage.name and a.signed_off_by == stage.signer for a in record.artefacts):",
        "if not any(a.stage == stage.name and a.signed_off_by is not None for a in record.artefacts):",
    ),
    (
        "01",
        "counting goes on past the first gap",
        "            break\n        done.append(stage.name)",
        "            continue\n        done.append(stage.name)",
    ),
    (
        "01",
        "an artefact that exists counts as done",
        "if not any(a.stage == stage.name and a.signed_off_by == stage.signer for a in record.artefacts):",
        "if not any(a.stage == stage.name for a in record.artefacts):",
    ),
    (
        "01",
        "the wrong signer is not named",
        '    if not others:\n        return ask + "."',
        '    if others or not others:\n        return ask + "."',
    ),
    (
        "01",
        "other roles are not sorted",
        "others = sorted({a.signed_off_by for a in mine if a.signed_off_by is not None})",
        "others = list(dict.fromkeys(a.signed_off_by for a in mine if a.signed_off_by is not None))",
    ),
    (
        "01",
        "the open stage is warned about itself",
        "later = STAGES[len(done) + 1 :]",
        "later = STAGES[len(done) :]",
    ),
    (
        "01",
        "a later stage is warned about once per artefact",
        "        for stage in later\n        if stage.name in written\n    ]",
        "        for stage in later\n        for a in record.artefacts\n        if a.stage == stage.name\n    ]",
    ),
    (
        "02",
        "a wrong rate is counted as not meeting the request",
        "rated = {output.contract_id for output in outputs if output.terms.nightly_rate is not None}",
        "rated = {o.contract_id for o in outputs for c in contracts if o.terms.nightly_rate == c.agreed.nightly_rate}",
    ),
    (
        "02",
        "an output for another contract is counted",
        "return sum(contract.id in rated for contract in contracts) / len(contracts)",
        "return min(1.0, len(rated) / len(contracts))",
    ),
    (
        "02",
        "a guess for a field the contract does not state passes",
        '        if found is not None:\n            return f"{label}: not in the contract, but',
        '        if found is not None and False:\n            return f"{label}: not in the contract, but',
    ),
    (
        "02",
        "a gap that is not flagged passes",
        '        if field not in output.flagged:\n            return f"{label}: not in the contract, and not flagged',
        '        if False:\n            return f"{label}: not in the contract, and not flagged',
    ),
    (
        "02",
        "a stated field that is flagged counts as right",
        '        if field in output.flagged:\n            return f"{label}: flagged for a person;',
        "        if field in output.flagged:\n            return None\n"
        '            return f"{label}: flagged for a person;',
    ),
    (
        "02",
        "a right value that is flagged passes",
        '    if field in output.flagged:\n        return f"{label}: {show(found)}, the agreed reading,',
        '    if False:\n        return f"{label}: {show(found)}, the agreed reading,',
    ),
    (
        "02",
        "money compared as text",
        "    if found != agreed:",
        "    if str(found) != str(agreed):",
    ),
    (
        "02",
        "a contract with no output is skipped",
        '            problems.append(f"{contract.id}: no output from the prototype")\n',
        "",
    ),
    (
        "02",
        "findings sorted by contract id, not in the given order",
        "    for contract in contracts:\n        output = by_id.get(contract.id)\n"
        "        if output is None:\n            problems",
        "    for contract in sorted(contracts, key=lambda c: c.id):\n        output = by_id.get(contract.id)\n"
        "        if output is None:\n            problems",
    ),
    (
        "02",
        "the needed score counts contracts with an output",
        "        if output is not None and all(field_problem(contract, output, field) is None"
        " for field in NEEDED_FIELDS):",
        "        if output is not None:",
    ),
]


@pytest.mark.parametrize(("step", "bug", "old", "new"), PLANTED, ids=[f"{step}: {bug}" for step, bug, _, _ in PLANTED])
def test_the_steps_tests_catch_the_planted_bug(step, bug, old, new, tmp_path):
    copy = tmp_path / step
    shutil.copytree(EXERCISES / step / "solution", copy, ignore=shutil.ignore_patterns("__pycache__", ".*"))
    source = (copy / "main.py").read_text(encoding="utf-8")
    assert source.count(old) == 1, f"the text to replace is not in the solution once: {old!r}"
    (copy / "main.py").write_text(source.replace(old, new), encoding="utf-8")
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "--tb=short"],
        cwd=copy,
        capture_output=True,
        text=True,
        timeout=180,
    )
    assert result.returncode == 1, f"{step}: the tests pass with the bug '{bug}':\n{result.stdout[-2000:]}"
    # Caught means a test's own check failed: an assertion, or pytest.fail and pytest.raises. A test that only
    # crashes on the bug proves nothing about the specification.
    assert CAUGHT.search(result.stdout), f"{step}: the bug '{bug}' only crashes the tests:\n{result.stdout[-2000:]}"
