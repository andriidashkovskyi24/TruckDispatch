"""UC2 Apply for Topic — the vertical slice: API client -> API -> database.

Run:   python3 -m unittest discover -s tests -v
"""
import json
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
import api  # noqa: E402
import db as database  # noqa: E402


class ApplyForTopic(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.database_file = str(Path(folder.name) / "test.db")
        database.connect(self.database_file, demo_data=True).close()
        self.server = api.serve(None, port=0)                  # port 0: any free port
        self.address = f"http://127.0.0.1:{self.server.server_port}"
        ready = threading.Event()

        def run():  # the API runs in its own thread, with its own database connection
            api.Api.db = database.connect(self.database_file)
            ready.set()
            self.server.serve_forever(poll_interval=0.05)
            api.Api.db.close()

        thread = threading.Thread(target=run, daemon=True)
        thread.start()
        ready.wait()
        self.addCleanup(thread.join)
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)

    def call(self, method, path, body=None):
        request = urllib.request.Request(self.address + path, method=method,
                                         data=json.dumps(body).encode() if body is not None else None,
                                         headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(request) as response:
                return response.status, json.loads(response.read())
        except urllib.error.HTTPError as error:
            with error:
                return error.code, json.loads(error.read())

    def stored(self, sql):
        """Looks into the database behind the API."""
        db = database.connect(self.database_file)
        try:
            return [tuple(row) for row in db.execute(sql).fetchall()]
        finally:
            db.close()

    def test_main_success_scenario(self):
        status, topics = self.call("GET", "/topics")
        self.assertEqual((status, len(topics)), (200, 3))
        status, application = self.call("POST", "/applications",
                                        {"studentId": 1, "topicId": 2, "motivation": "I like charts."})
        self.assertEqual(status, 201)
        self.assertEqual(application["status"], "Submitted")
        status, stored = self.call("GET", f"/applications/{application['id']}")
        self.assertEqual((status, stored["topicId"], stored["studentId"]), (200, 2, 1))
        self.assertEqual(self.stored("SELECT recipient, subject FROM outbox"),        # step 6: the supervisor
                         [("o.kovalenko@uni.example", "New application for 'Dashboard of student feedback'")])

    def test_extension_4a_the_student_already_has_an_active_application(self):
        self.call("POST", "/applications", {"studentId": 1, "topicId": 2, "motivation": "first"})
        status, answer = self.call("POST", "/applications", {"studentId": 1, "topicId": 3, "motivation": "second"})
        self.assertEqual((status, answer["error"]), (409, "the student already has an active application"))
        self.assertEqual((answer["existing"]["topicId"], answer["existing"]["status"]), (2, "Submitted"))

    def test_extension_4b_the_topic_has_no_free_place(self):
        _, first = self.call("POST", "/applications", {"studentId": 1, "topicId": 2, "motivation": "first"})
        self.call("POST", f"/applications/{first['id']}/accept")
        status, answer = self.call("POST", "/applications", {"studentId": 2, "topicId": 2, "motivation": "second"})
        self.assertEqual((status, answer["error"]), (409, "the topic has no free place"))
        _, topics = self.call("GET", "/topics")
        self.assertNotIn(2, [topic["id"] for topic in topics])        # a full topic is no longer offered

    def test_decide_and_withdraw_through_the_api(self):
        _, application = self.call("POST", "/applications", {"studentId": 3, "topicId": 1, "motivation": "m"})
        status, accepted = self.call("POST", f"/applications/{application['id']}/accept")
        self.assertEqual((status, accepted["status"]), (200, "Accepted"))
        status, answer = self.call("POST", f"/applications/{application['id']}/decline")
        self.assertEqual(status, 409)                                 # Accepted x decline: reject
        status, withdrawn = self.call("POST", f"/applications/{application['id']}/withdraw")
        self.assertEqual((status, withdrawn["status"]), (200, "Withdrawn"))

    def test_unknown_things_are_not_found(self):
        self.assertEqual(self.call("POST", "/applications", {"studentId": 99, "topicId": 2, "motivation": "m"})[0], 404)
        self.assertEqual(self.call("GET", "/applications/99")[0], 404)
        self.assertEqual(self.call("POST", "/applications", {"studentId": 1})[0], 400)


if __name__ == "__main__":
    unittest.main()
