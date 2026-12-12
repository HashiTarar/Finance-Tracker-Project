CREATE OR REPLACE PROCEDURE budget_check(p_month NUMBER,p_year NUMBER) AS
 start_date DATE;
 status VARCHAR2(30);
BEGIN
 IF p_month NOT BETWEEN 1 AND 12 OR p_month IS NULL OR p_year IS NULL THEN RAISE_APPLICATION_ERROR(-20001,'Invalid month/year'); END IF;
 start_date := TO_DATE(TO_CHAR(p_year,'FM0000')||TO_CHAR(p_month,'FM00')||'01','YYYYMMDD');
 FOR r IN (SELECT c.category,b.budget_amount,NVL(SUM(CASE WHEN e.transaction_type='Expense' THEN e.amount ELSE -e.amount END),0) net FROM dim_category c LEFT JOIN fact_monthly_budgets b ON b.category=c.category AND b.month_start=start_date LEFT JOIN fact_expenses e ON e.category=c.category AND e.transaction_date>=start_date AND e.transaction_date<ADD_MONTHS(start_date,1) GROUP BY c.category,b.budget_amount) LOOP
 status := CASE WHEN r.budget_amount IS NULL THEN 'No Budget Assigned' WHEN r.net>r.budget_amount THEN 'Over Budget' WHEN r.budget_amount>0 AND r.net>=0.8*r.budget_amount THEN 'Approaching Limit' ELSE 'Within Budget' END;
 DBMS_OUTPUT.PUT_LINE(r.category||': '||status||' | Net: '||r.net||' | Remaining: '||(r.budget_amount-r.net)||' | Utilisation: '||CASE WHEN r.budget_amount>0 THEN TO_CHAR(ROUND(100*r.net/r.budget_amount,2)) ELSE 'N/A' END);
 END LOOP;
END;
/
