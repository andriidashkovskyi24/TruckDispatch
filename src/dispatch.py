from __future__ import annotations

import sqlite3
from datetime import datetime
from enum import Enum
from typing import Protocol


class DispatchOrderStatus(str, Enum):
    ASSIGNED = "Assigned"
    ACCEPTED = "Accepted"
    IN_PROGRESS = "InProgress"
    COMPLETED = "Completed"
    CANCELLED = "Cancelled"

    def is_active(self) -> bool:
        return self in {
            DispatchOrderStatus.ASSIGNED,
            DispatchOrderStatus.ACCEPTED,
            DispatchOrderStatus.IN_PROGRESS,
        }


class MapsService(Protocol):
    def get_route_estimate(self, origin: str, destination: str) -> tuple[int, int]:
        ...


class FakeMapsService:
    def __init__(self, should_timeout: bool = False) -> None:
        self.should_timeout = should_timeout

    def get_route_estimate(self, origin: str, destination: str) -> tuple[int, int]:
        if self.should_timeout:
            raise TimeoutError("Maps Service timeout")
        estimates = {
            ("Lviv", "Kyiv"): (540, 420),
            ("Kyiv", "Odesa"): (475, 360),
            ("Stryi", "Uzhhorod"): (210, 240),
        }
        return estimates[(origin, destination)]


class DomainError(Exception):
    def __init__(self, status_code: int, message: str, existing: dict | None = None) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.message = message
        self.existing = existing


def _overlaps(a_start: datetime, a_end: datetime, b_start: datetime, b_end: datetime) -> bool:
    return a_start < b_end and b_start < a_end


def assign_dispatch_order(
    conn: sqlite3.Connection,
    maps: MapsService,
    payload: dict,
) -> dict:
    required = [
        "orderId",
        "dispatcherId",
        "driverId",
        "truckId",
        "routeId",
        "plannedStartAt",
        "plannedEndAt",
    ]
    for field_name in required:
        if field_name not in payload:
            raise DomainError(400, f"missing field: {field_name}")

    order_id = str(payload["orderId"])
    dispatcher_id = str(payload["dispatcherId"])
    driver_id = str(payload["driverId"])
    truck_id = str(payload["truckId"])
    route_id = str(payload["routeId"])
    try:
        start_at = datetime.fromisoformat(str(payload["plannedStartAt"]))
        end_at = datetime.fromisoformat(str(payload["plannedEndAt"]))
    except ValueError:
        raise DomainError(400, "dates must be in ISO format")
    if end_at <= start_at:
        raise DomainError(400, "plannedEndAt must be after plannedStartAt")

    if not conn.execute("SELECT 1 FROM dispatchers WHERE id = ?", (dispatcher_id,)).fetchone():
        raise DomainError(404, "dispatcher not found")
    if not conn.execute("SELECT 1 FROM drivers WHERE id = ?", (driver_id,)).fetchone():
        raise DomainError(404, "driver not found")
    if not conn.execute("SELECT 1 FROM trucks WHERE id = ?", (truck_id,)).fetchone():
        raise DomainError(404, "truck not found")
    route_row = conn.execute(
        "SELECT origin, destination, distance_km, estimated_minutes FROM routes WHERE id = ?",
        (route_id,),
    ).fetchone()
    if not route_row:
        raise DomainError(404, "route not found")

    # Extension 2a: Maps Service timeout fallback
    fallback_used = 0
    try:
        dist_km, est_min = maps.get_route_estimate(route_row["origin"], route_row["destination"])
    except TimeoutError:
        manual = payload.get("manualEstimate")
        if manual:
            dist_km = int(manual["distanceKm"])
            est_min = int(manual["estimatedMinutes"])
        elif route_row["distance_km"] is not None and route_row["estimated_minutes"] is not None:
            dist_km, est_min = route_row["distance_km"], route_row["estimated_minutes"]
        else:
            raise DomainError(503, "maps service timeout and no manual or cached estimate")
        fallback_used = 1

    if conn.execute("SELECT 1 FROM dispatch_orders WHERE id = ?", (order_id,)).fetchone():
        raise DomainError(409, "order id already exists")

    # BR-1 & BR-2: checked before anything is written
    active_rows = conn.execute(
        """
        SELECT id, driver_id, truck_id, planned_start_at, planned_end_at, status
        FROM dispatch_orders
        WHERE status IN ('Assigned', 'Accepted', 'InProgress')
        """
    ).fetchall()

    for row in active_rows:
        if row["driver_id"] == driver_id:
            # extension 4a: show the existing order
            raise DomainError(409, "BR-1: driver already has an active dispatch order", get_order(conn, row["id"]))
        if row["truck_id"] == truck_id and _overlaps(
            datetime.fromisoformat(row["planned_start_at"]),
            datetime.fromisoformat(row["planned_end_at"]),
            start_at,
            end_at,
        ):
            raise DomainError(409, "BR-2: truck has an overlapping active dispatch order")

    conn.execute(
        "UPDATE routes SET distance_km = ?, estimated_minutes = ? WHERE id = ?",
        (dist_km, est_min, route_id),
    )
    status = DispatchOrderStatus.ASSIGNED.value
    conn.execute(
        """
        INSERT INTO dispatch_orders (
            id, dispatcher_id, driver_id, truck_id, route_id,
            planned_start_at, planned_end_at, status, estimate_fallback
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            order_id,
            dispatcher_id,
            driver_id,
            truck_id,
            route_id,
            start_at.isoformat(),
            end_at.isoformat(),
            status,
            fallback_used,
        ),
    )
    conn.execute(
        "INSERT INTO outbox (recipient, order_id, message) VALUES (?, ?, ?)",
        (driver_id, order_id, f"Assigned order {order_id} on route {route_id}"),
    )
    conn.commit()

    return get_order(conn, order_id)


def get_order(conn: sqlite3.Connection, order_id: str) -> dict:
    row = conn.execute("SELECT * FROM dispatch_orders WHERE id = ?", (order_id,)).fetchone()
    if not row:
        raise DomainError(404, "order not found")
    return dict(row)


def apply_order_event(conn: sqlite3.Connection, order_id: str, event: str) -> dict:
    order = get_order(conn, order_id)
    current = DispatchOrderStatus(order["status"])

    if event == "assign":
        raise DomainError(409, "assign is rejected for an existing order")

    if event == "accept":
        if current == DispatchOrderStatus.ASSIGNED:
            next_status = DispatchOrderStatus.ACCEPTED
        elif current in {DispatchOrderStatus.ACCEPTED, DispatchOrderStatus.IN_PROGRESS}:
            next_status = current
        else:
            raise DomainError(409, f"accept not allowed in {current.value}")
    elif event == "start":
        if current == DispatchOrderStatus.ACCEPTED:
            next_status = DispatchOrderStatus.IN_PROGRESS
        elif current == DispatchOrderStatus.IN_PROGRESS:
            next_status = current
        else:
            raise DomainError(409, f"start not allowed in {current.value}")
    elif event == "complete":
        if current == DispatchOrderStatus.IN_PROGRESS:
            next_status = DispatchOrderStatus.COMPLETED
        elif current == DispatchOrderStatus.COMPLETED:
            next_status = current
        else:
            raise DomainError(409, f"complete not allowed in {current.value}")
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
    else:
        raise DomainError(400, f"unknown event: {event}")

    conn.execute("UPDATE dispatch_orders SET status = ? WHERE id = ?", (next_status.value, order_id))
    conn.commit()
    return get_order(conn, order_id)