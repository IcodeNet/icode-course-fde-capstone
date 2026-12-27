# Interview notes as evidence

## Concept

Module 0 ends with two honest scores for one prototype and a question it cannot answer: which fields matter, and why? [Step 0.2](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/course/exercises/02/README.md) is handed the six fields; [step 0.1](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/course/exercises/01/README.md) puts discovery first among the seven stages; on a real engagement nobody hands them over. They come from discovery, and discovery starts with talking to the people who do the work.

What people say in an interview is not all the same kind of thing. "Yesterday I checked twelve contracts and two had the wrong release period" is an observation of something that happened. "The release dates are where we lose money" is a view, perhaps right, perhaps not. Both are worth writing down. Only the first is evidence that something happens, how often and at what cost. This step treats the week's notes the way a test treats code: they are checked before anything is built on them.

## Theory

**Asking about the last time.** Ask someone how a task works and they recite the process as written, or the way they wish it worked. Ask them to walk you through *the last time* it happened and they describe what they actually did, with the tool, the wait and the workaround. So discovery interviews keep coming back to a specific, recent event. An event from weeks ago is retold from memory, and memory smooths out exactly the detail you need. This course counts an event as recent when it happened in the 30 days before the interview.

**The notes' format.** `interviews.md` holds six invented interviews from acme-travel's first week. Each starts with a header naming the interview, the role and the date. Each note is one line: an id, the kind of note, and the person's words in quotes.

```text
## I2 · contracts lead · 2027-01-12
- N4 (event 2027-01-04) "On the 4th we sold a room at Acme Harbour Hotel after its release date. ..."
- N5 (opinion) "The rate is the easy part. ..."
```

The words stay the speaker's own, not a summary. A later reader, or the speaker, can then check that the brief says what they said. The id lets every later document cite the note it rests on: step 1.4's brief does exactly that.

**Roles, not names.** Notes name roles from the **stakeholder map**, the list of everyone discovery talks to: here the sponsor, the contracts lead, the contracts assistants (the members of the contracts team, who type the contracts), the IT lead and the data protection officer. A role tells a reader what the person's view is worth (the contracts lead knows the checking, the IT lead knows the systems), and a name adds nothing to that except personal data. For the same reason, a quote never keeps an email address or a phone number. People give them in passing, and notes travel further than anyone expects. A person's name inside a quote is for you to catch: no simple pattern finds every name.

**What the notes show.** Counting each role's events and opinions shows who has *seen* the problem and who has a view about it. At acme-travel the sponsor, who asked for "the rates loaded", has given two opinions and no events. That is not a criticism: sponsors see results, not the work. It does mean the request rests on no observation yet. The next interview with the sponsor asks about the last time they saw the problem themselves, and the brief does not treat their opinion as a finding.

**What the code checks, and what it cannot.** `note_problems` checks the form: a role on the map, an id used once, an event that is recent and not dated after the interview, no contact details. Whether a note is honest, or whether the right people were asked, is for the engineer and the reader to judge.

## Check questions

```question
id: event-or-opinion
prompt: 'Which of these is an observed event? (a) "Release dates are where we lose money." (b) "On the 4th we sold a room after its release date."'
options:
  - (a), because it names the cost
  - (b), because it describes something that happened, on a date
  - Both, because both come from the contracts lead
answer: (b), because it describes something that happened, on a date
explanation: >-
  (a) is a view about the work; (b) is an observation of it. Both are worth keeping, and only (b) can be checked:
  which booking, which hotel, what it cost. A brief that rests its real problem on views alone has not found it yet.
```

```question
id: why-last-time
prompt: Why do discovery interviews ask about the last time something happened, rather than how it usually works?
options:
  - Because recent events are more interesting
  - Because "how it usually works" gets the process as written, while a recent real event gets what people actually do, with its tools, waits and workarounds
  - Because older events have been fixed already
answer: Because "how it usually works" gets the process as written, while a recent real event gets what people actually do, with its tools, waits and workarounds
explanation: >-
  The workarounds are often the real problem: the second typing of the release period, the check on the supplier's
  website. Nobody lists them when asked in general, because they are not part of the job as written.
```

```question
id: why-roles
prompt: Why do the notes name roles and never people?
options:
  - Roles are shorter to type
  - The role says what the view is worth and who to go back to, while a name adds only personal data to a document that travels
answer: The role says what the view is worth and who to go back to, while a name adds only personal data to a document that travels
explanation: >-
  Discovery notes end up in briefs, scopes and slide decks, read by people the speaker never met. Keeping to roles
  keeps the evidence and leaves out what nobody needs.
```

```question
id: sponsor-opinions
prompt: In your own words, what should you do when the sponsor's notes are all opinions?
answer: >-
  Keep the opinions, and in the next conversation ask the sponsor about the last time they saw the problem
  themselves. Until then, the brief does not treat their view as a finding; the real problem rests on the events
  that others observed.
explanation: >-
  The sponsor decides and pays, so their view matters. It is still a view. The brief they sign has to show them the
  events, which is how the stated problem and the real one meet.
```

## Hands-on

`main.py` holds the stakeholder map (`STAKEHOLDERS`), `RECENT_DAYS`, the `CONTACT` pattern, the `Note` and `Interview` types, and `read_interviews`, which reads the format above. Write three functions, and read `test_main.py` first:

- `note_problems(interviews)` returns every problem in interview order and then note order, with the wording in the docstring. An id counts as used twice at its second use, wherever that is. The age of an event is the interview's date minus the event's date, in days.
- `evidence_by_role(interviews)` returns each role's count of events and opinions, adding up all its interviews, in the order roles are first interviewed.
- `opinion_only(interviews)` returns the roles that have notes and no events.

Press **Run tests**. Red at the start is normal. Then run it, in a second terminal in the `course` folder:

```sh
source .venv/bin/activate
cd .workshop/tracks/python/playgrounds/10   # this step's folder: 10 is step 1.1
python main.py
```

It finds two problems in the given notes (an event from November, and a phone number in a quote) and shows that the sponsor has given only opinions. Step 1.4's copy of the notes has both problems fixed.

## Recap and next

Notes are evidence only when they are checked: observed events, recent, from roles on the map, with no personal details, and kept apart from opinions. **Next:** step 1.2 turns the events into the workflow as it really happens, with the minutes, the second typing and the steps nobody wrote down.
