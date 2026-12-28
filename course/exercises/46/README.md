# Into the catalogue

## Concept

Step 4.3 leaves a review queue, and the contracts team approves rows from it. An approved row is still only a proposal until it reaches the catalogue that the itinerary builder prices holidays from. That last step has its own ways to go wrong: a row loaded twice, a row nobody approved slipping in with the others, a price changed without anyone seeing the old one. This step loads approved rows safely, and shows the change before it happens.

## Theory

**The catalogue.** It is a table, one row per contract, with money stored as text so that nothing is rounded, as [course 1's capstone](https://github.com/IcodeNet/icode-course-fde-python/blob/main/course/exercises/60/README.md) stores its records in SQLite. Here it is a SQLite database in memory, so the tests write no files.

**Ready to load.** A row is loaded only if it is approved by a role allowed to approve catalogue rows (a contracts assistant or the contracts lead), has every field filled (blank text counts as empty; 0, such as a release period of 0 days, is a value), and appears once. A row with an empty field is not ready: the person reviewing it fills the value in first. acme-ct-03's contract states no release period, so the contracts assistant confirms it with the supplier, as the team does today, and records it (14 days) before approving the row. The review queue's flags end here, one way or the other. The catalogue's schema refuses an empty value as well (`NOT NULL`), as a last line of defence, but the code checks first, so the error names every problem in words the team can act on.

**All or none.** If any row is not ready, nothing is loaded, and the error lists every reason. A half-loaded catalogue is worse than an unloaded one: nobody knows which half.

**Safe to repeat.** Loading the same rows twice changes nothing the second time: each row replaces the row with its case id, and a row the same as the stored one counts as unchanged. That is **idempotency** (an operation that has the same effect however many times it runs), which [course 1, step 6.4](https://github.com/IcodeNet/icode-course-fde-python/blob/main/course/exercises/63/README.md) builds for an API. A load that is safe to repeat can be retried after a failure without anyone checking what got through.

**The diff first.** Before loading, `diff` lists what would change: new rows, and each field whose stored value differs, old value then new. At acme-travel it shows acme-ct-02's rate going from 84.00 to 168.00: a per-person rate the team typed in by hand as a room rate, put right at last. The contracts lead reads the diff before the load, because a change in the catalogue changes prices customers see. The diff shows a new approver too, after any changed fields: for acme-ct-02, the stored row names a contracts assistant as its approver, and the proposed row names the contracts lead. Who approved a row is part of the record, so a load that changes only the approver still counts as a change, and the diff names it: a load never writes a change that nobody saw. The given `approvers` reads who approved each stored row.

## Check questions

```question
id: all-or-none
prompt: Of four approved rows, one has no release period. What does load do?
options:
  - Loads the three good rows and reports the fourth
  - Loads nothing, and raises an error naming the empty release period
answer: Loads nothing, and raises an error naming the empty release period
explanation: >-
  A partial load leaves the catalogue in a state nobody chose. The team fills in the release period and loads all four
  at once.
```

```question
id: twice
prompt: The load is run twice by mistake. What changes the second time?
options:
  - Every row is added again
  - "Nothing: each row replaces itself, and the counts are none added, none changed, all unchanged"
answer: "Nothing: each row replaces itself, and the counts are none added, none changed, all unchanged"
explanation: >-
  This is what makes it safe to retry after a failure halfway: running it again finishes the job and changes nothing
  that was already right.
```

```question
id: who-approves
prompt: The sponsor approves a row. Can it be loaded?
options:
  - Yes, because the sponsor is senior
  - No, because only the contracts team (a contracts assistant or the contracts lead) may approve catalogue rows
answer: No, because only the contracts team (a contracts assistant or the contracts lead) may approve catalogue rows
explanation: >-
  The people who read contracts every day are the ones who can tell a right row from a wrong one. Seniority is not
  the same as knowing the contract.
```

```question
id: why-diff
prompt: In your own words, why does the contracts lead see a diff before the load?
answer: >-
  Because a change in the catalogue changes the prices customers are quoted. The diff shows each change, old value and
  new, so a surprising one, such as a rate doubling, is questioned before it is live rather than after a customer has
  paid it.
explanation: >-
  Here the doubling is right: it corrects a half-price room typed in by hand. The diff is how the lead knows that.
```

## Hands-on

`main.py` holds `FIELDS`, `APPROVERS`, the models, the catalogue's `SCHEMA` and `COLUMNS`, `open_catalogue`, `values`, `stored`, `approvers`, `show` and `read_items`. `catalogue.json` holds the rows the team typed in by hand before the extractor, and `approved.json` the rows the team approved this week. Write three functions, and read `test_main.py` first:

- `not_ready(items)`: why each item cannot be loaded, in the docstring's order and wording.
- `diff(db, items)`: what loading would change, without changing anything.
- `load(db, items)`: all or none, in one transaction, returning (added, changed, unchanged).

Press **Run tests**. Then run it, in a second terminal in the `course` folder:

```sh
source .venv/bin/activate
cd .workshop/tracks/python/playgrounds/46   # this step's folder: 46 is step 4.4
python main.py
```

It prints the diff (two rates changed, acme-ct-02's new approver, one new row), then the first load's counts, (1, 2, 1), and the second's, (0, 0, 4).

## Recap and next

Approved rows reach the catalogue all or none, safe to repeat, and only after the team has seen what changes. **Next:** step 4.5 runs the whole build over the golden set and writes the gate report the contracts lead accepts it on.
