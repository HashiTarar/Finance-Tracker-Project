# KPI definitions and business questions

The accounting convention for every KPI is **positive amount per row**, with transaction_type indicating whether an amount is an Expense or Refund. Refunds subtract from net expenses.

| KPI | Definition | Source |
| --- | --- | --- |
| Gross expenses | Sum of `amount` for `Expense` rows | FACT_EXPENSES |
| Refunds | Sum of `amount` for `Refund` rows | FACT_EXPENSES |
| Net expenses | Gross expenses minus refunds | FACT_EXPENSES |
| Budget | Sum of `budget_amount` for the filtered month/category | FACT_MONTHLY_BUDGETS |
| Budget variance | Net expenses minus budget | Combined facts |
| Budget remaining | Budget minus net expenses | Combined facts |
| Budget utilisation | Net expenses divided by budget, expressed as percent | Combined facts |
| Month-over-month change | (Current month net minus prior month net) / prior month net | Monthly spending |
| Transaction count | Number of accepted transaction rows | FACT_EXPENSES |
| Uncategorised count | Number of accepted records assigned Uncategorised | FACT_EXPENSES |

When budget equals 0, budget utilisation is undefined (display N/A), and positive net expenses are classified Over Budget. A category without a budget is No Budget Assigned.

## Five analytical questions
1. How does net spending change from month to month?
2. Which category accounts for the largest gross annual expense?
3. Which monthly categories breach or approach their allocated budget?
4. How much do refunds change net spending?
5. Are certain payment methods, merchants or month-end dates associated with larger expenses?

## Business acceptance criteria
Python, Oracle and Power BI **monthly net totals** should agree to within ₹0.01 once the same cleaning rules have been applied. Source-versus-clean differences must be explained by quarantine and duplicate removal; never conceal them.
