# Discovery with the starter kit

## Concept

Module 7 ends with a pattern and a starter kit, and a pattern is only reusable if it is reused. This module runs the engagement again for a second customer, acme-excursions: an invented activity provider on Rhodes that sells boat trips, jeep safaris and dives, and whose supplier contracts price per person by age band. The lessons are shorter than Module 1's: the rules are the ones you have already written, and the work is noticing where the second customer differs. Step 7.2's kit made the folder ([step 7.2](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/course/exercises/72/README.md)); discovery starts in it.

## Theory

**The same questions, a new customer.** [Step 1.1](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/course/exercises/10/README.md) kept events apart from opinions, [step 1.3](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/course/exercises/14/README.md) profiled a sample of contracts, and [step 1.4](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/course/exercises/16/README.md) wrote the brief that cites them. `interviews.md` holds acme-excursions' notes, E1 to E12. `profile.json` counts the traps in 40 of its contracts. The first trap is new: more than half price by age band, and every supplier draws the bands its own way (E7).

**Shares, rounded once.** `trap_shares` turns each count into a whole percentage, rounded half up: 9 of 40 is 22.5%, which is 23%.

**The brief, checked.** The kit's template gives the six sections. The brief's check is step 1.4's, shorter:
- The stated problem cites a note (here the sponsor's, E8). The code checks that it cites a note, not whose note it is: that the stated problem is the sponsor's words is for you to see.
- Every line of the real problem rests on an event; an opinion alone does not count.
- Every cited id is a note, or `[profile]`.
- The Data section gives every share as a whole number.
- One owner, a role at acme-excursions, never the forward deployed engineer, with or without a leading `- `, as in step 1.4.

**What the code checks, and what it cannot.** The form of the brief and its links to the evidence. Whether the real problem is the right one (children's prices and cut-offs, not "an AI that reads contracts") is for you and the sponsor, as in Module 1.

## Check questions

```question
id: new-trap
prompt: Which trap does acme-excursions have that acme-travel did not?
options:
  - Contracts with no currency
  - Prices by age band, drawn differently by every supplier
answer: Prices by age band, drawn differently by every supplier
explanation: >-
  55% of the sample price by age band (E7). The pattern of Module 7 has no trap for it yet; step 8.4 adds one.
```

```question
id: opinion-again
prompt: 'The contracts lead says "the prices for children are where we lose money" (E10). Can that line alone carry the real problem?'
options:
  - Yes, the contracts lead knows best
  - No, the real problem rests on events, such as the child price typed as the adult price for a season (E2)
answer: No, the real problem rests on events, such as the child price typed as the adult price for a season (E2)
explanation: >-
  E10 may be right, and it is one person's belief. E2 is what happened. The brief cites both, and the check needs
  the event.
```

```question
id: kit
prompt: In your own words, what did the starter kit save you in this step?
answer: >-
  The folder, the brief's template with acme-excursions' name in it and no trace of acme-travel, and the knowledge of
  which checks to run. The thinking (what the real problem is) still had to be done again for the new customer.
explanation: >-
  A kit removes the copying, not the discovery. That is why the pattern's first trap is building what the sponsor's
  sentence asks for.
```

## Hands-on

`main.py` holds `SECTIONS`, `STAKEHOLDERS`, `ENGINEER`, `OTHER_SOURCES`, the patterns, the `Profile` model, `read_notes`, `load_profile`, `headings`, `sections` and `cited`. Write two functions and the brief, and read `test_main.py` first:

- `trap_shares(profile)`: each trap's whole percentage.
- `brief_problems(brief, notes, shares)`: every problem, in the docstring's order and wording.
- `discovery-brief.md`: acme-excursions' brief, under the kit's headings.

Press **Run tests**. Then run it, in a second terminal in the `course` folder:

```sh
source .venv/bin/activate
cd .workshop/tracks/python/playgrounds/80   # this step's folder: 80 is step 8.1
python main.py
```

It prints the shares, then the problems with your brief, or that it is ready for the sponsor.

## Recap and next

The second discovery runs on the same rules, faster, and finds the trap the first customer did not have. **Next:** step 8.2 agrees the scope and the signed specification for contracts priced by age band.
