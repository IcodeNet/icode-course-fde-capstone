# Recap: what we learned

Module 1 is discovery: the week in which the request, "load the rates", becomes a real problem with evidence behind it. This recap goes back over each step: the problem, our approach, and what changes on a real engagement.

There is no hands-on in this step. `notes.md` is yours to fill in.

## What each step solved

### 1.1 · Interview notes as evidence

- **The problem.** Interview notes mix what happened with what people think, drift into the process as written, and pick up names and phone numbers.
- **Our approach.** One line per note, in the speaker's words, marked as a dated event or an opinion, from a role on the stakeholder map. Checks for ids used twice, events that are old or in the future, and contact details. A count of each role's events and opinions, which shows that the sponsor's request rests on opinion so far.
- **On a real engagement?** Yes. Teams keep notes in a shared folder or repository with the same discipline, often with the speaker reading their own notes back. The check that matters most is asking about the last time it happened.

### 1.2 · The workflow as it really happens

- **The problem.** Notes do not say how long the work takes, where the mistakes get in, or what the process document leaves out.
- **Our approach.** Eight observed steps, each citing its notes, with minutes, share and the fields typed by hand. A baseline of 23.3 minutes a contract and 11.7 hours a week, the release period typed twice, four workarounds missing from the document, and one documented check that nobody does.
- **On a real engagement?** Yes, usually drawn as a diagram on a wall first and then written down. The minutes are estimates; the baseline is still the number every later claim of saving time is measured against.

### 1.3 · The data on a bad day

- **The problem.** Six contracts show that traps exist; they do not show how common each is.
- **Our approach.** A sample of 40 contracts, six traps found with simple patterns, and a report in whole percentages: 28% with no release period, and only 38% with no trap at all.
- **On a real engagement?** Yes, with access agreed first: the data protection officer and the data's owner say what may be read, and where. Larger datasets need real data tooling, which [course 6](https://github.com/IcodeNet/icode-course-fde-data) covers. The profile's job stays the same: to size the problem before anyone promises a system.

### 1.4 · The discovery brief

- **The problem.** The sponsor needs one page that shows what was asked for, what the problem really is, and the evidence for the difference.
- **Our approach.** Six sections, every line citing note ids, `workflow` or `sample`; a real problem that rests on observed events and differs from the request; one owner. Code that checks all of it, and a brief written for acme-travel.
- **On a real engagement?** Yes. The brief is reviewed with the sponsor in person, and their sign-off closes the discovery stage of step 0.1's map. A brief that the sponsor rejects sends you back to the notes, not to the code.

## Check questions

```question
id: recap-chain
prompt: Which piece of evidence does the brief's line "11.7 hours a week" rest on?
options:
  - The sponsor's opinion that the team spends too long on it
  - Step 1.2's workflow map, built from observed events, and the IT lead's count of 30 contracts a week
answer: Step 1.2's workflow map, built from observed events, and the IT lead's count of 30 contracts a week
explanation: >-
  The sponsor's view, N1, is that the work takes too long. The workflow turns that into a number with its evidence,
  which is what the brief can put in front of the sponsor.
```

```question
id: recap-traps
prompt: Which number from Module 1 should most change what the sponsor expects from a demo?
options:
  - 18% of contracts give a rate per person
  - Only 38% of contracts have none of the six traps
answer: Only 38% of contracts have none of the six traps
explanation: >-
  A demo on a clean contract shows the minority case. Most of the team's work is the messy majority, which is where
  the system has to be right, and where the evals in Module 3 concentrate.
```

```question
id: recap-judgement
prompt: In your own words, which parts of discovery can tests check, and which need a person?
answer: >-
  Tests check form and traceability: notes from roles on the map, recent events, no contact details, the workflow's
  arithmetic, the data's counts, a brief whose every line cites evidence that exists. A person has to judge whether
  the right people were asked, whether the minutes are right, and whether the real problem is the right one.
explanation: >-
  The tests make the evidence cheap to check, so the people in the room can spend their time on the judgement.
```

## Further reading

- [Production Python for AI engineers](https://github.com/IcodeNet/icode-course-fde-python), course 1 of the track: Pydantic models and tests, used here without teaching again
- [Classic ML and text analysis](https://github.com/IcodeNet/icode-course-ml-text): more on handling and preparing data
- [Python: re](https://docs.python.org/3/library/re.html), the regular expressions behind the data profile
- [Python: decimal](https://docs.python.org/3/library/decimal.html), `quantize` and rounding modes, as used for the baseline

**Next:** Module 2, the scope of work, coming soon: what is built, what is not, what could go wrong, and how the result is accepted.
