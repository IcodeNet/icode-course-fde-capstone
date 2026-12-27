"""Step 6.2: a runbook entry for every alert.

Step 6.1 checks that the handover pack has a runbook. A runbook can exist and still fail on the night: an alert the
code raises with no entry, an entry for an alert that was renamed months ago, an entry with no steps or no owner. This
step reads the alerts from the service's own code, `service.py`, reads the entries from `runbook.md`, and checks that
they match both ways. Run it with `python main.py`.
"""

import ast
import re
from pathlib import Path

from pydantic import BaseModel, ConfigDict

HERE = Path(__file__).parent

# The roles at acme-travel (step 1.1's stakeholder map, and the service owner of step 0.1).
ROLES = ("sponsor", "contracts lead", "contracts assistant", "IT lead", "data protection officer", "service owner")
ENGINEER = "forward deployed engineer"
OWNER = re.compile(r"^Owner: (.+)$")
STEP = re.compile(r"^[0-9]+\. \S")


class Entry(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    owner: str | None
    steps: tuple[str, ...]


def alerts_in(source: str) -> list[str]:
    """The name of every alert the code raises, in the order they first appear, each once.

    An alert is a call to a function named `alert` (`alert(...)`, or `something.alert(...)`). Its name is its first
    argument, which must be written out as a string. A call whose first argument is anything else (a variable, an
    f-string, no argument) raises ValueError: "line <n>: an alert whose name is not written out", for the first one.
    """
    names: list[str] = []
    calls = [node for node in ast.walk(ast.parse(source)) if isinstance(node, ast.Call)]
    for call in sorted(calls, key=lambda node: (node.lineno, node.col_offset)):
        func = call.func
        name = func.id if isinstance(func, ast.Name) else func.attr if isinstance(func, ast.Attribute) else None
        if name != "alert":
            continue
        first = call.args[0] if call.args else None
        if not (isinstance(first, ast.Constant) and isinstance(first.value, str)):
            raise ValueError(f"line {call.lineno}: an alert whose name is not written out")
        if first.value not in names:
            names.append(first.value)
    return names


def runbook_entries(text: str) -> dict[str, Entry]:
    """Each "## <alert>" section of a runbook, in order, as an Entry: its owner from the first line that matches OWNER
    (stripped), or None; and its steps, every line that matches STEP, stripped, in order. Lines outside a section are
    ignored. An alert with two entries is refused, since nobody could tell which to follow: ValueError "<alert>: two
    runbook entries"."""
    entries: dict[str, Entry] = {}
    current: str | None = None
    owner: str | None = None
    steps: list[str] = []
    for line in [*text.splitlines(), "## "]:
        stripped = line.strip()
        if line.startswith("## "):
            if current is not None:
                entries[current] = Entry(owner=owner, steps=tuple(steps))
            current, owner, steps = line[3:].strip() or None, None, []
            if current in entries:
                raise ValueError(f"{current}: two runbook entries")
        elif current is not None:
            match = OWNER.match(stripped)
            if match and owner is None:
                owner = match.group(1).strip()
            elif STEP.match(stripped):
                steps.append(stripped)
    return entries


def runbook_problems(alerts: list[str], entries: dict[str, Entry]) -> list[str]:
    """Every gap between the code's alerts and the runbook, in this order:

    - Each alert, in order, with no entry: "<alert>: no runbook entry"
    - Each entry, in order, for an alert the code does not raise: "<alert>: an entry for an alert the code never
      raises"
    - Each entry, in order: no steps: "<alert>: no steps"; no owner: "<alert>: no owner"; owned by ENGINEER: "<alert>:
      owned by the forward deployed engineer, who leaves"; an owner not in ROLES: "<alert>: <owner> is not a role at
      acme-travel"
    """
    problems = [f"{alert}: no runbook entry" for alert in alerts if alert not in entries]
    problems += [f"{name}: an entry for an alert the code never raises" for name in entries if name not in alerts]
    for name, entry in entries.items():
        if not entry.steps:
            problems.append(f"{name}: no steps")
        if entry.owner is None:
            problems.append(f"{name}: no owner")
        elif entry.owner == ENGINEER:
            problems.append(f"{name}: owned by the {ENGINEER}, who leaves")
        elif entry.owner not in ROLES:
            problems.append(f"{name}: {entry.owner} is not a role at acme-travel")
    return problems


if __name__ == "__main__":
    alerts = alerts_in((HERE / "service.py").read_text(encoding="utf-8"))
    entries = runbook_entries((HERE / "runbook.md").read_text(encoding="utf-8"))
    print(f"{len(alerts)} alerts in the code: {', '.join(alerts)}")
    for line in runbook_problems(alerts, entries) or [
        "Every alert has an entry with steps and an owner at acme-travel."
    ]:
        print(line)
