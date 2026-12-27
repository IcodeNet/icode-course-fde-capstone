"""Step 6.3: decision records and the shadow week.

Steps 6.1 and 6.2 leave a complete pack and a runbook that matches the code. Two things still go wrong after the
engineer leaves: the next engineer undoes a choice they do not understand, and the first real alert is answered by
someone who has only read about it. Decision records answer the first: what was chosen, why, and what was given up.
The shadow week answers the second: for five working days the alerts' owners answer every alert while the engineer
watches. When both hold, the service owner accepts the handover, which closes the stage. Run it with `python main.py`.
"""

import json
import re
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field, StrictBool, StrictInt

HERE = Path(__file__).parent

SECTIONS = ("Chosen", "Why", "Given up")
# A section needs this many words to say something a reader can check.
MIN_WORDS = 6
STATUS = re.compile(r"^Status: (accepted|superseded by [0-9]{4})$")
# Words that say a choice cost nothing: every real choice gives something up.
NOTHING = re.compile(r"\b(nothing|none|no downside|n/a)\b", re.IGNORECASE)
SHADOW_DAYS = 5
# In the last two days of the shadow week the engineer only watches.
HANDS_OFF_DAYS = 2
ENGINEER = "forward deployed engineer"
ACCEPTOR = "service owner"
OWNER = re.compile(r"^Owner: (.+)$")


class Event(BaseModel):
    """One alert in the shadow week: who answered it, whether the engineer stepped in, and whether the runbook's entry
    was followed as written (and, when it was not, whether the entry was fixed)."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    day: StrictInt = Field(ge=1)
    alert: str
    handled_by: str
    engineer_stepped_in: StrictBool
    runbook_followed: StrictBool
    entry_fixed: StrictBool


class ShadowWeek(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    customer: str
    days: tuple[int, ...]
    events: tuple[Event, ...]


def load_week(path: Path = HERE / "shadow-week.json") -> ShadowWeek:
    """The shadow week's log. Given: nothing to write."""
    data = json.loads(path.read_text(encoding="utf-8"))
    data.pop("_about", None)
    return ShadowWeek.model_validate(data)


def runbook_owners(text: str) -> dict[str, str]:
    """Each runbook entry's alert and its owner (step 6.2), in order. An alert with two entries is refused, as step
    6.2 refuses it: ValueError "<alert>: two runbook entries". Given: nothing to write."""
    owners: dict[str, str] = {}
    seen: set[str] = set()
    current: str | None = None
    for line in text.splitlines():
        if line.startswith("## "):
            current = line[3:].strip()
            if current in seen:
                raise ValueError(f"{current}: two runbook entries")
            seen.add(current)
        elif current is not None and current not in owners and (match := OWNER.match(line.strip())):
            owners[current] = match.group(1).strip()
    return owners


def sections(text: str) -> dict[str, list[str]]:
    """Each "## " section, with its lines stripped and blank lines left out. Given: nothing to write."""
    found: dict[str, list[str]] = {}
    current: list[str] | None = None
    for line in text.splitlines():
        if line.startswith("## "):
            current = found.setdefault(line[3:].strip(), [])
        elif current is not None and line.strip():
            current.append(line.strip())
    return found


def record_problems(name: str, text: str) -> list[str]:
    """Every problem with one decision record, named by its file name, in this order:

    - The first non-blank line not "# <title>": "<name>: no title"
    - No line that matches STATUS: "<name>: no status, such as Status: accepted"
    - Each of SECTIONS, in order: given more than once: "<name>: section '<section>' appears twice"; absent:
      "<name>: no section '<section>'"; fewer than MIN_WORDS words: "<name>: '<section>' says too little"
    - "Given up", when it is there, matching NOTHING: "<name>: every choice gives something up"
    """
    raise NotImplementedError("Not implemented: record_problems")


def shadow_problems(week: ShadowWeek, owners: dict[str, str]) -> list[str]:
    """Every problem with a shadow week, against the runbook's owners, in this order:

    - Fewer than SHADOW_DAYS different days: "the shadow week lasts <n> days; it needs 5"
    - Each event, in order, as "day <day>, <alert>: ...":
      - a day that is not one of the week's days: "... not a day of the shadow week", and nothing else for that event
      - an alert the runbook does not hold: "... not an alert in the runbook", and nothing else for that event
      - answered by ENGINEER: "... answered by the forward deployed engineer"; otherwise by anyone but the alert's
        owner: "... answered by the <role>, not its owner, the <owner>"
      - the engineer stepped in on one of the last HANDS_OFF_DAYS days of the week: "... the engineer stepped in
        during the hands-off days"
      - the runbook not followed and its entry not fixed: "... the runbook was not followed and its entry is not
        fixed"
    - No alert on a hands-off day answered by its owner with the engineer only watching: "no alert was answered alone
      on the hands-off days"
    - Each owner of the runbook, in the runbook's order and each once, who answered no alert alone (as its owner,
      with the engineer not stepping in): "the <owner> answered no alert alone in the shadow week"
    """
    raise NotImplementedError("Not implemented: shadow_problems")


def accept_handover(problems: list[str], role: str) -> dict[str, str]:
    """The handover stage's artefact, signed off, as step 0.1 records it: {"stage": "handover", "signed_off_by":
    role}.

    Refused with ValueError, in this order: a role other than ACCEPTOR: "only the service owner accepts the handover";
    any problems (from the pack, the records and the shadow week): "the handover cannot be accepted: <the problems
    joined with "; ">".
    """
    raise NotImplementedError("Not implemented: accept_handover")


if __name__ == "__main__":
    owners = runbook_owners((HERE / "runbook.md").read_text(encoding="utf-8"))
    problems: list[str] = []
    for path in sorted((HERE / "decisions").glob("*.md")):
        problems += record_problems(path.name, path.read_text(encoding="utf-8"))
    problems += shadow_problems(load_week(), owners)
    for line in problems:
        print(line)
    try:
        print(accept_handover(problems, ACCEPTOR))
    except ValueError as refused:
        print(refused)
