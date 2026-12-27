# From "accurate" to criteria you can measure

## Concept

Module 2 ends with a signed scope and milestones accepted by draft criteria, such as C1, "every proposed release period matches the agreed reading". Draft criteria were written quickly, and some of them still say what everyone hopes rather than what anyone can check. "The extractor is accurate and fast" sounds like a criterion; two people can watch the same demo and disagree about whether it is met. [Step 0.2](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/course/exercises/02/README.md) shows where that leads: one prototype, a score of 100% for the sponsor and 17% for the contracts team. This module settles which number counts, in writing, before Module 4 builds anything. This step makes each criterion measurable.

## Theory

**A criterion a test can measure.** `criteria.json` holds acme-travel's first written criteria. Each says, in a sentence, what must be true; then it names a **kind** of measure, the catalogue fields it measures, whether it is **critical** (a single failure blocks a release, whatever the average), and the notes it answers.

| Kind | What a test checks | At acme-travel |
|---|---|---|
| `exact_match` | Each listed field equals the agreed reading of the contract | C1: every proposed release period matches the agreed reading |
| `flagged_not_guessed` | Each listed field, when the contract does not state it, is empty and flagged for a person | C2: a field the contract does not state is flagged, never guessed |
| `approval_required` | No proposed row reaches the catalogue without a person's approval; it measures no single field | C6: no proposed row reaches the catalogue without a person's approval |
| `pass_rate` | The share of golden-set cases that pass is at least a **threshold**, above a half and at most 1 | the pass mark of step 3.2 |

**Vague words measure nothing.** "Accurate", "fast", "better", "good", "efficient", "reliable", "easy" and "user-friendly" describe a feeling about the result, and so do their usual forms, such as "accurately", "faster", "improved" and "good-quality". A criterion that uses one is rewritten to say how it is measured: "accurate" becomes "every release period matches the agreed reading"; "fast" becomes a time limit, if speed matters to anyone in the notes. The code finds the words; you write what replaces them. The list catches the common words, not every way of being vague: "mostly right" or "about as right as a person" still pass, so the contracts lead's review is the real check.

**Each criterion answers an observed event.** As in [step 1.4](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/course/exercises/16/README.md), opinions start a conversation and events settle it. C4, "cancellation terms are better than the team's typing today", cites only N5, the contracts lead's opinion that cancellation terms cost money. The criterion may well be right; it needs an observed event behind it, such as N8 (a contract whose cancellation terms in a paragraph took 25 minutes to type).

**The costly fields are critical.** The release period and the cancellation terms are where mistakes cost money (N4, the room sold after its release date; N5). Each is measured by a critical `exact_match` criterion, so a build that gets one release period wrong does not ship, however good its average. And every catalogue field is measured by some `exact_match` criterion: a field nobody measures is a field nobody will notice going wrong. The given draft leaves the currency and the season dates unmeasured.

**What the code cannot check.** The code checks the form of each criterion: its kind, its fields, its words and its evidence. It cannot tell whether the statement means anything: "the fields are fine on Tuesdays", marked `exact_match` on the release period and citing N4, passes every check. Reading each statement aloud with the contracts lead is how that is caught.

**Where this comes from.** Golden sets, metrics and their pitfalls are taught in [AI Agents and Evals](https://github.com/IcodeNet/icode-course-agents-evals); regression gates in CI are the work of [course 5, Eval gates and production monitoring](https://github.com/IcodeNet/icode-course-fde-evals), whose Modules 0 to 3 are written, the gates among them ([Module 3](https://github.com/IcodeNet/icode-course-fde-evals/blob/main/course/exercises/30/README.md)), and whose Module 4 is coming soon. This module adds the part neither covers: the criteria as the contract with this customer, traced to their own evidence.

## Check questions

```question
id: vague
prompt: Which of these is a criterion a test can measure?
options:
  - The extractor is accurate on this season's contracts
  - Every proposed release period matches the agreed reading of its contract
  - The contracts team finds the extractor easy to use
answer: Every proposed release period matches the agreed reading of its contract
explanation: >-
  "Accurate" and "easy" are judgements; two people can disagree about them watching the same demo. A release period
  either matches the agreed reading or it does not, and a test can check that every time.
```

```question
id: critical
prompt: Why is the release period measured by a critical criterion, rather than only counted in the pass rate?
options:
  - Because it is the first field in the catalogue
  - Because one wrong release period can cost money on its own (N4), so one failure must block a release whatever the average
answer: Because one wrong release period can cost money on its own (N4), so one failure must block a release whatever the average
explanation: >-
  A pass rate of 95% can hide the one case that loses £380 (N4: moving the guests to another hotel cost £380 more).
  A critical criterion makes that case count on its own.
```

```question
id: event
prompt: A criterion cites only the contracts lead's opinion. What does the step's code report, and why?
options:
  - Nothing, because the contracts lead knows the work
  - That it answers no observed event, because a criterion the customer signs should rest on something that happened, not only on a view
answer: That it answers no observed event, because a criterion the customer signs should rest on something that happened, not only on a view
explanation: >-
  The fix is usually easy: find the event behind the view, here N8's 25-minute contract, and cite it. If there is none,
  the criterion may be measuring the wrong thing.
```

```question
id: unmeasured
prompt: In your own words, why does every catalogue field need some criterion that measures it?
answer: >-
  A field that no criterion measures can go wrong without any test noticing, so the build can pass while that field is
  broken. Measuring every field, even the easy ones, means the golden set checks the whole row the catalogue receives.
explanation: >-
  The prototype of step 0.2 was never checked on cancellation terms because nobody asked. Coverage is how a
  specification stops that happening again.
```

## Hands-on

`main.py` holds `NEEDED_FIELDS`, `COSTLY_FIELDS`, `VAGUE`, `MIN_WORDS`, the `Criterion` model, the notes' reader and two loaders. `interviews.md` is the notes of step 1.4. Write two functions, and read `test_main.py` first:

- `vague_words(statement)`: the vague words in a statement, as whole words in any case, in the order of `VAGUE`, each once. "Breakfast" does not contain "fast".
- `criteria_problems(criteria, notes)`: every problem, criterion by criterion, then the fields, in the order and wording of the docstring.

Press **Run tests**. Then run it, in a second terminal in the `course` folder:

```sh
source .venv/bin/activate
cd .workshop/tracks/python/playgrounds/30   # this step's folder: 30 is step 3.1
python main.py
```

It prints eight problems: C4's "better" and its missing event, C5's "accurate", "fast" and missing event, and the currency and season dates that nothing measures.

## Recap and next

A criterion a test can measure names its kind, its fields and its evidence; the costly fields are critical, and every field is measured. **Next:** step 3.2 turns the criteria into a golden set of contracts with agreed readings, and the specification the contracts lead signs.
