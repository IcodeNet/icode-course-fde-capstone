# Recap: what we learned

Module 6 ends the engagement well: acme-travel's own team runs the [supplier contract and rate extractor](https://github.com/IcodeNet/icode-travel-supplier-extractor) without the engineer. This recap goes back over each step: the problem, our approach, and what changes on a real engagement.

There is no hands-on in this step. `notes.md` is yours to fill in.

## What each step solved

### 6.1 · The handover pack, checked like code

- **The problem.** A system that works only while its engineer is around.
- **Our approach.** A pack beside the code: what it does and who owns it, the runbook, the signed evals and how to run them, decision records, and who may change what; owners at acme-travel, never the engineer; every part checked by code.
- **On a real engagement?** Yes, often as a folder in the customer's own repository, reviewed in the same pull requests as the code.

### 6.2 · A runbook entry for every alert

- **The problem.** Runbooks drift from the alerts the code raises.
- **Our approach.** The alerts read from the code with `ast`, names written out, and checked against the runbook both ways, with steps and an owner for each.
- **On a real engagement?** Yes, and the same check runs in CI, so a new alert cannot be merged without its entry.

### 6.3 · Decision records and the shadow week

- **The problem.** Choices undone by people who do not know why they were made, and first alerts answered alone.
- **Our approach.** A record for each main choice, with what it gave up; five days in which each owner answers alerts while the engineer watches, hands off for the last two; the service owner's acceptance closes the stage.
- **On a real engagement?** Yes. The shadow period may be longer for a bigger system, and the records keep growing after the engineer has gone.

## Check questions

```question
id: recap-done
prompt: When is acme-travel's handover done?
options:
  - When the pack is written
  - When the pack, the records and the shadow week have no problems and the service owner accepts it
answer: When the pack, the records and the shadow week have no problems and the service owner accepts it
explanation: >-
  A written pack is evidence; the service owner's acceptance, after answering alerts themselves, is the sign-off.
```

```question
id: recap-drift
prompt: Which two checks of this module keep the handover right after the engineer has gone?
options:
  - The pass mark read from the signed specification, and the runbook checked against the code's alerts
  - The number of decision records, and the length of the README
answer: The pass mark read from the signed specification, and the runbook checked against the code's alerts
explanation: >-
  Both compare a document with the thing it describes, so the document cannot quietly drift from it.
```

```question
id: recap-next
prompt: In your own words, how does Module 7's pattern differ from Module 6's handover?
answer: >-
  The handover is for acme-travel's team, so they can run this system. The pattern is for the next team at the next
  customer: the problem, the design, the traps and a template, written so a stranger can reuse what this engagement
  learned.
explanation: >-
  Step 0.1 drew the same line; Module 7 writes the second half.
```

## Further reading

- [Production Python for AI engineers, step 6.8](https://github.com/IcodeNet/icode-course-fde-python/blob/main/course/exercises/67/README.md): the handover note of one service
- [Ship it in the customer's environment](https://github.com/IcodeNet/icode-course-fde-ship), course 7 of the track: handing over a deployed service
- [Python: ast](https://docs.python.org/3/library/ast.html), reading code without running it
- [Documenting architecture decisions](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions), Michael Nygard's short essay that started decision records

**Next:** [Module 7](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/docs/course-plan.md#module-7--the-reusable-pattern), the reusable pattern, coming soon.
