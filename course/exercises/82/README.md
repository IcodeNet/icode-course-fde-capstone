# Scope and success criteria

## Concept

Step 8.1 leaves acme-excursions' brief. Modules 2 and 3 turned acme-travel's brief into a scope and a signed specification; this step does both again, in one step: the specification with step 3.2's rules, adapted, and the scope with short checks taken from step 2.1's (listed under **The scope** below). The difference is in the specification: a reading now holds a list of age bands, not one nightly rate, so the golden set's traps and its consistency rules change.

## Theory

**The scope.** `scope-of-work.md` has [step 2.1](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/course/exercises/20/README.md)'s four sections, and the given `scope_problems` runs short checks taken from step 2.1's, and only these: the four sections in order and none empty, items with their ids, every item in scope citing the brief's real problem, two exclusions or more, and every assumption confirmed by a role. Step 2.1's other rules, such as an id used twice, a Goal too short, or an item both in and out of scope, are not checked here: read your scope against them yourself.

**The specification.** `eval-spec.json` is acme-excursions' golden set: ten invented contracts, their agreed readings and their traps, signed by the contracts lead. Its check is [step 3.2](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/course/exercises/32/README.md)'s, adapted:
- Each of the four traps (age bands, child free, no cut-off, cancellation in a sentence) is covered twice, and one case is clean. Step 3.2 asked for two clean cases and three critical ones in a set of thirty; this set of ten asks for one clean case and two critical ones, so that the minimums stay a small share of the set.
- The profile's fifth trap, no currency (10%), is not one of the four, on purpose. A missing currency needs no case of its own: step 8.3's strict reading leaves it empty and flags it, as [step 4.1](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/course/exercises/40/README.md)'s does, and the currency a supplier is paid in is a rule in code, as in [step 4.3](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/course/exercises/44/README.md). The ten cases are spent on the traps that age bands make new or costlier.
- A reading agrees with its traps both ways: "age bands" if and only if there is more than one band; "child free" if and only if a band costs 0; "no cut-off" if and only if no cut-off is agreed.
- Each critical case holds a costly trap (age bands or no cut-off), and there are at least two.
- The pass mark is above a half and at most 1, compared as fractions; the signature is the contracts lead's, on or after the day the draft was prepared, and neither date is after today.
- Dates are read strictly: exactly YYYY-MM-DD, so `2027-02-17T00:00:00` is refused when the file is loaded, and the version is a whole number, not text such as `"1"`.

**What the code checks, and what it cannot.** The scope's form and its traces, the specification's coverage, consistency and signature. Whether ten cases are enough (they are a teaching set, as [step 3.3](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/course/exercises/34/README.md) says), or the readings are right, is the contracts lead's to agree.

## Check questions

```question
id: both-ways
prompt: A case is tagged "child free", but none of its bands costs 0. What does the check say, and why?
options:
  - Nothing, the tag is a note for people
  - It names the case, because a trap and its reading must agree, or the golden set tests something other than it says
answer: It names the case, because a trap and its reading must agree, or the golden set tests something other than it says
explanation: >-
  The traps decide what the golden set covers. A tag with no reading behind it covers nothing.
```

```question
id: costly
prompt: Why are age bands a costly trap at acme-excursions?
options:
  - Because a child price typed as an adult price, or a band missed, prices every family on that trip wrongly
  - Because age bands are new
answer: Because a child price typed as an adult price, or a band missed, prices every family on that trip wrongly
explanation: >-
  E2 cost a whole season of jeep safaris. A costly trap is what makes a case fit to be critical.
```

```question
id: faster
prompt: In your own words, what was faster this time, and what was not?
answer: >-
  The checks and the shape of the documents came from Modules 2 and 3, so writing them took less time. Agreeing
  the readings of the new contracts with the contracts lead, and deciding the new traps, was as much work as before.
explanation: >-
  The pattern saves the engineering; it cannot save the customer's agreement.
```

## Hands-on

`main.py` holds the roles, `SIGNER`, `TODAY`, `TRAPS`, `COSTLY`, the minimums, the models, `load_spec`, `sections` and `scope_problems`. `discovery-brief.md` is step 8.1's brief, and `eval-spec.json` the signed specification. Write two functions and the scope, and read `test_main.py` first:

- `coverage(spec)`: how many cases hold each trap.
- `spec_problems(spec, today)`: every problem, in the docstring's order and wording.
- `scope-of-work.md`: acme-excursions' scope, under the kit's headings.

Press **Run tests**. Then run it, in a second terminal in the `course` folder:

```sh
source .venv/bin/activate
cd .workshop/tracks/python/playgrounds/82   # this step's folder: 82 is step 8.2
python main.py
```

It prints the coverage, then the problems, or that the scope and the specification are ready.

## Recap and next

The scope traces to the brief, and the signed specification covers age bands with readings that agree with their traps. **Next:** step 8.3 adapts the build to bands and runs it through the gate.
