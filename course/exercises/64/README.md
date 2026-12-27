# Decision records and the shadow week

## Concept

Steps 6.1 and 6.2 leave a complete pack and a runbook that matches the code. Two things still go wrong after the engineer leaves. The next engineer, months later, finds that every row waits for a person, decides it is slow, and removes it, not knowing why it is there. And the first real alert is answered by someone who has only ever read the runbook. **Decision records** answer the first; the **shadow week** answers the second. When both hold, the service owner accepts the handover, and the handover stage of [step 0.1](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/course/exercises/01/README.md) is done.

## Theory

**A decision record.** One short file per main choice, in `decisions/`: a title, a status, and three sections.

| Section | It says | In 0003, "A person approves every row" |
|---|---|---|
| Chosen | What was decided | Every row waits for a contracts assistant or the contracts lead |
| Why | The reason, in the customer's terms | A wrong release period costs money with real guests |
| Given up | What the choice costs | The team still spends minutes on each contract |

"Given up" is the section people skip, and the one the next engineer needs most: a choice that cost nothing was not a choice. A record that says "nothing" or "none" there is caught. **Status** is `accepted`, or `superseded by <number>` when a later record replaces it; records are never deleted, so the history of the reasons stays. acme-travel has four: rules in code, recorded replies and one repair, a person for every row, and a provider in the UK or the EU.

**The shadow week.** For five working days, each alert is answered by its owner from step 6.2's runbook while the forward deployed engineer watches. The engineer may step in during the first days; in the last two, the **hands-off days**, they only watch. When an owner finds the runbook's steps wrong, the entry is fixed that day; a step not followed and not fixed means the next person meets the same gap. Each owner answers at least one alert alone, as its owner and with the engineer not stepping in, so nobody's first one comes after the engineer has gone; at least one alert on the hands-off days is answered that way too, and an alert logged on a day outside the week is named, because the log then contradicts itself. acme-travel's week has seven alerts: the engineer stepped in twice early on, and the model-service-error entry gained a missing step on day 2.

**The acceptance.** The service owner, and nobody else, accepts the handover, and only with no problems left: the pack, the records and the shadow week. In this step, `python main.py` passes in the problems of the records and the shadow week; a real acceptance also passes in step 6.1's `pack_problems` and step 6.2's `runbook_problems`, because this folder holds no pack. The result is the handover stage's artefact, signed off as step 0.1 records it. The sponsor's approval does not replace it: the service owner is the person who runs the system from tomorrow.

**What the code checks, and what it cannot.** The tests check the records' form and that "Given up" says something; the shadow week's length, days, owners answering alone, hands-off days and fixed entries; and who may accept. A record's section given twice is named, and a runbook with two entries for one alert is refused, as step 6.2 refuses it. "Given up" is checked for the usual ways of saying nothing ("nothing", "none", "no downside", "n/a"); other wordings get past it, and a careful reader does not. Whether a record's reason is the true one, or the service owner is really ready, is for the people in the shadow week to say.

## Check questions

```question
id: given-up
prompt: 'A record''s "Given up" section says "Nothing, it is all upside". Why does the check refuse it?'
options:
  - Because every real choice gives something up, and the next engineer needs to know what this one cost before undoing it
  - Because optimism is not allowed in records
answer: Because every real choice gives something up, and the next engineer needs to know what this one cost before undoing it
explanation: >-
  If a person approving every row cost nothing, nobody would ever question it. It costs minutes per contract, and
  saying so is what lets the next engineer weigh it fairly.
```

```question
id: hands-off
prompt: On day 5 the engineer takes over a gate-blocked alert because it is quicker. What does the check say?
options:
  - Nothing, the alert was handled
  - "It names it: in the last two days the engineer only watches, so the owner's first solo alert is not after the engineer has gone"
answer: "It names it: in the last two days the engineer only watches, so the owner's first solo alert is not after the engineer has gone"
explanation: >-
  Stepping in early in the week is how the owner learns. Stepping in at the end hides whether they can do it alone.
```

```question
id: who-accepts
prompt: The sponsor wants to accept the handover so the engagement can be invoiced. Can they?
options:
  - Yes, the sponsor signs everything
  - No, only the service owner, who runs the system from now on, accepts it
answer: No, only the service owner, who runs the system from now on, accepts it
explanation: >-
  Each stage is signed by the role that owns its result. The sponsor signed the scope and the roll-out; the handover
  is the service owner's.
```

```question
id: why-shadow
prompt: In your own words, what does a shadow week find that a complete handover pack does not?
answer: >-
  Whether the people who own the alerts can actually answer them using the runbook, and where the runbook's steps
  are wrong or missing. A pack can be complete and still fail the first time someone uses it.
explanation: >-
  The day-2 fix to the model-service-error entry is the shadow week working: found while the engineer was still
  there.
```

## Hands-on

`main.py` holds `SECTIONS`, `MIN_WORDS`, the patterns, `SHADOW_DAYS`, `HANDS_OFF_DAYS`, `ENGINEER`, `ACCEPTOR`, the models, `load_week`, `runbook_owners` and `sections`. `decisions/` holds acme-travel's four records, `runbook.md` step 6.2's runbook, and `shadow-week.json` the week's alerts. Write three functions, and read `test_main.py` first:

- `record_problems(name, text)`: every problem with one record.
- `shadow_problems(week, owners)`: every problem with the shadow week.
- `accept_handover(problems, role)`: the signed-off handover artefact, or a `ValueError`.

Press **Run tests**. Then run it, in a second terminal in the `course` folder:

```sh
source .venv/bin/activate
cd .workshop/tracks/python/playgrounds/64   # this step's folder: 64 is step 6.3
python main.py
```

It prints the handover stage, signed off by the service owner.

## Recap and next

Each main choice has a record of what it gave up, each alert's owner has answered one while the engineer watched, and the service owner accepts the handover. **Next:** the Module 6 recap, then [Module 7](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/docs/course-plan.md#module-7--the-reusable-pattern), the reusable pattern, coming soon.
