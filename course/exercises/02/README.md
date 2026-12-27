# Two scores for one prototype

## Concept

Step 0.1 maps the engagement: seven stages, each with a document and the person who signs it off. This step shows what goes wrong when the first stages are skipped. acme-travel's head of operations, the sponsor, asks for "the rates loaded from our supplier contracts into the catalogue". An engineer builds a prototype in two days, straight from that sentence, and demos it on six of this season's contracts. Every contract gets a rate, and the sponsor is delighted.

The next morning the contracts lead, who runs the team that retypes the contracts today, looks at the same output and finds a rate that is half what it should be, a season that starts in January, and a release period that no contract states. Both of them are right about the same output, because each is measuring something different. This step writes both measurements as code.

## Theory

**What the contracts team needs.** A supplier contract sets out what acme-travel pays a hotel and on what terms. The team retypes six fields from each one (the season's start and end are two) into the catalogue, which the itinerary builder prices holidays from:

| Field | What it is | Why a mistake costs money |
|---|---|---|
| `nightly_rate` | The price per room (or apartment, villa, studio) per night | A rate per person read as per room sells the room at half its cost |
| `currency` | The currency the supplier is paid in | A rate in euros priced as pounds is wrong by the whole exchange rate |
| `season_start`, `season_end` | The first and last dates the rate applies to | A holiday sold outside the season has no agreed rate |
| `release_days` | Unsold rooms go back to the supplier this many days before arrival | A room sold after its release date may no longer be acme-travel's to sell |
| `cancellation` | Free cancellation until so many days before arrival, then a share of the stay is charged | A customer told they can cancel free, when the supplier charges, costs acme-travel the difference |

`contracts.json` holds six invented contracts, each with the **agreed reading**: the value of each field as the contracts team reads it, or `null` where the contract does not state it. `prototype.json` holds what the prototype read from each. Both are read with the Pydantic models in `main.py`, with dates as `date`, as [Module 2 of course 1](https://github.com/IcodeNet/icode-course-fde-python/blob/main/course/exercises/20/README.md) teaches, and money as `Decimal`, as [step 6.2 of course 2](https://github.com/IcodeNet/icode-course-fde-models/blob/main/course/exercises/62/README.md) teaches.

**Six contracts, five kinds of trouble.**

| Contract | What the contract says | What the prototype did |
|---|---|---|
| acme-ct-01 | The cancellation terms are in a sentence, not under a heading | Left them out: the request was about rates |
| acme-ct-02 | "EUR 84.00 per person per night, based on two sharing" | Loaded 84.00 as the room rate, which is 168.00 |
| acme-ct-03 | No release period at all | Filled in 7 days, its default |
| acme-ct-04 | "Valid 1/6/27 to 15/9/27", day first, as in the UK and Greece | Read the start as 6 January |
| acme-ct-05 | A rate with no currency | Filled in GBP, its default |
| acme-ct-06 | Everything, clearly | Got everything right |

Two of those mistakes are guesses: the prototype filled a gap with a default instead of saying it did not know. A guess is worse than a gap, because it looks like a fact. So the rule for a field the contract does not state is strict: the right output is **no value, flagged for a person**. For a field the contract does state, a flag is safe and still not right, because a flagged field always goes to a person, who then does the work: a flagged field is a finding whether it is empty or filled in, and even when its value is the agreed one.

**Two scores.**

- `asked_score` measures the request as the sponsor said it: the share of contracts that have a rate in the output. Right or wrong does not count, because "the rates loaded" did not say. The prototype scores 100%.
- `needed_score` measures what the contracts team needs: the share of contracts whose output has no finding at all, across all six fields. The prototype scores 17%: one contract in six.

Neither number is a lie. The first measures the stated problem; the second measures the real one. The trouble is that nobody wrote down which one counts before the prototype was built. That is what this course's stages fix: discovery finds the real problem and the six fields (Module 1), the scope of work agrees what is built (Module 2), and the success criteria, written as evals and signed by the contracts lead, decide which score counts before any code exists (Module 3).

**Findings, in plain words.** A score says how much is wrong; a finding says what. `findings` writes one line per problem, naming the contract, the field, what the prototype gave and what the agreed reading is, in a form the contracts lead can check against the contract. A finding never quotes the contract's text: contracts hold supplier contacts' names and phone numbers, and findings go into reports and onto screens.

## Check questions

```question
id: which-score
prompt: The prototype scores 100% on asked_score and 17% on needed_score. Which should the demo report?
options:
  - 100%, because it is what the sponsor asked for
  - 17%, because it measures what the contracts team needs
  - Neither, until the sponsor and the contracts lead have agreed in writing which criteria count
answer: Neither, until the sponsor and the contracts lead have agreed in writing which criteria count
explanation: >-
  Either number reported alone misleads someone. The fix is to agree the success criteria before building, and to
  write them as evals that both people sign. Then the demo reports the agreed score, and nobody argues about it.
  Module 3 writes them.
```

```question
id: guess-or-gap
prompt: A contract states no currency. What is the right output for that field?
options:
  - GBP, because most of acme-travel's suppliers are paid in pounds
  - No value, flagged for a person to fill in
  - The currency of the supplier's last contract
answer: No value, flagged for a person to fill in
explanation: >-
  Any value filled in looks like a fact, and nobody checks a fact. A gap that is flagged reaches a person who can ask
  the supplier. "Most suppliers" is how a villa ends up priced in the wrong currency.
```

```question
id: flagged-stated
prompt: A contract states a release period of 14 days, and the output leaves it empty and flags it for a person. Does needed_score count that contract as right?
options:
  - Yes, because the output did not guess
  - No, because the value is in the contract, so a person still has to do the work the system was meant to do
answer: No, because the value is in the contract, so a person still has to do the work the system was meant to do
explanation: >-
  Flagging is safe and costs a person's time. The score counts only what the contracts team no longer has to do. A
  system that flags everything never guesses and saves nobody any work; Module 3 sets criteria that catch both.
```

```question
id: why-not-quote
prompt: Why does a finding name the field and the values, and never quote the contract's text?
answer: >-
  A contract can hold personal details, such as a supplier contact's name and phone number, and findings go into
  reports, logs and screens that more people see. The contract id, the field and the two values are enough for the
  contracts lead to check it against the contract.
explanation: >-
  Data protection means keeping personal data to what a task needs. Module 2 lists where the engagement's data goes
  and who may see it.
```

## Hands-on

`main.py` holds the models (`Cancellation`, `Terms`, `Contract`, `Extraction`), `NEEDED_FIELDS`, `show`, which writes a value as a person reads it, and the two loaders. Write three functions, and read `test_main.py` first:

- `asked_score(contracts, outputs)`: the share of contracts with an output that has a nightly rate. An output for a contract that is not in the list does not count, and no contracts scores `0.0`.
- `findings(contracts, outputs)`: every problem, in the order of the contracts, then in the order of `NEEDED_FIELDS`, with the exact wording in the docstring. Compare money as `Decimal`, so `120` and `120.00` are the same amount.
- `needed_score(contracts, outputs)`: the share of contracts with an output and no finding at all. `findings` does most of the work.

Press **Run tests**. Red at the start is normal.

**Then run it**, in a second terminal in the `course` folder:

```sh
source .venv/bin/activate
cd .workshop/tracks/python/playgrounds/02   # this step's folder: 02 is step 0.2
python main.py
```

It prints both scores and the five findings. Read them as the contracts lead would: each one is a question for the second week of the engagement.

## Recap and next

One prototype has two honest scores, 100% and 17%, because nobody agreed which one counts before it was built. Guesses that look like facts, and fields nobody asked about, are where the money goes. **Next:** the Module 0 recap, then Module 1, discovery: how the six fields, and the real problem behind them, are found in week one.
