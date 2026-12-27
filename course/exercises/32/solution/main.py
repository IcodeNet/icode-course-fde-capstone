"""Step 3.2: the golden set and the specification the customer signs.

Step 3.1 leaves criteria a test can measure. A test needs cases: real kinds of contract with the readings the
customer agrees. `eval-spec.json` is acme-travel's evaluation specification: 30 invented contracts (the golden set),
each with its agreed reading, the traps it holds and whether it is critical, plus the pass mark and the contracts
lead's sign-off. This step checks that the specification can be signed: every trap covered, every critical case
testing a costly field, every agreed reading consistent with its traps. Run it with `python main.py`.
"""

import json
from datetime import date
from decimal import Decimal
from pathlib import Path

from pydantic import BaseModel, ConfigDict

HERE = Path(__file__).parent

# The traps of step 1.3, and how many cases each needs, so that one lucky case cannot pass a trap.
TRAPS = ("no_currency", "per_person", "numeric_dates", "no_release", "no_cancellation", "cancellation_in_prose")
MIN_PER_TRAP = 2
# Clean contracts, with no trap, keep the easy case honest too.
MIN_CLEAN = 2
# The traps that make a costly field hard (N4, N5): a critical case holds at least one of them.
COSTLY_TRAPS = ("no_release", "no_cancellation", "cancellation_in_prose")
MIN_CRITICAL = 3
# A trap that means a field is not in the contract, so its agreed reading is empty (step 0.2's rule), and a trap that
# means the field is in the contract, so its agreed reading is stated. The two cancellation traps cannot both hold.
EMPTY_WHEN = {"no_currency": "currency", "no_release": "release_days", "no_cancellation": "cancellation"}
STATED_WHEN = {"cancellation_in_prose": "cancellation"}
EXCLUSIVE = ("no_cancellation", "cancellation_in_prose")
# The day of the engagement this step runs on: no date in the specification is later.
TODAY = date(2027, 1, 22)
# The role that signs the specification: the contracts lead's team lives with the result (step 1.4).
SIGNER = "contracts lead"


