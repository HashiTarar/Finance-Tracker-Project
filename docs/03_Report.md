# Personal Expense Tracker and Budget Dashboard — Project Report

**Project No.:** 9  
**Institution:** ABES Engineering College  
**Programme:** B.Tech — Computer Science and Engineering  
**Student:** Hashi Tarar  
**Academic session:** 2026–2027  
**Domain:** Banking and Finance  
**Reporting period:** January–December 2026  
**Data:** Deterministic, synthetic; INR  

## 1. Abstract

This work demonstrates an end-to-end finance analytics workflow built using Python, Oracle Database SQL and PL/SQL, and Power BI. A reproducible dataset containing 1,000 accepted records is generated with a fixed random seed. The source deliberately includes quality defects so cleaning, categorisation and audit logging can be demonstrated. A dimensional model stores expense transactions and monthly budget allocations at separate grains. Analytics calculate gross expenses, refunds, net expenses, category contributions, monthly trends, budget variances, and warning thresholds. Python-based charts and a three-page Power BI design communicate findings. Independently calculated monthly totals are designed to reconcile within INR 0.01 once Oracle and Power BI exports are available.

## 2. Problem statement

Payment records can be spread across UPI, cash and cards; manually combining them causes incomplete or inconsistent categorisation. Duplicate records, incorrect amounts, refunds and dates close to month boundaries can distort monthly expenditure. The proposed solution cleans these inputs consistently, compares spending with monthly category budgets and makes findings visible through reproducible analytics.

## 3. Objectives and business questions

1. Produce at least 1,000 accepted synthetic transactions across 12 months.
2. Validate and categorise source data while documenting corrections and quarantined rows.
3. Use an Oracle star schema, SQL reports and a PL/SQL procedure to detect budget violations.
4. Create three Power BI report pages and reconcile Python, Oracle and Power BI monthly totals to INR 0.01.

The analysis answers: How does net spending change by month? Which expense category contributes most to gross spending? Where are budgets exceeded? How much do refunds offset gross spending? Which payment methods and merchant categories drive outlays?

## 4. Tools and environment

| Layer | Technology | Role |
|---|---|---|
| Generate and ETL | Python 3.12+, pandas, NumPy | Deterministic synthetic input, validation, categorisation |
| Analysis | pandas, matplotlib | Grouped KPI values and saved plots |
| Data warehouse | Oracle Database | Date, category, payment dimensions and two fact tables |
| Database logic | Oracle SQL and PL/SQL | Views, LAG query, budget status checks |
| Reporting | Power BI Desktop, DAX | Overview, expense detail and budget monitoring |
| Verification | pytest, CSV reconciliation | Data-quality assertions and monthly comparisons |
| Version control | GitHub, GitHub Actions | Source history and CI configuration |

Oracle Database Free integration was executed on an ephemeral GitHub Actions database and the native Power BI `.pbix` was rendered and queried on a Windows Power BI Desktop runner. Historical run evidence and its limitations are recorded separately under `reports/`.

## 5. Dataset design

**Expense fields:** `transaction_id`, `transaction_date`, `description`, `category`, `amount`, `payment_method`, `transaction_type` and `merchant`.

**Budget fields:** `budget_id`, `month_start`, `category`, `budget_amount`.

Eleven classification values: Food, Groceries, Transportation, Shopping, Education, Healthcare, Entertainment, Utilities, Rent, Miscellaneous, Uncategorised. Payment methods: Cash, UPI, Debit Card, Credit Card and Net Banking. Expenses and refunds are stored as positive amounts. A refund is subtracted in net expense measures.

A random seed of 42 ensures a consistent synthetic scenario. Month-end boundaries are deliberately represented; a duplicate and negative transaction are injected to test quality rules.

## 6. Methodology and architecture

```mermaid
flowchart LR
 A[Raw synthetic CSV] --> B[Python validation and cleaning]
 B --> C[Accepted CSV and quality log]
 C --> D[Oracle dimensions and facts]
 D --> E[SQL views and PL/SQL budget monitor]
 C --> F[Python KPIs and charts]
 C --> G[Power BI model and DAX]
 E --> H[Monthly reconciler]
 F --> H
 G --> H
```

**Data cleaning:** remove duplicate full rows; convert transaction dates and amounts; quarantine invalid or duplicate identifiers; assign categories using known category labels and description keywords; retain `Uncategorised` when no mapping fits; compute `net_amount` as signed expense or refund. Rejected records remain in `data/rejected`.

**Data modelling:** `FACT_EXPENSES` has one row per accepted transaction. `FACT_MONTHLY_BUDGETS` has one row per month/category allocation. Both share `DIM_DATE` and `DIM_CATEGORY`; only the expense fact joins `DIM_PAYMENT_METHOD`. Never join budget and transaction facts directly at row level because that would multiply budgets. Diagram source: `docs/ER_Diagram.md`.

