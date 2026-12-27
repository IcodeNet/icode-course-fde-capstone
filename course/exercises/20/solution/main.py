"""Step 2.1: in scope, out of scope, assumptions.

The sponsor signs the discovery brief of step 1.4, `discovery-brief.md`. The scope of work turns it into an agreement
on what is built: you write it in `scope-of-work.md`, and this step's code checks it. Every item in scope traces to
the brief's real problem, the exclusions are written down, and every assumption names the role that confirms it. Run
it with `python main.py`.
"""

import re
from pathlib import Path

HERE = Path(__file__).parent

STAKEHOLDERS = ("sponsor", "contracts lead", "contracts assistant", "IT lead", "data protection officer")
# The scope's sections, in order, and the letter that starts each item's id in the three lists.
SECTIONS = ("Goal", "In scope", "Out of scope", "Assumptions")
PREFIXES = {"In scope": "S", "Out of scope": "O", "Assumptions": "A"}
# An item needs this many words, not counting its id, citations or confirmer, to say something a reader can check.
MIN_WORDS = 6
CITATION = re.compile(r"\[([^\]]+)\]")
CONFIRMED = re.compile(r"\(confirmed by: ([^)]*)\)")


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
    """The ids a line cites in square brackets, in order, each once (step 1.4). Given: nothing to write."""
    ids: list[str] = []
    for group in CITATION.findall(line):
        for part in group.split(","):
            name = part.strip()
            if name and name not in ids:
                ids.append(name)
    return ids


def body(line: str) -> str:
    """A line without its leading "- ", its id, its citations and its confirmer. Given: nothing to write."""
    text = re.sub(r"^- ?(?:[SOA]\d+: )?", "", line)
    return CONFIRMED.sub(" ", CITATION.sub(" ", text)).strip()


def same_words(line: str) -> str:
    """A line's words (see `body`) in lower case, without punctuation, single spaced. Given: nothing to write."""
    return " ".join(re.findall(r"[\w%'-]+", body(line).lower()))


def overlap(one: str, other: str) -> float:
    """The share of words two lines have in common (see `same_words`): shared words over all their words, from 0 to 1.
    Given: nothing to write."""
    a, b = set(same_words(one).split()), set(same_words(other).split())
    return len(a & b) / len(a | b) if a | b else 0.0


# Two items this alike are one item written twice, which the scope cannot hold both in and out.
ALIKE = 0.8


def real_problem_evidence(brief: str) -> set[str]:
    """The ids that the brief's real problem cites. Given: nothing to write."""
    return {name for line in sections(brief).get("Real problem", []) for name in cited_ids(line)}


# What acme-travel's brief requires the scope to state, as a pattern a line must match: the section, a short name,
# and the pattern, matched in lower case. A line that matches still does not count if it carries a negation anywhere
# (see NEGATION), except inside one of the ALLOWED phrases, which forbid the very thing the scope rules out.
REQUIRED = (
    ("In scope", "the release period", r"\brelease period\b"),
    ("In scope", "flagged gaps", r"\bflag\w*\b.*\b(missing|absent|gaps?)\b"),
    ("In scope", "a person's approval", r"\ba person approves\b.*\bbefore\b"),
    ("Out of scope", "the booking system", r"\bbooking system\b"),
    (
        "Assumptions",
        "the data processing agreement",
        r"\ba data processing agreement is in place\b.*\(confirmed by: data protection officer\)",
    ),
)
NEGATION = re.compile(
    r"\b(not|no|never|without|nobody|no one|nothing|isn't|doesn't|don't|cannot|can't)\b|anything other than"
)
ALLOWED = re.compile(r"\bnever (guess|substitute a default|use a default)")
# Outside the ALLOWED phrases, a line that mentions a default or a guess tells the system to make one up (against N4).
MADE_UP = re.compile(r"\b(default|guess)")


def states(line: str, pattern: str) -> bool:
    """True when a line matches a REQUIRED pattern and, outside the ALLOWED phrases, carries no negation and no
    mention of a default or a guess (MADE_UP). Given: nothing to write."""
    text = line.lower()
    rest = ALLOWED.sub(" ", text)
    return bool(re.search(pattern, text)) and not NEGATION.search(rest) and not MADE_UP.search(rest)


