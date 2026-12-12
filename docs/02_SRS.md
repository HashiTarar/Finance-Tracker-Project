# Software Requirements Specification

## 1. Purpose
Implement an auditable expense-tracking and budget-monitoring analytics project using synthetic 2026 transactions.

## 2. Actors
Student analyst (generates, cleans, analyses, presents); reviewer (inspects outputs and reproducibility).

## 3. Functional requirements
- FR01: Generate at least 1,000 deterministic synthetic transactions with 12 months of date coverage.
- FR02: Import expenses and monthly budget CSVs.
- FR03: Identify duplicate rows, invalid amounts and missing fields.
- FR04: Assign expense categories using exact values or description keywords; fall back to Uncategorised.
- FR05: Quarantine invalid rows, log counts and maintain clean CSV exports.
- FR06: Create conformed date/category dimensions, payment dimension and expense/monthly budget fact tables.
- FR07: Run monthly/category/payment/merchant SQL analyses and refund adjustments.
- FR08: Calculate budget statuses using PL/SQL: No Budget Assigned, Within Budget, Approaching Limit (80%–100%), Over Budget (>100%).
- FR09: Produce KPI metrics and PNG/SVG chart outputs.
- FR10: Document measures and implement a three-page Power BI report with category, month and payment filters.
- FR11: Reconcile Python, Oracle and Power BI monthly totals with INR 0.01 tolerance.
- FR12: Supply automated tests, README, documentation and demo instructions.

## 4. Non-functional requirements
- NFR01: Synthetic data only; no private bank records or credentials committed.
- NFR02: Reproducible with fixed random seed 42.
- NFR03: Use parameterised Oracle bindings and transaction rollback on failure.
- NFR04: Validate foreign-key integrity and source/clean totals.
- NFR05: Keep scripts runnable independently from the repository root.
- NFR06: Use INR and consistent month-start granularity; start inclusive, next month exclusive.
- NFR07: Clearly mark third-party integration tests NOT RUN when unavailable.

## 5. Assumptions
Local Python, Oracle Free and Power BI Desktop can be installed on Windows. Users configure a local .env which is ignored by Git.

## 6. Acceptance tests
Unique IDs, nonnegative positive-valued transaction amounts, valid dates and categories, correct signed refunds, 31-Jan/1-Feb boundary allocation, over-budget procedure output, chart render, and monthly reconciliations.
