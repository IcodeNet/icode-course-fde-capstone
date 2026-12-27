"""Step 1.2: the workflow as it really happens.

`workflow.json` holds the contracts team's work on one supplier contract, step by step, as observed in week one: who
does it, in which tool, the minutes each time, how often it happens, which fields are typed by hand, and the step of the
process document it matches, if any. This step turns it into the numbers and gaps a discovery brief needs. Run it with
`python main.py`.
"""

import json
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field

HERE = Path(__file__).parent

# The six fields the catalogue needs from each contract (step 0.2), in the catalogue's order.
NEEDED_FIELDS = ("nightly_rate", "currency", "season_start", "season_end", "release_days", "cancellation")


class Step(BaseModel):
    """One observed step of the work on one contract."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    id: str
    who: str
    tool: str
    action: str
    minutes: Decimal = Field(ge=0)  # each time the step happens
    share: Decimal = Field(ge=0, le=1)  # the fraction of contracts it happens for
    typed: tuple[str, ...] = ()  # fields typed by hand in this step
    documented_as: str | None  # the process document's name for it, or None when the document does not have it
    cites: tuple[str, ...]


class Workflow(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    customer: str
    contracts_per_week: int
    contracts_per_week_cites: tuple[str, ...]
    documented: tuple[str, ...]
    steps: tuple[Step, ...]


def minutes_per_contract(steps: tuple[Step, ...]) -> Decimal:
    """The people's minutes per contract on average: each step's minutes times its share, added up.

    Waiting for someone else does not count: it costs days, not a person's minutes.
    """
    return sum((step.minutes * step.share for step in steps), Decimal(0))


def hours_per_week(steps: tuple[Step, ...], contracts_per_week: int) -> Decimal:
    """The people's hours per week for the contracts that arrive, to one decimal place, halves rounded up."""
    hours = minutes_per_contract(steps) * contracts_per_week / 60
    return hours.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)


def typed_by_hand(steps: tuple[Step, ...]) -> dict[str, list[str]]:
    """For each field typed by hand at least once, the ids of the steps that type it, in step order.

    Fields appear in the order of NEEDED_FIELDS, then any other field in the order first typed.
    """
    found: dict[str, list[str]] = {}
    for step in steps:
        for field in step.typed:
            found.setdefault(field, []).append(step.id)
    known = [field for field in NEEDED_FIELDS if field in found]
    others = [field for field in found if field not in NEEDED_FIELDS]
    return {field: found[field] for field in known + others}


def against_process(workflow: Workflow) -> list[str]:
    """Where the observed work and the process document disagree.

    First, each observed step the document does not have, in step order:
    "Not in the process document: <id> <action> (<who>)".
    Then each documented step that no observed step matches, in the document's order:
    "In the process document, not seen: <name>".
    """
    lines = [
        f"Not in the process document: {step.id} {step.action} ({step.who})"
        for step in workflow.steps
        if step.documented_as is None
    ]
    seen = {step.documented_as for step in workflow.steps}
    lines += [f"In the process document, not seen: {name}" for name in workflow.documented if name not in seen]
    return lines


def load(path: Path = HERE / "workflow.json") -> Workflow:
    """The workflow in `workflow.json`. Given: nothing to write."""
    data = json.loads(path.read_text(encoding="utf-8"))
    data.pop("_about", None)
    return Workflow.model_validate(data)


if __name__ == "__main__":
    workflow = load()
    print(f"{minutes_per_contract(workflow.steps).quantize(Decimal('0.1'))} minutes per contract")
    print(f"{hours_per_week(workflow.steps, workflow.contracts_per_week)} hours a week")
    for field, ids in typed_by_hand(workflow.steps).items():
        print(f"{field}: typed by hand in {', '.join(ids)}")
    for line in against_process(workflow):
        print(line)
