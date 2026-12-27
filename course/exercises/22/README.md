# Risks, data protection and who approves

## Concept

Step 2.1 agrees what is built and what is not. It says nothing about what could go wrong once it is: a release period proposed wrongly and trusted, a team that stops checking, contract text sent somewhere it should not go. A risk that nobody wrote down has nobody watching it. This step writes the risks down, scores them, gives each an owner, and maps every place the contracts' data goes, so the data protection officer can answer before anything is sent.

## Theory

**A risk register.** `risks.json` is the first draft of acme-travel's register, written in week two from the brief. Each risk has a **likelihood** and an **impact**, each from 1 (rare, minor) to 5 (almost certain, severe), and its **score** is the two multiplied. The levels are agreed with the customer: here 12 or more is high, 6 to 11 medium, and below 6 low. Each risk names an **owner**, the role who watches it and acts, and a **mitigation**, what is done to make it less likely or less harmful. Each cites its evidence, as the brief does: the ids are the notes in [step 1.1's interviews](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/course/exercises/10/problem/interviews.md). N11, the November event that step 1.1 found too old, is not evidence, so a risk cannot rest on it.

| Risk | Score | Why it is on the list |
|---|---|---|
| R4 The team stops checking proposed rows once the tool seems right | 4 × 4 = 16 | N3, the contracts lead's check of twelve typed contracts, is why mistakes are caught today |
| R3 A wrong release period is trusted, and a room is sold after its release | 3 × 5 = 15 | N4 cost £380 |
| R2 The model provider keeps contract text that names supplier contacts | 2 × 5 = 10 | N17, the data protection officer finding contacts' names and mobile numbers in contracts; N18, their rule on sending contract text abroad |

The scores are judgements, agreed in a meeting, not measurements. Their use is the order: the team talks about R4 before R5. The draft has three gaps on purpose, and the code finds them: a high risk with no mitigation, a risk with no owner, and a risk that cites nothing. Every risk needs at least six words to say what it is, and every high risk a mitigation of at least six words, because "rates wrong" and "monitor it" tell nobody what to do. A risk that cites N17 or N18, the notes on personal data, is the data protection officer's to own, whoever wrote it.

**A data map.** `flows.json` lists every place the contracts' data goes: what, to where, which company runs it (the **operator**), in which region the data is held, whether it carries supplier contacts' names and numbers (N17 says the inspected contracts do), and whether a **data processing agreement** is signed. That is the contract a data protection law requires before another company handles personal data for you. In the UK the law is the UK GDPR (the General Data Protection Regulation, kept in UK law), and its Article 28 asks for such a contract with any company that processes personal data for you, wherever it is. Regions are written exactly "UK" or "EU" in the map: anything else, "United Kingdom" included, counts as outside them, so a loosely written map is flagged rather than trusted.

The data protection officer's condition (N18) becomes one rule in code, applied to the flows that carry contact details: contact details going to another company, outside the UK and the EU, with no agreement, is a problem. At acme-travel the fallback model provider, F3, breaks it: a setting chosen for reliability, as in [course 2's fallback step](https://github.com/IcodeNet/icode-course-fde-models/blob/main/course/exercises/56/README.md), turns into a data protection question. Every flow that takes contact details to another company, F3 included, also becomes a **question for the data protection officer**, because the law has more to it than one rule, and that judgement is theirs, not the engineer's. The UK Information Commissioner's Office explains both sides in its "UK GDPR guidance and resources" and its "International transfers" guidance, at `ico.org.uk`. Where data may be held by law, and how a deployment keeps it there, is the work of [course 7, Ship it in the customer's environment](https://github.com/IcodeNet/icode-course-fde-ship), coming soon.

**Who approves.** The register is owned by the people named in it: the contracts lead for the contracts risks, the data protection officer for the data ones. The engineer writes the first draft and keeps it current; the owners agree their lines. That is the difference between a register and a list of worries.

## Check questions

```question
id: score
prompt: A risk has likelihood 2 and impact 5. With acme-travel's levels, is it high?
options:
  - Yes, because its impact is 5
  - No, its score is 10, which is medium; high starts at 12
answer: No, its score is 10, which is medium; high starts at 12
explanation: >-
  The score is likelihood times impact. A severe risk that is rare can rank below a moderate one that is likely.
  Teams that rank by impact alone spend their time on the rare disasters and miss the daily ones.
```

```question
id: owner
prompt: Risk R4, "the team stops checking rows once the tool seems right", has no owner. Who should own it?
options:
  - The engineer, because the engineer built the tool
  - The contracts lead, because the checking is their team's work and stays with them after the engagement
  - Nobody, because it is a people problem
answer: The contracts lead, because the checking is their team's work and stays with them after the engagement
explanation: >-
  The owner is whoever can act on the risk long after the engineer has gone. The engineer can help, with a weekly
  share of rows a person changed; the contracts lead decides what the team does about it.
```

```question
id: fallback
prompt: The fallback model provider holds data in the US, and no data processing agreement is signed. What does the step's code do?
options:
  - Nothing, because a fallback is used rarely
  - Flags it as a problem, because contact details would leave the UK and the EU with no agreement, which the data protection officer's condition forbids
answer: Flags it as a problem, because contact details would leave the UK and the EU with no agreement, which the data protection officer's condition forbids
explanation: >-
  A fallback runs exactly when things go wrong, which is when nobody is looking. The fix is a decision: an agreement
  with the right terms for sending data abroad, which is the data protection officer's call, a fallback in the UK or
  the EU, or contract text with contacts removed before it leaves.
```

```question
id: rule-or-question
prompt: In your own words, why does the code flag one flow as a problem, and still ask the data protection officer about every flow of contact details to another company?
answer: >-
  The one rule the data protection officer stated (N18) can be checked by code, so a flow that breaks it is a problem.
  Everything else about personal data needs their judgement, so the code lists each flow that takes contact details
  to another company as a question for them, rather than deciding it.
explanation: >-
  An engineer who decides data protection questions alone is taking a risk that belongs to someone else. Writing the
  questions makes the decision quick and puts it with the right person.
```

## Hands-on

`main.py` holds `STAKEHOLDERS`, `EVIDENCE` (the checked notes of step 1.4, `workflow` and `sample`), the levels `HIGH` and `MEDIUM`, `MIN_WORDS`, `UK_AND_EU`, `OWN_COMPANY`, the `Risk` and `Flow` models, `level` and the two loaders. Write four functions, and read `test_main.py` first:

- `risk_problems(risks)`: every gap in the register, in the order and wording of the docstring.
- `ranked(risks)`: the register, highest score first, ties in id order, with each risk's level and owner.
- `data_map_problems(flows)`: a flow with no region, and contact details leaving the UK and the EU for another company with no agreement.
- `dpo_questions(flows)`: one question for each flow that takes contact details to another company.

Press **Run tests**. Then run it, in a second terminal in the `course` folder:

```sh
source .venv/bin/activate
cd .workshop/tracks/python/playgrounds/22   # this step's folder: 22 is step 2.2
python main.py
```

It prints the register ranked (R4, 16, high, first), then four problems: R3's missing mitigation, R4's missing owner, R5's missing evidence, and the fallback flow F3. Last come two questions for the data protection officer, about F2 and F3.

## Recap and next

The register puts the risks in order, each with an owner and a plan; the data map shows where the contracts go, and the one place they must not. **Next:** step 2.3 plans the build in slices, says how each is accepted, and keeps the scope honest when it changes.
