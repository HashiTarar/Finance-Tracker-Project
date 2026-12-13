#!/usr/bin/env python3
"""Start the local finance dashboard reliably with only the Python standard library.

Serves from the repository root, waits until the socket is bound, and opens
the exact port chosen. If 8000 is occupied, use a free local port instead.
"""
from __future__ import annotations

import argparse
import csv
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import threading
import urllib.request
import webbrowser

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = {
    "dashboard/index.html": None,
    "data/clean/expenses_clean.csv": 1000,
    "data/clean/monthly_budgets_clean.csv": 132,
}


def validate_files() -> None:
    """Give an actionable error if a partial ZIP/extraction lacks data."""
    for relative, expected_rows in REQUIRED.items():
        path = ROOT / relative
        if not path.is_file():
            raise FileNotFoundError(
                f"Required project file not found: {relative}\n"
                "Download/extract the COMPLETE repository, not just dashboard/index.html.\n"
                "If you deleted clean data, run: python src/02_clean_data.py"
            )
        if expected_rows is not None:
            with path.open(newline="", encoding="utf-8-sig") as handle:
                rows = csv.DictReader(handle)
                count = sum(1 for _ in rows)
            if count != expected_rows:
                raise ValueError(
                    f"{relative} contains {count} rows (expected {expected_rows}). "
                    "Regenerate data with python src/01_generate_data.py then "
                    "python src/02_clean_data.py"
                )


def make_server(preferred_port: int = 8000) -> ThreadingHTTPServer:
    handler = partial(SimpleHTTPRequestHandler, directory=str(ROOT))
    try:
        return ThreadingHTTPServer(("127.0.0.1", preferred_port), handler)
    except OSError as exc:
        if preferred_port == 0:
            raise
        print(f"Port {preferred_port} is occupied ({exc}); selecting a free port instead.", flush=True)
        return ThreadingHTTPServer(("127.0.0.1", 0), handler)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="Check files and HTTP fetch without launching browser.")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()

    validate_files()
    server = make_server(0 if args.check else args.port)
    port = server.server_address[1]
    url = f"http://127.0.0.1:{port}/dashboard/index.html"
    print("Personal Expense Tracker - local dashboard", flush=True)
    print(f"Repository root: {ROOT}", flush=True)
    print(f"Dashboard URL: {url}", flush=True)
    print("Keep this terminal open while using the dashboard. Press Ctrl+C to stop.", flush=True)

    if args.check:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            for relative in REQUIRED:
                fetch_url = f"http://127.0.0.1:{port}/{relative}"
                with urllib.request.urlopen(fetch_url, timeout=5) as response:
                    if response.status != 200 or not response.read(10):
                        raise RuntimeError(f"Missing or empty HTTP response: {fetch_url}")
            print("PASS: HTML and both expense/budget CSV files are served successfully.", flush=True)
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=5)
        return

    try:
        webbrowser.open(url)
        server.serve_forever(poll_interval=0.25)
    except KeyboardInterrupt:
        print("\nDashboard stopped.", flush=True)
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