class Cancellation(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    free_until_days: int
    charge_percent: int


class Reading(BaseModel):
    """The agreed reading of one contract: None where the contract does not state the field."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    nightly_rate: Decimal | None
    currency: str | None
    season_start: date | None
    season_end: date | None
    release_days: int | None
    cancellation: Cancellation | None


class Case(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    id: str
    supplier: str
    text: str
    traps: tuple[str, ...]
    critical: bool
    agreed: Reading


class Spec(BaseModel):
    """The evaluation specification: its version, the criteria it measures, the pass mark, the sign-off and cases."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    customer: str
    version: int
    criteria: tuple[str, ...]
    pass_mark: float
    prepared_on: date
    signed_off_by: str | None
    signed_on: date | None
    cases: tuple[Case, ...]


def trap_coverage(spec: Spec) -> dict[str, int]:
    """How many cases hold each trap, for every trap in TRAPS order, zero included, then "clean": cases with no trap.

    A trap listed twice in one case counts once for it.
    """
    counts = dict.fromkeys(TRAPS, 0)
    for case in spec.cases:
        for trap in set(case.traps):
            if trap in counts:
                counts[trap] += 1
    counts["clean"] = sum(not case.traps for case in spec.cases)
    return counts


def spec_problems(spec: Spec) -> list[str]:
    """Every problem with the specification: case by case in order, then the specification as a whole.

    For each case, in this order:
    - An id used before: "<case>: the id is used twice"
    - Each trap not in TRAPS: "<case>: <trap> is not a known trap"; each trap listed again: "<case>: <trap> is listed
      twice"
    - Both traps of EXCLUSIVE: "<case>: no_cancellation and cancellation_in_prose cannot both hold"
    - Each trap of EMPTY_WHEN whose field has an agreed reading: "<case>: <trap>, so the agreed <field> is empty"
    - Then each field of EMPTY_WHEN with no agreed reading and without its trap: "<case>: the agreed <field> is
      empty, so mark the trap <trap>"
    - Each trap of STATED_WHEN whose field has no agreed reading: "<case>: <trap>, so the agreed <field> is stated"
    - Critical, with none of COSTLY_TRAPS: "<case>: a critical case holds a trap for a costly field"
    Then:
    - Each trap in TRAPS order with fewer than MIN_PER_TRAP cases: "<trap>: needs at least 2 cases, has <n>"
    - Fewer than MIN_CLEAN clean cases: "clean: needs at least 2 cases, has <n>"
    - Fewer than MIN_CRITICAL critical cases: "the specification needs at least 3 critical cases, has <n>"
    - A pass mark not above 0.5 and at most 1: "the pass mark must be above 0.5 and at most 1"
    - Not signed off by SIGNER on a date: "the specification is signed off by the contracts lead, on a date"
    - Prepared after TODAY: "the specification is prepared after today, <TODAY>"; signed after TODAY: "the
      specification is signed after today, <TODAY>"; signed before it was prepared: "the specification is signed
      before it was prepared"
    """
    problems: list[str] = []
    seen: set[str] = set()
    for case in spec.cases:
        if case.id in seen:
            problems.append(f"{case.id}: the id is used twice")
        seen.add(case.id)
        problems += [f"{case.id}: {trap} is not a known trap" for trap in case.traps if trap not in TRAPS]
        problems += [
            f"{case.id}: {trap} is listed twice" for i, trap in enumerate(case.traps) if trap in case.traps[:i]
        ]
        if set(EXCLUSIVE) <= set(case.traps):
            problems.append(f"{case.id}: no_cancellation and cancellation_in_prose cannot both hold")
        for trap, field in EMPTY_WHEN.items():
            if trap in case.traps and getattr(case.agreed, field) is not None:
                problems.append(f"{case.id}: {trap}, so the agreed {field} is empty")
        for trap, field in EMPTY_WHEN.items():
            if trap not in case.traps and getattr(case.agreed, field) is None:
                problems.append(f"{case.id}: the agreed {field} is empty, so mark the trap {trap}")
        for trap, field in STATED_WHEN.items():
            if trap in case.traps and getattr(case.agreed, field) is None:
                problems.append(f"{case.id}: {trap}, so the agreed {field} is stated")
        if case.critical and not set(case.traps) & set(COSTLY_TRAPS):
            problems.append(f"{case.id}: a critical case holds a trap for a costly field")
    coverage = trap_coverage(spec)
    problems += [
        f"{trap}: needs at least {MIN_PER_TRAP} cases, has {coverage[trap]}"
        for trap in TRAPS
        if coverage[trap] < MIN_PER_TRAP
    ]
    if coverage["clean"] < MIN_CLEAN:
        problems.append(f"clean: needs at least {MIN_CLEAN} cases, has {coverage['clean']}")
    critical = sum(case.critical for case in spec.cases)
    if critical < MIN_CRITICAL:
        problems.append(f"the specification needs at least {MIN_CRITICAL} critical cases, has {critical}")
    if not 0.5 < spec.pass_mark <= 1:
        problems.append("the pass mark must be above 0.5 and at most 1")
    if spec.signed_off_by != SIGNER or spec.signed_on is None:
        problems.append("the specification is signed off by the contracts lead, on a date")
    if spec.prepared_on > TODAY:
        problems.append(f"the specification is prepared after today, {TODAY.isoformat()}")
    if spec.signed_on is not None and spec.signed_on > TODAY:
        problems.append(f"the specification is signed after today, {TODAY.isoformat()}")
    if spec.signed_on is not None and spec.signed_on < spec.prepared_on:
        problems.append("the specification is signed before it was prepared")
    return problems


def load(path: Path = HERE / "eval-spec.json") -> Spec:
    """The specification in `eval-spec.json`. Given: nothing to write."""
    data = json.loads(path.read_text(encoding="utf-8"))
    data.pop("_about", None)
    return Spec.model_validate(data)


if __name__ == "__main__":
    spec = load()
    for trap, count in trap_coverage(spec).items():
        print(f"{trap}: {count} case{'s' * (count != 1)}")
    for line in spec_problems(spec) or ["The specification is ready for the contracts lead to sign."]:
        print(line)
