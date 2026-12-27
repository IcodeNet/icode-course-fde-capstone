"""Step 5.1: the demo script.

Module 4 leaves a build that passes the signed gate, and the contracts lead accepted it. The sponsor still has to
decide whether the whole contracts team uses it, and gives the engagement twenty minutes to show why. You write the
demo script in `demo-script.md`, and this step's code checks it: the agreed outcome and today's score first, a live
case the customer chose, one failure on purpose and what the build does with it, the adoption measure, and one
decision asked for, within the time. Run it with `python main.py`.
"""

import json
import re
from decimal import Decimal
from pathlib import Path

from pydantic import BaseModel, ConfigDict

HERE = Path(__file__).parent

# acme-travel's stakeholder map (step 1.1): the roles that can choose the live case, all of them at the customer.
STAKEHOLDERS = ("sponsor", "contracts lead", "contracts assistant", "IT lead", "data protection officer")
SECTIONS = ("Outcome", "Live case", "Failure on purpose", "Adoption", "Decision")
# The sponsor's slot, in minutes.
SLOT_MINUTES = 20
# A section needs this many words, not counting its time line, to say something a reader can check.
MIN_WORDS = 6
TIME = re.compile(r"^Time: (\d+) min$")
CONTRACT_ID = re.compile(r"\bacme-(?:ct|gs)-\d+\b")
PERCENT = re.compile(r"(?<![0-9.])([0-9]+(?:\.[0-9]+)?) ?(?:%|per ?cent\b)")
CHOSEN_BY = re.compile(r"\(chosen by: ([^)]*)\)")
# A line that says what the build does must say it, not deny it.
NEGATION = re.compile(r"\b(not|no|never|without|nobody|nothing|cannot|can't|doesn't|don't|isn't|won't)\b")
# The whole forms that count as a word in `says`: a word not listed is matched as it is.
FORMS = {"flag": ("flag", "flags", "flagged")}
# How the fields of step 4.1 are said in words.
FIELD_WORDS = {
    "nightly_rate": "rate",
    "currency": "currency",
    "season_start": "season",
    "season_end": "season",
    "release_days": "release period",
    "cancellation": "cancellation",
}
# The adoption funnel's stages, which step 5.2 measures.
STAGES = ("intended", "tried", "came back", "relied on it")


