"""Execute project DDL and PL/SQL on an ephemeral Oracle Free CI instance.

This script is never intended for real databases; use only an empty disposable schema.
"""
import csv
import os
import subprocess
import sys
from decimal import Decimal
from pathlib import Path

import oracledb

ROOT = Path(__file__).resolve().parents[1]


def execute_statements(cur, filename):
    source = (ROOT / "sql" / filename).read_text(encoding="utf-8")
    if filename == "budget_check.sql":
        ddl = source.rsplit("/", 1)[0].strip()
        cur.execute(ddl)
        return
    for statement in source.split(";"):
        statement = statement.strip()
        if statement:
            cur.execute(statement)


def main():
    conn = oracledb.connect(
        user=os.environ["ORACLE_USER"],
        password=os.environ["ORACLE_PASSWORD"],
        dsn=os.environ["ORACLE_DSN"],
    )
    with conn:
        with conn.cursor() as cur:
            for filename in ("schema.sql", "views.sql", "budget_check.sql"):
                execute_statements(cur, filename)
        conn.commit()

    subprocess.run(
        [sys.executable, str(ROOT / "src" / "03_load_sql.py")],
        check=True,
        cwd=ROOT,
    )

    with oracledb.connect(
        user=os.environ["ORACLE_USER"],
        password=os.environ["ORACLE_PASSWORD"],
        dsn=os.environ["ORACLE_DSN"],
    ) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM fact_expenses")
            assert cur.fetchone()[0] == 1000

            cur.execute("SELECT COUNT(*) FROM fact_monthly_budgets")
            assert cur.fetchone()[0] == 132

            cur.execute("SELECT SUM(net) FROM monthly_spending")
            oracle_total = Decimal(str(cur.fetchone()[0])).quantize(Decimal("0.01"))
            import pandas as pd

            df = pd.read_csv(ROOT / "data" / "clean" / "expenses_clean.csv")
            python_total = Decimal(str(round(df["net_amount"].sum(), 2))).quantize(Decimal("0.01"))
            assert abs(oracle_total - python_total) <= Decimal("0.01"), (
                oracle_total,
                python_total,
            )

            # Independently verify EVERY month, not just annual totals.
            cur.execute("SELECT TO_CHAR(month_start, 'YYYY-MM-DD'), net "
                        "FROM monthly_spending ORDER BY month_start")
            oracle_months = {
                month: Decimal(str(value)).quantize(Decimal("0.01"))
                for month, value in cur.fetchall()
            }
            python_months = {
                month: Decimal(str(round(float(value), 2))).quantize(Decimal("0.01"))
                for month, value in df.groupby("month_start")["net_amount"].sum().items()
            }
            assert len(oracle_months) == len(python_months) == 12
            assert set(oracle_months) == set(python_months)
            for month, expected in python_months.items():
                assert abs(oracle_months[month] - expected) <= Decimal("0.01"), (
                    month, oracle_months[month], expected
                )

            cur.execute("SELECT COUNT(*) FROM budget_actual")
            assert cur.fetchone()[0] == 132
            cur.execute(
                "SELECT budget_status FROM budget_actual "
                "WHERE month_start = DATE '2026-01-01' "
                "AND category = 'Uncategorised'"
            )
            assert cur.fetchone()[0] == "Over Budget"

            cur.callproc("dbms_output.enable")
            cur.callproc("budget_check", [1, 2026])
            lines = []
            line_var = cur.var(str, size=32767)
            status_var = cur.var(int)
            while True:
                cur.callproc("dbms_output.get_line", [line_var, status_var])
                if status_var.getvalue():
                    break
                lines.append(line_var.getvalue())

            assert len(lines) >= 10, lines
            assert any("Over Budget" in line for line in lines), lines
            assert any(line.startswith("Uncategorised: Over Budget") for line in lines), lines

            # Exercise the stored procedure for the other eleven months and
            # confirm all categories receive a status, including zero-budget ones.
            for checked_month in range(2, 13):
                cur.callproc("budget_check", [checked_month, 2026])
                output = []
                while True:
                    cur.callproc("dbms_output.get_line", [line_var, status_var])
                    if status_var.getvalue():
                        break
                    output.append(line_var.getvalue())
                assert len(output) == 11, (checked_month, output)
                assert any(text.startswith("Uncategorised:") for text in output)
                assert all(any(s in text for s in [
                    "Over Budget", "Approaching Limit",
                    "Within Budget", "No Budget Assigned"
                ]) for text in output)


            cur.execute("""
                SELECT COUNT(*) FROM fact_expenses
                WHERE transaction_date >= DATE '2026-01-01'
                AND transaction_date < DATE '2026-02-01'
            """)
            january_rows = cur.fetchone()[0]
            assert january_rows > 0

            report_dir = ROOT / "reports" / "sql_results"
            report_dir.mkdir(parents=True, exist_ok=True)
            (report_dir / "oracle_integration_status.txt").write_text(
                "ORACLE INTEGRATION: PASS\n"
                f"1000 expenses, 132 budgets, Oracle net INR {oracle_total}\n"
                f"Python net INR {python_total}\n"
                f"January transaction count: {january_rows}\n"
                "PL/SQL budget_check checked all twelve months, including over-budget zero allocation.\n"
                "Monthly Oracle versus Python: 12/12 PASS within INR 0.01.\n"
                + "\n".join(lines)
                + "\n",
                encoding="utf-8",
            )
            print("ORACLE INTEGRATION PASSED")
            print((report_dir / "oracle_integration_status.txt").read_text()[:700])


if __name__ == "__main__":
    main()
