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
    if output is None:
        return ["no output"]
    return [
        field
        for field in FIELDS
        if not field_ok(getattr(case.agreed, field), getattr(output.terms, field), field in output.flagged)
    ]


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
    reasons: list[str] = []
    if spec.signed_off_by != SIGNER or spec.signed_on is None:
        reasons.append("the specification is not signed off by the contracts lead on a date")
    if spec.signed_on is not None and spec.signed_on < spec.prepared_on:
        reasons.append("the specification is signed before it was prepared")
    if spec.prepared_on > TODAY or (spec.signed_on is not None and spec.signed_on > TODAY):
        reasons.append(f"the specification is dated after today, {TODAY.isoformat()}")
    valid_mark = 0.5 < spec.pass_mark <= 1
    if not valid_mark:
        reasons.append("the pass mark must be above 0.5 and at most 1")
    if not any(case.critical for case in spec.cases):
        reasons.append("the specification has no critical case")
    ids = [case.id for case in spec.cases]
    reasons += [f"the specification lists {cid} twice" for i, cid in enumerate(ids) if cid in ids[:i]]
    if run.customer != spec.customer:
        reasons.append(f"the run is for {run.customer}; the specification is for {spec.customer}")
    if run.spec_version != spec.version:
        reasons.append(f"the run used version {run.spec_version} of the specification; it is version {spec.version}")
    given = [output.case_id for output in run.outputs]
    reasons += [f"the run gives {cid} twice" for i, cid in enumerate(given) if cid in given[:i]]
    by_id: dict[str, Output] = {}
    for output in run.outputs:
        by_id.setdefault(output.case_id, output)
    failures = [(case, failed_fields(case, by_id.get(case.id))) for case in spec.cases]
    passed = sum(not fields for _, fields in failures)
    total = len(spec.cases)
    if valid_mark and (total == 0 or Fraction(passed, total) < Fraction(str(spec.pass_mark))):
        mark = round(spec.pass_mark * 100)
        reasons.append(f"{passed} of {total} cases pass ({percent(passed, total)}%), below the pass mark of {mark}%")
    reasons += [
        f"critical case {case.id} fails: {', '.join(fields)}" for case, fields in failures if case.critical and fields
    ]
    return Gate(passed=not reasons, cases_passed=passed, cases=total, reasons=tuple(reasons))


def report(result: Gate, build: str) -> list[str]:
    """The gate's result for the contracts lead: a first line, then one line per reason, each starting "- ".

    First line: "<build>: PASSED, <passed> of <cases> cases (<percent>%)" or the same with BLOCKED.
    """
    verdict = "PASSED" if result.passed else "BLOCKED"
    share = percent(result.cases_passed, result.cases)
    first = f"{build}: {verdict}, {result.cases_passed} of {result.cases} cases ({share}%)"
    return [first, *[f"- {reason}" for reason in result.reasons]]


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
