# Genuine Power BI PBIX — verified 12-month reconciliation

**Status:** **12/12 MONTHS PASS**, all monthly differences **₹0.00** between the saved **Power BI Desktop .pbix embedded data**, Python's cleaned CSV and Oracle's actual monthly SQL export.

- Native Power BI Desktop report: `powerbi/Personal_Expense_Tracker.pbix`.
- Verification method: decode the actual compressed VertiPaq `DataModel` within that PBIX using the open-source read-only PBIXRay parser, not a source-code prediction or invented CSV.
- Executed in [latest successful GitHub Actions job](https://github.com/HashiTarar/Finance-Tracker-Project/actions/runs/49023914063).
- The check compared **all 1,000 actual stored expense rows** and **132 budget allocations**, recalculating the same gross/refund/net convention as the accepted project KPIs, then matching month by month against independently generated Python and Oracle outputs.
- The exported CSV and JSON are published in this reports folder.

| Key metric | Verified actual PBIX model |
|---|---:|
| Gross expenses | ₹4,37,139.49 |
| Refunds | ₹25,891.15 |
| Net expenses | ₹4,11,248.34 |
| Budget | ₹3,00,000.00 |
| Monthly reconciliation | **12/12 PASS** |
| Largest monthly difference | **₹0.00** |

## Important method distinction

**This confirms the imported figures in the actual saved Power BI Desktop file.** It is **not** a live Power BI DAX-engine query. A separate live DAX query subsequently ran successfully in Power BI Desktop ([fresh run 49023916058](https://github.com/HashiTarar/Finance-Tracker-Project/actions/runs/49023916058)); it reconciled all 12 months against Python and Oracle. The saved reconciliation report therefore shows PASS for those historical exports. Do not confuse that saved evidence with fresh execution in an ordinary Python-only run.

The Power BI report pages were also visibly rendered in the real Desktop session: `docs/screenshots/PowerBI_Desktop_Financial_Overview.png`.
