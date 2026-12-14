# Personal Expense Tracker and Budget Dashboard

**Public dashboard:** https://hashitarar.github.io/Finance-Tracker-Project/ — static read-only synthetic-data preview; private editing requires the local backend.

## New: live, editable dashboard with persistent SQLite storage

The existing three-page browser dashboard now includes a **Live Expense Manager** for adding, editing, deleting, searching and exporting real entries, and editing category/month budgets. Every change recalculates charts and KPIs and appears in other tabs after an approximately 3.5-second poll. The first launch seeds the database with the 1,000 synthetic demo transactions, but subsequent entries are stored privately **outside the source ZIP**. No database server installation, pip install or Git clone is needed for the live dashboard.

**Windows ZIP quick start:** Download [the current complete ZIP](https://github.com/HashiTarar/Finance-Tracker-Project/archive/refs/heads/main.zip), extract every file, and double-click **start_dashboard.bat** with Python 3 installed. Look for the green **LIVE** badge and the Live Expense Manager panel. Do not open HTML via file://; the app needs its local Python server. Use Export CSV for backups.

**Hosting:** A free public read-only GitHub Pages preview workflow and an optional private writable Render Blueprint have been prepared, but the public Pages preview has been deployed; private Render hosting is not activated. Render requires connecting a provider account and may incur charges. The single-user API requires a secret token when exposed remotely. The original native Power BI PBIX and Oracle demo remain a distinct, independently tested sample baseline; they **do not automatically sync** to SQLite. See [complete live setup, API, Power BI refresh and hosting guide](docs/LIVE_DASHBOARD_SETUP.md).


**ABES Engineering College · B.Tech CSE · Data Analyst Project 9 · Banking and Finance**

A reproducible expense analytics workflow built with **Python (pandas), Oracle SQL/PLSQL and Power BI/DAX**. All 2026 transaction data is **synthetic**, in INR.

## Key results from the synthetic dataset

| Metric | Value |
|---|---:|
| Accepted transactions | 1,000 |
| Gross expenses | ₹4,37,139.49 |
| Refunds | ₹25,891.15 |
| Net expenses | ₹4,11,248.34 |
| Annual budget | ₹3,00,000.00 |
| Budget utilisation | 137.08% |
| Overspend | ₹1,11,248.34 |

Values are calculated from the checked-in cleaned CSV. Re-run the scripts to reproduce.

## Quick start (Windows PowerShell)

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
python src/05_reconcile_totals.py
```

The generator uses a fixed seed. It creates duplicate and invalid rows intentionally. Both are now preserved for audit in `data/rejected/duplicate_records.csv` and `data/rejected/rejected_records.csv`, while inferred categories receive row-level entries in `reports/category_corrections.csv`, and cleaning produces exactly 1,000 valid transactions. `reports/reconciliation_report.csv` now records **12/12 PASS** rows from the actual live Power BI Desktop DAX query independently checked against Python and Oracle, including transparent source-to-clean adjustments.

## Run the interactive three-page dashboard

A working **standalone browser dashboard** is included alongside the Power BI project instructions. On Windows, double-click `start_dashboard.bat` after cloning the repository. Alternatively run:

```powershell
python -m http.server 8000
```

Then open `http://localhost:8000/dashboard/index.html`. It has live month/category/payment filters, Financial Overview, Expense Analysis (transaction drill-down) and Budget Monitoring pages. This browser application is **not** a native Power BI `.pbix` file. [Dashboard instructions](dashboard/README.md).

## GitHub validation and submission bundle

GitHub Actions runs the Python pipeline, unit tests and a browser-dashboard JavaScript/data smoke check, and publishes a clean ZIP as the `finance-tracker-submission` workflow artifact, including the native `.pbix`, editable `.pbip` and Windows launch script. Oracle Free and actual Power BI Desktop tests were successfully executed in separate GitHub Actions workflows (linked below); ordinary Python CI does not re-run those tools.

## Preview of project charts

![Monthly net spending](reports/charts/monthly_net.svg)

![Gross expenses by category](reports/charts/category_gross.svg)

![Budget and actuals](reports/charts/budget_actual.svg)

![Net expenses by payment method](reports/charts/payment_net.svg)

The Python analysis also generates PNG versions of these figures in `reports/charts/`.

## Ready-to-open native Power BI project (PBIP)

The repository now includes an **actual editable Power BI Desktop project**, not just DAX snippets: [`powerbi/PBIP/Personal_Expense_Tracker.pbip`](powerbi/PBIP/Personal_Expense_Tracker.pbip). The project contains **three native report pages with 20 visuals**, **six imported tables**, **six relationships** and **13 DAX measures**. It imports the same synthetic CSV data directly from this public repository using Power Query.

Microsoft's PBIR validation CLI returned **zero errors and zero warnings**; Microsoft's TOM TMDL parser independently loaded the model. [View the successful CI run](https://github.com/HashiTarar/Finance-Tracker-Project/actions/runs/49002729858).

**The genuine native `.pbix` is now available** at [`powerbi/Personal_Expense_Tracker.pbix`](powerbi/Personal_Expense_Tracker.pbix). It was opened, refreshed and saved using actual Power BI Desktop on a Windows GitHub Actions runner; the binary was inspected for embedded `DataModel`, `Metadata` and three report-page definitions. [Verified native Desktop export run](https://github.com/HashiTarar/Finance-Tracker-Project/actions/runs/49011391925). The editable PBIP source is also retained. See [`powerbi/OPEN_NATIVE_PROJECT.md`](powerbi/OPEN_NATIVE_PROJECT.md) for the optional Desktop workflow and monthly DAX reconciliation details.

## Oracle SQL and PL/SQL

1. Create a dedicated empty Oracle project schema (not SYS or SYSTEM).
2. Run `sql/schema.sql`, `sql/views.sql`, `sql/budget_check.sql` from SQL Developer.
3. Copy `.env.example` to a local `.env`, set your local connection details; `.env` is gitignored.
4. Execute `python src/03_load_sql.py`. This script deletes and replaces data in its five project tables, so **do not use it on shared or production tables**.
5. Run `sql/queries.sql`. Run `BEGIN budget_check(1, 2026); END;` with SQL Developer server output enabled.
6. The Oracle loader exports `reports/sql_results/monthly.csv` for reconciliation.

## Power BI Desktop

Use `powerbi/Data_Model_Setup.md`, `powerbi/Dashboard_Setup.md`, `powerbi/DAX_Measures.md` and `powerbi/dashboard_theme.json`. The native PBIX already contains the three required pages: Financial Overview, Expense Analysis and Budget Monitoring. Its actual live DAX monthly export is committed as `reports/powerbi_monthly.csv`; all 12 months passed independent reconciliation.

## Project structure

- `src/` five Python stages: generate → clean → Oracle load → charts → reconcile.
- `data/raw/` synthetic transactions and budgets; `data/clean/` accepted facts and dimensions; `data/rejected/` quarantined invalid records.
- `sql/` Oracle DDL, views, queries, loader instructions and the PL/SQL budget procedure.
- `powerbi/PBIP/` the native PBIP, PBIR and TMDL report/model source. `powerbi/` also contains manual setup and DAX export instructions. The actual Desktop-exported PBIX is included at `powerbi/Personal_Expense_Tracker.pbix`.
- `docs/` problem statement, synopsis, SRS, data dictionary, diagrams, report, viva and demo script.
- `notebooks/` analysis notebook.
- `tests/` pytest checks; `.github/workflows/` automatic Python checks.
- `reports/` metrics, logs, comparison tables, insights, charts and review checklist.

## Documentation

[Full setup](docs/SETUP.md) · [Problem statement](docs/01_Problem_Statement.md) · [Synopsis](docs/01_Synopsis.md) · [SRS](docs/02_SRS.md) · [KPI definitions](docs/KPI_Definitions.md) · [ER diagram](docs/ER_Diagram.md) · [Star schema](docs/Star_Schema.md) · [Data dictionary](docs/Data_Dictionary.csv) · [Report draft](docs/03_Report.md) · [Viva guide](docs/Viva_Preparation.md) · [Demo script](docs/Demo_Video_Script.md)

## Verification disclosures

**Verified:** GitHub Actions Python pipeline, twelve pytest checks, JavaScript dashboard smoke tests, and an actual Oracle Free integration run all passed. The Oracle run loaded 1,000 transactions and 132 budgets, executed the PL/SQL procedure and reconciled the annual Python/Oracle net totals at **INR 411,248.34** with zero variance. [Oracle verification details](reports/oracle_validation.md) and [successful run](https://github.com/HashiTarar/Finance-Tracker-Project/actions/runs/49001119732). **Verified:** The native PBIP report source passed the Microsoft authoring validator (0 errors, 0 warnings); its six-table TMDL model with 13 measures and six relationships passed the Microsoft TOM parser. **Also verified:** A true Power BI Desktop `.pbix` was generated and published, with an embedded model and three report pages. **Verified:** All **12 months of actual imported data inside the saved PBIX** independently match Python and Oracle to **₹0.00** difference. The read-only PBIXRay parser decoded **1,000 actual expense records** and **132 actual budget records** from the saved Power BI Desktop file, rather than assuming the CSV data was loaded. [Verification report](reports/PBIX_DataModel_Verification.md) · [Successful 12-month check](https://github.com/HashiTarar/Finance-Tracker-Project/actions/runs/49017417214). A genuine native Power BI Desktop screenshot is available at [Financial Overview](docs/screenshots/PowerBI_Desktop_Financial_Overview.png). **Additionally verified:** Microsoft ADOMD.NET successfully queried actual monthly values and annual KPI measures from the running Power BI Desktop DAX engine in a Windows CI session. All **12/12 independent Power BI DAX vs Python vs Oracle month comparisons PASSED** (maximum difference **₹0.00**), and the authentic DAX result, JSON KPI response, reconciliation report and run evidence are available at [Live DAX verification](reports/Live_DAX_Three_Platform_Verification.md) and [the successful run](https://github.com/HashiTarar/Finance-Tracker-Project/actions/runs/49016833916). The standalone HTML dashboard remains a supplementary preview.

## Native desktop visual evidence and presentation

[Financial Overview screenshot](docs/screenshots/PowerBI_Desktop_Financial_Overview.png) · [Expense Analysis screenshot](docs/screenshots/PowerBI_Desktop_Expense_Analysis.png) · [Budget Monitoring screenshot](docs/screenshots/PowerBI_Desktop_Budget_Monitoring.png) · [Authentic Power BI Desktop three-page screen recording](docs/demo/PowerBI_Desktop_Three_Page_Demo.mp4). [Successful Windows desktop capture run](https://github.com/HashiTarar/Finance-Tracker-Project/actions/runs/49017231522).

The repository includes two distinct videos: an **18-second authentic Power BI Desktop screen recording**, and a newly generated **5-minute-39-second computer-narrated project presentation** with original explanatory slides and genuine native Power BI screenshots. The latter is not a continuous live software recording. Both, together with the transcript, are now included in the GitHub Actions `finance-tracker-submission` archive. A live walkthrough of Python and Oracle is still valuable if the instructor explicitly requires screen-recorded software execution.

[Narrated video](docs/demo/Finance_Tracker_Narrated_Project_Demonstration.mp4) · [Presentation transcript](docs/demo/Finance_Tracker_Narrated_Demonstration_Transcript.md).

No real financial data, credentials or access tokens are included.
### Reconciliation freshness and strict checks

The committed Oracle and Power BI monthly CSVs are **historical exports** from independently successful database and Power BI Desktop runs. Re-running the default reconciliation script compares those saved exports; it does **not** run Oracle or Power BI again. In Python-only CI, `python src/05_reconcile_totals.py --python-only` correctly marks external checks `NOT RUN` instead of claiming fresh validation. After generating new Oracle and Power BI exports, run `python src/05_reconcile_totals.py --strict`; this fails on missing, duplicate, unexpected or mismatched months. The stored `reports/reconciliation_report.csv` contains the last successful historical live-DAX check.

The previous-month DAX measure uses explicit `EDATE` month lookup because the `DIM_MONTH` dimension has one date per month, not the uninterrupted daily date series expected by `DATEADD` date-column semantics.

## Final refreshed Power BI model — verified

The native Power BI model was refined after the earlier baseline checks. The **latest PBIX**, under `powerbi/Personal_Expense_Tracker.pbix`, was produced by actual Power BI Desktop from the corrected editable PBIP and then passed both independent imported-model verification and live DAX execution:

- [Power BI source validator/TOM parser — PASS](https://github.com/HashiTarar/Finance-Tracker-Project/actions/runs/49022901421).
- [Fresh native Desktop Save As and three-page capture — PASS](https://github.com/HashiTarar/Finance-Tracker-Project/actions/runs/49022901470).
- [Actual saved PBIX, 1,000 expenses, 132 budgets, 12/12 monthly values — PASS](https://github.com/HashiTarar/Finance-Tracker-Project/actions/runs/49023914063).
- [Actual running Desktop DAX, 12/12 monthly reconciliations and prior-month/MoM checks — PASS](https://github.com/HashiTarar/Finance-Tracker-Project/actions/runs/49023916058).
- [Oracle procedure across all 12 months, monthly totals vs Python — PASS](https://github.com/HashiTarar/Finance-Tracker-Project/actions/runs/49023068776).
- [Ready-to-submit ZIP with PBIX, scripts, datasets, evidence and narrated presentation](https://github.com/HashiTarar/Finance-Tracker-Project/actions/runs/49023918527/artifacts/16637283462).

The corrected previous-month DAX returns BLANK for January 2026 because the available dataset starts in January; it does **not** fabricate December 2025 expenditure. These run results demonstrate verified functionality on the tested synthetic data, not guaranteed behavior for every future input or the user's local software installation. The student roll number must still be filled in before formal college submission.
