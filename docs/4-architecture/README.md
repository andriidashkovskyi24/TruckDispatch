# Lab 4 — Architecture

## System context view

![System context view](context.svg)

## Container view

![Container view](containers.svg)

Model source: [workspace.dsl](workspace.dsl)

## Containers

| Container | Technology | What it is responsible for |
|---|---|---|
| **Web App** | HTML, JavaScript | UI for dispatchers and drivers; no business rules |
| **API** | Python | REST endpoints, `BR-1` and `BR-2` validation, `DispatchOrder` state transitions, and `Maps Service` calls |
| **Database** | SQLite | Persistent tables from Lab 2 ERD plus queued driver notifications |

How the model agrees with Labs 1–3:
- `Dispatcher`, `Driver`, and `Maps Service` match the actors of Lab 1[cite: 99].
- `Web App`, `API`, and `Database` match the participants of the sequence diagram in Lab 3, and every message travels along a container relationship[cite: 104].

## ADR-001: Enforce BR-1 and BR-2 inside API transactions and handle Maps Service timeouts via fallback

- **Status:** Accepted
- **Context:** During `UC2 Assign DispatchOrder`, two dispatchers can assign the same driver or overlapping truck at once (`BR-1`, `BR-2`), and `Maps Service` can time out or respond slowly (extension `2a`)[cite: 99, 100].
- **Decision:** Keep all business rule checks and `DispatchOrder` status writes inside the `API` container within a single `Database` transaction, and treat `Maps Service` failures as non-blocking warnings that allow manual or cached estimates[cite: 99, 100].
- **Consequences:**
  - Prevents double-booked drivers and overlapping trucks even under concurrent requests.
  - Keeps order assignment responsive when `Maps Service` is degraded.
  - Adds transactional locking/retry handling in `API` and requires manual review when fallback estimates are used.
- **Alternatives rejected:** Client-side availability checks in `Web App` (cannot prevent races or bypasses); synchronous blocking retry loops on `Maps Service` (would stall assignment requests).