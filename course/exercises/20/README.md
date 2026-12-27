# In scope, out of scope, assumptions

## Concept

Module 1 ends with a discovery brief that the sponsor signs: the request, the real problem behind it, and the evidence. A brief says what is wrong. It does not say what will be built, what will not, or what everyone is taking for granted. Without that, the sponsor imagines one system, the contracts lead another, and the engineer a third, and each finds out at the demo. The **scope of work** is the agreement that prevents it. It is the second stage of [step 0.1](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/course/exercises/01/README.md)'s map, and the sponsor signs it too.

## Theory

**Four sections.** acme-travel's scope has a goal and three lists, and every item in the lists has an id that later documents cite: the milestones of step 2.3, and the success criteria of Module 3 ([step 3.1, "From 'accurate' to criteria you can measure"](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/course/exercises/30/README.md)).

| Section | What it says | At acme-travel |
|---|---|---|
| Goal | The result, in one or two lines the sponsor would repeat | Cut the hand typing of contracts, and the costly mistakes in release periods and per-person rates |
| In scope (`S1`, `S2`, …) | What is built, each item citing the brief's real-problem evidence | S4: propose the release period once, for the catalogue and the allocation tracker [N3, N4, N12] |
| Out of scope (`O1`, …) | What is not built, said out loud | O1: writing to the booking system, which only the nightly export does [N16] |
| Assumptions (`A1`, …) | What must be true for the plan to work, each with the role that confirms it | A1: contract text may go to a model provider in the UK or the EU under a data processing agreement (confirmed by: data protection officer) |

**In scope traces to the real problem.** Every item in scope cites at least one id that the brief's real problem cites. An item that traces to nothing in the real problem is someone's idea of a good feature, and it costs the time the real problem needs. If it really matters, it goes back to the sponsor as a change to the brief, not quietly into the scope. A citation can still be wrong, pointing at a note that does not support the item: the code sees that the id is there, and the sponsor's review checks that it says what the item claims.

**Out of scope is half the agreement.** The exclusions are where expectations go wrong. The sponsor of step 0.2 may well imagine rates loaded straight into the booking system; the IT lead says nothing should write to it but the nightly export (N16). Writing that down as O1 turns a future argument into a sentence everyone has read. A scope with fewer than two exclusions has not thought about its edges. And an item cannot be both in and out: the code flags an in-scope and an out-of-scope item that share four fifths or more of their words, which is the usual sign of a list copied and half edited.

**Assumptions have owners.** An assumption is a fact the plan depends on and nobody has checked yet: that a service account can read the mailbox, that contract text may go to a provider in the EU. Each one names the role that confirms it, so it gets checked by the person who knows, before the build depends on it. "(confirmed by: sponsor)" for a question about data protection is a signature in the wrong place, and the review of the scope is where someone says so.

**What the code checks, and what it cannot.** `scope_problems` checks the form, and a scope can pass it while saying the opposite of what it should, such as "nobody needs to approve a row". So the tests on your own scope read it line by line, for what acme-travel's brief requires, written so that a line has to say it plainly:

| Section | A line that counts says | For example |
|---|---|---|
| In scope | the release period | S4: Propose the release period once, for both the catalogue and the allocation tracker |
| In scope | flag, with missing, absent or gaps | S2: Flag for a person every missing field, leave it empty, and never guess one |
| In scope | a person approves, then before | S5: A person approves every proposed row before it enters the catalogue |
| Out of scope | the booking system | O1: Writing to the booking system, which only the nightly export does today |
| Assumptions | a data processing agreement is in place, confirmed by the data protection officer | A1: A data processing agreement is in place with the model provider … (confirmed by: data protection officer) |

