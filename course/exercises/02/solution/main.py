"""Step 0.2: one prototype, two scores. What the sponsor asked for, and what the contracts team needs.

acme-travel's sponsor asked for "the rates loaded from the supplier contracts". A first prototype does that, and the
demo looks perfect. This step scores the same output twice: against the request, and against the six fields that the
contracts team retypes into the catalogue. Everything here runs offline. Run it with `python main.py`.
"""

import json
from datetime import date
from decimal import Decimal
from pathlib import Path

from pydantic import BaseModel, ConfigDict

HERE = Path(__file__).parent

# The fields the contracts team retypes from each contract into the catalogue, in the catalogue's order. The team
# lead's words, in an interview: "The rate is the easy part. The release date and the cancellation terms are what cost
# us money when we get them wrong." Module 1 finds this list properly, by discovery.
NEEDED_FIELDS = ("nightly_rate", "currency", "season_start", "season_end", "release_days", "cancellation")


class Cancellation(BaseModel):
    """Free cancellation until this many days before arrival, then this share of the stay is charged."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    free_until_days: int
    charge_percent: int


class Terms(BaseModel):
    """The terms of one contract, as the catalogue needs them. None means "not known"."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    nightly_rate: Decimal | None  # per room (or apartment, villa, studio) per night
    currency: str | None
    season_start: date | None
    season_end: date | None
    release_days: int | None  # unsold rooms go back to the supplier this many days before arrival
    cancellation: Cancellation | None


class Contract(BaseModel):
    """One supplier contract, with the reading the contracts team agreed: None where the contract does not say."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    id: str
    supplier: str
    text: str
    agreed: Terms


class Extraction(BaseModel):
    """What a system read from one contract, and the fields it flagged for a person to fill in."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    contract_id: str
    terms: Terms
    flagged: tuple[str, ...] = ()


def show(value: object) -> str:
    """A value as a person reads it: 168.00, 2027-06-01, "free until 21 days, then 50%". Given: nothing to write."""
    if isinstance(value, Decimal):
        return f"{value:.2f}"
    if isinstance(value, date):
        return value.isoformat()
    if isinstance(value, Cancellation):
        return f"free until {value.free_until_days} days, then {value.charge_percent}%"
    return str(value)


def asked_score(contracts: list[Contract], outputs: list[Extraction]) -> float:
    """The score for what the sponsor asked: the share of contracts that have an output with a nightly rate in it.

    Whether the rate is right does not count here: the request was "the rates loaded". No contracts scores 0.0.
    """
    if not contracts:
        return 0.0
    rated = {output.contract_id for output in outputs if output.terms.nightly_rate is not None}
    return sum(contract.id in rated for contract in contracts) / len(contracts)


def field_problem(contract: Contract, output: Extraction, field: str) -> str | None:
    """What is wrong with one field of one output, or None when it is right. See `findings` for the wording."""
    agreed = getattr(contract.agreed, field)
    found = getattr(output.terms, field)
    label = f"{contract.id} {field}"
    if agreed is None:
        if found is not None:
            return f"{label}: not in the contract, but the prototype filled in {show(found)}"
        if field not in output.flagged:
            return f"{label}: not in the contract, and not flagged for a person"
        return None
    if found is None:
        if field in output.flagged:
            return f"{label}: flagged for a person; the agreed reading is {show(agreed)}"
        return f"{label}: missing; the agreed reading is {show(agreed)}"
    if found != agreed:
        return f"{label}: {show(found)}, but the agreed reading is {show(agreed)}"
    if field in output.flagged:
        return f"{label}: {show(found)}, the agreed reading, but flagged for a person"
    return None


def findings(contracts: list[Contract], outputs: list[Extraction]) -> list[str]:
    """Every problem with the outputs, in contract order, then in the order of NEEDED_FIELDS.

    - No output for a contract: "<id>: no output from the prototype"
    - Not in the contract, but a value given: "<id> <field>: not in the contract, but the prototype filled in <value>"
    - Not in the contract, no value, not flagged: "<id> <field>: not in the contract, and not flagged for a person"
    - In the contract, no value, flagged: "<id> <field>: flagged for a person; the agreed reading is <agreed>"
    - In the contract, no value, not flagged: "<id> <field>: missing; the agreed reading is <agreed>"
    - In the contract, a different value: "<id> <field>: <value>, but the agreed reading is <agreed>"
    - In the contract, the agreed value, flagged: "<id> <field>: <value>, the agreed reading, but flagged for a person"

    Values are written with `show`. A field not in the contract is right only when it has no value and is flagged;
    a stated field, only when it has the agreed value and is not flagged.
    An output for a contract that is not in the list is ignored.
    """
    by_id = {output.contract_id: output for output in outputs}
    problems = []
    for contract in contracts:
        output = by_id.get(contract.id)
        if output is None:
            problems.append(f"{contract.id}: no output from the prototype")
            continue
        for field in NEEDED_FIELDS:
            problem = field_problem(contract, output, field)
            if problem is not None:
                problems.append(problem)
    return problems


def needed_score(contracts: list[Contract], outputs: list[Extraction]) -> float:
    """The score for what the contracts team needs: the share of contracts whose output has no finding at all.

    A contract with no output, or with any field that `findings` reports, does not count. No contracts scores 0.0.
    """
    if not contracts:
        return 0.0
    by_id = {output.contract_id: output for output in outputs}
    clean = 0
    for contract in contracts:
        output = by_id.get(contract.id)
        if output is not None and all(field_problem(contract, output, field) is None for field in NEEDED_FIELDS):
            clean += 1
    return clean / len(contracts)


def load_contracts(path: Path = HERE / "contracts.json") -> list[Contract]:
    """The contracts in `contracts.json`. Given: nothing to write."""
    data = json.loads(path.read_text(encoding="utf-8"))
    return [Contract.model_validate(item) for item in data["contracts"]]


def load_outputs(path: Path = HERE / "prototype.json") -> list[Extraction]:
    """The prototype's outputs in `prototype.json`, at most one per contract. Given: nothing to write."""
    data = json.loads(path.read_text(encoding="utf-8"))
    outputs = [Extraction.model_validate(item) for item in data["outputs"]]
    ids = [output.contract_id for output in outputs]
    if len(ids) != len(set(ids)):
        raise ValueError("two outputs for the same contract")
    return outputs


if __name__ == "__main__":
    contracts, outputs = load_contracts(), load_outputs()
    print(f"What the sponsor asked for:   {asked_score(contracts, outputs):.0%} of contracts have a rate")
    print(f"What the contracts team needs: {needed_score(contracts, outputs):.0%} of contracts are right")
    for line in findings(contracts, outputs):
        print(" -", line)
