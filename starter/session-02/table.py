"""A small stand-in for a DynamoDB table. You do not need to change this file.

Like the real one, it holds one row for each pair of clinic and slot, and put() replaces a row that is already there
unless you give it a condition. `rows_read` counts what each read looked at, because on AWS you pay for that.
"""
from __future__ import annotations

from typing import Callable


class ConditionFailed(Exception):
    """The condition was not true, so nothing was saved. AWS calls this ConditionalCheckFailedException."""


class Table:
    def __init__(self) -> None:
        self.rows: dict[tuple[str, str], dict] = {}
        self.rows_read = 0

    def put(self, row: dict, condition: Callable[[dict | None], bool] | None = None) -> None:
        """Save a row. The condition gets the row that is there now (or None). The check and the save are one step."""
        key = (row["clinic"], row["slot"])
        if condition is not None and not condition(self.rows.get(key)):
            raise ConditionFailed(key)
        self.rows[key] = dict(row)

    def query(self, clinic: str, slot_starts_with: str = "") -> list[dict]:
        """Rows of one clinic, in slot order. Reads only the rows it returns."""
        found = [dict(r) for (c, s), r in sorted(self.rows.items()) if c == clinic and s.startswith(slot_starts_with)]
        self.rows_read += len(found)
        return found

    def scan(self) -> list[dict]:
        """Every row in the table. Reads all of them."""
        self.rows_read += len(self.rows)
        return [dict(r) for r in self.rows.values()]
