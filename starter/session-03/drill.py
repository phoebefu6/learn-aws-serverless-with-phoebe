"""Session 3 drill: send each text once, even when the queue delivers a message twice.

messages.json holds what SQS could give to the text function: repeats, one broken message, and good ones.
world.py holds a memory for keys (Seen) and a text company that is sometimes busy (TextCompany).

Fill in the functions. Run the tests as often as you like:
    python3 -m unittest -v
Then print the report:
    python3 drill.py
Brackenhall Clinics is a constructed example.
"""
from __future__ import annotations

import json
from pathlib import Path

from world import Seen, TextCompany

HERE = Path(__file__).parent


def read_message(record: dict) -> dict:
    """The message inside a queue record. Raise ValueError if it is not JSON, or if a part is missing.

    A message needs booking_id, kind and phone.
    """
    raise NotImplementedError


def text_key(message: dict) -> str:
    """The same for every copy of one text, and different for a different text: "B-101:booked" """
    raise NotImplementedError


def send_once(message: dict, seen: Seen, company: TextCompany) -> bool:
    """Send the text unless it was sent before. True if sent now, False if skipped.

    Save the key first, then send. If sending fails, remove the key, so that a later try is not skipped,
    and let the error continue.
    """
    raise NotImplementedError


def handle_batch(event: dict, seen: Seen, company: TextCompany) -> dict:
    """Try every record. Report only the ones that failed, in the shape Lambda expects:

    {"batchItemFailures": [{"itemIdentifier": "m-04"}]}
    """
    raise NotImplementedError


def drain(records: list[dict], seen: Seen, company: TextCompany, most_tries: int = 3) -> list[str]:
    """Play the queue. Give the batch to handle_batch, then give back only the failed records, up to most_tries times.

    Return the messageIds that still fail. On AWS they go to the dead-letter queue.
    """
    raise NotImplementedError


if __name__ == "__main__":
    records = json.loads((HERE / "messages.json").read_text())["Records"]
    seen, company = Seen(), TextCompany(busy=("555-0104",))
    dead = drain(records, seen, company)
    print(f"Delivered by the queue   {len(records)}")
    print(f"Texts sent               {len(company.sent)}")
    print(f"Sent twice               {len(company.sent) - len(set(company.sent))}")
    print(f"For a person to look at  {', '.join(dead) or 'none'}\n")
    for phone, kind in company.sent:
        print(f"{phone}  {kind}")
