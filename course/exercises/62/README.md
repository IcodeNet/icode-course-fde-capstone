# A runbook entry for every alert

## Concept

Step 6.1 checks that the handover pack holds a runbook. A runbook that exists can still fail the night it is needed: the code raises an alert nobody wrote an entry for, or the entry is for an alert renamed months ago, or it says "investigate" with no steps and no owner. Runbooks written by hand drift from the code that raises the alerts. This step reads the alerts from the code itself and checks the runbook against them, both ways, so the drift is caught by a test, not by the person on call.

## Theory

**An alert, and its entry.** An **alert** is a message the service sends to a person when something needs them: a contract the model refused, a load the catalogue refused, a build the gate blocked. Its **runbook entry** says who answers it and what to do, in numbered steps. `service.py` is the part of acme-travel's service that raises alerts: seven of them, each a call `alert("<name>", detail)`.

**Read from the code.** Python's `ast` module reads a source file as a tree of statements without running it. `alerts_in` walks that tree, finds every call to a function named `alert`, and takes its first argument, the name. The name has to be written out as text: `alert(f"gate-{build}", ...)` makes a name nobody can list in advance, so it has no entry anyone can find, and `alerts_in` refuses it with the line it is on.

**Both ways.** Each alert in the code needs an entry, and each entry needs an alert in the code. The first finds the new alert that pages someone with no instructions. The second finds the stale entry, which is worse than none, because the person on call follows steps for a problem that no longer exists. An alert with two entries is refused too: the person on call could not tell which one to follow, and step 6.3 reads the runbook the same way.

**Steps and an owner.** Each entry has numbered steps and an owner, a role at acme-travel. Owners differ by alert: the IT lead answers `model-unreachable`, because it is acme-travel's network first; the contracts lead answers `load-refused` and `review-queue-old`, because the fix is in the contracts team's work; the service owner answers the rest. Step 6.3's shadow week checks that each owner has answered one.

**Monitoring in production** adds dashboards, traces and alert thresholds: [course 5, Eval gates and production monitoring](https://github.com/IcodeNet/icode-course-fde-evals), and the observability lesson of [LangChain and LangGraph](https://github.com/IcodeNet/langchain-langgraph-course), teach them, and [Langfuse 101](https://github.com/IcodeNet/langfuse-101) shows a tracing tool. Whatever raises the alert, the entry still has to exist.

**What the code checks, and what it cannot.** The tests check that the code's alerts and the runbook's entries match, and that every entry has steps and an owner at acme-travel. Whether the steps are the right ones is learned by answering alerts: that is the shadow week of step 6.3.

## Check questions

```question
id: stale
prompt: The code no longer raises gate-blocked, but the runbook still has its entry. Why is that a problem?
options:
  - "It is not: an extra entry does no harm"
  - A stale entry sends the person on call down steps for a problem that no longer exists, and hides what really changed
answer: A stale entry sends the person on call down steps for a problem that no longer exists, and hides what really changed
explanation: >-
  Checking both ways keeps the runbook and the code in step. The stale entry is removed, or the alert comes back.
```

```question
id: fstring
prompt: 'Why does alerts_in refuse alert(f"gate-{build}", ...)?'
options:
  - Because f-strings are slow
  - Because the name depends on the run, so nobody can list it in advance or write the entry it needs
answer: Because the name depends on the run, so nobody can list it in advance or write the entry it needs
explanation: >-
  Put the varying part in the detail, alert("gate-blocked", build), and the name stays one the runbook can hold.
```

```question
id: from-code
prompt: Why read the alerts from the code instead of keeping a list of them by hand?
options:
  - Because a list kept by hand drifts from the code the same way the runbook does
  - Because reading code is faster than reading a list
answer: Because a list kept by hand drifts from the code the same way the runbook does
explanation: >-
  The code is what actually pages people. Reading it is the one list that cannot be out of date.
```

```question
id: owners
prompt: In your own words, why are the alerts' owners different roles rather than one on-call engineer?
answer: >-
  Because the fix for each alert is in different hands: the network is the IT lead's, a refused load or an old
  review queue is the contracts team's work, and the service itself is the service owner's. The owner is whoever
  can act on it.
explanation: >-
  An owner who can only forward the alert to someone else adds a delay and no fix.
```

## Hands-on

`main.py` holds `ROLES`, `ENGINEER`, the patterns and the `Entry` model. `service.py` raises the alerts; `runbook.md` is acme-travel's runbook. Write three functions, and read `test_main.py` first:

- `alerts_in(source)`: every alert's name, in order, each once, or a `ValueError` for a name not written out.
- `runbook_entries(text)`: each entry's owner and steps.
- `runbook_problems(alerts, entries)`: every gap, in the docstring's order and wording.

Press **Run tests**. Then run it, in a second terminal in the `course` folder:

```sh
source .venv/bin/activate
cd .workshop/tracks/python/playgrounds/62   # this step's folder: 62 is step 6.2
python main.py
```

It prints the seven alerts and that every one has an entry. Add an `alert("cost-high", ...)` call to `service.py` and run it again.

## Recap and next

The runbook is checked against the code that raises the alerts, both ways, with steps and an owner at acme-travel for each. **Next:** step 6.3 checks the decision records and the shadow week, and the service owner accepts the handover.
