---
title: "Book 02 — Identity & Directory"
subtitle: "Active Directory to Entra ID: why identity matters, what changes, who owns it, and how to do it"
description: "Book 02 of the Federal Modernization Workbook: why identity is the control plane of a modern federal estate, how Active Directory and Entra ID differ, the hidden dependency surface and delegation model, who owns which decisions, and the discovery, assessment, build and migration steps, with a reference deployment and federal requirements crosswalk."
doc-type: section-landing
audience: [Executive, Technical, Customer]
family: b02-identity
book: B02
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

# Book 02 — Identity & Directory: Active Directory to Entra ID {.unnumbered}

::: {.callout-important appearance="default"}
## Status — baseline book
This book is part of Release 2.0, the workbook's baseline edition: it is complete, checked against every other book and approved by the workbook's editor, and later changes are tracked against Release 2.0. [Appendix D](appendix-d-migrating-ad-fs-applications.md), on migrating AD FS applications, was added after Release 2.0 and is a draft until the next baseline edition. Baseline is not a claim of independent peer review ([Status labels](../../about/sources-and-verification.md#status-labels)). This book consolidates twenty-two earlier workbook pages on identity and directory modernization (whitepapers, operational guides, reference architecture, learning pages and framing case studies) into one ordered book. Every external claim was first checked against a primary source on October 20, 2026 and carries a footnote; later checks are dated in the footnotes. The earlier pages are kept in the repository's [`archive/b02-identity/`](https://github.com/WhalerMike/modernization-workbook/tree/main/archive/b02-identity) folder, and their old addresses forward to the chapters that replaced them.
:::

::: {.callout-tip}
## Download and present
**[b02-identity-bundle.docx](../../../downloads/b02-identity-bundle.docx)**: the whole book as one Word document, regenerated on every site deploy.

**15-minute presentation (about 12 minutes narrated)**: the Why / What / Who / How deck and its narrated, self-running edition are on the [Presentations](../../presentations/index.md#book-02) page.

**Technical deep dive (about 50 minutes live, 24 narrated)**: assessing the forest, then building the Entra ID target and migrating, in modules on the [Presentations](../../presentations/index.md#technical-b02) page.

**Executive briefing (about 30 minutes live, 16 narrated)**: for the CIO, CISO and identity program lead: the case for Entra ID as the identity plane, the hidden migration surface, delegation without OUs, the phased migration and retiring AD last, with each decision's owner and timing, on the [Presentations](../../presentations/index.md#executive-b02) page.

**Draft**: the Microsoft automation reference, [Module 1: Graph and Azure Foundations](../../training/ms-automation-foundations.md) and [Module 2: Microsoft Entra ID through Microsoft Graph](../../training/ms-automation-entra.md), covers the endpoints, sign-in, permissions and request patterns for scripting this book's Entra ID target, with tested read-only checks in Python and PowerShell.
:::

Every access decision in a modern federal estate starts with a question about identity: who is this, is the claim about them still true, and what is this device or workload allowed to do? For twenty-five years Active Directory answered those questions inside the network perimeter, and it quietly took on much more: DNS, certificates, Wi-Fi and VPN authentication, file shares, time, application logins, and the organization chart encoded as OUs. Zero Trust moves the decision to the identity provider and evaluates it on every request. Moving from Active Directory to Entra ID is therefore not a directory upgrade. It decides whether every later control works.

## Why, what, who, how

| | Question | Chapters |
|---|---|---|
| **Why** | Why does identity matter, and why can't AD simply be lifted into the cloud? | [01](01-why-identity-matters.md), [02](02-the-structural-problem.md) |
| **What** | What actually changes: the concepts, the hidden dependencies, the delegation model | [03](03-ad-and-entra-side-by-side.md), [04](04-the-hidden-migration-surface.md), [05](05-delegation-without-ous.md) |
| **Who** | Who decides, who does the work, and which tools do what | [06](06-who-owns-the-migration.md) |
| **How** | Discover, assess, build the target, migrate and govern, with a reference deployment | [07](07-read-only-discovery.md), [08](08-assessing-the-forest.md), [09](09-building-the-entra-target.md), [10](10-migrating-and-governing.md), [11](11-reference-deployment.md) |

**What this book accomplishes.** It moves the directory: every object the forest holds, and the four jobs the OU tree did (delegation, policy scope, accountability and security scope), re-expressed in Entra ID as attributes, groups, administrative units and policy ([what the migration accomplishes](../guides/attribute-driven-migration.md#what-this-migration-accomplishes)). The forest holds four populations that move by [four tracks](../guides/attribute-driven-migration.md#four-tracks), each with its own source of truth. Book 02 moves the directory for all four, but its chapters work mostly on two of them: the directory side of the HR track (user objects, groups, administrative units and Lifecycle Workflows), and the non-person identity track (service accounts in [Chapter 09](09-building-the-entra-target.md#modernizing-service-accounts) and Phase 4 in [Chapter 10](10-migrating-and-governing.md#phase-4-service-account-modernization)). The HR source itself is [Book 03](../b03-hr-identity/index.md); devices and servers, the Intune and Arc tracks, are [Book 05](../b05-devices/index.md). The controls this work supports, in the program's mapping, are in [Appendix A](appendix-a-federal-requirements-crosswalk.md#nist-sp-800-53-rev.-5-control-mapping): AC-2 account management for the joiner, mover and leaver loop, and IA-2 and IA-5 for authentication and authenticators; [Chapter 10](10-migrating-and-governing.md#compliance-manager-and-the-fedramp-20x-indicators) maps the service account work to IA-5 for non-user authenticators.

Appendices: [A — Federal requirements crosswalk](appendix-a-federal-requirements-crosswalk.md) · [B — Forest assessment module](appendix-b-forest-assessment-module.md) · [C — Identity assessment module](appendix-c-identity-assessment-module.md) · [D — Migrating AD FS applications](appendix-d-migrating-ad-fs-applications.md)

## Reading paths

- **Executives (20 minutes):** Chapters 01, 02 and 06, or the 15-minute presentation.
- **Architects:** Chapters 01–06, then 11, then Appendix A.
- **Engineers running the work:** Chapters 03–05 for the model, then 07–10 with Appendices B and C at hand.

## Where this book sits in the workbook

This is Book 02 of the [Federal Modernization Workbook](../index.md). The workforce side of identity, with HR as the source of authority, is in [HR-Driven Identity](../b03-hr-identity/index.md). The SQL Server estate's move off Windows authentication is in [Book 06, Data Platform: SQL Server Identity](../b06-data-platform/index.md).

{{< include ../b00-orientation/_implementation-conventions.md >}}

## Chapters

::: {#chapters}
:::

<!-- revisions:start: generated by scripts/generate_revisions.py from data/editions.yml; edit those, not this section -->

## Version and revision history {#version-history}

**Version 2.5**, in [edition 2026.12.4](../../about/archive.md#edition-2026-12-4) (December 10, 2026). Every edition is kept on the [Archive](../../about/archive.md) page; every change between editions is in the [commit history](https://github.com/WhalerMike/modernization-workbook/commits/main/docs/books/b02-identity).

| Version | Edition | Date | Changes |
|---|---|---|---|
| 2.5 | [2026.12.4](../../about/archive.md#edition-2026-12-4) | 2026-12-10 | Record edition 2026.12.3: ZTA and Book 11 decks re-recorded, zta-results -Detail ([#1004](https://github.com/WhalerMike/modernization-workbook/pull/1004)) |
| 2.4 | [2026.12.3](../../about/archive.md#edition-2026-12-3) | 2026-12-10 | Record edition 2026.12.2: the 8 re-recorded decks ([#988](https://github.com/WhalerMike/modernization-workbook/pull/988)); Connect Sync: diagnose an object that isn't syncing ([#999](https://github.com/WhalerMike/modernization-workbook/pull/999)) |
| 2.3 | [2026.12.2](../../about/archive.md#edition-2026-12-2) | 2026-12-06 | Record edition 2026.12.1: every deck with a video, and the narration audio on a companion Release ([#986](https://github.com/WhalerMike/modernization-workbook/pull/986)) |
| 2.2 | [2026.12.1](../../about/archive.md#edition-2026-12-1) | 2026-12-06 | Record edition 2026.12: 42 re-recorded decks, every published deck and the Word editions ([#983](https://github.com/WhalerMike/modernization-workbook/pull/983)) |
| 2.1 | [2026.12](../../about/archive.md#edition-2026-12) | 2026-12-05 | Record Release 2.0 (edition 2026.11.5, the baseline) ([#494](https://github.com/WhalerMike/modernization-workbook/pull/494)); Source watch 2026-11-02: Books 12-19 and the rest ([#509](https://github.com/WhalerMike/modernization-workbook/pull/509)); gMSA coverage from Microsoft Learn, and a service account migration guide ([#533](https://github.com/WhalerMike/modernization-workbook/pull/533)); Learn gaps, Books 02 and 03: AD FS application migration, DAC, on-prem provisioning, citations ([#541](https://github.com/WhalerMike/modernization-workbook/pull/541)); Learn gaps, Books 02 and 03 (part 2): Ch08-09 citations, Connect Sync operations reference, remaining citation pass ([#548](https://github.com/WhalerMike/modernization-workbook/pull/548)); Zero Trust closure, Phase 1: conventions (Book 00 Appendix D), Book 11 closure method, coverage tracker ([#555](https://github.com/WhalerMike/modernization-workbook/pull/555)); ZTA closure: Books 02, 07, 08, 17 (B02-01, B02-02, B07-01, B08-01, B17-01, CM-03/05/07 parts) ([#561](https://github.com/WhalerMike/modernization-workbook/pull/561)); ZTA closure, Phase 4: Books 00 to 03 (conventions on procedure sections, Book 04 link, Book 20 count and map) ([#572](https://github.com/WhalerMike/modernization-workbook/pull/572)); and 29 more ([all changes](https://github.com/WhalerMike/modernization-workbook/compare/edition-2026.11.5...edition-2026.12)) |
| 2.0 | [2026.11.5](../../about/archive.md#edition-2026-11-5) | 2026-11-08 | Release 2.0, the baseline: checked against every other book; Draft becomes Baseline; Edition 2026.11.4: record the edition and point deck links at it ([#362](https://github.com/WhalerMike/modernization-workbook/pull/362)); Book 02: fix confirmed crosswalk errors (extension attributes, memberOf date, Entra Domain Services, discovery gaps, attribute-quality reference, server management) ([#398](https://github.com/WhalerMike/modernization-workbook/pull/398)); Figures, kit and config: Entra Domain Services diagram, CLM figure, Book 17 figures, hcm-entra slots 4-6, NPI apply hash and operator ([#418](https://github.com/WhalerMike/modernization-workbook/pull/418)); External Partner Person: light edits to existing pages, held findings, links (E0 to E9) ([#419](https://github.com/WhalerMike/modernization-workbook/pull/419)); External Partner follow-up: ch10 stages and TAP lifetime, guest-invitation decider, control-support wording ([#420](https://github.com/WhalerMike/modernization-workbook/pull/420)); Book 02: resolve 22 inconsistencies (tiers, drift classes, titles, GCC caveat, Start Kit, BOD 26-04) ([#426](https://github.com/WhalerMike/modernization-workbook/pull/426)); Books 00-03: decision fixes (AU naming, tiers, durations, drift ceilings, figures, ownership) ([#452](https://github.com/WhalerMike/modernization-workbook/pull/452)); and 4 more ([all changes](https://github.com/WhalerMike/modernization-workbook/compare/edition-2026.11.4...edition-2026.11.5)) |
| 1.4 | [2026.11.4](../../about/archive.md#edition-2026-11-4) | 2026-11-05 | Sweep stale wording, and link sources on every deck ([#361](https://github.com/WhalerMike/modernization-workbook/pull/361)) |
| 1.3 | [2026.11.3](../../about/archive.md#edition-2026-11-3) | 2026-11-05 | Book decks: narration names the book or the original source, and 68 videos re-exported ([#344](https://github.com/WhalerMike/modernization-workbook/pull/344)) |
| 1.2 | [2026.11.1](../../about/archive.md#edition-2026-11-1) | 2026-11-01 | Edition 2026.11: record the edition, and publish the four gate-level decks and videos ([#282](https://github.com/WhalerMike/modernization-workbook/pull/282)) |
| 1.1 | [2026.11](../../about/archive.md#edition-2026-11) | 2026-11-01 | Move the decks and narration audio out of git, onto edition 2026.10 ([#260](https://github.com/WhalerMike/modernization-workbook/pull/260)); Cite CISA's Hybrid Identity Solutions Guidance and its sources ([#265](https://github.com/WhalerMike/modernization-workbook/pull/265)); Retire Research: move each page to a home by type (guides, training, reference, evaluations, explainers) ([#269](https://github.com/WhalerMike/modernization-workbook/pull/269)); Content rules: one home per type, and the federal layers every guide carries ([#271](https://github.com/WhalerMike/modernization-workbook/pull/271)) |
| 1.0 | [2026.10](../../about/archive.md#edition-2026-10) | 2026-10-31 | First edition (35 merged changes since the book began) |

: Versions of this book, newest first {.striped .hover}

<!-- revisions:end -->
