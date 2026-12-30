# AI log

One short entry per lab — a few honest lines are enough.
If you did not use AI in a lab, write one line instead: "Lab 2 — AI not used."
Never give an AI tool passwords, keys or other people's personal data.
## Lab 1 — Requirements

| | |
|---|---|
| **Tool** | Gemini |
| **What I asked** | Review my draft of Lab 1 for TruckDispatch against the starter structure and use case rules. |
| **What I accepted** | Checks on the 5 use cases, UC2 extensions, BR-1/BR-2 wording, and PlantUML syntax after rendering. |
| **What I rejected, and why** | Broad logistics and fleet maintenance additions, to keep the system small. |

## Lab 2 — Structure and data

| | |
|---|---|
| **Tool** | Gemini |
| **What I asked** | Review `docs/2-structure/README.md` for completeness and alignment with the lab requirements. |
| **What I accepted** | Notes on missing sections, relationship logic, and BR-1/BR-2 constraints. |
| **What I rejected, and why** | Wording that overstated the model, and irrelevant technical steps. |

## Lab 3 — Behavior

| | |
|---|---|
| **Tool** | Gemini |
| **What I asked** | Review my draft of Lab 3 (sequence diagram, state machine, state-event table) for UC2 and `DispatchOrder`. |
| **What I accepted** | Consistency checks on finding F1 and tests TC1/TC2 after verifying them against the rules. |
| **What I rejected, and why** | Extra services and diagrams, to stay within the existing rules and states. |

## Lab 4 — Architecture

| | |
|---|---|
| **Tool** | Gemini |
| **What I asked** | Review my `workspace.dsl` draft and Lab 4 page (context and container views, ADR-001). |
| **What I accepted** | Checks on the container model, Maps Service link, responsibilities table, and ADR-001 framing after inspecting the SVGs. |
| **What I rejected, and why** | Extra services and dark diagram versions, which were not needed. |

## Lab 5 — Build and check

| | |
|---|---|
| **Tool** | Gemini |
| **What I asked** | Help implement and verify the `UC2 Assign DispatchOrder` vertical slice, tests, and documentation against the lab guide. |
| **What I accepted** | `BR-1`/`BR-2` checks, `outbox` queue, server startup, route estimation fallback, ignoring duplicate `cancel`, tests, and the README with the reconciliation table. |
| **What I rejected, and why** | Splitting output into multiple blocks instead of full files, the stale test placeholder, and three extra tests beyond the required scope. |