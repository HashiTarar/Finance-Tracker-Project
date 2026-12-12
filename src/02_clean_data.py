from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
def clean():
 for p in ['data/clean','data/rejected','reports/charts','reports/sql_results']: (ROOT/p).mkdir(parents=True,exist_ok=True)
 a=pd.read_csv(ROOT/'data/raw/expenses.csv'); b=pd.read_csv(ROOT/'data/raw/monthly_budgets.csv'); logs=[]
 def log(issue,rule,n): logs.append([issue,rule,int(n)])
 dup=a.duplicated(); log('Duplicate','Quarantine exact duplicates',dup.sum()); a.loc[dup].to_csv(ROOT/'data/rejected/duplicate_records.csv',index=False); a=a.loc[~dup].copy()
 a['transaction_date']=pd.to_datetime(a.transaction_date,errors='coerce'); a['amount']=pd.to_numeric(a.amount,errors='coerce')
 invalid=a[['transaction_id','transaction_date','amount','description','payment_method','transaction_type','merchant']].isna().any(axis=1)|a.amount.le(0)|~a.transaction_type.isin(['Expense','Refund'])|a.transaction_id.duplicated(keep=False)
 a.loc[invalid].to_csv(ROOT/'data/rejected/rejected_records.csv',index=False); log('Invalid','Quarantine',invalid.sum()); a=a.loc[~invalid].copy()
 cats=b.category.unique(); missing=~a.category.fillna('').str.strip().str.casefold().isin([c.casefold() for c in cats]); log('Category','Infer from description or Uncategorised',missing.sum())
 def category(row):
  for c in cats:
   if str(row.category).strip().casefold()==c.casefold(): return c
  return next((c for c in cats if c.casefold() in row.description.casefold()),'Uncategorised')
 corrections=a.loc[missing,['transaction_id','transaction_date','description','category']].rename(columns={'category':'original_category'}).copy()
 a['category']=a.apply(category,axis=1)
 corrections['inferred_category']=a.loc[missing,'category'].values
 corrections.to_csv(ROOT/'reports/category_corrections.csv',index=False)
 a['month_start']=a.transaction_date.dt.to_period('M').dt.to_timestamp(); a['net_amount']=a.amount.where(a.transaction_type.eq('Expense'),-a.amount)
 assert not b.duplicated(['month_start','category']).any() and b.budget_amount.ge(0).all()
 a.to_csv(ROOT/'data/clean/expenses_clean.csv',index=False); b.to_csv(ROOT/'data/clean/monthly_budgets_clean.csv',index=False)
 pd.DataFrame(logs,columns=['issue','rule_applied','rows_affected']).to_csv(ROOT/'reports/data_quality_log.csv',index=False)
 dates=pd.DataFrame({'date_key':pd.date_range('2026-01-01','2026-12-31')}); dates['month_start']=dates.date_key.dt.to_period('M').dt.to_timestamp(); dates['year']=dates.date_key.dt.year; dates['month_number']=dates.date_key.dt.month; dates.to_csv(ROOT/'data/clean/dim_date.csv',index=False)
 pd.DataFrame({'category':cats}).to_csv(ROOT/'data/clean/dim_category.csv',index=False); pd.DataFrame({'payment_method':sorted(a.payment_method.unique())}).to_csv(ROOT/'data/clean/dim_payment_method.csv',index=False)
 (ROOT/'reports/data_quality_report.md').write_text(f'# Data quality report\n\nRaw records: {len(pd.read_csv(ROOT/"data/raw/expenses.csv"))}; accepted: {len(a)}; duplicate quarantined: {int(dup.sum())}; invalid quarantined: {int(invalid.sum())}.\n\n- Exact duplicates are retained in `data/rejected/duplicate_records.csv`.\n- Invalid rows are retained in `data/rejected/rejected_records.csv`.\n- The row-level category inference audit is in `reports/category_corrections.csv`.\n- Every affected-row count is recorded in `reports/data_quality_log.csv`.\n- All records are synthetic.\n')
 return a,b
if __name__=='__main__': clean()
