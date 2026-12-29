from __future__ import annotations

import sqlite3
from datetime import datetime, timedelta


def connect(path: str, demo_data: bool = False) -> sqlite3.Connection:
    conn = sqlite3.connect(path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    _init_schema(conn)
    if demo_data:
        seed_demo_data(conn)
    return conn


def _init_schema(conn: sqlite3.Connection) -> None:
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS dispatchers (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS drivers (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS trucks (
            id TEXT PRIMARY KEY,
            plate TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS routes (
            id TEXT PRIMARY KEY,
            origin TEXT NOT NULL,
            destination TEXT NOT NULL,
            distance_km INTEGER,
            estimated_minutes INTEGER
        );

        CREATE TABLE IF NOT EXISTS dispatch_orders (
            id TEXT PRIMARY KEY,
            dispatcher_id TEXT NOT NULL REFERENCES dispatchers(id),
            driver_id TEXT NOT NULL REFERENCES drivers(id),
            truck_id TEXT NOT NULL REFERENCES trucks(id),
            route_id TEXT NOT NULL REFERENCES routes(id),
            planned_start_at TEXT NOT NULL,
            planned_end_at TEXT NOT NULL,
            status TEXT NOT NULL,
            estimate_fallback INTEGER NOT NULL DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS outbox (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            recipient TEXT NOT NULL,
            order_id TEXT NOT NULL REFERENCES dispatch_orders(id),
            message TEXT NOT NULL
        );
        """
    )
    conn.commit()


def seed_demo_data(conn: sqlite3.Connection) -> None:
    now = datetime(2026, 12, 30, 8, 0)
    conn.executemany(
        "INSERT OR IGNORE INTO dispatchers (id, name) VALUES (?, ?)",
        [("D-1", "Oleg Dispatcher")],
    )
    conn.executemany(
        "INSERT OR IGNORE INTO drivers (id, name) VALUES (?, ?)",
        [
            ("DRV-1", "Ivan Driver"),
            ("DRV-2", "Petro Driver"),
        ],
    )
    conn.executemany(
        "INSERT OR IGNORE INTO trucks (id, plate) VALUES (?, ?)",
        [
            ("TRK-1", "BC1111AA"),
            ("TRK-2", "BC2222BB"),
        ],
    )
    conn.executemany(
        "INSERT OR IGNORE INTO routes (id, origin, destination, distance_km, estimated_minutes) VALUES (?, ?, ?, ?, ?)",
        [
            ("RT-1", "Lviv", "Kyiv", 540, 420),
            ("RT-2", "Kyiv", "Odesa", 475, 360),
            ("RT-3", "Stryi", "Uzhhorod", 210, 240),
        ],
    )
    conn.commit()
    _ = now