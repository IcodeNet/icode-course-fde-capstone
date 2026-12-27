"""Step 1.3: the data on a bad day.

`sample.json` holds 40 contracts from this season's contracts mailbox, as text. Before anyone promises a system that
reads them, this step measures how often each kind of trouble from step 0.2 turns up in real contracts: a missing
currency, a rate per person, a date written in numbers, a missing release period, missing cancellation terms, and
cancellation terms in a sentence instead of under a label. Run it with `python main.py`.
"""

import json
import re
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

from pydantic import BaseModel, ConfigDict

HERE = Path(__file__).parent

# The kinds of trouble, in the order a report lists them when two are found equally often.
TRAPS = ("no_currency", "per_person", "numeric_dates", "no_release", "no_cancellation", "cancellation_in_prose")
# What each trap means, for the report.
MEANING = {
    "no_currency": "no currency stated",
    "per_person": "a rate per person, not per unit",
    "numeric_dates": "dates written in numbers, such as 1/6/27",
    "no_release": "no release period",
    "no_cancellation": "no cancellation terms",
    "cancellation_in_prose": "cancellation terms in a sentence, with no 'Cancellation:' label",
}
CURRENCY = re.compile(r"\b(?:GBP|EUR)\b|[£€]")
PER_PERSON = re.compile(r"\bper person\b", re.IGNORECASE)
NUMERIC_DATE = re.compile(r"\b\d{1,2}/\d{1,2}/\d{2}(?:\d{2})?\b")
RELEASE = re.compile(r"\brelease", re.IGNORECASE)
CANCELLATION = re.compile(r"\bcancel", re.IGNORECASE)
CANCELLATION_LABEL = re.compile(r"\bCancellation:")


class SampleContract(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    id: str
    supplier: str
    text: str


def traps_in(text: str) -> set[str]:
    """The traps found in one contract's text, using the patterns above.

    - no_currency: no GBP, EUR, £ or €.
    - per_person: the words "per person", in any case.
    - numeric_dates: a date such as 1/6/27 or 01/06/2027.
    - no_release: no word starting "release", in any case.
    - no_cancellation: no word starting "cancel", in any case.
    - cancellation_in_prose: a word starting "cancel", and no "Cancellation:" label.
    """
    found = set()
    if not CURRENCY.search(text):
        found.add("no_currency")
    if PER_PERSON.search(text):
        found.add("per_person")
    if NUMERIC_DATE.search(text):
        found.add("numeric_dates")
    if not RELEASE.search(text):
        found.add("no_release")
    if not CANCELLATION.search(text):
        found.add("no_cancellation")
    elif not CANCELLATION_LABEL.search(text):
        found.add("cancellation_in_prose")
    return found


def trap_counts(contracts: list[SampleContract]) -> dict[str, int]:
    """How many contracts have each trap, for every trap in TRAPS order, zero included."""
    counts = dict.fromkeys(TRAPS, 0)
    for contract in contracts:
        for trap in traps_in(contract.text):
            counts[trap] += 1
    return counts


def percent(part: int, whole: int) -> int:
    """`part` as a whole percentage of `whole`, halves rounded up; 0 when `whole` is 0. Given: nothing to write."""
    if whole == 0:
        return 0
    return int((Decimal(part) * 100 / whole).quantize(Decimal(1), rounding=ROUND_HALF_UP))


def report(contracts: list[SampleContract]) -> list[str]:
    """One line per trap found at least once, most often first (ties in TRAPS order), then one line for the clean:

    "<meaning>: <n> of <total> (<percent>%)", with the meaning from MEANING and the percent from `percent`.
    Last: "no trap at all: <n> of <total> (<percent>%)".
    """
    total = len(contracts)
    counts = trap_counts(contracts)
    found = sorted((trap for trap in TRAPS if counts[trap]), key=lambda trap: -counts[trap])
    lines = [f"{MEANING[trap]}: {counts[trap]} of {total} ({percent(counts[trap], total)}%)" for trap in found]
    clean = sum(not traps_in(contract.text) for contract in contracts)
    lines.append(f"no trap at all: {clean} of {total} ({percent(clean, total)}%)")
    return lines


def load(path: Path = HERE / "sample.json") -> list[SampleContract]:
    """The sample in `sample.json`. Given: nothing to write."""
    return [SampleContract.model_validate(item) for item in json.loads(path.read_text(encoding="utf-8"))["contracts"]]


if __name__ == "__main__":
    for line in report(load()):
        print(line)
