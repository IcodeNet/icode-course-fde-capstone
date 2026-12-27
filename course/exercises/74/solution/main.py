"""Step 7.3: needs that keep coming back.

Steps 7.1 and 7.2 make the next engagement cheaper for the next team. One engagement cannot say what the next
customer will need; three can. The practice has run three engagements (acme-travel's and two others), and each
discovery left notes, every note tagged with the needs it shows. This step counts the needs across them, the way
Module 1 weighed evidence: only events count, and a need counts once per engagement, however often one customer
repeats it. The report is one page for the product team: the needs that recur, with the notes behind each. Run it with
`python main.py`.
"""

import json
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict

HERE = Path(__file__).parent

# A need that appears in this many engagements recurs.
AT_LEAST = 2


class Note(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    id: str
    kind: Literal["event", "opinion"]
    needs: tuple[str, ...]
    quote: str


class Engagement(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    customer: str
    notes: tuple[Note, ...]


def load_engagements(path: Path = HERE / "engagements.json") -> list[Engagement]:
    """The three engagements' notes. Given: nothing to write."""
    data = json.loads(path.read_text(encoding="utf-8"))
    return [Engagement.model_validate(item) for item in data["engagements"]]


def counted(number: int, word: str) -> str:
    """A number with its word, singular for 1: "1 engagement", "3 engagements". Given: nothing to write."""
    return f"{number} {word}" if number == 1 else f"{number} {word}s"


def normal(need: str) -> str:
    """A need as it is counted: lower case, single spaced, stripped. Given: nothing to write."""
    return " ".join(need.lower().split())


def need_counts(engagements: list[Engagement]) -> dict[str, list[tuple[str, str]]]:
    """Each need (see `normal`) shown by an event note, with its evidence: one (customer, note id) per engagement that
    shows it, the engagement's first event note for that need, in the engagements' order.

    Opinion notes are not counted. The needs are ordered by how many engagements show them, most first, then by name.
    """
    counts: dict[str, list[tuple[str, str]]] = {}
    for engagement in engagements:
        seen: set[str] = set()
        for note in engagement.notes:
            if note.kind != "event":
                continue
            for need in map(normal, note.needs):
                if need not in seen:
                    seen.add(need)
                    counts.setdefault(need, []).append((engagement.customer, note.id))
    return dict(sorted(counts.items(), key=lambda item: (-len(item[1]), item[0])))


def recurring(counts: dict[str, list[tuple[str, str]]], at_least: int = AT_LEAST) -> list[str]:
    """The needs shown by at least `at_least` engagements, in the order of counts."""
    return [need for need, evidence in counts.items() if len(evidence) >= at_least]


def report(engagements: list[Engagement], at_least: int = AT_LEAST) -> str:
    """The one-page report for the product team, exactly these lines, with a blank line after the title and after
    each section, from `need_counts`:

    # Needs that keep coming back: <number of engagements> engagement(s)
    ## Recurring
    - <need>: <k> of <n> engagement(s) [<customer> <note id>, ...]   (one line per need of `recurring`, in order)
    ## Not recurring yet
    - <need> [<customer> <note id>]   (one line per other need, in order)
    ## How it is counted
    Only events count, once per engagement; <number of opinion notes> opinion(s) are left out.

    A section with no needs holds the line "- none". "engagement(s)" and "opinion(s)" are singular for 1 and plural
    otherwise (`counted`), "<k> of <n> engagement(s)" follows <n>, and 1 opinion "is" left out.
    """
    counts = need_counts(engagements)
    total = len(engagements)
    common = recurring(counts, at_least)

    def cite(evidence: list[tuple[str, str]]) -> str:
        return "[" + ", ".join(f"{customer} {note}" for customer, note in evidence) + "]"

    lines_recurring = [
        f"- {need}: {len(counts[need])} of {counted(total, 'engagement')} {cite(counts[need])}" for need in common
    ]
    lines_once = [f"- {need} {cite(evidence)}" for need, evidence in counts.items() if need not in common]
    opinions = sum(1 for engagement in engagements for note in engagement.notes if note.kind == "opinion")
    left_out = f"{counted(opinions, 'opinion')} {'is' if opinions == 1 else 'are'} left out"
    parts = [
        f"# Needs that keep coming back: {counted(total, 'engagement')}",
        "## Recurring\n" + "\n".join(lines_recurring or ["- none"]),
        "## Not recurring yet\n" + "\n".join(lines_once or ["- none"]),
        f"## How it is counted\nOnly events count, once per engagement; {left_out}.",
    ]
    return "\n\n".join(parts) + "\n"


if __name__ == "__main__":
    print(report(load_engagements()))
