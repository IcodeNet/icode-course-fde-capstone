# The data on a bad day

## Concept

Step 1.2 maps the work: who does what, for how long, and where the release period is typed twice. It says nothing about the contracts themselves. Step 0.2 shows five kinds of trouble on six contracts, but six contracts prove only that the trouble exists. Before anyone promises the sponsor a system, discovery measures how often each kind turns up in the customer's real data. Every dataset looks fine on its best day; this step looks at the bad days.

## Theory

**A sample, not the whole mailbox.** Step 1.2's shares are the team's estimates; the sample measures them, and the brief uses the measured figures. The IT lead counts 142 contracts in the mailbox this season (N15). `sample.json` holds 40 of them, as text: invented, and written the many ways suppliers write. Forty is enough to see how common each trap is, and few enough to read through by eye when a number looks strange. A share from a sample is an estimate: with 40 contracts, one contract more or less moves a figure by 2.5 points, so the brief gives shares in whole percentages, not decimals.

**Six traps, found with patterns.** A data profile uses the simplest test that works, here a regular expression (a short text pattern that the code searches for) for each trap:

| Trap | Found when the text | Why it matters (step 0.2) |
|---|---|---|
| `no_currency` | has no GBP, EUR, £ or € | a default currency is a guess that looks like a fact |
| `per_person` | says "per person", in any case | read as per room, the room sells at half its cost |
| `numeric_dates` | has a date such as 1/6/27 or 01/06/2027 | day first in the UK and Greece, month first in the US |
| `no_release` | has no word starting "release" | someone has to email the supplier and wait (step 1.2's S4) |
| `no_cancellation` | has no word starting "cancel" | the customer's terms cannot be set |
| `cancellation_in_prose` | mentions cancelling but has no "Cancellation:" label | the slow kind to read (N8) |

`GBP` and `EUR` count only as whole words, so a code inside another word does not count as a currency. A pattern can be fooled, and that is acceptable here: the profile tells the brief how big each problem is. Reading each contract correctly is the extractor's job, in Module 4, and the golden set in Module 3 takes one contract with each trap from this list.

**The report.** One line per trap that turns up, most common first, then the share with no trap at all. At acme-travel the release period is missing from 28% of the sample, and only 38% of contracts have none of the six traps. That second number is the one the sponsor needs to hear: most contracts are not the clean case a demo shows. Percentages are whole numbers with halves rounded up, so 1 of 8 is 13%.

**The people behind the data.** A data profile also records who owns the data and how it can be read: the contracts arrive as PDF attachments in a shared mailbox (N14), and they carry supplier contacts' personal details (N17). Step 1.4's brief puts these beside the numbers, and Module 2 decides what may be done with them.

## Check questions

```question
id: why-profile
prompt: Step 0.2 already shows that rates per person exist. What does this step add?
options:
  - Nothing, it repeats step 0.2
  - How often each trap turns up in real contracts, so the brief can say how big each problem is and the golden set can cover each one
  - A fix for each trap
answer: How often each trap turns up in real contracts, so the brief can say how big each problem is and the golden set can cover each one
explanation: >-
  Six hand-picked contracts show that a trap exists. A sample says whether it is 1 contract in 100 or 1 in 4, which
  changes what the scope promises and which cases the evals must include.
```

```question
id: clean-share
prompt: Only 38% of the sample has none of the six traps. What does that mean for a demo on a clean contract?
options:
  - The demo shows the usual case
  - The demo shows a minority case; most of the contracts the team handles have at least one trap
answer: The demo shows a minority case; most of the contracts the team handles have at least one trap
explanation: >-
  A demo on a clean contract looks like the prototype in step 0.2: perfect, and unlike the real mailbox. Module 5's
  demo runs a case the customer chooses, for the same reason.
```

```question
id: pattern-limits
prompt: 'A contract says "Cancellations: see attached schedule". Which traps does the profile find for cancellation?'
options:
  - no_cancellation, because the terms are not in the text
  - cancellation_in_prose, because it mentions cancelling and has no "Cancellation:" label
  - None
answer: cancellation_in_prose, because it mentions cancelling and has no "Cancellation:" label
explanation: >-
  The pattern sees a word starting "cancel" and no label. A person sees that the terms are somewhere else. The
  profile is an estimate of size, and the lesson says so; the extractor has to do better, and the evals check it.
```

```question
id: sample-size
prompt: In your own words, why does the brief give the sample's shares as whole percentages, and say they come from 40 contracts?
answer: >-
  With 40 contracts one contract moves a share by 2.5 points, so decimals would claim more precision than the sample
  has. Saying "a sample of 40" tells the reader how much weight the numbers can bear.
explanation: >-
  Numbers in a brief get repeated in meetings without their caveats. Writing the sample size next to them keeps the
  caveat attached.
```

## Hands-on

`main.py` holds `TRAPS` in the order ties are listed, `MEANING`, a pattern for each trap, the `SampleContract` model, `percent` and `load`. Write three functions, and read `test_main.py` first:

- `traps_in(text)`: the set of traps found in one contract, by the rules in the docstring. A contract with no cancellation terms is `no_cancellation` only, not also `cancellation_in_prose`.
- `trap_counts(contracts)`: how many contracts have each trap, for every trap, zero included, in `TRAPS` order.
- `report(contracts)`: one line per trap found, most often first, ties in `TRAPS` order, then the line for contracts with no trap, worded as in the docstring.

Press **Run tests**. Then run it, in a second terminal in the `course` folder:

```sh
source .venv/bin/activate
cd .workshop/tracks/python/playgrounds/14   # this step's folder: 14 is step 1.3
python main.py
```

## Recap and next

The sample shows the bad day in numbers: 28% with no release period, a quarter with dates in numbers, a fifth with no currency, and only 38% with no trap at all. **Next:** step 1.4 puts the notes, the workflow and the data on one page, the discovery brief, and checks that every line of it rests on evidence.
