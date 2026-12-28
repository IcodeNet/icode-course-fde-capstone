A forward deployed engineer is handed a request, and the request is rarely the real problem. This course is the field work around the engineering: finding the real problem, agreeing what is built and how everyone will know it works, building a thin first version, winning the decision to roll it out, handing it over and leaving a pattern for the next team. It follows acme-travel, an invented tour operator, and checks every document of the engagement with tests, offline and at no cost.

**The goal.** Run a whole engagement for a customer, from the first interview to handover, with every document checked by tests. What we build is the [supplier contract and rate extractor](https://github.com/IcodeNet/icode-travel-supplier-extractor), with its discovery brief, scope of work, signed evals, executive demo, handover pack and reusable pattern. Then a second customer: its brief, scope, signed evals, adapted build and updated pattern checked by tests, and its demo script and handover README checked with your own code of steps 5.1 and 6.1, adapted as step 8.4 says. Why: tour operators lose money on contract terms typed by hand, and at the end you can show an employer or a customer the working system and how it was found, agreed and handed over.

**The main terms.**

| Term | The question it answers |
|---|---|
| Stated problem and real problem | What were we asked for, and what is actually costing the customer? |
| Discovery | How do we find the real problem before building anything? |
| Scope of work | What is built, what is not, and how is it accepted? |
| Success criteria and evals | How will everyone know it works, scored by a computer? |
| Thin build | What is the narrowest version that works from start to end? |
| Executive demo and adoption | Will the people who decide say yes, and do the people it is for use it? |
| Handover | Can the customer's team run it without us? |
| Reusable pattern | Can the next team, at the next customer, start from what we learned? |
| Sign-off | Who has agreed each document, and does their role own it? |

**Where this course fits.** It is course 8, the last, of the forward deployed AI engineer track. Courses 1 to 7 come before it: [Production Python for AI engineers](https://github.com/IcodeNet/icode-course-fde-python) and [Calling frontier models in production](https://github.com/IcodeNet/icode-course-fde-models) are written, and courses 3 to 7, [MCP servers and agent skills for customer systems](https://github.com/IcodeNet/icode-course-fde-agents), [Retrieval in the enterprise](https://github.com/IcodeNet/icode-course-fde-retrieval), [Eval gates and production monitoring](https://github.com/IcodeNet/icode-course-fde-evals), [Data pipelines for AI](https://github.com/IcodeNet/icode-course-fde-data) and [Ship it in the customer's environment](https://github.com/IcodeNet/icode-course-fde-ship), are coming soon; course 5's Modules 0 to 3 are written already. Its result is a portfolio piece: the first version of the [supplier contract and rate extractor](https://github.com/IcodeNet/icode-travel-supplier-extractor), project 4 in iCode's holiday and travel portfolio, with the documents that show how it was found, agreed, built and handed over.

**What is ready:** Module 0, the opening, the stages of an engagement, and one prototype with two scores; Module 1, discovery: checked interview notes, the workflow and its baseline, the data on a bad day, and the discovery brief; Module 2, the scope of work: in and out of scope, risks and the data map, milestones and change control; Module 3, success criteria written as evals: measurable criteria, a signed golden set and the gate; and Module 4, the thin build: the strict reading of a reply, extraction on recorded replies, rules in code with a review queue, the catalogue load, and the gate report the contracts lead accepts; and Module 5, the executive demo and the adoption number: a checked demo script, the adoption funnel from the usage log, and the one-page executive summary; and Module 6, handover: the handover pack checked like code, a runbook entry for every alert, decision records and the shadow week; and Module 7, the reusable pattern: a pattern for the next team, a starter kit in code, and the needs that keep coming back; and Module 8, the capstone: the engagement again for acme-excursions, with the starter kit and less guidance, ending with the pattern updated.

**Before you start:** for Module 0 you need course 1, or the same skills (later modules build on courses 2 to 7), and Python 3.12 or later from [python.org](https://www.python.org/downloads/) (`python3 --version` checks it). `npm run setup` installs Pydantic and the course's tools into its own environment, and `npm run doctor` checks them. No API key is needed. Step 0.1, **Start here**, explains everything in full.

**Optional, free: a real model on your computer.** [Ollama](https://ollama.com/download) runs open models locally. No test needs it; Module 4 uses it to try the extraction on a real model for free. `npm run local-model` checks it, starts it, and downloads the course's model, llama3.2; if Ollama is missing, it says how to install it.

**Not sure what is set up?** Run `npm run help` in the `course` folder. It shows what is done, explains each step and gives the next command. It changes nothing.

**New to Icode Workshop?** Watch the [short video](https://cdn.jsdelivr.net/gh/IcodeNet/Icode-workshop@bd0797be1fec09676fd2e42664b6fc4026d1062d/docs/video/workshop-how-it-works-90s.mp4) (1 minute 24 seconds).
