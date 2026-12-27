# Milestones, acceptance and change control

## Concept

Step 2.1 agrees what is built, and step 2.2 what could go wrong. Neither says in what order the work is done, how long it takes, how the customer accepts each part, or what happens when someone asks for something new in week five. Someone always does. This step plans the build as **milestones**, ties each one to the criteria it is accepted by, and gives the scope a **change control**: a way to change it in the open.

## Theory

**Milestones as thin slices.** A milestone is a piece of the build that works from start to end and that the customer can see: "one contract in, one proposed row out, on the contracts team's screen", not "the database layer". Each milestone in `plan.json` names the scope items it delivers (from step 2.1), the draft criteria that accept it, and its estimate. Every scope item is delivered by some milestone; one that no milestone delivers is in the scope and in nobody's plan.

**Acceptance by criteria, drafted now and signed in Module 3 ([step 3.1, "From 'accurate' to criteria you can measure"](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/course/exercises/30/README.md)).** Each milestone is accepted by named criteria such as C1, "every proposed release period matches the agreed reading". They are drafts here: Module 3 turns them into the eval specification that the contracts lead signs, with a golden set and a pass mark. Naming them now means the question "is M3 done?" already has an answer that is not someone's mood. A milestone accepted by nothing is accepted whenever someone gets tired of it, and a criterion no milestone uses is one nobody will check. Each milestone has its own id and a slice described in words.

**Estimates as ranges.** "Five days" is a promise; "four to six days" is an estimate, with its uncertainty in view. Each milestone's estimate is a range of whole working days, from at least one. A range wider than three times its low end, such as 5 to 20, says the slice is not understood well enough to plan: split it into slices that are. The plan's total is the lows added up and the highs added up: at acme-travel, 12 to 34 days, which the gaps in the draft make wider than it needs to be.

**Change control.** A change request names what to add or remove, why, and who asks. Applying it makes a **new version** of the scope: the version number goes up, the history gains a line that says what changed, from whom and why, and the sign-off is **cleared**, because nobody has agreed the new version yet. That last part is what makes change control worth having: the contracts lead can ask for the allocation to be read too (CR1), and the sponsor still decides whether it is paid for, by signing version 2 or not. A change with no reason, from a role nobody knows, or that changes nothing, is refused, and so is one that adds an item without a scope id such as S6 or with fewer than six words to it.

**What the code checks, and what it cannot.** The code checks that every milestone delivers and is accepted by something real, that estimates are usable ranges, that every scope item is in a milestone, and that a change makes an honest new version. Whether the slices are thin enough, the estimates right, or a change worth its cost, the team and the sponsor judge.

## Check questions

```question
id: thin-slice
prompt: Which milestone is a thin slice?
options:
  - '"The database tables for contracts and rows"'
  - '"One contract in, one proposed row out, on the contracts team''s screen"'
  - '"All six fields, for every supplier"'
answer: '"One contract in, one proposed row out, on the contracts team''s screen"'
explanation: >-
  A thin slice works from start to end and someone at the customer can see it. Database tables are a layer, and
  "every field for every supplier" is the whole build. [Course 2's capstone](https://github.com/IcodeNet/icode-course-fde-models/blob/main/docs/course-plan.md) and this course's [Module 4](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/docs/course-plan.md), both coming soon, build this way.
```

```question
id: wide-range
prompt: A milestone is estimated at 5 to 20 days. What does the plan do?
options:
  - Takes 20, to be safe
  - Splits the slice, because a range that wide means it is not understood well enough to plan
  - Takes the middle, 12.5
answer: Splits the slice, because a range that wide means it is not understood well enough to plan
explanation: >-
  Picking a number from a wide range hides the uncertainty instead of reducing it. A smaller slice can be estimated,
  delivered and accepted, and what it teaches narrows the next estimate.
```

```question
id: change-sign-off
prompt: The contracts lead's change request adds reading the allocation. Why does the new version have no sign-off?
options:
  - Because the code forgot to copy it
  - Because the sponsor signed version 1, and nobody has agreed version 2 yet; the sponsor decides whether the change is paid for
answer: Because the sponsor signed version 1, and nobody has agreed version 2 yet; the sponsor decides whether the change is paid for
explanation: >-
  A change that keeps the old sign-off lets scope grow without the person who pays for it agreeing. Clearing it is how
  step 0.1's map knows the scope stage is open again.
```

```question
id: draft-criteria
prompt: In your own words, why do the milestones name draft criteria now, before Module 3 signs the eval specification?
answer: >-
  So that each milestone already has a definition of done that is not a matter of opinion. The criteria can still be
  sharpened, with a golden set and a pass mark, in Module 3; their names and meaning are agreed now, and the
  milestones point to them.
explanation: >-
  Acceptance agreed after the work is acceptance argued about. Drafting the criteria with the plan keeps the build and
  its tests pointing at the same thing.
```

## Hands-on

`main.py` holds `STAKEHOLDERS`, `WIDEST`, `MIN_WORDS`, the `Scope`, `Milestone`, `Change` and `Plan` models, and `load`. Write three functions, and read `test_main.py` first:

- `milestone_problems(milestones, scope, criteria)`: every problem with the milestones, then every scope item no milestone delivers, in the order and wording of the docstring.
- `total_estimate(milestones)`: the lows added up and the highs added up.
- `apply_change(scope, change)`: a new `Scope`, or a `ValueError` with the docstring's message. Do not change the scope passed in: build a new one.

Press **Run tests**. Then run it, in a second terminal in the `course` folder:

```sh
source .venv/bin/activate
cd .workshop/tracks/python/playgrounds/24   # this step's folder: 24 is step 2.3
python main.py
```

It prints four problems with the draft milestones (M3's unknown criterion C9 and its wide range, M4's missing scope item and its estimate from zero days), the estimate of 12 to 34 working days, and the scope's version 2, signed off by nobody yet, with its history.

## Recap and next

The plan is a set of thin slices, each accepted by named criteria and estimated as a range, and the scope changes only as a new version that someone signs. **Next:** the Module 2 recap, then Module 3 ([step 3.1, "From 'accurate' to criteria you can measure"](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/course/exercises/30/README.md)), which turns the draft criteria into success criteria written as evals that the contracts lead signs.
