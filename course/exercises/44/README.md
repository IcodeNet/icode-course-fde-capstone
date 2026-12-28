# Rules in code, and a person for the rest

## Concept

Step 4.2 leaves terms read strictly, and a reason for each contract a person must read. Some mistakes are invisible to any reading: a season that ends before it starts is two valid dates, and a rate per person with nobody saying for how many is a valid price. Those are rules about the business, and rules belong in code that tests can check, not in a prompt a model may follow or not. This step applies them, and puts every proposed row in front of a person, as the scope agreed.

## Theory

**Rules the model may not decide.** The holiday and travel portfolio's rule is "rules in code, language in the model": the model reads and writes language, and ordinary code works out prices, dates and money. [Course 2, step 2.4](https://github.com/IcodeNet/icode-course-fde-models/blob/main/course/exercises/26/README.md) checks a model's answer against the hotel's facts the same way. Here:

| Rule | Field flagged | Why it matters |
|---|---|---|
| The rate has a basis: per unit or per person | `nightly_rate` | Without it nobody knows what the price buys |
| A rate per person has its occupancy | `nightly_rate` | 84.00 per person, two sharing, is 168.00 a room: step 0.2's half-price room |
| The currency is one the supplier is paid in | `currency` | A villa priced in the wrong currency is wrong by the exchange rate |
| The season ends after it starts | `season_end` | A misread date can swap them |
| The release period is shorter than the season | `release_days` | A release period as long as the season means a misread number |

**The unit rate.** The catalogue prices per unit (room, suite, apartment, villa, studio) per night. A rate per unit is used as it is; a rate per person is multiplied by the occupancy, and only when the occupancy is stated. Code does the multiplication, so it can be tested; the model only reports what the contract says.

**Exactly, however long the number.** `Decimal` adds and multiplies in a **context**: a setting that says how many significant digits (digits from the first one that is not zero) an answer keeps. The default context keeps only 28, and rounds the rest without an error: past that, `Decimal("123456789012345678901234567.89") * 2` is rounded to 246913578024691357802469135.8, and a penny is lost without an error. No real nightly rate is that long, but a model's reply can hold any text, and step 4.2 reads any number of digits. So `unit_rate` multiplies in its own context (`decimal.localcontext()`), with enough digits for the whole answer: the digits of the rate, plus those of the occupancy, plus one. A product never has more digits than its two numbers together (99 × 99 is 9801: four digits from two and two), so those two counts are already enough, and the one extra digit is a spare that costs nothing. The test checks a 62-digit rate for twelve people, so a fixed setting such as 29 or 50 digits fails it.

**Every row waits for a person.** Scope item S5 of [step 2.1](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/course/exercises/20/README.md)'s scope of work says nothing enters the catalogue until a person approves it, so every extraction becomes a **review item**: the proposed row and the checks a person must make. The queue is sorted so the riskiest work comes first:

| Priority | When |
|---|---|
| 0 | The whole contract must be read: step 4.2 sent it to a person |
| 1 | A check names a costly field: the release period or the cancellation terms, where interview notes N4 and N5 of [step 1.1](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/course/exercises/10/README.md) say the money is lost |
| 2 | Any other check |
| 3 | Nothing to check: approve as read |

Human approval for agents' actions is taught in depth in [LangChain and LangGraph](https://github.com/IcodeNet/langchain-langgraph-course) and in [course 3, MCP servers and agent skills for customer systems](https://github.com/IcodeNet/icode-course-fde-agents); here the approval is one field on a review item, which step 4.4 refuses to load without.

**What the code checks, and what it cannot.** The rules catch what is impossible or unstated. A rate that is possible and wrong, such as 142.00 where the contract says 124.00, passes every rule: that is the golden set's job in step 4.5, and the reviewer's.

## Check questions

```question
id: per-person
prompt: A contract gives EUR 84.00 per person per night, and the model reports occupancy 2. What does the catalogue row hold?
options:
  - 84.00, because that is the price in the contract
  - 168.00, because code multiplies a rate per person by the stated occupancy to get the unit rate
  - Nothing, because rates per person are always flagged
answer: 168.00, because code multiplies a rate per person by the stated occupancy to get the unit rate
explanation: >-
  Only a rate per person with no occupancy stated is flagged. The multiplication is code, so a test checks it, rather
  than a model doing arithmetic in its head.
```

```question
id: rules-in-code
prompt: Why are these rules in code and not in the prompt?
options:
  - Because prompts cannot mention dates
  - Because code applies a rule the same way every time and a test can prove it, while a model may follow an instruction or not
answer: Because code applies a rule the same way every time and a test can prove it, while a model may follow an instruction or not
explanation: >-
  The prompt can still ask for the season dates in order; the code checks that they are, whatever the model did.
```

```question
id: queue-order
prompt: Which item does the contracts team review first?
options:
  - The cleanest one, to get through the queue quickly
  - A contract step 4.2 sent to a person, then rows with a costly field to check, then other checks, then rows to approve as read
answer: A contract step 4.2 sent to a person, then rows with a costly field to check, then other checks, then rows to approve as read
explanation: >-
  The order puts people's attention where mistakes cost most. Rows with nothing to check still wait for approval, so
  nothing reaches the catalogue unseen.
```

```question
id: possible-wrong
prompt: In your own words, which mistakes do the rules in this step miss, and what catches them?
answer: >-
  A value that is possible and wrong, such as a plausible rate or release period that is not the one in the contract,
  breaks no rule. The golden set catches such mistakes before release, and the person approving each row catches them
  in daily work.
explanation: >-
  Rules, evals and people each catch a different kind of mistake; the thin build uses all three.
```

## Hands-on

`main.py` holds `FIELDS`, `COSTLY_FIELDS`, the models of steps 4.1 and 4.2, `ReviewItem` and `load`. `extractions.json` holds seven invented results of step 4.2 and the currencies each supplier is paid in. Write three functions, and read `test_main.py` first:

- `unit_rate(rate, basis, occupancy)`: the rate per unit, or `None`, multiplied exactly.
- `rule_flags(terms, paid_in)`: every rule broken, as (field, reason), in the docstring's wording.
- `review_queue(extractions, currencies)`: a review item for every extraction, sorted by priority, then case id.

Press **Run tests**. Then run it, in a second terminal in the `course` folder:

```sh
source .venv/bin/activate
cd .workshop/tracks/python/playgrounds/44   # this step's folder: 44 is step 4.3
python main.py
```

It prints the queue: the cut-off contract first, then the missing release period, then a swapped season, a villa priced in euros by a supplier paid only in pounds, a rate per person with no occupancy, and two rows to approve as read, one of them at 168.00 a room.

## Recap and next

Rules in code catch the impossible and the unstated, the unit rate is worked out by code, and every row waits for a person, the riskiest first. **Next:** step 4.4 loads the approved rows into the catalogue, safely enough to repeat.
