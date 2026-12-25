import importlib
import os
import unittest

from table import Table

drill = importlib.import_module(os.environ.get("DRILL", "drill"))
C, D, S = "Harbour Street", "2027-01-11", "2027-01-11T09:40"


class RaceTable(Table):
    """Another patient saves this slot just after you look at the table."""

    rival_saved = False

    def _rival(self):
        if (C, S) not in self.rows:
            self.rows[(C, S)] = {"clinic": C, "slot": S, "patient": "RIVAL", "status": "confirmed"}
            self.rival_saved = True

    def query(self, *args, **kwargs):
        found = super().query(*args, **kwargs)
        self._rival()
        return found

    def scan(self):
        found = super().scan()
        self._rival()
        return found


class Drill(unittest.TestCase):
    def setUp(self):
        self.t = Table()

    def test_is_live(self):
        self.assertFalse(drill.is_live(None, 0))
        self.assertTrue(drill.is_live({"status": "confirmed"}, 10**9))
        self.assertTrue(drill.is_live({"status": "held", "expires": 600}, 599))
        self.assertFalse(drill.is_live({"status": "held", "expires": 600}, 600))

    def test_only_one_patient_gets_the_slot(self):
        self.assertTrue(drill.hold(self.t, C, S, "P-1", 0))
        self.assertFalse(drill.hold(self.t, C, S, "P-2", 1))
        self.assertEqual(self.t.rows[(C, S)]["patient"], "P-1")

    def test_an_old_hold_can_be_taken(self):
        drill.hold(self.t, C, S, "P-1", 0)
        self.assertTrue(drill.hold(self.t, C, S, "P-2", 600))
        self.assertEqual(self.t.rows[(C, S)]["expires"], 1200)

    def test_no_gap_between_check_and_save(self):
        race = RaceTable()
        got_it = drill.hold(race, C, S, "P-1", 0)
        self.assertEqual(got_it, not race.rival_saved)
        self.assertEqual(race.rows[(C, S)]["patient"], "RIVAL" if race.rival_saved else "P-1")

    def test_confirm(self):
        self.assertFalse(drill.confirm(self.t, C, S, "P-1", 0))
        drill.hold(self.t, C, S, "P-1", 0)
        self.assertFalse(drill.confirm(self.t, C, S, "P-2", 10))
        self.assertFalse(drill.confirm(self.t, C, S, "P-1", 600))
        self.assertTrue(drill.confirm(self.t, C, S, "P-1", 599))
        self.assertNotIn("expires", self.t.rows[(C, S)])
        self.assertTrue(drill.confirm(self.t, C, S, "P-1", 9999))
        self.assertFalse(drill.hold(self.t, C, S, "P-2", 9999))

    def test_day_reads_one_clinic_and_one_date(self):
        for clinic, slot in [(C, f"{D}T10:20"), (C, f"{D}T09:00"), (C, "2027-01-12T09:00"), ("Mill Lane", S)]:
            drill.hold(self.t, clinic, slot, "P-1", 0)
        self.t.rows_read = 0
        self.assertEqual(drill.day(self.t, C, D, 5), [(f"{D}T09:00", "P-1", "held"), (f"{D}T10:20", "P-1", "held")])
        self.assertEqual(self.t.rows_read, 2)
        self.assertEqual(drill.day(self.t, C, D, 600), [])

    def test_free_slots(self):
        drill.hold(self.t, C, S, "P-1", 0)
        self.assertEqual(drill.free_slots(self.t, C, D, ["09:00", "09:40", "10:20"], 5), ["09:00", "10:20"])
        self.assertEqual(drill.free_slots(self.t, C, D, ["09:40"], 600), ["09:40"])


if __name__ == "__main__":
    unittest.main()
