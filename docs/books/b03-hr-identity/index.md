---
title: "Book 03 — HR-Driven Identity"
subtitle: "HR-Driven Identity Modernization — an enterprise data architecture case study: using Federal HR 2.0 and the Entra ID migration to start HR-driven Entra ID, Active Directory and ICAM on OPM standard attributes"
description: "Book 03 of the Federal Modernization Workbook, one book for HR-driven identity modernization in a federal civilian agency: the modernization outcomes, why the HR system of record is the source of authority, the Federal HR 2.0 program, attribute authority, provisioning services, the canonical workforce identity model, joiner-mover-leaver with Lifecycle Workflows, credentials and certificates, attribute-derived access, drift and evidence, the phased execution plan, an illustrative reference deployment, privacy for workforce identity, and external partner identity."
doc-type: section-landing
audience: [Executive, Technical, Customer]
family: b03-hr-identity
book: B03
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

# Book 03 — HR-Driven Identity: An Enterprise Data Architecture Case Study {.unnumbered}

::: {.callout-important appearance="default"}
## Status — baseline book
This book is part of Release 2.0, the workbook's baseline edition: it is complete, checked against every other book and approved by the workbook's editor, and later changes are tracked against Release 2.0. Baseline is not a claim of independent peer review ([Status labels](../../about/sources-and-verification.md#status-labels)). This book is the former HR-Driven Identity series, which had already consolidated nine separate pages. It now reads Why / What / Who / How, with a new chapter on who owns workforce identity. Every external claim was first checked against a primary source on October 20, 2026 and carries a footnote; later additions and checks are dated in the footnotes. The previous pages are kept in the repository's [`archive/b03-hr-identity/`](https://github.com/WhalerMike/modernization-workbook/tree/main/archive/b03-hr-identity) folder, and their old addresses forward here. Federal HR 2.0 program facts change; check them at engagement time. Chapter 14, Privacy for Workforce Identity, was added on November 2, 2026 and checked against its primary sources that day. Chapter 15, External Partner Identity, and Appendix D, Partner Identity Record, are later additions, included in the baseline: they cover the class of people whose affiliation record and credential belong to another organization.
:::

::: {.callout-tip}
## Download and present
**[b03-hr-identity-bundle.docx](../../../downloads/b03-hr-identity-bundle.docx)**: the whole book as one Word document, regenerated on every site deploy. The old `hr-driven-iam-*.docx` file names still work.

One chapter at a time: [01](../../../downloads/b03-hr-identity-01.docx) · [02](../../../downloads/b03-hr-identity-02.docx) · [03](../../../downloads/b03-hr-identity-03.docx) · [04](../../../downloads/b03-hr-identity-04.docx) · [05](../../../downloads/b03-hr-identity-05.docx) · [06](../../../downloads/b03-hr-identity-06.docx) · [07](../../../downloads/b03-hr-identity-07.docx) · [08](../../../downloads/b03-hr-identity-08.docx) · [09](../../../downloads/b03-hr-identity-09.docx) · [10](../../../downloads/b03-hr-identity-10.docx) · [11](../../../downloads/b03-hr-identity-11.docx) · [12](../../../downloads/b03-hr-identity-12.docx) · [13](../../../downloads/b03-hr-identity-13.docx) · [14](../../../downloads/b03-hr-identity-14.docx) · [15](../../../downloads/b03-hr-identity-15.docx)

Appendix D is in the whole-book Word document above; it has no one-chapter file.

**15-minute presentation (about 12 minutes narrated)**: the Why / What / Who / How deck and its narrated, self-running edition are on the [Presentations](../../presentations/index.md#book-03) page.

**Technical deep dive (about 50 minutes live, 22 narrated)**: attribute authority, the provisioning pipeline, lifecycle and the PIV binding, and evidence and the execution plan, in modules on the [Presentations](../../presentations/index.md#technical-b03) page.

**Executive briefing (about 30 minutes live, 16 narrated)**: for the CIO, HR leadership, CISO and privacy officer: HR as the source of authority, the Federal HR 2.0 window, attribute authority, joiner-mover-leaver, the open contractor decision and the HR feed for Book 00's Gate G1 (Foundation Complete), with each decision's owner and timing, on the [Presentations](../../presentations/index.md#executive-b03) page.

**Under review**: [DNS for HR-Driven Identity Across Clouds](../explainers/hr-identity-dns.md) explains what the HR-to-identity pipeline must resolve across Oracle, Azure, AWS, VMware and on-premises.

**Under review**: [Building Book 03's HR Pipeline: Oracle Fusion Cloud HCM to Microsoft Entra ID](../guides/hcm-entra-implementation.md) is an implementation guide that builds this book's pipeline from the Core HCM platform Federal HR 2.0 awarded to Entra ID, with illustrative Python and PowerShell.

**Draft**: [HR-Driven Identity: An Implementation Guide](../guides/hr-driven-identity-implementation.md) runs this book's lifecycle in Entra ID once the pipeline exists, as seven gates with federal requirements, ISSO evidence and government-cloud availability for each.
:::

An agency's identity platform can prove, cryptographically and at every hop, that a claim was signed by the party allowed to sign it. It can't tell you whether the claim is *true*: whether the person behind the credential still works for the agency, still holds the position the access was granted for, still reports to the supervisor who approved it. Those are workforce facts. They originate in workforce business processes and are recorded in the human capital system of record; identity services consume governed projections of them and remain authoritative for credentials, authentication, sessions, directory objects, and policy enforcement.

This book is a proposal: use Federal HR 2.0 and the move from Active Directory to Entra ID together to **start HR-driven identity**, so that accounts, credentials, access and their removal become timely, explainable *consequences* of personnel records rather than tickets. It is not a plan to implement HRIT; HRIT is happening regardless. It is a plan to use it. It's written for a federal civilian agency in the commercial Microsoft cloud at GCC-Moderate / FedRAMP Moderate, receiving its HR data from the government-wide Federal HR 2.0 platform (Oracle Fusion Cloud HCM). For federal employees its contract is OPM's standard personnel data — the government-wide data standards and nature-of-action codes — mapped once into a governed workforce identity model; vendor field names are replaceable boundary logic. HRIT does not cover contractors and vendors, so they need their own authoritative source mapped into the same model (Chapter 06).

![Two migrations, one opportunity: HR moves to Core HCM and identity moves to Entra ID; together they start HR-driven identity on OPM standard attributes.](../../images/diagrams/b03-hr-identity/art/ch01-thesis.png){fig-alt="Two migrations lead into one result. Migration 1: HR moves to Core HCM under Federal HR 2.0, with a new platform, new interconnections and cleaned data. It supplies the contract, OPM standard attributes. Migration 2: identity moves to Entra ID, as the object source of authority for users moves from Active Directory to the cloud. Both lead to HR-driven identity, a governed model with a record of every event. From there HR events create, change and disable accounts in Entra ID and Active Directory, and ICAM follows: credentials, devices, access and evidence."}

## Modernization outcomes

- **Day-one readiness:** required accounts and approved baseline access are available when an affiliation begins.
- **Separation-to-block interval:** logical access is blocked at the effective separation time, or within the agency-approved threshold.
- **Revocation completion:** PIV and derived credentials, device certificates, sessions, and application-specific credentials are reconciled to completion.
- **Mover convergence:** access derived from the prior assignment is removed, the new baseline applied, and residual exceptions reviewed.
- **Correlation coverage:** governed workforce identities reconcile with enabled enterprise accounts.
- **Orphan reduction:** enabled accounts without a current, approved authority record are found and resolved.
- **Explainable access:** covered entitlements trace to a rule, an approved exception, an authoritative attribute, or a privileged-access decision.
- **Continuous evidence:** provenance, provisioning results, workflow outcomes, exceptions, and drift findings come out of normal operation.

The canonical model and provisioning services exist to produce these outcomes; Chapter 01 sets out the scope, authority boundaries, and principles behind them.

## This book is the HR track

An Active Directory forest holds four populations of identity, and each moves to Entra ID by its own path, with its own source of truth: the companion guide calls them the [four tracks](../guides/attribute-driven-migration.md#four-tracks). **This book is the HR track: people.** It covers the user accounts of employees and contractors, whose attributes come from HR and the contractor source through provisioning. HR never describes a device, a server or a service, so the other three tracks are covered elsewhere:

| Track | What it covers | Where |
|---|---|---|
| **Intune** | End-user devices: their attributes come from device provisioning, not HR | [Book 05, Chapter 03](../b05-devices/03-where-device-and-server-data-lives.md), [Chapter 04](../b05-devices/04-intune-first-onboarding.md) and [Chapter 08](../b05-devices/08-gpo-to-intune-policy-migration.md) |
| **Azure Arc** | Servers, tagged at onboarding and governed by Azure Policy | [Book 05, Chapter 09](../b05-devices/09-servers-under-azure-arc.md) |
| **Non-person identities** | Service accounts, service principals, managed identities and AI agents, owned by a sponsor, not an HR record | Service accounts: [Book 02, Chapter 09](../b02-identity/09-building-the-entra-target.md#modernizing-service-accounts); SQL service and application principals: [Book 06](../b06-data-platform/index.md); AI agents: [Book 17](../b17-ai-identity/index.md); the [non-person identity track](../guides/attribute-driven-migration.md#non-person-identity-track) in the companion guide |

: The four tracks, and where the three this book doesn't cover live {.striped .hover}

The goal across all four is set out in the guide's [What this migration accomplishes](../guides/attribute-driven-migration.md#what-this-migration-accomplishes). For the HR track, the program maps the work to NIST SP 800-53 account management (AC-2), personnel termination (PS-4), personnel transfer (PS-5) and identifier management (IA-4); [Chapter 11](11-drift-metrics-and-evidence.md#control-support-nist-sp-800-53-rev.-5) sets out what the architecture contributes to each and what the agency still supplies.

## Why, what, who, how

| | Question | Chapters |
|---|---|---|
| **Why** | Why should HR, not IT, decide who exists, and why now? | [01](01-overview-and-applicability.md), [02](02-why-hr-is-the-source-of-authority.md), [03](03-federal-hr-2-0.md) |
| **What** | What data, owned by whom, flowing how? | [04](04-attribute-authority.md), [05](05-the-provisioning-pipeline.md), [06](06-canonical-attribute-schema.md) |
| **Who** | Who owns, uses and guards workforce identity data | [07](07-who-owns-workforce-identity.md) |
| **How** | Lifecycle, credentials, access, evidence, the plan, a reference deployment, privacy, and partner persons | [08](08-joiner-mover-leaver.md), [09](09-credentials-and-certificates.md), [10](10-from-attributes-to-access.md), [11](11-drift-metrics-and-evidence.md), [12](12-execution-plan.md), [13](13-reference-deployment.md), [14](14-privacy-for-workforce-identity.md), [15](15-external-partner-identity.md) |

Appendices: [A — Lifecycle rules](appendix-a-lifecycle-rules.md) · [B — Security and privacy assessment](appendix-b-security-and-privacy.md) · [C — Acceptance and cutover](appendix-c-acceptance-and-cutover.md) · [D — Partner identity record](appendix-d-partner-identity-record.md)

## Reading paths

- **Executives and sponsors:** Chapters 01, 02 and 07, or the 15-minute presentation or the executive briefing.
- **HR and identity data owners:** Chapters 01 to 03, then 04 and 07; then [Book 02, Chapter 06](../b02-identity/06-who-owns-the-migration.md) for who owns the migration.
- **Architects:** Chapters 01 to 06, then 10 and 11.
- **Identity engineers:** Chapters 04 to 06 for the model, then 08 to 13 with Appendices A and C at hand.
- **Privacy officers, ISSOs and assessors:** Chapters 11 and 14, with Appendix B.
- **Sponsors of external partners:** Chapter 15, with Appendix D.

## Chapters

::: {#chapters}
:::

## Where this book sits in the workbook

- **Book 06, [Chapter 16](../b06-data-platform/16-groups-roles-and-membership.md)** and **[Chapter 17](../b06-data-platform/17-dynamic-membership-delegation-and-privilege.md)** apply the attribute-to-access chain of Chapter 10 to SQL Server logins and database roles.
- **[Book 07 — PKI & Certificates](../b07-pki/index.md)** sets the issuer and renewal owner for every certificate class, including the move off AD CS; [Book 06, Chapter 22](../b06-data-platform/22-where-sql-server-touches-adcs.md) covers SQL Server's certificate dependencies; Chapter 09 covers only the certificate steps of the leaver sequence.
- **[Federal Compliance Vol I Book 04](https://github.com/WhalerMike/modernization-workbook/blob/main/docs/compliance/Vol_I_Book_04_HRIT_Identity_Org_SSOT.md)** carries the compliance treatment of the same controls (AC-2, IA-4, PS-4, PS-5, SI-12). The architecture contributes mechanisms and evidence to them; it doesn't satisfy them on its own; the compliance volume describes itself as supporting them.
- **[Book 01, Chapter 04](../b01-transformation-arc/04-identity-transformation.md)** covers the move from the OU tree to attribute-driven structure.
- **[Book 02 — Identity & Directory](../b02-identity/index.md)** covers the directory migration this book builds on; [Chapter 09 there](../b02-identity/09-building-the-entra-target.md) designs the Entra ID target that inbound provisioning feeds.
- **[Identity Lifecycle & Provisioning project](https://github.com/WhalerMike/modernization-workbook/blob/main/docs/projects/identity-lifecycle-charter.md)** ([plan](../../project-plans/identity-lifecycle.md)) is the project charter that delivers this book's execution plan.

{{< include ../b00-orientation/_implementation-conventions.md >}}

<!-- revisions:start: generated by scripts/generate_revisions.py from data/editions.yml; edit those, not this section -->

## Version and revision history {#version-history}

**Version 2.5**, in [edition 2026.12.4](../../about/archive.md#edition-2026-12-4) (December 10, 2026). Every edition is kept on the [Archive](../../about/archive.md) page; every change between editions is in the [commit history](https://github.com/WhalerMike/modernization-workbook/commits/main/docs/books/b03-hr-identity).

| Version | Edition | Date | Changes |
|---|---|---|---|
| 2.5 | [2026.12.4](../../about/archive.md#edition-2026-12-4) | 2026-12-10 | Record edition 2026.12.3: ZTA and Book 11 decks re-recorded, zta-results -Detail ([#1004](https://github.com/WhalerMike/modernization-workbook/pull/1004)) |
| 2.4 | [2026.12.3](../../about/archive.md#edition-2026-12-3) | 2026-12-10 | Record edition 2026.12.2: the 8 re-recorded decks ([#988](https://github.com/WhalerMike/modernization-workbook/pull/988)) |
| 2.3 | [2026.12.2](../../about/archive.md#edition-2026-12-2) | 2026-12-06 | Record edition 2026.12.1: every deck with a video, and the narration audio on a companion Release ([#986](https://github.com/WhalerMike/modernization-workbook/pull/986)) |
| 2.2 | [2026.12.1](../../about/archive.md#edition-2026-12-1) | 2026-12-06 | Record edition 2026.12: 42 re-recorded decks, every published deck and the Word editions ([#983](https://github.com/WhalerMike/modernization-workbook/pull/983)) |
| 2.1 | [2026.12](../../about/archive.md#edition-2026-12) | 2026-12-05 | Record Release 2.0 (edition 2026.11.5, the baseline) ([#494](https://github.com/WhalerMike/modernization-workbook/pull/494)); Held items after the baseline: Books 03, 04, 05, 08 and 10 ([#495](https://github.com/WhalerMike/modernization-workbook/pull/495)); Source watch 2026-11-09: Books 00 to 05 ([#502](https://github.com/WhalerMike/modernization-workbook/pull/502)); gMSA coverage from Microsoft Learn, and a service account migration guide ([#533](https://github.com/WhalerMike/modernization-workbook/pull/533)); Learn gaps, Books 02 and 03: AD FS application migration, DAC, on-prem provisioning, citations ([#541](https://github.com/WhalerMike/modernization-workbook/pull/541)); Learn gaps, Books 02 and 03 (part 2): Ch08-09 citations, Connect Sync operations reference, remaining citation pass ([#548](https://github.com/WhalerMike/modernization-workbook/pull/548)); Zero Trust closure, Phase 1: conventions (Book 00 Appendix D), Book 11 closure method, coverage tracker ([#555](https://github.com/WhalerMike/modernization-workbook/pull/555)); ZTA closure, Phase 4: Books 00 to 03 (conventions on procedure sections, Book 04 link, Book 20 count and map) ([#572](https://github.com/WhalerMike/modernization-workbook/pull/572)); and 10 more ([all changes](https://github.com/WhalerMike/modernization-workbook/compare/edition-2026.11.5...edition-2026.12)) |
| 2.0 | [2026.11.5](../../about/archive.md#edition-2026-11-5) | 2026-11-08 | Release 2.0, the baseline: checked against every other book; Draft becomes Baseline; Edition 2026.11.4: record the edition and point deck links at it ([#362](https://github.com/WhalerMike/modernization-workbook/pull/362)); Book 03: fix confirmed crosswalk errors ([#371](https://github.com/WhalerMike/modernization-workbook/pull/371)); Add source-check note for External Partner Person (WD-139) ([#397](https://github.com/WhalerMike/modernization-workbook/pull/397)); Record WD-140 to WD-143 and the second source pass for the partner chapter ([#402](https://github.com/WhalerMike/modernization-workbook/pull/402)); Add External Partner Person chapter, Entra profile and record (Book 03 ch15, Book 04 App C, Book 03 App D) ([#417](https://github.com/WhalerMike/modernization-workbook/pull/417)); External Partner Person: light edits to existing pages, held findings, links (E0 to E9) ([#419](https://github.com/WhalerMike/modernization-workbook/pull/419)); External Partner follow-up: ch10 stages and TAP lifetime, guest-invitation decider, control-support wording ([#420](https://github.com/WhalerMike/modernization-workbook/pull/420)); and 6 more ([all changes](https://github.com/WhalerMike/modernization-workbook/compare/edition-2026.11.4...edition-2026.11.5)) |
| 1.5 | [2026.11.4](../../about/archive.md#edition-2026-11-4) | 2026-11-05 | Sweep stale wording, and link sources on every deck ([#361](https://github.com/WhalerMike/modernization-workbook/pull/361)) |
| 1.4 | [2026.11.3](../../about/archive.md#edition-2026-11-3) | 2026-11-05 | Book decks: narration names the book or the original source, and 68 videos re-exported ([#344](https://github.com/WhalerMike/modernization-workbook/pull/344)) |
| 1.3 | [2026.11.2](../../about/archive.md#edition-2026-11-2) | 2026-11-02 | Privacy for workforce identity: Book 03 Chapter 14, and privacy sections in six books ([#317](https://github.com/WhalerMike/modernization-workbook/pull/317)) |
| 1.2 | [2026.11.1](../../about/archive.md#edition-2026-11-1) | 2026-11-01 | Edition 2026.11: record the edition, and publish the four gate-level decks and videos ([#282](https://github.com/WhalerMike/modernization-workbook/pull/282)) |
| 1.1 | [2026.11](../../about/archive.md#edition-2026-11) | 2026-11-01 | Move the decks and narration audio out of git, onto edition 2026.10 ([#260](https://github.com/WhalerMike/modernization-workbook/pull/260)); Book 03: tie the move to Entra ID to CISA's hybrid identity guidance ([#266](https://github.com/WhalerMike/modernization-workbook/pull/266)); Retire Research: move each page to a home by type (guides, training, reference, evaluations, explainers) ([#269](https://github.com/WhalerMike/modernization-workbook/pull/269)); Restore the developer workbook as Book 19, and the ADM implementation guide to Books > Guides ([#270](https://github.com/WhalerMike/modernization-workbook/pull/270)); Content rules: one home per type, and the federal layers every guide carries ([#271](https://github.com/WhalerMike/modernization-workbook/pull/271)); HR-Driven Identity: An Implementation Guide (draft) ([#272](https://github.com/WhalerMike/modernization-workbook/pull/272)) |
| 1.0 | [2026.10](../../about/archive.md#edition-2026-10) | 2026-10-31 | First edition (32 merged changes since the book began) |

: Versions of this book, newest first {.striped .hover}

<!-- revisions:end -->
