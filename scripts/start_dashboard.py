#!/usr/bin/env python3
"""Secure local-first live dashboard: SQLite, CRUD API and static frontend.

The public sample CSVs remain an immutable analysis baseline. Added/edited
transactions persist separately in a private SQLite database on this machine.
For remote hosting FINANCE_API_TOKEN is mandatory, and use a persistent disk.
"""
from __future__ import annotations

import argparse
import csv
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import io
import json
import os
from pathlib import Path
import threading
from urllib.parse import urlsplit, unquote
import urllib.request
import webbrowser

import live_api

ROOT = Path(__file__).resolve().parents[1]
STATIC = frozenset({
    "/dashboard/index.html",
    "/dashboard/live.js",
    "/data/clean/expenses_clean.csv",
    "/data/clean/monthly_budgets_clean.csv",
})
REQUIRED = {
    "dashboard/index.html": None,
    "data/clean/expenses_clean.csv": 1000,
    "data/clean/monthly_budgets_clean.csv": 132,
}


def validate_files() -> None:
    for relative, expected_rows in REQUIRED.items():
        path = ROOT / relative
        if not path.is_file():
            raise FileNotFoundError(
                f"Project file missing: {relative}. Extract the COMPLETE repository ZIP."
            )
        if expected_rows is not None:
            with path.open(newline="", encoding="utf-8-sig") as f:
                count = sum(1 for _ in csv.DictReader(f))
            if count != expected_rows:
                raise ValueError(f"{relative}: expected {expected_rows} sample records, got {count}.")


