# Submission review — 12 December 2026

## Completed and independently verified
- [x] Generated 1,002 raw synthetic rows and 1,000 accepted expense rows.
- [x] Dataset cleaning, categorisation, month boundaries and refunds, including row-level duplicate, invalid, and category-correction audits.
- [x] Python analysis, metrics and plots.
- [x] GitHub Actions Python unit and dashboard smoke tests passed.
- [x] Oracle Database Free actual integration passed using an ephemeral CI schema.
- [x] Created and loaded Oracle dimensions and fact tables.
- [x] Executed budget_check procedure with observed overspending statuses.
- [x] Python–Oracle net reconciliation: INR 411,248.34 in each (variance INR 0.00).
- [x] Three-page functional standalone HTML dashboard.
- [x] **Native PBIP/PBIR Power BI project source:** 3 pages, 20 visuals, 6 TMDL tables, 13 measures, 6 relationships.
- [x] PBIR schema validation: 0 errors / 0 warnings; Microsoft TOM successfully parsed the TMDL model.
- [x] Power Query M imports link to the public synthetic finance CSVs in this repository.
- [x] Oracle integration evidence: reports/oracle_validation.md.
- [x] README, detailed report, data dictionary, viva and demo script.
- [x] Submission-ZIP creation with credential exclusions, available as a CI artifact.

## Windows verification and final presentation
- [x] Opened and refreshed PBIP in actual Power BI Desktop on a Windows runner and saved genuine `.pbix`.
- [x] `.pbix` ZIP structure verified: DataModel, Metadata, three report pages; binary published to GitHub.
- [x] **12/12 actual refreshed Power BI PBIX embedded data months match Python and Oracle to INR 0.00**, verified independently from actual imported VertiPaq records (latest run 49023914063).
- [x] Independent actual live Power BI Desktop DAX KPI and 12-month query executed via ADOMD.NET on the newly refreshed native PBIX (latest run 49023916058).
- [x] Python vs Oracle vs actual Power BI DAX: **12/12 months PASS, maximum variance INR 0.00** (fresh run 49023916058).
- [x] Previous-month and month-over-month DAX measures: **12/12 months PASS**, with January missing-prior-month handled as BLANK (run 49023916058).
- [x] Oracle monthly totals versus Python: **12/12 PASS**; PL/SQL budget procedure executed and checked for all twelve months (run 49023068776).
- [x] Genuine Power BI Desktop Financial Overview screenshot checked into `docs/screenshots/` (run 49011391925).
- [x] Actual **three-page native Power BI Desktop** direct screen recording (`docs/demo/PowerBI_Desktop_Three_Page_Demo.mp4`, original run 49017231522).
- [x] Include a **5-minute-39-second computer-narrated project presentation** with actual native Power BI Desktop screenshots and a transcript. The final submission ZIP includes the MP4 and transcript. It is an explanatory video, not a continuous live software recording.
- [ ] If the instructor explicitly requires a **live screen-captured walkthrough** of Python, Oracle and Power BI, record it separately; the checked-in native Power BI screen capture lasts 18 seconds.
- [ ] Enter student identification details on project report cover.

**Live DAX and three-way reconciliation are fully verified.** Remaining student-specific tasks (if any) are listed separately and should not be represented as automatic machine tests. The HTML dashboard remains a supplementary interactive preview. The separate **authentic Power BI `.pbix`** now exists and was produced by Power BI Desktop.
