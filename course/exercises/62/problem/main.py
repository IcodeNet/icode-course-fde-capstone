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
    raise NotImplementedError("Not implemented: alerts_in")


def runbook_entries(text: str) -> dict[str, Entry]:
    """Each "## <alert>" section of a runbook, in order, as an Entry: its owner from the first line that matches OWNER
    (stripped), or None; and its steps, every line that matches STEP, stripped, in order. Lines outside a section are
    ignored. An alert with two entries is refused, since nobody could tell which to follow: ValueError "<alert>: two
    runbook entries"."""
    raise NotImplementedError("Not implemented: runbook_entries")


def runbook_problems(alerts: list[str], entries: dict[str, Entry]) -> list[str]:
    """Every gap between the code's alerts and the runbook, in this order:

    - Each alert, in order, with no entry: "<alert>: no runbook entry"
    - Each entry, in order, for an alert the code does not raise: "<alert>: an entry for an alert the code never
      raises"
    - Each entry, in order: no steps: "<alert>: no steps"; no owner: "<alert>: no owner"; owned by ENGINEER: "<alert>:
      owned by the forward deployed engineer, who leaves"; an owner not in ROLES: "<alert>: <owner> is not a role at
      acme-travel"
    """
    raise NotImplementedError("Not implemented: runbook_problems")


if __name__ == "__main__":
    alerts = alerts_in((HERE / "service.py").read_text(encoding="utf-8"))
    entries = runbook_entries((HERE / "runbook.md").read_text(encoding="utf-8"))
    print(f"{len(alerts)} alerts in the code: {', '.join(alerts)}")
    for line in runbook_problems(alerts, entries) or [
        "Every alert has an entry with steps and an owner at acme-travel."
    ]:
        print(line)
