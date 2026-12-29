# AI log

One short entry per lab — a few honest lines are enough.
If you did not use AI in a lab, write one line instead: "Lab 2 — AI not used."
Never give an AI tool passwords, keys or other people's personal data.

## Lab 1 — Requirements

| | |
|---|---|
| **Tool** | Gemini |
| **What I asked** | I shared the list of topics already taken by classmates, selected TruckDispatch (Dispatcher, Driver, DispatchOrder, Maps Service), and pasted the starter templates for README.md, use-case-diagram.puml, and docs/1-requirements/README.md to draft Lab 1. |
| **What I accepted** | The scope of 5 use cases, the UC2 Assign DispatchOrder specification with extensions (2a, 4a, 4b), business rules BR-1 and BR-2, and the PlantUML source code, verified by rendering use-case-diagram.svg on the PlantUML server. |
| **What I rejected, and why** | Rejected overly broad logistics and fleet maintenance features to keep the MVP small and manageable for Lab 5. |

## Lab 2 — Structure and data

| | |
|---|---|
| **Tool** | Gemini |
| **What I asked** | Shared the current version of docs/2-structure/README.md for TruckDispatch and asked to review structural completeness, diagrams, and alignment with the lab requirements. |
| **What I accepted** | The check for missing sections, entity relationship logic, and alignment of BR-1 and BR-2 constraints after my own review. |
| **What I rejected, and why** | Rejected phrasings that overstated the model's role and irrelevant technical steps, since I handled the final assembly and verification myself. |

## Lab 3 — Behavior

| | |
|---|---|
| **Tool** | Gemini |
| **What I asked** | Drafted docs/3-behavior/README.md for UC2 Assign DispatchOrder and DispatchOrder using the lab template, then checked the rendered diagrams and tables. |
| **What I accepted** | The Mermaid sequence and state machine structure, the filled state-event table, the F1 finding on cancelling an in-progress order, and the TC1/TC2 test cases after manual review. |
| **What I rejected, and why** | Kept the behavior scope limited to the existing BR-1 and BR-2 rules and core status transitions without adding extra services or unrequested diagrams. |

## Lab 4 — Architecture

| | |
|---|---|
| **Tool** | Gemini |
| **What I asked** | Drafted workspace.dsl and docs/4-architecture/README.md for the TruckDispatch C4 context and container views, reviewed the Light-theme SVG exports, and resolved stale diagram renders. |
| **What I accepted** | The container model aligned with Labs 1–3 (Web App, API, Database), the external Maps Service link, the responsibilities table, and ADR-001 after manual review of the diagrams. |
| **What I rejected, and why** | Excluded extra services and dark diagram variants, and fixed stale template labels and caching issues in README.md. |

## Lab 5 — Build and check

| | |
|---|---|
| **Tool** | Gemini |
| **What I asked** | Implemented the UC2 Assign DispatchOrder vertical slice, tests, documentation, and folder READMEs. |
| **What I accepted** | Validation and outbox queue logic, route estimation fallback, order cancellation check, model convergence table, and final README. |
| **What I rejected, and why** | Merged preview formatting, multi-block splits instead of a single copyable file, and the stale test placeholder. |