"""End-to-end tests for persistent live expenses and the localhost HTTP API."""
import json
import sys
import threading
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import live_api
import start_dashboard


def sample(date="2026-12-14", amount="88.40"):
    return {
        "transaction_date": date,
        "amount": amount,
        "description": "Local test groceries",
        "category": "Groceries",
        "merchant": "Test Merchant",
        "payment_method": "UPI",
        "transaction_type": "Expense"
    }


def test_live_sqlite_seed_crud_and_persistence(tmp_path):
    path = tmp_path / "live.sqlite3"
    live_api.init(path)
    original = live_api.snapshot(path)
    assert len(original["expenses"]) == 1000
    assert len(original["budgets"]) == 132
    assert original["version"] == 1
    expense_id = live_api.create_expense(path, sample())
    assert expense_id > 1000
    updated = live_api.snapshot(path)
    assert updated["version"] == 2
    assert len(updated["expenses"]) == 1001
    assert updated["expenses"][-1]["amount"] == 88.4
    newer = sample(amount="102.25")
    newer["transaction_type"] = "Refund"
    assert live_api.update_expense(path, expense_id, newer)
    entry = live_api.snapshot(path)["expenses"][-1]
    assert entry["net_amount"] == -102.25
    assert entry["month_start"] == "2026-12-01"
    assert live_api.update_budget(path, {
        "month_start": "2026-12-01", "category": "Groceries", "budget_amount": "999.50"
    })
    budgets = live_api.snapshot(path)["budgets"]
    assert any(b["month_start"] == "2026-12-01" and
               b["category"] == "Groceries" and b["budget_amount"] == 999.5
               for b in budgets)
    live_api.init(path)  # Restarts must not overwrite edits or seed twice.
    assert len(live_api.snapshot(path)["expenses"]) == 1001
    assert live_api.delete_expense(path, expense_id)
    assert not live_api.delete_expense(path, expense_id)
    assert not live_api.update_expense(path, expense_id, sample())
    assert len(live_api.snapshot(path)["expenses"]) == 1000
    assert live_api.snapshot(path)["version"] == 5


@pytest.mark.parametrize("bad", [
    {"amount": "0"}, {"amount": "-1"}, {"amount": "NaN"}, {"amount": "Infinity"},
    {"amount": "1.234"}, {"category": "Unknown"}, {"transaction_type": "Gamble"},
    {"transaction_date": "2026-02-30"},
    {"description": "X" * 121}, {"amount": "10000001"}
])
def test_rejects_invalid_transaction_input(tmp_path, bad):
    path = tmp_path / "live.sqlite3"
    live_api.init(path)
    values = sample()
    values.update(bad)
    with pytest.raises(live_api.ValidationError):
        live_api.create_expense(path, values)
    assert live_api.version(path) == 1


def test_local_http_api_csv_and_security(tmp_path):
    path = tmp_path / "live.sqlite3"
    live_api.init(path)
    server = start_dashboard.make_server("127.0.0.1", 0, path, None)
    worker = threading.Thread(target=server.serve_forever, daemon=True)
    worker.start()
    base = f"http://127.0.0.1:{server.server_address[1]}"
    def get(route):
        with urlopen(base + route, timeout=5) as r:
            return r.status, r.read()
    def mutation(method, route, payload=None, origin=None):
        headers = {"Content-Type": "application/json"}
        if origin: headers["Origin"] = origin
        request = Request(base + route, data=json.dumps(payload).encode() if payload is not None else None,
                          headers=headers, method=method)
        with urlopen(request, timeout=5) as r:
            return r.status, json.loads(r.read())
    try:
        for path_name in ["/dashboard/index.html", "/dashboard/live.js",
                          "/data/clean/expenses_clean.csv"]:
            code, content = get(path_name)
            assert code == 200 and len(content) > 100
        code, info = get("/api/snapshot")
        assert code == 200 and len(json.loads(info)["expenses"]) == 1000
        with pytest.raises(HTTPError) as e:
            get("/.env")
        assert e.value.code == 404
        with pytest.raises(HTTPError) as e:
            mutation("POST", "/api/expenses", sample(), origin="http://evil.test")
        assert e.value.code == 403
        code, created = mutation("POST", "/api/expenses", sample())
        assert code == 201
        newid = created["transaction_id"]
        assert json.loads(get("/api/changes")[1])["version"] == 2
        code, _ = mutation("PUT", f"/api/expenses/{newid}", sample(amount="23.67"))
        assert code == 200
        code, _ = mutation("PUT", "/api/budgets",
                           {"month_start": "2026-12-01", "category": "Food",
                            "budget_amount": "300.00"})
        assert code == 200
        code, csv_data = get("/api/export/expenses.csv")
        assert code == 200 and b"Local test groceries" in csv_data
        code, _ = mutation("DELETE", f"/api/expenses/{newid}")
        assert code == 200
        assert len(json.loads(get("/api/snapshot")[1])["expenses"]) == 1000
    finally:
        server.shutdown()
        server.server_close()
        worker.join(5)


def test_remote_requires_secret_and_valid_token(tmp_path):
    path = tmp_path / "live.sqlite3"
    live_api.init(path)
    with pytest.raises(ValueError, match="FINANCE_API_TOKEN"):
        start_dashboard.make_server("0.0.0.0", 0, path, None)
    assert live_api.check_token("a-very-secure-token", "a-very-secure-token")
    assert not live_api.check_token("a-very-secure-token", "incorrect")
