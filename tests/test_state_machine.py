"""Tests that come from the state machine and the state-event table of docs/3-behavior.

Run:   python3 -m unittest discover -s tests -v
"""
import sys
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
import applications  # noqa: E402
import db as database  # noqa: E402


class StateMachineTable(unittest.TestCase):
    """The table itself: one test per transition; every other cell ("reject" or "n/a") changes nothing."""

    def test_every_transition_of_the_diagram(self):
        self.assertEqual(applications.next_state("Submitted", "accept"), "Accepted")
        self.assertEqual(applications.next_state("Submitted", "decline"), "Declined")
        self.assertEqual(applications.next_state("Submitted", "withdraw"), "Withdrawn")
        self.assertEqual(applications.next_state("Submitted", "expire"), "Expired")
        self.assertEqual(applications.next_state("Accepted", "withdraw"), "Withdrawn")   # finding F1

    def test_every_other_pair_is_rejected(self):
        states = ["Submitted", "Accepted", "Declined", "Withdrawn", "Expired"]
        events = ["accept", "decline", "withdraw", "expire"]
        allowed = set(applications.TRANSITIONS)
        self.assertEqual(len(allowed), 5)
        for state in states:
            for event in events:
                if (state, event) not in allowed:
                    with self.assertRaises(applications.NotAllowed, msg=f"{state} x {event}"):
                        applications.next_state(state, event)


class LifeCycleInTheDatabase(unittest.TestCase):
    """The same life cycle through the real operations, with the guard and the effects."""

    def setUp(self):
        self.db = database.connect(":memory:", demo_data=True)
        self.now = datetime(2026, 12, 1, 10, 0, tzinfo=timezone.utc)
        self.addCleanup(self.db.close)

    def apply(self, student_id, topic_id):
        return applications.apply(self.db, student_id, topic_id, "I built a similar project last year.", self.now)

    def test_tc1_accept(self):
        application = self.apply(1, 2)
        self.assertEqual(applications.change(self.db, application["id"], "accept")["status"], "Accepted")

    def test_tc2_guard_no_free_place(self):
        first, second = self.apply(1, 2), self.apply(2, 2)       # topic 2 has one place
        applications.change(self.db, first["id"], "accept")
        with self.assertRaises(applications.NotAllowed):
            applications.change(self.db, second["id"], "accept")
        self.assertEqual(applications.get(self.db, second["id"])["status"], "Submitted")

    def test_tc3_withdraw_after_acceptance_frees_the_place(self):   # finding F1
        application = self.apply(1, 2)
        applications.change(self.db, application["id"], "accept")
        self.assertEqual(applications.free_places(self.db, 2), 0)
        withdrawn = applications.change(self.db, application["id"], "withdraw")
        self.assertEqual(withdrawn["status"], "Withdrawn")
        self.assertEqual(applications.free_places(self.db, 2), 1)

    def test_tc4_accept_after_withdrawal_is_rejected(self):         # finding F2
        application = self.apply(1, 2)
        applications.change(self.db, application["id"], "withdraw")
        with self.assertRaises(applications.NotAllowed):
            applications.change(self.db, application["id"], "accept")
        self.assertEqual(applications.get(self.db, application["id"])["status"], "Withdrawn")

    def test_tc5_expires_after_seven_days(self):
        application = self.apply(1, 2)
        self.assertEqual(applications.expire_old(self.db, self.now + timedelta(days=6, hours=23)), [])
        expired = applications.expire_old(self.db, self.now + timedelta(days=7))
        self.assertEqual([a["status"] for a in expired], ["Expired"])
        self.assertEqual(applications.get(self.db, application["id"])["status"], "Expired")


if __name__ == "__main__":
    unittest.main()
