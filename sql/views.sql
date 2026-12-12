-- Run after sql/schema.sql. All values use expense-positive/refund-negative semantics.
CREATE OR REPLACE VIEW monthly_spending AS
SELECT TRUNC(transaction_date,'MM') AS month_start,
       SUM(CASE WHEN transaction_type='Expense' THEN amount ELSE 0 END) AS gross,
       SUM(CASE WHEN transaction_type='Refund' THEN amount ELSE 0 END) AS refunds,
       SUM(CASE WHEN transaction_type='Expense' THEN amount ELSE -amount END) AS net
FROM fact_expenses
GROUP BY TRUNC(transaction_date,'MM');

CREATE OR REPLACE VIEW category_spending AS
SELECT TRUNC(transaction_date,'MM') AS month_start, category,
       SUM(CASE WHEN transaction_type='Expense' THEN amount ELSE 0 END) AS gross,
       SUM(CASE WHEN transaction_type='Refund' THEN amount ELSE 0 END) AS refunds,
       SUM(CASE WHEN transaction_type='Expense' THEN amount ELSE -amount END) AS net
FROM fact_expenses
GROUP BY TRUNC(transaction_date,'MM'), category;

CREATE OR REPLACE VIEW budget_actual AS
SELECT COALESCE(b.month_start,s.month_start) AS month_start,
       COALESCE(b.category,s.category) AS category,
       b.budget_amount, NVL(s.gross,0) AS gross,
       NVL(s.refunds,0) AS refunds, NVL(s.net,0) AS net,
       CASE WHEN b.budget_amount IS NULL THEN 'No Budget Assigned'
            WHEN NVL(s.net,0)>b.budget_amount THEN 'Over Budget'
            WHEN b.budget_amount>0 AND NVL(s.net,0)>=0.8*b.budget_amount THEN 'Approaching Limit'
            ELSE 'Within Budget' END AS budget_status
FROM fact_monthly_budgets b
FULL OUTER JOIN category_spending s
  ON b.month_start=s.month_start AND b.category=s.category;

CREATE OR REPLACE VIEW monthly_reconciliation AS
SELECT month_start, net FROM monthly_spending;
