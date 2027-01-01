---
title: "Book 04 — Access & Privilege"
subtitle: "Conditional Access, privileged roles, applications and access governance: why every access decision is a policy decision, and how to run it"
description: "Book 04 of the Federal Modernization Workbook: why access is a policy decision and why standing privilege fails, the Conditional Access model, privileged roles and tiers, applications and workload identities, who decides access, the Conditional Access policy library, PIM self-request with approval, access governance, and access as code with the evidence it produces."
doc-type: section-landing
audience: [Executive, Technical, Customer]
family: b04-access
book: B04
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

# Book 04 — Access & Privilege: Every Access Decision Is a Policy Decision {.unnumbered}

::: {.callout-important appearance="default"}
## Status — baseline book
This book is part of Release 2.0, the workbook's baseline edition: it is complete, checked against every other book and approved by the workbook's editor, and later changes are tracked against Release 2.0. [Appendix D](appendix-d-phishing-resistant-authentication-runbooks.md), the phishing-resistant authentication runbooks, was added after Release 2.0 and is a draft until the next baseline edition. Baseline is not a claim of independent peer review ([Status labels](../../about/sources-and-verification.md#status-labels)). This book consolidates the workbook's access-plane pages (the Conditional Access policy library, PIM self-request with approval, the Conditional Access principles and their short companion pages) into one ordered book, and draws on the Federal Compliance books and the Help Desk guide for privileged access, application governance and access as code, which stay in place and are linked. Every external claim was checked against a primary source and carries a footnote with its access date. The consolidated pages are kept in the repository's [`archive/b04-access/`](https://github.com/WhalerMike/modernization-workbook/tree/main/archive/b04-access) folder, and their old addresses forward to the chapters that replaced them.
:::

::: {.callout-tip}
## Download and present
**[b04-access-bundle.docx](../../../downloads/b04-access-bundle.docx)**: the whole book as one Word document, regenerated on every site deploy.

**15-minute presentation (about 9 minutes narrated)**: the Why / What / Who / How deck and its narrated, self-running edition are on the [Presentations](../../presentations/index.md#book-04) page.

**Technical deep dive (about 50 minutes live, 21 narrated)**: the Conditional Access library, PIM and access governance, in modules on the [Presentations](../../presentations/index.md#technical-b04) page.

**Executive briefing (about 30 minutes live, 14 narrated)**: for the CISO, CIO and identity governance officer: access as policy, the Conditional Access baseline, phishing-resistant MFA, privileged tiers and just-in-time access, applications as identities and access governance, with each decision's owner and timing, on the [Presentations](../../presentations/index.md#executive-b04) page.

**Draft**: the Microsoft automation reference, [Module 1: Graph and Azure Foundations](../../training/ms-automation-foundations.md) and [Module 2: Microsoft Entra ID through Microsoft Graph](../../training/ms-automation-entra.md), covers the endpoints, sign-in, permissions and request patterns for evidencing this book's Conditional Access, PIM and application rules through Microsoft Graph, with tested read-only checks in Python and PowerShell.

**Draft**: [Privileged Access: An Implementation Guide](../guides/privileged-access-implementation.md) runs this book's privileged model as eight gates, emergency access first, with federal requirements, ISSO evidence, government-cloud availability and a read-only check for each.
:::

Zero Trust moves every access decision to a policy engine and makes it on every request. In Microsoft Entra ID that engine is Conditional Access: it reads who is signing in, from what device, to what, with what risk, and decides block, grant, or grant with conditions. Access that used to follow from group membership and network location now follows from policy, so the policy library becomes the agency's access control in practice. The same is true of privilege. A standing administrator is an open door; an eligible one, activated just in time with approval and a fresh strong sign-in, is a decision made and recorded each time. This book is the policy, the privilege model and the governance that keep both honest.

## Why, what, who, how

| | Question | Chapters |
|---|---|---|
| **Why** | Why is every access decision a policy decision, and why does standing privilege fail? | [01](01-access-is-a-policy-decision.md), [02](02-why-standing-privilege-fails.md) |
| **What** | What the policy engine evaluates, how privilege is structured, and how applications and workloads get access | [03](03-the-conditional-access-model.md), [04](04-privileged-roles-and-tiers.md), [05](05-applications-and-workload-identities.md) |
| **Who** | Who decides access and who does the work | [06](06-who-decides-access.md) |
| **How** | The policy library, PIM with approval, access governance, and access as code with its evidence | [07](07-the-conditional-access-policy-library.md), [08](08-pim-self-request-with-approval.md), [09](09-access-governance.md), [10](10-access-as-code-and-evidence.md) |

Appendices: [A — Conditional Access policy templates](appendix-a-conditional-access-templates.md) · [B — PIM role settings reference](appendix-b-pim-role-settings.md) · [C — Partner access profile (Microsoft Entra)](appendix-c-partner-access-profile-entra.md) · [D — Phishing-resistant authentication runbooks](appendix-d-phishing-resistant-authentication-runbooks.md)

## Reading paths

- **Executives (20 minutes):** Chapters 01, 02 and 06, or the 15-minute presentation.
- **Architects:** Chapters 01–06, then 10.
- **Identity engineers:** Chapters 03–05, then 07–09 with the four appendices at hand.

## Where this book sits in the workbook

This is Book 04 of the [Federal Modernization Workbook](../index.md). It builds on [Book 02 — Identity & Directory](../b02-identity/index.md) and [Book 03 — HR-Driven Identity](../b03-hr-identity/index.md), whose attributes drive the policy targeting here, and it is the authoritative home of the Conditional Access library and the PIM settings that Book 02 introduces. For depth it links to the Federal Compliance books on [privileged access management](https://github.com/WhalerMike/modernization-workbook/blob/main/docs/compliance/Vol_III_Book_01_Privileged_Access_Management.md), [native cloud IAM](https://github.com/WhalerMike/modernization-workbook/blob/main/docs/compliance/Vol_VII_Book_08_Native_IAM_RBAC_Access_Governance.md), [identity and access as code](https://github.com/WhalerMike/modernization-workbook/blob/main/docs/compliance/Vol_VI_Book_02_Identity_Access_as_Code.md), [identity and access governance](https://github.com/WhalerMike/modernization-workbook/blob/main/docs/compliance/Vol_IX_Book_06_Identity_Access_Governance.md) and [app registration governance](https://github.com/WhalerMike/modernization-workbook/blob/main/docs/compliance/Vol_IX_Book_03_App_Registration_Governance.md), to the Help Desk guide on [enterprise application access](https://github.com/WhalerMike/modernization-workbook/blob/main/docs/operational-guides/helpdesk-entra-operations/enterprise-application-access-governance.md), and to the [Privileged Access project](https://github.com/WhalerMike/modernization-workbook/blob/main/docs/projects/privileged-access-charter.md).

{{< include ../b00-orientation/_implementation-conventions.md >}}

## Chapters

::: {#chapters}
:::

<!-- revisions:start: generated by scripts/generate_revisions.py from data/editions.yml; edit those, not this section -->

## Version and revision history {#version-history}

**Version 2.5**, in [edition 2026.12.4](../../about/archive.md#edition-2026-12-4) (December 10, 2026). Every edition is kept on the [Archive](../../about/archive.md) page; every change between editions is in the [commit history](https://github.com/WhalerMike/modernization-workbook/commits/main/docs/books/b04-access).

| Version | Edition | Date | Changes |
|---|---|---|---|
| 2.5 | [2026.12.4](../../about/archive.md#edition-2026-12-4) | 2026-12-10 | Record edition 2026.12.3: ZTA and Book 11 decks re-recorded, zta-results -Detail ([#1004](https://github.com/WhalerMike/modernization-workbook/pull/1004)) |
| 2.4 | [2026.12.3](../../about/archive.md#edition-2026-12-3) | 2026-12-10 | Record edition 2026.12.2: the 8 re-recorded decks ([#988](https://github.com/WhalerMike/modernization-workbook/pull/988)) |
| 2.3 | [2026.12.2](../../about/archive.md#edition-2026-12-2) | 2026-12-06 | Record edition 2026.12.1: every deck with a video, and the narration audio on a companion Release ([#986](https://github.com/WhalerMike/modernization-workbook/pull/986)) |
| 2.2 | [2026.12.1](../../about/archive.md#edition-2026-12-1) | 2026-12-06 | Record edition 2026.12: 42 re-recorded decks, every published deck and the Word editions ([#983](https://github.com/WhalerMike/modernization-workbook/pull/983)) |
| 2.1 | [2026.12](../../about/archive.md#edition-2026-12) | 2026-12-05 | Record Release 2.0 (edition 2026.11.5, the baseline) ([#494](https://github.com/WhalerMike/modernization-workbook/pull/494)); Held items after the baseline: Books 03, 04, 05, 08 and 10 ([#495](https://github.com/WhalerMike/modernization-workbook/pull/495)); Learn gaps, Books 04, 13 and 15: citations, small additions and a tenant strategy ([#539](https://github.com/WhalerMike/modernization-workbook/pull/539)); Zero Trust closure, Phase 1: conventions (Book 00 Appendix D), Book 11 closure method, coverage tracker ([#555](https://github.com/WhalerMike/modernization-workbook/pull/555)); ZTA closure: Book 04 Access & Privilege (B04-01 to B04-08; CM-01 to CM-04) ([#560](https://github.com/WhalerMike/modernization-workbook/pull/560)); ZTA closure, Phase 4: Books 04, 05 and 06 procedure sections ([#575](https://github.com/WhalerMike/modernization-workbook/pull/575)); Decisions of November 11, 2026: record and apply ([#584](https://github.com/WhalerMike/modernization-workbook/pull/584)); Deck pass 2: books ([#588](https://github.com/WhalerMike/modernization-workbook/pull/588)); and 18 more ([all changes](https://github.com/WhalerMike/modernization-workbook/compare/edition-2026.11.5...edition-2026.12)) |
| 2.0 | [2026.11.5](../../about/archive.md#edition-2026-11-5) | 2026-11-08 | Release 2.0, the baseline: checked against every other book; Draft becomes Baseline; Edition 2026.11.4: record the edition and point deck links at it ([#362](https://github.com/WhalerMike/modernization-workbook/pull/362)); Book 04: fix confirmed crosswalk errors (roles count, pointers, CA090 exemption, forced report-only, schedule rows) ([#374](https://github.com/WhalerMike/modernization-workbook/pull/374)); Add External Partner Person chapter, Entra profile and record (Book 03 ch15, Book 04 App C, Book 03 App D) ([#417](https://github.com/WhalerMike/modernization-workbook/pull/417)); External Partner Person: light edits to existing pages, held findings, links (E0 to E9) ([#419](https://github.com/WhalerMike/modernization-workbook/pull/419)); Book 04: align nine inconsistencies (tiers, reviewers, strengths list, licence name, dates) ([#423](https://github.com/WhalerMike/modernization-workbook/pull/423)); Book 04: decisions pass (Nov 7) ([#454](https://github.com/WhalerMike/modernization-workbook/pull/454)); Decks: match Books 04, 16 and 18 pages after the Nov 7 decisions passes ([#460](https://github.com/WhalerMike/modernization-workbook/pull/460)); and 8 more ([all changes](https://github.com/WhalerMike/modernization-workbook/compare/edition-2026.11.4...edition-2026.11.5)) |
| 1.5 | [2026.11.4](../../about/archive.md#edition-2026-11-4) | 2026-11-05 | Sweep stale wording, and link sources on every deck ([#361](https://github.com/WhalerMike/modernization-workbook/pull/361)) |
| 1.4 | [2026.11.3](../../about/archive.md#edition-2026-11-3) | 2026-11-05 | Book decks: narration names the book or the original source, and 68 videos re-exported ([#344](https://github.com/WhalerMike/modernization-workbook/pull/344)) |
| 1.3 | [2026.11.2](../../about/archive.md#edition-2026-11-2) | 2026-11-02 | Section 508: accessibility gates in Books 18 and 16, notes in Books 04 and 15 ([#314](https://github.com/WhalerMike/modernization-workbook/pull/314)); Privacy for workforce identity: Book 03 Chapter 14, and privacy sections in six books ([#317](https://github.com/WhalerMike/modernization-workbook/pull/317)); Privileged Access implementation guide: eight gates, emergency access first ([#325](https://github.com/WhalerMike/modernization-workbook/pull/325)) |
| 1.2 | [2026.11.1](../../about/archive.md#edition-2026-11-1) | 2026-11-01 | Edition 2026.11: record the edition, and publish the four gate-level decks and videos ([#282](https://github.com/WhalerMike/modernization-workbook/pull/282)) |
| 1.1 | [2026.11](../../about/archive.md#edition-2026-11) | 2026-11-01 | Move the decks and narration audio out of git, onto edition 2026.10 ([#260](https://github.com/WhalerMike/modernization-workbook/pull/260)); Cite CISA's Hybrid Identity Solutions Guidance and its sources ([#265](https://github.com/WhalerMike/modernization-workbook/pull/265)); Retire Research: move each page to a home by type (guides, training, reference, evaluations, explainers) ([#269](https://github.com/WhalerMike/modernization-workbook/pull/269)); Content rules: one home per type, and the federal layers every guide carries ([#271](https://github.com/WhalerMike/modernization-workbook/pull/271)) |
| 1.0 | [2026.10](../../about/archive.md#edition-2026-10) | 2026-10-31 | First edition (30 merged changes since the book began) |

: Versions of this book, newest first {.striped .hover}

<!-- revisions:end -->
