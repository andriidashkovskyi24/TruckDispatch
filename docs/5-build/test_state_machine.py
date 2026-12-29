import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
import db as database  # noqa: E402
import dispatch  # noqa: E402


class OrderStateMachineTest(unittest.TestCase):
    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.conn = database.connect(str(Path(folder.name) / "sm.db"), demo_data=True)
        self.addCleanup(self.conn.close)
        dispatch.assign_dispatch_order(
            self.conn,
            dispatch.FakeMapsService(),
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

    def test_f1_cancel_in_progress_order(self) -> None:
        dispatch.apply_order_event(self.conn, "ORD-1", "accept")
        dispatch.apply_order_event(self.conn, "ORD-1", "start")
        cancelled = dispatch.apply_order_event(self.conn, "ORD-1", "cancel")
        self.assertEqual(cancelled["status"], "Cancelled")

    def test_reject_invalid_transition_after_complete(self) -> None:
        dispatch.apply_order_event(self.conn, "ORD-1", "accept")
        dispatch.apply_order_event(self.conn, "ORD-1", "start")
        dispatch.apply_order_event(self.conn, "ORD-1", "complete")
        with self.assertRaises(dispatch.DomainError) as ctx:
            dispatch.apply_order_event(self.conn, "ORD-1", "cancel")
        self.assertEqual(ctx.exception.status_code, 409)


if __name__ == "__main__":
    unittest.main()