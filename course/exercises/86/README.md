# Demo, handover and the pattern updated

## Concept

Steps 8.1 to 8.3 run the engagement again with the kit. acme-excursions' demo and handover follow, as Modules 5 and 6 did for acme-travel. What makes the pattern reusable is the last move: the second engagement's lessons go back into it. Step 7.1's pattern has no trap for age bands; the next team at an activity provider would fall straight into it.

## Theory

**Demo and handover, with your own checks.** This step's folder holds `demo-script.md` and `handover/README.md`: the kit's two starters, filled with acme-excursions' name, as step 7.2's `new_engagement` writes them. Step 7.2's run writes its folder in a temporary folder that is gone afterwards, so these copies are the ones you keep. Write acme-excursions' demo script and handover pack in them, and check them with the code you wrote in [step 5.1](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/course/exercises/50/README.md) and [step 6.1](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/course/exercises/60/README.md). This step's tests do not check them: you have the checks, and running them on a new customer's documents is the reuse this module is about.

**The pattern, updated.** `pattern-v1.md` is [step 7.1](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/course/exercises/70/README.md)'s pattern; `pattern.md` is yours to update. `findings.json` now holds both engagements' findings: F1 to F8 from acme-travel, X1 to X5 from acme-excursions. The update keeps every rule of step 7.1, whose check is given here as it is, and two more: at least one trap ties to what acme-excursions taught, and the evidence cites both engagements, so the next reader sees that each trap held at more than one customer, or where it came from.

**What changed, for the practice lead.** `pattern_changes` lists the traps the new version removes, changes and adds. The practice lead reviews the changes, not the whole pattern again: in the given update, T3 changes (a child's price read as an adult's joins the per-person rate) and T6 and T7 are new (age bands drawn differently, and bands that must meet exactly with every age in one).

**What the code checks, and what it cannot.** The form of the update, its citations to both engagements, and the list of changes. Whether a new trap is general enough for a third customer is the practice lead's judgement.

## Check questions

```question
id: second-evidence
prompt: Why must the updated pattern's evidence cite both engagements?
options:
  - So the next reader sees which traps held at two customers, and which came from one
  - To make the pattern longer
answer: So the next reader sees which traps held at two customers, and which came from one
explanation: >-
  T3, a price read on the wrong basis, held at both (F2 and X2); T6 comes from acme-excursions alone (X1 and X5).
  Both are worth knowing, and differently.
```

```question
id: changes
prompt: What does the practice lead read first when the pattern is updated?
options:
  - The list of changed traps, then the evidence behind each
  - The whole pattern from the top
answer: The list of changed traps, then the evidence behind each
explanation: >-
  A review of what changed is quicker and more careful than a review of everything. It is the same idea as step
  4.4's diff before a load.
```

```question
id: why-untested
prompt: In your own words, why does this step leave the demo script and handover pack to your own checks?
answer: >-
  Because the point of the capstone is reuse: the checks from Modules 5 and 6 are mine, and running them on a new
  customer's documents shows whether they generalise. If they need changing for age bands, that is a finding for the
  pattern too.
explanation: >-
  A check that only works for its first customer is part of the engagement, not of the pattern.
```

## Hands-on

`main.py` holds step 7.1's constants, models and checks as they are (`trap_problems`, `pattern_problems`), `load_findings` and `traps`. `pattern-v1.md` is step 7.1's pattern, `findings.json` both engagements' findings, and `demo-script.md` and `handover/README.md` the kit's starters for the demo and the handover, which you write and check with your own code. Write two functions and the update, and read `test_main.py` first:

- `pattern_changes(old, new)`: the traps removed, changed and added.
- `update_problems(new, findings, customers)`: every problem with the update.
- `pattern.md`: start from `pattern-v1.md` and put in what the second engagement taught.

Press **Run tests**. Then run it, in a second terminal in the `course` folder:

```sh
source .venv/bin/activate
cd .workshop/tracks/python/playgrounds/86   # this step's folder: 86 is step 8.4
python main.py
```

It prints the changes, then the problems with your update, or that it is ready for the practice lead.

## Recap and next

The second engagement ends where the first did, with one more document: a pattern that now holds what two customers taught. **Next:** the recap, and an optional stretch.
