# The handover pack, checked like code

## Concept

Module 5 wins the roll-out: the sponsor says yes, and the whole contracts team moves to the extractor. An engagement can still end badly at this point, when the system works only while its engineer is there to answer questions. The engineer leaves; the first alert arrives on a Sunday; nobody knows what the evals are or who may change a prompt. The **handover pack** is what prevents that, and it is the handover stage's document in [step 0.1](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/course/exercises/01/README.md)'s map, signed by the service owner. This step checks the pack the way code is checked.

## Theory

**The pack, beside the code.** acme-travel's pack is the folder `handover/`, kept in the service's own repository so it changes when the code changes:

| Part | What it is for |
|---|---|
| `README.md` | What it does, who owns it and how to run it, with a link to the signed specification |
| `runbook.md` | Each alert and what to do about it (step 6.2 checks it against the code) |
| `evals/eval-spec.json` | The signed specification of Module 3, the one step 4.5's gate scores |
| `evals/README.md` | How to run the evals, and the pass mark |
| `decisions/` | One record for each main choice (step 6.3 checks them) |
| `access.md` | Who may change prompts, models and permissions |

**Owned at acme-travel.** Every owner in the pack is a role at the customer: the service owner, in acme-travel's IT team, owns the service; the contracts lead owns what a correct reading is. The forward deployed engineer appears nowhere as an owner, because the engineer is the one person certain to leave. An owner the customer has never heard of, such as a supplier's support desk, is caught too.

**The evals are the heart of it.** With `evals/` the customer's team can change a prompt or a model and know within minutes whether they broke something: they run `python -m pytest evals`, which runs step 4.5's gate over the signed specification (the gate's test, `evals/test_gate.py`, lives in the service's repository beside the code; the pack holds the specification and how to run it), and compare with the pass mark. The pass mark written in the README is the signed specification's, read from it, so a README that drifts to 85% while the contract says 90% is caught, wherever in the README a pass mark is given.

**Who may change what.** A prompt change, a model change and a permission change each have exactly one role that may make them: two roles for one change means nobody knows who approves it, and the check names it. Writing it down settles, before it matters, the question "who approved this?". It is also where data protection lives on after the engagement: the decision record of step 6.3 explains why the provider is in the UK or the EU, and `access.md` says that a model from a new provider, or in a new region, also needs the data protection officer's approval, because it moves where contract text goes.

**Where else handover is taught.** [Course 1's capstone](https://github.com/IcodeNet/icode-course-fde-python/blob/main/course/exercises/67/README.md) writes the handover note of one service, and [course 7, Ship it in the customer's environment](https://github.com/IcodeNet/icode-course-fde-ship), hands over a deployed service. This step hands over the engagement: owners, acceptance and the evidence the customer runs on.

**What the code checks, and what it cannot.** `pack_problems` checks that each part is there, the README's sections (each once), every owner it names, the link to the specification, the specification's signature, how to run the evals and their pass mark, and a role at acme-travel for each kind of change. Whether the README explains the service well enough for a stranger is for the service owner to judge, in the shadow week of step 6.3.

## Check questions

```question
id: engineer-owner
prompt: 'The README says "Owner: forward deployed engineer, until further notice". What is wrong?'
options:
  - Nothing, if the engineer stays a few more weeks
  - The engineer is the one person certain to leave, so the service would have no owner the day they do
answer: The engineer is the one person certain to leave, so the service would have no owner the day they do
explanation: >-
  The handover is complete only when everything in it works without the engineer. "Until further notice" is how
  that day never comes.
```

```question
id: pass-mark
prompt: Why does the check compare the pass mark in evals/README.md with the signed specification's?
options:
  - Because a README that drifts from the specification tells the next team to accept builds the contracts lead never agreed to
  - Because numbers in READMEs are always wrong
answer: Because a README that drifts from the specification tells the next team to accept builds the contracts lead never agreed to
explanation: >-
  The specification is the agreement; the README is how people read it. When they differ, the agreement wins, and
  the code says so.
```

```question
id: beside-code
prompt: Why is the pack kept beside the code, not in a shared drive?
options:
  - So that it changes with the code, in the same reviews, and the checks run on every change
  - Because shared drives are not allowed
answer: So that it changes with the code, in the same reviews, and the checks run on every change
explanation: >-
  A runbook in a shared drive is right on the day it is written. Step 6.2 shows how a runbook beside the code is
  kept right after that.
```

```question
id: why-access
prompt: In your own words, why does access.md name who may change prompts, models and permissions?
answer: >-
  Because each of those changes can break the service or move data somewhere new, and after the engineer leaves
  someone at acme-travel has to own each decision. Naming the role settles who decides before anything goes wrong.
explanation: >-
  A prompt change is followed by the evals; a model change may also move data, which the data protection officer's
  decision record covers.
```

## Hands-on

`main.py` holds `PARTS`, `README_SECTIONS`, `ROLES`, `ENGINEER`, `SIGNER`, `CHANGES`, the patterns, `sections` and `role_problem`. `handover/` is acme-travel's pack. Write two functions, and read `test_main.py` first:

- `missing_parts(pack)`: each part the pack lacks, with what it is for.
- `pack_problems(pack)`: the missing parts, then the checks on each part that is there, in the docstring's order and wording.

Press **Run tests**. Then run it, in a second terminal in the `course` folder:

```sh
source .venv/bin/activate
cd .workshop/tracks/python/playgrounds/60   # this step's folder: 60 is step 6.1
python main.py
```

It prints that the pack is complete, owned at acme-travel and linked. Change `handover/access.md` to give the models to the forward deployed engineer, and run it again.

## Recap and next

The handover pack lives beside the code, names owners at acme-travel, and carries the signed specification and how to run it, all checked by code. **Next:** step 6.2 checks that the runbook has an entry for every alert the code can raise.
