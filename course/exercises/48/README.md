# The gate on every change

## Concept

Steps 4.1 to 4.4 build the extractor's parts: a strict reading, a model call with one repair, rules in code and a careful load. Each part has its tests; none of them says whether the build as a whole reads acme-travel's contracts well enough. Module 3 already answers that question in advance: the signed specification and its gate. This step runs the whole build over the golden set, writes the result as the **gate report**, the thin build's document in [step 0.1](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/course/exercises/01/README.md)'s map, and lets the contracts lead accept the build on it, and only on it.

## Theory

**The build, end to end.** For each case of the signed specification, `run_build` extracts the case's text (step 4.2), applies the rules (step 4.3) and works out the unit rate, and hands the gate an output: the row, and every field flagged by the reading or by a rule. A contract sent to a person becomes an output with every field empty and flagged, which fails, so a build cannot pass by giving up.

**The gate, unchanged.** `gate` is step 3.3's, with the same rules: the specification's signature and dates, the pass mark, every critical case. The build is judged by the rules the contracts lead signed before it existed. One thing is added: the day of the decision. Step 3.3 checks the specification's dates against a fixed day, `TODAY`, 22 January 2027, the day of the recorded demonstration. A real build is judged on the day it runs, so `gate` and `gate_report` take `today`, and use `TODAY` only when no day is given. Without it, a specification signed after 22 January 2027 would be blocked for ever as "dated after today". Build v0.4 passes all ten cases of the extract. With the one reply that guessed a release period for acme-gs-07, it is v0.3 again: 9 of 10, blocked by that critical case.

**The gate report.** The report records the build, the specification's version, the result, every reason, and who accepted it: nobody yet. It is the evidence for the thin build's stage: the gate's verdict in plain words, which the contracts lead reads without reading code. Running the same gate on every change in CI is [course 5's Module 3](https://github.com/IcodeNet/icode-course-fde-evals/blob/main/course/exercises/30/README.md).

**Acceptance.** Only the contracts lead accepts a build, only a build whose report passed, and only once. The code refuses the rest: the sponsor cannot accept a build on the team's behalf, and a blocked build cannot be accepted by anyone, however close it came. An accepted gate report closes the thin build's stage, and the build of the [supplier contract and rate extractor](https://github.com/IcodeNet/icode-travel-supplier-extractor) can go to the executive demo of [Module 5](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/course/exercises/50/README.md).

**What the code checks, and what it cannot.** The gate checks the build against the ten cases of the extract. Ten cases are a teaching set: [course 5, step 1.5](https://github.com/IcodeNet/icode-course-fde-evals/blob/main/course/exercises/18/README.md) shows why a real claim needs more, and the full golden set of step 3.2 is the one a real acceptance runs on.

## Check questions

```question
id: give-up
prompt: The model service is overloaded for every case. Can the build pass the gate?
options:
  - Yes, because nothing was guessed
  - No, because every contract goes to a person, so every output is empty and flagged, and every case fails
answer: No, because every contract goes to a person, so every output is empty and flagged, and every case fails
explanation: >-
  A build that flags everything never guesses and saves nobody any work. The gate counts a flagged field as not yet
  right, so giving up is not a way through.
```

```question
id: sponsor-accepts
prompt: The sponsor wants to accept the build for the demo. What does accept do?
options:
  - Accepts it, because the sponsor pays
  - Refuses, because only the contracts lead accepts a build, on the gate report they can read
answer: Refuses, because only the contracts lead accepts a build, on the gate report they can read
explanation: >-
  The contracts lead signed what correct means (step 3.2), so they accept the build that meets it. The sponsor's
  decision comes at the executive demo, on evidence that includes this report.
```

```question
id: v03-v04
prompt: What is the only difference between build v0.3 and v0.4 in this step's tests?
options:
  - v0.4 uses a bigger model
  - One recorded reply that guesses a release period for acme-gs-07; with it the critical case fails and the gate blocks the build
answer: One recorded reply that guesses a release period for acme-gs-07; with it the critical case fails and the gate blocks the build
explanation: >-
  One reply out of ten. The gate does not average it away, because acme-gs-07 is critical.
```

```question
id: report-evidence
prompt: In your own words, why is the gate report, and not the code, the thing the contracts lead accepts?
answer: >-
  The report is the build's result against the specification they signed, in words they can read: which cases pass,
  which fail and why. Accepting the code would mean trusting what they cannot check; accepting the report means
  agreeing with evidence.
explanation: >-
  Every stage of step 0.1's map ends with a document someone can read and sign. For the thin build, that document is
  the gate report.
```

## Hands-on

`main.py` holds, as given, step 3.3's specification models and `gate`, step 4.2's `extract` and `recorded_client`, step 4.3's `unit_rate` (which multiplies a rate per person exactly, however many digits it has) and `rule_flags`, `PAID_IN`, `ACCEPTOR` and `load_spec`. `eval-spec.json` is the signed extract of step 3.3, and `recorded.json` holds a recorded reply for each of its cases. Write three functions, and read `test_main.py` first:

- `run_build(client, spec, build)`: an output for every case, in order, as the docstring says.
- `gate_report(spec, run, today)`: the report on the day `today` (`TODAY` when it is not given), with its keys in order and no acceptance yet.
- `accept(report, role)`: a copy of the report accepted by the contracts lead, or a `ValueError` with the docstring's message.

Press **Run tests**. Then run it, in a second terminal in the `course` folder:

```sh
source .venv/bin/activate
cd .workshop/tracks/python/playgrounds/48   # this step's folder: 48 is step 4.5
python main.py
```

It prints v0.4's gate report, passed with 10 of 10 cases (the JSON a real build saves as `gate-report.json`), and then the role that accepts it.

## Recap and next

The thin build runs end to end over the golden set, the signed gate judges it, and the contracts lead accepts it on a report they can read. **Next:** the Module 4 recap, then [Module 5](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/course/exercises/50/README.md), the executive demo and the adoption number.
