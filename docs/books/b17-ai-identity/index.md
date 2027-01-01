---
title: "Book 17 — AI Identity Governance"
subtitle: "Why AI agents need identities and owners: what federal AI rules require and don't, the use-case inventory as an identity source, the kinds of AI identity, owners and lifecycle, credentials and least privilege, monitoring and shadow AI, who owns AI identity, the inventory scan, and evidence for authorization"
description: "Book 17 of the Federal Modernization Workbook: why AI systems and agents need governed identities and accountable owners, what M-25-21, M-25-22 and the 2026 executive orders require and what they don't (there is no AI-specific ATO), the federal AI use-case inventory read as an identity source, workload identities and Microsoft Entra Agent ID, sponsors and the AI identity lifecycle, credentials and access policy for AI, monitoring, drift and shadow AI, who owns AI identity governance, running the inventory scan for an agency or centrally, and evidence and authorization for AI systems."
doc-type: section-landing
audience: [Executive, Technical, Customer]
family: b17-ai-identity
book: B17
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

# Book 17 — AI Identity Governance: Every AI System Needs an Identity and an Owner {.unnumbered}

::: {.callout-important appearance="default"}
## Status — baseline book
This book is part of Release 2.0, the workbook's baseline edition: it is complete, checked against every other book and approved by the workbook's editor, and later changes are tracked against Release 2.0. Baseline is not a claim of independent peer review ([Status labels](../../about/sources-and-verification.md#status-labels)). This book replaces the workbook's AI identity governance operational guide (its overview, the governed path and the central deployment model) and the federal AI governance readiness brief. Every external claim was first checked against a primary source between October 21 and November 2, 2026 and carries a note; later additions and checks are dated in the notes. Federal AI policy and the identity platforms for AI agents are both moving quickly; the release stage and government-cloud availability of each feature are stated as of the date in its note. The replaced pages are kept in the repository's [`archive/b17-ai-identity/`](https://github.com/WhalerMike/modernization-workbook/tree/main/archive/b17-ai-identity) folder, and their old addresses forward to the chapters that replaced them.
:::

::: {.callout-tip}
## Download and present
**[b17-ai-identity-bundle.docx](../../../downloads/b17-ai-identity-bundle.docx)**: the whole book as one Word document, regenerated on every site deploy.

**15-minute presentation (about 13 minutes narrated)**: the Why / What / Who / How deck is on the [Presentations](../../presentations/index.md#book-17) page.

**Executive briefing (about 30 minutes live, 15 narrated)**: for the CIO, CISO, Chief AI Officer, authorizing officials: why AI agents need identities, what federal AI rules require, ownership and lifecycle, shadow AI and the decisions to make, on the [Presentations](../../presentations/index.md#executive-b17) page.

**Technical deep dive (about 50 minutes live, 21 narrated)**: AI agents as identities and the federal rules, the inventory and the kinds of AI identity, owners, credentials and least privilege, and monitoring, shadow AI, the scan and the evidence, in modules on the [Presentations](../../presentations/index.md#technical-b17) page.
:::

AI systems sign in. They hold tokens, call APIs, read records and, increasingly, act: an agent can open a ticket, change a setting or send a message on its own. To the directory each one is an identity, but most were deployed outside the identity program, with no owner of record, no organizational placement, no credential lifecycle and no leaver process. The federal AI use-case inventory lists these systems and reports whether each has an authorization and the required risk practices in place, but it has no fields for who owns the identity, what credential it uses or what it can reach. Book 17 treats AI governance as, in large part, identity governance applied to a new kind of principal. It sets out what federal AI rules require and what they don't: there is no AI-specific authorization to operate, and AI systems go through the agency's existing process. It then reads the inventory as an identity source, sorts AI access by whose token a system presents, and gives every AI identity an accountable human sponsor, credentials without stored secrets, least-privilege access, monitoring and drift findings, and a lifecycle that ends. It closes with the inventory scan, run by an agency or centrally, and the evidence an authorizing official needs for an AI system.

## Which track this book covers

The workbook moves an AD forest to Entra ID on [four tracks](../guides/attribute-driven-migration.md#four-tracks), and AI agents belong to the [non-person identity track](../guides/attribute-driven-migration.md#non-person-identity-track), alongside the service accounts and workload identities in [Book 02, Chapter 09](../b02-identity/09-building-the-entra-target.md#modernizing-service-accounts). An agent has no HR record. Its accountability is its sponsor and owner ([Chapter 05](05-owners-sponsors-and-lifecycle.md#three-accountable-relationships)). Its lifecycle hangs from the sponsor's HR-driven lifecycle and from its inventory record, and it ends by expiry or retirement ([Chapter 05](05-owners-sponsors-and-lifecycle.md#the-lifecycle-event-by-event)). Its credentials carry no stored secrets ([Chapter 06](06-credentials-and-least-privilege.md#no-stored-secrets)). As the workbook's recommended design, this supports AC-2, IA-4, IA-5 and IA-9 for AI identities ([Appendix A](appendix-a-requirements-mapping.md)).

## Why, what, who, how

| | Question | Chapters |
|---|---|---|
| **Why** | Why do AI agents need identities and owners, and what do federal AI rules require, and not require? | [01](01-ai-agents-need-identities.md), [02](02-what-federal-ai-rules-require.md) |
| **What** | The inventory as an identity source, the kinds of AI identity, owners and lifecycle, credentials and least privilege, and monitoring, drift and shadow AI | [03](03-the-inventory-as-an-identity-source.md), [04](04-kinds-of-ai-identity.md), [05](05-owners-sponsors-and-lifecycle.md), [06](06-credentials-and-least-privilege.md), [07](07-monitoring-drift-and-shadow-ai.md) |
| **Who** | Who owns AI identity governance, from the Chief AI Officer to the agent's sponsor | [08](08-who-owns-ai-identity.md) |
| **How** | Run the inventory scan, for one agency or centrally, and evidence AI systems for authorization | [09](09-running-the-inventory-scan.md), [10](10-evidence-and-authorization.md) |

Appendix: [A — Requirements mapping: AI rules to identity controls](appendix-a-requirements-mapping.md)

## Reading paths

- **Executives, Chief AI Officers and CIOs (20 minutes):** Chapters 01, 02 and 08, or the 15-minute presentation.
- **Identity and access teams:** Chapters 04, 05 and 06.
- **Security operations:** Chapter 07.
- **AI governance and inventory leads:** Chapters 03 and 09.
- **ISSOs, assessors and authorizing officials:** Chapters 02 and 10, with Appendix A.

## Where this book sits in the workbook

This is Book 17 of the [Federal Modernization Workbook](../index.md). [Book 18, Application Modernization](../b18-application-modernization/index.md), applies this book to AI built into modernized applications. Workload identities and the Entra target are in [Book 02, Chapter 09](../b02-identity/09-building-the-entra-target.md); the human joiner, mover and leaver lifecycle in [Book 03](../b03-hr-identity/index.md); Conditional Access, application consent and workload identities in [Book 04](../b04-access/index.md); the evidence contract and identity telemetry in [Book 12](../b12-security-operations/index.md); the drift model in [Book 13](../b13-governance/index.md); authorization and continuous monitoring in [Book 14](../b14-compliance/index.md); SaaS and OAuth integration governance in [Book 15, Chapter 06](../b15-day2-operations/06-saas-integration-governance.md); and the workforce training program in [Book 16](../b16-people/index.md). The M-25-21 practice of training the operators of high-impact AI, and how this book ties it to the operators' accounts, is in [Chapter 03](03-the-inventory-as-an-identity-source.md).

Phase 6 of the [Non-Person Identity Modernization plan](../../project-plans/non-person-identity.md#phase-6-ai-agents) schedules this book.

{{< include ../b00-orientation/_implementation-conventions.md >}}

## Chapters

::: {#chapters}
:::

<!-- revisions:start: generated by scripts/generate_revisions.py from data/editions.yml; edit those, not this section -->

## Version and revision history {#version-history}

**Version 2.5**, in [edition 2026.12.4](../../about/archive.md#edition-2026-12-4) (December 10, 2026). Every edition is kept on the [Archive](../../about/archive.md) page; every change between editions is in the [commit history](https://github.com/WhalerMike/modernization-workbook/commits/main/docs/books/b17-ai-identity).

| Version | Edition | Date | Changes |
|---|---|---|---|
| 2.5 | [2026.12.4](../../about/archive.md#edition-2026-12-4) | 2026-12-10 | Record edition 2026.12.3: ZTA and Book 11 decks re-recorded, zta-results -Detail ([#1004](https://github.com/WhalerMike/modernization-workbook/pull/1004)) |
| 2.4 | [2026.12.3](../../about/archive.md#edition-2026-12-3) | 2026-12-10 | Record edition 2026.12.2: the 8 re-recorded decks ([#988](https://github.com/WhalerMike/modernization-workbook/pull/988)) |
| 2.3 | [2026.12.2](../../about/archive.md#edition-2026-12-2) | 2026-12-06 | Record edition 2026.12.1: every deck with a video, and the narration audio on a companion Release ([#986](https://github.com/WhalerMike/modernization-workbook/pull/986)) |
| 2.2 | [2026.12.1](../../about/archive.md#edition-2026-12-1) | 2026-12-06 | Record edition 2026.12: 42 re-recorded decks, every published deck and the Word editions ([#983](https://github.com/WhalerMike/modernization-workbook/pull/983)) |
| 2.1 | [2026.12](../../about/archive.md#edition-2026-12) | 2026-12-05 | Record Release 2.0 (edition 2026.11.5, the baseline) ([#494](https://github.com/WhalerMike/modernization-workbook/pull/494)); Source watch 2026-11-09: Books 10-19 (issue #499) ([#503](https://github.com/WhalerMike/modernization-workbook/pull/503)); Source watch 2026-11-02: Books 12-19 and the rest ([#509](https://github.com/WhalerMike/modernization-workbook/pull/509)); WIP: Learn gaps b16-19-rest (citations, small additions, app proxy and secure hybrid access) ([#542](https://github.com/WhalerMike/modernization-workbook/pull/542)); Zero Trust closure, Phase 1: conventions (Book 00 Appendix D), Book 11 closure method, coverage tracker ([#555](https://github.com/WhalerMike/modernization-workbook/pull/555)); ZTA closure: Books 02, 07, 08, 17 (B02-01, B02-02, B07-01, B08-01, B17-01, CM-03/05/07 parts) ([#561](https://github.com/WhalerMike/modernization-workbook/pull/561)); ZTA closure, Phase 4: Books 15 to 19 (conventions on procedure sections; nav, Book 20 and Book 04 links) ([#576](https://github.com/WhalerMike/modernization-workbook/pull/576)); Decisions of November 11, 2026: record and apply ([#584](https://github.com/WhalerMike/modernization-workbook/pull/584)); and 15 more ([all changes](https://github.com/WhalerMike/modernization-workbook/compare/edition-2026.11.5...edition-2026.12)) |
| 2.0 | [2026.11.5](../../about/archive.md#edition-2026-11-5) | 2026-11-08 | Release 2.0, the baseline: checked against every other book; Draft becomes Baseline; Edition 2026.11.4: record the edition and point deck links at it ([#362](https://github.com/WhalerMike/modernization-workbook/pull/362)); Book 17: fix confirmed crosswalk errors ([#383](https://github.com/WhalerMike/modernization-workbook/pull/383)); Apply the open-choice decisions: text, plans, training, reference, register ([#416](https://github.com/WhalerMike/modernization-workbook/pull/416)); Figures, kit and config: Entra Domain Services diagram, CLM figure, Book 17 figures, hcm-entra slots 4-6, NPI apply hash and operator ([#418](https://github.com/WhalerMike/modernization-workbook/pull/418)); External Partner Person: light edits to existing pages, held findings, links (E0 to E9) ([#419](https://github.com/WhalerMike/modernization-workbook/pull/419)); Book 17: align inconsistent terms, owners, dates and licenses (17 findings) ([#438](https://github.com/WhalerMike/modernization-workbook/pull/438)); Decisions fix pass for Books 13 to 19: Book 18 gates and roles, Db2 spelling, Book 15 approvers, Book 16 criteria, Book 17 roles, Book 13 drift mapping ([#456](https://github.com/WhalerMike/modernization-workbook/pull/456)); and 4 more ([all changes](https://github.com/WhalerMike/modernization-workbook/compare/edition-2026.11.4...edition-2026.11.5)) |
| 1.5 | [2026.11.4](../../about/archive.md#edition-2026-11-4) | 2026-11-05 | Approve ten pages on Mike's word, and drop two names from the briefs ([#360](https://github.com/WhalerMike/modernization-workbook/pull/360)); Sweep stale wording, and link sources on every deck ([#361](https://github.com/WhalerMike/modernization-workbook/pull/361)) |
| 1.4 | [2026.11.3](../../about/archive.md#edition-2026-11-3) | 2026-11-05 | Book decks: narration names the book or the original source, and 68 videos re-exported ([#344](https://github.com/WhalerMike/modernization-workbook/pull/344)) |
| 1.3 | [2026.11.2](../../about/archive.md#edition-2026-11-2) | 2026-11-02 | Privacy for workforce identity: Book 03 Chapter 14, and privacy sections in six books ([#317](https://github.com/WhalerMike/modernization-workbook/pull/317)) |
| 1.2 | [2026.11.1](../../about/archive.md#edition-2026-11-1) | 2026-11-01 | Edition 2026.11: record the edition, and publish the four gate-level decks and videos ([#282](https://github.com/WhalerMike/modernization-workbook/pull/282)) |
| 1.1 | [2026.11](../../about/archive.md#edition-2026-11) | 2026-11-01 | Move the decks and narration audio out of git, onto edition 2026.10 ([#260](https://github.com/WhalerMike/modernization-workbook/pull/260)) |
| 1.0 | [2026.10](../../about/archive.md#edition-2026-10) | 2026-10-31 | First edition (17 merged changes since the book began) |

: Versions of this book, newest first {.striped .hover}

<!-- revisions:end -->
