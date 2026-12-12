from pathlib import Path
import pandas as pd
R=Path(__file__).resolve().parents[1]; a=pd.read_csv(R/'data/clean/expenses_clean.csv'); raw=pd.read_csv(R/'data/raw/expenses.csv'); raw['month_start']=pd.to_datetime(raw.transaction_date).dt.to_period('M').astype(str)+'-01'; raw['net']=raw.amount.where(raw.transaction_type.eq('Expense'),-raw.amount); m=a.groupby('month_start').net_amount.sum().rename('python_net').to_frame(); m['source_net']=raw.groupby('month_start').net.sum(); m['cleaning_adjustments']=m.python_net-m.source_net
for label,path in [('oracle','reports/sql_results/monthly.csv'),('powerbi','reports/powerbi_monthly.csv')]:
 p=R/path; m[label+'_net']=pd.read_csv(p).set_index('month_start').net if p.exists() else float('nan')
m['status']=m.apply(lambda r:'NOT RUN' if pd.isna(r.oracle_net) or pd.isna(r.powerbi_net) else ('PASS' if max(abs(r.python_net-r.oracle_net),abs(r.python_net-r.powerbi_net))<=.01 else 'FAIL'),axis=1); m.to_csv(R/'reports/reconciliation_report.csv')
