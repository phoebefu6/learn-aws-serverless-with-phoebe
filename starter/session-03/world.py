"""The parts around your function. You do not need to change this file."""
from __future__ import annotations


class Seen:
    """Remembers keys. add() is one step, like a conditional write in DynamoDB."""

    def __init__(self) -> None:
        self.keys: set[str] = set()

    def add(self, key: str) -> bool:
        """True if the key is new and was saved. False if it was already there."""
        if key in self.keys:
            return False
        self.keys.add(key)
        return True

    def remove(self, key: str) -> None:
        self.keys.discard(key)


class TextCompany:
    """Sends texts. The first call for each phone number in `busy` fails."""

    def __init__(self, busy: tuple[str, ...] = ()) -> None:
        self.busy = set(busy)
        self.sent: list[tuple[str, str]] = []

    def send(self, phone: str, kind: str) -> None:
        if phone in self.busy:
            self.busy.remove(phone)
            raise ConnectionError(f"text company is busy: {phone}")
        self.sent.append((phone, kind))
