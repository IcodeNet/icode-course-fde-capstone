# Start here: the goal, the terms and the path

## Concept

Courses 1 to 7 of the track cover the engineering (1 and 2 are written, 3 to 7 are coming soon): production Python, calls to hosted models, agents and MCP servers, retrieval, evals, data pipelines and shipping into a customer's cloud. None of them answers the question a forward deployed engineer meets on day one: what should we build for this customer, and how will we both know it worked? The customer's request is rarely the real problem, "it works" means something different to each person in the room, and a system nobody adopts is a failure however well it is built. This course is the job around the engineering: the field work.

**The goal.** Run a whole forward deployed engagement for a customer, from the first interview to handover, with every document checked by tests. What we build is the [supplier contract and rate extractor](https://github.com/IcodeNet/icode-travel-supplier-extractor) for acme-travel, an invented tour operator, with the engagement's documents around it. Why: tour operators lose money on contract terms typed by hand, and at the end you can show an employer or a customer a working extractor and the evidence of how it was found, agreed, built and handed over.

**How the course gets there.** You find the real problem behind the request, write a scope of work, turn the customer's idea of success into evals they sign, build a thin first version from the parts the earlier courses teach, demo it to executives with an adoption number, hand it over so the customer's team runs it without you, and write the lesson as a pattern that the next team reuses. The capstone runs the engagement again, for a second customer, with your pattern.

**Who it is for.** You have finished courses 1 to 7 of the forward deployed AI engineer track, or you have the same skills, and you want to show that you can take a customer from a vague request to a system their team runs. Courses 1 and 2 are written: [Production Python for AI engineers](https://github.com/IcodeNet/icode-course-fde-python) and [Calling frontier models in production](https://github.com/IcodeNet/icode-course-fde-models). Courses 3 to 7 are [MCP servers and agent skills for customer systems](https://github.com/IcodeNet/icode-course-fde-agents), [Retrieval in the enterprise](https://github.com/IcodeNet/icode-course-fde-retrieval), [Eval gates and production monitoring](https://github.com/IcodeNet/icode-course-fde-evals), [Data pipelines for AI](https://github.com/IcodeNet/icode-course-fde-data) and [Ship it in the customer's environment](https://github.com/IcodeNet/icode-course-fde-ship), coming soon (course 5's Modules 0 to 3 are written already). Each module of this course names the course it builds on, and does not teach that course again.

**How it runs.** Every example follows acme-travel, an invented tour operator that sells holidays on Rhodes, and its invented suppliers: every person, contract, price and message is made up. You write code, and you also write the engagement's documents: a discovery brief, a scope of work, an eval specification, a demo script and a handover pack. Each document has a fixed structure, so a test can check it, in the same way a test checks code. `npm run setup` installs Pydantic, pytest and the tools of course 1 into the course's own Python environment. The tests run offline, with no account, no API key and no charge.

```text
Module 0   start here: the goal, the terms, the engagement's stages, and one prototype with two scores
Module 1   discovery: interview notes as evidence, the workflow and the data on a bad day, the stated and the real problem
Module 2   scope of work: in and out of scope, assumptions, risks and data protection, acceptance and change control
Module 3   success criteria as evals: criteria you can measure, a golden set of contracts with traps, a spec the customer signs
Module 4   the thin build: the supplier contract and rate extractor, built on the earlier courses, scored by the signed spec
Module 5   the executive demo and the adoption number: a demo script, the adoption funnel and a one-page summary
Module 6   handover: the handover pack checked like code, a runbook entry for every alert, decision records, a shadow week
Module 7   the reusable pattern: the lesson as a pattern, a starter kit for the next engagement, needs that keep coming back
Module 8   capstone (advanced): a second engagement, for a new customer, run with your pattern
```

Modules 0 to 6 are written. Modules 7 and 8 are coming soon; the course plan, `docs/course-plan.md` in [the course's repository](https://github.com/IcodeNet/icode-course-fde-capstone), describes each one. Each module starts with what the module before it leaves unsolved.

**New to Icode Workshop?** Watch how it works before you go on: the [short video](https://cdn.jsdelivr.net/gh/IcodeNet/Icode-workshop@bd0797be1fec09676fd2e42664b6fc4026d1062d/docs/video/workshop-how-it-works-90s.mp4) (1 minute 24 seconds) or the [full tour](https://cdn.jsdelivr.net/gh/IcodeNet/Icode-workshop@bd0797be1fec09676fd2e42664b6fc4026d1062d/docs/video/workshop-how-it-works-3min.mp4) (3 minutes 20 seconds). Both show how to read a lesson, run the tests, reset your code and compare it with the solution. They are filmed in another iCode course, so the lessons look different and the buttons are the same. The voice is AI-generated, and [captions](https://github.com/IcodeNet/Icode-workshop/tree/main/docs/video) are available.

## Theory

**The main terms.** These come up in every module.

| Term | What it means | At acme-travel |
|---|---|---|
| Engagement | One piece of work for one customer, with a start, an agreed result and an end. A forward deployed engineer works inside the customer's organisation for it | Eight weeks with acme-travel's contracts team |
| Sponsor and stakeholders | The sponsor is the senior person who pays for the work and makes the final decisions. Stakeholders are everyone else it affects: the people who will use it, their lead, IT, and the data protection officer | The head of operations is the sponsor; the contracts lead, the contracts team and the IT lead are stakeholders |
| Discovery | Finding the real problem before building anything: watching the work, asking about real recent events, and mapping the steps, the data and the people | Sitting with the contracts team while they retype a supplier's contract |
| Stated problem and real problem | The stated problem is what the customer asks for. The real problem is what discovery finds is costing them time or money. They are often different | Stated: "load the rates from the contracts". Real: release dates and cancellation terms are retyped by hand, and mistakes there cost money |
| Scope of work | The written agreement on what is built, what is not, what is assumed, what could go wrong, and how the result is accepted | The extractor reads contracts and proposes catalogue rows; it never changes the booking system by itself |
| Success criteria and evals | Success criteria are the statements the customer will judge the work by. An eval (short for evaluation) is a test that a computer runs against them: a list of example inputs of the customer's kind, the answer agreed for each, and a check that compares the system's answer with it. That list is the golden set. The pass mark is the share of examples a version has to get right before it may ship, and a critical case is an example that blocks the version on its own if it fails | Thirty invented contracts with agreed readings; a pass mark of 95%; every release date is a critical case |
| Thin build | The narrowest version that works from start to end on the customer's real kind of data: one input in, one checked output out, built from parts you already trust | One contract in, one proposed catalogue row out, with any doubtful value sent to a person |
| Executive demo | Showing the people who decide that the agreed outcome is met: live, on a case they choose, with one failure shown on purpose and how the system handles it | Twenty minutes with the head of operations, ending with a decision to roll out |
| Adoption | Whether the people the system was built for use it, return to it and trust its output. It is counted from the system's own usage log in stages, intended users, then those who tried it, then those who returned, then those who rely on it; the stages narrow like a funnel, and the stage that loses most people shows what to fix | Of six people in the contracts team, how many accept the proposed rows without retyping them |
| Handover | Passing the system to the customer's own team so that they can operate it, change it and repair it once you have gone. It comes as a pack stored beside the code: a description and an owner, a runbook (the steps to take when each alert fires), the evals and how to run them, decision records (a short note per design choice, with its reason) and a list of who may change what | The service owner, in acme-travel's IT team, runs it, and changes a prompt knowing within minutes whether the evals still pass |
| Reusable pattern | The lesson of one engagement, written so that another team, at another customer, can apply it: the problem, the design, the traps and a starter kit | "Extracting terms from supplier documents, with rules in code and a person for the rest" |
| Sign-off | A named person, in the role that owns a document, agrees it. A stage of the engagement is done only when that role has signed it off | The sponsor signs the scope of work; the contracts lead signs the eval specification |

How they differ:

- The **stated problem** is what you are asked to build. The **real problem** is what you find you should build. A good system aimed at the stated problem can still fail the customer, as step 0.2 shows with numbers.
- The **scope of work** says *what* is built. The **success criteria** say *how everyone will know it works*. The **evals** are the criteria in a form a computer checks, so nobody has to argue later.
- **Going live** only says when people could start using the system; **adoption** says whether they do. A demo that ends with a go-live date has not shown that anyone will use it.
- The **handover** is for this customer's team, so they can run the system. The **pattern** is for the next team, at the next customer, so they do not start from nothing.
- A document is **written** when it exists, and **signed off** when the right person agrees it. Work that builds on a document nobody has agreed may have to be done again.

**The stages of an engagement.** The course follows one engagement through seven stages. Each stage ends with one document, its artefact, signed off by one role:

| Stage | Artefact | Signed off by | Module |
|---|---|---|---|
| Discovery | `discovery-brief.md` | sponsor | 1 |
| Scope of work | `scope-of-work.md` | sponsor | 2 |
| Success criteria as evals | `eval-spec.json` | contracts lead | 3 |
| Thin build | `gate-report.json`, the eval results of the build | contracts lead | 4 |
| Executive demo | `decision.md`, the decision taken at the demo | sponsor | 5 |
| Handover | `handover/README.md` | service owner | 6 |
| Reusable pattern | `pattern.md` | practice lead | 7 |

The contracts lead leads the team that will use the system, and so agrees what a correct reading of a contract is. The service owner runs the system after handover. The practice lead works at the engineer's own firm and reviews a pattern before other teams reuse it. Real engagements loop back: a demo can send you back to the success criteria. The order still matters, because each document is built on the one before it, and this step's code warns when work runs ahead of an agreement.

**Where this course fits.** It is course 8 of the **forward deployed AI engineer** track, and its last. A forward deployed engineer works inside a customer's organisation: they find the problem, build a working AI system, take it into production and stay until the customer's team has adopted it. Courses 1 to 7 teach the engineering; this course teaches the engagement that the engineering serves, and its thin build uses their parts.

| Course | What it adds | Status |
|---|---|---|
| 1. [Production Python for AI engineers](https://github.com/IcodeNet/icode-course-fde-python) | Projects, checks, validation, tests, calls to other systems and a service | Written |
| 2. [Calling frontier models in production](https://github.com/IcodeNet/icode-course-fde-models) | Calling hosted models safely: shapes, tools, streams, failures, cost and a switch of provider | Modules 0 to 7 written |
| 3. [MCP servers and agent skills for customer systems](https://github.com/IcodeNet/icode-course-fde-agents) | Giving agents safe access to a customer's systems, with human approval | Coming soon |
| 4. [Retrieval in the enterprise](https://github.com/IcodeNet/icode-course-fde-retrieval) | Answers from a customer's own documents, respecting who may see what | Coming soon |
| 5. [Eval gates and production monitoring](https://github.com/IcodeNet/icode-course-fde-evals) | Regression gates in CI, and watching a system after release | Modules 0 to 3 written; Module 4 coming soon |
| 6. [Data pipelines for AI](https://github.com/IcodeNet/icode-course-fde-data) | Moving and preparing a customer's data for AI | Coming soon |
| 7. [Ship it in the customer's environment](https://github.com/IcodeNet/icode-course-fde-ship) | Containers, deployment, secrets and sign-in where the customer runs things | Coming soon |
| **8. The field engagement (this course)** | The engagement from first interview to handover and a reusable pattern | Modules 0 to 6 written |

Before this course, the track also asks for [Prompt engineering with local models](https://github.com/IcodeNet/icode-course-prompt-engineering) if prompting is new to you, [LangChain and LangGraph](https://github.com/IcodeNet/langchain-langgraph-course), and [RAG and semantic search](https://github.com/IcodeNet/icode-course-rag-search) (answers from your own documents). This course does not teach evals from the start: [AI Agents and Evals](https://github.com/IcodeNet/icode-course-agents-evals) teaches golden sets and metrics, and [course 5](https://github.com/IcodeNet/icode-course-fde-evals) teaches regression gates in its [Module 3](https://github.com/IcodeNet/icode-course-fde-evals/blob/main/course/exercises/30/README.md). Here, evals are the contract with the customer. After this course, the track is complete, and its result is a portfolio piece: the first version of the [supplier contract and rate extractor](https://github.com/IcodeNet/icode-travel-supplier-extractor), project 4 in iCode's holiday and travel portfolio, with the documents of two engagements that show how it was found, agreed, built, accepted and handed over.

**What it costs: nothing.** No step needs an API key. Module 4's extraction is tested on recorded model replies, played back offline, as in course 2. A step that *can* use a paid key, for a learner who wants to see a real provider answer, is marked **paid-optional**: its lesson says what a call costs, its tests still run without a key, and it reads the key from the environment, never from a file in the repository.

**Try a real model for free (optional).** [Ollama](https://ollama.com/download) is a free program that runs open models on your own computer. No test needs it. To try Module 4's extraction on a real model at no cost, install it, then run `npm run local-model` in the `course` folder: it checks that Ollama runs, starts it if it is installed and stopped, and downloads the course's model, llama3.2 (about 2 GB, once). If Ollama is missing, it prints how to install it, and installs nothing itself.

**A step.** Each step is a folder with a lesson (this page), a starter (`problem/`, shown as **Starter**), tests and a reference solution (`solution/`, shown as **Solution**). You edit your own copy of the starter in **Your code**, and the tests run with **Run tests**. A starter fails with `Not implemented: <function>` until you write the function. The tests are the specification: read them before you write code. [Step 0.1 of course 1](https://github.com/IcodeNet/icode-course-fde-python/blob/main/course/exercises/01/README.md) explains the workshop's buttons in full.

## Check questions

```question
id: stated-or-real
prompt: The sponsor asks for "an AI that loads the rates from our supplier contracts". In week one you find that the contracts team loses most time, and most money, on release dates and cancellation terms. Which is the real problem?
options:
  - Loading the rates, because that is what the sponsor asked for and pays for
  - Release dates and cancellation terms retyped by hand, because that is what costs the customer time and money
  - Neither, because the team should stop retyping and use the booking system
answer: Release dates and cancellation terms retyped by hand, because that is what costs the customer time and money
explanation: >-
  The request is the stated problem: a starting point, not the target. Discovery finds where the time and the money
  go. The sponsor still decides, and Module 1 shows how to bring the evidence to them, so that the brief they sign
  names the real problem.
```

```question
id: scope-or-criteria
prompt: Which document says how everyone will know that the extractor works?
options:
  - The scope of work, because it lists what is built
  - The success criteria, written as evals the customer signs, because they say what a correct result is and how it is scored
  - The executive demo, because the sponsor sees it working
answer: The success criteria, written as evals the customer signs, because they say what a correct result is and how it is scored
explanation: >-
  The scope says what is built and what is not. The success criteria say what must be true, and the evals check it
  automatically against agreed answers. The demo shows the result to the people who decide; it does not define it.
```

```question
id: launch-or-adoption
prompt: The extractor goes live for the contracts team on 1 March. What does that date tell the sponsor?
options:
  - That the engagement succeeded, because the system is live
  - Only that it launched; adoption is whether the team uses it, comes back to it and relies on it
answer: Only that it launched; adoption is whether the team uses it, comes back to it and relies on it
explanation: >-
  A system can be live and unused. Adoption is measured from the system's own log: who was meant to use it, who
  tried it, who came back, and who accepts its output without redoing the work. Module 5 builds that funnel.
```

```question
id: wrong-signer
prompt: The contracts lead signs off the scope of work. Is the scope stage done?
options:
  - Yes, because someone at the customer has agreed it
  - No, because the scope of work is the sponsor's to agree, and a sign-off by another role does not count
answer: No, because the scope of work is the sponsor's to agree, and a sign-off by another role does not count
explanation: >-
  Each document has an owner: the person who can be held to it. The contracts lead knows the work, and the sponsor
  decides what is paid for. If the sponsor never agreed the scope, everything built on it is at risk. This step's code
  checks it.
```

```question
id: handover-or-pattern
prompt: In your own words, how is the handover pack different from the reusable pattern?
answer: >-
  The handover pack is for this customer's team: it lets them run, change and fix this system without me. The
  pattern is for the next team at another customer: it describes the problem, the design and the traps in general,
  with a starter kit, so they do not start from nothing.
explanation: >-
  One is specific and operational, the other general and reusable. An engagement that ends with only a handover
  helps one customer; one that also leaves a pattern helps the next ones. Modules 6 and 7 build each.
```

## Hands-on

Before the lessons, put the course's map into code. `main.py` holds `STAGES`, the seven stages above in order, each with its artefact and the role that signs it off, and two Pydantic models: an `Artefact` (which stage it belongs to, and who signed it off, or `None`) and an `Engagement` (the customer and its artefacts, in any order). `engagement.json` is where acme-travel's engagement stands today. Write three functions, and read `test_main.py` first:

- `done_stages(record)` returns the stages that are done, in order. A stage is done when one of its artefacts is signed off by the stage's own signer. Counting stops at the first stage that is not done, so a signed eval specification does not count while the scope of work is open.
- `next_action(record)` says in one sentence what to do next, for the first stage that is not done: write its artefact, or ask its signer to sign it off. When the only sign-offs are by other roles, it says so: a sign-off by the contracts lead does not count for the sponsor's document.
- `out_of_order(record)` warns about every later stage that already has an artefact while an earlier stage is open. Work that runs ahead is not forbidden, and it may need to be redone, so the warning says what to check again.

Press **Run tests**. Red at the start is normal. The last test, `test_this_computer_is_ready`, asks the real packages in the course's environment: if it still fails once the others pass, its message says what to fix.

**Then run it.** Leave the terminal that runs `npm start` open. Open a second one, go to the `course` folder in it, and run:

```sh
source .venv/bin/activate
cd .workshop/tracks/python/playgrounds/01   # this step's folder: 01 is step 0.1
python main.py
```

On Windows, activate with `.venv\Scripts\activate`. It says what is done at acme-travel, what comes next, and which piece of work has run ahead of the scope of work. `npm run doctor` checks the same packages from the workshop's side, and says whether Ollama is running.

## Recap and next

You know the goal of the course, its main terms and how they differ, the seven stages of an engagement and who signs each one off, where the course sits at the end of the track, and that it costs nothing. **Next:** step 0.2, a prototype that does exactly what the sponsor asked for, scored twice: once against the request, and once against what the contracts team needs.