def missing_facts(text: str) -> list[str]:
    """For each REQUIRED fact that no line of its section states: "<section>: state <name>". Given: nothing to write."""
    found = sections(text)
    return [
        f"{section}: state {name}"
        for section, name, pattern in REQUIRED
        if not any(states(line, pattern) for line in found.get(section, []))
    ]


def confirmer(line: str) -> str | None:
    """The role in an assumption's "(confirmed by: <role>)", stripped, or None when the line has none."""
    found = CONFIRMED.search(line)
    return found[1].strip() if found else None


def scope_problems(text: str, brief: str, stakeholders: tuple[str, ...] = STAKEHOLDERS) -> list[str]:
    """Every problem with a scope of work, section by section in SECTIONS order.

    For each section: "<section>: missing", or "<section>: empty", and nothing else is checked for it.
    Goal, each line numbered from 1: fewer than MIN_WORDS words (see `body`): "Goal, line <n>: too short to stand on
    its own".
    In scope, Out of scope and Assumptions, each line:
    - Not "- <letter><number>: ..." with the section's letter from PREFIXES: "<section>, line <n>: start with an id
      such as <letter>1:"; nothing else is checked for that line.
    - An id used before, in any section: "<id>: the id is used twice"
    - Fewer than MIN_WORDS words (see `body`): "<id>: too short to stand on its own"
    - In scope only: no cited id among the brief's real-problem evidence: "<id>: traces to nothing in the real problem"
    - Assumptions only: no confirmer, or one that is not on the stakeholder map: "<id>: name the role that confirms it"
    Then:
    - Out of scope with fewer than two items: "Out of scope: name at least two exclusions"
    - An in-scope and an out-of-scope item whose words overlap by ALIKE or more (see `overlap`): "<S id> and <O id>:
      the same item is in and out of scope", in the order of the in-scope items, then of the out-of-scope ones.
    """
    found = sections(text)
    evidence = real_problem_evidence(brief)
    problems: list[str] = []
    seen: set[str] = set()
    kept: dict[str, list[tuple[str, str]]] = {}
    for section in SECTIONS:
        lines = found.get(section)
        if lines is None:
            problems.append(f"{section}: missing")
            continue
        if not lines:
            problems.append(f"{section}: empty")
            continue
        if section == "Goal":
            for number, line in enumerate(lines, start=1):
                if len(body(line).split()) < MIN_WORDS:
                    problems.append(f"Goal, line {number}: too short to stand on its own")
            continue
        letter = PREFIXES[section]
        kept[section] = []
        for number, line in enumerate(lines, start=1):
            match = re.match(rf"^- ({letter}\d+): ", line)
            if not match:
                problems.append(f"{section}, line {number}: start with an id such as {letter}1:")
                continue
            item = match[1]
            if item in seen:
                problems.append(f"{item}: the id is used twice")
            seen.add(item)
            if len(body(line).split()) < MIN_WORDS:
                problems.append(f"{item}: too short to stand on its own")
            if section == "In scope" and not set(cited_ids(line)) & evidence:
                problems.append(f"{item}: traces to nothing in the real problem")
            if section == "Assumptions" and confirmer(line) not in stakeholders:
                problems.append(f"{item}: name the role that confirms it")
            kept[section].append((item, line))
        if section == "Out of scope" and len(lines) < 2:
            problems.append("Out of scope: name at least two exclusions")
    for inside, words in kept.get("In scope", []):
        for outside, other in kept.get("Out of scope", []):
            if overlap(words, other) >= ALIKE:
                problems.append(f"{inside} and {outside}: the same item is in and out of scope")
    return problems


if __name__ == "__main__":
    scope = (HERE / "scope-of-work.md").read_text(encoding="utf-8")
    brief = (HERE / "discovery-brief.md").read_text(encoding="utf-8")
    for line in scope_problems(scope, brief) + missing_facts(scope) or [
        "The scope of work is ready for the sponsor to sign off."
    ]:
        print(line)
