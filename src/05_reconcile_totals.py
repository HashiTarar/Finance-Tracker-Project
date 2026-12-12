"""Audit source-cleaning adjustments and reconcile independent monthly exports.

A normal run uses the committed Oracle and Power BI exports as historical evidence.
Use --python-only in Python-only CI so pre-existing exports are not mistaken for
executions performed by that workflow. Use --strict after refreshing BOTH
independent exports to fail on missing, invalid or mismatched monthly results.
"""
from pathlib import Path
import argparse
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def load_monthly_export(path: Path, label: str, expected_months: set[str]) -> pd.Series:
    frame = pd.read_csv(path)
    if not {"month_start", "net"}.issubset(frame.columns):
        raise ValueError(f"{label} export must contain month_start and net: {path}")
    frame["month_start"] = pd.to_datetime(
        frame["month_start"], format="%Y-%m-%d", errors="raise"
    ).dt.strftime("%Y-%m-%d")
    if frame["month_start"].duplicated().any():
        raise ValueError(f"{label} export has duplicate months: {path}")
    frame["net"] = pd.to_numeric(frame["net"], errors="raise")
    if frame["net"].isna().any():
        raise ValueError(f"{label} export has missing net values: {path}")
    actual = set(frame["month_start"])
    if actual != expected_months:
        raise ValueError(
            f"{label} export has missing months {sorted(expected_months - actual)} "
            f"or unexpected months {sorted(actual - expected_months)}"
        )
    return frame.set_index("month_start")["net"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--python-only", action="store_true",
        help="Audit source adjustments without treating stored Oracle/Power BI CSVs as freshly executed",
    )
    parser.add_argument(
        "--strict", action="store_true",
        help="Exit nonzero unless all expected months reconcile across Python, Oracle and Power BI",
    )
    args = parser.parse_args()
    if args.python_only and args.strict:
        parser.error("--python-only and --strict are mutually exclusive")

    clean = pd.read_csv(ROOT / "data/clean/expenses_clean.csv")
    raw = pd.read_csv(ROOT / "data/raw/expenses.csv")
    raw["transaction_date"] = pd.to_datetime(raw["transaction_date"], errors="coerce")
    raw["month_start"] = raw["transaction_date"].dt.to_period("M").dt.to_timestamp().dt.strftime("%Y-%m-%d")
    raw["amount"] = pd.to_numeric(raw["amount"], errors="coerce")
    raw["net"] = raw["amount"].where(raw["transaction_type"].eq("Expense"), -raw["amount"])

    months = clean.groupby("month_start")["net_amount"].sum().round(2)
    result = months.rename("python_net").to_frame()
    expected = set(result.index)
    if len(expected) != 12:
        raise ValueError(f"Expected all 12 calendar months, found {len(expected)}")
    result["source_net"] = raw.groupby("month_start")["net"].sum().reindex(result.index)
    result["cleaning_adjustments"] = (result["python_net"] - result["source_net"]).round(2)

    available = {}
    for label, relative_path in (
        ("oracle", "reports/sql_results/monthly.csv"),
        ("powerbi", "reports/powerbi_monthly.csv"),
    ):
        path = ROOT / relative_path
        available[label] = path.is_file() and not args.python_only
        result[label + "_net"] = (
            load_monthly_export(path, label, expected).reindex(result.index)
            if available[label] else float("nan")
        )

    if all(available.values()):
        mismatch = (
            (result["python_net"] - result["oracle_net"]).abs().gt(0.01)
            | (result["python_net"] - result["powerbi_net"]).abs().gt(0.01)
        )
        result["status"] = "PASS"
        result.loc[mismatch, "status"] = "FAIL"
    else:
        result["status"] = "NOT RUN"
    destination = ROOT / ("reports/python_only_reconciliation_report.csv" if args.python_only else "reports/reconciliation_report.csv")
    destination.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(destination, float_format="%.2f")
    print(result.to_string())
    if args.strict and not result["status"].eq("PASS").all():
        raise SystemExit("Strict reconciliation failed: Oracle/Power BI exports missing or mismatched")


if __name__ == "__main__":
    main()
