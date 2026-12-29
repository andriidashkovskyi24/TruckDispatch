# Lab 4 — Architecture

## System context view

![System context view](context.svg)

## Container view

![Container view](containers.svg)

Model source: [workspace.dsl](workspace.dsl)

## Containers

| Container | Technology | What it is responsible for |
|---|---|---|
| **Web App** | HTML, JavaScript | User interface for dispatchers and drivers; no business rules |
| **API** | Python | REST endpoints, `BR-1` and `BR-2` checks, `DispatchOrder` state transitions, and calls to `Maps Service` |
| **Database** | SQLite | Stores tables from the Lab 2 ERD plus queued driver notifications |

How the model agrees with Labs 1–3:
- `Dispatcher`, `Driver`, and `Maps Service` match the actors of Lab 1.
- `Web App`, `API`, and `Database` match the participants of the sequence diagram in Lab 3, and every message travels along a relationship in this view.

## ADR-001: Enforce BR-1 and BR-2 inside API transactions and handle Maps Service timeouts via fallback

- **Status:** Accepted
- **Context:** During `UC2 Assign DispatchOrder`, two dispatchers can assign the same driver or an overlapping truck at the same time (`BR-1`, `BR-2`), and `Maps Service` can respond slowly or time out (extension `2a`).
- **Decision:** Run all business rule checks and `DispatchOrder` status updates inside the `API` container within one `Database` transaction, and treat `Maps Service` timeouts as non-blocking warnings that allow manual or cached estimates.
- **Consequences:**
  - Prevents double-booked drivers and overlapping trucks under concurrent requests.
  - Keeps order assignment responsive when `Maps Service` is slow or unavailable.
  - Adds transaction/locking care in `API` and requires manual review when fallback estimates are used.
- **Alternatives rejected:** Client-side checks in `Web App` (cannot prevent races or direct API calls); blocking retries on `Maps Service` (would stall dispatch assignment).
