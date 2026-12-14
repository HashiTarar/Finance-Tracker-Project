"""Local-first persistent expense storage and JSON API.

SQLite is the authoritative source for the *live* dashboard, distinct from the
immutable synthetic CSV/Oracle/Power BI demonstration baseline. No external
services or Python packages are required.
"""
from __future__ import annotations

import csv
from contextlib import contextmanager
from datetime import date
from decimal import Decimal, InvalidOperation
import hmac
from pathlib import Path
import os
import sqlite3

ROOT = Path(__file__).resolve().parents[1]


class ValidationError(ValueError):
    pass


def database_path() -> Path:
    explicit = os.getenv("FINANCE_DB_PATH", "").strip()
    if explicit:
        return Path(explicit).expanduser().resolve()
    if os.name == "nt":
        base = Path(os.getenv("LOCALAPPDATA") or Path.home())
        return base / "FinanceTracker" / "finance_live.sqlite3"
    return Path.home() / ".local" / "share" / "finance-tracker" / "finance_live.sqlite3"


@contextmanager
def connect(path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(path), timeout=15)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA busy_timeout = 15000")
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")
    try:
        yield conn
        conn.commit()
    except BaseException:
        conn.rollback()
        raise
    finally:
        conn.close()


def init(path: Path) -> None:
    with connect(path) as db:
        db.executescript("""
            CREATE TABLE IF NOT EXISTS categories (
                name TEXT PRIMARY KEY NOT NULL
            );
            CREATE TABLE IF NOT EXISTS expenses (
                transaction_id INTEGER PRIMARY KEY,
                transaction_date TEXT NOT NULL,
                description TEXT NOT NULL,
                category TEXT NOT NULL REFERENCES categories(name),
                amount_cents INTEGER NOT NULL CHECK(amount_cents > 0),
                payment_method TEXT NOT NULL,
                transaction_type TEXT NOT NULL CHECK(transaction_type IN ('Expense','Refund')),
                merchant TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS budgets (
                month_start TEXT NOT NULL,
                category TEXT NOT NULL REFERENCES categories(name),
                amount_cents INTEGER NOT NULL CHECK(amount_cents >= 0),
                PRIMARY KEY(month_start, category)
            );
            CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, val INTEGER NOT NULL);
        """)
        # A committed seed flag preserves legitimately empty edited databases.
        if db.execute("SELECT 1 FROM meta WHERE key='version'").fetchone() is None:
            with (ROOT / "data/clean/monthly_budgets_clean.csv").open(newline="", encoding="utf-8-sig") as f:
                budgets = list(csv.DictReader(f))
            with (ROOT / "data/clean/expenses_clean.csv").open(newline="", encoding="utf-8-sig") as f:
                expenses = list(csv.DictReader(f))
            if len(budgets) != 132 or len(expenses) != 1000:
                raise RuntimeError("Project sample data is incomplete; re-extract the full repository.")
            db.executemany("INSERT INTO categories(name) VALUES (?)",
                           [(category,) for category in sorted({x["category"] for x in budgets})])
            db.executemany(
                "INSERT INTO budgets(month_start,category,amount_cents) VALUES (?,?,?)",
                [(r["month_start"], r["category"], cents(r["budget_amount"], allow_zero=True)) for r in budgets]
            )
            db.executemany(
                """INSERT INTO expenses(transaction_id,transaction_date,description,
                   category,amount_cents,payment_method,transaction_type,merchant)
                   VALUES (?,?,?,?,?,?,?,?)""",
                [(int(r["transaction_id"]), r["transaction_date"], r["description"],
                  r["category"], cents(r["amount"]), r["payment_method"],
                  r["transaction_type"], r["merchant"]) for r in expenses]
            )
            db.execute("INSERT INTO meta(key,val) VALUES ('version',1)")


def cents(value: object, allow_zero: bool = False) -> int:
    if isinstance(value, bool) or not isinstance(value, (str, int, float, Decimal)):
        raise ValidationError("Amount must be a valid number.")
    try:
        num = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise ValidationError("Amount must be a valid number.") from None
    if not num.is_finite() or num > 10_000_000 or (num < 0 if allow_zero else num <= 0):
        raise ValidationError("Amount must be positive and at most 10,000,000.")
    converted = num * 100
    if converted != converted.to_integral_value():
        raise ValidationError("Use no more than two decimal places.")
    return int(converted)


def required_text(data: dict, field: str, limit: int = 120) -> str:
    value = data.get(field)
    if not isinstance(value, str) or not value.strip() or len(value.strip()) > limit:
        raise ValidationError(f"{field} must have 1–{limit} characters.")
    return value.strip()


