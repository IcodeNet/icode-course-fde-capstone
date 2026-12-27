# The workflow as it really happens

## Concept

Step 1.1 leaves a set of checked notes: events and opinions, each with its id. Notes are still a pile. Nobody can yet say how long one contract takes, where the mistakes get in, or which part of the work the sponsor has never seen. This step puts the events in order, as the **workflow**: each step of the work on one contract, as it really happens.

## Theory

**A step, observed.** `workflow.json` holds eight steps, built from the notes of step 1.1, and each one cites the notes it comes from. A step names the person's role, the tool used, the minutes it takes each time, its **share** (the fraction of contracts it happens for), which fields are typed by hand, and which step of the process document it matches, or `null` when the document does not have it.

| Step | What happens | Share | From |
|---|---|---|---|
| S2 | Type the six fields into the catalogue spreadsheet | every contract | N7, N8 |
| S4 | Ask the supplier for a missing release period, and wait | a quarter of contracts | N9 |
| S5 | Type the release period again, into the allocation tracker (the list of rooms each supplier holds for acme-travel, with their release dates) | every contract | N7, N12 |

The minutes are estimates from what people described and what you watched. A share matters as much: chasing a supplier takes 4 minutes, but only for a quarter of the contracts, so it adds 1 minute per contract on average. Waiting does not cost anyone's minutes; it costs days. The map still records where the work waits, here for a supplier's answer in step S4, two days in one case (N9), and the brief says so separately.

**Three numbers and two lists.**

- **Minutes per contract**: each step's minutes times its share, added up. At acme-travel it is 23.3 minutes. Times are `Decimal` values, so 0.1 plus 0.2 is exactly 0.3.
- **Hours per week**: minutes per contract, times the contracts that arrive each week (30 in January, from the IT lead's count, N15), divided by 60, to one decimal place. At acme-travel it is 11.7 hours a week. This is the **baseline**: the cost today, which the success criteria in Module 3 and the adoption number in Module 5 compare against.
- **Typed by hand**: every field a person types, and in which steps. The release period is typed twice, once into the catalogue and once into the allocation tracker (the list of rooms each supplier holds for acme-travel, with their release dates). Every manual typing is a chance for a mistake, and a field typed twice can disagree with itself.
- **Against the process document**: the observed steps the document does not have, and the documented steps nobody was seen doing. At acme-travel four steps are missing from the document: they are the workarounds people invented to catch the expensive mistakes. One documented check, a second person reading every cancellation term, was not seen done in week one.

**Why the gaps matter.** The workarounds are where the real problem shows: people check dates on a supplier's website and read per-person rates twice because those are the mistakes that cost money. A system built from the process document would automate the typing and keep all four workarounds. The step that is documented and not done is a risk the sponsor probably believes is covered.

**What the code checks, and what it cannot.** The code does the arithmetic and finds the gaps. Whether the minutes are right, and whether eight steps cover the work, depends on how well you watched. The brief gives the numbers as estimates, with their evidence.

## Check questions

```question
id: share
prompt: Chasing a supplier for a missing release period takes 4 minutes, for a quarter of contracts. How many minutes does it add per contract on average?
options:
  - "4"
  - "1"
  - "0.25"
answer: "1"
explanation: >-
  Minutes times share: 4 × 0.25 = 1. Counting the full 4 minutes for every contract overstates the cost; leaving the
  step out because it is rare understates it, and hides a wait of two days.
```

```question
id: waits
prompt: The same step makes the contracts assistant wait two days for the supplier. Why does the wait not count in hours per week?
options:
  - Because waiting is not a problem
  - Because nobody is working while they wait, so it costs time to the contract, not people's hours; the brief reports it separately
answer: Because nobody is working while they wait, so it costs time to the contract, not people's hours; the brief reports it separately
explanation: >-
  Hours per week measures the team's effort, which a system can give back. A two-day wait delays a contract reaching
  the catalogue, which is a different cost with a different fix.
```

```question
id: undocumented
prompt: Four observed steps are not in the process document. What do they most likely show?
options:
  - That the team does not follow the process
  - The workarounds people use to catch the mistakes that cost money, which is where the real problem is
  - Steps that can be removed
answer: The workarounds people use to catch the mistakes that cost money, which is where the real problem is
explanation: >-
  Nobody adds a step to their own day for nothing. A check on dates and a second reading of per-person rates point
  straight at the traps in step 0.2, and a system that keeps them has not solved the problem.
```

```question
id: baseline
prompt: In your own words, why does the brief need the baseline of 11.7 hours a week?
answer: >-
  It is the cost of the work today, measured before anything is built. The success criteria and the adoption number
  later compare against it, so the customer can see what the system saves, rather than being told it saves time.
explanation: >-
  Without a baseline, "faster" has nothing to be faster than. It is cheap to measure in week one and impossible to
  measure once the old way of working has gone.
```

## Hands-on

`main.py` holds `NEEDED_FIELDS`, the `Step` and `Workflow` models, and `load`. Write four functions, and read `test_main.py` first:

- `minutes_per_contract(steps)`: each step's minutes times its share, added up, as a `Decimal`; no steps give zero.
- `hours_per_week(steps, contracts_per_week)`: minutes per contract times contracts per week, divided by 60, rounded to one decimal place with halves rounded up (`quantize` with `ROUND_HALF_UP`).
- `typed_by_hand(steps)`: each field typed at least once, with the ids of the steps that type it, fields in the order of `NEEDED_FIELDS` and then any other field in the order first typed.
- `against_process(workflow)`: the observed steps the document does not have, then the documented steps nobody was seen doing, with the wording in the docstring.

Press **Run tests**. Then run it, in a second terminal in the `course` folder:

```sh
source .venv/bin/activate
cd .workshop/tracks/python/playgrounds/12   # this step's folder: 12 is step 1.2
python main.py
```

## Recap and next

The workflow turns notes into a baseline (23.3 minutes a contract, 11.7 hours a week), a field typed twice, four workarounds and a check nobody does. **Next:** step 1.3 looks at the other half of the map, the data, on a bad day: how often each trap from step 0.2 turns up in this season's contracts.
