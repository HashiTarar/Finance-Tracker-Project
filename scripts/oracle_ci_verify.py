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
                "PL/SQL budget_check(1,2026) executed and printed over-budget statuses.\n"
                + "\n".join(lines)
                + "\n",
                encoding="utf-8",
            )
            print("ORACLE INTEGRATION PASSED")
            print((report_dir / "oracle_integration_status.txt").read_text()[:700])


if __name__ == "__main__":
    main()
