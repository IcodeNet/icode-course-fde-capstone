# The demo script

## Concept

[Module 4](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/course/exercises/40/README.md) ends with a build of the [supplier contract and rate extractor](https://github.com/IcodeNet/icode-travel-supplier-extractor) that passes the gate, accepted by the contracts lead on its gate report. Passing the gate is not the same as being used. The sponsor decides whether the whole contracts team moves to the extractor, and gives the engagement twenty minutes to show why. The usual demo is a tour of features: the architecture, a list of what it can do, a perfect example. Everyone says it is impressive, and nothing is decided. This step writes the demo as a script, `demo-script.md`, built from the same evidence as the system, and checks it like code.

## Theory

**Five parts, in this order.**

| Section | What it does | At acme-travel |
|---|---|---|
| Outcome | Opens with the result everyone agreed, and today's score against it | The pass mark of 90%; build v0.4 passes 10 of 10 cases of the signed extract (ten cases of the golden set), accepted by the contracts lead; the whole golden set runs before the roll-out |
| Live case | One of this week's real contracts, chosen by someone at the customer, read while everyone watches | acme-ct-114, read cleanly, chosen by the contracts lead |
| Failure on purpose | One contract the build cannot read, and what it does instead | acme-ct-117 states no release period: the build leaves it empty and flags it |
| Adoption | The measure reported from now on: who was meant to use it, who tried it, who came back, who relies on it | Week 3's funnel, its biggest drop and what the engagement does about it, from [step 5.2](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/course/exercises/52/README.md) |
| Decision | One question, for the person who decides | Will the sponsor roll it out to the whole contracts team for the summer season? |

**Outcome first.** The sponsor hears their own goal, in the words of the specification the contracts lead signed in [Module 3](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/course/exercises/30/README.md), before anything about how the system works. The score is the gate report's, exactly: a script that says "9 of 10" when the report says 10 of 10 is caught, and so is one that leaves out the pass mark, the build or who accepted it, or adds a percentage of its own, such as "99% accuracy". Ten cases are the teaching extract of [step 3.3](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/course/exercises/34/README.md), where 10 of 10 is compatible with a true rate well below it, so the script says so and promises the whole golden set before the roll-out.

**A live case someone else picks.** A rehearsed perfect example tells an executive nothing they believe. The case is one of this week's contracts, never a golden-set case: the gate has scored those already, and the build was improved against them. The live case shows the build working, so it is one the build reads cleanly, and never the contract of the failure on purpose. The script says who chose it, `(chosen by: <role>)`, and that role is someone at acme-travel, from the stakeholder map of [step 1.1](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/course/exercises/10/README.md).

**One failure on purpose.** This is the part that builds trust. Executives have all seen software fail; they have rarely seen it fail safely and say so. The failure is a contract the build really cannot read, from this week's list: one it flagged, or one it sent to a person. The script says what happens, in a line that states it rather than denies it: "the build flags the release period" counts, "the release period is not flagged" does not. Write that line without any negation at all: "so no guess reaches the catalogue" belongs on a line of its own.

**The adoption measure, named now.** A launch is a date; adoption is whether people use it. Naming the funnel's four stages in the demo commits the engagement to reporting them, from the usage log the build already writes. Step 5.2 measures them.

**One decision, inside the time.** Each section has a time line, `Time: 3 min`, and the times add up to twenty minutes at most; leave some of the twenty for questions. Send the decision question to the sponsor before the meeting, and keep a recorded run of the live case ready in case the network fails on the day. The script ends with exactly one question, and names the sponsor as the person who answers it. Three questions at the end of a demo get no answer.

**What the code checks, and what it cannot.** `script_problems` checks the order of the sections, the times, the gate's facts, that the live case and the failure are two real contracts of this week (the live case read cleanly, the failure one the build cannot read), that the failure says what the build does, the four stages and the single question. Numbers written in words, and real numbers used for the wrong thing, pass. Whether the outcome is said in words the sponsor would use, or the failure is the most telling one to show, is for you and a rehearsal to judge.

## Check questions

```question
id: golden-live
prompt: You want the live case to go well, so you pick acme-gs-03 from the golden set. What does the check say, and why?
options:
  - "Nothing: any contract will do"
  - It refuses it, because the gate has scored the golden set already, so showing it again proves nothing new
answer: It refuses it, because the gate has scored the golden set already, so showing it again proves nothing new
explanation: >-
  The build was improved against the golden set. A contract from this week, picked by the customer, is the case the
  sponsor has reason to believe.
```

```question
id: why-failure
prompt: Why show a failure on purpose to the person who decides whether to buy?
options:
  - To lower their expectations
  - Because a system that fails safely and says so is one they can defend; they will find the limits anyway, and better from you
answer: Because a system that fails safely and says so is one they can defend; they will find the limits anyway, and better from you
explanation: >-
  The flagged release period is the system doing what the scope asked: leave a missing value empty and send it to a
  person, never guess it.
```

```question
id: chosen-by
prompt: The forward deployed engineer chooses the live case. Does the script pass?
options:
  - Yes, if the contract is from this week
  - "No: the live case is chosen by someone at acme-travel, so nobody can say it was picked because it works"
answer: "No: the live case is chosen by someone at acme-travel, so nobody can say it was picked because it works"
explanation: >-
  The chooser is a role from the stakeholder map. The contracts lead knows which contracts are hard.
```

```question
id: one-decision
prompt: In your own words, why does the demo end with exactly one question, for the sponsor?
answer: >-
  Because the demo exists to get a decision, and a list of questions lets the room discuss without deciding. One
  question, put to the person who can answer it, gets a yes, a no, or a condition.
explanation: >-
  The other questions (the hotels team, flights) go into the next scope, through [step 2.3](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/course/exercises/24/README.md)'s change control.
```

## Hands-on

`main.py` holds `STAKEHOLDERS`, `SECTIONS`, `SLOT_MINUTES`, `MIN_WORDS`, the patterns (`PERCENT` among them), `FIELD_WORDS`, `STAGES`, the models, `load_week`, `sections`, `says`, `holds` and `words_in`. `pilot-week.json` holds the gate report and this week's contracts as the build read them. Write two functions, then the script, and read `test_main.py` first:

- `timings(found)`: each section's minutes, or None.
- `script_problems(text, week)`: every problem, in the docstring's order and wording.
- `demo-script.md`: your demo script, under its five headings. The tests check it with your code.

Press **Run tests**. Then run it, in a second terminal in the `course` folder:

```sh
source .venv/bin/activate
cd .workshop/tracks/python/playgrounds/50   # this step's folder: 50 is step 5.1
python main.py
```

It prints each section's minutes, then the problems with your script, or that it is ready to rehearse.

## Recap and next

The demo opens with the agreed outcome and today's score, shows a real contract the customer chose and one honest failure, names the adoption measure and asks for one decision. **Next:** step 5.2 measures that adoption from the usage log.
