"""Step 1.1: interview notes as evidence.

Week one at acme-travel is interviews. `interviews.md` holds the notes, one line per note: an observed event with the
date it happened, or an opinion, always in the person's own words. This step checks the notes before anything is built
on them, and shows whose view rests on events and whose on opinion. Run it with `python main.py`.
"""

import re
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Literal

HERE = Path(__file__).parent

# The stakeholder map: every role at acme-travel that discovery talks to. A note's role must be one of them.
STAKEHOLDERS = ("sponsor", "contracts lead", "contracts assistant", "IT lead", "data protection officer")
# An event older than this, counted back from the interview, is not "the last time it happened": memory fills the gaps.
RECENT_DAYS = 30
# Contact details have no place in notes: an email address, or a phone number of nine digits or more, which may be
# split by spaces, hyphens or brackets, as in "(0000) 111 2222".
CONTACT = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+|\+?\(?\d(?:[ ()-]*\d){8,}")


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
    """The interviews in the notes' format. Given: nothing to write.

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


def note_problems(interviews: list[Interview], stakeholders: tuple[str, ...] = STAKEHOLDERS) -> list[str]:
    """Every problem with the notes, in interview order and then note order.

    - A role not on the stakeholder map: "<interview id>: <role> is not on the stakeholder map"
    For each note, in this order:
    - An id used before: "<note id>: the id is used twice"
    - An event dated after the interview: "<note id>: the event is dated after the interview"
    - An event more than RECENT_DAYS days before the interview: "<note id>: the event is <n> days before the
      interview; ask about the last time it happened"
    - A quote with an email address or a phone number: "<note id>: the quote holds contact details; remove them"
    """
    problems: list[str] = []
    seen: set[str] = set()
    for interview in interviews:
        if interview.role not in stakeholders:
            problems.append(f"{interview.id}: {interview.role} is not on the stakeholder map")
        for note in interview.notes:
            if note.id in seen:
                problems.append(f"{note.id}: the id is used twice")
            seen.add(note.id)
            if note.happened is not None:
                days = (interview.held - note.happened).days
                if days < 0:
                    problems.append(f"{note.id}: the event is dated after the interview")
                elif days > RECENT_DAYS:
                    problems.append(
                        f"{note.id}: the event is {days} days before the interview; ask about the last time it happened"
                    )
            if CONTACT.search(note.quote):
                problems.append(f"{note.id}: the quote holds contact details; remove them")
    return problems


def evidence_by_role(interviews: list[Interview]) -> dict[str, tuple[int, int]]:
    """For each role, (events, opinions): how many notes of each kind, across all its interviews.

    Roles appear in the order they are first interviewed.
    """
    counts: dict[str, tuple[int, int]] = {}
    for interview in interviews:
        events, opinions = counts.get(interview.role, (0, 0))
        for note in interview.notes:
            if note.kind == "event":
                events += 1
            else:
                opinions += 1
        counts[interview.role] = (events, opinions)
    return counts


def opinion_only(interviews: list[Interview]) -> list[str]:
    """The roles whose notes are all opinions, with at least one note, in the order they are first interviewed."""
    return [role for role, (events, opinions) in evidence_by_role(interviews).items() if events == 0 and opinions > 0]


if __name__ == "__main__":
    interviews = read_interviews((HERE / "interviews.md").read_text(encoding="utf-8"))
    for line in note_problems(interviews) or ["The notes have no problems."]:
        print(line)
    for role, (events, opinions) in evidence_by_role(interviews).items():
        print(f"{role}: {events} event{'s' * (events != 1)}, {opinions} opinion{'s' * (opinions != 1)}")
    for role in opinion_only(interviews):
        print(f"Only opinions so far from the {role}: ask about the last time it happened.")
