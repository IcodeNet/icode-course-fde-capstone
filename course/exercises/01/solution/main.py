"""Step 0.1: where is the engagement, and what comes next?

An engagement moves through seven stages. Each stage ends with one document (its artefact), and a stage is done only
when the person in the role that owns it has signed that document off. `engagement.json` records where acme-travel's
engagement stands. Everything here runs offline. Run it with `python main.py`.
"""

import importlib.metadata
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from packaging.version import InvalidVersion, Version
from pydantic import BaseModel, ConfigDict

StageName = Literal["discovery", "scope", "criteria", "build", "demo", "handover", "pattern"]


@dataclass(frozen=True)
class Stage:
    """One stage of the engagement: its name, its title, its artefact and the role that signs the artefact off."""

    name: StageName
    title: str
    artefact: str
    signer: str


# The seven stages in order. Each later module of the course builds one of them; Module 8 runs them all again for a
# second customer. The roles are acme-travel's: the sponsor (the head of operations, who pays for the work), the
# contracts lead (who leads the team that will use the system), the service owner (who runs it after handover), and
# the practice lead at the engineer's own firm, who reviews the pattern before other teams reuse it.
STAGES: tuple[Stage, ...] = (
    Stage("discovery", "Discovery", "discovery-brief.md", "sponsor"),
    Stage("scope", "Scope of work", "scope-of-work.md", "sponsor"),
    Stage("criteria", "Success criteria as evals", "eval-spec.json", "contracts lead"),
    Stage("build", "Thin build", "gate-report.json", "contracts lead"),
    Stage("demo", "Executive demo", "decision.md", "sponsor"),
    Stage("handover", "Handover", "handover/README.md", "service owner"),
    Stage("pattern", "Reusable pattern", "pattern.md", "practice lead"),
)


class Artefact(BaseModel):
    """One document the engagement has produced, and who signed it off (None while nobody has)."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    stage: StageName
    signed_off_by: str | None = None


class Engagement(BaseModel):
    """The record of one engagement: the customer and the documents written so far, in any order."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    customer: str
    artefacts: tuple[Artefact, ...] = ()


def done_stages(record: Engagement) -> list[StageName]:
    """The names of the stages that are done, in order.

    A stage is done when an artefact for it is signed off by the stage's own signer. A sign-off by any other role does
    not count. Counting stops at the first stage that is not done: a later stage is not done, however it is signed,
    while an earlier one is open.
    """
    done: list[StageName] = []
    for stage in STAGES:
        if not any(a.stage == stage.name and a.signed_off_by == stage.signer for a in record.artefacts):
            break
        done.append(stage.name)
    return done


def next_action(record: Engagement) -> str:
    """One sentence that says what to do next, for the first stage that is not done.

    - Every stage done: "The engagement is complete: every stage is signed off."
    - No artefact for the stage: "Next: <title>. Write <artefact>."
    - An artefact that nobody has signed off: "Next: <title>. Ask the <signer> to sign off <artefact>."
    - Artefacts signed off only by other roles: "Next: <title>. Ask the <signer> to sign off <artefact>: a sign-off
      by the <role> does not count for this stage." Two or more other roles are sorted and joined with " and the ".
    """
    done = done_stages(record)
    if len(done) == len(STAGES):
        return "The engagement is complete: every stage is signed off."
    stage = STAGES[len(done)]
    mine = [a for a in record.artefacts if a.stage == stage.name]
    if not mine:
        return f"Next: {stage.title}. Write {stage.artefact}."
    ask = f"Next: {stage.title}. Ask the {stage.signer} to sign off {stage.artefact}"
    others = sorted({a.signed_off_by for a in mine if a.signed_off_by is not None})
    if not others:
        return ask + "."
    return f"{ask}: a sign-off by the {' and the '.join(others)} does not count for this stage."


def out_of_order(record: Engagement) -> list[str]:
    """One warning for each later stage that already has an artefact while an earlier stage is open, in stage order.

    The open stage is the first stage that is not done; its own artefacts are not warned about. Each later stage is
    named once, however many artefacts it has: "<artefact> is written while <open title> is open: check it again once
    <open title> is signed off." The open stage's title is written in lower case.
    """
    done = done_stages(record)
    if len(done) == len(STAGES):
        return []
    open_stage = STAGES[len(done)]
    written = {a.stage for a in record.artefacts}
    later = STAGES[len(done) + 1 :]
    title = open_stage.title.lower()
    return [
        f"{stage.artefact} is written while {title} is open: check it again once {title} is signed off."
        for stage in later
        if stage.name in written
    ]


# This computer: the packages the course needs. Given: nothing to write.
NEEDED = {"pydantic": Version("2.14.4"), "packaging": Version("26.4")}


def missing_packages(needed: dict[str, Version] = NEEDED) -> list[str]:
    """One line for each package that is missing or older than needed, saying what to run. Given: nothing to write."""
    problems = []
    for name, oldest in needed.items():
        try:
            if Version(importlib.metadata.version(name)) >= oldest:
                continue
        except (importlib.metadata.PackageNotFoundError, InvalidVersion):
            pass
        problems.append(f"{name} {oldest} or later is needed. Run `npm run setup`.")
    return problems


def load(path: Path) -> Engagement:
    """Read an engagement record from a JSON file. Given: nothing to write."""
    return Engagement.model_validate(json.loads(path.read_text(encoding="utf-8")))


if __name__ == "__main__":
    for line in missing_packages() or ["Ready: every package the course needs is installed."]:
        print(line)
    record = load(Path(__file__).with_name("engagement.json"))
    print(f"{record.customer}: done so far: {', '.join(done_stages(record)) or 'nothing'}")
    print(next_action(record))
    for warning in out_of_order(record):
        print("Warning:", warning)