class Contract(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    id: str
    supplier: str
    flagged: tuple[str, ...]
    for_person: str | None


class Week(BaseModel):
    """The pilot's week: the accepted gate report of step 4.5, and this week's contracts as the build read them."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    customer: str
    build: str
    cases_passed: int
    cases: int
    pass_mark_percent: int
    accepted_by: str
    golden_set: tuple[str, ...]
    contracts: tuple[Contract, ...]


def load_week(path: Path = HERE / "pilot-week.json") -> Week:
    """This week's facts. Given: nothing to write."""
    data = json.loads(path.read_text(encoding="utf-8"))
    data.pop("_about", None)
    return Week.model_validate(data)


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


def says(line: str, *words: str) -> bool:
    """Whether a line holds every one of the words, in lower case, each as a whole word (see FORMS: "flags" and
    "flagged" hold "flag", "unflagged" and "flagless" do not), and no negation. Given: nothing to write."""
    lower = line.lower()

    def held(word: str) -> bool:
        forms = "|".join(map(re.escape, FORMS.get(word, (word,))))
        return re.search(rf"(?<![a-z])(?:{forms})(?![a-z])", lower) is not None

    return all(held(word) for word in words) and not NEGATION.search(lower)


def holds(text: str, fact: str) -> bool:
    """Whether a text holds a fact as a whole: "v0.4" is not in "v0.41" or "v0.4.1", "90%" is not in "190%", and
    "10 of 10" is not in "10 of 10.5". Given: nothing to write."""
    return re.search(rf"(?<![0-9A-Za-z.]){re.escape(fact)}(?![0-9A-Za-z]|\.[0-9])", text) is not None


def words_in(line: str) -> int:
    """The words of a line, without a leading "- ". Given: nothing to write."""
    return len(re.sub(r"^- ", "", line).split())


def timings(found: dict[str, list[str]]) -> dict[str, int | None]:
    """Each of SECTIONS with its minutes, in SECTIONS order: from its first line that matches TIME exactly, or None
    when it has none (or the section is missing)."""
    times: dict[str, int | None] = {}
    for name in SECTIONS:
        times[name] = None
        for line in found.get(name, []):
            match = TIME.match(line)
            if match:
                times[name] = int(match.group(1))
                break
    return times


def script_problems(text: str, week: Week) -> list[str]:
    """Every problem with a demo script, in this order. Ids are contract ids (CONTRACT_ID).

    - The headings (`headings`, repeats included) not exactly SECTIONS, in order: "the script's sections are
      <SECTIONS joined with ", ">, in this order", and nothing else is checked.
    - Each section in order: no time line (see `timings`): "<section>: no time line, such as Time: 3 min"; fewer than
      MIN_WORDS words in its other lines (`words_in`): "<section>: says too little to check".
    - The times that are given add up to more than SLOT_MINUTES: "the demo runs <total> minutes; the sponsor has 20".
    - Outcome, for each fact it does not hold (`holds`): "Outcome: does not give the gate score, <passed> of
      <cases>", "... the pass mark, <percent>%", "... the build, <build>", "... who accepted it, the <role>". Each
      "<n> of <m>" in it that is not the gate score: "Outcome: <n> of <m> is not the gate score"; each percentage
      (PERCENT) that is not the pass mark: "Outcome: <n>% is not the pass mark".
    - Live case: not exactly one id: "Live case: names <count> contracts; name the one the customer chose"; one in the
      golden set: "Live case: <id> is in the golden set, which the gate has scored already"; one not among this
      week's contracts: "Live case: <id> is not one of this week's contracts"; the failure on purpose's one contract:
      "Live case: <id> is the failure on purpose; show two contracts"; otherwise one not read cleanly (flagged, or
      for a person): "Live case: <id> is not read cleanly; the live case shows the build working". Then no
      "(chosen by: <role>)": "Live case: does not say who chose it"; a role not in STAKEHOLDERS: "Live case: chosen by
      <role>, not by acme-travel".
    - Failure on purpose: not exactly one id: "Failure on purpose: names <count> contracts; show one"; not among this
      week's contracts: "Failure on purpose: <id> is not one of this week's contracts"; read cleanly (nothing flagged,
      not for a person): "Failure on purpose: <id> is read cleanly; show one the build cannot read". Otherwise, for a
      contract for a person, no line that `says` "a person": "Failure on purpose: does not say that <id> goes to a
      person"; for a flagged one, the words of each flagged field (FIELD_WORDS, each once) with no line that `says`
      "flag" and them: "Failure on purpose: does not say that the <words> is flagged".
    - Adoption: each of STAGES no line holds (in lower case): "Adoption: does not name the stage '<stage>'".
    - Decision: not exactly one "?" in it: "Decision: asks <count> questions; ask for one decision"; no "sponsor" in
      it as a word of its own: "Decision: does not say who decides: the sponsor".
    """
    found = sections(text)
    if headings(text) != list(SECTIONS):
        return [f"the script's sections are {', '.join(SECTIONS)}, in this order"]
    problems: list[str] = []
    times = timings(found)
    for name in SECTIONS:
        if times[name] is None:
            problems.append(f"{name}: no time line, such as Time: 3 min")
        words = sum(words_in(line) for line in found[name] if not TIME.match(line))
        if words < MIN_WORDS:
            problems.append(f"{name}: says too little to check")
    total = sum(minutes for minutes in times.values() if minutes is not None)
    if total > SLOT_MINUTES:
        problems.append(f"the demo runs {total} minutes; the sponsor has {SLOT_MINUTES}")

    outcome = " ".join(found["Outcome"])
    score = f"{week.cases_passed} of {week.cases}"
    for fact, what in (
        (score, f"the gate score, {score}"),
        (f"{week.pass_mark_percent}%", f"the pass mark, {week.pass_mark_percent}%"),
        (week.build, f"the build, {week.build}"),
        (week.accepted_by, f"who accepted it, the {week.accepted_by}"),
    ):
        if not holds(outcome, fact):
            problems.append(f"Outcome: does not give {what}")
    for n, m in re.findall(r"\b([0-9]+) of ([0-9]+)\b", outcome):
        if f"{n} of {m}" != score:
            problems.append(f"Outcome: {n} of {m} is not the gate score")
    for percent in PERCENT.findall(outcome):
        if Decimal(percent) != week.pass_mark_percent:
            problems.append(f"Outcome: {percent}% is not the pass mark")

    this_week = {contract.id: contract for contract in week.contracts}
    failure = found["Failure on purpose"]
    failures = set(CONTRACT_ID.findall(" ".join(failure)))
    live = " ".join(found["Live case"])
    ids = set(CONTRACT_ID.findall(live))
    one = next(iter(ids)) if len(ids) == 1 else None
    if one is None:
        problems.append(f"Live case: names {len(ids)} contracts; name the one the customer chose")
    elif one in week.golden_set:
        problems.append(f"Live case: {one} is in the golden set, which the gate has scored already")
    elif one not in this_week:
        problems.append(f"Live case: {one} is not one of this week's contracts")
    elif failures == {one}:
        problems.append(f"Live case: {one} is the failure on purpose; show two contracts")
    elif this_week[one].flagged or this_week[one].for_person is not None:
        problems.append(f"Live case: {one} is not read cleanly; the live case shows the build working")
    chosen = CHOSEN_BY.search(live)
    if chosen is None:
        problems.append("Live case: does not say who chose it")
    elif chosen.group(1).strip() not in STAKEHOLDERS:
        problems.append(f"Live case: chosen by {chosen.group(1).strip()}, not by acme-travel")

    one = next(iter(failures)) if len(failures) == 1 else None
    if one is None:
        problems.append(f"Failure on purpose: names {len(failures)} contracts; show one")
    elif one not in this_week:
        problems.append(f"Failure on purpose: {one} is not one of this week's contracts")
    else:
        contract = this_week[one]
        if contract.for_person is not None:
            if not any(says(line, "a person") for line in failure):
                problems.append(f"Failure on purpose: does not say that {contract.id} goes to a person")
        elif not contract.flagged:
            problems.append(f"Failure on purpose: {contract.id} is read cleanly; show one the build cannot read")
        else:
            for label in dict.fromkeys(FIELD_WORDS[field] for field in contract.flagged):
                if not any(says(line, "flag", label) for line in failure):
                    problems.append(f"Failure on purpose: does not say that the {label} is flagged")

    adoption = " ".join(found["Adoption"]).lower()
    problems += [f"Adoption: does not name the stage '{stage}'" for stage in STAGES if stage not in adoption]

    decision = " ".join(found["Decision"])
    if decision.count("?") != 1:
        problems.append(f"Decision: asks {decision.count('?')} questions; ask for one decision")
    if not re.search(r"\bsponsor\b", decision.lower()):
        problems.append("Decision: does not say who decides: the sponsor")
    return problems


if __name__ == "__main__":
    script = (HERE / "demo-script.md").read_text(encoding="utf-8")
    week = load_week()
    times = timings(sections(script))
    print(", ".join(f"{name}: {minutes} min" for name, minutes in times.items()))
    for line in script_problems(script, week) or ["The demo script is ready to rehearse."]:
        print(line)
