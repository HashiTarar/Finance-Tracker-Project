# Project 9 — Personal Expense Tracker and Budget Dashboard
ABES Engineering College | Student details pending
## Abstract
A synthetic expense pipeline cleans transactions, calculates KPIs and prepares Oracle and Power BI analysis.
## Method
# Problem statement
Personal expenses recorded across payment methods are difficult to track consistently. Missing categories and refunds can distort monthly spending totals. A reproducible analytics pipeline can reconcile transactions and identify budget breaches.
## Objectives
Process 1,000 valid synthetic transactions; answer at least seven SQL questions; reconcile monthly net totals within INR 0.01; create three dashboard pages and flag overspending.
## Business questions
How does spending change monthly? Which category contributes most? Which categories exceed budget? How do refunds affect spending? Which patterns inform budget planning?

# Star schema
```mermaid
erDiagram
 DIM_DATE ||--o{ FACT_EXPENSES : dates
 DIM_DATE ||--o{ FACT_MONTHLY_BUDGETS : month_start
 DIM_CATEGORY ||--o{ FACT_EXPENSES : category
 DIM_CATEGORY ||--o{ FACT_MONTHLY_BUDGETS : category
 DIM_PAYMENT_METHOD ||--o{ FACT_EXPENSES : method
```
Expense grain: one transaction. Budget grain: one category per month. Aggregate separately before joining to avoid multiplying budgets.

## Results
| KPI | Value |
|---|---|
|gross_expenses|437139.49|
|refunds|25891.15|
|net_expenses|411248.34|
|total_budget|300000.0|
|transaction_count|1000|
|average_monthly_spending|34270.7|
|highest_gross_category|Uncategorised|
|uncategorised_count|98|
|remaining_budget|-111248.34|
|budget_utilisation_pct|137.08|
|budget_variance|111248.34|
## Quality
# Data quality
Raw rows: 1002; accepted: 1000; duplicate: 1; rejected: 1. See CSV log.

## Insights
# Calculated insights
Highest gross category: Uncategorised. Net spending: INR 411,248.34. Peak month: 2026-05-01 (INR 42,745.40). Review this month and the highest spending category before adjusting budgets.

## Testing and limitations
Two Python tests passed. Oracle and Power BI not run; screenshots and reconciliation pending. Synthetic data is not representative of real spending. AI-assisted implementation.
## Conclusion
Python pipeline is operational; external integration requires local validation.
