# Interactive Finance Dashboard

This is a working **standalone browser dashboard** based on synthetic checked-in transaction and budget CSV files. It complements the Power BI implementation instructions, but **is not a native Power BI PBIX**.

## Windows quick launch

1. Clone/download this repository and ensure Python is installed.
2. Double-click `start_dashboard.bat` at the repository root. This opens a dedicated terminal and automatically chooses a working local port (normally 8000).
3. Your browser will open the exact local URL shown in the terminal, normally `http://127.0.0.1:8000/dashboard/index.html`.
4. Try month/category/payment filters and switch between three pages.

The dashboard loads the clean CSVs via relative HTTP paths. Opening `index.html` directly from `file://` may fail because browsers block local file fetching.

### If you see "Data loading failed"

Do **not** double-click `dashboard/index.html` itself: `file://` pages cannot reliably fetch the nearby CSV data. Always start from the project root with `start_dashboard.bat`, and **leave the server terminal running**.

If the browser still fails, from the project's VS Code terminal run:

```powershell
python scripts/start_dashboard.py --check
python scripts/start_dashboard.py
```

The first command verifies that the HTML and both CSV files are present and served successfully. The second starts the dashboard and automatically opens the correct URL. If port 8000 is busy, the launcher picks a new free port and displays it. If a required data file is missing, download/extract the **whole** repository; do not move or open only the HTML file.

### Included
- Financial Overview: expense/budget KPIs, monthly net trend, category donut and budget-versus-actual comparison.
- Expense Analysis: merchant, category and payment charts; refund breakdown; sortable-by-date transaction drill-down table.
- Budget Monitoring: category-month allocations and statuses; payment-method filters are intentionally excluded from budgets.

### Verify
Run `node scripts/smoke_dashboard.cjs` from the repository root. The script checks JavaScript syntax and validates source totals. GitHub Actions runs this check automatically.

### Native Power BI submission
The college's native `.pbix` deliverable is already stored at `powerbi/Personal_Expense_Tracker.pbix` and was generated in a Windows Power BI Desktop CI session. The editable native project and its source model are under `powerbi/PBIP/`. This HTML dashboard remains a supplementary preview; do not use it in place of the real `.pbix`.
