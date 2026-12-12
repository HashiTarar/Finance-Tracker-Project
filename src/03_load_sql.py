from pathlib import Path
import os, csv, oracledb
from dotenv import load_dotenv
R=Path(__file__).resolve().parents[1]; load_dotenv(R/'.env')
(R/'reports/sql_results').mkdir(parents=True,exist_ok=True)
with oracledb.connect(user=os.environ['ORACLE_USER'],password=os.environ['ORACLE_PASSWORD'],dsn=os.environ['ORACLE_DSN']) as conn:
 with conn.cursor() as cur:
  try:
   for t in ['fact_expenses','fact_monthly_budgets','dim_date','dim_category','dim_payment_method']: cur.execute('DELETE FROM '+t)
   for table,file,cols in [('dim_date','dim_date',['date_key','month_start','year','month_number']),('dim_category','dim_category',['category']),('dim_payment_method','dim_payment_method',['payment_method']),('fact_expenses','expenses_clean',['transaction_id','transaction_date','description','category','amount','payment_method','transaction_type','merchant']),('fact_monthly_budgets','monthly_budgets_clean',['budget_id','month_start','category','budget_amount'])]:
    with open(R/f'data/clean/{file}.csv',newline='') as f: rows=list(csv.DictReader(f))
    vals=[tuple(row[c] for c in cols) for row in rows]; binds=[f"TO_DATE(:{i+1},'YYYY-MM-DD')" if c in ['date_key','month_start','transaction_date'] else f':{i+1}' for i,c in enumerate(cols)]
    cur.executemany(f'INSERT INTO {table} ({",".join(cols)}) VALUES ({",".join(binds)})',vals)
    print(table,len(vals))
   conn.commit()
  except Exception:
   conn.rollback(); raise
  cur.execute("SELECT TO_CHAR(month_start,'YYYY-MM-DD'),net FROM monthly_spending ORDER BY month_start")
  with open(R/'reports/sql_results/monthly.csv','w',newline='') as f:
   w=csv.writer(f); w.writerow(['month_start','net']); w.writerows(cur.fetchall())