**Oracle loader:** `src/03_load_sql.py` uses `python-oracledb`, parameterised `executemany` inserts and a transaction with rollback. This is a controlled delete-and-reload utility for a dedicated student project schema, not a production migration script.

**Budget check:** the PL/SQL procedure `budget_check(p_month,p_year)` compares month-level signed net expense with assigned category budgets:
- No allocation → No Budget Assigned.
- Net > budget → Over Budget.
- Net >= 80% of a strictly positive budget (and not over) → Approaching Limit.
- Otherwise → Within Budget.

Zero budgets with positive spending are breaches. Month selection uses an inclusive first date and exclusive start of next month.

## 7. Key performance indicators

| KPI | Computed value |
|---|---:|
| Accepted transactions | 1,000 |
| Gross expenses | ₹4,37,139.49 |
| Refunds | ₹25,891.15 |
| Net expenses | ₹4,11,248.34 |
| Total budget for the year | ₹3,00,000.00 |
| Budget utilisation | 137.08% |
| Budget overspend | ₹1,11,248.34 |
| Average monthly net spending | ₹34,270.70 |
| Highest gross expense category | Uncategorised |
| Accepted uncategorised transactions | 98 |

All values are drawn from synthetic cleaned data. `reports/kpis.json` is the machine-readable record. Gross − refunds = net, and net − budget = overspend.

## 8. Quality assessment

The source has 1,002 rows; one exact duplicate is removed and one invalid negative-amount transaction is quarantined, leaving 1,000 valid transactions. Categories missing from source input are inferred where possible. This approach preserves an explicit audit trail rather than silently deleting unusable rows.

Output: `reports/data_quality_log.csv`, `reports/data_quality_report.md`, `reports/category_corrections.csv`, `data/rejected/duplicate_records.csv`, and `data/rejected/rejected_records.csv`. All 77 category inferences and both quarantined records have row-level evidence.

## 9. Visual analysis and dashboard design

The Python charts are generated in `reports/charts/`: monthly net trend, gross category pie, monthly budget versus actual, and payment-method net distribution. A dark-navy Power BI report is specified in `powerbi/Dashboard_Setup.md`:

1. **Financial Overview**: gross/net/budget/remaining/utilisation KPI cards; monthly line, gross category pie, budget-versus-actual columns and slicers.
2. **Expense Analysis**: category and payment breakdown, top merchants, refund totals, detailed transaction table, and category/month slicers.
3. **Budget Monitoring**: budget matrix with month → category hierarchical expand/drill-down, net, remaining, utilisation, status and category/month slicers. A separate Power BI drill-through target page is an optional enhancement, not an existing native-report feature.

Only import category/payment dimensions with the correct relationship direction to avoid ambiguous fact-to-fact filtering. DAX formulas are listed in `powerbi/DAX_Measures.md`.

## 10. Main insights

Net spending is ₹4,11,248.34, or 137.08% of the annual synthetic allocation. Over-budget spending equals ₹1,11,248.34. Uncategorised is the top category by *gross* value, making category mapping quality a priority; this may reflect deliberate data generation and not a real behavioural pattern. The highest net month is May 2026 at ₹42,745.40. Refunds reduce gross spending by ₹25,891.15.

## 11. Testing and verification

The original baseline had two pytest checks. The current suite contains additional tests for cleaned data, month boundaries, budgets, refund handling, audit preservation, cleaning adjustments and export validation. The current test count and outcome should be taken from the latest Python CI run. A GitHub Actions workflow is configured to execute the Python pipeline and tests on pushes. The status of the latest CI run should be inspected independently. Oracle Free integration has now been executed successfully in GitHub Actions. The resulting monthly SQL export is archived and the annual Oracle net of INR 411,248.34 matches Python exactly. Power BI Desktop was executed on a Windows GitHub Actions runner and its saved PBIX was independently inspected.

The reconciliation script compares monthly values from Python with `reports/sql_results/monthly.csv` and `reports/powerbi_monthly.csv`. The normal run checks **previously saved exports**, not fresh external execution. `--python-only` explicitly records **NOT RUN** for Oracle and Power BI; `--strict` requires valid, complete external exports and fails on missing or mismatched months. Where all three exist, tolerance is ±₹0.01.

### Native Power BI report source verification

