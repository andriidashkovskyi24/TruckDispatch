from __future__ import annotations

import json
import sqlite3
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

import dispatch


class Api(BaseHTTPRequestHandler):
    db: sqlite3.Connection
    maps: dispatch.MapsService = dispatch.FakeMapsService()

    def _read_json(self) -> dict:
        length = int(self.headers.get("Content-Length", "0"))
        if length == 0:
            return {}
        raw = self.rfile.read(length).decode("utf-8")
        return json.loads(raw)

    def _send_json(self, code: int, payload: object) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        path = urlparse(self.path).path
        try:
            if path == "/orders":
                rows = self.db.execute("SELECT * FROM dispatch_orders").fetchall()
                self._send_json(200, [dict(r) for r in rows])
                return
            if path.startswith("/orders/"):
                order_id = path.split("/", 2)[2]
                self._send_json(200, dispatch.get_order(self.db, order_id))
                return
            self._send_json(404, {"error": "not found"})
        except dispatch.DomainError as err:
            self._send_json(err.status_code, {"error": err.message})

    def do_POST(self) -> None:
        path = urlparse(self.path).path
        try:
            payload = self._read_json()
            if path == "/orders":
                order = dispatch.assign_dispatch_order(self.db, self.maps, payload)
                self._send_json(201, order)
                return
            parts = path.strip("/").split("/")
            if len(parts) == 3 and parts[0] == "orders":
                order_id, event = parts[1], parts[2]
                order = dispatch.apply_order_event(self.db, order_id, event)
                self._send_json(200, order)
                return
            self._send_json(404, {"error": "not found"})
        except dispatch.DomainError as err:
            self._send_json(err.status_code, {"error": err.message})

    def log_message(self, format: str, *args: object) -> None:
        return


def serve(db_path: str | None, port: int = 0) -> ThreadingHTTPServer:
    _ = db_path
    return ThreadingHTTPServer(("127.0.0.1", port), Api)