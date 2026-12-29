# The field engagement (capstone)

- **Goal:** run a whole forward deployed engagement for a customer, from the first interview to handover, with every document checked by tests.
- **What we build:** the [supplier contract and rate extractor](https://github.com/IcodeNet/icode-travel-supplier-extractor) for acme-travel, an invented tour operator, with the discovery brief, scope, evals, demo, handover and pattern around it.
- **Why:** tour operators lose money on contract terms typed by hand, and at the end you can show an employer or a customer a working extractor and the evidence of how it was found, agreed, built and handed over.

A forward deployed engineer is handed a request: "an AI that loads the rates from our supplier contracts". The request is rarely the real problem. A prototype built straight from it can do exactly what was asked, score 100% in the demo, and get one contract in six right for the people who have to use it. This course teaches the field work around the engineering: finding the real problem, agreeing what is built and how everyone will know it works, building a thin first version, winning the decision to roll it out, handing it over, and leaving a pattern for the next team.

**The goal:** run a whole forward deployed engagement for a customer, with every document in it checked by tests. You write a discovery brief that separates the stated problem from the real one, a scope of work, success criteria written as evals that the customer signs, a thin build of a supplier contract and rate extractor made from the earlier courses' parts, an executive demo script with an adoption number, a handover pack the customer's team runs without you, and a reusable pattern. The capstone runs the engagement again, for a second customer, with your pattern.

**What you build:** the first version of the [supplier contract and rate extractor](https://github.com/IcodeNet/icode-travel-supplier-extractor), project 4 in iCode's holiday and travel portfolio: it reads invented supplier contracts, proposes catalogue rows with every rate, season, release period and cancellation term checked by rules in code, sends anything doubtful to a person, and is scored on every change by a golden set the customer signed. Around it, the full set of engagement documents for two invented customers, each with a fixed structure that a test checks, as a hiring manager would want to see them.

**Who it is for:** people who have finished courses 1 to 7 of the forward deployed AI engineer track, or who have the same skills. Courses 1 and 2 are [Production Python for AI engineers](https://github.com/IcodeNet/icode-course-fde-python) and [Calling frontier models in production](https://github.com/IcodeNet/icode-course-fde-models); courses 3 to 7 are [MCP servers and agent skills for customer systems](https://github.com/IcodeNet/icode-course-fde-agents), [Retrieval in the enterprise](https://github.com/IcodeNet/icode-course-fde-retrieval), [Eval gates and production monitoring](https://github.com/IcodeNet/icode-course-fde-evals), [Data pipelines for AI](https://github.com/IcodeNet/icode-course-fde-data) and [Ship it in the customer's environment](https://github.com/IcodeNet/icode-course-fde-ship). Each course's home page shows which of its modules are ready. Each module names the course it builds on and links back to it rather than teaching it again.

**Free and offline.** There is no account, no API key and no charge. The tests run offline and give the same answer every time; when Module 4 calls a model, the model is played by recorded replies, as in course 2, and CI never calls a provider. Trying a real model is optional: free with Ollama on your own computer, or with your own key in a step marked **paid-optional**. Every example follows acme-travel, an invented tour operator that sells holidays on Rhodes, and its invented suppliers: every person, contract, price and message is made up. `npm run setup` installs the packages the lessons use into the course's own Python environment, at the versions pinned in [`pyproject.toml`](pyproject.toml) and [`requirements.lock`](requirements.lock).

Every lesson connects a concept, the theory with links to sources, check questions with explained answers, and a task with tests, in [Icode Workshop](https://github.com/IcodeNet/Icode-workshop), the course engine. The plan of the whole course is [`docs/course-plan.md`](docs/course-plan.md).

## The lessons

| # | Lesson | The idea | You build | Status |
|---|---|---|---|---|
| 0.1 | Start here | The goal, the main terms and the path; the seven stages of an engagement, each with one document and the role that signs it off | A check of where an engagement stands: the stages done, the next action, and the work that has run ahead of an open stage | Written |
| 0.2 | Two scores for one prototype | A prototype built from the sponsor's sentence scores 100% on the request and 17% on what the contracts team needs | Both scores, and a finding in plain words for every wrong, missing or guessed value | Written |
| 0.3 | Recap | What Module 0 solved | | Written |
| 1.1 | Interview notes as evidence | Ask about the last time it happened; events kept apart from opinions; roles, not names | Checks on the week's notes, and each role's events against its opinions | Written |
| 1.2 | The workflow as it really happens | The work on one contract, step by step, with minutes and shares | A baseline of hours a week, every field typed by hand, and the gaps against the process document | Written |
| 1.3 | The data on a bad day | How often each trap turns up in a sample of this season's contracts | A profile of 40 contracts and a report in whole percentages | Written |
| 1.4 | The discovery brief | One page for the sponsor: the stated and the real problem, with every line citing its evidence | The checks on a brief, and acme-travel's discovery brief | Written |
| 1.5 | Recap | What Module 1 solved | | Written |
| 2.1 | In scope, out of scope, assumptions | What is built, each item traced to the real problem; what is not; what is assumed, and by whom | The checks on a scope, and acme-travel's scope of work | Written |
| 2.2 | Risks, data protection and who approves | Risks scored, owned and mitigated; every place the contracts' data goes | A risk register and a data map checked by code, and the questions for the data protection officer | Written |
| 2.3 | Milestones, acceptance and change control | Thin slices accepted by named criteria, estimates as ranges, and a scope that changes only as a new version | Milestone checks, the plan's estimate, and change requests applied with a fresh sign-off | Written |
| 2.4 | Recap | What Module 2 solved | | Written |
| 3.1 | From "accurate" to criteria you can measure | Each criterion names its measure, its fields and the event it answers; the costly fields are critical | The checks on acme-travel's criteria | Written |
| 3.2 | The golden set and the specification the customer signs | Agreed readings of 30 contracts, every trap covered, critical cases, a pass mark and a signature | The checks on the evaluation specification | Written |
| 3.3 | The scorer the build is judged by | A gate that blocks on any critical case, whatever the average | The gate and its report, run on build v0.3 | Written |
| 3.4 | Recap | What Module 3 solved | | Written |
| 4.1 | The extractor's contract | A model's reply is data from outside: money as text into `Decimal`, ISO dates only, values in range, the rate basis kept; what does not fit is empty and flagged | The strict reading of a reply into contract terms | Written |
| 4.2 | Extraction on recorded replies | One call per contract, the stop reason read first, one repair at most, a person for the rest; free and offline on recorded replies | The extraction, tested on refusals, cut-off and chatty replies and an overloaded service | Written |
| 4.3 | Rules in code, and a person for the rest | Checks no reading can make: season order, a rate per person with no occupancy, the supplier's currency; every row waits for a person | The rules, the unit rate and the review queue, riskiest first | Written |
| 4.4 | Into the catalogue | Approved rows loaded all or none, safe to repeat, after a diff the contracts lead reads | The catalogue load into SQLite and its diff | Written |
| 4.5 | The gate on every change | The whole build scored by the signed specification; only the contracts lead accepts it, on its gate report | Build v0.4, its gate report and its acceptance | Written |
| 4.6 | Recap | What Module 4 solved | | Written |
| 5.1 | The demo script | Outcome and today's gate score first, a live case the customer chose, one failure on purpose, the adoption measure and one decision, in twenty minutes | The checks on a demo script, and acme-travel's demo script | Written |
| 5.2 | The adoption funnel from the usage log | Intended, tried, came back, relied on it: adoption read from the log the build writes | The funnel, its biggest drop, and the hours saved against step 1.2's baseline | Written |
| 5.3 | The one-page executive summary | One page the sponsor forwards: every number from the evidence, with its source | The summary generated from the evidence, and the checks on any version of it | Written |
| 5.4 | Recap | What Module 5 solved | | Written |
| 6.1 | The handover pack, checked like code | Everything acme-travel's team needs to run, change and fix the extractor, kept beside the code, owned at acme-travel | The checks on a handover pack, and acme-travel's pack | Written |
| 6.2 | A runbook entry for every alert | Alerts read from the service's own code, and the runbook checked against them both ways | The alerts read with `ast`, and the runbook's gaps | Written |
| 6.3 | Decision records and the shadow week | What each choice gave up, and five days in which each alert's owner answers it while the engineer watches | The checks on the records and the shadow week, and the service owner's acceptance | Written |
| 6.4 | Recap | What Module 6 solved | | Written |
| 7.1 | From one engagement to a pattern | The engagement's lesson for a stranger: problem, context, design, traps, evidence and a template, reviewed by the practice lead | The checks on a pattern, and the extractor's pattern | Written |
| 7.2 | A starter kit for the next engagement | The next engagement's folder made in code: every starter, the new customer's names, nothing over anyone's work | The kit that makes acme-excursions' folder | Written |
| 7.3 | Needs that keep coming back | Needs counted across three engagements, events only and once per customer | The counts and the one-page report for the product team | Written |
| 7.4 | Recap | What Module 7 solved | | Written |
| 8.1 | Discovery with the starter kit | The engagement again, for acme-excursions, whose contracts price by age band; step 1.4's rules, less guidance | The traps' shares and the brief's checks, and acme-excursions' brief | Written |
| 8.2 | Scope and success criteria | Steps 2.1 and 3.2 again: a scope and a signed specification whose readings hold age bands | The specification's checks, and acme-excursions' scope | Written |
| 8.3 | The build, adapted | Bands read strictly, a party priced in code, the gate run on the JSON of recorded replies | The adapted reading and a party's price | Written |
| 8.4 | Demo, handover and the pattern updated | What the second engagement taught, put back into the pattern | The pattern's changes and their checks, and the updated pattern | Written |
| 8.5 | Recap | What Module 8 solved, and an optional, untested stretch on any portfolio project | | Written |

The # column is the step number that the workshop shows: the module, a dot, and the step's place in the module.

## Where this course fits

It is course 8, the last, of the **forward deployed AI engineer** track. A forward deployed engineer works inside a customer's organisation: they find the problem, build a working AI system, take it into production and stay until the customer's team has adopted it.

1. [Production Python for AI engineers](https://github.com/IcodeNet/icode-course-fde-python): the engineering under every AI system.
2. [Calling frontier models in production](https://github.com/IcodeNet/icode-course-fde-models): calling hosted models safely.
3. [MCP servers and agent skills for customer systems](https://github.com/IcodeNet/icode-course-fde-agents).
4. [Retrieval in the enterprise](https://github.com/IcodeNet/icode-course-fde-retrieval).
5. [Eval gates and production monitoring](https://github.com/IcodeNet/icode-course-fde-evals).
6. [Data pipelines for AI](https://github.com/IcodeNet/icode-course-fde-data).
7. [Ship it in the customer's environment](https://github.com/IcodeNet/icode-course-fde-ship).
8. **This course:** the engagement that the engineering serves. Its result is a portfolio piece: [the extractor](https://github.com/IcodeNet/icode-travel-supplier-extractor) and the documents that show how it was found, agreed, built, accepted and handed over.

[AI Agents and Evals](https://github.com/IcodeNet/icode-course-agents-evals) teaches golden sets and metrics; this course uses them as the contract with the customer.

## What you need

- **Python 3.12 or later**, from [python.org](https://www.python.org/downloads/).
- **Node.js 22.13 or later**, with npm. You write Python; Node.js runs Icode Workshop.
- **Git.**
- **Optional: [Ollama](https://ollama.com/download)**, to try Module 4's extraction on a real model for free. `npm run local-model` checks it and prepares the course's model. No test needs it.

## Start

```sh
git clone https://github.com/IcodeNet/icode-course-fde-capstone.git
cd icode-course-fde-capstone/course
npm run help     # shows the set-up step by step; it only looks, so run it whenever you are unsure
npm run setup    # installs the course engine and a private Python environment in course/.venv
npm run doctor   # checks the engine, Node.js, Python, the packages, and whether Ollama runs (optional)
npm start        # opens the workshop at http://127.0.0.1:5173
```

Run every `npm` command in the `course` folder. `npm run setup` installs the exact package versions from `requirements.lock` into a virtual environment, a private folder of Python packages, so nothing is installed system-wide. It then checks that the installed versions are the ones the lock pins (`icode/lock_check.py`); pip checks a package's hash, its fingerprint in the lock, only when it downloads it, so to reinstall everything from the lock, delete `course/.venv` and run `npm run setup` again.

Pick a lesson, edit **Your code**, then choose **Run tests**. Your work is saved in `course/.workshop/`, which git ignores. **Reset your code to the starter** brings the starter back and keeps a backup.

Each lesson has commands to run yourself, in the step's own folder:

```sh
cd course
source .venv/bin/activate                          # Windows: .venv\Scripts\activate
cd .workshop/tracks/python/playgrounds/02          # the step's folder: 02 for step 0.2
python main.py
```

The folder is the step's ID; [`docs/authoring.md`](docs/authoring.md#reserved-ids) lists every ID with its step number.

### Run it in the cloud (GitHub Codespaces)

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/IcodeNet/icode-course-fde-capstone)

The dev container comes with Node.js 22, Python 3.12 and Git. When the codespace is created it runs `cd course && npm run setup`; each time a client attaches, the workshop starts and opens in a browser tab (port 5173). Keep the forwarded ports private, the default. A codespace runs under your own GitHub account and uses its monthly allowance ([how Codespaces use is measured](https://docs.github.com/en/billing/concepts/product-billing/github-codespaces)). Stop it when you take a break. Your progress in `course/.workshop/` lives in the codespace, not in git, so pushing does not save it, and deleting the codespace deletes your progress. Before you delete it, download that folder or copy the files you want to keep.

## Course commands

From `course/`:

| Command | What it does |
|---|---|
| `npm run help` | A set-up tutorial in the terminal: shows what is done, explains each step and gives the next command. It changes nothing |
| `npm run setup` | Installs the engine and the Python environment, with Pydantic, packaging, pytest, uv, ruff and mypy |
| `npm run doctor` | Checks the engine, Node.js, Python, the packages and the uv, ruff and mypy commands, and says whether Ollama runs |
| `npm run local-model` | Optional: checks Ollama, starts it, and downloads the course's free model, llama3.2. It installs no program itself |
| `npm start` | Starts the workshop |
| `npm run validate` | Checks the course structure and the check questions |
| `npm run typecheck` | mypy in strict mode on each solution's code, then `ruff check` and `ruff format --check` |
| `npm test` | Checks that every starter fails, every solution passes, and the learner journey works. Each step runs within its own time limit, the one a learner gets: 15 seconds, or the `testTimeoutSeconds` in its `lab.json` |
| `npm run test:tools` | Unit tests for the course's runner scripts, then the repository's own tests |
| `npm run test:browser` | The learner journey in the real workshop, in a headless browser (`npx playwright install chromium` once first) |
| `npm run certificate -- --name "Your name"` | Issues a certificate once every coding task passes |

The repository's own tests, in [`tests/`](tests/), check that the pins agree, that every step has the same tests and given files in its starter and solution, that every customer and supplier in the data is invented, that no file holds anything that looks like a key, and that each lesson's tests catch the bugs planted in copies of its solution.

## Continuous integration

[`.github/workflows/ci.yml`](.github/workflows/ci.yml) runs on every push and pull request: the link checker's unit tests and a JSON check of the manifests (`verify`), then set-up, the doctor, `typecheck`, the tooling and repository tests, `validate`, the engine acceptance and the browser acceptance (`course`). No step needs provider access, an API key or Ollama. Set-up and the browser install (`npx playwright install --with-deps chromium`) download packages, so they need the network; the tests after them do not. [`.github/workflows/links.yml`](.github/workflows/links.yml) checks external links in changed Markdown files on pull requests, and every link every night.

## Reporting a problem

In the workshop, the flag in each step header (**Report a problem with this step**) opens a new issue with the step and versions filled in. You can also open one from [Issues](https://github.com/IcodeNet/icode-course-fde-capstone/issues/new/choose). Never include keys, tokens or personal data.

## Licence

[MIT](LICENSE), copyright iCode.net Limited.
