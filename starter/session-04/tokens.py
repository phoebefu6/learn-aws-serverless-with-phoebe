"""Makes sample tokens, the way a sign-in service would. You do not need to change this file.

A token is three parts with dots between them: header.claims.signature
Amazon Cognito signs with a private key (RSA) and publishes the public key for checking. To stay within Python's
standard library, this drill signs and checks with one shared key (HMAC, "HS256"). The checks are the same.
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import json

KEY = b"brackenhall-practice-key"
ISSUER = "https://sign-in.brackenhall.example"
APP = "booking-page"
NOW = 1_800_000_000


def encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def make(key: bytes = KEY, alg: str = "HS256", **changes: object) -> str:
    claims = {"sub": "patient-1", "iss": ISSUER, "client_id": APP, "token_use": "access", "exp": NOW + 3600, **changes}
    text = encode(json.dumps({"alg": alg}).encode()) + "." + encode(json.dumps(claims).encode())
    signature = b"" if alg == "none" else hmac.new(key, text.encode(), hashlib.sha256).digest()
    return text + "." + encode(signature)


def altered() -> str:
    """A real token whose owner changed the claims to another patient, and kept the old signature."""
    mine, other = make().split("."), make(sub="patient-2").split(".")
    return ".".join([mine[0], other[1], mine[2]])


SAMPLES = {
    "patient 1, signed in": make(),
    "patient 2, signed in": make(sub="patient-2"),
    "expired an hour ago": make(exp=NOW - 3600),
    "claims were altered": altered(),
    "signed with another key": make(key=b"not-the-key"),
    "says no signature needed": make(alg="none"),
    "from another website": make(iss="https://sign-in.other.example"),
    "for another app": make(client_id="staff-rota"),
    "an ID token": make(token_use="id"),
    "not a token": "hello",
}
