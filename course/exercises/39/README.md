# Recap: what we learned

Module 3 writes the success criteria as evals: it settles, before Module 4 builds anything, how everyone will know the build works. It is the answer to step 0.2's two scores. This recap goes back over each step: the problem, our approach, and what changes on a real engagement.

There is no hands-on in this step. `notes.md` is yours to fill in.

## What each step solved

### 3.1 · From "accurate" to criteria you can measure

- **The problem.** Draft criteria said what everyone hoped ("accurate", "fast", "better"), rested on opinions, and left fields unmeasured.
- **Our approach.** Each criterion names a kind of measure, its fields, whether it is critical, and the observed events it answers; vague words are found and replaced; the costly fields are measured by critical criteria, and every field by some criterion.
- **On a real engagement?** Yes. The criteria are usually agreed in a workshop with the customer's team, with the discovery notes on the table. The vague words come up every time, and the replacement is always a measure the customer can repeat without you.

### 3.2 · The golden set and the specification the customer signs

- **The problem.** A criterion needs agreed answers on real kinds of contract, including the awkward ones.
- **Our approach.** A golden set of 30 contracts with agreed readings and their traps; every trap covered twice, clean cases too; readings consistent with traps; critical cases that hold a costly trap; a pass mark; the contracts lead's signature and a version.
- **On a real engagement?** Yes, with the customer's own documents, anonymised where they hold personal data, and with more cases over time: every mistake found in production becomes a new case, in a new version.

### 3.3 · The scorer the build is judged by

- **The problem.** A signed specification judges nothing until code scores a build against it, and an average can hide the one case that costs money.
- **Our approach.** A gate that scores field by field, compares the share with the pass mark exactly, blocks on any failed critical case, and refuses an unsigned specification or a run of another version, with a report the contracts lead can read.
- **On a real engagement?** Yes, run in CI on every change to a prompt, a model or the code, as course 5 teaches. The report goes to the customer as it is.

## Check questions

```question
id: recap-two-scores
prompt: How does Module 3 answer step 0.2's problem of two honest scores?
options:
  - It picks the higher score
  - The customer agrees, in a signed specification before the build, which cases, which readings and which pass mark count, so one score counts
answer: The customer agrees, in a signed specification before the build, which cases, which readings and which pass mark count, so one score counts
explanation: >-
  Step 0.2's 100% and 17% were both honest; nobody had agreed which one counted. The signed specification is that
  agreement.
```

```question
id: recap-critical
prompt: Which part of the gate stops build v0.3, and why does it matter more than the average?
options:
  - The pass mark, because 90% is too low
  - The critical case acme-gs-07, because a guessed release period is the mistake that sold a room after its release date (N4)
answer: The critical case acme-gs-07, because a guessed release period is the mistake that sold a room after its release date (N4)
explanation: >-
  The average meets the pass mark. The critical case is where the money is, and it blocks the build on its own.
```

```question
id: recap-production
prompt: In your own words, what happens to the golden set after the build is live?
answer: >-
  It keeps growing: every mistake found in production becomes a new case with its agreed reading, in a new version of
  the specification that the contracts lead signs, so the gate catches that mistake for good.
explanation: >-
  A golden set that never changes measures last year's contracts. Course 5 covers watching a live system for the
  mistakes that should become new cases.
```

## Further reading

- [AI Agents and Evals](https://github.com/IcodeNet/icode-course-agents-evals): golden sets, metrics and their pitfalls
- [Eval gates and production monitoring](https://github.com/IcodeNet/icode-course-fde-evals), course 5 of the track (Modules 0 to 3 written, Module 4 coming soon): how many cases a claim needs, regression gates in CI ([Module 3](https://github.com/IcodeNet/icode-course-fde-evals/blob/main/course/exercises/30/README.md)) and watching live traffic
- [Langfuse 101](https://github.com/IcodeNet/langfuse-101): recording and scoring a system's runs
- [Python: fractions](https://docs.python.org/3/library/fractions.html), the exact comparison of a share with the pass mark

**Next:** [Module 4](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/docs/course-plan.md), the thin build, coming soon: the supplier contract and rate extractor, judged by this gate.
