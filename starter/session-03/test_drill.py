import importlib
import json
import os
import unittest

from world import Seen, TextCompany

drill = importlib.import_module(os.environ.get("DRILL", "drill"))
BOOKED = {"booking_id": "B-1", "kind": "booked", "phone": "555-1"}


def record(i, message):
    return {"messageId": f"m-{i}", "body": message if isinstance(message, str) else json.dumps(message)}


class Drill(unittest.TestCase):
    def setUp(self):
        self.seen, self.company = Seen(), TextCompany()

    def test_read_message(self):
        self.assertEqual(drill.read_message(record(1, BOOKED)), BOOKED)
        for bad in ("{", "[]", '{"booking_id": "B-1"}'):
            with self.assertRaises(ValueError):
                drill.read_message(record(1, bad))

    def test_text_key(self):
        self.assertEqual(drill.text_key(BOOKED), "B-1:booked")
        self.assertNotEqual(drill.text_key(BOOKED), drill.text_key({**BOOKED, "kind": "reminder"}))

    def test_the_same_text_goes_out_once(self):
        self.assertTrue(drill.send_once(BOOKED, self.seen, self.company))
        self.assertFalse(drill.send_once(dict(BOOKED), self.seen, self.company))
        self.assertEqual(self.company.sent, [("555-1", "booked")])

    def test_a_failed_text_can_be_tried_again(self):
        company = TextCompany(busy=("555-1",))
        with self.assertRaises(ConnectionError):
            drill.send_once(BOOKED, self.seen, company)
        self.assertTrue(drill.send_once(BOOKED, self.seen, company))

    def test_one_bad_message_does_not_stop_the_others(self):
        other = {**BOOKED, "booking_id": "B-2", "phone": "555-2"}
        answer = drill.handle_batch({"Records": [record(1, BOOKED), record(2, "{"), record(3, other)]}, self.seen, self.company)
        self.assertEqual(answer, {"batchItemFailures": [{"itemIdentifier": "m-2"}]})
        self.assertEqual(len(self.company.sent), 2)
        self.assertEqual(drill.handle_batch({"Records": [record(1, BOOKED)]}, self.seen, self.company), {"batchItemFailures": []})

    def test_drain_gives_back_only_the_failures(self):
        given = []
        real = drill.handle_batch

        def spy(event, seen, company):
            given.append([r["messageId"] for r in event["Records"]])
            return real(event, seen, company)

        drill.handle_batch = spy
        try:
            dead = drill.drain([record(1, BOOKED), record(2, "{")], self.seen, self.company, 3)
        finally:
            drill.handle_batch = real
        self.assertEqual(dead, ["m-2"])
        self.assertEqual(given, [["m-1", "m-2"], ["m-2"], ["m-2"]])

    def test_the_whole_file(self):
        records = json.loads((drill.HERE / "messages.json").read_text())["Records"]
        company = TextCompany(busy=("555-0104",))
        self.assertEqual(drill.drain(records, self.seen, company), ["m-04"])
        self.assertEqual(len(company.sent), 6)
        self.assertEqual(len(set(company.sent)), 6)


if __name__ == "__main__":
    unittest.main()
