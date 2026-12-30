# AI log

One short entry per lab — a few honest lines are enough.
If you did not use AI in a lab, write one line instead: "Lab 2 — AI not used."
Never give an AI tool passwords, keys or other people's personal data.

## Lab 1 — Requirements

| | |
|---|---|
| **Tool** | Gemini |
| **What I asked** | Look over my Lab 1 draft for TruckDispatch. |
| **What I accepted** | Fixes to the 5 use cases and PlantUML syntax. |
| **What I rejected, and why** | Extra fleet features, to keep the system small. |

## Lab 2 — Structure and data

| | |
|---|---|
| **Tool** | Gemini |
| **What I asked** | Check my `docs/2-structure/README.md` draft to make sure nothing was missing. |
| **What I accepted** | Notes on relationships, missing sections, and BR-1/BR-2 constraints, since they matched the requirements. |
| **What I rejected, and why** | Overly grand wording about the model and extra technical steps that aren't needed yet. |

## Lab 3 — Behavior

| | |
|---|---|
| **Tool** | Gemini |
| **What I asked** | Review my Lab 3 draft for UC2 and DispatchOrder. |
| **What I accepted** | Checks on finding F1 and tests TC1/TC2. |
| **What I rejected, and why** | Extra services and diagrams. |

## Lab 4 — Architecture

| | |
|---|---|
| **Tool** | Gemini |
| **What I asked** | Check my `workspace.dsl` draft and Lab 4 page along with ADR-001. |
| **What I accepted** | Fixes to containers, the Maps Service link, the responsibilities table, and ADR-001 framing after checking the SVGs myself. |
| **What I rejected, and why** | New services and dark diagrams, since I don't need them. |

## Lab 5 — Build and check

| | |
|---|---|
| **Tool** | Gemini |
| **What I asked** | Help finish up the UC2 Assign DispatchOrder vertical slice, tests, and README. |
| **What I accepted** | BR-1/BR-2 checks, outbox, server startup, route fallback, ignoring duplicate cancels, tests, and the reconciliation table. |
| **What I rejected, and why** | Splitting files into snippets instead of full code, a stale test placeholder, and 3 extra tests beyond the requirements. |