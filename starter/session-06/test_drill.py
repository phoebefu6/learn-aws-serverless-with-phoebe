import importlib
import os
import unittest

from services import Busy, Refused, Services

drill = importlib.import_module(os.environ.get("DRILL", "drill"))


def go(problems, tries=3):
    services, slept = Services(problems), []
    outcome = drill.run(drill.scan_booking(services), drill.waits(1, 2, tries), slept.append)
    return services, outcome, slept


class Drill(unittest.TestCase):
    def test_waits_grow(self):
        self.assertEqual(drill.waits(1, 2, 3), [1, 2, 4])
        self.assertEqual(drill.waits(5, 1, 2), [5, 5])
        self.assertEqual(drill.waits(1, 2, 0), [])

    def test_attempt_tries_again_only_when_busy(self):
        services, slept = Services({"a": ["busy", "busy"], "b": ["no"], "c": ["busy"] * 9}), []
        self.assertEqual(drill.attempt(lambda: services.do("a"), [1, 2, 4], slept.append), 3)
        self.assertEqual(slept, [1, 2])
        with self.assertRaises(Refused):
            drill.attempt(lambda: services.do("b"), [1, 2, 4], slept.append)
        self.assertEqual(slept, [1, 2])
        with self.assertRaises(Busy):
            drill.attempt(lambda: services.do("c"), [1, 2], slept.append)
        self.assertEqual(services.calls.count("do c") + services.calls.count("c"), 3)

    def test_a_normal_day(self):
        services, outcome, slept = go({})
        self.assertEqual(outcome.status, "done")
        self.assertEqual(outcome.log, ["room: ok", "scanner: ok", "deposit: ok", "text: ok"])
        self.assertEqual((services.active, slept), ({"room", "scanner", "deposit", "text"}, []))

    def test_no_scanner_means_no_deposit(self):
        services, outcome, _ = go({"scanner": ["no"]})
        self.assertEqual(outcome.status, "undone")
        self.assertNotIn("deposit", services.calls)
        self.assertEqual(services.active, set())

    def test_undo_goes_backwards(self):
        services, outcome, _ = go({"text": ["no"]})
        self.assertEqual(services.calls[-3:], ["undo deposit", "undo scanner", "undo room"])
        self.assertEqual(outcome.log[3:], ["text: failed", "undo deposit: ok", "undo scanner: ok", "undo room: ok"])

    def test_a_failed_undo_is_never_silent(self):
        services, outcome, _ = go({"text": ["no"], "undo deposit": ["no"]})
        self.assertEqual(outcome.status, "needs a person")
        self.assertIn("undo deposit: failed", outcome.log)
        self.assertEqual(services.active, {"deposit"})

    def test_undo_also_tries_again(self):
        services, outcome, slept = go({"deposit": ["no"], "undo room": ["busy"]})
        self.assertEqual(outcome.status, "undone")
        self.assertEqual((services.active, slept), (set(), [1]))


if __name__ == "__main__":
    unittest.main()