A native Power BI project (`powerbi/PBIP/Personal_Expense_Tracker.pbip`) is now included. It contains 3 PBIR pages with 20 bound report visuals, six TMDL tables, 13 DAX measures, and six semantic-model relationships. Microsoft CLI report validation completed with 0 errors and 0 warnings. The Microsoft Tabular Object Model parser also successfully deserialised the six-table semantic model; the corresponding verification is recorded in the GitHub Actions workflow. These checks are **source-level** checks: Power BI Desktop was subsequently installed and operated on a Windows GitHub Actions runner; it successfully loaded, refreshed and saved a genuine `.pbix` with embedded data and all three report pages. [Evidence](https://github.com/HashiTarar/Finance-Tracker-Project/actions/runs/49011391925). The saved PBIX's imported data was subsequently decoded and independently verified for all 12 months against Python and Oracle, as detailed below. The separate live DAX engine was then queried successfully on an actual Windows Power BI Desktop model (run 49016833916); all 12 independently exported DAX months matched Python and Oracle.

## 12. Limitations and planned extensions

The dataset is entirely synthetic, and so patterns do not generalise to real consumers. Categorisation is rule-based rather than ML-based. Oracle Database Free integration is verified in an ephemeral GitHub Actions environment, and Power BI Desktop was run in a Windows GitHub Actions environment (not this local container). The actual PBIX file has now been created using Power BI Desktop and included as `powerbi/Personal_Expense_Tracker.pbix`; the interactive HTML dashboard and browser demo remain supplementary deliverables. An extensible future version could offer better merchant categorisation, secure bank integration, fiscal year support and automated Power BI exports.

## 13. Reproducibility and deliverables

Clone the repository, install requirements, run `src/01_generate_data.py`, `src/02_clean_data.py`, `src/04_analysis_charts.py`, `python -m pytest -q` and `src/05_reconcile_totals.py`. Follow `docs/SETUP.md` to configure Oracle and Power BI in Windows. Review the diagram, data dictionary, KPI definitions, budget procedure, quality report and repository history. Use `docs/Demo_Video_Script.md` to record a factual demonstration.


### Saved Power BI file: actual imported-data reconciliation

The independent verifier `scripts/verify_pbix_embedded_data.py` opened the **real native saved PBIX** and decoded its compressed VertiPaq fact tables, confirming exactly 1,000 accepted expense transactions and 132 monthly category allocations. It recomputed each month from the records stored **inside the PBIX**, and independently compared those values to the Python cleaned records and the successful Oracle SQL export. **All 12 months matched with a maximum absolute difference of INR 0.00**, and annual net spending was INR 411,248.34 in all three sources. Audit proof: `reports/powerbi_embedded_monthly_reconciliation.csv` and the [successful PBIX verification CI run](https://github.com/HashiTarar/Finance-Tracker-Project/actions/runs/49017417214).

This independently verifies the actual imported Power BI data. **A further separate live DAX query was then successfully executed** using Microsoft ADOMD.NET against the actual Power BI Desktop embedded Analysis Services service, and all 12 DAX monthly totals reconciled exactly against Python and Oracle. See `reports/Live_DAX_Three_Platform_Verification.md`. The actual rendered Financial Overview screenshot was captured in the successful Power BI Desktop Windows session and is stored at `docs/screenshots/PowerBI_Desktop_Financial_Overview.png`. The HTML dashboard is supplementary and is not used as proof of the native Power BI report.

### Independent live DAX execution and final three-platform reconciliation

Power BI Desktop was installed on a Windows GitHub Actions runner and opened the genuine `Personal_Expense_Tracker.pbix`. The embedded Analysis Services service was discovered via the actual `msmdsrv.exe` TCP listener, and Microsoft ADOMD.NET submitted both KPI and monthly DAX queries against the **live semantic model**. This is distinct from the previously described PBIX offline data extraction. The DAX query returned gross INR 437,139.49, refunds INR 25,891.15, net INR 411,248.34, budget INR 300,000.00 and 1,000 transactions. Its twelve month-start net rows were compared independently with the Python data pipeline and actual Oracle SQL export. **12/12 months passed within INR 0.01, with maximum difference INR 0.00.** The machine-readable live DAX export and comparison are committed in `reports/powerbi_monthly.csv` and `reports/reconciliation_report.csv`. [Successful native Power BI DAX verification](https://github.com/HashiTarar/Finance-Tracker-Project/actions/runs/49016833916).

## 14. Conclusion

The repository provides the Python foundation, generated synthetic financial data, Oracle modelling/query code, PL/SQL budget logic, Power BI implementation design, quality checks and documentation for a complete student analytics workflow. Its conclusions about synthetic spending are reproducible. Oracle integration was actually executed and verified in GitHub Actions. The native PBIX file has been generated and verified. All 12 calendar months of actual data loaded inside the native PBIX have now been independently reconciled to Python and Oracle, with zero differences, using offline extraction of the real PBIX's compressed VertiPaq model. A separately executed live-DAX query has also PASSED in actual Power BI Desktop on a Windows CI runner, confirming the annual KPI outputs and all 12 monthly comparisons with maximum difference INR 0.00.

**AI assistance disclosure:** Generative AI assisted with project scaffolding, code, documentation and explanation. Final student review, execution and demonstration remain necessary.
