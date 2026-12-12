# Native PBIP available

Before manually building the dashboard, try the already authored **three-page editable Power BI PBIP** in `PBIP/Personal_Expense_Tracker.pbip`. Open it in Power BI Desktop (or use `open_powerbi.bat` from the repository root), refresh the data, check the visuals and save to `.pbix`. Read `OPEN_NATIVE_PROJECT.md`. Source validation passed but Desktop rendering remains unverified.

# Power BI setup (manual)
1. Home > Get data > Text/CSV; import the five cleaned fact/dimension CSVs. Rename to FACT_EXPENSES, FACT_MONTHLY_BUDGETS, DIM_DATE, DIM_CATEGORY, DIM_PAYMENT_METHOD. Alternatively use Oracle database connector and select the same tables.
2. In Power Query set date fields to Date, amount fields to Fixed decimal number. Close & Apply. In Model view create one-to-many single-direction relationships from date_key to transaction_date and budget month_start, category to both facts, payment_method to expenses. Mark DIM_DATE as date table using date_key. Use month_start for month filters. Add year/quarter/month/date hierarchy for expense-only drill-down.
3. Create measures from DAX_Measures.md. Format monetary measures as INR, ratios as percentages. View > Themes > Browse for themes and select dashboard_theme.json.
4. Page Financial Overview: cards Gross, Net, Total Budget, Remaining, Utilisation; pie legend category, value Gross; line axis month_start, value Net; clustered column month_start with Budget and Net. Add year/month/category slicers.
5. Page Expense Analysis: bar category vs Gross, payment method vs Net, merchant vs Gross (Top N 5), refund trend and transaction table. Add payment and type slicers and expense date hierarchy with drill-down.
6. Page Budget Monitoring: matrix category with Budget, Net, Remaining, Utilisation; conditional formatting for Net > Budget; month and category slicers. Add category to drill-through field on Expense Analysis and back button. Keep daily and payment filters off budget visuals.
7. Save as Personal_Expense_Tracker.pbix. For reconciliation create a table with month_start and Net Expenses, clear filters, export CSV and rename headers month_start,net; save as reports/powerbi_monthly.csv with ISO dates. Run reconciliation script. Capture screenshots only after actual verification.
