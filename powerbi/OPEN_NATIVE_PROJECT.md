# Native Power BI project: opening and finishing the PBIX

This repository now contains an **editable Power BI project (PBIP)** with a TMDL semantic model and PBIR report. Unlike the standalone HTML dashboard, these are actual Power BI project source files.

**Verified:** Microsoft authoring validation returned 0 errors / 0 warnings, the Microsoft TOM parser loaded the model, and actual Power BI Desktop on a Windows CI runner refreshed and saved `powerbi/Personal_Expense_Tracker.pbix`. The native PBIX is already present. **The independent live DAX check is already COMPLETE:** All 12 monthly net values from the running Power BI Desktop engine matched actual Python and Oracle totals to INR 0.00. See `reports/Live_DAX_Three_Platform_Verification.md` and GitHub Actions run 49016833916. The remaining steps below are optional instructions for locally re-running or editing the finished report.

## Files

- `powerbi/PBIP/Personal_Expense_Tracker.pbip` — project entry point.
- `powerbi/PBIP/Personal_Expense_Tracker.Report/` — 3 pages with 20 PBIR visuals.
- `powerbi/PBIP/Personal_Expense_Tracker.SemanticModel/` — six tables, six relationships, 13 DAX measures.
- `powerbi/Monthly_Reconciliation_DAX.dax` — DAX Query View export query.

## Open on Windows

1. Clone this repository or extract the full project ZIP. **Keep the `.pbip` beside both project folders.**
2. Install a recent **Power BI Desktop** version. In File → Options and settings → Options → Preview features, turn on the Power BI Project and enhanced report format features if your version requires them, and restart Desktop.
3. Double-click `powerbi/PBIP/Personal_Expense_Tracker.pbip`. Alternatively run `open_powerbi.bat` from the repository root.
4. Refresh the model. The five CSV inputs use public **synthetic** files under `https://raw.githubusercontent.com/HashiTarar/Finance-Tracker-Project/main/`; allow **Anonymous** web credentials when Power Query requests them.
5. Confirm pages Financial Overview, Expense Analysis and Budget Monitoring display the charts and controls. If any visual displays an error, inspect field bindings and fix in Desktop; this step is mandatory before claiming a finished PBIX.
6. Check KPI **Gross ₹4,37,139.49**, **Refunds ₹25,891.15**, **Net ₹4,11,248.34**, **Budget ₹3,00,000.00**.
7. Save as **Power BI Desktop file (.pbix)** named `Personal_Expense_Tracker.pbix` in the `powerbi/` folder, using File → Save As and selecting PBIX.
8. In **DAX Query View** run `powerbi/Monthly_Reconciliation_DAX.dax`. Export or copy query results to a CSV with headers `month_start,net` and twelve ISO month-start values. Save at `reports/powerbi_monthly.csv`.
9. From the repository root, run `python src/05_reconcile_totals.py`. Review all twelve rows in `reports/reconciliation_report.csv` and require **PASS** before submission.
10. Capture actual Power BI Desktop screenshots of each page and a short demonstration. Do not substitute the browser dashboard recording for native PBIX proof.

## Notes

The synthetic project deliberately includes an uncategorised category with zero budget. Positive expense there is a breach; utilisation percentage is undefined for zero budgets. Date and category filters apply to both facts through shared dimensions. Payment method filters apply only to expenses; avoid presenting payment-filtered expense totals alongside full, unfiltered budgets as though they had equivalent scope.

## Status transparency

The source code, model structure and PBIR report pass automated format checks, and Oracle integration was independently verified. A genuine `.pbix` has been created and verified in a Windows Power BI Desktop GitHub Actions runner and is checked into this repository. Running locally is optional for edits or presentation; three-way reconciliation is documented separately.
