# Final submission verification — 13 December 2026 (IST)

**Project:** Personal Expense Tracker and Budget Dashboard (ABES B.Tech CSE, Project 09).  
**Repository:** https://github.com/HashiTarar/Finance-Tracker-Project

## Verified final code and native Power BI

| Acceptance check | Result | Evidence |
| --- | --- | --- |
| 1,002 raw, 1,000 accepted, 1 duplicate, 1 invalid, 77 category corrections | PASS | data and tests |
| Python pipeline, 12 pytest checks, dashboard smoke tests | PASS | https://github.com/HashiTarar/Finance-Tracker-Project/actions/runs/49023918527 |
| Native Power BI PBIP/TMDL/PBIR authoring model | PASS | https://github.com/HashiTarar/Finance-Tracker-Project/actions/runs/49022901421 |
| **Fresh native Power BI Desktop PBIX** (not just a stub) | PASS | https://github.com/HashiTarar/Finance-Tracker-Project/actions/runs/49022901470 |
| Real saved PBIX: 1,000 expenses, 132 budgets and 12/12 monthly net totals | PASS | https://github.com/HashiTarar/Finance-Tracker-Project/actions/runs/49023914063 |
| Actual running Power BI DAX engine: 12/12 monthly Python/Oracle/Power BI reconciliation | PASS | https://github.com/HashiTarar/Finance-Tracker-Project/actions/runs/49023916058 |
| Actual DAX Previous Month Spending and MoM Growth, including blank January prior | PASS | https://github.com/HashiTarar/Finance-Tracker-Project/actions/runs/49023916058 |
| Oracle Free: twelve budget-check procedure calls, 12/12 monthly Python matching | PASS | https://github.com/HashiTarar/Finance-Tracker-Project/actions/runs/49023068776 |
| Browser dashboard actual Playwright filters and page interactions | PASS | https://github.com/HashiTarar/Finance-Tracker-Project/actions/runs/49021639081 |
| Narrated 5m39s presentation with real Power BI Desktop screenshot evidence and transcript | PASS | https://github.com/HashiTarar/Finance-Tracker-Project/actions/runs/49022639411 |
| Complete submission ZIP with source, native PBIX/PBIP, evidence and narrated presentation | PASS | https://github.com/HashiTarar/Finance-Tracker-Project/actions/runs/49023918527/artifacts/16637283462 |

## Core financial invariants

- **Gross expenses:** INR 437,139.49.
- **Refunds:** INR 25,891.15.
- **Net expenses:** INR 411,248.34.
- **Annual budget:** INR 300,000.00.
- **Budget overspend:** INR 111,248.34.
- **Monthly comparison:** All 12 months PASS, maximum reported variance INR 0.00.
- **Cleaning adjustments:** February -INR 451.82 (quarantined duplicate); June +INR 50.00 (quarantined invalid negative amount).

## Specific January DAX regression closed

The historical model treated a missing previous month as zero, which was misleading. The corrected TMDL measure explicitly checks whether the preceding month exists and returns BLANK otherwise. Actual Power BI Desktop ADOMD.NET checks of the newly saved PBIX proved that January was blank, and all subsequent month and growth measures matched the independently exported figures.

## Status limitations

Everything listed above is backed by completed GitHub Actions execution or inspected repository data. No automatic test can guarantee the absence of all possible bugs. The user must add their **actual student roll number** to the report and may need to demonstrate the applications on their own Windows computer if required by the instructor. The 5m39 narrated project presentation is not a continuous live software walkthrough; the authentic native Power BI Desktop screen recording is provided separately. All finance records are synthetic; no live banking feed is claimed.

**Submission status:** The technical implementation and specified data-integrity acceptance checks are independently validated, with only student-specific administrative and local demonstration details outstanding.
