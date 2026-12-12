# VERIFIED: Actual Power BI Desktop DAX vs Python vs Oracle

**Result: 12 / 12 months PASS, maximum net difference INR 0.00.**

This is the final **live DAX-engine** result, not a projection from original CSVs and not merely decoding the saved PBIX.

### Execution evidence

- [latest successful Windows Power BI DAX run](https://github.com/HashiTarar/Finance-Tracker-Project/actions/runs/49023916058).
- Actual Windows Power BI Desktop was installed and the genuine saved `powerbi/Personal_Expense_Tracker.pbix` was opened and loaded.
- The embedded Analysis Services dynamic local TCP listener was detected from the real `msmdsrv.exe` process.
- Microsoft ADOMD.NET executed a DAX KPI query **against the running Power BI Desktop model** and returned the annual gross/refund/net/budget values.
- A separate DAX `SUMMARIZECOLUMNS` monthly query returned 12 ISO month-start records from the loaded model.
- The final run independently queried `Previous Month Spending` and `MoM Growth %` for all 12 months; it proved January's previous-month value is BLANK, and every later previous-month value matches the preceding month's independently exported net. These live time-intelligence checks all passed.
- The Python reconciliation routine compared each actual Power BI DAX month with Python-cleaned totals and Oracle Database Free monthly exports with a 0.01 INR tolerance, and validated **all 12 as PASS**.
- The fresh execution's exact DAX export, live KPI JSON, 12-month time-intelligence JSON and reconciliation report are in the [GitHub Actions evidence artifact](https://github.com/HashiTarar/Finance-Tracker-Project/actions/runs/49023916058/artifacts/16638935552). The checked-in CSVs also preserve historically matching figures, but are not claimed to be newly written by that Windows runner.

### Verified live Power BI DAX results

| KPI | Value |
|---|---:|
| Gross Expenses | INR 437,139.49 |
| Refunds | INR 25,891.15 |
| Net Expenses | INR 411,248.34 |
| Total Budget | INR 300,000.00 |
| Accepted Transaction Count | 1,000 |
| Python/Oracle/Power BI monthly matches | **12 / 12 PASS** |
| Maximum difference | **INR 0.00** |

### Audit trail

- `reports/powerbi_monthly.csv` - **actual** live Power BI Desktop DAX query export.
- `reports/powerbi_live_kpis.json` - **actual** live Power BI Desktop DAX KPI result.
- `reports/reconciliation_report.csv` - cleaned source adjustment, Python, Oracle and Power BI values month by month.
- `reports/powerbi_embedded_monthly_reconciliation.csv` - **separate** validation of the actual saved PBIX's embedded VertiPaq data; this also passed 12/12 but is not used to simulate live DAX.

All finance data is synthetic; the workflow does not expose passwords, financial accounts, or real payment records.
