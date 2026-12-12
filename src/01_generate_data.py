from pathlib import Path
import random, pandas as pd
ROOT=Path(__file__).resolve().parents[1]
(ROOT/'data/raw').mkdir(parents=True,exist_ok=True)
r=random.Random(42)
cats=['Food','Groceries','Transportation','Shopping','Education','Healthcare','Entertainment','Utilities','Rent','Miscellaneous','Uncategorised']
rows=[]
for i in range(1000):
 d=pd.Timestamp('2026-01-01')+pd.Timedelta(days=r.randrange(365)); c=r.choice(cats)
 if i<5: d=pd.Timestamp(['2026-01-31','2026-02-28','2026-03-31','2026-12-31','2026-01-01'][i])
 rows.append([i+1,d.date().isoformat(),c+' purchase' if c!='Uncategorised' else 'Unknown vendor',c if i%13 else '',r.randint(100,90000)/100,r.choice(['UPI','Cash','Debit Card','Credit Card','Net Banking']),'Refund' if i%17==0 else 'Expense',c+' merchant'])
cols=['transaction_id','transaction_date','description','category','amount','payment_method','transaction_type','merchant']
rows += [rows[10].copy(),[1001,'2026-06-01','Invalid','Food',-50,'Cash','Expense','Unknown']]
pd.DataFrame(rows,columns=cols).to_csv(ROOT/'data/raw/expenses.csv',index=False)
pd.DataFrame([(i*len(cats)+j+1,str(m.date()),c,2500 if c!='Uncategorised' else 0) for i,m in enumerate(pd.date_range('2026-01-01',periods=12,freq='MS')) for j,c in enumerate(cats)],columns=['budget_id','month_start','category','budget_amount']).to_csv(ROOT/'data/raw/monthly_budgets.csv',index=False)
