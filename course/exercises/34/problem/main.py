"""Step 3.3: the scorer the build is judged by.

Step 3.2 leaves a specification the contracts lead signs: a golden set, critical cases and a pass mark. A
specification decides nothing until something scores a build against it. `outputs.json` holds build v0.3's readings
of the ten cases in `eval-spec.json`. This step scores them, applies the gate (the pass mark, every critical case, a
signed specification of the right version) and writes the result so the contracts lead can read it. Run it with
`python main.py`.
"""

import json
from datetime import date
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

from pydantic import BaseModel, ConfigDict, StrictInt

HERE = Path(__file__).parent

FIELDS = ("nightly_rate", "currency", "season_start", "season_end", "release_days", "cancellation")
# Step 3.2's rules: the contracts lead signs the specification, on a date, not before it was prepared, and no date
# is after the day of the engagement.
SIGNER = "contracts lead"
TODAY = date(2027, 1, 22)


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


class Output(BaseModel):
    """What the build read from one case, and the fields it flagged for a person."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    case_id: str
    terms: Reading
    flagged: tuple[str, ...] = ()


class Run(BaseModel):
    """One run of a build over the golden set, with the specification version it was scored against."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    customer: str
    build: str
    spec_version: StrictInt  # a whole number: "2" or 1.5 is refused
    outputs: tuple[Output, ...]


class Gate(BaseModel):
    """The gate's result: passed only when there are no reasons."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    passed: bool
    cases_passed: int
    cases: int
    reasons: tuple[str, ...]


def field_ok(agreed: object, found: object, flagged: bool) -> bool:
    """Step 0.2's rule for one field: a stated field has its agreed value and is not flagged; a field the contract
    does not state is empty and flagged. Given: nothing to write."""
    if agreed is None:
        return found is None and flagged
    return found == agreed and not flagged


def failed_fields(case: Case, output: Output | None) -> list[str]:
    """The fields of one case that fail, in FIELDS order; ["no output"] when there is no output. Empty: it passes."""
    raise NotImplementedError("Not implemented: failed_fields")


def percent(part: int, whole: int) -> int:
    """A whole percentage, halves rounded up; 0 when whole is 0. Given: nothing to write."""
    return (200 * part + whole) // (2 * whole) if whole else 0


def gate(spec: Spec, run: Run) -> Gate:
    """Score a run against a specification and apply the gate. The reasons, in this order:

    - Not signed off by SIGNER on a date: "the specification is not signed off by the contracts lead on a date"
    - Signed before it was prepared: "the specification is signed before it was prepared"
    - Prepared or signed after TODAY: "the specification is dated after today, <TODAY>"
    - A pass mark not above 0.5 and at most 1: "the pass mark must be above 0.5 and at most 1"
    - No critical case: "the specification has no critical case"
    - Each case id listed again, in case order: "the specification lists <id> twice"
    - A run for another customer: "the run is for <run customer>; the specification is for <customer>"
    - A run scored against another version: "the run used version <n> of the specification; it is version <m>"
    - Each output id given again, in run order: "the run gives <id> twice"
    - With a valid pass mark only, fewer cases passed than it asks (compared exactly, as fractions): "<passed> of
      <cases> cases pass (<percent>%), below the pass mark of <mark percent>%". An invalid pass mark has its own
      reason above, and is neither compared nor written.
    - Each critical case that fails, in case order, a case listed twice included: "critical case <id> fails:
      <fields, joined with ", ">"
    Outputs are matched to cases by id, the first output for an id counting; an output for no case is ignored.
    `percent` writes the percentages, and the pass mark's percentage is rounded to a whole number.
    """
    raise NotImplementedError("Not implemented: gate")


def report(result: Gate, build: str) -> list[str]:
    """The gate's result for the contracts lead: a first line, then one line per reason, each starting "- ".

    First line: "<build>: PASSED, <passed> of <cases> cases (<percent>%)" or the same with BLOCKED.
    """
    raise NotImplementedError("Not implemented: report")


def load_spec(path: Path = HERE / "eval-spec.json") -> Spec:
    """The signed specification. Given: nothing to write."""
    data = json.loads(path.read_text(encoding="utf-8"))
    data.pop("_about", None)
    return Spec.model_validate(data)


def load_run(path: Path = HERE / "outputs.json") -> Run:
    """Build v0.3's run. Given: nothing to write."""
    data = json.loads(path.read_text(encoding="utf-8"))
    data.pop("_about", None)
    return Run.model_validate(data)


if __name__ == "__main__":
    run = load_run()
    for line in report(gate(load_spec(), run), run.build):
        print(line)
