# DAX measures
Create each measure separately using Modeling > New measure. Table names below match renamed CSV imports.
```dax
Gross Expenses = CALCULATE(SUM(FACT_EXPENSES[amount]), KEEPFILTERS(FACT_EXPENSES[transaction_type] = "Expense"))
Total Refunds = CALCULATE(SUM(FACT_EXPENSES[amount]), KEEPFILTERS(FACT_EXPENSES[transaction_type] = "Refund"))
Net Expenses = COALESCE([Gross Expenses],0)-COALESCE([Total Refunds],0)
Total Budget = SUM(FACT_MONTHLY_BUDGETS[budget_amount])
Remaining Budget = [Total Budget]-[Net Expenses]
Budget Utilisation % = DIVIDE([Net Expenses],[Total Budget])
Budget Variance = [Net Expenses]-[Total Budget]
Transaction Count = COUNTROWS(FACT_EXPENSES)
Average Monthly Spending = AVERAGEX(VALUES(DIM_DATE[month_start]),[Net Expenses])
Previous Month Spending = VAR CurrentMonth = SELECTEDVALUE(DIM_MONTH[month_start]) VAR PriorMonth = EDATE(CurrentMonth,-1) VAR HasPrior = CONTAINS(ALL(DIM_MONTH), DIM_MONTH[month_start], PriorMonth) RETURN IF(ISBLANK(CurrentMonth) || NOT(HasPrior), BLANK(), CALCULATE([Net Expenses], FILTER(ALL(DIM_MONTH), DIM_MONTH[month_start] = PriorMonth)))
MoM Growth % = DIVIDE([Net Expenses]-[Previous Month Spending],[Previous Month Spending])
Uncategorised Transactions = CALCULATE([Transaction Count],KEEPFILTERS(DIM_CATEGORY[category]="Uncategorised"))
Highest Spending Category = CONCATENATEX(TOPN(1,VALUES(DIM_CATEGORY[category]),[Gross Expenses],DESC,DIM_CATEGORY[category],ASC),DIM_CATEGORY[category],", ")
```
Budget is monthly: use month-level filters for budget visuals. Payment and transaction type filter expenses only; disable their interactions with budget monitoring visuals to avoid misleading comparisons.
