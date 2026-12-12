# Interactive Finance Dashboard

This is a working **standalone browser dashboard** based on synthetic checked-in transaction and budget CSV files. It complements the Power BI implementation instructions, but **is not a native Power BI PBIX**.

## Windows quick launch

1. Clone/download this repository and ensure Python is installed.
2. Double-click `start_dashboard.bat` at the repository root.
3. Your browser will open `http://localhost:8000/dashboard/index.html`.
4. Try month/category/payment filters and switch between three pages.

The dashboard loads the clean CSVs via relative HTTP paths. Opening `index.html` directly from `file://` may fail because browsers block local file fetching.

### Included
- Financial Overview: expense/budget KPIs, monthly net trend, category donut and budget-versus-actual comparison.
- Expense Analysis: merchant, category and payment charts; refund breakdown; sortable-by-date transaction drill-down table.
- Budget Monitoring: category-month allocations and statuses; payment-method filters are intentionally excluded from budgets.

### Verify
Run `node scripts/smoke_dashboard.cjs` from the repository root. The script checks JavaScript syntax and validates source totals. GitHub Actions runs this check automatically.

### Native Power BI submission
The college requirement for a `.pbix` file still requires Power BI Desktop. Use `powerbi/Dashboard_Setup.md` and `powerbi/DAX_Measures.md` to recreate the same pages in that environment.
