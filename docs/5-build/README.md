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
```

```bash
python3 -m unittest discover -s tests -v
```

* Main success scenario: `POST /orders` with `ORD-1`, `DRV-1`, `TRK-1`, `RT-1` returns `201`, sets `status` to `Assigned`, and inserts `("DRV-1", "ORD-1")` into `outbox`.
* Refused request: `POST /orders` with `ORD-2` for the same active driver `DRV-1` returns `409` (`BR-1: driver already has an active dispatch order`).

## The state machine in the code

File: `src/dispatch.py`, function: `apply_order_event`.

```python
    elif event == "cancel":
        if current in {
            DispatchOrderStatus.ASSIGNED,
            DispatchOrderStatus.ACCEPTED,
            DispatchOrderStatus.IN_PROGRESS,
        }:
            next_status = DispatchOrderStatus.CANCELLED
        else:
            raise DomainError(409, f"cancel not allowed in {current.value}")
```

## Code against the models

Each row compares one thing in the models with the code. **Convergence** — the code is as designed.
**Divergence** — the code has something the models do not. **Absence** — the models have something the code does not.
Every difference has a decision: fix the code, fix the model, or accept it with a reason.

| # | In the models | In the code | Verdict | Decision |
|---|---|---|---|---|
| 1 | `UC2` checks `BR-1`/`BR-2`, stores `Assigned`, queues notification | `assign_dispatch_order` validates `BR-1`/`BR-2`, inserts order and `outbox` row | Convergence | Accept as is |
| 2 | Extension `2a` fallback when `Maps Service` times out | `FakeMapsService` + `manualEstimate` fallback sets `estimate_fallback` | Convergence | Accept as is |
| 3 | `DispatchOrderStatus` enum (`Assigned`..`Cancelled`) | `DispatchOrderStatus(str, Enum)` with `is_active()` | Convergence | Accept as is |
| 4 | `F1` (`InProgress` -> `Cancelled`) and reject after `Completed` | `apply_order_event` cancels `InProgress` and returns `409` after `Completed` | Convergence | Accept as is |
| 5 | External `Maps Service` HTTP integration | `FakeMapsService` stub (no network call) | Absence | Accept for Lab 5 scope (deterministic tests) |
| 6 | Explicit availability flags on driver and truck in ERD | Derived from active `dispatch_orders` rows and time overlap | Divergence | Accept reason: prevents stale availability state |

**What the comparison showed.** The vertical slice closely matches the `UC2` flow, `BR-1`/`BR-2` rules, and `DispatchOrder` state transitions defined in Labs 1–3. The main differences from Lab 4 are using a local `FakeMapsService` stub instead of a live maps API and deriving resource availability dynamically from active orders rather than stored flags.