A line that matches still does not count if it carries a negation anywhere: not, no, never, without, nobody, no one, nothing, isn't, doesn't, don't, cannot, can't, or "anything other than". The one exception is a phrase that forbids what the scope rules out: "never guess", "never substitute a default", "never use a default". Outside those phrases, a line that mentions a default or a guess does not count either, because it tells the system to make a value up (N4). So "A person does not need to approve any row", "Flag no missing fields" and "Flag every missing field and use a default value" do not count, and "Flag every absent field and never substitute a default value" does. The patterns are `REQUIRED` in `main.py`, and `python main.py` says which fact a scope still has to state. The checker catches the common mistakes, not every soft line ("a person approves rows before entry, unless it is busy" still passes): the sponsor's review is still the real check. `scope_problems` checks four sections, items with their ids, ids used once, at least six words to each item, every item in scope tracing to the real problem, at least two exclusions, nothing both in and out, and a confirmer on the map for every assumption. Your own scope is also checked for what this brief requires: the release period, flagged gaps and a person's approval in scope, the booking system out, and a data processing agreement confirmed by the data protection officer. Whether the goal is the right size, or an assumption the right one, is for you and the sponsor to judge.

## Check questions

```question
id: trace
prompt: The contracts lead asks for a report of each supplier's rates over five years. Nothing in the brief's real problem is about it. Where does it go?
options:
  - In scope, because the contracts lead asked for it
  - Out of scope for now, and back to the sponsor as a possible change, because it traces to nothing in the real problem
  - In the assumptions
answer: Out of scope for now, and back to the sponsor as a possible change, because it traces to nothing in the real problem
explanation: >-
  It may be a good idea. It is not the problem the sponsor signed, and it takes time from the release periods. Writing
  it out of scope keeps the request visible; step 2.3's change control is how it comes in if the sponsor agrees.
```

```question
id: why-out
prompt: Why does the scope list what is not built?
options:
  - To make the document longer
  - Because the exclusions are where people's expectations differ, and writing them down settles the difference before the demo, not at it
  - Because the template has a section for it
answer: Because the exclusions are where people's expectations differ, and writing them down settles the difference before the demo, not at it
explanation: >-
  "It doesn't load the booking system?" is a terrible question to hear in an executive demo. As O1 in a signed scope,
  it is a question nobody asks.
```

```question
id: confirmer
prompt: 'An assumption reads "Contract text may go to a provider in the EU (confirmed by: sponsor)". What is wrong?'
options:
  - Nothing, because the sponsor decides everything
  - The wrong role confirms it; whether contract text may leave the company is the data protection officer's call
answer: The wrong role confirms it; whether contract text may leave the company is the data protection officer's call
explanation: >-
  The code only checks that the role is on the map. The review checks that it is the role who knows: here the data
  protection officer, whose note N18 sets the condition.
```

```question
id: scope-judgement
prompt: In your own words, what does a scope with no problems from scope_problems prove, and what does it not?
answer: >-
  It proves the scope is complete and traceable: every item has an id and says something, everything in scope traces
  to the real problem, the edges are written down, and every assumption has someone to confirm it. It does not prove
  the goal is the right size, the exclusions are the right ones, or each confirmer is the person who knows.
explanation: >-
  As with the brief, the tests make the form cheap to check, so the sponsor's review can be about the judgement.
```

## Hands-on

`main.py` holds `STAKEHOLDERS`, `SECTIONS`, `PREFIXES`, `MIN_WORDS`, and the given helpers: `sections`, `cited_ids`, `body` (a line without its id, citations and confirmer), `same_words` and `real_problem_evidence`. `discovery-brief.md` is the brief of step 1.4. This step has two parts, and the tests check both:

1. **The code.** Write `confirmer(line)`, the role inside "(confirmed by: …)", and `scope_problems(text, brief)`, every problem with a scope, in the order and wording of the docstring.
2. **The scope.** Write `scope-of-work.md` for acme-travel. The starter has the four headings and nothing under them. Write items as `- S1: …`, `- O1: …` and `- A1: … (confirmed by: <role>)`, at least four in scope and three assumptions. The last tests check that your scope has no problems and names what the brief requires.

Press **Run tests**. Then run it, in a second terminal in the `course` folder:

```sh
source .venv/bin/activate
cd .workshop/tracks/python/playgrounds/20   # this step's folder: 20 is step 2.1
python main.py
```

It lists every problem with your scope, then every fact it still has to state, or prints "The scope of work is ready for the sponsor to sign off." With the starter's empty scope it lists the four empty sections.

## Recap and next

The scope turns the brief into an agreement: what is built and why, what is not, and what is assumed and by whom. **Next:** step 2.2 asks what could go wrong with it, and where the contracts' data goes.
