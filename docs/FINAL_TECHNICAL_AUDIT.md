# Final technical audit and reproducibility record

**Project:** Personal Expense Tracker and Budget Dashboard (ABES Engineering College, Project 09)  
**Audit context:** 13 December 2026 (India); all finance data is synthetic.  
**Repository:** https://github.com/HashiTarar/Finance-Tracker-Project

## Scope

Reviewed the checked-in source, transaction and budget CSVs, Python ETL, analytical KPIs, date boundaries, duplicated and invalid rows, Oracle SQL schema/views/loader and PL/SQL procedure, Power BI native PBIP/TMDL/PBIR project and embedded PBIX evidence, live DAX results, browser dashboard, CI, documentation, and submission packaging.

A checked-in success report is **historical evidence**, not a claim that every step was rerun by the latest commit. New native Desktop source changes must be exported as a fresh PBIX before the embedded report is considered synchronized.

## Verified baseline finance invariants

| Check | Expected and verified baseline |
| --- | --- |
| Source transactions | 1,002 |
| Exact duplicates quarantined | 1 |
| Invalid rows quarantined | 1 |
| Accepted transactions | 1,000 |
| Budget allocation rows | 132 |
| Months represented | 12 (January–December 2026) |
| Category inferences with row-level log | 77 |
| Gross expenses | INR 437,139.49 |
| Refunds | INR 25,891.15 |
| Net expenses | INR 411,248.34 |
| Annual budget | INR 300,000.00 |
| Annual overspend | INR 111,248.34 |
| Existing historical cross-platform comparisons | 12 of 12 PASS, INR 0.00 maximum difference |

Monthly raw-to-clean differences: **February 2026 = -INR 451.82** (removed exact duplicate); **June 2026 = +INR 50.00** (quarantined invalid negative expense). All other months have zero source-to-clean adjustment.

The reconciler uses `--python-only` for tests not executing Oracle or Power BI and writes a **different** audit file so the checked-in historical three-way evidence remains intact. `--strict` requires both independent exports and rejects duplicate, missing, unexpected, invalid or mismatched monthly values. Neither option pretends to execute the external applications.

## Repairs made during the detailed audit

1. Retained the exact duplicate row in `data/rejected/duplicate_records.csv` instead of removing it without row-level evidence.
2. Added `reports/category_corrections.csv`, linking every inferred category to its accepted transaction.
3. Strengthened reproducibility checks for date boundaries, refunds, source-to-clean adjustment amounts, category corrections and complete external monthly exports.
4. Corrected source-month normalization in the reconciler and added a regression test for the February and June adjustments.
5. Prevented Python-only CI from rewriting the saved live-DAX three-platform PASS report.
6. Repaired Power BI previous-month DAX for a sparse month dimension using an explicit `EDATE` lookup; made transaction-type measures respect existing filters using `KEEPFILTERS`.
7. Fixed misleading comparisons between payment-method-filtered spending and whole-category budgets in the HTML overview; budget monitoring deliberately ignores payment selection.
8. Made the HTML line, bar and budget-comparison charts handle negative net values.
9. Strengthened browser-dashboard smoke checks and actual Playwright slicer/transaction/budget assertions.
10. Included the native PBIP, PBIX and Windows launcher in the generated submission ZIP.
11. Prevented an existing checked-in PBIX from satisfying a new Windows Save As test after the UI save failed; a fresh export now has to create a new file.
12. Added Windows export concurrency and guarded PBIX publishing with a source-version check to avoid overwriting newer source with stale models.
13. Corrected outdated instructions, inaccurate drill-through claims, data dictionary decimal types and long-video submission claims.
14. Changed the Windows dashboard launcher to start the HTTP server before opening the browser.
15. Ignored local Node modules, temporary ZIPs and development caches in Git.

## Independently observed recorded integration evidence

