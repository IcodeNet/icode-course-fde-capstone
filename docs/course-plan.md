# Course plan: The field engagement (capstone)

Course 8, the last, of the forward deployed AI engineer track, in [Icode Workshop](https://github.com/IcodeNet/Icode-workshop). It follows the shape of the worked examples in [AGENTS.md](../AGENTS.md#plan-a-course-from-these-examples) and the plans of [course 1](https://github.com/IcodeNet/icode-course-fde-python/blob/main/docs/course-plan.md) and [course 2](https://github.com/IcodeNet/icode-course-fde-models/blob/main/docs/course-plan.md). Modules 0 to 7 are written; Module 8 follows this plan, one reviewed pull request per module.

Every example follows acme-travel, an invented tour operator that sells holidays on Rhodes, and its invented suppliers (Acme Harbour Hotel, Acme Olive Grove Suites and others). Every person, contract, price, note and message is made up. The roles at acme-travel are the sponsor (the head of operations, who pays and decides), the contracts lead (who leads the contracts team, the system's users), the contracts team, the IT lead, and the service owner (in the IT team, who runs the system after handover) and the data protection officer. The practice lead works at the engineer's own firm.

## Problem

A forward deployed engineer is handed a request, and the request is rarely the real problem. Built straight from the request, a system can do exactly what was asked and still fail the people who have to use it: acme-travel's sponsor asks for "the rates loaded from our supplier contracts", and a two-day prototype scores 100% on that and one contract in six on what the contracts team needs (step 0.2). Nobody wrote down which number counts, the scope was never agreed by the person who pays, the demo shows features instead of an outcome, nobody measures whether the team uses it, and the lesson leaves with the engineer. Courses 1 to 7 teach the engineering; none of them teaches this.

## Goal

Run a whole forward deployed engagement for a customer, with every document checked by tests: a discovery brief that separates the stated problem from the real one, a scope of work, success criteria written as evals the customer signs, a thin build of the supplier contract and rate extractor made from the earlier courses' parts and gated by the signed evals, an executive demo with an adoption number, a handover pack the customer's team runs without you, and a reusable pattern. The capstone module runs the engagement again for a second customer with that pattern.

## Main terms

| Term | The question it answers |
|---|---|
| Engagement, sponsor and stakeholders | Whose work is it, who pays and decides, and who else does it affect? |
| Discovery | How do we find the real problem before building anything: real recent events, the workflow, the data on a bad day, the people? |
| Stated problem and real problem | What were we asked for, and what is actually costing the customer time or money? |
| Scope of work | What is built and what is not, what is assumed, what could go wrong, and how is the result accepted? |
| Success criteria, eval, golden set, pass mark, critical case | How will everyone know it works, scored by a computer, with the cases that must always pass? |
| Thin build | What is the narrowest version that works from start to end on the customer's kind of data? |
| Executive demo | How do the people who decide see the agreed outcome, live, with one failure shown on purpose? |
| Adoption and the adoption funnel | Do the people it is for use it, come back and rely on it, measured from the system's own log? |
| Handover, runbook, decision record | Can the customer's team run, change and fix it without us? |
| Reusable pattern | Can the next team, at the next customer, start from what we learned? |
| Sign-off | Who has agreed each document, and does their role own it? |

How they differ: the stated problem is what we are asked to build, the real problem what we find we should build; the scope says what is built, the success criteria how everyone will know it works, and the evals are those criteria in a form a computer checks; going live says when people could use it, adoption whether they do; the handover is for this customer's team, the pattern for the next team; a document is written when it exists and signed off when the role that owns it agrees it.

## Before

Courses 1 to 7 of the track are prerequisites, and this course teaches none of them again:

- [Production Python for AI engineers](https://github.com/IcodeNet/icode-course-fde-python) (written): uv, typed Pydantic v2 (Module 2), tests with fakes (Module 3), calls to other systems with timeouts and retries (Module 4), a FastAPI service (Module 5), a SQLite store and a written handover (Module 6).
- [Calling frontier models in production](https://github.com/IcodeNet/icode-course-fde-models) (written): `Decimal` money (step 6.2), structured output with both SDKs and one repair at most (Module 2), recorded replies (step 1.3), tools in a bounded loop (Module 3), failures inside one deadline (Module 5), cost limits (Module 6) and a provider-neutral interface with a free local model (Module 7).
- Courses 3 to 7, [MCP servers and agent skills for customer systems](https://github.com/IcodeNet/icode-course-fde-agents), [Retrieval in the enterprise](https://github.com/IcodeNet/icode-course-fde-retrieval), [Eval gates and production monitoring](https://github.com/IcodeNet/icode-course-fde-evals), [Data pipelines for AI](https://github.com/IcodeNet/icode-course-fde-data) and [Ship it in the customer's environment](https://github.com/IcodeNet/icode-course-fde-ship): MCP servers and agent skills with human approval; enterprise retrieval; eval gates in CI and production monitoring; data pipelines; shipping, securing and handing over in the customer's environment. This plan names the part of each course a module uses, not its lesson titles, which do not exist yet. Where one of those courses is not live when a module of this course is written, the module states the one fact it needs in a sentence and links the course once it exists; it does not teach the course's subject.
- [AI Agents and Evals](https://github.com/IcodeNet/icode-course-agents-evals): golden sets and metrics, the ideas behind Module 3.

## How it runs: £0, offline by default

- No step needs an account, an API key or a paid service, and CI never calls a provider.
- Modules 0 to 3 and 5 to 7 need no model at all: they read and check documents, logs and data.
- Module 4 calls a model to extract contract terms. Its tests play the model with recorded replies through `httpx2.MockTransport`, exactly as course 2 does. Ollama (`npm run local-model`) is the free way to try a real model; a paid key is optional, read from the environment, in a step marked **paid-optional** whose tests pass without it.
- Every customer is `acme-…`, every supplier `Acme …`, and interview notes name roles, never people. `tests/test_steps.py` checks the names in every given data file and that each says it is invented.

## Lessons

Folder IDs follow the template's rule: Module M owns `M0`–`M9`, its recap is `M9`, and gaps are left for later steps. Learner numbers are given first.

### Module 0 · Start here (written)

| Step | Folder | Title | The learner builds |
|---|---|---|---|
| 0.1 | `01` | Start here: the goal, the terms and the path | **The goal.**, **The main terms.** and **Where this course fits.**; the seven stages, each with one artefact and the role that signs it off; `done_stages`, `next_action` and `out_of_order` over acme-travel's engagement record |
| 0.2 | `02` | Two scores for one prototype | `asked_score` (100%: every contract has a rate), `needed_score` (17%: one contract in six right on all six fields) and `findings` in plain words, on six invented contracts with five traps: a rate per person, a missing release period filled with a default, a date written day first, a missing currency filled with a default, cancellation terms ignored |
| 0.3 | `09` | Recap: what we learned | |

Planted bugs: 7 for step 0.1 (any role's sign-off counts, counting past a gap, an existing artefact counts as done, the wrong signer not named, other roles not sorted, the open stage warned about, one warning per artefact) and 10 for step 0.2 (a wrong rate fails the request, an output for another contract counts, a guess passes, an unflagged gap passes, a flagged empty stated field passes, a flagged right value passes, money compared as text, a missing output skipped, findings sorted by id, the needed score counting any output).

### Module 1 · Discovery: the stated problem and the real one (written)

Module 0 leaves open where the six fields and the real problem come from. Module 1 finds them hands-on, with the ideas of edition 2 of the Forward Deployed newsletter (stated and real problem, the last real event, the brief's six fields) in its own words.

| Step | Folder | Title | The learner builds |
|---|---|---|---|
| 1.1 | `10` | Interview notes as evidence | `note_problems` over six invented interviews in `interviews.md` (one line per note: an id, a dated event or an opinion, the speaker's words): roles on the stakeholder map, ids used once, events within 30 days before the interview and not after it, no email addresses or phone numbers; `evidence_by_role` and `opinion_only`, which show the sponsor's request rests on opinion |
| 1.2 | `12` | The workflow as it really happens | From eight observed steps in `workflow.json`, each citing its notes: `minutes_per_contract` (23.3), `hours_per_week` (11.7 at 30 contracts a week, `Decimal`, halves rounded up), `typed_by_hand` (the release period typed twice) and `against_process` (four workarounds missing from the process document, one documented check nobody does) |
| 1.3 | `14` | The data on a bad day | `traps_in`, `trap_counts` and `report` over a sample of 40 invented contracts: six traps found with simple patterns (no currency, per person, numeric dates, no release period, no cancellation terms, cancellation in a sentence), reported in whole percentages; only 38% have no trap. Data handling at scale is [course 6](https://github.com/IcodeNet/icode-course-fde-data)'s |
| 1.4 | `16` | The discovery brief | `cited_ids` and `brief_problems`, and the learner's own `discovery-brief.md`: six sections, every line citing a note id, `workflow` or `sample`; a real problem that cites an observed event and differs from the request; one owner from the stakeholder map. The lesson says which judgement is for the reader |
| 1.5 | `19` | Recap: what we learned | |

Planted bugs: 6 for step 1.1 (an event exactly thirty days old counts as old; an event after the interview is not flagged; ids are checked within one interview only; only email addresses count as contact details; a role's interviews are not added together; a role with no notes counts as opinion only); 5 for step 1.2 (the share is ignored; hours are rounded down; hours are rounded with round(), which rounds a half to even; fields are in the order first typed; documented steps nobody does are missed); 4 for step 1.3 (a currency code inside a word counts; missing cancellation terms are also prose; ties are sorted by name; the clean count is worked out from the trap counts); 12 for step 1.4 (a citation repeated in a line is kept twice; a real problem resting on opinions passes; a repeat of the request is compared as written; the owner is matched in any case; one observed event anywhere covers every real problem line; the workflow need not cite the workflow map; the data need not cite the sample; a citation that is not evidence passes; a line of one or two words passes; any role on the map may own the brief; a real problem citing only the stated problem's notes passes; lines are numbered from zero).

### Module 2 · Scope of work (written)

Module 1 ends with a brief the sponsor signs. Module 2 turns it into an agreement on what is built.

| Step | Folder | Title | The learner builds |
|---|---|---|---|
| 2.1 | `20` | In scope, out of scope, assumptions | `confirmer` and `scope_problems`, and the learner's own `scope-of-work.md`: a goal and three lists with ids (`S1`, `O1`, `A1`); at least six words to every item; every item in scope citing the brief's real-problem evidence; at least two exclusions; nothing both in and out (four fifths of the words shared); every assumption confirmed by a role on the map. The learner's scope is read line by line against `REQUIRED`, a pattern per fact: the release period, flagged gaps and a person's approval in scope, the booking system out, and a data processing agreement in place confirmed by the data protection officer; a line with a negation, a default or a guess outside the allowed phrases ("never guess", "never substitute a default") does not count |
| 2.2 | `22` | Risks, data protection and who approves | `risk_problems`, `ranked`, `data_map_problems` and `dpo_questions` over an invented register (`risks.json`: likelihood × impact, high from 12, six words to every risk, an owner on the map, the data protection officer owning any risk that cites N17 or N18, evidence, a mitigation of six words or more for every high risk) and data map (`flows.json`): contact details leaving the UK and the EU for another company with no data processing agreement is a problem (N18); every flow of contact details to another company, that one included, is a question for the data protection officer. Keeping data in a region is [course 7](https://github.com/IcodeNet/icode-course-fde-ship)'s |
| 2.3 | `24` | Milestones, acceptance and change control | `milestone_problems`, `total_estimate` and `apply_change` over `plan.json`: milestones with their own ids and described slices that deliver scope items and are accepted by draft criteria (which Module 3 signs), estimates as ranges of whole days no wider than three times their low end, every scope item delivered and every criterion used; a change request makes a new version with a history line and a cleared sign-off, or is refused (added items need an id such as S6 and six words) |
| 2.4 | `29` | Recap: what we learned | |

Planted bugs: 15 for step 2.1 (the confirmer keeps its spaces; an id used twice passes; a short item passes; any citation traces to the real problem; any role may confirm an assumption; one exclusion is enough; an item both in and out of scope passes; only identical items count as the same; a negation anywhere in the line is not checked; an allowed phrase such as never guess counts as a negation; the agreement needs no confirmation by the data protection officer; any mention of approval counts; any flag counts as flagged gaps; an Anything other than line counts; a line that says to use a default counts); 10 for step 2.2 (any owner that is not empty passes; any citation counts as evidence; a high impact alone makes a risk high; ties keep the register; our own systems count as another company; a signed agreement is ignored; questions are written for our own systems; a risk of a word or two passes; anyone may own a risk to personal data; a region written in lower case counts as UK); 11 for step 2.3 (scope coverage is not checked; a wide range passes; an estimate may start at zero days; the sign-off is kept after a change; the version does not go up; any reason will do; a milestone id used twice passes; a blank slice passes; an unused criterion passes; any id starting with S may be added; added text of a word or two passes).

### Module 3 · Success criteria written as evals (written)

Module 2 agrees what is built. Module 3 agrees, before any code, how everyone will know it works: the step 0.2 question of which score counts, settled in writing. Reuses edition 3's ideas.

| Step | Folder | Title | The learner builds |
|---|---|---|---|
| 3.1 | `30` | From "accurate" to criteria you can measure | `vague_words` and `criteria_problems` over `criteria.json`: each criterion has six words, no vague word or its usual forms ("accurately", "faster", "good-quality"…), a kind (`exact_match`, `flagged_not_guessed`, `approval_required`, `pass_rate` with a threshold above a half), fields from the catalogue where its kind needs them, and an observed event behind it; the release period and the cancellation terms are measured by critical criteria, and every field by some criterion. Golden sets and metrics are taught in [AI Agents and Evals](https://github.com/IcodeNet/icode-course-agents-evals) |
| 3.2 | `32` | The golden set and the specification the customer signs | `trap_coverage` and `spec_problems` over `eval-spec.json`: 30 invented contracts with agreed readings and their traps; every trap of step 1.3 covered twice and two clean cases; readings consistent with their traps (each trap listed once, the two cancellation traps exclusive, cancellation in a sentence stated); critical cases holding a costly trap, at least three; a pass mark above a half; the contracts lead's sign-off on a date, no date after the engagement's day, and the signature not before the draft. The given draft is unsigned |
| 3.3 | `34` | The scorer the build is judged by | `failed_fields`, `gate` and `report`: a ten-case signed specification scores build v0.3 field by field; the gate needs step 3.2's signature, date and pass-mark rules, a critical case, each case once, the run for this customer and version with each output once, the pass mark met (compared as fractions) and every critical case; v0.3 passes 9 of 10 at a pass mark of 90% and is blocked by one critical case. Regression gates in CI are [course 5](https://github.com/IcodeNet/icode-course-fde-evals)'s |
| 3.4 | `39` | Recap: what we learned | |

Planted bugs: 7 for step 3.1 (a vague word inside another word counts; vague words are matched in one case only; an opinion counts as an observed event; a costly field measured by a criterion that is not critical passes; a field flagged but never matched counts as measured; a pass rate of a half is accepted; a field listed twice passes); 12 for step 3.2 (one case is enough for a trap; an empty reading without its trap passes; any case may be critical; any role may sign the specification; a case id used twice passes; a trap listed twice passes; a trap listed twice counts twice; both cancellation traps may hold; cancellation terms in a sentence may have no agreed reading; a specification prepared in the future passes; a specification signed in the future passes; a specification signed before it was prepared passes); 12 for step 3.3 (the average alone decides; a run of another version is accepted; a score at the pass mark fails; any signer is accepted; a case with no output passes; an unsigned specification is accepted; any pass mark is accepted; a specification with no critical case is accepted; a run for another customer is accepted; an output given twice is accepted; the last output for a case counts; the pass mark). The learner functions were also mutated one change at a time (comparisons, conditions, appends, slices, rounding): every mutant the tests can tell apart is killed. Comparing the share with the pass mark as floats instead of fractions is told apart too: 5 of 6 against a pass mark of 0.8333333333333334 passes as floats and is blocked as fractions, and a test checks it.

### Module 4 · The thin build: the supplier contract and rate extractor (written)

Module 3 leaves a signed specification and nothing that passes it. Module 4 builds the thinnest system that does, from the earlier courses' parts. This is the first version of holiday and travel portfolio project 4.

| Step | Folder | Title | The learner builds |
|---|---|---|---|
| 4.1 | `40` | The extractor's contract | `read_money`, `read_date` and `read_terms`: a reply read strictly into `Terms` (six fields, the rate basis and the occupancy); money only as text into `Decimal` and above zero, ISO dates only, whole numbers in range, a currency from the list exactly, cancellation terms with exactly their two keys; every empty field flagged in order. Uses course 1 Module 2 and course 2 Module 2 as they are |
| 4.2 | `42` | Extraction on recorded replies | `reply_text` and `extract` with the Anthropic SDK, as course 2 Module 1 uses it, on recorded replies through `httpx2.MockTransport` (`max_retries=0`): the stop reason first (refusal, cut off, not finished), one repair at most, the SDK's status and connection errors, and a person with a reason for everything else. An optional end section runs the same `extract` on Ollama's Anthropic-compatible API, free; no paid key is needed anywhere |
| 4.3 | `44` | Rules in code, and a person for the rest | `unit_rate`, `rule_flags` and `review_queue`: a rate per person turned into the rate per unit only when the occupancy is stated; a rate with no basis, a currency not on the supplier's list (or a supplier not on the list), a season that ends before it starts and a release period as long as the season flagged; a queue in which every row waits for a person, riskiest first. Human approval for agents is [course 3](https://github.com/IcodeNet/icode-course-fde-agents)'s |
| 4.4 | `46` | Into the catalogue | `not_ready`, `diff` and `load` over an in-memory SQLite catalogue: rows given twice, not approved, approved by a role that may not, or with an empty field refuse the whole load; the load is all or none and idempotent (a second load gives none added, none changed, all unchanged); the diff shows old and new values first. Uses course 1 Module 6's store; pipelines at scale are [course 6](https://github.com/IcodeNet/icode-course-fde-data)'s |
| 4.5 | `48` | The gate on every change | `run_build`, `gate_report` and `accept`: the whole build over step 3.3's signed specification, scored by step 3.3's gate unchanged; v0.4 passes 10 of 10, one guessed release period makes it v0.3 again and blocked; the gate report (`gate-report.json` in step 0.1's map) records build, version, result and reasons, and only the contracts lead accepts a build that passed, once |
| 4.6 | `49` | Recap: what we learned | |

Planted bugs: 8 for step 4.1 (money read from a float; a zero price is read; day-first dates are read; a currency symbol is read as a currency; cancellation with extra keys is read; the rate basis is not kept; an occupancy of zero is read; flags only missing keys, not unreadable values); 7 for step 4.2 (a refusal is repaired; a cut-off reply is read; the text is not checked to be an object; the repair is retried more than once; the service's status code is not named; only the first text block is read; a refusal on the repair is not read); 9 for step 4.3 (a per-person rate is taken as the unit rate; a rate with no basis is taken as per unit; a season ending on its start day passes; a release period exactly the season's length passes; an unlisted supplier passes any currency; costly checks are not put first; only step 4.1's flags make a row costly; the queue is not sorted; checks not in field order); 9 for step 4.4 (a row given twice is loaded; a row approved by any role is loaded; an empty field is loaded; blank text counts as a value; the diff writes the rows it compares; the good rows are loaded when one is not ready; an unchanged row counts as changed; the diff leaves out the old value; the diff lists unchanged fields); 11 for step 4.5 (a contract for a person is left out of the run; a contract for a person is not flagged; the rules are not applied; every supplier may be paid in either currency; the nightly rate is not turned into the unit rate; the unit rate is worked out for two sharing; anyone may accept a build; a blocked build can be accepted; the report passed in is changed; a build is accepted twice; the report says it is accepted already). The learner functions are also mutated one change at a time (comparisons, conditions, `is None`, `in`, `strip`, counters, `continue`, and a refused value kept while flagged, the stop reason read on the first call only, priority from step 4.1's flags only, and a fixed occupancy): the tests tell every mutant apart. The code is written so that no mutant is equivalent: the stripped text is computed once, because `Decimal` accepts surrounding spaces, and the load writes every row, because replacing a row with itself changes nothing. Junk answers (constants, empty lists, the agreed readings copied from the specification, a report that always passes) fail the tests. One supplier list serves step 4.3 and step 4.5, and a repository test checks that it agrees with the golden set the contracts lead signs.

### Module 5 · The executive demo and the adoption number

Module 4 leaves a build that passes. Module 5 wins the decision to roll it out, and measures whether anyone uses it. Reuses edition 9's ideas. Written.

| Step | Folder | Title | The learner builds |
|---|---|---|---|
| 5.1 | `50` | The demo script | `timings` and `script_problems` over `demo-script.md`, which the learner writes (the third engagement document a learner writes, after the brief and the scope): Outcome, Live case, Failure on purpose, Adoption and Decision, in that order and each once, each with a time line, twenty minutes at most and six words or more; the gate report's score, pass mark, build and acceptor in the outcome, each as a whole, and no other score or percentage; a live case from this week's contracts in `pilot-week.json`, read cleanly, never the failure's contract and never a case of the full signed golden set (30 cases, of which the gate scored a ten-case extract), chosen by a role at acme-travel; a failure the build really cannot read, said in a line that states what happens rather than denies it; the funnel's four stages; one question, for the sponsor |
| 5.2 | `52` | The adoption funnel from the usage log | `funnel`, `biggest_drop` and `hours_saved` over `usage-log.json`, three invented pilot weeks: only intended users count; tried, came back in a second week, and relied on it (came back and accepted a row unchanged this week), so each stage is inside the one before; the biggest drop in people, the earlier on a tie; hours saved against step 1.2's 23.3 minutes a contract, an event's minutes counting the same work (the whole team's time on that contract, a supplier chase and the lead's check included), a rejected row counted as a cost, row events with minutes and opened without (week 3: 4.1 of 11.7 hours), minutes added exactly and the hours rounded half up once. Production monitoring is [course 5](https://github.com/IcodeNet/icode-course-fde-evals)'s; this step reads the log the build writes |
| 5.3 | `54` | The one-page executive summary | `numbers_in`, `summary` and `summary_problems` over `evidence.json`: the page generated from the evidence, then checked as any edited version would be: the five headings exactly, repeats included, the title's week the evidence's (the title is the one line that cites no source), the lines before the first section checked like the rest, 300 words at most, every number one the evidence holds (ids and build labels left out, 4.50 the same as 4.5), every line with a number citing `[gate report]`, `[usage log]` or `[baseline]`, and each number held by a source its line cites (`numbers_by_source`); numbers in words, and a real number used for the wrong thing, are left to the reader; the gate's score, the failure's contract, the hours saved, and one question naming the sponsor |
| 5.4 | `59` | Recap: what we learned | |

Planted bugs: 21 for step 5.1 (a golden-set contract may be the live case; anyone may choose the live case; a contract read cleanly may be the failure; a line that denies the flag counts; another score in the outcome passes; a demo longer than the slot passes; several questions count as one decision; the last time line counts; sections in any order pass; the time line counts as words; a contract for a person need not say so; another percentage in the outcome passes; the failure may be the live case; a flagged contract may be the live case; a fact counts inside a longer one; the bullet counts as a word; a repeated heading merges into the first; a fact counts before more decimals; a word ending in flag counts; the sponsor may be part of a longer word; flagless counts as a flag); 12 for step 5.2 (someone not intended counts; events after this week count; two events in one week count as coming back; relying does not need coming back; relying counts any week; an edited row counts as relying; on a tie the later drop is named; the drop does not say of how many; a rejected row costs nothing; a rejected row saves like any other; rows of every week count; the hours are rounded down); 19 for step 5.3 (ids and build labels are read as numbers; numbers are compared as text; a number from nowhere passes; a number from nowhere is named each time; a line with a number needs no source; more than a page passes; a better score than the gate passes; several questions count as one decision; the failure need not be named; the summary leaves out the source of the hours; a number may come from any source; a repeated heading merges into the first; the minus sign is dropped; the hours are compared as text; the title's week is not checked; a longer id counts as the failure's; the decider may be part of a longer word; text before the first section is not checked; a blank line before the title hides it). The learner functions are mutated one change at a time, and the tests tell every mutant apart; junk answers (constants, empty lists, headings alone, a check that finds nothing) fail the tests. A repository test checks that the pilot week, the usage log and the golden set tell one story: the same week-3 contracts, none the build flagged or sent to a person accepted unchanged, and the full golden set listed. What the code cannot check (whether the outcome is said in the sponsor's words, whether the failure shown is the most telling one, whether the intended users are the right people) is left to the rehearsal with the contracts lead, as each lesson says.

### Module 6 · Handover

Module 5 wins the roll-out. Module 6 makes the engagement end well: the customer's team runs the system without the engineer. Reuses edition 10's ideas. [Course 1's capstone](https://github.com/IcodeNet/icode-course-fde-python) writes a handover note (its step 6.8), and [course 7](https://github.com/IcodeNet/icode-course-fde-ship) hands over a deployed service; this module hands over the engagement: owners, acceptance and the shadow week. Written.

| Step | Folder | Title | The learner builds |
|---|---|---|---|
| 6.1 | `60` | The handover pack, checked like code | `missing_parts` and `pack_problems` over the given `handover/` folder: README.md (each section once, what it does, who owns it, how to run it, every owner at acme-travel and never the forward deployed engineer, a link to the signed specification), runbook.md, `evals/eval-spec.json` signed by the contracts lead, `evals/README.md` with `python -m pytest evals` (step 4.5's gate, kept in the service's repository) and the specification's own pass mark wherever one is given, `decisions/` with at least one record, and `access.md` naming exactly one role at acme-travel for each of prompts, models and permissions (a model from a new provider or region also needs the data protection officer, in prose); each part that is there is still checked when another is missing |
| 6.2 | `62` | A runbook entry for every alert | `alerts_in`, `runbook_entries` and `runbook_problems`: the alerts read from the given `service.py` with `ast` (calls to `alert`, names written out, in the source's order, each once), the runbook's entries with their owner and numbered steps, an alert with two entries refused, and the gaps both ways: an alert with no entry, an entry with no alert, no steps, no owner, the engineer or a role outside acme-travel as owner |
| 6.3 | `64` | Decision records and the shadow week | `record_problems`, `shadow_problems` and `accept_handover`: four decision records with a title, a status, and Chosen, Why and Given up of six words or more, "Given up" never "nothing"; each record's sections given once; a shadow week of five days, every event on one of its days, in which each alert is answered by its runbook owner, the engineer only watches in the last two days, at least one alert on those days is answered alone, a runbook step not followed is fixed, and every owner answers at least one alert alone (the engineer not stepping in); a runbook with two entries for one alert refused; only the service owner accepts, with no problems left, and the result is step 0.1's handover artefact |
| 6.4 | `69` | Recap: what we learned | |

Planted bugs: 16 for step 6.1 (a blank file counts as a part; an empty decisions folder counts; the engineer may own the service; any owner is accepted; the specification need not be linked; any signer of the specification is accepted; an unsigned specification is accepted; the pass mark is not compared; a missing kind of change passes; an owner line anywhere counts; a missing part stops every check; a repeated heading merges into the first; only the first owner is checked; two roles for one change pass; only the first pass mark is compared; any pytest command counts); 11 for step 6.2 (only plain calls count as alerts; an alert name that is not written out is skipped; an alert raised twice is listed twice; the alerts are not in the source's order; the last owner line counts; the last entry is dropped; a stale entry passes; an entry with no steps passes; the engineer may own an entry; any owner is accepted; two entries for one alert pass); 17 for step 6.3 (a record without a status passes; a choice that gave up nothing passes; a short section passes; a short shadow week passes; the engineer may answer alerts; anyone may answer an alert; the engineer may step in at any time; the hands-off days are the first two; a fixed entry still counts against the week; an owner who answered nothing passes; anyone may accept the handover; a handover with problems is accepted; an event outside the week counts; an owner counts though the engineer stepped in; the hands-off days need no alert; a section given twice in a record passes; a runbook entry given twice passes). The learner functions are mutated one change at a time, and the tests tell every mutant apart; junk answers (empty lists, every part missing, a regular expression in place of `ast`, an acceptance that never refuses) fail the tests. The given files of a step's folders, subfolders included, are identical in `problem/` and `solution/`, and a repository test checks it.

### Module 7 · The reusable pattern

Module 6 frees this customer. Module 7 makes the next engagement cheaper. Reuses edition 10's ideas. Written.

| Step | Folder | Title | The learner builds |
|---|---|---|---|
| 7.1 | `70` | From one engagement to a pattern | `trap_problems` and `pattern_problems` over `pattern.md`, which the learner writes (the fourth learner document): Problem, Context, Design, Traps, Evidence, Template and Review, in that order and each once; Problem, Context and Design of twelve words or more; no customer or supplier named outside Evidence and Review ("acme" in any case and form); at least three traps with ids, six words or more, each citing findings from `findings.json`; evidence lines that cite findings; a template naming the starter of each document the kit holds; "Reviewed by: practice lead" |
| 7.2 | `72` | A starter kit for the next engagement | `fill`, `name_problems` and `new_engagement` over the given `templates/` (the starters of the brief, the scope, the specification, the demo script and the handover README, with `engagement.json`; the gate report, the sponsor's decision and the practice's pattern are not starters): placeholders filled exactly and refused when unknown or written another way, braces included, a value never filled twice whatever the order of the names; a customer of lower case words joined by hyphens and a date written exactly YYYY-MM-DD; a target that is a file, or a folder that holds files, refused; every template filled and every JSON file checked, then every file written into a staging folder renamed into place, so a failed write leaves the target as it was; the files written returned sorted. `python main.py` shows acme-excursions' folder in a temporary folder; Module 8 starts from its own copy |
| 7.3 | `74` | Needs that keep coming back | `need_counts`, `recurring` and `report` over `engagements.json`, the tagged discovery notes of three invented engagements the practice has finished (acme-travel's, acme-cruises' and acme-ferries'): events only, each need once per engagement with its first event as evidence, needs in one form, ordered by engagements then name; recurring at two engagements or more; a one-page report with the recurring needs, those not recurring yet, and how many opinions were left out |
| 7.4 | `79` | Recap: what we learned | |

Planted bugs: 14 for step 7.1 (a malformed trap line is skipped; a trap id used twice passes; a short trap passes; a trap may tie to no finding; a trap may cite a finding that does not exist; two traps are enough; the general sections may name the customer; the evidence may cite nothing; the template may leave out a document; anyone may review the pattern; sections in any order pass; an empty evidence section passes; a repeated heading merges into the first; the name is matched in one case only); 15 for step 7.2 (a placeholder with no value is left in; a placeholder written another way is left in; a value is filled again; any customer name is accepted; a customer is matched at its start only; a blank name counts as given; an unknown name passes; a folder with files is written over; broken JSON is written; the files written are not sorted; a value is filled again by the next name; a brace against a placeholder passes; any ISO form of a date passes; the staging folder is left behind; files are written straight into the target); 9 for step 7.3 (opinions count; a need counts for every note; needs are not counted in one form; needs are sorted by name only; the threshold is more than, not at least; the report leaves out the opinions it ignored; the evidence is left out of the report; an empty section is left empty; the counts are always plural). The learner functions are mutated one change at a time, and the tests tell every mutant apart; junk answers (empty results, the templates listed without being written, a fill that blanks unknown placeholders) fail the tests.

### Module 8 · Capstone (advanced): a second engagement

The pattern is only reusable if it is reused. The learner runs the engagement again with Module 7's starter kit, with less guidance, for acme-excursions, an invented activity provider whose supplier contracts price per person by age band and state terms differently.

| Step | Folder | Title | The learner builds |
|---|---|---|---|
| 8.1 | `80` | Discovery with the starter kit | The discovery brief from given notes and data |
| 8.2 | `82` | Scope and success criteria | The scope of work and a signed eval specification for the new contracts |
| 8.3 | `84` | The build, adapted | The extractor adapted to age bands; the gate passes |
| 8.4 | `86` | Demo, handover and the pattern updated | The demo script, the handover pack, and the pattern changed by what the second engagement taught |
| 8.5 | `89` | Recap: what we learned | An optional, untested stretch: run the starter kit on any portfolio project you pick |

## Ends with

Two engagements' full sets of documents, each checked by tests, and the [supplier contract and rate extractor](https://github.com/IcodeNet/icode-travel-supplier-extractor) that passes both customers' signed specifications: the first version of holiday and travel portfolio project 4, which feeds the itinerary builder's catalogue (project 1). When HQ builds the portfolio project's repository, it starts from the reviewed capstone solution.

## Next

It is the last course on the track, so it points back: to the portfolio, where the extractor becomes a public demo; to the job, where the engagement documents are the evidence a hiring manager for a forward deployed role asks for; and to courses 3 to 7, whose parts the thin build uses.

## What's new here

Each lesson builds on an existing lesson or course, or is new. Courses 3 to 7 are named by the part they cover.

| Lesson | Builds on | New here |
|---|---|---|
| 0.1 Start here | Course 2 step 0.1 (the opening's shape) | The engagement's stages, artefacts and sign-off roles as code |
| 0.2 Two scores for one prototype | Course 1 Module 2 (Pydantic); course 2 step 6.2 (`Decimal`) | The stated and the real problem measured on the same output |
| 1.1 Interview notes as evidence | Edition 2 (the five questions) | New |
| 1.2 The workflow as it really happens | Edition 2 (the workflow layer) | New |
| 1.3 The data on a bad day | [Classic ML and text analysis](https://github.com/IcodeNet/icode-course-ml-text) (data handling); [course 6](https://github.com/IcodeNet/icode-course-fde-data), data handling | Profiling for discovery only |
| 1.4 The discovery brief | Edition 2 (the brief's fields) | The brief checked against its evidence |
| 2.1 In scope, out of scope, assumptions | none | New |
| 2.2 Risks, data protection and who approves | [Course 7](https://github.com/IcodeNet/icode-course-fde-ship), data residency and security | The engagement's risk register and data map |
| 2.3 Milestones, acceptance and change control | none | New |
| 3.1 Criteria you can measure | Edition 3; AI Agents and Evals (metrics) | Criteria traced to discovery notes |
| 3.2 The golden set and the signed specification | AI Agents and Evals (golden sets) | The specification as the contract: coverage, critical cases, sign-off |
| 3.3 The scorer the build is judged by | [Course 5](https://github.com/IcodeNet/icode-course-fde-evals), regression gates | A changed specification needs a new sign-off |
| 4.1 The extractor's contract | Course 1 Module 2; course 2 Module 2 | The contract terms model |
| 4.2 Extraction on recorded replies | Course 2 Modules 1, 2 and 7 | Applied to supplier contracts |
| 4.3 Rules in code, a person for the rest | Course 2 step 2.4; [LangChain and LangGraph](https://github.com/IcodeNet/langchain-langgraph-course) (human approval lesson); [course 3](https://github.com/IcodeNet/icode-course-fde-agents), human approval | The travel rules and the review queue |
| 4.4 Into the catalogue | Course 1 Module 6; [course 6](https://github.com/IcodeNet/icode-course-fde-data), pipelines | Idempotent load and the review diff |
| 4.5 The gate on every change | [Course 5](https://github.com/IcodeNet/icode-course-fde-evals), regression gates; step 3.3 | The gate report as the build's acceptance |
| 5.1 The demo script | Edition 9 | The script checked |
| 5.2 The adoption funnel | Edition 9; LangChain and LangGraph lesson 14 (observability); [Langfuse 101](https://github.com/IcodeNet/langfuse-101); [course 5](https://github.com/IcodeNet/icode-course-fde-evals), monitoring | The funnel and time saved against the baseline |
| 5.3 The executive summary | Edition 9 | Generated from the evidence |
| 6.1 The handover pack | Edition 10; course 1 Module 6 (handover note); [course 7](https://github.com/IcodeNet/icode-course-fde-ship), handover | The engagement's handover and its acceptance |
| 6.2 A runbook entry for every alert | LangChain and LangGraph lesson 14 (observability); Langfuse 101; [course 5](https://github.com/IcodeNet/icode-course-fde-evals), monitoring | Alerts read from code |
| 6.3 Decision records and the shadow week | Edition 10 | New |
| 7.1 From one engagement to a pattern | Edition 10 | New |
| 7.2 A starter kit | none | New |
| 7.3 Needs that keep coming back | Edition 10 | New |
| 8.1 to 8.4 The second engagement | Modules 1 to 7 of this course | Applied to a new customer |

## Libraries

| Module | Libraries | Why |
|---|---|---|
| 0 | pydantic, packaging, pytest, uv, ruff, mypy | Records and documents read with Pydantic; the tools of course 1 |
| 1 to 3, 5 to 7 | the same | Documents, notes, logs and data, read and checked; no model |
| 4 | anthropic 2.25.0 and httpx2 2.18.2, pinned at course 2's versions; sqlite3 from Python's standard library | Extraction on recorded replies with the Anthropic SDK; the catalogue in SQLite |

## The Forward Deployed newsletter

The course is the hands-on companion of four editions (iCode HQ's track plan holds the joining rule): edition 2 (discovery, Tue 5 Jan) pairs with Module 1, edition 3 (success criteria as evals, Sat 9 Jan) with Module 3 and course 5, edition 9 (the executive demo, Sat 30 Jan) with Module 5, and edition 10 (handover and the pattern, Tue 2 Feb) with Modules 6 and 7. An edition links a module only once the module is live and reviewed by its "needed by" date, and the module's README then adds a "Read alongside" line. The course reuses the editions' ideas, never their text.

## Check the plan

- **Can a newcomer say what they will be able to do, from the goal alone?** Yes: run an engagement from discovery to a reusable pattern, with each document tested.
- **Does each module need the one before it?** Yes: the brief (1) is what the scope (2) is agreed against; the scope bounds the criteria (3); the signed criteria judge the build (4); the gate report and the log feed the demo (5); the accepted build is handed over (6); the whole engagement becomes the pattern (7); the pattern is tested on a second customer (8).
- **Does another course already teach a lesson?** Each lesson names it in "What's new here" and links it, and teaches only the engagement's part.
- **Does the next course use what this one ends with?** It is the last course; the portfolio project and the job use it.
- **Is every example our own?** Yes: acme-travel, acme-excursions and their Acme suppliers are invented.
