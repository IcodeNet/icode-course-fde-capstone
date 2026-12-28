# The scorer the build is judged by

## Concept

Step 3.2 leaves a signed specification: a golden set, critical cases, a pass mark and the contracts lead's name on it. A signed specification is a promise about how the build will be judged; nothing is judged until code scores a build against it. That code is the **gate**: it runs on every change, and it says PASSED or BLOCKED with reasons a person can read. This step writes it, and judges build v0.3 with it.

## Theory

**A case passes field by field.** This step's `eval-spec.json` is an extract of version 2 of the specification, signed by the contracts lead: ten cases of the golden set, with a pass mark of 90%. The extract has no case with no currency, no cancellation terms or cancellation terms in a sentence; the full golden set has them. For each of its cases, the build's output (`outputs.json`) is compared with the agreed reading using [step 0.2's rule](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/course/exercises/02/README.md): a stated field has its agreed value and is not flagged; a field the contract does not state is empty and flagged. A case passes when no field fails. A case with no output fails as "no output", as in [course 5, step 1.1](https://github.com/IcodeNet/icode-course-fde-evals/blob/main/course/exercises/10/README.md): a missing answer is a wrong answer.

**The gate.** A build passes only when all four hold:

1. The specification is signed by the contracts lead on a date, not before it was prepared, and with no date after the engagement's day; its pass mark is above a half and at most 1; it has at least one critical case; and it lists each case once. These are the step 3.2 rules a gate needs: the gate does not check the golden set's coverage or its traps again, which is step 3.2's work before the signature.
2. The run is for this customer, gives each case once (if twice, the first counts), and was scored against the specification's current version. A build tested against version 1 says nothing about version 2.
3. The share of cases passed meets the pass mark. Shares are compared as exact fractions (Python's `Fraction`): 5 of 6 is below a pass mark of 0.8333333333333334 exactly, though as floats both are the same number, and the tests check it. Exactness has to start before any arithmetic: a pass mark worked out in floats, such as `0.1 + 0.2 + 0.3` (0.6000000000000001), or a count such as `10 * (1 - 0.9)` (0.9999999999999998, as [course 5, step 0.1](https://github.com/IcodeNet/icode-course-fde-evals/blob/main/course/exercises/01/README.md) shows), is already rounded, and no `Fraction` afterwards can undo it. So the specification writes its pass mark as a plain decimal, and the gate reads it as one.
4. Every critical case passes.

**The engagement's day is fixed.** "After the engagement's day" means after `TODAY`, 22 January 2027, the day of the recorded engagement, so every run gives the same answer. That is a limit of this teaching step: a real gate is judged on the day it runs, and a specification signed after 22 January 2027 would be blocked here for ever. [Step 4.5](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/course/exercises/48/README.md)'s gate takes the day of the decision, `today`, instead ([issue #17](https://github.com/IcodeNet/icode-course-fde-capstone/issues/17) tracks the same change here).

Each failure is a reason, in that order, and the gate passes only when there are none. Run after every change to a prompt, a model or the code, this is a **regression gate**: anything that used to pass and now fails shows up before the customer sees it. Running it in CI is the work of [course 5, Eval gates and production monitoring](https://github.com/IcodeNet/icode-course-fde-evals), whose [Module 3](https://github.com/IcodeNet/icode-course-fde-evals/blob/main/course/exercises/30/README.md) builds the gate in CI with pytest; here it is the customer's specification, wired to a decision.

**Build v0.3.** The build passes 9 of 10 cases: 90%, which meets this specification's pass mark of 90%. It is still BLOCKED, because the one case it fails, acme-gs-07, is critical: the contract has no release period, and the build guessed 7 days. That is the room sold after its release date of N4, caught before any customer saw it. An average alone would have shipped it.

**Ten cases are a teaching set.** 9 of 10 meets a pass mark of 90% by the rule, and it does not show that the build passes 90% of real contracts: with ten cases, the range the true rate plausibly lies in runs from about 60% to 98%. [Course 5, step 1.5](https://github.com/IcodeNet/icode-course-fde-evals/blob/main/course/exercises/18/README.md) works this out with Wilson's interval and shows how many cases a claim needs. The full golden set is larger for that reason, and a real one keeps growing.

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

The gate turns the signed specification into a decision on every change: the pass mark, every critical case, a signed specification of the right version, and reasons a person can read. **Next:** the Module 3 recap, then [Module 4](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/course/exercises/40/README.md), the thin build, which has to get through this gate.
