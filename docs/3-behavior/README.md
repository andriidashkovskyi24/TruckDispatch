# Lab 3 — Behavior

## Sequence diagram: UC2 Assign DispatchOrder

```mermaid
sequenceDiagram
    actor Dispatcher as Dispatcher
    participant Web as Web App
    participant API
    participant DB as Database
    participant Maps as Maps Service

    Dispatcher->>Web: select route, truck, driver, time window and assign
    Web->>API: POST /dispatch-orders/{id}/assign
    API->>Maps: GET route distance and estimated travel time
    alt Maps timeout (extension 2a)
        Maps-->>API: timeout / error
        API-->>Web: warning (use manual or cached estimate)
        Web-->>Dispatcher: shows warning, allows retry
    else estimate received
        Maps-->>API: distanceKm, estimatedMinutes
        API->>DB: read active orders for driver (BR-1) and overlapping orders for truck (BR-2)
        DB-->>API: rows
        alt BR-1 or BR-2 violated (extensions 4a, 4b)
            API-->>Web: 409 Conflict, with the reason
            Web-->>Dispatcher: shows conflict reason
        else assignment allowed
            API->>DB: insert/update assignment (status = Assigned) and queue driver notification
            DB-->>API: saved
            API-->>Web: 201 Created, with Assigned order
            Web-->>Dispatcher: shows Assigned status
        end
    end
```

How it follows the use case:

| Use case | In the diagram |
|---|---|
| steps 1–5 (select route/truck/driver, get estimate, validate BR-1/BR-2, store Assigned) | `Dispatcher->>Web`, `Web->>API`, `API->>Maps`, `API->>DB: read...`, `API->>DB: insert/update assignment` |
| step 6 (queue dispatch notification for driver) | `insert/update assignment (status = Assigned) and queue driver notification` |
| step 7 (show created order and status) | `201 Created, with Assigned order`, `shows Assigned status` |
| extensions 2a, 4a, 4b (Maps timeout; BR-1 driver conflict; BR-2 truck conflict) | `alt Maps timeout (extension 2a)` and `alt BR-1 or BR-2 violated (extensions 4a, 4b)` |

## State machine: DispatchOrder

```mermaid
stateDiagram-v2
    direction LR
    [*] --> Assigned : assignOrder [BR-1 & BR-2 ok]
    Assigned --> Accepted : acceptOrder
    Assigned --> Cancelled : cancelOrder
    Accepted --> InProgress : startOrder
    Accepted --> Cancelled : cancelOrder
    InProgress --> Completed : completeOrder
    InProgress --> Cancelled : cancelOrder
    Completed --> [*]
    Cancelled --> [*]
```

The states are the values of the enumeration in the [class diagram](../2-structure/README.md).

## State-event table

Every state meets every event. A cell says what happens: **→ State** (a transition), **reject** (the user gets an
error, nothing changes), **ignore** (nothing changes, no error) or **n/a** (the event cannot occur in this state).
No cell stays empty.

| State \ Event | assignOrder | acceptOrder | startOrder | completeOrder | cancelOrder |
|---|---|---|---|---|---|
| **Assigned** | reject | → Accepted | reject | reject | → Cancelled |
| **Accepted** | reject | ignore | → InProgress | reject | → Cancelled |
| **InProgress** | reject | ignore | ignore | → Completed | → Cancelled |
| **Completed** | reject | n/a | n/a | ignore | reject |
| **Cancelled** | reject | n/a | n/a | n/a | ignore |

## Findings

| # | Cell | What the table showed | Decision |
|---|---|---|---|
| **F1** | **InProgress × cancelOrder** | An order already in progress can still be cancelled, which frees the driver and truck only if `Cancelled` is treated as non-active in `BR-1` and `BR-2`. | Kept `InProgress --> Cancelled : cancelOrder` in the state machine and confirmed `BR-1`/`BR-2` exclude `Cancelled` and `Completed`. |

## Tests that follow from the model (optional now — you automate at least one in Lab 5)

| Test | Events | Expected | Covers |
|---|---|---|---|
| TC1 | `assignOrder` → `acceptOrder` → `startOrder` → `completeOrder` | Order reaches `Completed`; driver and truck are free again | the main path |
| TC2 | `assignOrder` (driver already has active order) | `409 Conflict` / rejected; state stays unchanged | a "reject" cell (`BR-1`) |