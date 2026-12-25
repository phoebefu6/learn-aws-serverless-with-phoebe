import importlib
import json
import os
import unittest

import tokens
from tokens import KEY, NOW, SAMPLES, make

drill = importlib.import_module(os.environ.get("DRILL", "drill"))
BOOKINGS = json.loads((drill.HERE / "bookings.json").read_text())


class Drill(unittest.TestCase):
    def test_decode(self):
        for data in (b"", b"a", b"ab", b"abc", bytes(range(250, 256))):
            self.assertEqual(drill.decode(tokens.encode(data)), data)

    def test_signature(self):
        self.assertTrue(drill.signature_ok(make(), KEY))
        self.assertFalse(drill.signature_ok(make(key=b"x"), KEY))
        self.assertFalse(drill.signature_ok(tokens.altered(), KEY))

    def test_the_token_does_not_choose_the_method(self):
        self.assertFalse(drill.signature_ok(make(alg="none"), KEY))
        self.assertFalse(drill.signature_ok(make(alg="HS512"), KEY))

    def test_claims(self):
        good = {"sub": "p", "iss": tokens.ISSUER, "client_id": tokens.APP, "token_use": "access", "exp": 100}
        self.assertTrue(drill.claims_ok(good, 99))
        self.assertFalse(drill.claims_ok(good, 100))
        for field in ("iss", "client_id", "token_use"):
            self.assertFalse(drill.claims_ok({**good, field: "other"}, 99))
        self.assertFalse(drill.claims_ok({}, 99))

    def test_who_is(self):
        found = [drill.who_is(t, NOW) for t in SAMPLES.values()]
        self.assertEqual(found, ["patient-1", "patient-2"] + [None] * 8)

    def test_nonsense_does_not_crash(self):
        for token in ("", "a.b", "a.b.c", "....", "!!.!!.!!", make() + ".x"):
            self.assertIsNone(drill.who_is(token, NOW))

    def test_only_your_own_booking(self):
        mine, other = SAMPLES["patient 1, signed in"], SAMPLES["patient 2, signed in"]
        self.assertEqual(drill.show_booking(BOOKINGS, "B-101", mine, NOW), (200, BOOKINGS["B-101"]))
        self.assertEqual(drill.show_booking(BOOKINGS, "B-101", other, NOW), (404, None))
        self.assertEqual(drill.show_booking(BOOKINGS, "B-999", mine, NOW), (404, None))
        self.assertEqual(drill.show_booking(BOOKINGS, "B-101", "hello", NOW), (401, None))


if __name__ == "__main__":
    unittest.main()
