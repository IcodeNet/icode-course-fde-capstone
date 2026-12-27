"""Step 1.4: the discovery brief.

Steps 1.1 to 1.3 leave notes, a workflow map and a data profile. The discovery brief puts them on one page for the
sponsor to sign: the stated problem, the real problem, the workflow, the data, the constraints and the owner. You write
the brief in `discovery-brief.md`, and this step's code checks it: every section filled, every line citing its
evidence, the real problem resting on an observed event. Run it with `python main.py`.
"""

import re
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Literal

HERE = Path(__file__).parent

STAKEHOLDERS = ("sponsor", "contracts lead", "contracts assistant", "IT lead", "data protection officer")
# The roles that own the business result, and so may own the brief: the contracts lead's team does the work and
# lives with the result. The sponsor pays and decides, and the IT lead runs the systems; neither owns the result.
RESULT_OWNERS = ("contracts lead",)
# A line needs this many words before its first citation to say something a reader can check.
MIN_WORDS = 6
# The brief's sections, in order. Every section but the owner cites its evidence on every line.
SECTIONS = ("Stated problem", "Real problem", "Workflow", "Data", "Constraints", "Owner")
# Evidence that is not an interview note: the workflow map of step 1.2 and the data profile of step 1.3.
OTHER_EVIDENCE = ("workflow", "sample")
CITATION = re.compile(r"\[([^\]]+)\]")


@dataclass(frozen=True)
class Note:
    id: str
    kind: Literal["event", "opinion"]
    happened: date | None  # the event's date; None for an opinion
    quote: str


@dataclass(frozen=True)
class Interview:
    id: str
    role: str
    held: date
    notes: tuple[Note, ...]


HEADER = re.compile(r"^## (I\d+) · (.+) · (\d{4}-\d{2}-\d{2})$")
LINE = re.compile(r'^- (N\d+) \((opinion|event (\d{4}-\d{2}-\d{2}))\) "(.+)"$')


def read_interviews(text: str) -> list[Interview]:
    """The interviews in step 1.1's format. Given: nothing to write.

    A header is "## I<n> · <role> · <date>". A note is '- N<n> (event <date>) "<quote>"' or
    '- N<n> (opinion) "<quote>"'.
    Any other line that starts with "- " or "## " is refused with its line number.
    """
    interviews: list[Interview] = []
    current: tuple[str, str, date] | None = None
    notes: list[Note] = []
    for number, line in enumerate(text.splitlines(), start=1):
        if header := HEADER.match(line):
            if current:
                interviews.append(Interview(*current, tuple(notes)))
            current, notes = (header[1], header[2], date.fromisoformat(header[3])), []
        elif note := LINE.match(line):
            if current is None:
                raise ValueError(f"line {number}: a note before any interview")
            happened = date.fromisoformat(note[3]) if note[3] else None
            notes.append(Note(note[1], "event" if happened else "opinion", happened, note[4]))
        elif line.startswith(("- ", "## ")):
            raise ValueError(f"line {number}: not a note or an interview header")
    if current:
        interviews.append(Interview(*current, tuple(notes)))
    return interviews


def sections(text: str) -> dict[str, list[str]]:
    """Each "## " section of a brief, with its lines stripped and blank lines left out. Given: nothing to write.

    Lines before the first section, such as the title, are not in any section.
    """
    found: dict[str, list[str]] = {}
    current: list[str] | None = None
    for line in text.splitlines():
        if line.startswith("## "):
            current = found.setdefault(line[3:].strip(), [])
        elif current is not None and line.strip():
            current.append(line.strip())
    return found


def cited_ids(line: str) -> list[str]:
    """The evidence a line cites: each id inside square brackets, split at commas and stripped, in order, each once.

    "Typed twice [N7, N12] and slow [N8, N7]" cites ["N7", "N12", "N8"].
    """
    ids: list[str] = []
    for group in CITATION.findall(line):
        for part in group.split(","):
            name = part.strip()
            if name and name not in ids:
                ids.append(name)
    return ids


