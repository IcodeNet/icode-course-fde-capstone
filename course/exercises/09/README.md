# Recap: what we learned

Module 0 sets the goal of the course and shows the problem it solves: work that does what a customer asked, scored by a number nobody agreed, and found wrong by the people who have to use it. This recap goes back over each step: the problem, our approach, and what changes on a real engagement.

There is no hands-on in this step. `notes.md` is yours to fill in.

## What each step solved

### 0.1 · Start here: the goal, the terms and the path

- **The problem.** The words of field work (stated and real problem, scope of work, success criteria, evals, adoption, handover, pattern) are easy to blur, and an engagement has no visible order: documents get written, some get agreed, and work starts on top of agreements that do not exist yet.
- **Our approach.** One table of terms, with how they differ. Seven stages, each with one artefact and the one role that signs it off. Code that says which stages are done, counting only sign-offs by the right role and stopping at the first gap, says what to do next in one sentence, and warns about work that has run ahead of an open stage.
- **On a real engagement?** Yes, with more people and more loops. Teams keep the engagement's documents in a repository beside the code, with sign-offs recorded by name and date, often as an approved pull request. A demo or a change request can reopen an earlier stage; the rule stays that work built on an unagreed document is at risk, and someone should say so early.

### 0.2 · Two scores for one prototype

- **The problem.** A prototype built from the sponsor's sentence scores 100% on what was asked and 17% on what the contracts team needs. It guesses values the contracts do not state, misreads a rate per person and a date written day first, and ignores the cancellation terms nobody asked about.
- **Our approach.** Score the same output twice, against the request and against the six fields the team retypes. Treat a field the contract does not state as right only when it is empty and flagged for a person. Write each finding in plain words, with the contract, the field and both values, and never the contract's text.
- **On a real engagement?** Yes, and earlier. The scores and the list of fields come from discovery and the signed success criteria, before the prototype, not after it. The findings become the first cases of the golden set: each one is a trap the next version must pass.

## Check questions

```question
id: recap-sign-off-order
prompt: The eval specification is signed by the contracts lead, but the sponsor has not signed the scope of work. What does that mean for the evals?
options:
  - Nothing, because the evals are signed by the right role
  - They may have to change, because they measure work whose scope nobody with the authority to agree it has agreed
answer: They may have to change, because they measure work whose scope nobody with the authority to agree it has agreed
explanation: >-
  If the sponsor narrows or widens the scope, the criteria change with it. The work is not wasted, and it is at
  risk; that is why step 0.1's code warns about it rather than refusing it.
```

```question
id: recap-guess
prompt: Which of the prototype's mistakes would the contracts lead find hardest to spot in the catalogue?
options:
  - The missing cancellation terms on acme-ct-01, because the field is empty
  - The guessed release period on acme-ct-03, because a filled-in value looks like a fact
answer: The guessed release period on acme-ct-03, because a filled-in value looks like a fact
explanation: >-
  An empty field invites a question. A plausible value invites nothing, until a room is sold after its real release
  date. That is why the rule for a field the contract does not state is "no value, flagged for a person".
```

```question
id: recap-two-numbers
prompt: In your own words, why is neither 100% nor 17% wrong, and what makes one of them the number that counts?
answer: >-
  Each is an honest measure of a different thing: the request as worded, and what the users need. One becomes the
  number that counts when the customer agrees it in writing, before the build, as success criteria written as evals
  and signed by the person who owns them.
explanation: >-
  Arguments about whether a system works are usually arguments about which number counts. Module 3 settles it
  before Module 4 builds anything.
```

## Further reading

- [Production Python for AI engineers](https://github.com/IcodeNet/icode-course-fde-python), course 1 of the track: the Pydantic models and tests that this course uses without teaching again
- [Calling frontier models in production](https://github.com/IcodeNet/icode-course-fde-models), step 6.2: `Decimal` money
- [AI Agents and Evals](https://github.com/IcodeNet/icode-course-agents-evals): golden sets and metrics, the ideas behind Module 3
- [Pydantic: models](https://docs.pydantic.dev/latest/concepts/models/), how `model_validate` and `model_copy` work
- [Python: decimal](https://docs.python.org/3/library/decimal.html), why money is a `Decimal` and not a `float`

**Next:** Module 1, discovery (coming soon; see `docs/course-plan.md`): interview notes as evidence, the workflow and the data as they really are, and a discovery brief that names the real problem.
