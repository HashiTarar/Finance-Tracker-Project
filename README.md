# Personal Expense Tracker and Budget Dashboard

**ABES Engineering College • B.Tech CSE • Data Analyst Project 9 • Banking and Finance**

A reproducible student analytics project using **Python, Oracle SQL/PLSQL and Power BI**. All data is synthetic (INR), never real personal banking records.

## Project objectives
Generate a deterministic 12-month sample → quarantine/clean bad rows → categorise expenses → load an Oracle star schema → calculate budget breaches → visualise monthly spending → reconcile Python/Oracle/Power BI.

## Run the Python portion
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python src/01_generate_data.py
python src/02_clean_data.py
python src/04_analysis_charts.py
python -m pytest -q
python src/05_reconcile_totals.py
```
The code intentionally runs from any working directory using paths derived from script location. The generated source CSV includes duplicate and invalid rows as cleaning test cases; the accepted dataset has 1,000 rows. The system's reporting period is 2026.

## Oracle and Power BI
Detailed local instructions: [docs/SETUP.md](docs/SETUP.md). In a dedicated Oracle schema, run `sql/schema.sql`, `sql/views.sql`, `sql/budget_check.sql` before `src/03_load_sql.py`. Power BI Desktop instructions and DAX are under `powerbi/`. Never publish `.env`.

## Evidence and limitations
GitHub Actions verifies the Python generation/cleaning/tests. Oracle stored procedures and Power BI Desktop cannot be executed by GitHub Actions; local verification and screenshots remain required. Cross-platform totals are **NOT RUN** until both valid Oracle and Power BI exports exist; do not confuse missing verification with success.

## Documentation
- [Problem and objectives](docs/01_Problem_Statement.md)
- [KPI definitions and business questions](docs/KPI_Definitions.md)
- [Star-schema ER diagram](docs/ER_Diagram.md)
- [Local setup and verification](docs/SETUP.md)
- [Power BI DAX](powerbi/DAX_Measures.md)
- [Dashboard setup](powerbi/Dashboard_Setup.md)
- [Project report draft](docs/03_Report.md)

Project is a demonstration using simulated spending data, not personal financial advice.
