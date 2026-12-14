# Live Finance Tracker: Windows, database, hosting, and Power BI

## Run on Windows from the GitHub ZIP (no Git needed)

1. Download the latest full project ZIP: https://github.com/HashiTarar/Finance-Tracker-Project/archive/refs/heads/main.zip
2. Extract the complete ZIP (not just dashboard/index.html).
3. Double-click start_dashboard.bat. The live server needs Python 3.11+ but no additional Python packages.
4. The dashboard opens in the browser. A green **LIVE** badge means the private database is running.
5. Add, edit, delete and search expenses. Change category/month budgets. Export CSV backups. KPIs and charts are updated immediately after edits, and other tabs refresh automatically approximately every 3.5 seconds.

From PowerShell inside the project folder, check setup with:

    py -3 scripts/start_dashboard.py --check

Run manually using:

    py -3 scripts/start_dashboard.py

Keep the server terminal open. If port 8000 is already occupied, the launcher finds an available local port.

## How private live data is stored

On its first launch, the app seeds a local SQLite database with **1,000 synthetic sample expenses and 132 sample budgets**. Your changes persist across restarts and are NOT written to the sample CSV files used by the original Oracle and Power BI college submission.

Database file locations:
- Windows: %LOCALAPPDATA%\FinanceTracker\finance_live.sqlite3
- Linux/macOS: ~/.local/share/finance-tracker/finance_live.sqlite3
- Hosting: FINANCE_DB_PATH can specify a persistent volume-backed path.

The Windows database stays outside the extracted ZIP, so updating the project ZIP does not normally overwrite your transaction history. Use **Export expenses CSV** and **Export budgets CSV** for backups. Do not commit SQLite files, passwords, tokens or personal transactions to the public GitHub repository.

## REST API and security

| Operation | Method and route |
| --- | --- |
| Health | GET /api/health |
| Full live snapshot and revision | GET /api/snapshot |
| Current revision for automatic refresh | GET /api/changes |
| Add expense or refund | POST /api/expenses |
| Edit expense or refund | PUT /api/expenses/{id} |
| Delete transaction | DELETE /api/expenses/{id} |
| Set month/category budget | PUT /api/budgets |
| Export live expenses (10-column Power BI CSV) | GET /api/export/expenses.csv |
| Export live budgets (4-column Power BI CSV) | GET /api/export/budgets.csv |

JSON mutations validate ISO date formats, approved categories, transaction types and two-decimal amounts. Transactions must have a positive amount; zero budget is permitted. The server uses parameterized SQL and is bound to the local loopback interface by default.

For remote hosting, the server refuses to start unless a private FINANCE_API_TOKEN of at least 20 characters is configured. Reads and writes require the X-Finance-Token header. The UI offers **Unlock private database** for authorized users on a hosted instance. This is a single-owner project, not a bank integration or multi-user account platform.

## The original Oracle and Power BI college project

The live browser dashboard uses SQLite. The original Oracle DDL, PL/SQL budget procedure, and validated native PBIX still operate on their independent *synthetic baseline*. They are not silently overwritten by personal entries, which preserves the independent verification results.

To see your live entries in Power BI Desktop, start the live dashboard server. In Power BI Desktop open the baseline PBIX, choose **Transform data**, and change the Power Query CSV data sources:

- FACT_EXPENSES_SOURCE: http://127.0.0.1:8000/api/export/expenses.csv
- FACT_MONTHLY_BUDGETS_SOURCE: http://127.0.0.1:8000/api/export/budgets.csv

Substitute your launcher port if different. Both exported CSV files have schemas compatible with the original tables. Refresh and save to a **separate** PBIX to preserve the verified original. Power BI Import data only changes when Desktop refreshes; there is no automatic hosted Power BI streaming or Oracle transaction mirroring in this project. The original DIM_MONTH and DIM_DATE cover 2026; extend dimensions if using other years. Never put remote secrets inside public Power Query files.

## Public hosting

**Public read-only demo:** The GitHub Pages workflow in .github/workflows/pages-demo.yml builds a public static dashboard using only synthetic CSV files. The repository owner must first enable Pages under repository Settings -> Pages, choose GitHub Actions as its source, then manually trigger that workflow. Static Pages cannot store edits.

**Public URL with private, writable live data:** The render.yaml Blueprint prepares a Render web service with a persistent SQLite disk and a randomly generated private token. To actually deploy, connect a Render hosting account, authorize the GitHub repo and approve the deployment. The configured starter plan/persistent disk can require payment: review the provider's current pricing before enabling it. Do not share the generated FINANCE_API_TOKEN in chat or commit it to the repository. Keep access limited to the authorized owner.

A hosted database should have a regular backup process, TLS, and proper access management. The example Blueprint provides a baseline single-user authenticated application but should not be described as a production banking system. Browser auto-updates use polling approximately every 3.5 seconds, not WebSockets.

## Automated verification

    python -m pytest tests/test_live_api.py -q
    python scripts/start_dashboard.py --check
    node scripts/smoke_dashboard.cjs

CI additionally runs a real Playwright browser test with an isolated SQLite database. It checks creating and editing transactions, private persistence, budget updates, deleting entries, and syncing data across two browser tabs.
