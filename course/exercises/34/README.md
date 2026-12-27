# The scorer the build is judged by

## Concept

Step 3.2 leaves a signed specification: a golden set, critical cases, a pass mark and the contracts lead's name on it. A signed specification is a promise about how the build will be judged; nothing is judged until code scores a build against it. That code is the **gate**: it runs on every change, and it says PASSED or BLOCKED with reasons a person can read. This step writes it, and judges build v0.3 with it.

## Theory

**A case passes field by field.** This step's `eval-spec.json` is a signed ten-case version of the golden set, with a pass mark of 90%. For each of its cases, the build's output (`outputs.json`) is compared with the agreed reading using [step 0.2's rule](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/course/exercises/02/README.md): a stated field has its agreed value and is not flagged; a field the contract does not state is empty and flagged. A case passes when no field fails. A case with no output fails as "no output".

**The gate.** A build passes only when all four hold:

1. The specification is signed off. An unsigned specification judges nothing.
2. The run was scored against the specification's current version. A build tested against version 1 says nothing about version 2.
3. The share of cases passed meets the pass mark. Shares are compared as exact fractions, so 9 of 10 meets a pass mark of 0.9 exactly, never by a rounding accident.
4. Every critical case passes.

Each failure is a reason, in that order, and the gate passes only when there are none. This is a **regression gate**: run on every change, it stops a new prompt or model quietly breaking what used to work. Running it in CI is the work of [course 5, Eval gates and production monitoring](https://github.com/IcodeNet/icode-course-fde-evals), coming soon; here it is the customer's specification, wired to a decision.

**Build v0.3.** The build passes 9 of 10 cases: 90%, which meets this specification's pass mark of 90%. It is still BLOCKED, because the one case it fails, acme-gs-07, is critical: the contract has no release period, and the build guessed 7 days. That is the room sold after its release date of N4, caught before any customer saw it. An average alone would have shipped it.

**A report for the contracts lead.** The first line says PASSED or BLOCKED, with the cases passed; each reason follows on its own line. The contracts lead does not read code, and does not need to: "critical case acme-gs-07 fails: release_days" is enough to open the contract and see why.

## Check questions

```question
id: average
prompt: Build v0.3 passes 90% of the cases and the pass mark is 90%. Why is it blocked?
options:
  - Because 90% is not above 90%
  - Because the one case it fails is critical, and a critical case blocks a release whatever the average
answer: Because the one case it fails is critical, and a critical case blocks a release whatever the average
explanation: >-
  The score meets the pass mark, so that reason does not appear. The release period of acme-gs-07 is guessed, which is
  exactly the mistake that costs money, so the gate blocks it on its own.
```

```question
id: version
prompt: A build was scored against version 1 of the specification, and the contracts lead has since signed version 2. What does the gate say?
options:
  - PASSED, if the build passed version 1
  - BLOCKED, because the run used another version, so it must be scored again against version 2
answer: BLOCKED, because the run used another version, so it must be scored again against version 2
explanation: >-
  Version 2 may have new cases or a new pass mark. A result for version 1 answers a question nobody is asking any
  more.
```

```question
id: flagged-right
prompt: The build reads a currency correctly and also flags it for a person. Does the case pass?
options:
  - Yes, because the value is right
  - No, because a flagged field goes to a person, who then does the work the build was meant to do
answer: No, because a flagged field goes to a person, who then does the work the build was meant to do
explanation: >-
  Step 0.2's rule. Without it, a build that flags everything would pass every case and save nobody any time.
```

```question
id: report-reader
prompt: In your own words, why does the gate write reasons in plain words rather than only a score?
answer: >-
  The contracts lead decides whether to accept the build and does not read code. A reason such as "critical case
  acme-gs-07 fails: release_days" tells them which contract and which field to look at, so they can check it and
  decide, where a bare score would only start an argument.
explanation: >-
  The specification is the customer's; its result should be readable by the customer too.
```

## Hands-on

`main.py` holds `FIELDS`, the models of step 3.2, `Output`, `Run` and `Gate`, `field_ok` (step 0.2's rule for one field), `percent` and the loaders. Write three functions, and read `test_main.py` first:

- `failed_fields(case, output)`: the fields that fail, in order, or `["no output"]`.
- `gate(spec, run)`: a `Gate` with every reason, in the order and wording of the docstring. Compare the share with the pass mark as fractions (`fractions.Fraction`).
- `report(result, build)`: the first line and one line per reason.

Press **Run tests**. Then run it, in a second terminal in the `course` folder:

```sh
source .venv/bin/activate
cd .workshop/tracks/python/playgrounds/34   # this step's folder: 34 is step 3.3
python main.py
```

It prints "v0.3: BLOCKED, 9 of 10 cases (90%)", then "- critical case acme-gs-07 fails: release_days".

## Recap and next

The gate turns the signed specification into a decision on every change: the pass mark, every critical case, a signed specification of the right version, and reasons a person can read. **Next:** the Module 3 recap, then [Module 4](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/docs/course-plan.md), the thin build, coming soon, which has to get through this gate.
