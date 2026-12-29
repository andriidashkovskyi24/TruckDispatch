# TruckDispatch

TruckDispatch is a small dispatch system for managing freight trips and assigning drivers to routes. Dispatchers create and assign dispatch orders, while drivers review their assigned routes, accept or decline them, and update trip progress. Today this is coordinated through phone calls, chats, and spreadsheets, which causes double assigned trucks, missed route updates, and long wait times for confirmation.

| | |
|---|---|
| **Author** | Dashkovskiy Andriy OPI-31 |
| **Roles** | Dispatcher, Driver |
| **Main use case** | UC2 Assign DispatchOrder |
| **Entity with a life cycle** | DispatchOrder: Draft, Assigned, Accepted, Declined, InProgress, Completed, Cancelled |
| **External system** | Maps Service (simulated in Lab 5) |

## Labs

| Lab | What is in it | Page |
|---|---|---|
| 1 — Requirements | use case diagram; the specification of one use case | [docs/1-requirements](docs/1-requirements/README.md) |
| 2 — Structure and data | class diagram; ERD; how one maps to the other | [docs/2-structure](docs/2-structure/README.md) |
| 3 — Behavior | one sequence diagram; one state machine with its state-event table | [docs/3-behavior](docs/3-behavior/README.md) |
| 4 — Architecture | C4 model: system context and container views; one decision record | [docs/4-architecture](docs/4-architecture/README.md) |
| 5 — Build and check | the code of the main use case, and the code compared with the models | [docs/5-build](docs/5-build/README.md) |

How AI was used: [docs/ai-log.md](docs/ai-log.md).

## Business rules

The rules of your subject area that the system must keep, whoever uses it. Write two in Lab 1; add a row whenever
you find another one (a guard or a time event of your state machine in Lab 3 is a business rule too).

| # | Rule |
|---|---|
| BR-1 | A driver can have at most one active dispatch order (Assigned, Accepted, or InProgress). |
| BR-2 | A truck can be assigned to a dispatch order only if it is available and has no overlapping active order. |