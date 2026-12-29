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
import dispatch  # noqa: E402


class DispatchVerticalSliceTest(unittest.TestCase):
    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.db_file = str(Path(folder.name) / "dispatch.db")
        database.connect(self.db_file, demo_data=True).close()

        api.Api.maps = dispatch.FakeMapsService(should_timeout=False)
        self.server = api.serve(None, port=0)
        self.address = f"http://127.0.0.1:{self.server.server_port}"
        ready = threading.Event()

        def run() -> None:
            api.Api.db = database.connect(self.db_file)
            ready.set()
            self.server.serve_forever(poll_interval=0.05)
            api.Api.db.close()

        thread = threading.Thread(target=run, daemon=True)
        thread.start()
        ready.wait()
        self.addCleanup(thread.join)
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)

    def call(self, method: str, path: str, body: dict | None = None):
        req = urllib.request.Request(
            self.address + path,
            method=method,
            data=json.dumps(body).encode() if body is not None else None,
            headers={"Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(req) as resp:
                return resp.status, json.loads(resp.read())
        except urllib.error.HTTPError as err:
            with err:
                return err.code, json.loads(err.read())

    def test_main_success_and_outbox(self) -> None:
        status, order = self.call(
            "POST",
            "/orders",
            {
                "orderId": "ORD-1",
                "dispatcherId": "D-1",
                "driverId": "DRV-1",
                "truckId": "TRK-1",
                "routeId": "RT-1",
                "plannedStartAt": "2026-12-30T08:00:00",
                "plannedEndAt": "2026-12-30T12:00:00",
            },
        )
        self.assertEqual(status, 201)
        self.assertEqual(order["status"], "Assigned")

        conn = database.connect(self.db_file)
        try:
            outbox = conn.execute("SELECT recipient, order_id FROM outbox").fetchall()
        finally:
            conn.close()
        self.assertEqual([(r["recipient"], r["order_id"]) for r in outbox], [("DRV-1", "ORD-1")])

    def test_br1_conflict_for_same_driver(self) -> None:
        self.call(
            "POST",
            "/orders",
            {
                "orderId": "ORD-1",
                "dispatcherId": "D-1",
                "driverId": "DRV-1",
                "truckId": "TRK-1",
                "routeId": "RT-1",
                "plannedStartAt": "2026-12-30T08:00:00",
                "plannedEndAt": "2026-12-30T12:00:00",
            },
        )
        status, body = self.call(
            "POST",
            "/orders",
            {
                "orderId": "ORD-2",
                "dispatcherId": "D-1",
                "driverId": "DRV-1",
                "truckId": "TRK-2",
                "routeId": "RT-2",
                "plannedStartAt": "2026-12-30T14:00:00",
                "plannedEndAt": "2026-12-30T18:00:00",
            },
        )
        self.assertEqual(status, 409)
        self.assertIn("BR-1", body["error"])


if __name__ == "__main__":
    unittest.main()