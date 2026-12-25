import importlib
import json
import os
import unittest

drill = importlib.import_module(os.environ.get("DRILL", "drill"))
EVENTS = json.loads((drill.HERE / "events.json").read_text())
GOOD = {"patient_id": "P-1", "clinic": "Harbour Street", "slot": "2027-01-11T09:00"}


def send(name):
    answer = drill.lambda_handler(EVENTS[name], None)
    return answer["statusCode"], json.loads(answer["body"])


class Pieces(unittest.TestCase):
    def test_read_body(self):
        self.assertEqual(drill.read_body({"body": '{"a": 1}'}), {"a": 1})
        self.assertEqual(drill.read_body(EVENTS["encoded body"])["patient_id"], "P-1042")
        for bad in ({}, {"body": None}, {"body": "{"}, {"body": "[1]"}, {"body": "%%", "isBase64Encoded": True}):
            self.assertIsNone(drill.read_body(bad))

    def test_problems_lists_all_of_them(self):
        self.assertEqual(drill.problems(GOOD), [])
        self.assertEqual(drill.problems({"clinic": "  ", "slot": "soon"}),
                         ["patient_id is required", "clinic is required", "slot must look like 2027-01-11T09:40"])
        self.assertEqual(drill.problems({**GOOD, "slot": 900}), ["slot is required"])

    def test_is_free(self):
        free = {"Harbour Street": ["09:00"]}
        self.assertTrue(drill.is_free(free, "Harbour Street", "09:00"))
        self.assertFalse(drill.is_free(free, "Harbour Street", "09:40"))
        self.assertFalse(drill.is_free(free, "Nowhere", "09:00"))

    def test_reply_body_is_text(self):
        answer = drill.reply(409, {"error": "x"})
        self.assertEqual(answer["statusCode"], 409)
        self.assertEqual(answer["headers"], {"content-type": "application/json"})
        self.assertIsInstance(answer["body"], str)
        self.assertEqual(json.loads(answer["body"]), {"error": "x"})


class WholeRequests(unittest.TestCase):
    def test_good_request(self):
        self.assertEqual(send("good request"),
                         (200, {"message": "slot is free", "clinic": "Harbour Street", "slot": "2027-01-11T09:40"}))

    def test_the_patient_is_told_what_to_fix(self):
        status, data = send("two problems")
        self.assertEqual(status, 400)
        self.assertEqual(data["problems"], ["patient_id is required", "slot must look like 2027-01-11T09:40"])

    def test_every_sample_gets_a_clear_answer(self):
        self.assertEqual([send(name)[0] for name in EVENTS], [200, 200, 400, 400, 400, 400, 400, 400, 409, 404])


if __name__ == "__main__":
    unittest.main()
