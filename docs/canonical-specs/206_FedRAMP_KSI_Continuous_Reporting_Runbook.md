---
title: "FedRAMP KSI Evidence Platform — Continuous Reporting Runbook"
subtitle: "Canonical Spec · FMP_206"
date: 2026-12-01
---

::: {.callout-note}
## Canonical the Federal Modernization Program Specification

**FMP_206** — status: **Draft** — version: **1.1**

The agency's continuous reporting runs on the cadence in [Book 14, Chapter 11](../books/b14-compliance/11-the-authorization-package.md#continuous-monitoring). This page is the runbook's index: each step links to the page or script that defines it, so nothing here repeats them.
:::

## What the agency reports, and what it doesn't

FedRAMP's 2026 Key Security Indicators bind cloud providers, not agencies. A provider reports against them in its Ongoing Certification Report; the agency reviews that report and lines its own evidence up with the indicators, but doesn't report KSIs itself ([Book 14, Chapter 03](../books/b14-compliance/03-the-baseline-and-the-crosswalk.md#the-indicators-bind-providers); [Book 12, Chapter 12](../books/b12-security-operations/12-evidence-metrics-and-continuous-monitoring.md#fedramps-key-security-indicators)). The agency's own reporting is its RMF continuous monitoring under CA-7 and NIST SP 800-137, at the system level the system owner keeps and under the organization-level strategy ([Book 13, Chapter 09](../books/b13-governance/09-who-governs.md)).

## The runbook

| When | Step | How | Owner (Chapter 11's cadence) |
|---|---|---|---|
| Monthly | Regenerate the assessment results and the POA&M from current evidence | `oscal_export.py export`, then `validate` ([FMP_189](189_POAM_Template.md) has the commands and fields) | ISSO |
| Monthly | Review the POA&M: items past their dates, items with no end date, acceptances near expiry | The acceptance register's `expires` dates and the POA&M risks' `deadline` ([Chapter 11, the plan of action and milestones](../books/b14-compliance/11-the-authorization-package.md#the-plan-of-action-and-milestones)) | ISSO and ISSM |
| Monthly | Posture report to the authorizing official | The changes to plans, results and the POA&M since the last report ([Book 12, Chapter 12: the reporting rhythm](../books/b12-security-operations/12-evidence-metrics-and-continuous-monitoring.md#the-reporting-rhythm)) | ISSM |
| Quarterly | Evidence quality review: which categories are stale | Chapter 11's [evidence freshness](../books/b14-compliance/11-the-authorization-package.md#evidence-freshness) limits | ISSM |
| Quarterly | Review each provider's Ongoing Certification Report and attend its Quarterly Review | [Chapter 11: what FedRAMP's 2026 rules expect](../books/b14-compliance/11-the-authorization-package.md#what-fedramps-2026-rules-expect) | The designated senior official |
| Annually | Update the system-level continuous monitoring strategy | [Chapter 11: the cadence](../books/b14-compliance/11-the-authorization-package.md#the-cadence) | System owner |

## Where the evidence comes from

Each control's trace runs from the compliance spine (`data/federal-compliance-compliance-spine.yml`) to the kit step that produces its evidence; [Book 14, Appendix A](../books/b14-compliance/appendix-a-control-crosswalk.md#the-record-behind-a-closed-row) shows the rows whose proof is a workbook kit step. A KSI named beside a control follows [Book 13, Appendix A](../books/b13-governance/appendix-a-requirements-mapping.md), the workbook's one control-to-indicator table. The cadence, owners and freshness limits are the workbook's recommendations; the agency sets its own frequencies under CA-7.
