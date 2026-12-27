"""Each lesson's tests catch the mistakes a learner is likely to make.

Every case copies a step's solution, plants one bug in its main.py, runs the step's own tests on the copy and expects
them to fail on a check of their own. A planted bug that the tests do not catch is a gap in the specification.
"""

import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

EXERCISES = Path(__file__).resolve().parents[1] / "course" / "exercises"
# A line of pytest's report for a test that failed on its own check (an assert, pytest.fail or pytest.raises), not
# on an exception from the code: "E   assert ...", "E   AssertionError: ..." or "E   Failed: ...".
CAUGHT = re.compile(r"^E\s+(assert\b|AssertionError\b|Failed:)", re.MULTILINE)

# (step, what the bug is, text in the solution's main.py, the text that replaces it)
PLANTED = [
    (
        "01",
        "a sign-off by any role counts",
        "if not any(a.stage == stage.name and a.signed_off_by == stage.signer for a in record.artefacts):",
        "if not any(a.stage == stage.name and a.signed_off_by is not None for a in record.artefacts):",
    ),
    (
        "01",
        "counting goes on past the first gap",
        "            break\n        done.append(stage.name)",
        "            continue\n        done.append(stage.name)",
    ),
    (
        "01",
        "an artefact that exists counts as done",
        "if not any(a.stage == stage.name and a.signed_off_by == stage.signer for a in record.artefacts):",
        "if not any(a.stage == stage.name for a in record.artefacts):",
    ),
    (
        "01",
        "the wrong signer is not named",
        '    if not others:\n        return ask + "."',
        '    if others or not others:\n        return ask + "."',
    ),
    (
        "01",
        "other roles are not sorted",
        "others = sorted({a.signed_off_by for a in mine if a.signed_off_by is not None})",
        "others = list(dict.fromkeys(a.signed_off_by for a in mine if a.signed_off_by is not None))",
    ),
    (
        "01",
        "the open stage is warned about itself",
        "later = STAGES[len(done) + 1 :]",
        "later = STAGES[len(done) :]",
    ),
    (
        "01",
        "a later stage is warned about once per artefact",
        "        for stage in later\n        if stage.name in written\n    ]",
        "        for stage in later\n        for a in record.artefacts\n        if a.stage == stage.name\n    ]",
    ),
    (
        "02",
        "a wrong rate is counted as not meeting the request",
        "rated = {output.contract_id for output in outputs if output.terms.nightly_rate is not None}",
        "rated = {o.contract_id for o in outputs for c in contracts if o.terms.nightly_rate == c.agreed.nightly_rate}",
    ),
    (
        "02",
        "an output for another contract is counted",
        "return sum(contract.id in rated for contract in contracts) / len(contracts)",
        "return min(1.0, len(rated) / len(contracts))",
    ),
    (
        "02",
        "a guess for a field the contract does not state passes",
        '        if found is not None:\n            return f"{label}: not in the contract, but',
        '        if found is not None and False:\n            return f"{label}: not in the contract, but',
    ),
    (
        "02",
        "a gap that is not flagged passes",
        '        if field not in output.flagged:\n            return f"{label}: not in the contract, and not flagged',
        '        if False:\n            return f"{label}: not in the contract, and not flagged',
    ),
    (
        "02",
        "a stated field that is flagged counts as right",
        '        if field in output.flagged:\n            return f"{label}: flagged for a person;',
        "        if field in output.flagged:\n            return None\n"
        '            return f"{label}: flagged for a person;',
    ),
    (
        "02",
        "a right value that is flagged passes",
        '    if field in output.flagged:\n        return f"{label}: {show(found)}, the agreed reading,',
        '    if False:\n        return f"{label}: {show(found)}, the agreed reading,',
    ),
    (
        "02",
        "money compared as text",
        "    if found != agreed:",
        "    if str(found) != str(agreed):",
    ),
    (
        "02",
        "a contract with no output is skipped",
        '            problems.append(f"{contract.id}: no output from the prototype")\n',
        "",
    ),
    (
        "02",
        "findings sorted by contract id, not in the given order",
        "    for contract in contracts:\n        output = by_id.get(contract.id)\n"
        "        if output is None:\n            problems",
        "    for contract in sorted(contracts, key=lambda c: c.id):\n        output = by_id.get(contract.id)\n"
        "        if output is None:\n            problems",
    ),
    (
        "02",
        "the needed score counts contracts with an output",
        "        if output is not None and all(field_problem(contract, output, field) is None"
        " for field in NEEDED_FIELDS):",
        "        if output is not None:",
    ),
    (
        "10",
        "an event exactly thirty days old counts as old",
        "elif days > RECENT_DAYS:",
        "elif days >= RECENT_DAYS:",
    ),
    (
        "10",
        "an event after the interview is not flagged",
        "if days < 0:",
        "if days < -1000:",
    ),
    (
        "10",
        "ids are checked within one interview only",
        "        if interview.role not in stakeholders:",
        "        seen = set()\n        if interview.role not in stakeholders:",
    ),
    (
        "10",
        "only email addresses count as contact details",
        "if CONTACT.search(note.quote):",
        'if "@" in note.quote:',
    ),
    (
        "10",
        "a role's interviews are not added together",
        "events, opinions = counts.get(interview.role, (0, 0))",
        "events, opinions = 0, 0",
    ),
    (
        "10",
        "a role with no notes counts as opinion only",
        "if events == 0 and opinions > 0]",
        "if events == 0]",
    ),
    (
        "12",
        "the share is ignored",
        "step.minutes * step.share for step in steps",
        "step.minutes for step in steps",
    ),
    (
        "12",
        "hours are rounded down",
        "rounding=ROUND_HALF_UP",
        "rounding='ROUND_DOWN'",
    ),
    (
        "12",
        "hours are rounded with round(), which rounds a half to even",
        'return hours.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)',
        "return Decimal(str(round(float(hours), 1)))",
    ),
    (
        "12",
        "fields are in the order first typed",
        "return {field: found[field] for field in known + others}",
        "return found",
    ),
    (
        "12",
        "documented steps nobody does are missed",
        "for name in workflow.documented if name not in seen]",
        "for name in workflow.documented if name not in seen and False]",
    ),
    (
        "14",
        "a currency code inside a word counts",
        "if not CURRENCY.search(text):",
        'if not re.search("GBP|EUR|£|€", text):',
    ),
    (
        "14",
        "missing cancellation terms are also prose",
        "    elif not CANCELLATION_LABEL.search(text):",
        "    if not CANCELLATION_LABEL.search(text):",
    ),
    (
        "14",
        "ties are sorted by name",
        "key=lambda trap: -counts[trap]",
        "key=lambda trap: (-counts[trap], trap)",
    ),
    (
        "14",
        "the clean count is worked out from the trap counts",
        "clean = sum(not traps_in(contract.text) for contract in contracts)",
        "clean = max(0, total - sum(counts.values()))",
    ),
    (
        "16",
        "a citation repeated in a line is kept twice",
        "if name and name not in ids:",
        "if name:",
    ),
    (
        "16",
        "a real problem resting on opinions passes",
        'notes[name].kind == "event" for name in ids)',
        'notes[name].kind in ("event", "opinion") for name in ids)',
    ),
    (
        "16",
        "a repeat of the request is compared as written",
        'if " ".join(words(line) for line in lines) == " ".join(words(line) for line in stated_lines):',
        "if lines == stated_lines:",
    ),
    (
        "16",
        "the owner is matched in any case",
        'role = lines[0].removeprefix("- ").strip()',
        'role = lines[0].removeprefix("- ").strip().lower()',
    ),
    (
        "16",
        "one observed event anywhere covers every real problem line",
        'not any(name in notes and notes[name].kind == "event" for name in ids)',
        'not any(n in notes and notes[n].kind == "event" for x in lines for n in cited_ids(x))',
    ),
    (
        "16",
        "the workflow need not cite the workflow map",
        'if section == "Workflow" and "workflow" not in cited:',
        "if False:",
    ),
    (
        "16",
        "the data need not cite the sample",
        'if section == "Data" and "sample" not in cited:',
        "if False:",
    ),
    (
        "16",
        "a citation that is not evidence passes",
        "                if name not in evidence:",
        "                if False:",
    ),
    (
        "16",
        "a line of one or two words passes",
        "< MIN_WORDS:",
        "< 1:",
    ),
    (
        "16",
        "any role on the map may own the brief",
        "            elif role not in RESULT_OWNERS:",
        "            elif False:",
    ),
    (
        "16",
        "a real problem citing only the stated problem's notes passes",
        "if cited <= {name for line in stated_lines for name in cited_ids(line)}:",
        "if not cited:",
    ),
    (
        "16",
        "lines are numbered from zero",
        "for number, line in enumerate(lines, start=1):",
        "for number, line in enumerate(lines):",
    ),
    (
        "20",
        "the confirmer keeps its spaces",
        "return found[1].strip() if found else None",
        "return found[1] if found else None",
    ),
    (
        "20",
        "an id used twice passes",
        "            if item in seen:",
        "            if False:",
    ),
    (
        "20",
        "a short item passes",
        '            if len(body(line).split()) < MIN_WORDS:\n                problems.append(f"{item}',
        '            if False:\n                problems.append(f"{item}',
    ),
    (
        "20",
        "any citation traces to the real problem",
        'if section == "In scope" and not set(cited_ids(line)) & evidence:',
        'if section == "In scope" and not cited_ids(line):',
    ),
    (
        "20",
        "any role may confirm an assumption",
        "confirmer(line) not in stakeholders",
        "confirmer(line) is None",
    ),
    (
        "20",
        "one exclusion is enough",
        'if section == "Out of scope" and len(lines) < 2:',
        'if section == "Out of scope" and len(lines) < 1:',
    ),
    (
        "20",
        "an item both in and out of scope passes",
        "            if overlap(words, other) >= ALIKE:",
        "            if False:",
    ),
    (
        "22",
        "any owner that is not empty passes",
        "        if risk.owner not in STAKEHOLDERS:",
        "        if not risk.owner:",
    ),
    (
        "22",
        "any citation counts as evidence",
        "        if not set(risk.cites) & EVIDENCE:",
        "        if not risk.cites:",
    ),
    (
        "22",
        "a high impact alone makes a risk high",
        'if level(risk.likelihood * risk.impact) == "high" and',
        "if risk.impact >= 4 and",
    ),
    (
        "22",
        "ties keep the register's order",
        "key=lambda risk: (-risk.likelihood * risk.impact, risk.id)",
        "key=lambda risk: -risk.likelihood * risk.impact",
    ),
    (
        "22",
        "our own systems count as another company",
        "            and flow.operator != OWN_COMPANY\n",
        "",
    ),
    (
        "22",
        "a signed agreement is ignored",
        "            and not flow.agreement\n",
        "",
    ),
    (
        "22",
        "questions are written for our own systems",
        "        if flow.contact_details and flow.operator != OWN_COMPANY:",
        "        if flow.contact_details:",
    ),
    (
        "24",
        "scope coverage is not checked",
        "for item in scope.items if item not in delivered]",
        "for item in scope.items if False]",
    ),
    (
        "24",
        "a wide range passes",
        "        elif high > WIDEST * low:",
        "        elif False:",
    ),
    (
        "24",
        "an estimate may start at zero days",
        "        if low < 1 or high < low:",
        "        if high < low:",
    ),
    (
        "24",
        "the sign-off is kept after a change",
        "signed_off_by=None,",
        "signed_off_by=scope.signed_off_by,",
    ),
    (
        "24",
        "the version does not go up",
        "version = scope.version + 1",
        "version = scope.version",
    ),
    (
        "24",
        "any reason will do",
        "    if len(change.reason.split()) < MIN_WORDS:",
        "    if not change.reason:",
    ),
    (
        "20",
        "only identical items count as the same",
        "if overlap(words, other) >= ALIKE:",
        "if overlap(words, other) >= 1:",
    ),
    (
        "22",
        "a risk of a word or two passes",
        "        if len(risk.risk.split()) < MIN_WORDS:",
        "        if False:",
    ),
    (
        "22",
        "anyone may own a risk to personal data",
        '        elif set(risk.cites) & set(PERSONAL_DATA_NOTES) and risk.owner != "data protection officer":',
        "        elif False:",
    ),
    (
        "22",
        "a region written in lower case counts as UK",
        "            and flow.region not in UK_AND_EU\n",
        "            and flow.region.upper() not in UK_AND_EU\n",
    ),
    (
        "24",
        "a milestone id used twice passes",
        "        if milestone.id in seen:",
        "        if False:",
    ),
    (
        "24",
        "a blank slice passes",
        "        if not milestone.slice.strip():",
        "        if not milestone.slice:",
    ),
    (
        "24",
        "an unused criterion passes",
        "for name in criteria if name not in used]",
        "for name in criteria if False]",
    ),
    (
        "24",
        "any id starting with S may be added",
        '        if not re.fullmatch(r"S\\d+", item):',
        '        if not item.startswith("S"):',
    ),
    (
        "24",
        "added text of a word or two passes",
        "        if len(text.split()) < MIN_WORDS:",
        "        if not text:",
    ),
    (
        "20",
        "a negation anywhere in the line is not checked",
        "and not NEGATION.search(rest) and not MADE_UP.search(rest)",
        "and not MADE_UP.search(rest)",
    ),
    (
        "20",
        "an allowed phrase such as never guess counts as a negation",
        '    rest = ALLOWED.sub(" ", text)',
        "    rest = text",
    ),
    (
        "20",
        "the agreement needs no confirmation by the data protection officer",
        'r"\\ba data processing agreement is in place\\b.*\\(confirmed by: data protection officer\\)",',
        'r"\\ba data processing agreement is in place\\b",',
    ),
    (
        "20",
        "any mention of approval counts",
        'r"\\ba person approves\\b.*\\bbefore\\b"',
        'r"\\bapprov"',
    ),
    (
        "20",
        "any flag counts as flagged gaps",
        'r"\\bflag\\w*\\b.*\\b(missing|absent|gaps?)\\b"',
        'r"\\bflag"',
    ),
    (
        "20",
        "an Anything other than line counts",
        '\\b|anything other than"',
        '\\b"',
    ),
    (
        "20",
        "a line that says to use a default counts",
        "and not MADE_UP.search(rest)",
        "",
    ),
    (
        "30",
        "a vague word inside another word counts",
        'match = re.search(rf"(?<!\\w){pattern}(?!\\w)", text)',
        "match = re.search(pattern, text)",
    ),
    (
        "30",
        "vague words are matched in one case only",
        "    text = statement.lower()",
        "    text = statement",
    ),
    (
        "30",
        "an opinion counts as an observed event",
        'any(name in notes and notes[name].kind == "event" for name in criterion.cites)',
        "any(name in notes for name in criterion.cites)",
    ),
    (
        "30",
        "a costly field measured by a criterion that is not critical passes",
        'if c.kind == "exact_match" and c.critical for f in c.fields}',
        'if c.kind == "exact_match" for f in c.fields}',
    ),
    (
        "30",
        "a field flagged but never matched counts as measured",
        'measured = {f for c in criteria if c.kind == "exact_match" for f in c.fields}',
        "measured = {f for c in criteria for f in c.fields}",
    ),
    (
        "30",
        "a pass rate of a half is accepted",
        "not 0.5 < criterion.threshold <= 1",
        "not 0.5 <= criterion.threshold <= 1",
    ),
    (
        "32",
        "one case is enough for a trap",
        "        if coverage[trap] < MIN_PER_TRAP\n",
        "        if coverage[trap] < 1\n",
    ),
    (
        "32",
        "an empty reading without its trap passes",
        "            if trap not in case.traps and getattr(case.agreed, field) is None:",
        "            if False:",
    ),
    (
        "32",
        "any case may be critical",
        "        if case.critical and not set(case.traps) & set(COSTLY_TRAPS):",
        "        if False:",
    ),
    (
        "32",
        "any role may sign the specification",
        "    if spec.signed_off_by != SIGNER or spec.signed_on is None:",
        "    if spec.signed_off_by is None:",
    ),
    (
        "32",
        "a case id used twice passes",
        "        if case.id in seen:",
        "        if False:",
    ),
    (
        "34",
        "the average alone decides",
        "for case, fields in failures if case.critical and fields",
        "for case, fields in failures if False",
    ),
    (
        "34",
        "a run of another version is accepted",
        "    if run.spec_version != spec.version:",
        "    if False:",
    ),
    (
        "34",
        "a score at the pass mark fails",
        "Fraction(passed, total) < Fraction(str(spec.pass_mark))",
        "Fraction(passed, total) <= Fraction(str(spec.pass_mark))",
    ),
    (
        "34",
        "any signer is accepted",
        "    if spec.signed_off_by != SIGNER or spec.signed_on is None:",
        "    if spec.signed_off_by is None:",
    ),
    (
        "34",
        "a case with no output passes",
        '        return ["no output"]',
        "        return []",
    ),
    (
        "30",
        "a field listed twice passes",
        "if field in criterion.fields[:i]",
        "if False",
    ),
    (
        "32",
        "a trap listed twice passes",
        "if trap in case.traps[:i]",
        "if False",
    ),
    (
        "32",
        "a trap listed twice counts twice",
        "        for trap in set(case.traps):",
        "        for trap in case.traps:",
    ),
    (
        "32",
        "both cancellation traps may hold",
        "        if set(EXCLUSIVE) <= set(case.traps):",
        "        if False:",
    ),
    (
        "32",
        "cancellation terms in a sentence may have no agreed reading",
        "            if trap in case.traps and getattr(case.agreed, field) is None:",
        "            if False:",
    ),
    (
        "32",
        "a specification prepared in the future passes",
        "    if spec.prepared_on > TODAY:",
        "    if False:",
    ),
    (
        "32",
        "a specification signed in the future passes",
        "    if spec.signed_on is not None and spec.signed_on > TODAY:",
        "    if False:",
    ),
    (
        "32",
        "a specification signed before it was prepared passes",
        "    if spec.signed_on is not None and spec.signed_on < spec.prepared_on:",
        "    if False:",
    ),
    (
        "34",
        "an unsigned specification is accepted",
        "    if spec.signed_off_by != SIGNER or spec.signed_on is None:",
        "    if spec.signed_off_by:",
    ),
    (
        "34",
        "any pass mark is accepted",
        "    valid_mark = 0.5 < spec.pass_mark <= 1",
        "    valid_mark = True",
    ),
    (
        "34",
        "a specification with no critical case is accepted",
        "    if not any(case.critical for case in spec.cases):",
        "    if False:",
    ),
    (
        "34",
        "a run for another customer is accepted",
        "    if run.customer != spec.customer:",
        "    if False:",
    ),
    (
        "34",
        "an output given twice is accepted",
        'reasons += [f"the run gives {cid} twice" for i, cid in enumerate(given) if cid in given[:i]]',
        "reasons += []",
    ),
    (
        "34",
        "the last output for a case counts",
        "by_id.setdefault(output.case_id, output)",
        "by_id[output.case_id] = output",
    ),
    (
        "34",
        "the pass mark's percentage is cut off, not rounded",
        "mark = round(spec.pass_mark * 100)",
        "mark = int(spec.pass_mark * 100)",
    ),
    (
        "34",
        "the share is compared with the pass mark as floats",
        "Fraction(passed, total) < Fraction(str(spec.pass_mark))",
        "passed / total < spec.pass_mark",
    ),
    (
        "34",
        "a specification signed before it was prepared is accepted",
        "    if spec.signed_on is not None and spec.signed_on < spec.prepared_on:",
        "    if False:",
    ),
    (
        "34",
        "a specification dated after today is accepted",
        "    if spec.prepared_on > TODAY or (spec.signed_on is not None and spec.signed_on > TODAY):",
        "    if False:",
    ),
    (
        "34",
        "a case listed twice hides a critical failure",
        "failures = [(case, failed_fields(case, by_id.get(case.id))) for case in spec.cases]",
        "failures = list({c.id: (c, failed_fields(c, by_id.get(c.id))) for c in spec.cases}.values())",
    ),
    (
        "40",
        "money read from a float",
        'text = value.strip() if isinstance(value, str) else ""\n    if not MONEY',
        'text = str(value).strip() if isinstance(value, (str, float)) else ""\n    if not MONEY',
    ),
    (
        "40",
        "a zero price is read",
        "return amount if amount > 0 else None",
        "return amount if amount >= 0 else None",
    ),
    (
        "40",
        "day-first dates are read",
        "    if not ISO_DATE.fullmatch(text):\n        return None\n    try:",
        '    if "/" in text:\n        d, m, y = text.split("/")\n        return date(2000 + int(y), int(m), int(d))\n'
        "    if not ISO_DATE.fullmatch(text):\n        return None\n    try:",
    ),
    (
        "40",
        "a currency symbol is read as a currency",
        "currency=currency if currency in CURRENCIES else None,",
        'currency=currency if currency in CURRENCIES else ("GBP" if currency == "£" else None),',
    ),
    (
        "40",
        "cancellation with extra keys is read",
        'set(given) == {"free_until_days", "charge_percent"}',
        '{"free_until_days", "charge_percent"} <= set(given)',
    ),
    (
        "40",
        "the rate basis is not kept",
        'rate_basis=basis if basis in ("per_unit", "per_person") else None,',
        "rate_basis=None,",
    ),
    (
        "40",
        "an occupancy of zero is read",
        'occupancy=whole(data.get("occupancy"), 1, 20),',
        'occupancy=whole(data.get("occupancy"), 0, 20),',
    ),
    (
        "40",
        "flags only missing keys, not unreadable values",
        "flagged=tuple(field for field in FIELDS if getattr(reading, field) is None),",
        "flagged=tuple(field for field in FIELDS if data.get(field) is None),",
    ),
    (
        "42",
        "a refusal is repaired",
        '        if message.stop_reason == "refusal":\n            return person("the model refused")\n',
        '        if message.stop_reason == "refusal" and previous i'
        's not None:\n            return person("the model refused")\n',
    ),
    (
        "42",
        "a cut-off reply is read",
        '        if message.stop_reason == "max_tokens":\n           '
        ' return person("the reply was cut off at the token limit")\n',
        "",
    ),
    (
        "42",
        "the text is not checked to be an object",
        "        if isinstance(raw, dict):\n            return Extraction(",
        "        if raw is not None:\n            return Extraction(",
    ),
    (
        "42",
        "the repair is retried more than once",
        '        if previous is not None:\n            return person("the reply was not a JSON object, twice")\n',
        '        if calls >= 3:\n            return person("the reply was not a JSON object, twice")\n',
    ),
    (
        "42",
        "the service's status code is not named",
        'return person(f"the model service answered {error.status_code}")',
        'return person("the model service answered")',
    ),
    (
        "42",
        "only the first text block is read",
        'return "".join(block.text for block in message.content if block.type == "text").strip()',
        'return next((block.text for block in message.content if block.type == "text"), "").strip()',
    ),
    (
        "44",
        "a per-person rate is taken as the unit rate",
        '    if basis == "per_unit":\n        return rate\n',
        '    if basis in ("per_unit", "per_person") and occupancy is None:\n        return rate\n',
    ),
    (
        "44",
        "a rate with no basis is taken as per unit",
        "    if rate is None or basis is None:\n        return None",
        "    if rate is None:\n        return None\n    if basis is None:\n        return rate",
    ),
    (
        "44",
        "a season ending on its start day passes",
        "if end <= start:",
        "if end < start:",
    ),
    (
        "44",
        "a release period exactly the season's length passes",
        "reading.release_days >= (end - start).days",
        "reading.release_days > (end - start).days",
    ),
    (
        "44",
        "an unlisted supplier passes any currency",
        "    if reading.currency is not None and not paid_in:\n        found.app"
        'end(("currency", "the supplier is not on the supplier list"))\n    elif',
        "    if",
    ),
    (
        "44",
        "costly checks are not put first",
        "priority = 1 if fields & set(COSTLY_FIELDS) else 2 if fields else 3",
        "priority = 2 if fields else 3",
    ),
    (
        "44",
        "the queue is not sorted",
        "return sorted(items, key=lambda item: (item.priority, item.case_id))",
        "return items",
    ),
    (
        "44",
        "checks not in FIELDS order",
        "        found.sort(key=lambda check: FIELDS.index(check[0]))\n",
        "",
    ),
    (
        "46",
        "a row given twice is loaded",
        '            problems.append(f"{item.case_id}: given twice")\n',
        "            pass\n",
    ),
    (
        "46",
        "a row approved by any role is loaded",
        "        elif item.approved_by not in APPROVERS:",
        '        elif item.approved_by == "":',
    ),
    (
        "46",
        "an empty field is loaded",
        '                problems.append(f"{item.case_id}: {field} is empty")',
        "                pass",
    ),
    (
        "46",
        "the good rows are loaded when one is not ready",
        "    problems = not_ready(items)\n    if problems:\n        raise ValueError",
        "    items = [item for item in items if not not_ready([item])]\n    problems = not_ready(items)\n"
        "    if problems:\n        raise ValueError",
    ),
    (
        "46",
        "an unchanged row counts as changed",
        "            elif before == item.row:\n                unchanged += 1\n            else:",
        "            elif before is None:\n                unchanged += 1\n            else:",
    ),
    (
        "46",
        "the diff leaves out the old value",
        'lines.append(f"{item.case_id} {field}: {show(old)} -> {show(new)}")',
        'lines.append(f"{item.case_id} {field}: {show(new)}")',
    ),
    (
        "46",
        "the diff lists unchanged fields",
        "            if old != new:\n",
        "            if True:\n",
    ),
    (
        "48",
        "a contract for a person is left out of the run",
        "            outputs.append(Output(case_id=case.id, terms=empty, flagged=FIELDS))\n",
        "",
    ),
    (
        "48",
        "a contract for a person is not flagged",
        "Output(case_id=case.id, terms=empty, flagged=FIELDS)",
        "Output(case_id=case.id, terms=empty, flagged=())",
    ),
    (
        "48",
        "the rules are not applied",
        "        broken = {field for field, _ in rule_flags(terms, PAID_IN.get(case.supplier, ()))}\n",
        "        broken: set[str] = set()\n",
    ),
    (
        "48",
        "the nightly rate is not turned into the unit rate",
        'update={"nightly_rate": rate}',
        "update={}",
    ),
    (
        "48",
        "anyone may accept a build",
        '    if role != ACCEPTOR:\n        raise ValueError("only the contracts lead accepts a build")\n',
        "",
    ),
    (
        "48",
        "a blocked build can be accepted",
        '    if report.get("passed") is not True:',
        '    if report.get("passed") is None:',
    ),
    (
        "48",
        "the report passed in is changed",
        '    return {**report, "accepted_by": role}',
        '    report["accepted_by"] = role\n    return report',
    ),
    (
        "48",
        "a build is accepted twice",
        '    if report.get("accepted_by") is not None:\n        raise ValueError("the build is accepted already")\n',
        "",
    ),
    (
        "48",
        "the report says it is accepted already",
        '        "accepted_by": None,\n    }',
        '        "accepted_by": ACCEPTOR,\n    }',
    ),
    (
        "42",
        "a refusal on the repair is not read",
        '        if message.stop_reason == "refusal":',
        '        if message.stop_reason == "refusal" and previous is None:',
    ),
    (
        "44",
        "only step 4.1's flags make a row costly",
        "priority = 1 if fields & set(COSTLY_FIELDS)",
        "priority = 1 if set(terms.flagged) & set(COSTLY_FIELDS)",
    ),
    (
        "48",
        "the unit rate is worked out for two sharing",
        "rate = unit_rate(terms.reading.nightly_rate, terms.rate_basis, terms.occupancy)",
        "rate = unit_rate(terms.reading.nightly_rate, terms.rate_basis, 2 if terms.occupancy else None)",
    ),
    (
        "48",
        "every supplier may be paid in either currency",
        "rule_flags(terms, PAID_IN.get(case.supplier, ()))",
        'rule_flags(terms, ("GBP", "EUR"))',
    ),
    (
        "50",
        "a golden-set contract may be the live case",
        '    elif one in week.golden_set:\n        problems.append(f"Live case:',
        '    elif one in ():\n        problems.append(f"Live case:',
    ),
    (
        "50",
        "anyone may choose the live case",
        "    elif chosen.group(1).strip() not in STAKEHOLDERS:",
        "    elif not chosen.group(1).strip():",
    ),
    (
        "50",
        "a contract read cleanly may be the failure",
        '            problems.append(f"Failure on purpose: {contract.id} is read cleanly; '
        'show one the build cannot read")\n',
        "            pass\n",
    ),
    (
        "50",
        "a line that denies the flag counts",
        "    return all(word in lower for word in words) and not NEGATION.search(lower)",
        "    return all(word in lower for word in words)",
    ),
    (
        "50",
        "another score in the outcome passes",
        '        if f"{n} of {m}" != score:',
        "        if False:",
    ),
    (
        "50",
        "a demo longer than the slot passes",
        "    if total > SLOT_MINUTES:",
        "    if total > SLOT_MINUTES + 5:",
    ),
    (
        "50",
        "several questions count as one decision",
        '    if decision.count("?") != 1:',
        '    if decision.count("?") < 1:',
    ),
    (
        "50",
        "the last time line counts",
        "                times[name] = int(match.group(1))\n                break\n",
        "                times[name] = int(match.group(1))\n",
    ),
    (
        "50",
        "sections in any order pass",
        "    if list(found) != list(SECTIONS):",
        "    if set(found) != set(SECTIONS):",
    ),
    (
        "50",
        "the time line counts as words",
        "        words = sum(words_in(line) for line in found[name] if not TIME.match(line))",
        "        words = sum(words_in(line) for line in found[name])",
    ),
    (
        "50",
        "a contract for a person need not say so",
        '            if not any(says(line, "a person") for line in failure):',
        '            if not any(says(line, "") for line in failure):',
    ),
    (
        "52",
        "someone not intended counts",
        "    events = [e for e in log.events if e.user in intended and e.week <= this_week]",
        "    events = [e for e in log.events if e.week <= this_week]",
    ),
    (
        "52",
        "events after this week count",
        "    events = [e for e in log.events if e.user in intended and e.week <= this_week]",
        "    events = [e for e in log.events if e.user in intended]",
    ),
    (
        "52",
        "two events in one week count as coming back",
        "len({e.week for e in events if e.user == user}) >= 2",
        "len([e.week for e in events if e.user == user]) >= 2",
    ),
    (
        "52",
        "relying does not need coming back",
        "e.user in came_back and e.week == this_week",
        "e.user in tried and e.week == this_week",
    ),
    (
        "52",
        "relying counts any week",
        'and e.week == this_week and e.kind == "row_accepted_unchanged"',
        'and e.kind == "row_accepted_unchanged"',
    ),
    (
        "52",
        "an edited row counts as relying",
        'and e.kind == "row_accepted_unchanged"\n',
        'and e.kind in ("row_accepted_unchanged", "row_edited")\n',
    ),
    (
        "52",
        "on a tie the later drop is named",
        "lost > best[2]",
        "lost >= best[2]",
    ),
    (
        "52",
        "the drop does not say of how many",
        'return f"{before} to {after}: {lost} of {counts[before]} people lost"',
        'return f"{before} to {after}: {lost} people lost"',
    ),
    (
        "52",
        "a rejected row costs nothing",
        "            minutes -= event.minutes\n",
        "            pass\n",
    ),
    (
        "52",
        "a rejected row saves like any other",
        '        if event.kind == "row_rejected":\n            minutes -= event.minutes',
        '        if event.kind == "row_rejected":\n            minutes += BASELINE_MINUTES - event.minutes',
    ),
    (
        "52",
        "rows of every week count",
        "event.week != this_week",
        "event.week > this_week",
    ),
    (
        "52",
        "the hours are rounded down",
        "rounding=ROUND_HALF_UP)\n\n\nif",
        'rounding="ROUND_DOWN")\n\n\nif',
    ),
    (
        "54",
        "ids and build labels are read as numbers",
        'return [Decimal(found) for found in NUMBER.findall(IDS.sub(" ", text))]',
        "return [Decimal(found) for found in NUMBER.findall(text)]",
    ),
    (
        "54",
        "numbers are compared as text",
        "    unknown = [number for number in numbers_in(text) if number not in allowed]",
        "    unknown = [number for number in numbers_in(text) if str(number) not in {str(a) for a in allowed}]",
    ),
    (
        "54",
        "a number from nowhere passes",
        '    problems += [f"{number} is not in the evidence" for number in dict.fromkeys(unknown)]\n',
        "",
    ),
    (
        "54",
        "a number from nowhere is named each time",
        "for number in dict.fromkeys(unknown)]",
        "for number in unknown]",
    ),
    (
        "54",
        "a line with a number needs no source",
        "            if not cited:\n                problems.append(f"
        '"a number with no source: {line}")\n                continue',
        "            if not cited:\n                continue",
    ),
    (
        "54",
        "more than a page passes",
        "    if words > PAGE_WORDS:",
        "    if words > PAGE_WORDS * 2:",
    ),
    (
        "54",
        "a better score than the gate passes",
        '    if not holds(" ".join(found["Today\'s score"]), f"{gate.cases_passed} of {gate.cases}"):',
        '    if not holds(" ".join(found["Today\'s score"]), f"of {gate.cases}"):',
    ),
    (
        "54",
        "several questions count as one decision",
        '    if decision.count("?") != 1:',
        '    if decision.count("?") < 1:',
    ),
    (
        "54",
        "the failure need not be named",
        '    if evidence.failure.case_id not in " ".join(found["The failure we showed"]):',
        '    if not found["The failure we showed"]:',
    ),
    (
        "54",
        "the summary leaves out the source of the hours",
        '"[usage log] [baseline]\\n"',
        '"[usage log]\\n"',
    ),
    (
        "46",
        "the diff writes the rows it compares",
        "    current = stored(db)\n    lines: list[str] = []\n",
        "    current = stored(db)\n    for item in items:\n        if item.case_id in current:\n"
        '            db.execute(f"INSERT OR REPLACE INTO catalogue ({COLUMNS}) '
        'VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", values(item))\n'
        "    lines: list[str] = []\n",
    ),
    (
        "46",
        "blank text counts as a value",
        "            if value is None or (isinstance(value, str) and not value.strip()):",
        "            if value is None:",
    ),
    (
        "50",
        "another percentage in the outcome passes",
        "        if Decimal(percent) != week.pass_mark_percent:",
        "        if False:",
    ),
    (
        "50",
        "the failure may be the live case",
        '    elif failures == {one}:\n        problems.append(f"Live '
        'case: {one} is the failure on purpose; show two contracts")\n',
        "",
    ),
    (
        "50",
        "a flagged contract may be the live case",
        "    elif this_week[one].flagged or this_week[one].for_person is not None:",
        "    elif this_week[one].for_person is not None:",
    ),
    (
        "50",
        "a fact counts inside a longer one",
        "        if not holds(outcome, fact):",
        "        if fact not in outcome:",
    ),
    (
        "50",
        "the bullet counts as a word",
        '    return len(re.sub(r"^- ", "", line).split())',
        "    return len(line.split())",
    ),
    (
        "54",
        "a number may come from any source",
        "                if number in allowed and number not in held:",
        "                if False:",
    ),
]


@pytest.mark.parametrize(("step", "bug", "old", "new"), PLANTED, ids=[f"{step}: {bug}" for step, bug, _, _ in PLANTED])
def test_the_steps_tests_catch_the_planted_bug(step, bug, old, new, tmp_path):
    copy = tmp_path / step
    shutil.copytree(EXERCISES / step / "solution", copy, ignore=shutil.ignore_patterns("__pycache__", ".*"))
    source = (copy / "main.py").read_text(encoding="utf-8")
    assert source.count(old) == 1, f"the text to replace is not in the solution once: {old!r}"
    (copy / "main.py").write_text(source.replace(old, new), encoding="utf-8")
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "--tb=short"],
        cwd=copy,
        capture_output=True,
        text=True,
        timeout=180,
    )
    assert result.returncode == 1, f"{step}: the tests pass with the bug '{bug}':\n{result.stdout[-2000:]}"
    # Caught means a test's own check failed: an assertion, or pytest.fail and pytest.raises. A test that only
    # crashes on the bug proves nothing about the specification.
    assert CAUGHT.search(result.stdout), f"{step}: the bug '{bug}' only crashes the tests:\n{result.stdout[-2000:]}"