def words(line: str) -> str:
    """A line without a leading "- " and its citations, in lower case, with single spaces. Given: nothing to write."""
    return " ".join(CITATION.sub(" ", line.removeprefix("- ")).lower().split())


def brief_problems(text: str, interviews: list[Interview]) -> list[str]:
    """Every problem with a brief, section by section in SECTIONS order.

    For each section:
    - No such section: "<section>: missing". An empty one: "<section>: empty". Nothing else is checked for it.
    For every section but Owner, each line in order, numbered from 1 within its section:
    - No citation: "<section>, line <n>: cites no evidence"
    - Each cited id that is neither a note id nor in OTHER_EVIDENCE: "<section>, line <n>: cites <id>, which is not in
      the evidence"
    - Fewer than MIN_WORDS words before its first citation, not counting a leading "- ": "<section>, line <n>: too
      short to stand on its own"
    - In Real problem only, a line that cites no event note: "Real problem, line <n>: cites no observed event"
    Then, for the section as a whole (when it has lines):
    - Real problem whose words (see `words`, lines joined with a space) are the stated problem's: "Real problem: the
      same as the stated problem"
    - Real problem that cites nothing the stated problem does not cite: "Real problem: cites only what the stated
      problem cites"
    - Workflow that cites `workflow` on no line: "Workflow: cites no workflow map"
    - Data that cites `sample` on no line: "Data: cites no sample"
    - Owner that is anything but one line holding a role from STAKEHOLDERS, with or without a leading "- ": "Owner:
      name one role from the stakeholder map"; a role from the map that is not in RESULT_OWNERS: "Owner: <role> does
      not own the business result"
    """
    notes = {note.id: note for interview in interviews for note in interview.notes}
    evidence = set(notes) | set(OTHER_EVIDENCE)
    found = sections(text)
    problems: list[str] = []
    for section in SECTIONS:
        if section not in found:
            problems.append(f"{section}: missing")
            continue
        lines = found[section]
        if not lines:
            problems.append(f"{section}: empty")
            continue
        if section == "Owner":
            role = lines[0].removeprefix("- ").strip()
            if len(lines) != 1 or role not in STAKEHOLDERS:
                problems.append("Owner: name one role from the stakeholder map")
            elif role not in RESULT_OWNERS:
                problems.append(f"Owner: {role} does not own the business result")
            continue
        for number, line in enumerate(lines, start=1):
            ids = cited_ids(line)
            if not ids:
                problems.append(f"{section}, line {number}: cites no evidence")
            for name in ids:
                if name not in evidence:
                    problems.append(f"{section}, line {number}: cites {name}, which is not in the evidence")
            if len(line.removeprefix("- ").split("[", 1)[0].split()) < MIN_WORDS:
                problems.append(f"{section}, line {number}: too short to stand on its own")
            if section == "Real problem" and not any(name in notes and notes[name].kind == "event" for name in ids):
                problems.append(f"Real problem, line {number}: cites no observed event")
        cited = {name for line in lines for name in cited_ids(line)}
        if section == "Real problem":
            stated_lines = found.get("Stated problem", [])
            if " ".join(words(line) for line in lines) == " ".join(words(line) for line in stated_lines):
                problems.append("Real problem: the same as the stated problem")
            if cited <= {name for line in stated_lines for name in cited_ids(line)}:
                problems.append("Real problem: cites only what the stated problem cites")
        if section == "Workflow" and "workflow" not in cited:
            problems.append("Workflow: cites no workflow map")
        if section == "Data" and "sample" not in cited:
            problems.append("Data: cites no sample")
    return problems


def load_interviews(path: Path = HERE / "interviews.md") -> list[Interview]:
    """The checked notes in `interviews.md`. Given: nothing to write."""
    return read_interviews(path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    brief = (HERE / "discovery-brief.md").read_text(encoding="utf-8")
    for line in brief_problems(brief, load_interviews()) or ["The brief is ready for the sponsor to sign off."]:
        print(line)