def parse_date(value: object, month: bool = False) -> str:
    if not isinstance(value, str):
        raise ValidationError("Date must be in YYYY-MM-DD format.")
    try:
        d = date.fromisoformat(value)
    except ValueError:
        raise ValidationError("Date must be in YYYY-MM-DD format.") from None
    if d.isoformat() != value or not 2000 <= d.year <= 2100:
        raise ValidationError("Date must be a valid ISO date between 2000 and 2100.")
    if month and d.day != 1:
        raise ValidationError("Budget month must start on day 01.")
    return value


def expense_fields(db: sqlite3.Connection, data: object):
    if not isinstance(data, dict):
        raise ValidationError("Expense must be a JSON object.")
    day = parse_date(data.get("transaction_date"))
    description = required_text(data, "description")
    category = required_text(data, "category")
    valid_categories = {r[0] for r in db.execute("SELECT name FROM categories")}
    if category not in valid_categories:
        raise ValidationError("Select a category already used by this project.")
    payment = required_text(data, "payment_method", 60)
    tx_type = data.get("transaction_type")
    if tx_type not in ("Expense", "Refund"):
        raise ValidationError("Transaction type must be Expense or Refund.")
    amount = cents(data.get("amount"))
    merchant = data.get("merchant") or description
    if not isinstance(merchant, str) or not merchant.strip() or len(merchant.strip()) > 120:
        raise ValidationError("Merchant must have 1–120 characters.")
    return (day, description, category, amount, payment, tx_type, merchant.strip())


def bump(db: sqlite3.Connection) -> None:
    db.execute("UPDATE meta SET val = val + 1 WHERE key = 'version'")


def version(path: Path) -> int:
    with connect(path) as db:
        return db.execute("SELECT val FROM meta WHERE key = 'version'").fetchone()[0]


def snapshot(path: Path) -> dict:
    with connect(path) as db:
        exp = [dict(r) for r in db.execute(
            """SELECT transaction_id,transaction_date,description,category,amount_cents,
                      payment_method,transaction_type,merchant
               FROM expenses ORDER BY transaction_id""")]
        budgets = [dict(r) for r in db.execute(
            "SELECT month_start,category,amount_cents FROM budgets ORDER BY month_start,category")]
        cat = [r[0] for r in db.execute("SELECT name FROM categories ORDER BY name")]
        ver = db.execute("SELECT val FROM meta WHERE key = 'version'").fetchone()[0]
    for r in exp:
        r["amount"] = round(r.pop("amount_cents") / 100, 2)
        r["net_amount"] = r["amount"] if r["transaction_type"] == "Expense" else -r["amount"]
        r["month_start"] = r["transaction_date"][:7] + "-01"
    for r in budgets:
        r["budget_amount"] = round(r.pop("amount_cents") / 100, 2)
    return {"expenses": exp, "budgets": budgets, "categories": cat, "version": ver, "mode": "live"}


def create_expense(path: Path, data: object) -> int:
    with connect(path) as db:
        fields = expense_fields(db, data)
        cur = db.execute("""INSERT INTO expenses(
          transaction_date,description,category,amount_cents,payment_method,transaction_type,merchant)
          VALUES (?,?,?,?,?,?,?)""", fields)
        bump(db)
        return int(cur.lastrowid)


def update_expense(path: Path, transaction_id: int, data: object) -> bool:
    with connect(path) as db:
        fields = expense_fields(db, data)
        cur = db.execute("""UPDATE expenses SET transaction_date=?,description=?,category=?,
          amount_cents=?,payment_method=?,transaction_type=?,merchant=?
          WHERE transaction_id=?""", (*fields, transaction_id))
        if cur.rowcount:
            bump(db)
        return cur.rowcount != 0


def delete_expense(path: Path, transaction_id: int) -> bool:
    with connect(path) as db:
        cur = db.execute("DELETE FROM expenses WHERE transaction_id=?", (transaction_id,))
        if cur.rowcount:
            bump(db)
        return cur.rowcount != 0


def update_budget(path: Path, data: object) -> bool:
    if not isinstance(data, dict):
        raise ValidationError("Budget must be a JSON object.")
    month = parse_date(data.get("month_start"), month=True)
    category = required_text(data, "category")
    amount = cents(data.get("budget_amount"), allow_zero=True)
    with connect(path) as db:
        if db.execute("SELECT 1 FROM categories WHERE name=?", (category,)).fetchone() is None:
            raise ValidationError("Select an existing category.")
        db.execute("""INSERT INTO budgets(month_start,category,amount_cents)
          VALUES (?,?,?) ON CONFLICT(month_start,category) DO UPDATE SET
          amount_cents=excluded.amount_cents""", (month, category, amount))
        bump(db)
    return True


def check_token(expected: str | None, supplied: str | None) -> bool:
    return not expected or bool(supplied and hmac.compare_digest(expected, supplied))
