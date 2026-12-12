"""Read the ACTUAL saved PBIX's imported VertiPaq records, without running DAX.

Independent validation of the embedded tabular model against Python and Oracle.
A genuine live DAX query is a separate acceptance test.
"""
from pathlib import Path
import json
from decimal import Decimal
import pandas as pd
from pbixray import PBIXRay

ROOT=Path(__file__).resolve().parents[1]
PBIX=ROOT/"powerbi"/"Personal_Expense_Tracker.pbix"
OUT=ROOT/"reports"
OUT.mkdir(parents=True,exist_ok=True)
if not PBIX.is_file():
    raise FileNotFoundError("Native .pbix missing; this test never substitutes source CSV for PBIX")

print("Opening embedded Power BI VertiPaq DataModel",PBIX,PBIX.stat().st_size,"bytes")
model=PBIXRay(str(PBIX))
exp=model.get_table("FACT_EXPENSES")
budget=model.get_table("FACT_MONTHLY_BUDGETS")
print("PBIX FACT_EXPENSES:",exp.shape,"columns:",list(exp.columns))
print("PBIX FACT_MONTHLY_BUDGETS:",budget.shape,"columns:",list(budget.columns))

if len(exp)!=1000 or len(budget)!=132:
    raise AssertionError("PBIX imported fact row counts differ from accepted sources")

needed={'transaction_date','transaction_type','amount'}
assert needed.issubset(exp.columns),f"Missing imported expense columns: {needed - set(exp.columns)}"
exp['amount']=pd.to_numeric(exp['amount'],errors='raise')
assert exp.amount.gt(0).all()
types=exp.transaction_type.astype(str).str.strip()
assert set(types)=={'Expense','Refund'}
exp['month_start']=pd.to_datetime(exp.transaction_date,errors='raise').dt.to_period('M').dt.to_timestamp()
exp['signed']=exp.amount.where(types.eq('Expense'),-exp.amount)
monthly=exp.groupby('month_start',sort=True).signed.sum().round(2)
gross=round(exp.loc[types.eq('Expense'),'amount'].sum(),2)
refunds=round(exp.loc[types.eq('Refund'),'amount'].sum(),2)
net=round(monthly.sum(),2)
print("PBIX embedded gross, refunds, net (INR):",gross,refunds,net)
assert abs(gross - 437139.49) <= 0.01
assert abs(refunds - 25891.15) <= 0.01
assert abs(net - 411248.34) <= 0.01

budget['budget_amount']=pd.to_numeric(budget.budget_amount,errors='raise')
assert abs(budget.budget_amount.sum()-300000.0) <= 0.01

src=pd.read_csv(ROOT/'data/clean/expenses_clean.csv')
oracle=pd.read_csv(ROOT/'reports/sql_results/monthly.csv')
src_month=src.groupby('month_start').net_amount.sum().round(2)
oracle_month=oracle.set_index('month_start')['net']
assert len(monthly)==12, f"PBIX contains {len(monthly)} months, expected 12"
rows=[]
for month,value in monthly.items():
    key=month.strftime('%Y-%m-%d')
    py=float(src_month.loc[key])
    ora=float(oracle_month.loc[key])
    pb=float(value)
    diff=max(abs(pb-py),abs(pb-ora))
    rows.append({"month_start":key,"pbix_embedded_net":pb,"python_net":py,
                 "oracle_net":ora,"max_variance":round(diff,2),
                 "status":"PASS" if diff<=0.01 else "FAIL"})

result=pd.DataFrame(rows)
result.to_csv(OUT/'powerbi_embedded_monthly_reconciliation.csv',index=False)
print(result.to_string(index=False))
if len(result)!=12 or not result.status.eq('PASS').all():
    raise AssertionError("Power BI PBIX embedded model does not reconcile for every month")
(OUT/'powerbi_embedded_validation.json').write_text(json.dumps({
    "status":"PASS",
    "source":"Actual native .pbix VertiPaq imported DataModel, extracted via PBIXRay",
    "method":"Read the compressed Power BI model without opening Desktop",
    "transactions":len(exp),"budgets":len(budget),
    "gross_expenses":gross,"refunds":refunds,"net_expenses":net,
    "monthly_rows":12,"monthly_reconciliation_passed":12,
    "live_dax_executed":False,
    "note":"This verifies the PBIX's independently imported rows; it does not execute DAX measures."
},indent=2)+"\n")
print("ACTUAL PBIX EMBEDDED DATA MODEL: 12/12 MONTHS RECONCILED TO INR 0.01")
