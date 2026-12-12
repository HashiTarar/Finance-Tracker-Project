# Project 9 — 30 Viva Questions and Answers

### Q1. What problem does this project solve?
It consolidates synthetic payment records, handles quality issues and compares category/monthly spending against budgets.

### Q2. Why use synthetic data?
It demonstrates financial analytics without exposing real personal transactions and supports repeatable tests.

### Q3. What is ETL?
Extract, Transform and Load: read data, clean/derive fields, then load Oracle tables.

### Q4. Why does the generator use a fixed seed?
Seed 42 reproduces the same random transactions, facilitating regression testing.

### Q5. What is the difference between gross and net expenses?
Gross sums Expenses only; net deducts Refund amounts once.

### Q6. How are refunds represented?
Positive amount with transaction_type Refund; net_amount is negative for analytical aggregation.

### Q7. What constitutes a data-quality problem?
Duplicate rows, invalid or missing values, nonpositive amounts, or unsupported transaction types.

### Q8. What happens to invalid records?
They are quarantined in rejected_records.csv and counted in the quality log.

### Q9. How are missing categories handled?
Description keywords are matched to known labels; otherwise the category is Uncategorised.

### Q10. What is a star schema?
A dimensional model consisting of facts surrounded by shared descriptive dimensions.

### Q11. What is the grain of FACT_EXPENSES?
Exactly one accepted transaction per transaction_id.

### Q12. What is the grain of FACT_MONTHLY_BUDGETS?
Exactly one category budget allocation per month_start and category.

### Q13. Why have two fact tables?
Budgets and expenses have different granularities; combining raw transactions with budgets would duplicate budget amounts.

### Q14. What are primary and foreign keys?
A primary key uniquely identifies a row; a foreign key ensures its reference exists in a related dimension.

### Q15. Why use DIM_DATE?
It standardises calendar grouping and supports month, year and date-based analysis.

### Q16. Why is DIM_PAYMENT_METHOD linked only to expenses?
Budget allocations do not have payment-method meaning, so applying that slicer to budgets would misstate the figures.

### Q17. What is a PL/SQL procedure?
Named Oracle procedural logic combining SQL statements with control flow, parameters and variables.

### Q18. What does budget_check do?
For a requested month/year, it calculates category net spending, compares budget and prints classification.

### Q19. What is the Approaching Limit threshold?
For positive budgets, utilisation of at least 80% and at most 100%.

### Q20. When is Over Budget assigned?
When net spending exceeds the assigned monthly budget, including a zero-budget category with positive net spending.

### Q21. How is a missing budget distinguished from zero budget?
Missing budget has no allocation row; zero budget has a row with budget_amount equal to zero.

### Q22. Why use an exclusive upper date bound?
transaction_date >= first of month AND < first of next month includes all dates in the month without overlap.

### Q23. What is the SQL LAG function?
A window function returning a previous ordered row, useful for comparing one month's spend with the previous month.

### Q24. What does executemany do?
It batches parameterised SQL statements, improving loading efficiency compared to per-row execution.

### Q25. Why use commit and rollback?
A commit makes a complete load permanent; a rollback prevents partial database changes after an error.

### Q26. What is a DAX measure?
A filter-context-aware calculation in Power BI, such as Net Expenses or Budget Utilisation %.

### Q27. What are slicers and drill-through?
Slicers interactively filter visuals; drill-through navigates to detail pages using a selected context.

### Q28. Why use a dedicated month dimension in Power BI?
To filter both expense and budget facts consistently despite their different date grains.

### Q29. What is reconciliation?
Independently comparing Python, Oracle and Power BI monthly totals and documenting discrepancies.

### Q30. How do you verify and present this project?
Execute Python tests, run Oracle queries/procedure, build the PBIX, reconcile to ₹0.01, record actual screenshots/video, and explain limitations.
 
## Practice round

Explain your pipeline in 60 seconds, then rehearse questions 5, 9, 12, 18, 20, 22, 26, 27, 28, and 29 without looking at the answers. Show actual scripts, charts and verified database/Power BI outputs only when those environments have been run.
