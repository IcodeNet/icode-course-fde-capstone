"""Step 3.1: from "accurate" to criteria you can measure.

Module 2's milestones are accepted by draft criteria such as "every release period matches". A draft criterion can
still be vague ("accurate", "fast"), rest on an opinion, or leave a costly field unmeasured. `criteria.json` holds the
first written criteria, each with a kind of measure, the fields it measures, whether it is critical, and the notes it
answers. This step checks that every criterion is something a test can measure and that the evidence asks for it.
Run it with `python main.py`.
"""

import json
import re
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict

HERE = Path(__file__).parent

# The six fields the catalogue needs (step 0.2), and the two whose mistakes cost money (N4, N5): each must be measured
# by a critical criterion, so a single wrong value blocks a release.
NEEDED_FIELDS = ("nightly_rate", "currency", "season_start", "season_end", "release_days", "cancellation")
COSTLY_FIELDS = ("release_days", "cancellation")
# Words that sound like a criterion and measure nothing, as patterns for each word and its usual forms. A criterion
# says how it is measured instead. The list catches the common words, not every way of being vague.
VAGUE = (
    r"accura(?:te|tely|cy)",
    r"fast(?:er|est)?",
    r"quick(?:ly|er|est)?",
    r"better",
    r"improv(?:e|ed|es|ing|ement|ements)",
    r"good",
    r"efficien(?:t|tly|cy)",
    r"reliab(?:le|ly|ility)",
    r"robust(?:ly|ness)?",
    r"eas(?:y|ier|ily)",
    r"user-friendly",
    r"high[ -]quality",
    r"works well",
    r"mostly correct",
)
# A criterion's statement needs this many words to say what is measured.
MIN_WORDS = 6
Kind = Literal["exact_match", "flagged_not_guessed", "approval_required", "pass_rate"]


class Criterion(BaseModel):
    """One success criterion: what it says, how it is measured, on which fields, and the evidence that asks for it.

    - exact_match: each listed field matches the agreed reading.
    - flagged_not_guessed: each listed field, when the contract does not state it, is empty and flagged.
    - approval_required: no row reaches the catalogue without a person's approval (no fields).
    - pass_rate: the share of golden-set cases that pass is at least `threshold` (no fields).
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    id: str
    statement: str
    kind: Kind
    fields: tuple[str, ...]
    critical: bool
    cites: tuple[str, ...]
    threshold: float | None = None


@dataclass(frozen=True)
class Note:
    id: str
    kind: Literal["event", "opinion"]
    happened: date | None
    quote: str


LINE = re.compile(r'^- (N\d+) \((opinion|event (\d{4}-\d{2}-\d{2}))\) "(.+)"$')


def read_notes(text: str) -> dict[str, Note]:
    """The notes in step 1.1's format, by id. Given: nothing to write."""
    notes: dict[str, Note] = {}
    for line in text.splitlines():
        if found := LINE.match(line):
            happened = date.fromisoformat(found[3]) if found[3] else None
            notes[found[1]] = Note(found[1], "event" if happened else "opinion", happened, found[4])
    return notes


def vague_words(statement: str) -> list[str]:
    """The words a statement matches in VAGUE, in lower case, in the order of VAGUE, each pattern once.

    A pattern matches only a whole word: no letter, digit or underscore just before or after it, so "breakfast" does
    not contain "fast", and "fast-moving" and "good-quality" do contain "fast" and "good".
    """
    text = statement.lower()
    found = []
    for pattern in VAGUE:
        match = re.search(rf"(?<!\w){pattern}(?!\w)", text)
        if match:
            found.append(match[0])
    return found


def criteria_problems(criteria: list[Criterion], notes: dict[str, Note]) -> list[str]:
    """Every problem with the criteria: criterion by criterion in order, then the fields.

    For each criterion, in this order:
    - An id used before: "<C>: the id is used twice"
    - Fewer than MIN_WORDS words: "<C>: too short to stand on its own"
    - Each vague word (see `vague_words`): "<C>: '<word>' is not something a test can measure"
    - exact_match or flagged_not_guessed with no fields: "<C>: name the fields it measures"; each field not in
      NEEDED_FIELDS: "<C>: <field> is not a catalogue field"; each field listed again: "<C>: <field> is listed twice"
    - approval_required or pass_rate with fields: "<C>: this kind of criterion measures no single field"
    - pass_rate without a threshold above 0.5 and at most 1: "<C>: a pass rate needs a threshold above 0.5 and at most
      1"; any other kind with a threshold: "<C>: only a pass rate has a threshold"
    - No cited note that is an observed event: "<C>: answers no observed event"
    Then, for each field of COSTLY_FIELDS, in order, that no critical exact_match criterion measures: "<field>: no
    critical criterion measures it"; and for each field of NEEDED_FIELDS, in order, that no exact_match criterion
    measures: "<field>: no criterion measures it".
    """
    problems: list[str] = []
    seen: set[str] = set()
    for criterion in criteria:
        cid = criterion.id
        if cid in seen:
            problems.append(f"{cid}: the id is used twice")
        seen.add(cid)
        if len(criterion.statement.split()) < MIN_WORDS:
            problems.append(f"{cid}: too short to stand on its own")
        problems += [
            f"{cid}: '{word}' is not something a test can measure" for word in vague_words(criterion.statement)
        ]
        if criterion.kind in ("exact_match", "flagged_not_guessed"):
            if not criterion.fields:
                problems.append(f"{cid}: name the fields it measures")
            problems += [
                f"{cid}: {field} is not a catalogue field" for field in criterion.fields if field not in NEEDED_FIELDS
            ]
            problems += [
                f"{cid}: {field} is listed twice"
                for i, field in enumerate(criterion.fields)
                if field in criterion.fields[:i]
            ]
        elif criterion.fields:
            problems.append(f"{cid}: this kind of criterion measures no single field")
        if criterion.kind == "pass_rate":
            if criterion.threshold is None or not 0.5 < criterion.threshold <= 1:
                problems.append(f"{cid}: a pass rate needs a threshold above 0.5 and at most 1")
        elif criterion.threshold is not None:
            problems.append(f"{cid}: only a pass rate has a threshold")
        if not any(name in notes and notes[name].kind == "event" for name in criterion.cites):
            problems.append(f"{cid}: answers no observed event")
    critical = {f for c in criteria if c.kind == "exact_match" and c.critical for f in c.fields}
    measured = {f for c in criteria if c.kind == "exact_match" for f in c.fields}
    problems += [f"{field}: no critical criterion measures it" for field in COSTLY_FIELDS if field not in critical]
    problems += [f"{field}: no criterion measures it" for field in NEEDED_FIELDS if field not in measured]
    return problems


def load_criteria(path: Path = HERE / "criteria.json") -> list[Criterion]:
    """The criteria in `criteria.json`. Given: nothing to write."""
    return [Criterion.model_validate(item) for item in json.loads(path.read_text(encoding="utf-8"))["criteria"]]


def load_notes(path: Path = HERE / "interviews.md") -> dict[str, Note]:
    """The checked notes of step 1.4. Given: nothing to write."""
    return read_notes(path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    for line in criteria_problems(load_criteria(), load_notes()) or ["The criteria are ready to become evals."]:
        print(line)
