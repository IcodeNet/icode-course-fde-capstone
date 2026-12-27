"""Step 7.2: a starter kit for the next engagement.

Step 7.1's pattern tells the next team what to do. They still start by copying last year's folder, deleting the old
customer's words and missing a few. A starter kit does it in code: from the templates in `templates/` it makes a new
engagement's folder with every document's starter, the new customer's names filled in, and an unsigned evaluation
specification ready for its golden set. It refuses to write over anything, and writes nothing unless every file is
right. Run it with `python main.py`.
"""

import json
import re
import shutil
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
# A date written exactly as the course writes dates: 2027-02-02.
ISO_DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")


def staging(target: Path) -> Path:
    """A new, empty folder beside the target, for writing into before the rename. Given: nothing to write."""
    target.parent.mkdir(parents=True, exist_ok=True)
    return Path(tempfile.mkdtemp(prefix=f".{target.name}.", dir=target.parent))


def fill(text: str, names: dict[str, str]) -> str:
    """The text with each "{{name}}" replaced by its value.

    Raised as ValueError: a placeholder with no value: "no value for {{<name>}}", for the first one; after the
    replacements, any "{{" or "}}" left, or a single brace against a placeholder (a placeholder written another way,
    such as "{{ customer }}" or "{{{customer}}}"): "a placeholder that is not written as {{name}}". A value is put in
    as it is and never read for placeholders itself, whatever order the names come in.
    """
    raise NotImplementedError("Not implemented: fill")


def name_problems(names: dict[str, str]) -> list[str]:
    """Every problem with a new engagement's names, in NAMES order, then any other name:

    - A name of NAMES missing or blank: "<name>: missing"
    - customer not matching CUSTOMER in full: "customer: <value> is not lower case words joined by hyphens"
    - today not a real date written exactly YYYY-MM-DD (ISO_DATE, so neither 20270202 nor 2027-W05-2): "today:
      <value> is not a date such as 2027-02-02"
    - Any name not in NAMES: "<name>: not a name the templates use"
    """
    raise NotImplementedError("Not implemented: name_problems")


def new_engagement(target: Path, names: dict[str, str], templates: Path = TEMPLATES) -> list[str]:
    """Make a new engagement's folder from the templates, and return the files written, as paths relative to target
    with "/" between folders, sorted.

    Every file under templates, subfolders included, is written to the same place under target, filled (`fill`).
    Refused with ValueError, and nothing written: any `name_problems`, joined with "; "; a target that is a file:
    "<target's name> is a file; a new engagement starts in an empty folder"; a target that exists and holds anything:
    "<target's name> already holds files; a new engagement starts in an empty folder"; a ".json" file that is not
    valid JSON once filled: "<path>: not valid JSON once filled"; any error `fill` raises, as it is.
    All or none, writes included: the files are written into a staging folder beside the target (`staging`), which
    is renamed into place only when every file is written, and removed when anything fails, so a failed write leaves
    the target as it was and the same call can simply be run again.
    """
    raise NotImplementedError("Not implemented: new_engagement")


if __name__ == "__main__":
    names = {"customer": "acme-excursions", "project": "excursion supplier contracts", "today": "2027-02-02"}
    # A temporary folder for the demonstration: Module 8 starts from its own copy of the folder this makes.
    with tempfile.TemporaryDirectory() as folder:
        target = Path(folder) / names["customer"]
        for path in new_engagement(target, names):
            print(path)
        print((target / "discovery-brief.md").read_text(encoding="utf-8").splitlines()[0])
