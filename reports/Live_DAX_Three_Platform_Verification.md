# VERIFIED: Actual Power BI Desktop DAX vs Python vs Oracle

**Result: 12 / 12 months PASS, maximum net difference INR 0.00.**

This is the final **live DAX-engine** result, not a projection from original CSVs and not merely decoding the saved PBIX.

### Execution evidence

- [GitHub Actions successful Windows Power BI DAX run](https://github.com/HashiTarar/Finance-Tracker-Project/actions/runs/49016833916).
- Actual Windows Power BI Desktop was installed and the genuine saved `powerbi/Personal_Expense_Tracker.pbix` was opened and loaded.
- The embedded Analysis Services dynamic local TCP listener was detected from the real `msmdsrv.exe` process.
- Microsoft ADOMD.NET executed a DAX KPI query **against the running Power BI Desktop model** and returned the annual gross/refund/net/budget values.
- A separate DAX `SUMMARIZECOLUMNS` monthly query returned 12 ISO month-start records from the loaded model.
- The Python reconciliation routine compared each actual Power BI DAX month with Python-cleaned totals and Oracle Database Free monthly exports with a 0.01 INR tolerance, and validated **all 12 as PASS**.
- Artifacts are preserved in GitHub Actions as `three-way-reconciliation-evidence`. The exact DAX export, the JSON KPI results and final report are checked into this repository.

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
