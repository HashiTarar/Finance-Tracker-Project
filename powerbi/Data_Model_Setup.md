# Prebuilt six-table Power BI model

The editable model is already authored as TMDL in `PBIP/Personal_Expense_Tracker.SemanticModel/` with fact expenses, monthly budgets, date, month, category and payment dimensions. The Microsoft TOM parser passed. The steps below are a fallback for manual creation and should not be confused with the already generated PBIP source.

# Power BI data model setup

1. Home → Get Data → Text/CSV; load `data/clean/expenses_clean.csv`, `data/clean/monthly_budgets_clean.csv`, `data/clean/dim_date.csv`, `data/clean/dim_category.csv`, and `data/clean/dim_payment_method.csv`.
2. Rename them FACT_EXPENSES, FACT_MONTHLY_BUDGETS, DIM_DATE, DIM_CATEGORY and DIM_PAYMENT_METHOD respectively.
3. In Power Query, enforce Date types for transaction_date, date_key, month_start; Decimal Number for amount, net_amount, budget_amount.
4. Create one-to-many single-direction DIM_CATEGORY[category] → both facts; DIM_PAYMENT_METHOD[payment_method] → FACT_EXPENSES[payment_method].
5. Date handling: DIM_DATE[date_key] → FACT_EXPENSES[transaction_date] (active) and DIM_DATE[date_key] → FACT_MONTHLY_BUDGETS[month_start] (active). Budget filtering for days other than month-start can yield confusing results; use DIM_DATE[month_start] for month slicers and verify both facts respond as intended. A dedicated DIM_MONTH table with unique month_start is preferable for a shared month slicer.
6. For a robust shared month selector, in Power Query add DIM_MONTH from distinct DIM_DATE[month_start], create DIM_MONTH[month_start] → FACT_EXPENSES[month_start] and → FACT_MONTHLY_BUDGETS[month_start]. Avoid ambiguous filter paths by deactivating/conflicting date relationships as needed.
7. Add DAX measures from `DAX_Measures.md` and confirm yearly totals equal `reports/kpis.json` before designing pages.
8. Export a table of month_start/net totals from Power BI to `reports/powerbi_monthly.csv` (headers `month_start,net`) for reconciliation.

The repository now includes a real native Power BI Desktop-exported `powerbi/Personal_Expense_Tracker.pbix` and the six-table editable PBIP source. Manual creation is optional; consult `reports/Live_DAX_Three_Platform_Verification.md` for separate live DAX reconciliation evidence.
