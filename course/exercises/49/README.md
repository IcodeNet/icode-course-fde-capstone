# Recap: what we learned

Module 4 is the thin build: the first version of the [supplier contract and rate extractor](https://github.com/IcodeNet/icode-travel-supplier-extractor), built from the earlier courses' parts and judged by the specification the contracts lead signed. This recap goes back over each step: the problem, our approach, and what changes on a real engagement.

There is no hands-on in this step. `notes.md` is yours to fill in.

## What each step solved

### 4.1 · The extractor's contract

- **The problem.** A model's reply is data from outside the program: money as floats, dates that read two ways, values out of range.
- **Our approach.** One shape, read strictly: money from text into `Decimal`, ISO dates only, whole numbers in range, the rate basis and occupancy kept; every value that does not fit left empty and flagged.
- **On a real engagement?** Yes, often with Pydantic's structured output as well, as course 2 Module 2 teaches. The strict reading stays, because every provider and model keeps to a schema in its own way.

### 4.2 · Extraction on recorded replies

- **The problem.** Replies refuse, stop at the limit, wrap the JSON in words, or never arrive.
- **Our approach.** One call per contract; the stop reason first; one repair at most; a person, with a reason, for everything else; recorded replies through MockTransport, so the tests are free and the same every time.
- **On a real engagement?** Yes, with the retries, deadline, cost limits and provider switch of course 2 Modules 5 to 7 added around the call, and real replies recorded for the regression set.

### 4.3 · Rules in code, and a person for the rest

- **The problem.** Some mistakes are invisible to any reading: a swapped season, a rate per person with no occupancy, the wrong currency.
- **Our approach.** Rules in code, the unit rate worked out by code, and a review queue in which every row waits for a person, the riskiest first.
- **On a real engagement?** Yes. The rules grow with every mistake the team catches, and the queue becomes the contracts team's daily screen.

### 4.4 · Into the catalogue

- **The problem.** An approved row can still be loaded twice, slip in unapproved, or change a price nobody saw.
- **Our approach.** All or none, refused for any row that is not ready; idempotent, so a second load changes nothing; and a diff the contracts lead reads first.
- **On a real engagement?** Yes, against the customer's real catalogue, often through its own import rather than straight into a database, with an audit trail of who changed what.

### 4.5 · The gate on every change

- **The problem.** Every part has tests; nothing yet says whether the whole build is good enough.
- **Our approach.** The build runs over the signed specification's golden set, step 3.3's gate judges it, and only the contracts lead accepts a build that passed, on its gate report.
- **On a real engagement?** Yes, in CI on every change, as course 5 Module 3 teaches, on the full golden set rather than a ten-case extract.

## Check questions

```question
id: recap-layers
prompt: A model reads a release period of 14 days where the contract says 21. Which part of the thin build catches it?
options:
  - Step 4.1's strict reading, because 14 is a valid number
  - None of the rules, because 14 is possible; the golden set catches it before release, and the person approving the row catches it in daily work
answer: None of the rules, because 14 is possible; the golden set catches it before release, and the person approving the row catches it in daily work
explanation: >-
  Readings catch the unreadable, rules catch the impossible, and evals and people catch the possible and wrong. The
  thin build needs all of them.
```

```question
id: recap-flags
prompt: Why can the build not pass the gate by flagging every field it is unsure of?
options:
  - Because flagging is not allowed
  - Because the gate counts a flagged field as not yet right, so a build that flags too much fails the pass mark
answer: Because the gate counts a flagged field as not yet right, so a build that flags too much fails the pass mark
explanation: >-
  Step 0.2's rule, all the way through: a flag is safe and still costs a person's time. The pass mark measures time
  saved, not only mistakes avoided.
```

```question
id: recap-portfolio
prompt: In your own words, what does the thin build give the portfolio project, and what is still to come?
answer: >-
  A first version of the extractor that reads contracts through a model on recorded replies, applies the travel rules
  in code, queues every row for a person, loads approved rows safely and passes the signed gate. Still to come: the
  executive demo and the adoption number, the handover, and the pattern that makes the next engagement cheaper.
explanation: >-
  When iCode builds the portfolio repository, it starts from this reviewed solution, as the track plan says.
```

## Further reading

- [Calling frontier models in production](https://github.com/IcodeNet/icode-course-fde-models/blob/main/course/exercises/14/README.md), step 1.3: recording real replies, free with Ollama
- [Calling frontier models in production](https://github.com/IcodeNet/icode-course-fde-models/blob/main/course/exercises/24/README.md), step 2.3: why a reply ended, read before its text
- [Production Python for AI engineers](https://github.com/IcodeNet/icode-course-fde-python/blob/main/course/exercises/63/README.md), step 6.4: operations that are safe to repeat
- [Eval gates and production monitoring](https://github.com/IcodeNet/icode-course-fde-evals/blob/main/course/exercises/30/README.md), Module 3: the gate in CI with pytest
- [Python: sqlite3](https://docs.python.org/3/library/sqlite3.html), the catalogue's database

**Next:** [Module 5](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/docs/course-plan.md#module-5--the-executive-demo-and-the-adoption-number), the executive demo and the adoption number, coming soon.
