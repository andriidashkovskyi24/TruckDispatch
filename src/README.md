# `src/` — Lab 5 vertical slice

Implementation of `UC2 Assign DispatchOrder` using Python 3 standard library only (tested on Python 3.14).

| File | Responsibility |
|---|---|
| `api.py` | HTTP handler and server wrapper for `/orders` and order events |
| `db.py` | SQLite schema, connection setup, demo data, and `outbox` queue |
| `dispatch.py` | `DispatchOrderStatus`, `FakeMapsService`, `assign_dispatch_order` (`BR-1`/`BR-2` + fallback), and `apply_order_event` |

## Smoke check

```bash
python3 -c "import tempfile, pathlib, sys; sys.path.insert(0, 'src'); import db, dispatch; p = pathlib.Path(tempfile.mkdtemp()) / 'demo.db'; conn = db.connect(str(p), demo_data=True); order = dispatch.assign_dispatch_order(conn, dispatch.FakeMapsService(), {'orderId': 'ORD-1', 'dispatcherId': 'D-1', 'driverId': 'DRV-1', 'truckId': 'TRK-1', 'routeId': 'RT-1', 'plannedStartAt': '2026-12-30T08:00:00', 'plannedEndAt': '2026-12-30T12:00:00'}); print(order['id'], order['status']); conn.close()"
```