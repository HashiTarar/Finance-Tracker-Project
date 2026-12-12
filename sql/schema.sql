CREATE TABLE dim_date (date_key DATE PRIMARY KEY, month_start DATE NOT NULL, year NUMBER(4), month_number NUMBER(2));
CREATE TABLE dim_category (category VARCHAR2(40) PRIMARY KEY);
CREATE TABLE dim_payment_method (payment_method VARCHAR2(40) PRIMARY KEY);
CREATE TABLE fact_expenses (transaction_id NUMBER PRIMARY KEY, transaction_date DATE NOT NULL REFERENCES dim_date(date_key), description VARCHAR2(200) NOT NULL, category VARCHAR2(40) NOT NULL REFERENCES dim_category(category), amount NUMBER(12,2) NOT NULL CHECK(amount>0), payment_method VARCHAR2(40) NOT NULL REFERENCES dim_payment_method(payment_method), transaction_type VARCHAR2(10) NOT NULL CHECK(transaction_type IN ('Expense','Refund')), merchant VARCHAR2(100) NOT NULL);
CREATE TABLE fact_monthly_budgets (budget_id NUMBER PRIMARY KEY, month_start DATE NOT NULL REFERENCES dim_date(date_key), category VARCHAR2(40) NOT NULL REFERENCES dim_category(category), budget_amount NUMBER(12,2) NOT NULL CHECK(budget_amount>=0), UNIQUE(month_start,category), CHECK(month_start=TRUNC(month_start,'MM')));
CREATE INDEX ix_exp_date_cat ON fact_expenses(transaction_date,category);
