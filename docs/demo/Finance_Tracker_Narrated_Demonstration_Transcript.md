# Personal Expense Tracker — narrated presentation transcript

**Format:** Computer-generated narration with original slides and genuine still screenshots captured from Power BI Desktop. This is not a continuous live software recording.

**Duration:** 5.65 minutes. **Data:** Synthetic INR transactions, 2026.

## 1. Personal Expense Tracker

This presentation demonstrates the Personal Expense Tracker and Budget Dashboard, a banking and finance analytics project for second-year computer science students. Instead of using private bank statements, the project creates synthetic expenses and monthly budgets denominated in Indian rupees. The objective is to show a complete and auditable data workflow. Python generates, validates and categorises transactions. Oracle Database stores relational facts and dimensions and executes a PL SQL budget-checking procedure. Microsoft Power BI Desktop provides the final analytical report. The screenshots included here were captured from the real Power BI Desktop application. This narrated presentation is based on those captures and the tested repository, not a claim that the whole presentation is a live screen recording.

## 2. Synthetic dataset and quality controls

First, the Python generator produces one thousand normal transactions across the twelve months of 2026, plus an intentionally duplicated record and a record with an invalid negative amount. The source therefore contains one thousand and two rows. The cleaning code quarantines the duplicate and the invalid transaction rather than silently deleting the evidence. It accepts exactly one thousand valid rows. Missing category values are inferred when known keywords appear in transaction descriptions; otherwise the Uncategorised label is retained. All seventy-seven category adjustments have a row-level audit file. There are also explicit month-end examples and refund entries, so the project tests boundaries and refund arithmetic.

## 3. Python reconciliation and financial KPIs

Python calculates every key performance indicator directly from the cleaned records. Gross expenses total four lakh thirty-seven thousand one hundred thirty-nine rupees and forty-nine paise. Refunds offset twenty-five thousand eight hundred ninety-one rupees and fifteen paise. As a result, annual net expenses are four lakh eleven thousand two hundred forty-eight rupees and thirty-four paise. The synthetic annual budget is three lakh rupees, giving budget utilisation of one hundred thirty-seven point zero eight percent. The highest net spending month is May 2026. To preserve traceability, the reconciliation report separately shows the duplicate removal adjustment in February and the invalid transaction adjustment in June. It never assumes that the raw and cleaned totals should match without these documented corrections.

## 4. Oracle dimensional model and PL/SQL

Next, the cleaned data is loaded into Oracle Database using parameterised Python inserts. The relational design separates the transaction fact from the monthly budget fact, sharing date and category dimensions while payment method applies only to expenses. This prevents accidental duplication of budget amounts. The SQL layer includes views for monthly net spending, category spending, and budget-versus-actual values. The stored procedure budget check receives a year and month and prints a status for each category. It flags over-budget amounts, marks approaching limits from eighty percent of a positive budget, and handles categories with zero or missing allocations explicitly. An independent Oracle Free integration workflow executed the schema, data loader and procedure successfully.

## 5. Native Power BI: Financial Overview

The project contains a genuine native Power BI report, not merely a browser imitation. The Financial Overview page combines the main financial metrics with a monthly net-spending trend, a pie chart of gross expense contributions by category, and a chart comparing net expenses with the monthly budget. The model uses a shared month dimension, so its page slicers filter the relevant transaction and budget facts. The total expenditure exceeds the synthetic annual allocation, but the purpose of this finding is analytical rather than personal financial advice. The source Power BI project is editable in its native project format, and the GitHub repository also contains the saved Power BI Desktop file.

## 6. Native Power BI: Expense Analysis

The second Power BI page focuses on expense analysis. A category slicer and a month slicer help narrow the report to a selected part of the year or a particular spending category. The grouped bar charts compare gross expenses by category, net spending by payment method, and major merchants. A transaction detail table exposes dates, merchant descriptions, categories, refund or expense types, and amounts, making anomalies easier to investigate. Every refund is stored as a positive absolute amount but subtracts from net spending. The page is also useful for explaining why Uncategorised is the largest gross category in this deliberately synthetic dataset and why better merchant categorisation would be a natural future extension.

## 7. Native Power BI: Budget Monitoring

The Budget Monitoring page displays allocated budgets, actual net expenses, remaining amounts, utilisation percentages and status labels. Its matrix groups records by month and category, providing a natural hierarchy for drilling into the details of a particular allocation. This page deliberately compares complete category and month spending with complete budgets. A payment-method filter would show only part of the spending and could make the comparison misleading, because budgets do not have a payment-method grain. The supplementary browser dashboard therefore ignores the payment filter on its budget page and suppresses the overview budget comparison when a payment method is selected. This is a useful example of applying data modelling knowledge to practical reporting.

## 8. Independent checks and limitations

The project is supported by automated tests and external integration evidence. Python tests check validity, duplicate and invalid-row audits, categorisation corrections, month boundaries, refund logic and reconciliation. The historical Oracle and genuine Power BI Desktop queries matched all twelve months of net expenditure to the cent. A separate model extraction also confirmed the real rows stored in the Power BI file. The repository contains the native Power BI project, SQL scripts, a code-based dashboard preview, screenshots, and a technical audit. These validations prove the recorded execution, but they do not imply access to live bank accounts or guarantee that every future data variation will succeed. This concludes the reproducible project demonstration. Thank you.
