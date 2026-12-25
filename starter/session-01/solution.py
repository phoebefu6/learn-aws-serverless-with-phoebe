"""Session 1 drill: write the function behind Brackenhall's "Book" button.

events.json holds ten sample requests, in the shape an API Gateway HTTP API sends to Lambda.
slots.json holds the free appointments at each clinic. This version checks a request and answers it.
It does not save anything yet: that is session 2.

One worked answer. Try drill.py first. To run the tests against this file:
    DRILL=solution python3 -m unittest -v
Brackenhall Clinics is a constructed example.
"""
from __future__ import annotations

import base64
import json
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).parent
FIELDS = ["patient_id", "clinic", "slot"]
SLOT_FORMAT = "%Y-%m-%dT%H:%M"
# Loaded once, when the file is imported, and shared by every request after that.
FREE = json.loads((HERE / "slots.json").read_text())


def read_body(event: dict) -> dict | None:
    """The request body as a dict. None if it is missing, is not valid JSON, or is not a JSON object.

    The body arrives as text. If event["isBase64Encoded"] is true, decode it first.
    """
    text = event.get("body") or ""
    try:
        if event.get("isBase64Encoded"):
            text = base64.b64decode(text).decode()
        data = json.loads(text)
    except ValueError:
        return None
    return data if isinstance(data, dict) else None


def problems(booking: dict) -> list[str]:
    """Everything wrong with the booking, in the order of FIELDS. An empty list means it is fine.

    A field that is missing, blank or not text: "clinic is required"
    A slot that does not match SLOT_FORMAT: "slot must look like 2027-01-11T09:40"
    """
    found = []
    for field in FIELDS:
        value = booking.get(field)
        if not isinstance(value, str) or not value.strip():
            found.append(f"{field} is required")
        elif field == "slot":
            try:
                datetime.strptime(value, SLOT_FORMAT)
            except ValueError:
                found.append("slot must look like 2027-01-11T09:40")
    return found


def is_free(free: dict, clinic: str, slot: str) -> bool:
    """Is this slot free at this clinic? A clinic that is not in the list has no free slots."""
    return slot in free.get(clinic, [])


def reply(status: int, data: dict) -> dict:
    """The answer API Gateway expects: statusCode, headers with a content-type, and a body as JSON text."""
    return {"statusCode": status, "headers": {"content-type": "application/json"}, "body": json.dumps(data)}


def lambda_handler(event: dict, context: object) -> dict:
    """Answer one request. Check in this order, and stop at the first check that fails:

    404 {"error": "not found"}               routeKey is not "POST /bookings"
    400 {"error": "send a JSON object"}      the body cannot be read
    400 {"error": "check these", "problems": [...]}
    409 {"error": "slot is not free"}
    200 {"message": "slot is free", "clinic": ..., "slot": ...}
    """
    if event.get("routeKey") != "POST /bookings":
        return reply(404, {"error": "not found"})
    booking = read_body(event)
    if booking is None:
        return reply(400, {"error": "send a JSON object"})
    found = problems(booking)
    if found:
        return reply(400, {"error": "check these", "problems": found})
    if not is_free(FREE, booking["clinic"], booking["slot"]):
        return reply(409, {"error": "slot is not free"})
    return reply(200, {"message": "slot is free", "clinic": booking["clinic"], "slot": booking["slot"]})


if __name__ == "__main__":
    for name, event in json.loads((HERE / "events.json").read_text()).items():
        answer = lambda_handler(event, None)
        data = json.loads(answer["body"])
        print(f"{name:<23}{answer['statusCode']}  {'; '.join(data.get('problems', [])) or data.get('error') or data['message']}")
