# Needs that keep coming back

## Concept

Steps 7.1 and 7.2 make the next engagement cheaper for the next team. They do not tell anyone what to build once, for everyone. One engagement cannot say which customer needs are common; three can. The practice has run three engagements: acme-travel's, and two invented others, acme-excursions and acme-ferries. Each discovery left notes. This step counts the needs across them and writes one page for the product team: the needs that recur, with the notes behind each.

## Theory

**Tagged notes.** Each note is Module 1's kind: an **event** (something that happened, at a time) or an **opinion** (what someone believes), with a quote and the needs it shows, such as "release period" or "per-person rate".

**Events only.** [Step 1.1](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/course/exercises/10/README.md) kept events apart from opinions, because the evidence is what happened. The same rule holds across engagements: "per-person fares must be confusing" is a worry, not a need; a child price typed as an adult price for a whole season is a need. The report says how many opinions it left out.

**Once per engagement.** A need counts once for each engagement that shows it, however often one customer mentions it. acme-travel shows the release period twice (N4 and N12) and counts once; what matters to the product team is how many customers have the need. The first event of each engagement is its evidence. Needs are counted in one form, lower case and single spaced, so "Release  Period" and "release period" are the same need.

**Recurring.** A need shown by two engagements or more recurs. The release period recurs in all three; three needs recur in two; three are seen in one. The first is the product team's strongest case: a reusable component for release periods would have helped every engagement so far.

**One page.** The report lists the recurring needs with their count and evidence, the rest under "Not recurring yet", and how it was counted. Like step 5.3's summary, every claim cites where it comes from.

**What the code checks, and what it cannot.** The counting rules and the report's exact form. Whether two needs tagged differently are really the same need, or the tags are right at all, is for the people who wrote the notes; the tests can only count what is tagged.

## Check questions

```question
id: opinions
prompt: acme-ferries' notes hold one opinion about per-person rates and no event. Does acme-ferries count towards that need?
options:
  - Yes, it mentions per-person rates
  - No, because only events count; an opinion says what someone believes, not what happened
answer: No, because only events count; an opinion says what someone believes, not what happened
explanation: >-
  Step 1.1's rule, at the scale of a practice. If the product team builds for opinions, it builds for worries.
```

```question
id: once
prompt: Why does acme-travel count once for the release period, though two of its notes show it?
options:
  - Because the second note is wrong
  - Because the question for the product team is how many customers have the need, not how often one of them says so
answer: Because the question for the product team is how many customers have the need, not how often one of them says so
explanation: >-
  Counting notes would let one talkative customer outweigh two quiet ones.
```

```question
id: who-reads
prompt: Who is the report for?
options:
  - The next customer's sponsor
  - The product team, who decide what to build once for every customer
answer: The product team, who decide what to build once for every customer
explanation: >-
  The pattern is for the next team at a customer; this report is for the people who make the product, so that the
  next team has less to build at all.
```

```question
id: why-three
prompt: In your own words, why does this step need three engagements and not one?
answer: >-
  One engagement shows what one customer needs, which may be peculiar to them. A need that turns up at several
  customers, independently, is likely to turn up at the next one too, so it is worth building once.
explanation: >-
  Three is still a small number; the report says how it counts, so the product team can weigh it.
```

## Hands-on

`main.py` holds `AT_LEAST`, the models, `load_engagements` and `normal`. `engagements.json` holds the three engagements' notes. Write three functions, and read `test_main.py` first:

- `need_counts(engagements)`: each need with one piece of evidence per engagement, most engagements first.
- `recurring(counts, at_least)`: the needs that recur.
- `report(engagements, at_least)`: the one page, exactly as the docstring gives it.

Press **Run tests**. Then run it, in a second terminal in the `course` folder:

```sh
source .venv/bin/activate
cd .workshop/tracks/python/playgrounds/74   # this step's folder: 74 is step 7.3
python main.py
```

It prints the report: the release period in 3 of 3 engagements, three needs in 2, and three not recurring yet.

## Recap and next

Needs are counted across engagements as Module 1 counted evidence: events only, once per customer, every count with its notes. **Next:** the Module 7 recap, then [Module 8](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/docs/course-plan.md#module-8--capstone-advanced-a-second-engagement), the capstone, coming soon.
