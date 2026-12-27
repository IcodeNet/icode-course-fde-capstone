"""Step 5.2: the adoption funnel from the usage log.

Module 4 leaves a build the contracts lead accepted, and a pilot: the contracts team uses it for three weeks. A gate
score says the build reads contracts well; it does not say anyone uses it. This step reads the log the build writes
(who did what, in which week) and turns it into the adoption funnel, the biggest drop in it, and the hours a week the
team saves against the baseline of step 1.2. Run it with `python main.py`.
"""

import json
from decimal import ROUND_HALF_UP, Decimal
from itertools import pairwise
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, StrictInt, model_validator

HERE = Path(__file__).parent

# Step 1.2's baseline: one contract typed by hand takes 23.3 minutes (23.30), and 30 contracts arrive a week (11.7
# hours). It counts the whole team's time on a contract, so an accepted or edited row's minutes do too; a rejected
# row's minutes are only the time in the tool before rejecting it, since the hand typing that follows saves nothing.
BASELINE_MINUTES = Decimal("23.30")
CONTRACTS_PER_WEEK = 30
# The funnel's stages, in order: each keeps some of the people of the stage before it.
STAGES = ("intended", "tried", "came back", "relied on it")
# What the log records. "opened": the review screen was opened. The three row events are a person's decision on one
# proposed catalogue row: accepted as proposed, edited before accepting, or rejected and typed by hand instead.
KINDS = ("opened", "row_accepted_unchanged", "row_edited", "row_rejected")


class User(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    id: str
    role: str


class Event(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    user: str
    week: StrictInt = Field(ge=1)
    kind: Literal["opened", "row_accepted_unchanged", "row_edited", "row_rejected"]
    case_id: str | None
    minutes: Decimal | None

    @model_validator(mode="after")
    def minutes_go_with_rows(self) -> "Event":
        """A row event has its minutes and its contract; "opened" has neither."""
        row = self.kind != "opened"
        if row != (self.minutes is not None) or row != (self.case_id is not None):
            raise ValueError(f"{self.kind}: a row event has minutes and a case id, and opened has neither")
        return self


class UsageLog(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    customer: str
    intended: tuple[User, ...]
    events: tuple[Event, ...]


def load_log(path: Path = HERE / "usage-log.json") -> UsageLog:
    """The pilot's usage log. Given: nothing to write."""
    data = json.loads(path.read_text(encoding="utf-8"))
    data.pop("_about", None)
    return UsageLog.model_validate(data)


def funnel(log: UsageLog, this_week: int) -> dict[str, int]:
    """The adoption funnel at the end of this_week: how many people reached each of STAGES, as a dict in that order.

    Only the intended users count, and only events in this_week or before it.
    - intended: the intended users.
    - tried: those with any event.
    - came back: those who tried it with events in at least two different weeks.
    - relied on it: those who came back with a "row_accepted_unchanged" event in this_week.
    """
    raise NotImplementedError("Not implemented: funnel")


def biggest_drop(counts: dict[str, int]) -> str:
    """The step of the funnel that loses the most people, in words.

    "<stage> to <next stage>: <lost> of <stage's count> people lost", for the pair of neighbouring STAGES with the
    largest number lost; on a tie, the earlier pair. "no one is lost" when no pair loses anyone.
    """
    raise NotImplementedError("Not implemented: biggest_drop")


def hours_saved(log: UsageLog, this_week: int) -> Decimal:
    """The hours the intended users saved in this_week against BASELINE_MINUTES a contract, to one decimal place.

    Each row event of an intended user in this_week: accepted unchanged or edited saves BASELINE_MINUTES less the
    minutes it took; rejected costs its minutes (the time in the tool before rejecting it), because the contract is
    then typed by hand as before, which saves nothing. "opened" saves
    nothing. Minutes add up exactly; the hours are rounded half up at the end.
    """
    raise NotImplementedError("Not implemented: hours_saved")


if __name__ == "__main__":
    log = load_log()
    counts = funnel(log, 3)
    print(", ".join(f"{stage}: {count}" for stage, count in counts.items()))
    print(f"biggest drop: {biggest_drop(counts)}")
    baseline = (BASELINE_MINUTES * CONTRACTS_PER_WEEK / 60).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
    print(f"week 3: {hours_saved(log, 3)} of {baseline} hours a week saved")
