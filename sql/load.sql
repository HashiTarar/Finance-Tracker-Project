-- Optional SQLcl / SQL*Plus launcher for the tested Python-to-Oracle bulk loader.
-- Run from the repository ROOT, after executing schema.sql and views.sql:
--
--   sql user/password@connect-string @sql/load.sql
--
-- Requires Python, requirements.txt dependencies, and .env credentials.
-- In SQL Developer, running the Python command directly from a terminal is
-- the portable path if your worksheet does not support HOST.
--
-- This does NOT load example values or pretend to have imported data:
-- the Python loader inserts all dimensions, expenses and budget rows from
-- the cleaned CSVs using parameterised Oracle executemany() calls.
PROMPT Loading cleaned synthetic CSV records into the project Oracle schema...
HOST python src/03_load_sql.py

PROMPT Checking loaded project row counts...
SELECT 'FACT_EXPENSES' AS table_name, COUNT(*) AS loaded_rows FROM fact_expenses
UNION ALL
SELECT 'FACT_MONTHLY_BUDGETS', COUNT(*) FROM fact_monthly_budgets
UNION ALL
SELECT 'DIM_CATEGORY', COUNT(*) FROM dim_category;

PROMPT Checking the Oracle-calculated annual net expenditure...
SELECT ROUND(SUM(net), 2) AS annual_net_inr FROM monthly_spending;
