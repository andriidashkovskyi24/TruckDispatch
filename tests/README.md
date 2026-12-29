# `tests/` — Lab 5 verification

Automated tests for the `UC2 Assign DispatchOrder` vertical slice and `DispatchOrder` state machine.

| File | Coverage |
|---|---|
| `test_dispatch.py` | HTTP & SQLite vertical slice: `POST /orders` (`201`), `outbox` row insertion, and `BR-1` active driver conflict (`409`) |
| `test_state_machine.py` | State machine checks: `F1` cancelling `InProgress` and rejecting invalid transitions after `Completed` |

## Run tests

```bash
python3 -m unittest discover -s tests -v
```