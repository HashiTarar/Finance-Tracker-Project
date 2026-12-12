# P1 — Problem statement and objectives

Personal spending is often stored as transaction-level records without consistent categories or a monthly budget comparison. Invalid records, refunds and transactions at month boundaries can distort financial summaries. This project builds a reproducible synthetic-data analytics pipeline using Python, Oracle SQL/PLSQL and Power BI to clean, analyse and visualise expenses with transparent reconciliation.

## Measurable objectives
1. Generate a deterministic, at-least-1,000-row synthetic dataset representing 12 months of spending in INR.
2. Clean duplicate/invalid transactions and document every rejected or inferred category.
3. Calculate monthly gross, refund, net and category-budget variances; flag breaches at over 100% and warnings from 80% inclusive.
4. Verify that Python, Oracle and Power BI month-level net totals match within ₹0.01 after cleaning, and demonstrate the results using three Power BI pages.

See `docs/KPI_Definitions.md` for formulas and five business questions.
