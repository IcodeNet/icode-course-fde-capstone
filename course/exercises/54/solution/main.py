"""Step 5.3: the one-page executive summary.

Steps 5.1 and 5.2 leave a demo script and the adoption funnel. The demo lasts twenty minutes; the sponsor's decision
travels further, to people who were not in the room, as one page. This step writes that page from the evidence (the
gate report, the failure shown on purpose, the funnel and the hours saved) and checks any version of it, including
one edited by hand: one page, every number from the evidence with its source, and one decision asked for. Run it with
`python main.py`.
"""

import json
import re
from decimal import Decimal
from pathlib import Path

from pydantic import BaseModel, ConfigDict

HERE = Path(__file__).parent

SECTIONS = ("Outcome", "Today's score", "The failure we showed", "Adoption", "Decision needed")
# The sources a line may cite, in square brackets.
SOURCES = ("[gate report]", "[usage log]", "[baseline]")
# One page, in words: what fits on a page with headings and space around them.
PAGE_WORDS = 300
# Ids and build labels hold digits that are not numbers a reader weighs, so they are left out of the numbers.
IDS = re.compile(r"\bacme-[a-z]+-[0-9]+\b|\bv[0-9]+(?:\.[0-9]+)*\b")
NUMBER = re.compile(r"[0-9]+(?:\.[0-9]+)?")


class Gate(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    build: str
    cases_passed: int
    cases: int
    pass_mark_percent: int
    accepted_by: str


class Failure(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    case_id: str
    what_happens: str


class Evidence(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    customer: str
    system: str
    week: int
    outcome: str
    gate: Gate
    failure: Failure
    funnel: dict[str, int]
    biggest_drop: str
    hours_saved: str
    baseline_hours: str
    decision: str
    decider: str


def load_evidence(path: Path = HERE / "evidence.json") -> Evidence:
    """The summary's evidence. Given: nothing to write."""
    data = json.loads(path.read_text(encoding="utf-8"))
    data.pop("_about", None)
    return Evidence.model_validate(data)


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


def numbers_in(text: str) -> list[Decimal]:
    """Every number in a text, in order, as a Decimal, after the ids and build labels (IDS) are taken out. "90%" is
    90, "4.5" is 4.5, and a number written twice is given twice."""
    return [Decimal(found) for found in NUMBER.findall(IDS.sub(" ", text))]


def summary(evidence: Evidence) -> str:
    """The one-page summary, exactly these lines, with a blank line after the title and after each section:

    # <customer>: <system>, week <week> of the pilot
    ## Outcome
    <outcome>
    ## Today's score
    - Build <build> passes <passed> of <cases> cases of the signed golden set, against a pass mark of <percent>%.
      [gate report]
    - The <accepted_by> accepted it on its gate report.
    ## The failure we showed
    - <case_id>: <what_happens>
    ## Adoption
    - <intended> intended, <tried> tried, <came back> came back, <relied on it> relied on it. [usage log]
    - The biggest drop: <biggest_drop>. [usage log]
    - <hours_saved> of <baseline_hours> hours a week saved against typing contracts by hand. [usage log] [baseline]
    ## Decision needed
    - <decision>

    The score's line is one line; it is wrapped here only to fit. The funnel's counts are read by the names of the
    stages ("intended", "tried", "came back", "relied on it").
    """
    gate, funnel = evidence.gate, evidence.funnel
    parts = [
        f"# {evidence.customer}: {evidence.system}, week {evidence.week} of the pilot",
        f"## Outcome\n{evidence.outcome}",
        "## Today's score\n"
        f"- Build {gate.build} passes {gate.cases_passed} of {gate.cases} cases of the signed golden set, against a "
        f"pass mark of {gate.pass_mark_percent}%. [gate report]\n"
        f"- The {gate.accepted_by} accepted it on its gate report.",
        f"## The failure we showed\n- {evidence.failure.case_id}: {evidence.failure.what_happens}",
        "## Adoption\n"
        f"- {funnel['intended']} intended, {funnel['tried']} tried, {funnel['came back']} came back, "
        f"{funnel['relied on it']} relied on it. [usage log]\n"
        f"- The biggest drop: {evidence.biggest_drop}. [usage log]\n"
        f"- {evidence.hours_saved} of {evidence.baseline_hours} hours a week saved against typing contracts by hand. "
        "[usage log] [baseline]",
        f"## Decision needed\n- {evidence.decision}",
    ]
    return "\n\n".join(parts) + "\n"


def summary_problems(text: str, evidence: Evidence) -> list[str]:
    """Every problem with a summary, in this order.

    - The sections not exactly SECTIONS, in order: "the summary's sections are <SECTIONS joined with ", ">, in this
      order", and nothing else is checked.
    - More than PAGE_WORDS words in the whole text: "the summary is <count> words; one page is 300".
    - Each number of the text (`numbers_in`) that is not a number of the evidence (`numbers_in` over the evidence
      as JSON, `model_dump(mode="json")`), each once, in the order of first use: "<number> is not in the evidence".
    - Each line of a section that holds a number and none of SOURCES: "a number with no source: <line>".
    - Today's score without "<passed> of <cases>": "Today's score: does not give <passed> of <cases>".
    - The failure we showed without the failure's case id: "The failure we showed: does not name <case id>".
    - Adoption without "<hours_saved> of <baseline_hours> hours": "Adoption: does not give the hours saved, <hours
      saved> of <baseline_hours>".
    - Decision needed: not exactly one "?": "Decision needed: ask for one decision"; without the decider: "Decision
      needed: does not say who decides: the <decider>".
    """
    found = sections(text)
    if list(found) != list(SECTIONS):
        return [f"the summary's sections are {', '.join(SECTIONS)}, in this order"]
    problems: list[str] = []
    words = len(text.split())
    if words > PAGE_WORDS:
        problems.append(f"the summary is {words} words; one page is {PAGE_WORDS}")
    allowed = set(numbers_in(json.dumps(evidence.model_dump(mode="json"))))
    unknown = [number for number in numbers_in(text) if number not in allowed]
    problems += [f"{number} is not in the evidence" for number in dict.fromkeys(unknown)]
    for name in SECTIONS:
        for line in found[name]:
            if numbers_in(line) and not any(source in line for source in SOURCES):
                problems.append(f"a number with no source: {line}")
    gate = evidence.gate
    if f"{gate.cases_passed} of {gate.cases}" not in " ".join(found["Today's score"]):
        problems.append(f"Today's score: does not give {gate.cases_passed} of {gate.cases}")
    if evidence.failure.case_id not in " ".join(found["The failure we showed"]):
        problems.append(f"The failure we showed: does not name {evidence.failure.case_id}")
    if f"{evidence.hours_saved} of {evidence.baseline_hours} hours" not in " ".join(found["Adoption"]):
        problems.append(f"Adoption: does not give the hours saved, {evidence.hours_saved} of {evidence.baseline_hours}")
    decision = " ".join(found["Decision needed"])
    if decision.count("?") != 1:
        problems.append("Decision needed: ask for one decision")
    if evidence.decider not in decision:
        problems.append(f"Decision needed: does not say who decides: the {evidence.decider}")
    return problems


if __name__ == "__main__":
    evidence = load_evidence()
    page = summary(evidence)
    print(page)
    for line in summary_problems(page, evidence) or [f"One page, {len(page.split())} words, every number sourced."]:
        print(line)
