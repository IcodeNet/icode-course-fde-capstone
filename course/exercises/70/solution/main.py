"""Step 7.1: from one engagement to a pattern.

Module 6 frees acme-travel: its own team runs the extractor. What the engagement learned is still in documents only
this customer will read. The next team, at the next tour operator, starts from nothing and falls into the same traps.
A pattern writes the lesson for a stranger: the problem, its context, the design, the traps and the evidence for
them, and a template to start from. You write it in `pattern.md`, and this step's code checks it: general enough to
reuse, every trap tied to a finding of this engagement, and reviewed by the practice lead. Run it with
`python main.py`.
"""

import json
import re
from pathlib import Path

from pydantic import BaseModel, ConfigDict

HERE = Path(__file__).parent

SECTIONS = ("Problem", "Context", "Design", "Traps", "Evidence", "Template", "Review")
# The sections written for the next customer, which name no customer and no supplier.
GENERAL = ("Problem", "Context", "Design", "Traps", "Template")
# Problem, Context and Design need this many words each; a trap needs TRAP_WORDS.
MIN_WORDS = 12
TRAP_WORDS = 6
MIN_TRAPS = 3
# The documents whose starters the starter kit of step 7.2 holds: the ones the team writes in Modules 1 to 6.
TEMPLATE_FILES = ("discovery-brief.md", "scope-of-work.md", "eval-spec.json", "demo-script.md", "handover/README.md")
REVIEWER = "practice lead"
TRAP = re.compile(r"^- (T[0-9]+): (.*)$")
CITATION = re.compile(r"\[([^\]]+)\]")
# Any form of the customers' and suppliers' shared name: acme-travel, Acme Harbour Hotel, ACME, Acme's.
NAMES = re.compile(r"\bacme\b", re.IGNORECASE)
REVIEWED = re.compile(r"^Reviewed by: (.+)$")


class Finding(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    id: str
    what: str
    source: str


def load_findings(path: Path = HERE / "findings.json") -> dict[str, Finding]:
    """The engagement's findings, by id. Given: nothing to write."""
    data = json.loads(path.read_text(encoding="utf-8"))
    return {item["id"]: Finding.model_validate(item) for item in data["findings"]}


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


def cited_ids(line: str) -> list[str]:
    """The ids a line cites in square brackets, in order, each once. Given: nothing to write."""
    ids: list[str] = []
    for group in CITATION.findall(line):
        for part in group.split(","):
            name = part.strip()
            if name and name not in ids:
                ids.append(name)
    return ids


def words(line: str) -> int:
    """The words of a line, without its leading "- ", its id and its citations. Given: nothing to write."""
    text = re.sub(r"^- ?(?:T[0-9]+: )?", "", line)
    return len(CITATION.sub(" ", text).split())


def trap_problems(lines: list[str], findings: dict[str, Finding]) -> list[str]:
    """Every problem with the Traps section's lines, in this order:

    - Each line, numbered from 1, not "- T<number>: ...": "Traps, line <n>: start with an id such as T1:", and
      nothing else for that line.
    - An id used before: "<id>: the id is used twice"
    - Fewer than TRAP_WORDS words (see `words`): "<id>: too short to stand on its own"
    - No id cited: "<id>: ties to no finding"; each cited id not in findings: "<id>: cites <cited>, which is not a
      finding of this engagement"
    - After the lines, fewer than MIN_TRAPS traps with an id: "Traps: name at least 3"
    """
    problems: list[str] = []
    seen: set[str] = set()
    for number, line in enumerate(lines, start=1):
        match = TRAP.match(line)
        if match is None:
            problems.append(f"Traps, line {number}: start with an id such as T1:")
            continue
        trap = match.group(1)
        if trap in seen:
            problems.append(f"{trap}: the id is used twice")
        seen.add(trap)
        if words(line) < TRAP_WORDS:
            problems.append(f"{trap}: too short to stand on its own")
        cited = cited_ids(line)
        if not cited:
            problems.append(f"{trap}: ties to no finding")
        problems += [
            f"{trap}: cites {c}, which is not a finding of this engagement" for c in cited if c not in findings
        ]
    if len(seen) < MIN_TRAPS:
        problems.append(f"Traps: name at least {MIN_TRAPS}")
    return problems


def pattern_problems(text: str, findings: dict[str, Finding]) -> list[str]:
    """Every problem with a pattern, in this order:

    - The headings (`headings`, repeats included) not exactly SECTIONS, in order: "the pattern's sections are
      <SECTIONS joined with ", ">, in this order", and nothing else is checked.
    - Problem, Context and Design, each with fewer than MIN_WORDS words: "<section>: too short to stand on its own"
    - Each of GENERAL, in order, with a line that matches NAMES: "<section>: names a customer or a supplier; write it
      for the next customer"
    - `trap_problems` on the Traps lines.
    - Evidence: no lines: "Evidence: cite the findings behind the traps"; each line, numbered from 1, that cites no id:
      "Evidence, line <n>: cites no finding"; each cited id not in findings: "Evidence, line <n>: cites <id>, which is
      not a finding of this engagement"
    - Template: each of TEMPLATE_FILES its text does not hold: "Template: does not name <file>"
    - Review: no REVIEWED line: "Review: not reviewed by the practice lead"; another role: "Review: reviewed by the
      <role>; the practice lead reviews a pattern"
    """
    found = sections(text)
    if headings(text) != list(SECTIONS):
        return [f"the pattern's sections are {', '.join(SECTIONS)}, in this order"]
    problems: list[str] = []
    for name in ("Problem", "Context", "Design"):
        if sum(len(line.split()) for line in found[name]) < MIN_WORDS:
            problems.append(f"{name}: too short to stand on its own")
    for name in GENERAL:
        if any(NAMES.search(line) for line in found[name]):
            problems.append(f"{name}: names a customer or a supplier; write it for the next customer")
    problems += trap_problems(found["Traps"], findings)
    if not found["Evidence"]:
        problems.append("Evidence: cite the findings behind the traps")
    for number, line in enumerate(found["Evidence"], start=1):
        cited = cited_ids(line)
        if not cited:
            problems.append(f"Evidence, line {number}: cites no finding")
        problems += [
            f"Evidence, line {number}: cites {c}, which is not a finding of this engagement"
            for c in cited
            if c not in findings
        ]
    template = " ".join(found["Template"])
    problems += [f"Template: does not name {name}" for name in TEMPLATE_FILES if name not in template]
    reviewers = [m.group(1).strip() for line in found["Review"] if (m := REVIEWED.match(line))]
    if not reviewers:
        problems.append("Review: not reviewed by the practice lead")
    elif reviewers[0] != REVIEWER:
        problems.append(f"Review: reviewed by the {reviewers[0]}; the practice lead reviews a pattern")
    return problems


if __name__ == "__main__":
    pattern = (HERE / "pattern.md").read_text(encoding="utf-8")
    for line in pattern_problems(pattern, load_findings()) or ["The pattern is ready for the next engagement."]:
        print(line)
