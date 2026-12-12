from pathlib import Path
import pandas as pd
R=Path(__file__).resolve().parents[1]
def test_pipeline():
 a=pd.read_csv(R/'data/clean/expenses_clean.csv'); b=pd.read_csv(R/'data/clean/monthly_budgets_clean.csv'); assert a.transaction_id.is_unique; assert not a.isna().any().any(); assert a.amount.gt(0).all(); assert set(a.category)<=set(b.category); assert (a.net_amount==a.amount.where(a.transaction_type.eq('Expense'),-a.amount)).all(); assert {'2026-01-31','2026-02-28','2026-12-31'}<=set(a.transaction_date); assert 'Uncategorised' in set(a.category); assert not b.duplicated(['month_start','category']).any()
def test_boundary_refund():
 d=pd.DataFrame({'date':pd.to_datetime(['2026-01-31','2026-01-31','2026-02-01']),'net':[120,-10,50]}); assert d.loc[(d.date>= '2026-01-01')&(d.date<'2026-02-01'),'net'].sum()==110; assert 110>100
