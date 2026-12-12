# Verified Oracle Free Integration

**Status: PASS**  
**GitHub Actions run:** https://github.com/HashiTarar/Finance-Tracker-Project/actions/runs/49001119732  
**Date:** 12 December 2026  
**Environment:** Ephemeral Oracle Database Free container, separate student project schema.

The workflow successfully executed `sql/schema.sql`, `sql/views.sql`, `sql/budget_check.sql`, and `src/03_load_sql.py`. The original GitHub Actions artifact is named `oracle-integration-results`.

## Checks observed

| Verification | Result |
|---|---|
| Accepted expense rows in Oracle | 1,000 |
| Monthly budget allocation rows in Oracle | 132 |
| Oracle net annual spending | INR 411,248.34 |
| Independent Python net annual spending | INR 411,248.34 |
| Net variance | INR 0.00 |
| January expense row count | 70 |
| Oracle PL/SQL budget_check(1,2026) | Executed successfully |
| January budget breach detection | Observed Over Budget statuses |

### January PL/SQL output highlights

- Groceries: Over Budget, net INR 3,522.22 vs allocation INR 2,500.
- Shopping: Over Budget, net INR 2,665.15 vs INR 2,500.
- Education: Approaching Limit, net INR 2,074.53 vs INR 2,500.
- Food: Approaching Limit, net INR 2,476.82 vs INR 2,500.
- Uncategorised: Over Budget, net INR 2,682.99 vs zero allocation.
- Rent: Within Budget, net INR 1,091.67 vs INR 2,500.

Detailed status output, monthly SQL export and reconciliation report are preserved in the GitHub Actions artifact.

**Important:** Oracle is now tested, but an actual Power BI `.pbix` and Power BI-exported totals have not been generated. Cross-platform (Python / Oracle / Power BI) reconciliation remains `NOT RUN` until those exports exist. Never confuse a successful Oracle test with a completed Power BI report.
