# Lab 5 — Build and check

## What was built

Implemented `UC2 Assign DispatchOrder` as a vertical slice from the HTTP API call (`src/api.py`) through the dispatch business logic (`src/dispatch.py`) down to the SQLite database and `outbox` queue (`src/db.py`), including `BR-1`/`BR-2` checks, `Maps Service` fallback, and `DispatchOrder` state transitions.

| File | What it is | Model it follows |
|---|---|---|
| `src/api.py` | HTTP handler and server wrapper for `/orders` and order events | Lab 4 C4 container diagram (`API`) |
| `src/db.py` | SQLite schema, connection setup, demo data, and `outbox` table | Lab 4 C4 container diagram (`Database`) and Lab 2 domain entities |
| `src/dispatch.py` | `DispatchOrderStatus`, `FakeMapsService`, `assign_dispatch_order` (`BR-1`/`BR-2` + fallback), and `apply_order_event` | Lab 1 `UC2` spec, Lab 2 class diagram, Lab 3 sequence & state machine diagrams |
| `tests/test_dispatch.py` | Vertical slice tests over HTTP and SQLite (`main success`, `outbox`, `BR-1` conflict) | Lab 1 `UC2` & extensions, Lab 3 test cases (`TC1`/`TC2`) |
| `tests/test_state_machine.py` | State machine tests (`F1` cancelling `InProgress`, rejecting invalid transition after `Completed`) | Lab 3 state machine, state-event table, and finding `F1` |

## How to run it

Python 3 (tested on Python 3.14, standard library only).

```bash
python3 -c "import tempfile, pathlib, sys; sys.path.insert(0, 'src'); import db, dispatch; p = pathlib.Path(tempfile.mkdtemp()) / 'demo.db'; conn = db.connect(str(p), demo_data=True); order = dispatch.assign_dispatch_order(conn, dispatch.FakeMapsService(), {'orderId': 'ORD-1', 'dispatcherId': 'D-1', 'driverId': 'DRV-1', 'truckId': 'TRK-1', 'routeId': 'RT-1', 'plannedStartAt': '2026-12-30T08:00:00', 'plannedEndAt': '2026-12-30T12:00:00'}); print(order['id'], order['status']); conn.close()"
python3 -m unittest discover -s tests -v
elif event == "cancel":
        if current in {
            DispatchOrderStatus.ASSIGNED,
            DispatchOrderStatus.ACCEPTED,
            DispatchOrderStatus.IN_PROGRESS,
        }:
            next_status = DispatchOrderStatus.CANCELLED
        else:
            raise DomainError(409, f"cancel not allowed in {current.value}")