class LiveDashboardHandler(SimpleHTTPRequestHandler):
    server_version = "FinanceTracker/1.0"

    def log_message(self, format, *args):
        # Avoid logging sensitive query parameters in deployed environments.
        if os.getenv("FINANCE_QUIET_HTTP") != "1":
            super().log_message(format, *args)

    def respond(self, status: int, data: dict):
        payload = json.dumps(data, ensure_ascii=False, allow_nan=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.end_headers()
        self.wfile.write(payload)

    def allowed_host(self) -> bool:
        if self.server.live_is_remote:
            return True  # Hosted reverse proxy supplies the public Host header.
        host = self.headers.get("Host", "").split(":")[0].lower()
        return host in ("localhost", "127.0.0.1", "[::1]")

    def authorized(self) -> bool:
        return live_api.check_token(
            self.server.live_token,
            self.headers.get("X-Finance-Token")
        )

    def require_authorization(self) -> bool:
        if self.authorized():
            return True
        self.respond(401, {"error": "Live database is locked. Unlock it with your private server token."})
        return False

    def require_origin(self) -> bool:
        origin = self.headers.get("Origin")
        if not origin:
            # API clients such as scripts may omit Origin; remote access still
            # requires X-Finance-Token and valid JSON.
            return True
        parsed = urlsplit(origin)
        origin_host = (parsed.netloc or "").lower()
        this_host = (self.headers.get("Host") or "").lower()
        if parsed.scheme not in ("http", "https") or origin_host != this_host:
            self.respond(403, {"error": "Cross-site writes are not allowed."})
            return False
        return True

    def do_GET(self):
        if not self.allowed_host():
            self.respond(403, {"error": "Invalid local Host header."})
            return
        route = urlsplit(self.path).path
        if route == "/":
            self.send_response(302)
            self.send_header("Location", "/dashboard/index.html")
            self.end_headers()
            return
        if route == "/api/health":
            self.respond(200, {"ok": True, "mode": "live",
                               "requires_token": bool(self.server.live_token)})
            return
        if route in ("/api/snapshot", "/api/changes", "/api/export/expenses.csv",
                     "/api/export/budgets.csv"):
            if not self.require_authorization():
                return
            try:
                if route == "/api/snapshot":
                    self.respond(200, live_api.snapshot(self.server.live_path))
                elif route == "/api/changes":
                    self.respond(200, {"version": live_api.version(self.server.live_path)})
                else:
                    self.export_csv(route)
            except (OSError, ValueError) as exc:
                self.respond(500, {"error": f"Database unavailable: {exc}"})
            return
        if route in STATIC:
            return super().do_GET()
        self.respond(404, {"error": "Not found."})

    def export_csv(self, route: str):
        rows = live_api.snapshot(self.server.live_path)
        if route.endswith("expenses.csv"):
            keys = ["transaction_id", "transaction_date", "description", "category",
                    "amount", "payment_method", "transaction_type", "merchant",
                    "month_start", "net_amount"]
            data = rows["expenses"]
        else:
            keys = ["budget_id", "month_start", "category", "budget_amount"]
            data = [
                {"budget_id": index, **row}
                for index, row in enumerate(rows["budgets"], start=1)
            ]
        buff = io.StringIO(newline="")
        out = csv.DictWriter(buff, fieldnames=keys, lineterminator="\r\n")
        out.writeheader()
        out.writerows({key: row[key] for key in keys} for row in data)
        content = buff.getvalue().encode("utf-8-sig")
        self.send_response(200)
        self.send_header("Content-Type", "text/csv; charset=utf-8")
        self.send_header("Content-Disposition", "attachment; filename=finance_live.csv")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def do_POST(self):
        self.mutate("POST")

    def do_PUT(self):
        self.mutate("PUT")

    def do_DELETE(self):
        self.mutate("DELETE")

    def mutate(self, method: str):
        if not self.allowed_host():
            self.respond(403, {"error": "Invalid local Host header."})
            return
        if not self.require_origin() or not self.require_authorization():
            return
        path = urlsplit(self.path).path
        segments = [unquote(x) for x in path.strip("/").split("/")]
        if segments[:2] != ["api", "expenses"] and segments != ["api", "budgets"]:
            self.respond(404, {"error": "Unknown API route."})
            return
        if method == "DELETE" and len(segments) != 3:
            self.respond(404, {"error": "Expense ID is required."})
            return
        if method == "POST" and segments != ["api", "expenses"]:
            self.respond(405, {"error": "Use POST /api/expenses to add an expense."})
            return
        if method == "PUT" and segments != ["api", "budgets"] and len(segments) != 3:
            self.respond(405, {"error": "Use PUT /api/expenses/ID or /api/budgets."})
            return
        try:
            if len(segments) == 3:
                tx_id = int(segments[2])
                if tx_id <= 0:
                    raise live_api.ValidationError("Expense ID must be positive.")
            else:
                tx_id = None
            if method == "DELETE":
                data = None
            else:
                if not self.headers.get("Content-Type", "").lower().startswith("application/json"):
                    self.respond(415, {"error": "Only application/json is accepted."})
                    return
                size = int(self.headers.get("Content-Length", "0"))
                if size <= 0 or size > 16_384:
                    self.respond(413, {"error": "Request body must be 1–16384 bytes."})
                    return
                data = json.loads(self.rfile.read(size).decode("utf-8"))
            if method == "POST":
                created = live_api.create_expense(self.server.live_path, data)
                self.respond(201, {"ok": True, "transaction_id": created})
            elif segments == ["api", "budgets"]:
                live_api.update_budget(self.server.live_path, data)
                self.respond(200, {"ok": True})
            elif method == "PUT":
                if live_api.update_expense(self.server.live_path, tx_id, data):
                    self.respond(200, {"ok": True})
                else:
                    self.respond(404, {"error": "Expense not found."})
            elif method == "DELETE":
                if live_api.delete_expense(self.server.live_path, tx_id):
                    self.respond(200, {"ok": True})
                else:
                    self.respond(404, {"error": "Expense not found."})
        except (ValueError, UnicodeError, json.JSONDecodeError) as exc:
            self.respond(400, {"error": str(exc)})
        except OSError:
            self.respond(500, {"error": "Database write failed; check the writable storage path."})

    def do_HEAD(self):
        route = urlsplit(self.path).path
        if route in STATIC:
            return super().do_HEAD()
        self.respond(404, {"error": "Not found."})


def make_server(host: str, port: int, db_path: Path, token: str | None):
    remote = host not in ("127.0.0.1", "localhost", "::1")
    if remote and (not token or len(token) < 20):
        raise ValueError(
            "A remote server needs a secret FINANCE_API_TOKEN of at least 20 characters."
        )
    handler = partial(LiveDashboardHandler, directory=str(ROOT))
    try:
        server = ThreadingHTTPServer((host, port), handler)
    except OSError:
        if remote or port == 0:
            raise
        print(f"Port {port} is occupied; using a free localhost port.", flush=True)
        server = ThreadingHTTPServer((host, 0), handler)
    server.live_path = db_path
    server.live_token = token
    server.live_is_remote = remote
    return server


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=int(os.getenv("PORT", "8000")))
    parser.add_argument("--host", default=os.getenv("FINANCE_HOST", "127.0.0.1"))
    parser.add_argument("--check", action="store_true", help="Smoke test the actual live HTTP API and sample files.")
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()

    validate_files()
    db_path = live_api.database_path()
    live_api.init(db_path)
    token = os.getenv("FINANCE_API_TOKEN") or None
    server = make_server(args.host, 0 if args.check else args.port, db_path, token)
    port = server.server_address[1]
    url = f"http://127.0.0.1:{port}/dashboard/index.html"
    print("Finance Tracker live SQLite dashboard", flush=True)
    print(f"Private live database: {db_path}", flush=True)
    print(f"Dashboard: {url if args.host == '127.0.0.1' else f'port {port}'}", flush=True)
    print("Close this window / press Ctrl+C to stop the dashboard server.", flush=True)
    if args.check:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            for relative in REQUIRED:
                with urllib.request.urlopen(f"http://127.0.0.1:{port}/{relative}", timeout=5) as response:
                    assert response.status == 200 and bool(response.read())
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/health", timeout=5) as response:
                assert json.load(response)["ok"]
            req = urllib.request.Request(f"http://127.0.0.1:{port}/api/snapshot",
                                         headers={"X-Finance-Token": token or ""})
            with urllib.request.urlopen(req, timeout=5) as response:
                snapshot = json.load(response)
                assert isinstance(snapshot["expenses"], list)
                assert isinstance(snapshot["budgets"], list)
                assert isinstance(snapshot["version"], int)
            print("PASS: live SQLite API, project HTML and both sample CSVs.", flush=True)
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=5)
        return
    try:
        if not args.no_browser and args.host in ("127.0.0.1", "localhost"):
            webbrowser.open(url)
        server.serve_forever(poll_interval=0.25)
    except KeyboardInterrupt:
        print("\nFinance dashboard stopped.", flush=True)
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