| Integration | Specific recorded run and meaning |
| --- | --- |
| Oracle Free DDL, CSV load and PL/SQL budget breach | [Successful Oracle CI](https://github.com/HashiTarar/Finance-Tracker-Project/actions/runs/49021332809) |
| Microsoft native PBIR validator and TOM/TMDL model parser | [Successful authoring validation](https://github.com/HashiTarar/Finance-Tracker-Project/actions/runs/49021178522) |
| Python test and dashboard smoke after source-month/test fixes | [Successful Python validation](https://github.com/HashiTarar/Finance-Tracker-Project/actions/runs/49021466833) |
| Real browser dashboard preview | [Successful preview](https://github.com/HashiTarar/Finance-Tracker-Project/actions/runs/49021543532) |
| Genuine Power BI Desktop PBIX save, earlier report revision | [Successful native Windows export](https://github.com/HashiTarar/Finance-Tracker-Project/actions/runs/49011391925) |
| Actual PBIX imported model and month-by-month validation, earlier revision | [12-month PBIXRay check](https://github.com/HashiTarar/Finance-Tracker-Project/actions/runs/49017417214) |
| Live DAX against the real running Power BI engine, earlier revision | [12/12 live DAX monthly check](https://github.com/HashiTarar/Finance-Tracker-Project/actions/runs/49016833916) |
| Native Desktop page screenshots and short demonstration | [Successful screen-capture run](https://github.com/HashiTarar/Finance-Tracker-Project/actions/runs/49017231522) |

## Final refreshed-model verification, completed 12 December 2026 UTC

The corrected PBIP semantic model was validated with Microsoft's native authoring CLI and TOM parser, refreshed and saved as a **new genuine PBIX using Power BI Desktop**, and committed to GitHub. Crucially, this is not merely a successful export or reuse of the older saved binary. The final PBIX contains the corrected previous-month measure, for which missing January prior-month data returns BLANK instead of an invented zero.

- [Native source parser PASS](https://github.com/HashiTarar/Finance-Tracker-Project/actions/runs/49022901421).
- [Actual fresh Windows Power BI Desktop Save As and three-page screen capture PASS](https://github.com/HashiTarar/Finance-Tracker-Project/actions/runs/49022901470).
- [Actual saved PBIX imported VertiPaq rows versus Python/Oracle, 12/12 PASS](https://github.com/HashiTarar/Finance-Tracker-Project/actions/runs/49023914063).
- [Actual running Desktop live DAX, previous-month/MoM measures and independent Python/Oracle monthly totals: 12/12 PASS](https://github.com/HashiTarar/Finance-Tracker-Project/actions/runs/49023916058).
- [Expanded Oracle PL/SQL across all twelve months PASS](https://github.com/HashiTarar/Finance-Tracker-Project/actions/runs/49023068776).
- [Final submission ZIP with native PBIX and full narrated video PASS](https://github.com/HashiTarar/Finance-Tracker-Project/actions/runs/49023918527).

The original historical evidence above remains useful for project development history, but the runs in this section are the authoritative evidence for the final corrected model.

## Controls required before college submission

- [x] Power BI Desktop opened the current native PBIP, refreshed the semantic model, saved the latest PBIX and captured all three report pages in Windows CI (run 49022901470). A local student-machine demonstration remains optional.
- [x] Post-publication PBIX imported-data checks passed 12/12 (run 49023914063), and live DAX checks, including previous-month/MoM behavior, passed 12/12 (run 49023916058).
- [x] A **5-minute-39-second computer-narrated project presentation** and transcript are included in the standard submission ZIP. The presentation combines explanatory original slides with authentic Power BI Desktop screenshots; it is not an uninterrupted live software capture.
- [ ] If the instructor explicitly requires a real-time screen recording of Python and Oracle execution, record that additional walkthrough. The existing native Power BI Desktop capture is an authentic 18-second recording.
- [ ] Add student roll number and any college-specific identification/signature fields to the submission report.
- [ ] If demonstrating on the student's PC, confirm Python, Oracle Database/SQL Developer and Power BI Desktop are installed locally and that the Power BI public synthetic web-CSV source refresh succeeds. A Windows CI success cannot test the student's specific local installation.
- [ ] Review screenshots for presentation legibility (the CI Desktop captures use small report-page zoom).

## Limitations

No project can be certified to have *zero* possible defects from automated tests. The synthetic finance model and its recorded values are internally consistent, but tests are finite and do not simulate all future data or Windows UI states. The repository does not contain real personal banking data, and the standard workflows should not be described as live bank integration.
