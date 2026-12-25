"""Session 4 drill: find out who is asking, and show patients only their own bookings.

On AWS, API Gateway can check the token for you. Here you write the checks once, so that you know what they do.
tokens.py makes ten sample tokens. Read the comment at the top of it first.

Fill in the functions. Run the tests as often as you like:
    python3 -m unittest -v
Then print the report:
    python3 drill.py
Brackenhall Clinics is a constructed example.
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
from pathlib import Path

import tokens

HERE = Path(__file__).parent


def decode(part: str) -> bytes:
    """Undo the text encoding of one token part. Tokens leave out the "=" at the end, so put it back first."""
    raise NotImplementedError


def signature_ok(token: str, key: bytes) -> bool:
    """Was this token signed with our key, and is it unchanged?

    The header must say alg "HS256". Never let the token choose another method.
    The signature covers "header.claims". Compare with hmac.compare_digest.
    """
    raise NotImplementedError


def claims_ok(claims: dict, now: int) -> bool:
    """Is this token for us, and for now? Check iss, client_id, token_use ("access") and exp (after now)."""
    raise NotImplementedError


def who_is(token: str, now: int, key: bytes = tokens.KEY) -> str | None:
    """The patient (sub) behind this token, or None if anything is wrong with it. Never raise."""
    raise NotImplementedError


def show_booking(bookings: dict, booking_id: str, token: str, now: int) -> tuple[int, dict | None]:
    """(401, None) if we do not know who is asking. (200, booking) if it is theirs. Otherwise (404, None).

    Someone else's booking and a booking that does not exist get the same answer.
    """
    raise NotImplementedError


if __name__ == "__main__":
    bookings = json.loads((HERE / "bookings.json").read_text())
    print(f"{'Who asks for booking B-101':<29}Answer")
    for name, token in tokens.SAMPLES.items():
        print(f"{name:<29}{show_booking(bookings, 'B-101', token, tokens.NOW)[0]}")
