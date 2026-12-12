-- Query 1: monthly gross, refunds and net.
SELECT * FROM monthly_spending ORDER BY month_start;
-- Query 2: annual category totals.
SELECT category,SUM(gross) gross,SUM(refunds) refunds,SUM(net) net
FROM category_spending GROUP BY category ORDER BY gross DESC;
-- Query 3: category budget utilisation and status.
SELECT month_start,category,budget_amount,net,
       ROUND(100*net/NULLIF(budget_amount,0),2) AS utilisation_pct,budget_status
FROM budget_actual ORDER BY month_start,category;
-- Query 4: budget breaches.
SELECT * FROM budget_actual WHERE budget_status='Over Budget' ORDER BY month_start,category;
-- Query 5: payment method net spend.
SELECT payment_method,
       SUM(CASE WHEN transaction_type='Expense' THEN amount ELSE -amount END) net
FROM fact_expenses GROUP BY payment_method ORDER BY net DESC;
-- Query 6: month-over-month comparison.
SELECT month_start,net,LAG(net) OVER(ORDER BY month_start) previous_net,
       ROUND(100*(net-LAG(net) OVER(ORDER BY month_start)) /
             NULLIF(LAG(net) OVER(ORDER BY month_start),0),2) growth_pct
FROM monthly_spending ORDER BY month_start;
-- Query 7: top 5 merchants by gross expenses.
SELECT merchant,SUM(amount) gross FROM fact_expenses
WHERE transaction_type='Expense' GROUP BY merchant
ORDER BY gross DESC FETCH FIRST 5 ROWS ONLY;
-- Query 8: unresolved categorisation.
SELECT * FROM fact_expenses WHERE category='Uncategorised' ORDER BY transaction_date;
-- Query 9: monthly refunds and transaction count.
SELECT TRUNC(transaction_date,'MM') month_start,
       SUM(CASE WHEN transaction_type='Refund' THEN amount ELSE 0 END) refunds,
       COUNT(*) transaction_count
FROM fact_expenses GROUP BY TRUNC(transaction_date,'MM') ORDER BY month_start;
