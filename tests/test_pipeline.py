from pathlib import Path
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]

def test_expense_dataset_integrity():
    a=pd.read_csv(ROOT/'data/clean/expenses_clean.csv')
    b=pd.read_csv(ROOT/'data/clean/monthly_budgets_clean.csv')
    assert len(a)==1000
    assert a.transaction_id.is_unique
    assert a.amount.gt(0).all()
    assert a.notna().all().all()
    assert set(a.transaction_type)=={'Expense','Refund'}
    assert set(a.category).issubset(set(b.category))
    assert (a.net_amount.round(2)==a.amount.where(a.transaction_type.eq('Expense'),-a.amount).round(2)).all()

def test_month_end_and_year_end_transactions():
    a=pd.read_csv(ROOT/'data/clean/expenses_clean.csv')
    dates=set(a.transaction_date)
    assert {'2026-01-01','2026-01-31','2026-02-28','2026-12-31'}.issubset(dates)

def test_budgets_unique_month_category_and_nonnegative():
    b=pd.read_csv(ROOT/'data/clean/monthly_budgets_clean.csv')
    assert not b.duplicated(['month_start','category']).any()
    assert b.budget_amount.ge(0).all()
    assert len(b)==132

def test_refunds_and_uncategorised_transactions():
    a=pd.read_csv(ROOT/'data/clean/expenses_clean.csv')
    assert (a.transaction_type=='Refund').any()
    assert (a.category=='Uncategorised').any()
    gross=a.loc[a.transaction_type=='Expense','amount'].sum()
    refunds=a.loc[a.transaction_type=='Refund','amount'].sum()
    assert abs(gross-refunds-a.net_amount.sum())<0.01

def test_rejected_data_and_quality_log():
    a=pd.read_csv(ROOT/'data/rejected/rejected_records.csv')
    q=pd.read_csv(ROOT/'reports/data_quality_log.csv')
    assert len(a)>=1
    assert set(['issue','rule_applied','rows_affected']).issubset(q.columns)
    assert q.rows_affected.ge(0).all()

def test_budget_boundary_fixture():
    sample=pd.DataFrame({
        'date':pd.to_datetime(['2026-01-31','2026-01-31','2026-02-01']),
        'net':[120,-10,50]})
    jan=sample.loc[(sample.date>='2026-01-01')&(sample.date<'2026-02-01'),'net'].sum()
    assert jan==110
    assert jan>100


def test_removed_duplicates_are_preserved_for_audit():
    raw=pd.read_csv(ROOT/'data/raw/expenses.csv')
    duplicates=pd.read_csv(ROOT/'data/rejected/duplicate_records.csv')
    expected=raw.loc[raw.duplicated()].reset_index(drop=True)
    pd.testing.assert_frame_equal(duplicates,expected)
    assert len(duplicates)==1
    assert duplicates.transaction_id.iloc[0]==11


def test_cleaning_adjustments_match_quarantined_records():
    raw=pd.read_csv(ROOT/'data/raw/expenses.csv')
    clean=pd.read_csv(ROOT/'data/clean/expenses_clean.csv')
    duplicates=pd.read_csv(ROOT/'data/rejected/duplicate_records.csv')
    invalid=pd.read_csv(ROOT/'data/rejected/rejected_records.csv')
    gross=lambda a:a.amount.where(a.transaction_type.eq('Expense'),-a.amount).sum()
    assert abs(gross(raw)-gross(clean)-gross(duplicates)-gross(invalid))<0.01
    q=pd.read_csv(ROOT/'reports/data_quality_log.csv').set_index('issue')
    assert q.loc['Duplicate','rows_affected']==len(duplicates)
    assert q.loc['Invalid','rows_affected']==len(invalid)


def test_monthly_export_requires_unique_and_complete_months(tmp_path):
    from runpy import run_path
    import pytest
    validate=run_path(str(ROOT/'src/05_reconcile_totals.py'))['load_monthly_export']
    out=tmp_path/'monthly.csv'
    out.write_text('month_start,net\n2026-01-01,1.00\n2026-01-01,2.00\n')
    with pytest.raises(ValueError,match='duplicate months'):
        validate(out,'oracle',{'2026-01-01'})
    out.write_text('month_start,net\n2026-01-01,1.00\n')
    with pytest.raises(ValueError,match='missing months'):
        validate(out,'powerbi',{'2026-01-01','2026-02-01'})
    out.write_text('month_start,net\n2026-01-01,1.00\n2026-02-01,3.00\n')
    result=validate(out,'powerbi',{'2026-01-01','2026-02-01'})
    assert list(result)==[1.0,3.0]

def test_source_months_and_adjustments_are_fully_reconciled():
    clean=pd.read_csv(ROOT/'data/clean/expenses_clean.csv')
    raw=pd.read_csv(ROOT/'data/raw/expenses.csv')
    raw['month_start']=pd.to_datetime(raw.transaction_date).dt.to_period('M').dt.to_timestamp().dt.strftime('%Y-%m-%d')
    raw['net']=raw.amount.where(raw.transaction_type.eq('Expense'),-raw.amount)
    source=raw.groupby('month_start').net.sum().round(2)
    accepted=clean.groupby('month_start').net_amount.sum().round(2)
    assert len(source)==len(accepted)==12
    delta=(accepted-source).round(2)
    assert delta.loc['2026-02-01']==-451.82
    assert delta.loc['2026-06-01']==50.00
    assert delta.drop(['2026-02-01','2026-06-01']).eq(0).all()
    assert source.notna().all()



def test_every_inferred_category_has_row_level_audit():
    cleaned=pd.read_csv(ROOT/'data/clean/expenses_clean.csv')
    source=pd.read_csv(ROOT/'data/raw/expenses.csv')
    corrected=pd.read_csv(ROOT/'reports/category_corrections.csv')
    logs=pd.read_csv(ROOT/'reports/data_quality_log.csv').set_index('issue')
    assert len(corrected)==logs.loc['Category','rows_affected']
    assert corrected.transaction_id.is_unique
    assert set(corrected.transaction_id).issubset(set(cleaned.transaction_id))
    result=cleaned.set_index('transaction_id').loc[corrected.transaction_id,'category']
    assert result.tolist()==corrected.inferred_category.tolist()
    original=source.drop_duplicates('transaction_id').set_index('transaction_id')
    assert (original.loc[corrected.transaction_id,'category'].fillna('').tolist()
            ==corrected.original_category.astype('string').fillna('').tolist())


def test_budget_month_starts_and_cleaned_expense_months():
    a=pd.read_csv(ROOT/'data/clean/expenses_clean.csv')
    b=pd.read_csv(ROOT/'data/clean/monthly_budgets_clean.csv')
    assert set(pd.to_datetime(b.month_start).dt.strftime('%Y-%m-%d'))==set(
        pd.date_range('2026-01-01',periods=12,freq='MS').strftime('%Y-%m-%d')
    )
    assert (pd.to_datetime(a.transaction_date).dt.to_period('M').dt.strftime('%Y-%m-01')
            ==a.month_start).all()
