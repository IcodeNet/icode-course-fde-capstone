"""Step 7.2: a starter kit for the next engagement.

Step 7.1's pattern tells the next team what to do. They still start by copying last year's folder, deleting the old
customer's words and missing a few. A starter kit does it in code: from the templates in `templates/` it makes a new
engagement's folder with every document's starter, the new customer's names filled in, and an unsigned evaluation
specification ready for its golden set. It refuses to write over anything, and writes nothing unless every file is
right. Run it with `python main.py`.
"""

import json
import re
import tempfile
from datetime import date
from pathlib import Path

HERE = Path(__file__).parent
TEMPLATES = HERE / "templates"

PLACEHOLDER = re.compile(r"\{\{([a-z_]+)\}\}")
# The names every engagement needs, and the form of each.
NAMES = ("customer", "project", "today")
# A customer is a folder name and an id in every document: lower case words joined by hyphens.
CUSTOMER = re.compile(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*")


def fill(text: str, names: dict[str, str]) -> str:
    """The text with each "{{name}}" replaced by its value.

    Raised as ValueError: a placeholder with no value: "no value for {{<name>}}", for the first one; after the
    replacements, any "{{" or "}}" left (a placeholder written another way, such as "{{ customer }}"): "a placeholder
    that is not written as {{name}}". A value is put in as it is and never read for placeholders itself.
    """
    for key in PLACEHOLDER.findall(text):
        if key not in names:
            raise ValueError(f"no value for {{{{{key}}}}}")
    pieces = PLACEHOLDER.split(text)
    # split gives text, name, text, name, ...: every odd piece is a name.
    filled = "".join(names[piece] if index % 2 else piece for index, piece in enumerate(pieces))
    leftover = "".join(piece for index, piece in enumerate(pieces) if index % 2 == 0)
    if "{{" in leftover or "}}" in leftover:
        raise ValueError("a placeholder that is not written as {{name}}")
    return filled


def name_problems(names: dict[str, str]) -> list[str]:
    """Every problem with a new engagement's names, in NAMES order, then any other name:

    - A name of NAMES missing or blank: "<name>: missing"
    - customer not matching CUSTOMER in full: "customer: <value> is not lower case words joined by hyphens"
    - today not an ISO date such as 2027-02-02: "today: <value> is not a date such as 2027-02-02"
    - Any name not in NAMES: "<name>: not a name the templates use"
    """
    problems: list[str] = []
    for key in NAMES:
        value = names.get(key, "")
        if not value.strip():
            problems.append(f"{key}: missing")
        elif key == "customer" and not CUSTOMER.fullmatch(value):
            problems.append(f"customer: {value} is not lower case words joined by hyphens")
        elif key == "today":
            try:
                date.fromisoformat(value)
            except ValueError:
                problems.append(f"today: {value} is not a date such as 2027-02-02")
    problems += [f"{key}: not a name the templates use" for key in names if key not in NAMES]
    return problems


def new_engagement(target: Path, names: dict[str, str], templates: Path = TEMPLATES) -> list[str]:
    """Make a new engagement's folder from the templates, and return the files written, as paths relative to target
    with "/" between folders, sorted.

    Every file under templates, subfolders included, is written to the same place under target, filled (`fill`).
    Refused with ValueError, and nothing written: any `name_problems`, joined with "; "; a target that exists and
    holds anything: "<target's name> already holds files; a new engagement starts in an empty folder"; a ".json" file
    that is not valid JSON once filled: "<path>: not valid JSON once filled"; any error `fill` raises, as it is.
    """
    problems = name_problems(names)
    if problems:
        raise ValueError("; ".join(problems))
    if target.exists() and any(target.iterdir()):
        raise ValueError(f"{target.name} already holds files; a new engagement starts in an empty folder")
    files: dict[str, str] = {}
    for path in (p for p in templates.rglob("*") if p.is_file()):
        relative = path.relative_to(templates).as_posix()
        text = fill(path.read_text(encoding="utf-8"), names)
        if path.suffix == ".json":
            try:
                json.loads(text)
            except json.JSONDecodeError:
                raise ValueError(f"{relative}: not valid JSON once filled") from None
        files[relative] = text
    for relative, text in files.items():
        out = target / relative
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8")
    return sorted(files)


if __name__ == "__main__":
    names = {"customer": "acme-excursions", "project": "excursion supplier contracts", "today": "2027-02-02"}
    with tempfile.TemporaryDirectory() as folder:
        target = Path(folder) / names["customer"]
        for path in new_engagement(target, names):
            print(path)
        print((target / "discovery-brief.md").read_text(encoding="utf-8").splitlines()[0])
