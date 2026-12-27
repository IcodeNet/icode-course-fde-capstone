# Recap: what we learned

Module 2 is the scope of work: the agreement that turns the signed discovery brief into what is built, what could go wrong, and how each part is accepted and changed. This recap goes back over each step: the problem, our approach, and what changes on a real engagement.

There is no hands-on in this step. `notes.md` is yours to fill in.

## What each step solved

### 2.1 · In scope, out of scope, assumptions

- **The problem.** A brief says what is wrong, not what will be built; without a written scope, the sponsor, the contracts lead and the engineer each imagine a different system.
- **Our approach.** A goal and three lists with ids: items in scope, each citing the brief's real-problem evidence; at least two exclusions, the booking system among them; and assumptions, each with the role that confirms it. Code that checks the form, and a scope written for acme-travel.
- **On a real engagement?** Yes, often as a statement of work with prices and dates attached, reviewed with the sponsor line by line. The exclusions and the assumptions are where most of that conversation goes.

### 2.2 · Risks, data protection and who approves

- **The problem.** A risk nobody writes down has nobody watching it, and contract text can go somewhere it must not through a setting nobody thought about.
- **Our approach.** A register scored by likelihood times impact, each risk with an owner, evidence and, when high, a mitigation; a data map of every flow, one rule from the data protection officer in code, and every other flow of contact details turned into a question for them.
- **On a real engagement?** Yes. Customers often have a risk template and a data protection impact assessment (a DPIA: the review the UK GDPR asks for before processing that is likely to put people's personal data at high risk) of their own: the register and the map feed them. The data protection officer's answers go into the scope's assumptions.

### 2.3 · Milestones, acceptance and change control

- **The problem.** The scope does not say in what order, how long, how each part is accepted, or what happens when someone asks for more.
- **Our approach.** Thin milestones that each deliver scope items and are accepted by named draft criteria, estimates as ranges no wider than three times their low end, and change requests that make a new version of the scope, with a history line and a cleared sign-off.
- **On a real engagement?** Yes. Change control is often a short form and a weekly meeting; the rule that a changed scope needs a fresh sign-off is what keeps the engagement's budget and its scope in step.

## Check questions

```question
id: recap-scope-chain
prompt: Which document does each in-scope item cite, and why?
options:
  - The sponsor's request, because the sponsor pays
  - The evidence of the brief's real problem, so that everything built answers the problem the sponsor signed
answer: The evidence of the brief's real problem, so that everything built answers the problem the sponsor signed
explanation: >-
  The chain from evidence to brief to scope is what lets anyone ask "why are we building this?" and get an answer in
  one step.
```

```question
id: recap-fallback
prompt: Course 2 teaches a fallback provider for reliability. What does Module 2 add to that decision?
options:
  - Nothing, because reliability comes first
  - The data map, which shows the fallback sends contact details outside the UK and the EU with no agreement, so the decision needs the data protection officer
answer: The data map, which shows the fallback sends contact details outside the UK and the EU with no agreement, so the decision needs the data protection officer
explanation: >-
  Engineering choices made for good reasons still carry data. The map is where they meet the customer's rules.
```

```question
id: recap-change
prompt: In your own words, why does applying a change clear the scope's sign-off?
answer: >-
  Because the person who signed agreed the old version, not the new one. Clearing the sign-off makes the sponsor agree
  the change, and its cost, before the team builds it, and it shows on the engagement's map that the scope stage is
  open again.
explanation: >-
  Scope that grows without a fresh agreement is how engagements run over time and budget with nobody having decided
  that they should.
```

## Further reading

- UK Information Commissioner's Office, "UK GDPR guidance and resources", at `ico.org.uk`: what a contract with a processor must cover
- [Calling frontier models in production, step 5.5](https://github.com/IcodeNet/icode-course-fde-models/blob/main/course/exercises/56/README.md): the fallback provider whose data flow step 2.2 checks
- [Ship it in the customer's environment](https://github.com/IcodeNet/icode-course-fde-ship), course 7 of the track, coming soon: keeping data where the rules say it must stay
- [Pydantic: models](https://docs.pydantic.dev/latest/concepts/models/), the models behind the register, the map and the plan

**Next:** Module 3 ([step 3.1, "From 'accurate' to criteria you can measure"](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/course/exercises/30/README.md)), success criteria written as evals: the draft criteria become a golden set and a pass mark that the contracts lead signs.
