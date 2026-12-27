# Recap: what we learned

Module 5 turns a build that passes into a decision: an executive demo built from the evidence, the adoption funnel from the usage log, and the one page the sponsor forwards. This recap goes back over each step: the problem, our approach, and what changes on a real engagement.

There is no hands-on in this step. `notes.md` is yours to fill in.

## What each step solved

### 5.1 · The demo script

- **The problem.** A feature tour impresses and decides nothing.
- **Our approach.** Outcome and today's gate score first, a live case from this week chosen by the customer, one failure on purpose with what the build does, the adoption measure, and one question for the sponsor, inside twenty minutes, checked like code.
- **On a real engagement?** Yes, and rehearsed with the contracts lead first, who knows which contract shows the failure best.

### 5.2 · The adoption funnel from the usage log

- **The problem.** A gate score says the build works; it does not say anyone uses it.
- **Our approach.** Intended, tried, came back, relied on it, from the log the build already writes; the biggest drop named; hours saved against step 1.2's baseline, rejected rows counted as a cost.
- **On a real engagement?** Yes, weekly, from day one of the pilot, with the funnel on a dashboard the customer can read; production monitoring adds alerts and traces, as course 5 teaches.

### 5.3 · The one-page executive summary

- **The problem.** The decision travels on one page, and hand-written pages drift from their numbers.
- **Our approach.** The page generated from the evidence, then checked: one page, every number from the evidence with its source, the score as the gate gives it, the failure kept, one decision.
- **On a real engagement?** Yes. The page is often a slide too; the check runs on its text either way.

## Check questions

```question
id: recap-order
prompt: Why does Module 5 come after the gate of Module 4, and not before?
options:
  - Because demos are always last
  - Because the demo opens with the gate's score and the summary cites the gate report, so the evidence must exist before the demo can rest on it
answer: Because the demo opens with the gate's score and the summary cites the gate report, so the evidence must exist before the demo can rest on it
explanation: >-
  Module 5 builds no new system. It turns Module 4's evidence, and the pilot's log, into a decision.
```

```question
id: recap-honest
prompt: The funnel shows that 3 of 5 people who tried the extractor did not come back. Where does that go?
options:
  - "Nowhere: it would weaken the demo"
  - Into the demo's adoption section and the summary, with what the engagement does about it
answer: Into the demo's adoption section and the summary, with what the engagement does about it
explanation: >-
  The sponsor decides on the real numbers. A drop named with a plan is a reason to trust the team; a drop found later
  is a reason not to.
```

```question
id: recap-portfolio
prompt: In your own words, what does Module 5 add to the portfolio project?
answer: >-
  Evidence that the build is used and valued, in the customer's terms: a demo script, the adoption funnel and hours
  saved from the usage log, and a one-page summary where every number has a source. A hiring manager sees success
  measured the way the customer measures it.
explanation: >-
  The [supplier contract and rate extractor](https://github.com/IcodeNet/icode-travel-supplier-extractor) shows the code; this module shows that the code changed how a team
  works.
```

## Further reading

- [Eval gates and production monitoring](https://github.com/IcodeNet/icode-course-fde-evals), course 5 of the track: watching a system after release
- [Langfuse 101](https://github.com/IcodeNet/langfuse-101): tracing and usage data from a real tool
- [LangChain and LangGraph](https://github.com/IcodeNet/langchain-langgraph-course): its lesson on observability

**Next:** [Module 6](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/docs/course-plan.md#module-6--handover), handover, coming soon.
