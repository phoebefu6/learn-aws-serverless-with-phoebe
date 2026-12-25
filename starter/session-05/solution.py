"""Session 5 drill: follow one failed booking through three logs, and decide whether to undo a release.

At 08:00 on Monday, version 8 of the booking function goes to a few patients. Everyone else still gets version 7.
At 08:20 a patient calls: "I booked, but I never got a text." Their request ID is r-034.
api.log, booking.log and texts.log each hold one part of the story. Most lines are JSON, but not all.

One worked answer. Try drill.py first. To run the tests against this file:
    DRILL=solution python3 -m unittest -v
Brackenhall Clinics is a constructed example.
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).parent


def read_log(text: str) -> list[dict]:
    """Every line that is a JSON object. Skip the others: Lambda adds plain START and REPORT lines."""
    found = []
    for line in text.splitlines():
        try:
            data = json.loads(line)
        except ValueError:
            continue
        if isinstance(data, dict):
            found.append(data)
    return found


def follow(events: list[dict], request_id: str) -> list[dict]:
    """The events of one request, oldest first."""
    return sorted((e for e in events if e.get("request_id") == request_id), key=lambda e: e["time"])


def failed_requests(events: list[dict]) -> set[str]:
    """Request IDs with at least one ERROR line. A WARN is not a failure."""
    return {e["request_id"] for e in events if e.get("level") == "ERROR"}


def by_version(events: list[dict], service: str) -> dict[int, tuple[int, int]]:
    """For each version of this service: (requests it handled, how many of those requests failed anywhere)."""
    failed = failed_requests(events)
    handled: dict[int, set[str]] = {}
    for e in events:
        if e.get("service") == service:
            handled.setdefault(e["version"], set()).add(e["request_id"])
    return {v: (len(ids), len(ids & failed)) for v, ids in sorted(handled.items())}


def decide(counts: dict[int, tuple[int, int]], new: int, limit: float = 0.05, enough: int = 5) -> str:
    """"undo" if the new version fails for more than `limit` of its requests. "wait" if it had fewer than `enough`
    requests. Otherwise "continue".
    """
    handled, failed = counts.get(new, (0, 0))
    if handled < enough:
        return "wait"
    return "undo" if failed / handled > limit else "continue"


if __name__ == "__main__":
    events = [e for name in ("api", "booking", "texts") for e in read_log((HERE / f"{name}.log").read_text())]
    for e in follow(events, "r-034"):
        version = f"v{e['version']}" if "version" in e else ""
        print(f"{e['time']}  {e['service']:<8}{version:<4}{e['level']:<6}{e['message']}{'  ' + e['slot'] if 'slot' in e else ''}")
    counts = by_version(events, "booking")
    print("\nBooking function")
    for version, (handled, failed) in counts.items():
        print(f"  version {version}: {handled} requests, {failed} failed")
    print(f"\nVersion 8: {decide(counts, 8)}")
