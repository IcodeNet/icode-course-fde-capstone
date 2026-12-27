"""The extractor's service, as acme-travel's team receives it: the places where it raises an alert.

Given: read it, do not change it. Each `alert(name, detail)` call pages the alert's owner; step 6.2 reads the names
from this file, so the runbook and the code cannot drift apart unnoticed.
"""

from collections.abc import Callable

Alert = Callable[[str, str], None]
# The review queue's oldest row may wait this many days before the contracts lead hears of it.
QUEUE_DAYS = 2


def on_extraction(alert: Alert, case_id: str, for_person: str | None) -> None:
    """After step 4.2's extraction: a contract that went to a person for a reason the service can act on."""
    if for_person == "the model refused":
        alert("model-refused", case_id)
    elif for_person == "the reply was cut off at the token limit":
        alert("reply-cut-off", case_id)
    elif for_person is not None and for_person.startswith("the model service answered"):
        alert("model-service-error", f"{case_id}: {for_person}")
    elif for_person == "the model service could not be reached":
        alert("model-unreachable", case_id)


def on_load(alert: Alert, problems: list[str]) -> None:
    """After step 4.4's load: a load refused, so nothing reached the catalogue."""
    if problems:
        alert("load-refused", "; ".join(problems))


def on_gate(alert: Alert, build: str, passed: bool) -> None:
    """After step 4.5's gate, on every change: a build the gate blocks."""
    if not passed:
        alert("gate-blocked", build)


def on_queue(alert: Alert, oldest_days: int) -> None:
    """Each morning: rows waiting in the review queue too long, so the catalogue falls behind."""
    if oldest_days > QUEUE_DAYS:
        alert("review-queue-old", f"the oldest row has waited {oldest_days} days")
