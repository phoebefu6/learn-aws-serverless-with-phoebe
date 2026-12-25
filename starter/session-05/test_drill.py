import importlib
import os
import unittest

drill = importlib.import_module(os.environ.get("DRILL", "drill"))


def ev(rid, service="a", level="INFO", time="1", version=1):
    return {"request_id": rid, "service": service, "level": level, "time": time, "version": version}


class Drill(unittest.TestCase):
    def test_read_log_skips_plain_lines(self):
        text = 'START RequestId: 1\n{"a": 1}\n\n42\n{"broken\n{"a": 2}\n'
        self.assertEqual(drill.read_log(text), [{"a": 1}, {"a": 2}])

    def test_follow(self):
        events = [ev("x", time="09:00:02"), ev("y", time="09:00:01"), ev("x", time="09:00:00")]
        self.assertEqual([e["time"] for e in drill.follow(events, "x")], ["09:00:00", "09:00:02"])
        self.assertEqual(drill.follow(events, "z"), [])

    def test_failed_requests(self):
        events = [ev("x", level="ERROR"), ev("x", level="ERROR"), ev("y", level="WARN"), {"message": "no level"}]
        self.assertEqual(drill.failed_requests(events), {"x"})

    def test_by_version_counts_failures_in_other_services(self):
        events = [ev("x", "booking", version=7), ev("x", "booking", version=7), ev("y", "booking", version=8),
                  ev("z", "booking", version=8), ev("y", "texts", "ERROR", version=4)]
        self.assertEqual(drill.by_version(events, "booking"), {7: (1, 0), 8: (2, 1)})

    def test_decide(self):
        self.assertEqual(drill.decide({8: (100, 6)}, 8), "undo")
        self.assertEqual(drill.decide({8: (100, 5)}, 8), "continue")
        self.assertEqual(drill.decide({8: (4, 4)}, 8), "wait")
        self.assertEqual(drill.decide({7: (50, 0)}, 8), "wait")

    def test_the_story_of_one_request(self):
        events = [e for n in ("api", "booking", "texts") for e in drill.read_log((drill.HERE / f"{n}.log").read_text())]
        story = drill.follow(events, "r-034")
        self.assertEqual([e["service"] for e in story], ["api", "booking", "booking", "texts"])
        self.assertEqual(story[-1]["level"], "ERROR")

    def test_the_release(self):
        events = [e for n in ("api", "booking", "texts") for e in drill.read_log((drill.HERE / f"{n}.log").read_text())]
        counts = drill.by_version(events, "booking")
        self.assertEqual(counts, {7: (52, 0), 8: (8, 8)})
        self.assertEqual(drill.decide(counts, 8), "undo")


if __name__ == "__main__":
    unittest.main()
