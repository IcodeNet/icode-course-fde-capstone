# A starter kit for the next engagement

## Concept

Step 7.1's pattern tells the next team what to do and where to start. "Where to start" is usually last year's folder, copied, with the old customer's name searched for and replaced, and missed in a heading or two; and a signed specification from the old customer, sitting in the new folder as if it applied. A **starter kit** does it in code: one call makes a new engagement's folder from templates, with the new customer's names filled in and nothing of the old one left.

## Theory

**Templates, with placeholders.** `templates/` holds the starter of every document of step 0.1's map: the discovery brief, the scope of work, the evaluation specification, the demo script, the handover README, and `engagement.json`, the record step 0.1 reads. Each is the starter its step uses, headings only, with `{{customer}}`, `{{project}}` and `{{today}}` where the names go. The evaluation specification is unsigned and has no cases: a golden set is the new customer's to agree, never one copied from the last.

**Filled exactly.** `fill` replaces each placeholder with its value, and refuses a placeholder that has no value, or one written another way, such as `{{ customer }}`. A placeholder that silently stays in a document is the old copy-and-replace mistake again. A value goes in as it is: if a project name happened to contain `{{customer}}`, it is not filled a second time.

**Names that are safe.** The customer becomes a folder name and an id in every document, so it is lower case words joined by hyphens, never `../acme`, which would write outside the folder. `today` is an ISO date, as everywhere in this course.

**Nothing over anything, all or none.** The kit refuses a folder that already holds files, so it can never overwrite someone's work. It fills every template first, checks that each JSON file is still valid JSON, and only then writes, so a failure leaves no half-made folder. This is step 4.4's all-or-none load, applied to files.

**The second engagement.** Module 8, the capstone ([coming soon](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/docs/course-plan.md#module-8--capstone-advanced-a-second-engagement)), starts acme-excursions with this kit: `python main.py` makes its folder.

**What the code checks, and what it cannot.** The tests check the filling, the names, the refusals and that the documents keep their headings. Whether the templates hold the right documents is the pattern's question, reviewed in step 7.1.

## Check questions

```question
id: unsigned
prompt: Why does the kit's evaluation specification have no cases and no signature?
options:
  - To keep the file small
  - Because a golden set and its sign-off belong to each customer; one copied from acme-travel would gate the new build on the wrong customer's contracts
answer: Because a golden set and its sign-off belong to each customer; one copied from acme-travel would gate the new build on the wrong customer's contracts
explanation: >-
  The kit gives the shape. The new customer's contracts lead agrees the cases and signs them, as in Module 3.
```

```question
id: overwrite
prompt: The target folder already holds the team's notes. What does new_engagement do?
options:
  - Writes the templates beside the notes
  - Refuses, and leaves the folder as it is, because a new engagement starts in an empty folder
answer: Refuses, and leaves the folder as it is, because a new engagement starts in an empty folder
explanation: >-
  A starter that may overwrite files is one nobody dares to run twice.
```

```question
id: all-or-none
prompt: The fifth template has a placeholder with no value. What is on disk afterwards?
options:
  - "Nothing: every template is filled before anything is written"
  - The first four documents
answer: "Nothing: every template is filled before anything is written"
explanation: >-
  A half-made folder looks like a started engagement and is missing pieces. Filling first, then writing, means
  either the whole kit or nothing.
```

```question
id: why-code
prompt: In your own words, why make the next engagement's folder with code instead of copying the last one?
answer: >-
  Copying carries the last customer's words, numbers and signatures into the new folder, and some always survive the
  search and replace. Code starts from templates that never held a customer's details, fills in the new names
  exactly, and refuses anything left unfilled.
explanation: >-
  The pattern's evidence says why the traps matter; the kit makes the first step of avoiding them automatic.
```

## Hands-on

`main.py` holds `TEMPLATES`, `PLACEHOLDER`, `NAMES` and `CUSTOMER`. `templates/` holds the documents' starters. Write three functions, and read `test_main.py` first:

- `fill(text, names)`: the text with its placeholders filled, or a `ValueError`.
- `name_problems(names)`: every problem with the names.
- `new_engagement(target, names)`: the new folder, all or none, and the files written.

Press **Run tests**. Then run it, in a second terminal in the `course` folder:

```sh
source .venv/bin/activate
cd .workshop/tracks/python/playgrounds/72   # this step's folder: 72 is step 7.2
python main.py
```

It makes acme-excursions' folder in a temporary folder, lists its six files, and prints its discovery brief's title.

## Recap and next

The next engagement starts from templates, filled exactly, all or none, never over anyone's work, with an unsigned specification for the new customer to agree. **Next:** step 7.3 counts the needs that keep coming back across engagements, for the product team.
