# The adoption funnel from the usage log

## Concept

[Step 5.1](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/course/exercises/50/README.md)'s demo promises an adoption measure, and the gate cannot give it: a build can pass every case and sit unused. After three weeks of a pilot with the contracts team, the sponsor's real question is whether the people it was built for use it, come back to it, and trust it. The answer is already written down, one event at a time, in the usage log the build keeps. This step reads it.

## Theory

**The usage log.** Each **event** is one recorded use: who (a user id, with a role, never a name; acme-u-90 is the sponsor, who is not an intended user), in which week of the pilot, and what happened. "opened" is the review screen opened; the three row events are a person's decision on one proposed catalogue row: accepted unchanged, edited before accepting, or rejected and typed by hand instead, each with its minutes: all the team's time on that contract, from opening its email to its row in the catalogue, a chase with the supplier and the contracts lead's check included, as the baseline counts them. A rejected row's minutes are only the time spent on it in the tool before rejecting it: the hand typing that follows is the baseline's own work, so it is neither saved nor counted twice. Recording this from the first day matters, because adoption cannot be measured backwards.

**The funnel.** Each stage keeps some of the people of the stage before it, and the biggest drop says what to fix:

| Stage | Who counts | At acme-travel, week 3 |
|---|---|---|
| intended | The people it is built for, agreed with the customer | 6: five contracts assistants and the contracts lead |
| tried | Those with any event | 5 |
| came back | Those who tried it, with events in at least two different weeks | 2 |
| relied on it | Those who came back, and accepted a row unchanged this week | 2 |

Only intended users count: the sponsor looking at the screen is not adoption. **Relied on it** is the strongest sign a log can give: the person accepted what the build proposed without retyping it. It needs coming back too, because one good afternoon is not reliance.

**The biggest drop.** The neighbouring stages that lose the most people, counted in people. At acme-travel it is tried to came back: 3 of 5 people lost. Most of the team tried it in week 1 and did not return. That points at the first week, at training or at the rows that were rejected then, not at the model. On a tie the earlier drop is named, because it is the one people meet first.

**Hours saved, against the baseline.** [Step 1.2](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/course/exercises/12/README.md) measured the work by hand: 23.3 minutes a contract (written 23.30 here), 30 contracts a week, 11.7 hours. Because a row's minutes count the same work as the baseline, a row accepted or edited in the tool saves 23.30 minutes less its minutes. A row edited after waiting for the supplier, such as acme-ct-117's missing release period, takes longer and saves less. A rejected row costs its minutes, because the contract is then typed by hand as before. The minutes add up exactly, as `Decimal`, and the hours are rounded half up once, at the end: 3.05 hours becomes 3.1, not 3.0, and rounding each row first would drift. Week 3 saves 4.1 of the 11.7 hours: real, and less than half, which is the honest number to put in front of the sponsor.

**Monitoring in production** (dashboards, alerts, traces over live traffic) is [course 5, Eval gates and production monitoring](https://github.com/IcodeNet/icode-course-fde-evals)'s, and [Langfuse 101](https://github.com/IcodeNet/langfuse-101) shows a tracing tool; this step reads the log the build writes, with no extra service.

**What the code checks, and what it cannot.** The tests check the counting rules, the drop and the arithmetic. Whether the six intended users are the right six, or whether "accepted unchanged" means the row was right, is not in the log: the golden set and the contracts lead's spot checks answer that.

## Check questions

```question
id: sponsor-counts
prompt: The sponsor opens the screen in weeks 1 and 3. How does that change the funnel?
options:
  - Tried and came back go up by one
  - Not at all, because only the intended users count
answer: Not at all, because only the intended users count
explanation: >-
  The funnel measures whether the contracts team uses the tool. Interest from management is welcome and is not
  adoption.
```

```question
id: relied
prompt: An assistant uses the tool for the first time in week 3 and accepts four rows unchanged. Do they count as relied on it?
options:
  - Yes, they accepted rows unchanged this week
  - Not yet, because relying needs coming back too, in a second week
answer: Not yet, because relying needs coming back too, in a second week
explanation: >-
  Each stage of the funnel is inside the one before it. One week is a try; two weeks and rows accepted unchanged are
  reliance.
```

```question
id: rejected-cost
prompt: Why does a rejected row count as time lost, not as zero?
options:
  - Because the person spent minutes on it in the tool and then typed the contract by hand anyway
  - Because rejected rows are mistakes by the person
answer: Because the person spent minutes on it in the tool and then typed the contract by hand anyway
explanation: >-
  Counting it as zero would make a build that proposes bad rows look free. It is not: each one costs the time spent
  reading it.
```

```question
id: drop
prompt: In your own words, what does the drop from tried to came back tell the engagement to do next?
answer: >-
  Most people tried it once and did not return, so the problem is in the first week: training, a confusing screen,
  or rows rejected then. Find out from the three who left, before improving the model.
explanation: >-
  The funnel says where people leave, not why. The why is a conversation, as in [Module 1](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/course/exercises/10/README.md)'s interviews.
```

## Hands-on

`main.py` holds `BASELINE_MINUTES`, `CONTRACTS_PER_WEEK`, `STAGES`, `KINDS`, the models and `load_log`. `usage-log.json` holds the pilot's three weeks. Write three functions, and read `test_main.py` first:

- `funnel(log, this_week)`: the count at each stage, in order.
- `biggest_drop(counts)`: the drop in words, or "no one is lost".
- `hours_saved(log, this_week)`: the hours saved that week, to one decimal place.

Press **Run tests**. Then run it, in a second terminal in the `course` folder:

```sh
source .venv/bin/activate
cd .workshop/tracks/python/playgrounds/52   # this step's folder: 52 is step 5.2
python main.py
```

It prints the funnel at week 3, the biggest drop, and 4.1 of 11.7 hours a week saved.

## Recap and next

The usage log gives the adoption funnel, the drop worth fixing first, and the hours saved against the baseline, with no survey and no extra service. **Next:** [step 5.3](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/course/exercises/54/README.md) puts the gate score, the failure and the funnel on one page for the sponsor.
