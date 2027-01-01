---
title: "Book 15 — Compliance Automation & Day-2 Operations"
subtitle: "Why modernization succeeds or fails at the help desk: intake and triage, help-desk authority in Entra ID, the service catalogs, SaaS integration governance, the CMDB, control compliance automation across clouds, who runs day two, attestation, the operator runbook, and provider notices"
description: "Book 15 of the Federal Modernization Workbook: why a modernized estate is judged on day two, intake, triage and routing, help-desk authority and identity verification, the ITSM and Teams telephony catalogs, SaaS integration governance, the CMDB and asset identity, control compliance automation for Microsoft 365, Azure, AWS and VMware, who runs day two, attestation and the compliance application, the day-two runbook and validation harnesses, and the operating model for provider notices."
doc-type: section-landing
audience: [Executive, Technical, Customer]
family: b15-day2-operations
book: B15
listing:
  - id: chapters
    contents:
      - "[0-9][0-9]-*.md"
      - "appendix-*.md"
    type: table
    fields: [title, description]
    sort: "series-order asc"
    sort-ui: false
    filter-ui: false
lifecycle: active
tiers_adopted: []
lifecycle_review: 2027-04-01
---

# Book 15 — Compliance Automation & Day-2 Operations: Where Modernization Becomes Routine {.unnumbered}

