"""Step 8.2: scope and success criteria.

Step 8.1 leaves acme-excursions' brief, signed by the sponsor. This step does Modules 2 and 3 again, faster: you write
the scope of work in `scope-of-work.md`, checked by short checks taken from step 2.1's (given here; the lesson lists
them), and two functions that check the signed evaluation specification for contracts that price per person by age
band. Run it with `python main.py`.
"""

import json
import re
from datetime import date
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Strict

HERE = Path(__file__).parent

STAKEHOLDERS = ("sponsor", "contracts lead", "contracts assistant", "IT lead", "data protection officer")
SIGNER = "contracts lead"
TODAY = date(2027, 2, 19)
# acme-excursions' traps, from step 8.1's profile, and the costly ones a critical case must hold. The profile's fifth
# trap, no currency, is not here: a missing currency is read empty and flagged in step 8.3, and the currency a
# supplier is paid in is a rule in code, as in step 4.3. Step 3.2 asked for two clean and three critical cases in a
# set of thirty; this set of ten asks for one clean case and MIN_CRITICAL critical ones.
TRAPS = ("age bands", "child free", "no cut-off", "cancellation in a sentence")
COSTLY = ("age bands", "no cut-off")
MIN_CASES = 2
MIN_CRITICAL = 2
SCOPE_SECTIONS = ("Goal", "In scope", "Out of scope", "Assumptions")
ITEM = re.compile(r"^- ([SOA])([0-9]+): (.+)$")
CITATION = re.compile(r"\[([^\]]+)\]")
CONFIRMED = re.compile(r"\(confirmed by: ([^)]*)\)")


