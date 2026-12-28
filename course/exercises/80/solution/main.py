"""Step 8.1: discovery with the starter kit.

Module 7 ends with a pattern and a starter kit. This module uses them, with less guidance, for a second customer:
acme-excursions, an invented activity provider whose supplier contracts price per person by age band. Step 7.2's kit
made the folder; this step starts in it. You write the discovery brief in `discovery-brief.md` from the given notes and
profile, and two functions in the spirit of steps 1.3 and 1.4. Run it with `python main.py`.
"""

import json
import re
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field

HERE = Path(__file__).parent

# The kit's discovery brief template's sections (step 7.2).
SECTIONS = ("Stated problem", "Real problem", "Workflow", "Data", "Constraints", "Owner")
# acme-excursions' stakeholder map: the same roles as acme-travel's.
STAKEHOLDERS = ("sponsor", "contracts lead", "contracts assistant", "IT lead", "data protection officer")
ENGINEER = "forward deployed engineer"
# The tags a brief may cite besides note ids.
OTHER_SOURCES = ("profile",)
LINE = re.compile(r'^- (E[0-9]+) \((opinion|event [0-9]{4}-[0-9]{2}-[0-9]{2})\) "(.+)"$')
CITATION = re.compile(r"\[([^\]]+)\]")


def read_notes(text: str) -> dict[str, str]:
    """Each note's id and kind ("event" or "opinion"), in order. Given: nothing to write."""
    notes: dict[str, str] = {}
    for line in text.splitlines():
        match = LINE.match(line.strip())
        if match:
            notes[match.group(1)] = match.group(2).split()[0]
    return notes


class Profile(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    customer: str
    contracts: int = Field(gt=0)
    traps: dict[str, int]


def load_profile(path: Path = HERE / "profile.json") -> Profile:
    """The profile of 40 contracts. Given: nothing to write."""
    data = json.loads(path.read_text(encoding="utf-8"))
    data.pop("_about", None)
    return Profile.model_validate(data)


def headings(text: str) -> list[str]:
    """Every "## " heading, in order, repeats included. Given: nothing to write."""
    return [line[3:].strip() for line in text.splitlines() if line.startswith("## ")]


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


def cited(line: str) -> list[str]:
    """The ids and tags a line cites in square brackets, in order, each once. Given: nothing to write."""
    found: list[str] = []
    for group in CITATION.findall(line):
        for part in group.split(","):
            name = part.strip()
            if name and name not in found:
                found.append(name)
    return found


def trap_shares(profile: Profile) -> dict[str, int]:
    """Each trap's share of the profile's contracts, as a whole percentage rounded half up, in the profile's order:
    9 of 40 is 22.5%, which is 23."""
    total = Decimal(profile.contracts)
    return {
        trap: int((Decimal(count) * 100 / total).quantize(Decimal(1), rounding=ROUND_HALF_UP))
        for trap, count in profile.traps.items()
    }


def brief_problems(brief: str, notes: dict[str, str], shares: dict[str, int]) -> list[str]:
    """Every problem with a discovery brief, in this order. The rules are step 1.4's, for the second customer:

    - The headings (repeats included) not exactly SECTIONS: "the brief's sections are <SECTIONS joined with ", ">,
      in this order", and nothing else is checked.
    - Each section, in order, with no lines: "<section>: empty"
    - Each cited name, in order of the sections and lines, that is neither a note nor in OTHER_SOURCES, each once:
      "<name>: not a note"
    - Stated problem citing no note: "Stated problem: cites no note"
    - Each line of Real problem, numbered from 1, citing no event: "Real problem, line <n>: cites no event"
    - Each trap of shares whose "<share>%" Data does not hold as a whole number, with no digit, point or minus sign
      just before it ("-55%" is not 55%; "- 55%" is): "Data: does not give the share for <trap>, <share>%"
    - Owner: not exactly one line: "Owner: name one role". The line is read without a leading "- ", as in step 1.4;
      one that is then the engineer: "Owner: the forward deployed engineer leaves; name a role at acme-excursions";
      one not in STAKEHOLDERS: "Owner: <the line read> is not a role at acme-excursions"
    """
    if headings(brief) != list(SECTIONS):
        return [f"the brief's sections are {', '.join(SECTIONS)}, in this order"]
    found = sections(brief)
    problems = [f"{name}: empty" for name in SECTIONS if not found[name]]
    unknown = [
        name
        for section in SECTIONS
        for line in found[section]
        for name in cited(line)
        if name not in notes and name not in OTHER_SOURCES
    ]
    problems += [f"{name}: not a note" for name in dict.fromkeys(unknown)]
    if not any(name in notes for line in found["Stated problem"] for name in cited(line)):
        problems.append("Stated problem: cites no note")
    for number, line in enumerate(found["Real problem"], start=1):
        if not any(notes.get(name) == "event" for name in cited(line)):
            problems.append(f"Real problem, line {number}: cites no event")
    data = " ".join(found["Data"])
    for trap, share in shares.items():
        if not re.search(rf"(?<![-0-9.]){share}%", data):
            problems.append(f"Data: does not give the share for {trap}, {share}%")
    owner = [line.removeprefix("- ") for line in found["Owner"]]
    if len(owner) != 1:
        problems.append("Owner: name one role")
    elif owner[0] == ENGINEER:
        problems.append("Owner: the forward deployed engineer leaves; name a role at acme-excursions")
    elif owner[0] not in STAKEHOLDERS:
        problems.append(f"Owner: {owner[0]} is not a role at acme-excursions")
    return problems


if __name__ == "__main__":
    notes = read_notes((HERE / "interviews.md").read_text(encoding="utf-8"))
    shares = trap_shares(load_profile())
    print(", ".join(f"{trap} {share}%" for trap, share in shares.items()))
    brief = (HERE / "discovery-brief.md").read_text(encoding="utf-8")
    for line in brief_problems(brief, notes, shares) or ["The brief is ready for the sponsor."]:
        print(line)
