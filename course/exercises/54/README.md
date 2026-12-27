# The one-page executive summary

## Concept

Steps [5.1](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/course/exercises/50/README.md) and [5.2](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/course/exercises/52/README.md) give the sponsor a demo and the adoption numbers. The demo lasts twenty minutes; the decision lasts longer, and travels to people who were not in the room: the finance director, the board, the next sponsor. They read one page. Written by hand, that page is where numbers drift: 11.7 hours becomes "12 hours", a percentage nobody measured slips in, and a figure arrives with no way to check it. This step writes the page from the evidence, and checks any version of it, including one a person edits afterwards. It is the last document of the demo stage of the [supplier contract and rate extractor](https://github.com/IcodeNet/icode-travel-supplier-extractor)'s engagement.

## Theory

**One page, five sections.** The outcome agreed; today's score; the failure shown and how it is handled; adoption; and the decision needed. Three hundred words fit a page with its headings. The sponsor forwards it, so it has to stand on its own.

**Every number from the evidence.** The evidence is one file: [step 4.5](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/course/exercises/48/README.md)'s gate report, the failure of [step 5.1](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/course/exercises/50/README.md), and [step 5.2](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/course/exercises/52/README.md)'s funnel and hours. `numbers_in` reads every number of a text (ids such as acme-ct-117 and build labels such as v0.4 are not numbers anyone weighs, so they are left out), and every number on the page must be one of the evidence's. "12 hours" for 11.7 is caught, and so is "95% of the team happy", because no source holds 95. 4.50 and 4.5 are the same number.

**Every number with its source.** A line that holds a number cites where it comes from, in square brackets: `[gate report]`, `[usage log]` or `[baseline]`. A reader who doubts a figure knows where to look, and a figure with no source is one nobody can check. Each number must also be one the cited source holds (`numbers_by_source`): the gate report holds the score and the pass mark, the usage log the week, the funnel, the drop and the hours, the baseline [step 1.2](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/course/exercises/12/README.md)'s hours. So "90% of the team relied on it [usage log]" is caught: 90 is the gate's pass mark, not a usage figure. Lines between the title and the first section are checked the same way. The title is the one line that cites nothing: its week is checked against the evidence's week instead.

**The facts that must be there.** Today's score as the gate gives it ("10 of 10"), the failure's own contract, the hours saved against the baseline, and one question, naming the sponsor. A page that drops the failure, or improves the score, is not the evidence's page.

**Generated, then checked.** `summary` writes the page; `summary_problems` checks it. The page passes its own check, and the check is what still holds after someone edits the page by hand to make it read better. This is the [step 0.1](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/course/exercises/01/README.md) rule, one document per stage that the right role signs, applied to the last document the sponsor reads before deciding.

**What the code checks, and what it cannot.** The length, the sections, the numbers and the sources that hold them, the score, the failure, the hours and the single decision. Numbers written in words ("about five") are not read, and a real number of the right source used for the wrong thing ("6 hours" from the six intended users, cited to the usage log) passes: the reader's eye is the check for those. Whether the outcome is the one the sponsor cares about most, or the decision is the right one to ask for, is judgement: rehearse the page with the contracts lead first.

## Check questions

```question
id: rounded
prompt: A colleague edits "4.5 of 11.7 hours" to "4.5 of 12 hours", because it reads better. What happens?
options:
  - "Nothing: 12 is close enough"
  - The check names 12 as not in the evidence, and says the hours saved are missing
answer: The check names 12 as not in the evidence, and says the hours saved are missing
explanation: >-
  A rounded figure is a different figure. The sponsor may compare it with step 1.2's baseline, and they should find
  the same number.
```

```question
id: source
prompt: Why does each line with a number name its source?
options:
  - So the page looks thorough
  - So anyone who doubts a figure can find where it comes from, and a figure with no source stands out
answer: So anyone who doubts a figure can find where it comes from, and a figure with no source stands out
explanation: >-
  The page travels without you. Its sources are how a reader you never meet can check it.
```

```question
id: failure-page
prompt: Should the one-page summary keep the failure shown in the demo?
options:
  - No, a summary should only say what went well
  - Yes, because the safe handling of a failure is part of the evidence the sponsor's decision rests on
answer: Yes, because the safe handling of a failure is part of the evidence the sponsor's decision rests on
explanation: >-
  Someone who reads only the page should learn what the people in the room learned, including the honest limit.
```

```question
id: why-generate
prompt: In your own words, why generate the page from the evidence, and still check it?
answer: >-
  Generating it puts the evidence's numbers on the page without retyping them. Checking it keeps them right when
  someone edits the wording afterwards, which always happens to a document an executive will forward.
explanation: >-
  The same idea as the gate on every change in step 4.5: what was right once is checked again whenever it changes.
```

## Hands-on

`main.py` holds `SECTIONS`, `SOURCES`, `PAGE_WORDS`, the patterns, the models, `load_evidence`, `sections`, `holds` and `numbers_by_source`. `evidence.json` holds the week's evidence. Write three functions, and read `test_main.py` first:

- `numbers_in(text)`: every number, in order, as a `Decimal`, without the ids and build labels.
- `summary(evidence)`: the page, exactly as the docstring gives it.
- `summary_problems(text, evidence)`: every problem, in the docstring's order and wording.

Press **Run tests**. Then run it, in a second terminal in the `course` folder:

```sh
source .venv/bin/activate
cd .workshop/tracks/python/playgrounds/54   # this step's folder: 54 is step 5.3
python main.py
```

It prints the page, then that it is one page with every number sourced.

## Recap and next

The sponsor's page is written from the evidence and checked whenever it changes: one page, every number sourced, the failure kept, one decision asked. **Next:** the Module 5 recap, then [Module 6](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/docs/course-plan.md#module-6--handover), handover, coming soon.
