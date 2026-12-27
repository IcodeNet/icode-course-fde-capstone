"""Step 2.2: risks, data protection and who approves.

The scope of step 2.1 says what is built. This step asks what could go wrong with it, and where its data goes. A
risk register (`risks.json`) scores each risk and names its owner and what is done about it; a data map
(`flows.json`) lists every place the contracts' data goes. The code checks both and writes the questions for the data
protection officer. Run it with `python main.py`.
"""

import json
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

HERE = Path(__file__).parent

STAKEHOLDERS = ("sponsor", "contracts lead", "contracts assistant", "IT lead", "data protection officer")
# The evidence a risk may cite: the checked interview notes of step 1.4, the workflow map and the data sample.
EVIDENCE = frozenset([f"N{n}" for n in range(1, 19) if n != 11] + ["workflow", "sample"])
# A risk's score is likelihood times impact, each from 1 to 5. These are the levels, as acme-travel agrees them.
HIGH, MEDIUM = 12, 6
# A risk and a mitigation each need this many words to say what they are.
MIN_WORDS = 6
# The regions, written exactly as in flows.json: "UK" and "EU" ("United Kingdom" is not "UK"). Inside N18's line:
# contact details going to another company outside these regions with no agreement is a problem. (UK GDPR Art. 28
# needs a contract with any processor, wherever it is: inside these regions too, which is why dpo_questions asks.)
UK_AND_EU = ("UK", "EU")
# Notes about personal data in the contracts (N17) and the rule for sending it out (N18): a risk that cites one is the
# data protection officer's to own.
PERSONAL_DATA_NOTES = ("N17", "N18")
OWN_COMPANY = "acme-travel"


class Risk(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    id: str
    risk: str
    likelihood: int = Field(ge=1, le=5)
    impact: int = Field(ge=1, le=5)
    owner: str
    mitigation: str
    cites: tuple[str, ...]


class Flow(BaseModel):
    """One place the data goes: what, to where, who runs it, where it is held, and the contract in place."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    id: str
    data: str
    to: str
    operator: str
    region: str
    contact_details: bool  # whether the data carries supplier contacts' names or numbers (N17)
    agreement: bool  # whether a data processing agreement with the operator is signed


def level(score: int) -> Literal["high", "medium", "low"]:
    """The level of a score: high from HIGH, medium from MEDIUM, low below. Given: nothing to write."""
    return "high" if score >= HIGH else "medium" if score >= MEDIUM else "low"


def risk_problems(risks: list[Risk]) -> list[str]:
    """Every problem with the register, risk by risk in order, and for each in this order:

    - An id used before: "<id>: the id is used twice"
    - A risk of fewer than MIN_WORDS words: "<id>: say what the risk is in six words or more"
    - An owner that is not on the stakeholder map (an empty one included): "<id>: name an owner from the stakeholder
      map"
    - Otherwise, a risk citing a note in PERSONAL_DATA_NOTES and owned by anyone but the data protection officer:
      "<id>: a risk to personal data is owned by the data protection officer"
    - No cited id in EVIDENCE: "<id>: cites no evidence"
    - A high risk (see `level`) whose mitigation has fewer than MIN_WORDS words: "<id>: a high risk needs a
      mitigation"
    """
    problems: list[str] = []
    seen: set[str] = set()
    for risk in risks:
        if risk.id in seen:
            problems.append(f"{risk.id}: the id is used twice")
        seen.add(risk.id)
        if len(risk.risk.split()) < MIN_WORDS:
            problems.append(f"{risk.id}: say what the risk is in six words or more")
        if risk.owner not in STAKEHOLDERS:
            problems.append(f"{risk.id}: name an owner from the stakeholder map")
        elif set(risk.cites) & set(PERSONAL_DATA_NOTES) and risk.owner != "data protection officer":
            problems.append(f"{risk.id}: a risk to personal data is owned by the data protection officer")
        if not set(risk.cites) & EVIDENCE:
            problems.append(f"{risk.id}: cites no evidence")
        if level(risk.likelihood * risk.impact) == "high" and len(risk.mitigation.split()) < MIN_WORDS:
            problems.append(f"{risk.id}: a high risk needs a mitigation")
    return problems


def ranked(risks: list[Risk]) -> list[str]:
    """The risks, highest score first, ties in id order: "<id> <score> <level>: <risk> (owner: <owner or nobody>)"."""
    order = sorted(risks, key=lambda risk: (-risk.likelihood * risk.impact, risk.id))
    return [
        f"{r.id} {r.likelihood * r.impact} {level(r.likelihood * r.impact)}: {r.risk} (owner: {r.owner or 'nobody'})"
        for r in order
    ]


def data_map_problems(flows: list[Flow]) -> list[str]:
    """Every problem with the data map, flow by flow in order:

    - No region: "<id>: say where the data is held"
    - Contact details going to another company outside UK_AND_EU with no agreement: "<id>: contact details leave the
      UK and the EU with no data processing agreement"
    Another company is any operator but OWN_COMPANY.
    """
    problems: list[str] = []
    for flow in flows:
        if not flow.region.strip():
            problems.append(f"{flow.id}: say where the data is held")
        elif (
            flow.contact_details
            and flow.operator != OWN_COMPANY
            and flow.region not in UK_AND_EU
            and not flow.agreement
        ):
            problems.append(f"{flow.id}: contact details leave the UK and the EU with no data processing agreement")
    return problems


def dpo_questions(flows: list[Flow]) -> list[str]:
    """One question for the data protection officer for each flow that takes contact details to another company:

    "<id>: may <data> with supplier contacts' details go to <operator> in <region>?", with ", under a data processing
    agreement" before the question mark when one is signed. In flow order.
    """
    questions = []
    for flow in flows:
        if flow.contact_details and flow.operator != OWN_COMPANY:
            under = ", under a data processing agreement" if flow.agreement else ""
            where = f"{flow.operator} in {flow.region}{under}"
            questions.append(f"{flow.id}: may {flow.data} with supplier contacts' details go to {where}?")
    return questions


def load_risks(path: Path = HERE / "risks.json") -> list[Risk]:
    """The register in `risks.json`. Given: nothing to write."""
    return [Risk.model_validate(item) for item in json.loads(path.read_text(encoding="utf-8"))["risks"]]


def load_flows(path: Path = HERE / "flows.json") -> list[Flow]:
    """The data map in `flows.json`. Given: nothing to write."""
    return [Flow.model_validate(item) for item in json.loads(path.read_text(encoding="utf-8"))["flows"]]


if __name__ == "__main__":
    risks, flows = load_risks(), load_flows()
    for line in ranked(risks):
        print(line)
    for line in risk_problems(risks) + data_map_problems(flows):
        print("Problem:", line)
    for line in dpo_questions(flows):
        print("For the data protection officer:", line)
