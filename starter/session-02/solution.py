"""Session 2 drill: hold a slot, confirm it, and never give it to two patients.

A patient first holds a slot for ten minutes while they fill in the form, then confirms it.
A row looks like this. Times are in seconds. A confirmed row has no "expires":
    {"clinic": "Harbour Street", "slot": "2027-01-11T09:40", "patient": "P-1", "status": "held", "expires": 1600}
table.py is a small stand-in for DynamoDB. Read its put() and query() first.

One worked answer. Try drill.py first. To run the tests against this file:
    DRILL=solution python3 -m unittest -v
Brackenhall Clinics is a constructed example.
"""
from __future__ import annotations

from table import ConditionFailed, Table

HOLD_SECONDS = 600


def is_live(row: dict | None, now: int) -> bool:
    """Does this row still take the slot? No row: no. Confirmed: yes. Held: only while now is before expires."""
    if row is None:
        return False
    return "expires" not in row or now < row["expires"]


def hold(table: Table, clinic: str, slot: str, patient: str, now: int) -> bool:
    """Hold the slot for HOLD_SECONDS. True if it worked, False if someone else has it.

    Do not look first and save later. Give put() a condition, so that the check and the save are one step.
    """
    row = {"clinic": clinic, "slot": slot, "patient": patient, "status": "held", "expires": now + HOLD_SECONDS}
    try:
        table.put(row, condition=lambda current: not is_live(current, now))
    except ConditionFailed:
        return False
    return True


def confirm(table: Table, clinic: str, slot: str, patient: str, now: int) -> bool:
    """Turn a hold into a booking. Works only if this patient holds the slot and the hold is still live.

    Confirming your own booking a second time is fine, and is also True.
    """
    row = {"clinic": clinic, "slot": slot, "patient": patient, "status": "confirmed"}
    try:
        table.put(row, condition=lambda current: is_live(current, now) and current["patient"] == patient)
    except ConditionFailed:
        return False
    return True


def day(table: Table, clinic: str, date: str, now: int) -> list[tuple[str, str, str]]:
    """(slot, patient, status) for every live row at one clinic on one date, in slot order.

    Read only that clinic and date. Old holds can still be in the table, so leave them out yourself.
    """
    return [(r["slot"], r["patient"], r["status"]) for r in table.query(clinic, date) if is_live(r, now)]


def free_slots(table: Table, clinic: str, date: str, times: list[str], now: int) -> list[str]:
    """The times, such as "09:40", that nobody holds or has booked at this clinic on this date."""
    taken = {slot for slot, _, _ in day(table, clinic, date, now)}
    return [t for t in times if f"{date}T{t}" not in taken]


if __name__ == "__main__":
    table, date, times = Table(), "2027-01-11", ["09:00", "09:40", "10:20"]
    for clinic in ["Harbour Street", "Mill Lane", "Orchard Road", "Station View"]:
        for d in range(12, 30):
            table.put({"clinic": clinic, "slot": f"2027-01-{d}T09:00", "patient": "P-0", "status": "confirmed"})
    at = f"{date}T09:40"
    say = lambda minute, text, ok: print(f"minute {minute:>2}  {text:<28}{'yes' if ok else 'no'}")
    say(0, "P-1 holds 09:40", hold(table, "Harbour Street", at, "P-1", 0))
    say(1, "P-2 holds 09:40", hold(table, "Harbour Street", at, "P-2", 60))
    say(12, "P-2 tries again", hold(table, "Harbour Street", at, "P-2", 720))
    say(13, "P-1 confirms, too late", confirm(table, "Harbour Street", at, "P-1", 780))
    say(14, "P-2 confirms", confirm(table, "Harbour Street", at, "P-2", 840))
    table.rows_read = 0
    print("\nStill free:", ", ".join(free_slots(table, "Harbour Street", date, times, 900)))
    print(f"Rows read: {table.rows_read} of {len(table.rows)}")