::: {.callout-important appearance="default"}
## Status — baseline book
This book is part of Release 2.0, the workbook's baseline edition: it is complete, checked against every other book and approved by the workbook's editor, and later changes are tracked against Release 2.0. [Chapter 14](14-provider-notices.md), on provider notices, was added after Release 2.0 and is a draft until the next baseline edition, as is [Appendix B](appendix-b-recovery-and-escalation-runbooks.md), the recovery and escalation runbooks. Baseline is not a claim of independent peer review ([Status labels](../../about/sources-and-verification.md#status-labels)). This book replaces the workbook's help-desk Entra operations guide, the day-two operator runbook, the ServiceNow compliance-kit roadmap, and the Federal Compliance series' implementation, automation and day-two operations volumes that cover the help desk, ITSM and telephony catalogs, SaaS integration, the CMDB, control compliance automation, attestation, the evidence pipeline and validation harnesses. Every external claim was first checked against a primary source between October 21 and November 2, 2026, and each note carries its own date; later additions and checks are dated in the notes. The replaced pages are kept in the repository's [`archive/b15-day2-operations/`](https://github.com/WhalerMike/modernization-workbook/tree/main/archive/b15-day2-operations) folder, and their old addresses forward to the chapters that replaced them.
:::

::: {.callout-tip appearance="default"}
## Download — Help Desk / Cloud Services Entra ID Operations Kit v1.6.2
The kit applies this book's help-desk model: five Word documents (the intake and routing flow, the administrative responsibilities guide, the application access governance model, the governance structure brief, and the implementation path and run guide that shows how to run the scripts), the routing matrix as a PowerShell module, the scripts with plain-text copies for mail systems that block `.ps1` files, and Pester tests that need no tenant. Its read-only app inventory also flags apps consented to act as every user, the Entra ID counterpart of the Start Kit's unconstrained-delegation check. Download [`helpdesk-entra-operations-kit.zip`](https://github.com/WhalerMike/modernization-workbook/releases/download/helpdesk-entra-kit-v1.6.2/helpdesk-entra-operations-kit.zip) (SHA-256 `5d00dce2008ba01d73cbe15c782153d7d0c8c786ce6c81ccd474220035181676`); the [release page](https://github.com/WhalerMike/modernization-workbook/releases/tag/helpdesk-entra-kit-v1.6.2) lists every change. The scripts are not tenant-tested, so run every change script with `-WhatIf` first.
:::

::: {.callout-tip}
## Download and present
**[b15-day2-operations-bundle.docx](../../../downloads/b15-day2-operations-bundle.docx)**: the whole book as one Word document, regenerated on every site deploy.

**15-minute presentation (about 12 minutes narrated)**: the Why / What / Who / How deck is on the [Presentations](../../presentations/index.md#book-15) page.

**Technical deep dive (about 50 minutes live, 20 narrated)**: intake and triage, help desk authority in Entra ID, catalogs and the CMDB, and control automation, in modules on the [Presentations](../../presentations/index.md#technical-b15) page.

**Executive briefing (about 30 minutes live, 14 narrated)**: for the CIO, service owner, help desk and operations leads and the CISO: the help desk as the risk point, one front door, executors who never decide, reconciled inventory, measuring day-two health and buying native compliance apps first, with each decision's owner and timing, on the [Presentations](../../presentations/index.md#executive-b15) page.

**In-house automation executive briefing (about 9 minutes narrated)**: for Chapter 13, building day-two automation in-house when there's no funding for new products, with a pilot to approve, on the [Presentations](../../presentations/index.md#executive-b15-inhouse) page.

**Draft**: the Microsoft automation reference, [Module 1: Graph and Azure Foundations](../../training/ms-automation-foundations.md) and [Module 2: Microsoft Entra ID through Microsoft Graph](../../training/ms-automation-entra.md), covers the endpoints, sign-in, permissions and request patterns behind this book's control automation, with tested read-only checks in Python and PowerShell.
:::

A modernized estate is judged on day two. The test is whether the help desk can reset, unlock, provision and recover safely under the new model, without becoming the easiest way in: help desks are a favored target for social engineering, and NIST's recovery guidance and CISA's advisories say so plainly. It is also whether every request reaches one front door, is routed by its authority class, is approved by the right person and leaves evidence behind; whether the CMDB knows what exists; and whether control evidence is produced continuously by automation in each cloud rather than assembled before an audit. Book 15 is about that work. It sets out the help desk's least-privileged roles in Entra ID and the identity checks that come before any sensitive action, the service catalogs, the governance of SaaS integrations, the CMDB as a reconciled projection of authoritative sources, and control compliance automation for Microsoft 365, Azure, AWS and VMware. It is candid about what each platform already provides, including the ITSM platform's own compliance and continuous-monitoring applications, and builds only what they lack, and, where there is no money to buy them, how the agency's own staff can build the essentials safely. Operations is where modernization either becomes routine or quietly reverts.

## Why, what, who, how

| | Question | Chapters |
|---|---|---|
| **Why** | Why does modernization succeed or fail at the help desk, and why is day two where compliance lives or dies? | [01](01-the-help-desk-decides.md), [02](02-day-two-is-where-compliance-lives.md) |
| **What** | Intake and triage, help-desk authority in Entra ID, the service catalogs, SaaS integration governance, the CMDB, and control compliance automation across clouds | [03](03-intake-triage-and-routing.md), [04](04-help-desk-authority-in-entra.md), [05](05-the-service-catalogs.md), [06](06-saas-integration-governance.md), [07](07-the-cmdb-and-asset-identity.md), [08](08-control-automation-m365-and-azure.md), [09](09-control-automation-aws-and-vmware.md) |
| **Who** | Who executes, who approves, and who owns each catalog, runbook and record | [10](10-who-runs-day-two.md) |
| **How** | Attest and evidence controls through the compliance application, run the day-two runbook with harnesses that test the automation itself, build the automation in-house when there is no funding for new products, and own every provider's notices through to closure | [11](11-attestation-and-the-compliance-app.md), [12](12-the-day-two-runbook.md), [13](13-building-day-two-automation-in-house.md), [14](14-provider-notices.md) |

Appendices: [A — Help desk task reference](appendix-a-help-desk-task-reference.md) · [B — Recovery and escalation runbooks](appendix-b-recovery-and-escalation-runbooks.md)

## Reading paths

- **Executives (20 minutes):** Chapters 01, 02 and 10, or the 15-minute presentation.
- **Service desk managers and staff:** Chapters 03 and 04, with Appendices A and B.
- **ITSM and ServiceNow platform teams:** Chapters 05, 07, 11 and 13.
- **Cloud and platform engineers:** Chapters 06, 08, 09 and 14.
- **Operations leads and ISSOs:** Chapters 10, 11, 12 and 14.

## Where this book sits in the workbook

This is Book 15 of the [Federal Modernization Workbook](../index.md). Privileged access and the help desk's role tiers are in [Book 04](../b04-access/index.md); routine remediation as a ticket to a machine, and the governance roles, in [Book 13](../b13-governance/index.md); the evidence contract and security operations in [Book 12](../b12-security-operations/index.md); and the authorization package and continuous monitoring in [Book 14](../b14-compliance/index.md). Training for the help desk and the wider workforce is [Book 16](../b16-people/index.md).

{{< include ../b00-orientation/_implementation-conventions.md >}}

## Chapters

::: {#chapters}
:::

<!-- revisions:start: generated by scripts/generate_revisions.py from data/editions.yml; edit those, not this section -->

## Version and revision history {#version-history}

**Version 2.5**, in [edition 2026.12.4](../../about/archive.md#edition-2026-12-4) (December 10, 2026). Every edition is kept on the [Archive](../../about/archive.md) page; every change between editions is in the [commit history](https://github.com/WhalerMike/modernization-workbook/commits/main/docs/books/b15-day2-operations).

| Version | Edition | Date | Changes |
|---|---|---|---|
| 2.5 | [2026.12.4](../../about/archive.md#edition-2026-12-4) | 2026-12-10 | Record edition 2026.12.3: ZTA and Book 11 decks re-recorded, zta-results -Detail ([#1004](https://github.com/WhalerMike/modernization-workbook/pull/1004)) |
| 2.4 | [2026.12.3](../../about/archive.md#edition-2026-12-3) | 2026-12-10 | Record edition 2026.12.2: the 8 re-recorded decks ([#988](https://github.com/WhalerMike/modernization-workbook/pull/988)); Connect Sync: diagnose an object that isn't syncing ([#999](https://github.com/WhalerMike/modernization-workbook/pull/999)) |
| 2.3 | [2026.12.2](../../about/archive.md#edition-2026-12-2) | 2026-12-06 | Record edition 2026.12.1: every deck with a video, and the narration audio on a companion Release ([#986](https://github.com/WhalerMike/modernization-workbook/pull/986)) |
| 2.2 | [2026.12.1](../../about/archive.md#edition-2026-12-1) | 2026-12-06 | Record edition 2026.12: 42 re-recorded decks, every published deck and the Word editions ([#983](https://github.com/WhalerMike/modernization-workbook/pull/983)) |
| 2.1 | [2026.12](../../about/archive.md#edition-2026-12) | 2026-12-05 | Record Release 2.0 (edition 2026.11.5, the baseline) ([#494](https://github.com/WhalerMike/modernization-workbook/pull/494)); Held items, books-b: Books 12, 16, 18 and 19 after the baseline ([#497](https://github.com/WhalerMike/modernization-workbook/pull/497)); Source watch 2026-11-09: Books 10-19 (issue #499) ([#503](https://github.com/WhalerMike/modernization-workbook/pull/503)); Provider notices, phase 2b: Book 15, Chapter 14 (provider notices in day-two operations) ([#529](https://github.com/WhalerMike/modernization-workbook/pull/529)); Provider notices, phase 2c: the training path (nine modules) ([#535](https://github.com/WhalerMike/modernization-workbook/pull/535)); Learn gaps, Books 04, 13 and 15: citations, small additions and a tenant strategy ([#539](https://github.com/WhalerMike/modernization-workbook/pull/539)); Zero Trust closure, Phase 1: conventions (Book 00 Appendix D), Book 11 closure method, coverage tracker ([#555](https://github.com/WhalerMike/modernization-workbook/pull/555)); ZTA closure: Books 15, 09, 10 (B15-01, B15-02, B09-01, B10-01; CM-01, CM-10, CM-11 parts) ([#563](https://github.com/WhalerMike/modernization-workbook/pull/563)); and 21 more ([all changes](https://github.com/WhalerMike/modernization-workbook/compare/edition-2026.11.5...edition-2026.12)) |
| 2.0 | [2026.11.5](../../about/archive.md#edition-2026-11-5) | 2026-11-08 | Release 2.0, the baseline: checked against every other book; Draft becomes Baseline; Edition 2026.11.4: record the edition and point deck links at it ([#362](https://github.com/WhalerMike/modernization-workbook/pull/362)); Book 15: fix confirmed crosswalk errors (admin consent chain, Tier 1 notice, per-user MFA role, federated reset, CA exclusions, evidence record) ([#403](https://github.com/WhalerMike/modernization-workbook/pull/403)); External Partner Person: light edits to existing pages, held findings, links (E0 to E9) ([#419](https://github.com/WhalerMike/modernization-workbook/pull/419)); External Partner follow-up: ch10 stages and TAP lifetime, guest-invitation decider, control-support wording ([#420](https://github.com/WhalerMike/modernization-workbook/pull/420)); Book 15: settle 33 inconsistency findings (contract values, read-only rule, approvers, terms, pointers) ([#435](https://github.com/WhalerMike/modernization-workbook/pull/435)); Decisions fix pass for Books 13 to 19: Book 18 gates and roles, Db2 spelling, Book 15 approvers, Book 16 criteria, Book 17 roles, Book 13 drift mapping ([#456](https://github.com/WhalerMike/modernization-workbook/pull/456)); Claim language: supports, not satisfies (rule, check, first sweep) ([#474](https://github.com/WhalerMike/modernization-workbook/pull/474)); and 4 more ([all changes](https://github.com/WhalerMike/modernization-workbook/compare/edition-2026.11.4...edition-2026.11.5)) |
| 1.5 | [2026.11.4](../../about/archive.md#edition-2026-11-4) | 2026-11-05 | Approve ten pages on Mike's word, and drop two names from the briefs ([#360](https://github.com/WhalerMike/modernization-workbook/pull/360)); Sweep stale wording, and link sources on every deck ([#361](https://github.com/WhalerMike/modernization-workbook/pull/361)) |
| 1.4 | [2026.11.3](../../about/archive.md#edition-2026-11-3) | 2026-11-05 | Book decks: narration names the book or the original source, and 68 videos re-exported ([#344](https://github.com/WhalerMike/modernization-workbook/pull/344)) |
| 1.3 | [2026.11.2](../../about/archive.md#edition-2026-11-2) | 2026-11-02 | Section 508: accessibility gates in Books 18 and 16, notes in Books 04 and 15 ([#314](https://github.com/WhalerMike/modernization-workbook/pull/314)) |
| 1.2 | [2026.11.1](../../about/archive.md#edition-2026-11-1) | 2026-11-01 | Edition 2026.11: record the edition, and publish the four gate-level decks and videos ([#282](https://github.com/WhalerMike/modernization-workbook/pull/282)) |
| 1.1 | [2026.11](../../about/archive.md#edition-2026-11) | 2026-11-01 | Move the decks and narration audio out of git, onto edition 2026.10 ([#260](https://github.com/WhalerMike/modernization-workbook/pull/260)); Retire Research: move each page to a home by type (guides, training, reference, evaluations, explainers) ([#269](https://github.com/WhalerMike/modernization-workbook/pull/269)); Content rules: one home per type, and the federal layers every guide carries ([#271](https://github.com/WhalerMike/modernization-workbook/pull/271)) |
| 1.0 | [2026.10](../../about/archive.md#edition-2026-10) | 2026-10-31 | First edition (24 merged changes since the book began) |

: Versions of this book, newest first {.striped .hover}

<!-- revisions:end -->
