"""Step 6.1: the handover pack, checked like code.

Module 5 wins the roll-out: the sponsor says yes, and the whole contracts team uses the extractor. The engagement still
ends badly if the system works only while its engineer is around. The handover pack, kept in `handover/` beside the
code, is everything acme-travel's own team needs to run, change and fix it: what it does and who owns it, the runbook,
the evals and how to run them, decision records, and who may change prompts, models and permissions. This step checks
the pack as code is checked: every part there, an owner at acme-travel, and the signed specification linked. Run it
with `python main.py`.
"""

import json
import re
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).parent

# Every part of the pack, and what it is for. A part ending in "/" is a folder that holds at least one ".md" file.
PARTS = {
    "README.md": "what it does, who owns it and how to run it",
    "runbook.md": "each alert and what to do about it",
    "evals/eval-spec.json": "the signed specification",
    "evals/README.md": "how to run the evals, and the pass mark",
    "decisions/": "one record for each main choice",
    "access.md": "who may change prompts, models and permissions",
}
README_SECTIONS = ("What it does", "Who owns it", "How to run it")
# The roles at acme-travel (step 1.1's stakeholder map, and the service owner of step 0.1).
ROLES = ("sponsor", "contracts lead", "contracts assistant", "IT lead", "data protection officer", "service owner")
# The engineer's own role: everything in the pack must work after this person leaves.
ENGINEER = "forward deployed engineer"
SIGNER = "contracts lead"
# What access.md settles, one line each: "- <change>: <role>".
CHANGES = ("prompts", "models", "permissions")
OWNER = re.compile(r"^- Owner: ([^,]+)")
SPEC_LINK = re.compile(r"\]\((?:\./)?evals/eval-spec\.json\)")
ACCESS = re.compile(r"^- (\w+): (.+)$")
PASS_MARK = re.compile(r"\bpass mark of ([0-9]+(?:\.[0-9]+)?)%")
# The command that runs the evals, as the pack gives it.
RUN_EVALS = "python -m pytest evals"


def sections(text: str) -> dict[str, list[str]]:
    """Each "## " section, with its lines stripped and blank lines left out. Given: nothing to write."""
    found: dict[str, list[str]] = {}
    current: list[str] | None = None
    for line in text.splitlines():
        if line.startswith("## "):
            current = found.setdefault(line[3:].strip(), [])
        elif current is not None and line.strip():
            current.append(line.strip())
    return found


def missing_parts(pack: Path) -> list[str]:
    """Each part of PARTS that the pack lacks, in PARTS order: "<part>: missing, <what it is for>".

    A file is missing when it does not exist or holds only blank space; a folder ("/" at the end) when it does not
    exist or holds no ".md" file.
    """
    missing = []
    for part, why in PARTS.items():
        path = pack / part
        if part.endswith("/"):
            present = path.is_dir() and any(path.glob("*.md"))
        else:
            present = path.is_file() and bool(path.read_text(encoding="utf-8").strip())
        if not present:
            missing.append(f"{part}: missing, {why}")
    return missing


def role_problem(where: str, what: str, role: str) -> str | None:
    """The problem with a role named in the pack, or None. Given: nothing to write."""
    if role == ENGINEER:
        return f"{where}: {what} is the {ENGINEER}, who leaves"
    if role not in ROLES:
        return f"{where}: {role} is not a role at acme-travel"
    return None


def pack_problems(pack: Path) -> list[str]:
    """Every problem with a handover pack: `missing_parts` first, then the checks below on each part that is there.

    README.md: each "## " heading given more than once, in order of first use: "README.md: section '<name>' appears
    twice"; each of README_SECTIONS absent or empty: "README.md: no section '<name>'"; no OWNER line in "Who owns
    it": "README.md: names no owner"; each owner, in order, that `role_problem` rejects (where "README.md", what "the
    owner"); no link to the specification (SPEC_LINK) anywhere: "README.md: does not link the signed specification".
    evals/eval-spec.json: not signed off by SIGNER on a date ("signed_off_by", "signed_on"): "evals/eval-spec.json:
    not signed by the contracts lead".
    evals/README.md: no RUN_EVALS in it: "evals/README.md: does not say how to run the evals"; no PASS_MARK:
    "evals/README.md: does not give the pass mark"; each one, in order, that is not the specification's ("pass_mark"
    times 100, compared as values, when the specification is there): "evals/README.md: gives a pass mark of <n>%;
    the signed specification's is <m>%".
    access.md: for each of CHANGES, no ACCESS line for it: "access.md: does not say who may change the <change>";
    more than one: "access.md: names two roles for the <change>"; otherwise its role as `role_problem` sees it
    (where "access.md", what "who changes the <change>").
    """
    problems = missing_parts(pack)
    present = {part for part in PARTS if not any(p.startswith(f"{part}:") for p in problems)}

    if "README.md" in present:
        text = (pack / "README.md").read_text(encoding="utf-8")
        found = sections(text)
        named = [line[3:].strip() for line in text.splitlines() if line.startswith("## ")]
        problems += [
            f"README.md: section '{name}' appears twice" for name in dict.fromkeys(named) if named.count(name) > 1
        ]
        problems += [f"README.md: no section '{name}'" for name in README_SECTIONS if not found.get(name)]
        owners = [m.group(1).strip() for line in found.get("Who owns it", []) if (m := OWNER.match(line))]
        if not owners:
            problems.append("README.md: names no owner")
        for owner in owners:
            problem = role_problem("README.md", "the owner", owner)
            if problem:
                problems.append(problem)
        if not SPEC_LINK.search(text):
            problems.append("README.md: does not link the signed specification")

    spec_mark = None
    if "evals/eval-spec.json" in present:
        spec = json.loads((pack / "evals" / "eval-spec.json").read_text(encoding="utf-8"))
        if spec.get("signed_off_by") != SIGNER or not spec.get("signed_on"):
            problems.append("evals/eval-spec.json: not signed by the contracts lead")
        spec_mark = Decimal(str(spec["pass_mark"])) * 100

    if "evals/README.md" in present:
        text = (pack / "evals" / "README.md").read_text(encoding="utf-8")
        if RUN_EVALS not in text:
            problems.append("evals/README.md: does not say how to run the evals")
        marks = PASS_MARK.findall(text)
        if not marks:
            problems.append("evals/README.md: does not give the pass mark")
        for mark in marks:
            if spec_mark is not None and Decimal(mark) != spec_mark:
                problems.append(
                    f"evals/README.md: gives a pass mark of {mark}%; "
                    f"the signed specification's is {spec_mark.normalize():f}%"
                )

    if "access.md" in present:
        rules: dict[str, list[str]] = {}
        for line in (pack / "access.md").read_text(encoding="utf-8").splitlines():
            match = ACCESS.match(line.strip())
            if match:
                rules.setdefault(match.group(1), []).append(match.group(2).strip())
        for change in CHANGES:
            if change not in rules:
                problems.append(f"access.md: does not say who may change the {change}")
            elif len(rules[change]) > 1:
                problems.append(f"access.md: names two roles for the {change}")
            else:
                problem = role_problem("access.md", f"who changes the {change}", rules[change][0])
                if problem:
                    problems.append(problem)
    return problems


if __name__ == "__main__":
    for line in pack_problems(HERE / "handover") or ["The handover pack is complete, owned at acme-travel and linked."]:
        print(line)
