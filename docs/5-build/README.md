# Lab 5 — Build and check

## What was built

Implemented `UC2 Assign DispatchOrder` as a vertical slice from the HTTP request through the business rules down to a SQLite database, including `BR-1`/`BR-2` checks, a `Maps Service` fallback and `DispatchOrder` state transitions.

| File | What it is | Model it follows |
|---|---|---|
| `src/api.py` | HTTP server for `/orders` and order events | Lab 4 `API` container |
| `src/db.py` | SQLite schema, demo data, `outbox` table | Lab 2 ERD, Lab 4 `Database` container |
| `src/dispatch.py` | assignment, business rules, state transitions | Lab 1 `UC2`, Lab 3 diagrams |
| `tests/test_dispatch.py` | success, `outbox` row and `BR-1` refusal over HTTP | Lab 1 `UC2` |
| `tests/test_state_machine.py` | cancel `InProgress`, refuse cancel after `Completed` | Lab 3 state machine |

## How to run it

Python 3, standard library only. The commands are for Windows PowerShell; on macOS and Linux use `python3`.

Start the server (it creates `dispatch.db` with demo data):

```powershell
python src/api.py
```

Run the tests:

```powershell
python -m unittest discover -s tests -v
```

A request that succeeds (in a second terminal):

```powershell
$body = '{"orderId":"ORD-1","dispatcherId":"D-1","driverId":"DRV-1","truckId":"TRK-1","routeId":"RT-1","plannedStartAt":"2026-12-30T08:00:00","plannedEndAt":"2026-12-30T12:00:00"}'
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/orders -Body $body
```

Answer: `201`, the order with `"status": "Assigned"`.

A refused request (the same driver):

```powershell
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/orders -Body $body.Replace("ORD-1","ORD-2")
```

Answer: `409`, `"error": "BR-1: driver already has an active dispatch order"` and the existing order in `"existing"`.

## The state machine in the code

File: `src/dispatch.py`, function: `apply_order_event` (the `cancel` event).

```python
    elif event == "cancel":
        if current in {
            DispatchOrderStatus.ASSIGNED,
            DispatchOrderStatus.ACCEPTED,
            DispatchOrderStatus.IN_PROGRESS,
        }:
            next_status = DispatchOrderStatus.CANCELLED
        elif current == DispatchOrderStatus.CANCELLED:
            next_status = current  # repeated cancel is ignored
        else:
            raise DomainError(409, f"cancel not allowed in {current.value}")
```

## Code against the models

| # | In the models | In the code | Verdict | Decision |
|---|---|---|---|---|
| 1 | Lab 1 `UC2`, steps 4–6 | `assign_dispatch_order` checks `BR-1`/`BR-2`, stores `Assigned`, queues a notification | Convergence | Accept |
| 2 | Lab 1 extension `4a`: show the existing order | the first version returned only a message; now returns `existing` | Divergence | Fixed the code |
| 3 | Lab 1 extension `2a`: manual or cached estimate | the first version had no cached estimate; now uses `routes` | Divergence | Fixed the code |
| 4 | Lab 3: `Cancelled × cancelOrder` is ignore | the first version answered `409`; now ignored | Divergence | Fixed the code |
| 5 | Lab 1, step 2: list eligible drivers | no such operation | Absence | Accept: `driverId` comes in the request, so the dispatcher gets no list |
| 6 | Lab 1: the driver can decline an order | no event or state, also missing in Lab 3 | Absence | Accept for now: a driver cannot refuse an order |
| 7 | Lab 1: the dispatcher is signed in | no sign-in | Absence | Accept for this lab: anyone can act as a dispatcher |
| 8 | Lab 3: `POST /dispatch-orders/{id}/assign` | `POST /orders` | Divergence | Accept for now: the diagram is out of date |
| 9 | Lab 2 ERD: integer ids, `email`, `license_number`, `plate_number`, `capacity_kg`, `is_available` | text ids, `plate`, other columns not created | Divergence | Accept: the slice does not use them, but the schema is incomplete |
| 10 | Lab 2 ERD: no notification table or fallback flag | `outbox` table, `estimate_fallback` column | Divergence | Accept: needed for `UC2`, the ERD lacks them |
| 11 | Lab 4: `Web App` container | not built | Absence | Accept: one slice through the API first |
| 12 | Lab 4: `Maps Service` over HTTPS | `FakeMapsService` | Absence | Accept: tests need no network |

**What the comparison showed.** The `BR-1`/`BR-2` checks and the status names agree with the models. Three differences were fixed in the code (rows 2–4). The rest are limits of this slice or places where the earlier models still need work.