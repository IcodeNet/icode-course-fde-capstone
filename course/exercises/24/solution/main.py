"""Step 2.3: milestones, acceptance and change control.

The signed scope of step 2.1 says what is built; it does not say in what order, by when, or how each part is
accepted. `plan.json` holds the scope, the draft success criteria that Module 3 signs, the milestones and one change
request. This step checks the milestones, adds up the estimate, and applies a change so that the scope's version and
its sign-off stay honest. Run it with `python main.py`.
"""

import json
import re
from pathlib import Path

from pydantic import BaseModel, ConfigDict

HERE = Path(__file__).parent

STAKEHOLDERS = ("sponsor", "contracts lead", "contracts assistant", "IT lead", "data protection officer")
# A range wider than this many times its low end is a guess, not an estimate: the slice is too big to plan.
WIDEST = 3
# A change's reason needs this many words to say why.
MIN_WORDS = 6


class Scope(BaseModel):
    """A version of the scope: its items by id, who signed it off (None until someone does), and its history."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    version: int
    items: dict[str, str]
    signed_off_by: str | None
    history: tuple[str, ...]


class Milestone(BaseModel):
    """A thin slice of the build: the scope items it delivers, the draft criteria that accept it, and its days."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    id: str
    slice: str
    delivers: tuple[str, ...]
    accepted_by: tuple[str, ...]
    days: tuple[int, int]  # the estimate in working days: low, high


class Change(BaseModel):
    """A change request: items to add and to remove, why, and who asks."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    id: str
    add: dict[str, str]
    remove: tuple[str, ...]
    reason: str
    requested_by: str


class Plan(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    customer: str
    scope: Scope
    criteria: dict[str, str]
    milestones: tuple[Milestone, ...]
    change: Change


def milestone_problems(milestones: tuple[Milestone, ...], scope: Scope, criteria: dict[str, str]) -> list[str]:
    """Every problem with the milestones, milestone by milestone in order, then the scope's coverage.

    For each milestone, in this order:
    - An id used before: "<M>: the id is used twice"
    - A slice with no words: "<M>: describe the slice"
    - Delivers nothing: "<M>: delivers no item in scope"; each id not in the scope: "<M>: <S> is not in the scope"
    - Accepted by nothing: "<M>: accepted by no criterion"; each id not in the criteria: "<M>: <C> is not a draft
      criterion"
    - Low under 1 day, or high under low: "<M>: give the estimate as a range of whole days, low to high"
    - Otherwise, high more than WIDEST times low: "<M>: the range is too wide to plan with; split the slice"
    Then, for each scope item in the scope's order that no milestone delivers: "<S>: no milestone delivers it"
    Then, for each criterion in the criteria's order that no milestone is accepted by: "<C>: no milestone is accepted
    by it"
    """
    problems: list[str] = []
    seen: set[str] = set()
    for milestone in milestones:
        if milestone.id in seen:
            problems.append(f"{milestone.id}: the id is used twice")
        seen.add(milestone.id)
        if not milestone.slice.strip():
            problems.append(f"{milestone.id}: describe the slice")
        if not milestone.delivers:
            problems.append(f"{milestone.id}: delivers no item in scope")
        problems += [
            f"{milestone.id}: {item} is not in the scope" for item in milestone.delivers if item not in scope.items
        ]
        if not milestone.accepted_by:
            problems.append(f"{milestone.id}: accepted by no criterion")
        problems += [
            f"{milestone.id}: {name} is not a draft criterion" for name in milestone.accepted_by if name not in criteria
        ]
        low, high = milestone.days
        if low < 1 or high < low:
            problems.append(f"{milestone.id}: give the estimate as a range of whole days, low to high")
        elif high > WIDEST * low:
            problems.append(f"{milestone.id}: the range is too wide to plan with; split the slice")
    delivered = {item for milestone in milestones for item in milestone.delivers}
    problems += [f"{item}: no milestone delivers it" for item in scope.items if item not in delivered]
    used = {name for milestone in milestones for name in milestone.accepted_by}
    problems += [f"{name}: no milestone is accepted by it" for name in criteria if name not in used]
    return problems


def total_estimate(milestones: tuple[Milestone, ...]) -> tuple[int, int]:
    """The whole plan's estimate in working days: the lows added up, and the highs added up."""
    return sum(m.days[0] for m in milestones), sum(m.days[1] for m in milestones)


def apply_change(scope: Scope, change: Change) -> Scope:
    """A new version of the scope with the change applied. The scope passed in is not changed.

    Refused with ValueError, checked in this order:
    - A reason of fewer than MIN_WORDS words: "<id>: a change needs a reason of six words or more"
    - Requested by a role not on the stakeholder map: "<id>: requested by a role off the stakeholder map"
    - Each id to remove that is not in the scope: "<id>: <S> is not in the scope"
    - Each id to add, in order: in the scope already: "<id>: <S> is already in the scope"; otherwise not "S" and a
      number: "<id>: <S> is not a scope id such as S7"; otherwise text of fewer than MIN_WORDS words: "<id>: <S> needs
      six words or more"
    - Nothing to add or remove: "<id>: changes nothing"
    Otherwise: the version goes up by one; the items lose the removed ones and gain the added ones at the end; the
    sign-off is cleared, because nobody has agreed the new version; and the history gains
    "v<new version>: <id> from the <role>: <reason>".
    """
    if len(change.reason.split()) < MIN_WORDS:
        raise ValueError(f"{change.id}: a change needs a reason of six words or more")
    if change.requested_by not in STAKEHOLDERS:
        raise ValueError(f"{change.id}: requested by a role off the stakeholder map")
    for item in change.remove:
        if item not in scope.items:
            raise ValueError(f"{change.id}: {item} is not in the scope")
    for item, text in change.add.items():
        if item in scope.items:
            raise ValueError(f"{change.id}: {item} is already in the scope")
        if not re.fullmatch(r"S\d+", item):
            raise ValueError(f"{change.id}: {item} is not a scope id such as S7")
        if len(text.split()) < MIN_WORDS:
            raise ValueError(f"{change.id}: {item} needs six words or more")
    if not change.add and not change.remove:
        raise ValueError(f"{change.id}: changes nothing")
    items = {item: text for item, text in scope.items.items() if item not in change.remove}
    items.update(change.add)
    version = scope.version + 1
    entry = f"v{version}: {change.id} from the {change.requested_by}: {change.reason}"
    return Scope(version=version, items=items, signed_off_by=None, history=(*scope.history, entry))


def load(path: Path = HERE / "plan.json") -> Plan:
    """The plan in `plan.json`. Given: nothing to write."""
    data = json.loads(path.read_text(encoding="utf-8"))
    data.pop("_about", None)
    return Plan.model_validate(data)


if __name__ == "__main__":
    plan = load()
    for line in milestone_problems(plan.milestones, plan.scope, plan.criteria) or ["The milestones have no problems."]:
        print(line)
    low, high = total_estimate(plan.milestones)
    print(f"Estimate: {low} to {high} working days")
    changed = apply_change(plan.scope, plan.change)
    print(f"Scope v{changed.version}, signed off by: {changed.signed_off_by or 'nobody yet'}")
    for entry in changed.history:
        print(" -", entry)
