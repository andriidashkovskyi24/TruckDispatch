# AI log

One short entry per lab — a few honest lines are enough.
If you did not use AI in a lab, write one line instead: "Lab 2 — AI not used."
Never give an AI tool passwords, keys or other people's personal data.

## Lab 1 — Requirements

| | |
|---|---|
| **Tool** | Gemini |
| **What I asked** | Draft Lab 1 for TruckDispatch using the starter templates. |
| **What I accepted** | The 5 use cases, the UC2 specification with extensions 2a, 4a, 4b, rules BR-1 and BR-2, and the PlantUML code, after rendering the diagram. |
| **What I rejected, and why** | Broad logistics and fleet maintenance features, to keep the system small. |

## Lab 2 — Structure and data

| | |
|---|---|
| **Tool** | Gemini |
| **What I asked** | Review docs/2-structure/README.md for completeness and agreement with the lab requirements. |
| **What I accepted** | Notes on missing sections, relationship logic and the BR-1 and BR-2 constraints. |
| **What I rejected, and why** | Wording that overstated the model, and irrelevant technical steps. |

## Lab 3 — Behavior

| | |
|---|---|
| **Tool** | Gemini |
| **What I asked** | Draft the Lab 3 page for UC2 and DispatchOrder using the template. |
| **What I accepted** | The sequence diagram, state machine, state-event table, finding F1 and tests TC1/TC2, after checking them. |
| **What I rejected, and why** | Extra services and diagrams, to stay within the existing rules and states. |

## Lab 4 — Architecture

| | |
|---|---|
| **Tool** | Gemini |
| **What I asked** | Draft workspace.dsl and the Lab 4 page with context and container views. |
| **What I accepted** | The container model, the Maps Service link, the responsibilities table and ADR-001, after reviewing the diagrams. |
| **What I rejected, and why** | Extra services and dark diagram versions, which were not needed. |

## Lab 5 — Build and check

| | |
|---|---|
| **Tool** | Gemini |
| **What I asked** | Implemented the `UC2 Assign DispatchOrder` vertical slice with tests and documentation, checked it against the lab guide, and fixed issues. |
| **What I accepted** | `BR-1`/`BR-2` checks, `outbox` queue, server startup, route estimation fallback, ignoring duplicate `cancel`, tests, and the README with a 12-row reconciliation table. |
| **What I rejected, and why** | Splitting output into multiple blocks instead of full files, and the stale test placeholder. Three extra tests, since four are enough for the requirements. |