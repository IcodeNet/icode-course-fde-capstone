# The extractor's contract

## Concept

Module 3 ends with a signed specification and a gate that blocks build v0.3 on one guessed release period. Something has to pass that gate: the [supplier contract and rate extractor](https://github.com/IcodeNet/icode-travel-supplier-extractor), whose first version this module builds. Its thin build starts where the gate's rule starts: what the extractor hands on. A model's reply is data from outside the program. Before any model is called, this step decides how every value in a reply is read, and what happens to a value that does not fit.

## Theory

**One shape, read strictly.** The extractor hands on `Terms`: the six catalogue fields of [step 0.2](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/course/exercises/02/README.md), the **rate basis** (per unit, or per person) and the **occupancy** (how many people a per-person rate is for), and the list of **flagged** fields. Pydantic models hold them, as in [course 1, step 2.1](https://github.com/IcodeNet/icode-course-fde-python/blob/main/course/exercises/20/README.md).

| Field | Read when | Refused, so empty and flagged |
|---|---|---|
| `nightly_rate` | text such as "142" or "142.00": digits, then at most two decimal places, above zero, as a `Decimal` | the number 142.0, "£142", "142,00", "0" |
| `currency` | exactly "GBP" or "EUR" | "gbp", "€", "USD" |
| `season_start`, `season_end` | an ISO date such as "2027-06-01", a real day | "1/6/27", "2027-02-30" |
| `release_days` | a whole number from 0 to 365 | 14.0, "14", true, 366 |
| `cancellation` | exactly `free_until_days` (0 to 365) and `charge_percent` (0 to 100), whole numbers | a missing key, an extra key, text |

**Why money is text.** JSON numbers become floats in Python, and a float has rounded the amount before your code sees it. `Decimal("142.00")` is exact; `Decimal(142.0)` is whatever the float held. So the contract asks the model for money as text, and refuses a number, as [course 2, step 6.2](https://github.com/IcodeNet/icode-course-fde-models/blob/main/course/exercises/62/README.md) does for prices.

**Why a date is ISO only.** "1/6/27" is 1 June in Rhodes and 6 January in New York. The step 0.2 prototype read it the American way. An ISO date has one reading, so it is the only form accepted; anything else is a question for a person.

**Empty and flagged, never guessed.** Every field that is missing, null or unreadable becomes empty, and is flagged. The code repairs no value (step 4.2 may ask the model once more, for a reply that is not JSON at all): a reply that needs repairing may be wrong in other ways too, as [course 2, step 0.2](https://github.com/IcodeNet/icode-course-fde-models/blob/main/course/exercises/02/README.md) shows. A flagged field goes to a person in step 4.3, and the gate of step 3.3 counts a flagged field as not yet right, so a build that flags too much cannot pass either.

**What the code checks, and what it cannot.** The reading checks the form of each value. Whether 142.00 is the right rate for that contract is the golden set's question, in step 4.5.

## Check questions

```question
id: money-number
prompt: The model answers "nightly_rate" with the JSON number 142.0. What does read_terms do?
options:
  - Reads it as Decimal("142.0")
  - Leaves the rate empty and flags it, because a float has already rounded the amount
  - Rounds it to two decimal places
answer: Leaves the rate empty and flags it, because a float has already rounded the amount
explanation: >-
  142.0 happens to be exact; 0.1 is not, and the code cannot tell which it got. Asking for money as text, and refusing
  anything else, keeps every price exact from the reply to the catalogue.
```

```question
id: day-first
prompt: Why is "1/6/27" refused, rather than read as 1 June 2027?
options:
  - Because the year has two digits
  - Because day first and month first look the same, so any reading is a guess; only an ISO date has one reading
answer: Because day first and month first look the same, so any reading is a guess; only an ISO date has one reading
explanation: >-
  Step 0.2's prototype read it as 6 January. A person with the contract in front of them can tell; code cannot.
```

```question
id: flag-not-fail
prompt: A reply's currency is "€". Does the whole reply go to a person?
options:
  - Yes, because the reply is wrong
  - No, only the currency is left empty and flagged; the other fields are read as usual
answer: No, only the currency is left empty and flagged; the other fields are read as usual
explanation: >-
  One unreadable field should cost a person one check, not a whole contract. Step 4.2 sends a whole reply to a person
  only when it is not a JSON object at all.
```

```question
id: why-strict
prompt: In your own words, why does the extractor read the model's reply strictly instead of trying to make sense of it?
answer: >-
  Because a value that is made to fit looks like a fact, and nobody checks a fact. Reading strictly turns every doubt
  into an empty, flagged field that a person sees, and the gate counts it, so mistakes are caught instead of hidden.
explanation: >-
  This is step 0.2's rule, "never guess", applied to what the model says rather than to what the contract says.
```

## Hands-on

`main.py` holds `FIELDS`, `CURRENCIES`, the `MONEY` and `ISO_DATE` patterns, `LONGEST_RELEASE`, the `Cancellation`, `Reading` and `Terms` models, and `whole` (a whole number in range, with `True` and `False` refused). Write three functions, and read `test_main.py` first:

- `read_money(value)`: a `Decimal` from text that matches `MONEY` in full, after stripping, above zero; otherwise `None`.
- `read_date(value)`: a `date` from text that matches `ISO_DATE` in full and is a real day; otherwise `None`.
- `read_terms(raw)`: the reply read into `Terms`, by the rules in the docstring.

Press **Run tests**. Then run it, in a second terminal in the `course` folder:

```sh
source .venv/bin/activate
cd .workshop/tracks/python/playgrounds/40   # this step's folder: 40 is step 4.1
python main.py
```

It reads the six replies in `replies.json` and prints what each flags: nothing for the clean one and the rate per person; the rate given as a number; the day-first date; the euro sign; the missing release period.

## Recap and next

The extractor hands on one checked shape: exact money, one kind of date, numbers in range, and every doubt empty and flagged. **Next:** step 4.2 puts a model in front of it, on recorded replies.