class Band(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    from_age: int
    to_age: int | None
    price: Decimal


class Cancellation(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    free_until_days: int
    charge_percent: int


class Reading(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    price_bands: tuple[Band, ...]
    currency: str | None
    cut_off_days: int | None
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
    model_config = ConfigDict(extra="forbid", frozen=True)

    customer: str
    # Read strictly: a date is exactly YYYY-MM-DD, and the version a whole number, never text.
    version: Annotated[int, Strict()]
    pass_mark: Decimal
    prepared_on: Annotated[date, Strict()]
    signed_off_by: str | None
    signed_on: Annotated[date, Strict()] | None
    cases: tuple[Case, ...]


def load_spec(path: Path = HERE / "eval-spec.json") -> Spec:
    """The signed specification, its dates and version read strictly from the JSON. Given: nothing to write."""
    data = json.loads(path.read_text(encoding="utf-8"))
    data.pop("_about", None)
    return Spec.model_validate_json(json.dumps(data))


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


def scope_problems(scope: str, brief: str) -> list[str]:
    """Short checks taken from step 2.1's, and only these: four sections, each item with its id, every item in scope
    citing the brief's real problem, two exclusions or more, and every assumption confirmed by a role on the map.
    Given: nothing to write."""
    headings = [line[3:].strip() for line in scope.splitlines() if line.startswith("## ")]
    if headings != list(SCOPE_SECTIONS):
        return [f"the scope's sections are {', '.join(SCOPE_SECTIONS)}, in this order"]
    found = sections(scope)
    real = {
        name.strip()
        for line in sections(brief).get("Real problem", [])
        for g in CITATION.findall(line)
        for name in g.split(",")
    }
    problems = [f"{name}: empty" for name in SCOPE_SECTIONS if not found[name]]
    for section, letter in (("In scope", "S"), ("Out of scope", "O"), ("Assumptions", "A")):
        for line in found[section]:
            match = ITEM.match(line)
            if match is None or match.group(1) != letter:
                problems.append(f"{section}: start each item with an id such as {letter}1:")
                continue
            item = f"{letter}{match.group(2)}"
            cited = {name.strip() for g in CITATION.findall(line) for name in g.split(",")}
            if letter == "S" and not cited & real:
                problems.append(f"{item}: traces to nothing in the real problem")
            confirmer = CONFIRMED.search(line)
            if letter == "A" and (confirmer is None or confirmer.group(1).strip() not in STAKEHOLDERS):
                problems.append(f"{item}: name the role that confirms it")
    if len(found["Out of scope"]) < 2:
        problems.append("Out of scope: name at least two exclusions")
    return problems


def coverage(spec: Spec) -> dict[str, int]:
    """How many cases hold each of TRAPS, in TRAPS order; a trap not in TRAPS is not counted."""
    return {trap: sum(1 for case in spec.cases if trap in case.traps) for trap in TRAPS}


def spec_problems(spec: Spec, today: date = TODAY) -> list[str]:
    """Every problem with the specification, in this order. The rules are step 3.2's, for age bands:

    - Each trap covered by fewer than MIN_CASES cases (`coverage`): "<trap>: covered by <n> cases; it needs 2"
    - No case with no trap: "no clean case"
    - Each case, in order: an id used before: "<id>: the id is used twice"; a trap not in TRAPS: "<id>: <trap> is
      not a trap of acme-excursions"; the reading not agreeing with its traps, each that applies:
      "<id>: age bands without more than one band" or "<id>: more than one band without the age bands trap";
      "<id>: child free without a band priced 0" or "<id>: a band priced 0 without the child free trap";
      "<id>: no cut-off with a cut-off agreed" or "<id>: no cut-off agreed without the no cut-off trap";
      critical without a trap of COSTLY: "<id>: critical without a costly trap"
    - Fewer than MIN_CRITICAL critical cases: "name at least 2 critical cases"
    - A pass mark not above a half, or above 1 (as fractions): "the pass mark must be above a half, and at most 1"
    - Not signed off by SIGNER on a date: "not signed by the contracts lead"; signed before it was prepared: "signed
      before it was prepared" (the same day is fine); prepared or signed after today: "dated after today, <today>"
    """
    problems = [
        f"{trap}: covered by {n} cases; it needs {MIN_CASES}" for trap, n in coverage(spec).items() if n < MIN_CASES
    ]
    if not any(not case.traps for case in spec.cases):
        problems.append("no clean case")
    seen: set[str] = set()
    for case in spec.cases:
        if case.id in seen:
            problems.append(f"{case.id}: the id is used twice")
        seen.add(case.id)
        problems += [f"{case.id}: {trap} is not a trap of acme-excursions" for trap in case.traps if trap not in TRAPS]
        agreed, traps = case.agreed, set(case.traps)
        several = len(agreed.price_bands) > 1
        if "age bands" in traps and not several:
            problems.append(f"{case.id}: age bands without more than one band")
        elif several and "age bands" not in traps:
            problems.append(f"{case.id}: more than one band without the age bands trap")
        free = any(band.price == 0 for band in agreed.price_bands)
        if "child free" in traps and not free:
            problems.append(f"{case.id}: child free without a band priced 0")
        elif free and "child free" not in traps:
            problems.append(f"{case.id}: a band priced 0 without the child free trap")
        if "no cut-off" in traps and agreed.cut_off_days is not None:
            problems.append(f"{case.id}: no cut-off with a cut-off agreed")
        elif agreed.cut_off_days is None and "no cut-off" not in traps:
            problems.append(f"{case.id}: no cut-off agreed without the no cut-off trap")
        if case.critical and not traps & set(COSTLY):
            problems.append(f"{case.id}: critical without a costly trap")
    if sum(1 for case in spec.cases if case.critical) < MIN_CRITICAL:
        problems.append(f"name at least {MIN_CRITICAL} critical cases")
    mark = Fraction(spec.pass_mark)
    if not Fraction(1, 2) < mark <= 1:
        problems.append("the pass mark must be above a half, and at most 1")
    if spec.signed_off_by != SIGNER or spec.signed_on is None:
        problems.append("not signed by the contracts lead")
    elif spec.signed_on < spec.prepared_on:
        problems.append("signed before it was prepared")
    if spec.prepared_on > today or (spec.signed_on is not None and spec.signed_on > today):
        problems.append(f"dated after today, {today.isoformat()}")
    return problems


if __name__ == "__main__":
    scope = (HERE / "scope-of-work.md").read_text(encoding="utf-8")
    brief = (HERE / "discovery-brief.md").read_text(encoding="utf-8")
    spec = load_spec()
    print(", ".join(f"{trap}: {n}" for trap, n in coverage(spec).items()))
    for line in scope_problems(scope, brief) + spec_problems(spec) or ["The scope and the specification are ready."]:
        print(line)
