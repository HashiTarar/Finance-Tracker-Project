# Data quality report

Raw records: 1002; accepted: 1000; duplicate quarantined: 1; invalid quarantined: 1.

- Exact duplicates are retained in `data/rejected/duplicate_records.csv`.
- Invalid rows are retained in `data/rejected/rejected_records.csv`.
- The row-level category inference audit is in `reports/category_corrections.csv`.\n- Every affected-row count is recorded in `reports/data_quality_log.csv`.
- All records are synthetic.
