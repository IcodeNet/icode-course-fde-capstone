# From one engagement to a pattern

## Concept

Module 6 frees acme-travel: its own team runs the extractor and its service owner has accepted the handover. Everything the engagement learned is now in documents only acme-travel will read. The next team, at the next tour operator, starts from nothing and builds what the sponsor's sentence asks for, lets the model guess a release period, and reads a rate per person as a room rate, one trap at a time. A **pattern** writes the lesson down for a stranger. It is the last document in [step 0.1](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/course/exercises/01/README.md)'s map, reviewed by the practice lead at the engineer's own firm.

## Theory

**Seven sections.**

| Section | It says | Written for |
|---|---|---|
| Problem | What goes wrong, in a sentence a stranger recognises | The next customer |
| Context | When the pattern applies: volume, shapes, who knows what | The next customer |
| Design | The shape of the solution, without the code | The next customer |
| Traps | The mistakes this kind of engagement invites, each tied to a finding | The next team |
| Evidence | What this engagement found, with its findings cited | Anyone who doubts a trap |
| Template | Where to start: the starter kit of [step 7.2](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/course/exercises/72/README.md) and its documents | The next team |
| Review | "Reviewed by: practice lead" | The practice |

**Written for the next customer.** Problem, Context, Design, Traps and Template name no customer and no supplier: "a team types supplier contract terms by hand", not "acme-travel's contracts team". The check looks for the shared name of every invented customer and supplier, "acme" in any case and form (acme-travel, Acme Harbour Hotel, ACME, Acme's); a name it cannot know, such as a real person's, is the practice lead's to catch. A pattern that names its first customer is a case study; one that does not can be picked up by someone who has never heard of them. Evidence is where the names belong, because that is where the reader checks the claim.

**Every trap tied to a finding.** `findings.json` holds what this engagement found, from the interview notes of step 1.1 to the shadow week of step 6.3, each with its source. A trap cites the findings behind it, `[F1, F5]`, as the discovery brief cited its notes. A trap with no finding is an opinion, and the next team cannot tell it from a fact.

**Reviewed by the practice lead.** The practice lead reads the pattern before other teams reuse it: someone who was not on the engagement, so that what is obvious to the people who were there gets written down.

**What the code checks, and what it cannot.** `pattern_problems` checks the sections, their length, that the general sections name no customer or supplier, the traps' ids and findings, the evidence's citations, that the template names every starter of the kit, and the reviewer. Whether the design is the right one to reuse, or a trap is worded so a stranger understands it, is the practice lead's review.

## Check questions

```question
id: names
prompt: 'The Design section says "acme-travel''s contracts team approves every row". What does the check say, and why?'
options:
  - Nothing, the design is correct
  - It names a customer in a general section; written for the next customer, it says "a person approves every row"
answer: 'It names a customer in a general section; written for the next customer, it says "a person approves every row"'
explanation: >-
  The design is the same at the next tour operator. The name ties it to one customer and makes a stranger wonder
  whether it applies to them.
```

```question
id: trap-finding
prompt: Why does each trap cite a finding?
options:
  - Because every trap needs a footnote
  - So the next team can tell a trap that cost this engagement money from one somebody worried about
answer: So the next team can tell a trap that cost this engagement money from one somebody worried about
explanation: >-
  T2, the guessed release period, cites F1 (a room sold after its release date, £380) and F5 (a build blocked by
  it). That is why the next team should believe it.
```

```question
id: handover-pattern
prompt: Which of these belongs in the pattern rather than in acme-travel's handover pack?
options:
  - The runbook entry for model-unreachable
  - The trap of reading a rate per person as a room rate
answer: The trap of reading a rate per person as a room rate
explanation: >-
  The runbook is for running this system. The trap is for anyone building the next one.
```

```question
id: reviewer
prompt: In your own words, why does someone who was not on the engagement review the pattern?
answer: >-
  Because the people who were there know the context and fill in gaps without noticing. A reviewer from outside
  reads it as the next team will, and finds the steps and reasons that are missing.
explanation: >-
  It is the same reason the shadow week has the owner answer alerts alone: the test is whether it works without the
  people who wrote it.
```

## Hands-on

`main.py` holds `SECTIONS`, `GENERAL`, `MIN_WORDS`, `TRAP_WORDS`, `MIN_TRAPS`, `TEMPLATE_FILES`, `REVIEWER`, the patterns, the `Finding` model, `load_findings`, `headings`, `sections`, `cited_ids` and `words`. `findings.json` holds the engagement's findings. Write two functions, then the pattern, and read `test_main.py` first:

- `trap_problems(lines, findings)`: every problem with the traps.
- `pattern_problems(text, findings)`: every problem with a pattern, in the docstring's order and wording.
- `pattern.md`: your pattern, under its seven headings. The tests check it with your code.

Press **Run tests**. Then run it, in a second terminal in the `course` folder:

```sh
source .venv/bin/activate
cd .workshop/tracks/python/playgrounds/70   # this step's folder: 70 is step 7.1
python main.py
```

It prints the problems with your pattern, or that it is ready for the next engagement.

## Recap and next

The engagement's lesson is written for a stranger: general where it can be, every trap tied to a finding, reviewed by the practice lead. **Next:** step 7.2 turns the pattern's template into code that starts the next engagement.
