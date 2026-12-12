# Complete local setup and verification guide

## Requirements
Windows 11, Python 3.11+, VS Code, Oracle Database (a free local edition is fine), Oracle SQL Developer and Power BI Desktop. Python and CI can run without Oracle or Power BI. Never upload real expense records.

## Python setup
```powershell
git clone https://github.com/HashiTarar/Finance-Tracker-Project.git
cd Finance-Tracker-Project
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python src/01_generate_data.py
python src/02_clean_data.py
python src/04_analysis_charts.py
python -m pytest -q
```

Scripts run from the project root; all generated CSVs and charts belong under `data/` and `reports/` and should not be committed if they contain personal information.

## Oracle setup
1. Create a dedicated Oracle database user/schema with permissions to create tables, views and procedures (do not use SYS/SYSTEM for normal project work).
2. In SQL Developer, open a worksheet connected to this user. Run `sql/schema.sql`, then `sql/views.sql`, then `sql/budget_check.sql`; the loader expects the views to exist.
3. Copy `.env.example` to `.env` and set `ORACLE_USER`, `ORACLE_PASSWORD`, and `ORACLE_DSN`. Keep `.env` local; never commit it.
4. Run `python src/03_load_sql.py` after generating/cleaning data. It deletes and reloads the project's five tables in a transaction; **do not run it against tables with real data**.
5. In SQL Developer run `sql/queries.sql`. To test the stored procedure:
```sql
SET SERVEROUTPUT ON;
BEGIN budget_check(1,2026); END;
/
```
6. Verify the `reports/sql_results/monthly.csv` file was created; this is the Oracle monthly reconciliation export.

## Native Power BI project — quickest path

The full editable PBIP is already included at `powerbi/PBIP/Personal_Expense_Tracker.pbip` and can be launched with `open_powerbi.bat` on Windows. It contains the three required pages, data model and DAX measures. Follow `powerbi/OPEN_NATIVE_PROJECT.md` to refresh and save a `.pbix`, then execute the DAX monthly export and cross-platform reconciliation. An authentic Power BI Desktop-exported `.pbix` is already committed at `powerbi/Personal_Expense_Tracker.pbix` and has separate Windows CI evidence. Reopen it on Windows to demonstrate or edit it; any modifications to PBIP source require a fresh PBIX export before the two are treated as synchronized.

## Power BI Desktop
Follow `powerbi/Dashboard_Setup.md` and `powerbi/DAX_Measures.md`. Import the cleaned CSVs, establish the relationships and build the three report pages. Refresh the data and export a table with columns `month_start,net` to `reports/powerbi_monthly.csv` (ISO YYYY-MM-01 month values). A functional `.pbix` can only be created and verified in Power BI Desktop.

## Reconciliation
```powershell
python src/05_reconcile_totals.py --strict
```
Inspect `reports/reconciliation_report.csv`. An entry marked **NOT RUN** indicates missing Oracle or Power BI data, not a pass. All months must have a PASS within ₹0.01 after source cleaning adjustments. Record exports, screenshots and SQL outputs in the final report. For an isolated Python run instead use `python src/05_reconcile_totals.py --python-only`; this does **not** mark the historical Oracle and Power BI results freshly verified.

## Submission
Complete report and viva preparation, capture Power BI and Oracle screenshots, record a 4–6 minute demo using your machine, and submit the verified repository URL and exported artifacts. Do not claim unexecuted steps are complete.
