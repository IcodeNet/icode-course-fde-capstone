# The discovery brief

## Concept

Steps 1.1 to 1.3 each leave a piece of the map: checked notes, a workflow with a baseline of 11.7 hours a week, and a data profile where only 38% of contracts have no trap. The sponsor will read none of them. What the sponsor reads, and signs, is one page that says what was asked for, what the problem really is, and the evidence for the difference. That page is the **discovery brief**, and it is the artefact of the first stage in step 0.1's map. This step writes it, and writes the code that keeps it honest.

## Theory

**Six sections.** The brief has the six parts that every discovery needs, in this order:

| Section | What it says | At acme-travel |
|---|---|---|
| Stated problem | The request, in the customer's words | "Load the rates from the supplier contracts" (N1) |
| Real problem | What discovery found is costing time or money | Release periods and cancellation terms typed by hand, where the costly mistakes are; per-person rates typed as room rates (N3 to N6) |
| Workflow | The work as observed, with the baseline | 23.3 minutes a contract, 11.7 hours a week, the release period typed twice, four workarounds (step 1.2) |
| Data | Where the data is, who owns it, and its bad day | PDFs in the contracts mailbox, about 30 a week; the sample's shares (step 1.3) |
| Constraints | What limits any solution | Supplier contacts' personal data in every contract; no contract text outside the UK or the EU without an agreement (N17, N18) |
| Owner | The one role at the customer who owns the result after the engagement | the contracts lead |

**Every line cites its evidence.** A line ends with the ids it rests on in square brackets: note ids from step 1.1, `workflow` for step 1.2's map, or `sample` for step 1.3's profile. The sponsor can then ask "where does 11.7 hours come from?" and get an answer in seconds. A line with no evidence is an opinion of the engineer's, and the brief holds none.

**The real problem rests on events.** The stated problem may rest on an opinion: it usually does, and that is fine, because it is the request. The real problem must cite at least one observed event, or it is only the engineer's opinion set against the sponsor's. It must also differ from the stated problem. Sometimes discovery confirms the request, and then the brief says so in its own words with the events behind it. A real problem that repeats the request word for word has not been looked for.

**One owner.** The owner is a single role from the stakeholder map: the person the customer holds responsible for the result, who the engineer's work is handed to in Module 6. A brief with two owners, or "the team", has none.

**What the code checks, and what it cannot.** `brief_problems` checks the form: six sections, all filled, every line citing evidence that exists, the real problem resting on an event and differing from the request, one owner from the map. It cannot tell whether the real problem is the *right* one, or whether the sponsor will accept it. That judgement is yours, and the conversation in which the sponsor signs the brief is where it is tested. A useful habit: read your real problem aloud to someone who was not in the interviews, and ask whether the evidence lines convince them.

## Check questions

```question
id: real-on-opinion
prompt: The real problem section says "Release periods cost money [N5]", where N5 is the contracts lead's opinion. What is wrong?
options:
  - Nothing, because the contracts lead knows the work
  - The real problem rests only on an opinion; it needs an observed event, such as the room sold after its release date (N4)
  - N5 should be in the stated problem
answer: The real problem rests only on an opinion; it needs an observed event, such as the room sold after its release date (N4)
explanation: >-
  The contracts lead is probably right, and the brief has to show it. With N4 the sponsor sees the event, the hotel
  and the £380, which is far harder to dismiss than a view.
```

```question
id: same-as-request
prompt: Discovery finds that the request was right after all. What should the real problem section say?
options:
  - Copy the stated problem, word for word
  - Say what was confirmed in your own words, with the observed events that confirm it
  - Leave it empty
answer: Say what was confirmed in your own words, with the observed events that confirm it
explanation: >-
  A confirmed request is a finding, and it needs its evidence like any other. Copying the request shows nothing was
  checked, which is why the code flags it.
```

```question
id: one-owner
prompt: Why must the brief name exactly one owner, as a role?
options:
  - Because the template has one line for it
  - Because a result owned by two people, or by "the team", is owned by nobody, and the handover in Module 6 needs one person to hand to
answer: Because a result owned by two people, or by "the team", is owned by nobody, and the handover in Module 6 needs one person to hand to
explanation: >-
  The owner accepts the result and runs it after the engagement. Several people can help; one role is answerable.
```

```question
id: checked-or-judged
prompt: In your own words, what does a brief with no problems from brief_problems prove, and what does it not?
answer: >-
  It proves the brief is complete and traceable: every section is filled, every line points to evidence that exists,
  and the real problem rests on observed events. It does not prove that the real problem is the right one, or that
  the sponsor will agree; that is a judgement, tested when the sponsor reads and signs it.
explanation: >-
  Tests make the evidence easy to check, so the conversation with the sponsor is about the judgement, not about
  where a number came from.
```

## Hands-on

`main.py` holds `STAKEHOLDERS`, `SECTIONS`, `OTHER_EVIDENCE`, the notes' reader from step 1.1, `sections` (which splits a brief at its `## ` headings), `words` and `load_interviews`. `interviews.md` is the notes after step 1.1's checks. This step has two parts, and the tests check both:

1. **The code.** Write `cited_ids(line)`, the ids a line cites, and `brief_problems(text, interviews)`, every problem with a brief, in the order and wording of the docstring.
2. **The brief.** Write `discovery-brief.md` for acme-travel. The starter has the six headings and nothing under them. Write each line as a bullet that ends with its evidence, such as `[N4, N5]` or `[workflow]`, and the owner as one role on a line of its own. Use step 1.2's and step 1.3's numbers. The last two tests check your brief: no problems, and a real problem citing at least two observed events.

Press **Run tests**. Then run it, in a second terminal in the `course` folder:

```sh
source .venv/bin/activate
cd .workshop/tracks/python/playgrounds/16   # this step's folder: 16 is step 1.4
python main.py
```

When it says the brief is ready for the sponsor to sign off, compare yours with the **Solution** tab's example. Yours can differ in words and order and still be right.

## Recap and next

The discovery brief puts week one on a page: the request, the real problem it hides, the baseline, the data's bad day, the limits and the owner, with every line traceable to its evidence. **Next:** the Module 1 recap, then Module 2, which turns the signed brief into a scope of work.
