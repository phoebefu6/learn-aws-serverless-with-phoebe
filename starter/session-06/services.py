"""Pretend services for the live build. You do not need to change this file.

`problems` maps an action to a list of what happens on each call: "busy" fails this time and may work later,
"no" fails for good, "ok" works. After the list ends, every call works.
"""
from __future__ import annotations


class Busy(Exception):
    """Failed this time. Trying again may help."""


class Refused(Exception):
    """Failed for good. Trying again does not help."""


class Services:
    def __init__(self, problems: dict[str, list[str]] | None = None) -> None:
        self.problems = {k: list(v) for k, v in (problems or {}).items()}
        self.active: set[str] = set()
        self.calls: list[str] = []

    def do(self, action: str) -> None:
        self._call(action)
        self.active.add(action)

    def undo(self, action: str) -> None:
        self._call(f"undo {action}")
        self.active.discard(action)

    def _call(self, name: str) -> None:
        self.calls.append(name)
        what = self.problems[name].pop(0) if self.problems.get(name) else "ok"
        if what == "busy":
            raise Busy(name)
        if what == "no":
            raise Refused(name)
