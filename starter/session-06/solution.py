"""Session 6 live build: book a scan in four steps, and undo the earlier ones when a later one fails.

Read request.md first. services.py holds the pretend room, scanner, deposit and text services.
This is a small version of what AWS Step Functions does for you: steps, retries with growing waits, and undo steps.

One worked answer. Try drill.py first. To run the tests against this file:
    DRILL=solution python3 -m unittest -v
Brackenhall Clinics is a constructed example.
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Callable

from services import Busy, Services

Step = tuple[str, Callable[[], None], Callable[[], None] | None]  # name, do, undo (None if there is nothing to undo)


@dataclass
class Outcome:
    status: str = "done"  # "done", "undone" or "needs a person"
    log: list[str] = field(default_factory=list)


def waits(first: float, rate: float, tries: int) -> list[float]:
    """How long to wait before each new try. waits(1, 2, 3) -> [1, 2, 4]"""
    return [first * rate**i for i in range(tries)]


def attempt(action: Callable[[], None], pauses: list[float], sleep: Callable[[float], None]) -> int:
    """Run the action. After Busy, wait for the next pause and try again. Return how many tries it took.

    When the pauses are used up, let Busy continue. Any other error continues at once.
    """
    for number, pause in enumerate(pauses, start=1):
        try:
            action()
            return number
        except Busy:
            sleep(pause)
    action()
    return len(pauses) + 1


def undo_all(done: list[Step], outcome: Outcome, pauses: list[float], sleep: Callable[[float], None]) -> None:
    """Undo the finished steps, last one first. Set the status to "undone".

    If one undo fails, write "undo <name>: failed", carry on with the others, and set the status to "needs a person".
    """
    outcome.status = "undone"
    for name, _, undo in reversed(done):
        if undo is None:
            continue
        try:
            attempt(undo, pauses, sleep)
            outcome.log.append(f"undo {name}: ok")
        except Exception:
            outcome.log.append(f"undo {name}: failed")
            outcome.status = "needs a person"


def run(steps: list[Step], pauses: list[float], sleep: Callable[[float], None] = time.sleep) -> Outcome:
    """Run the steps in order. Write "<name>: ok" or "<name>: failed" for each. At the first failure, undo and stop."""
    outcome, done = Outcome(), []
    for step in steps:
        name, do, _ = step
        try:
            attempt(do, pauses, sleep)
        except Exception:
            outcome.log.append(f"{name}: failed")
            undo_all(done, outcome, pauses, sleep)
            break
        outcome.log.append(f"{name}: ok")
        done.append(step)
    return outcome


def scan_booking(services: Services) -> list[Step]:
    """The steps for one scan: room, scanner, deposit, text. Which one has nothing to undo? Is this the best order?"""
    undoable = [(n, lambda n=n: services.do(n), lambda n=n: services.undo(n)) for n in ("room", "scanner", "deposit")]
    return [*undoable, ("text", lambda: services.do("text"), None)]


if __name__ == "__main__":
    for title, problems in {
        "A normal day": {},
        "The scanner system is busy twice": {"scanner": ["busy", "busy"]},
        "The card is refused": {"deposit": ["no"]},
        "The text fails, and so does the refund": {"text": ["no"], "undo deposit": ["no"]},
    }.items():
        services = Services(problems)
        outcome = run(scan_booking(services), waits(1, 2, 3), sleep=lambda seconds: None)
        print(f"{title}: {outcome.status}")
        print("  " + ", ".join(outcome.log))
        print(f"  still active: {', '.join(sorted(services.active)) or 'nothing'}\n")
