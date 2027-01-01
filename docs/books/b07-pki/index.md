---
title: "Book 07 — PKI & Certificates"
subtitle: "AD CS to Cloud PKI, Entra CBA and Federal PKI: why certificates outlive every migration, what the target PKI is, who owns the certificate estate, and how to migrate and retire the old CAs"
description: "Book 07 of the Federal Modernization Workbook: why certificates outlive every migration, what AD CS holds up, hardening the CAs that stay, the target PKI of Cloud PKI, AD CS and Federal PKI, who owns the certificate estate, device and user certificates through Intune and Entra CBA, coexistence and migration, lifecycle, monitoring and decommissioning, and the federal workforce PIV credential that cloud authentication accepts."
doc-type: section-landing
audience: [Executive, Technical, Customer]
family: b07-pki
book: B07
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

# Book 07 — PKI & Certificates: AD CS to Cloud PKI, Entra CBA and Federal PKI {.unnumbered}

::: {.callout-important appearance="default"}
## Status — baseline book
This book is part of Release 2.0, the workbook's baseline edition: it is complete, checked against every other book and approved by the workbook's editor, and later changes are tracked against Release 2.0. Baseline is not a claim of independent peer review ([Status labels](../../about/sources-and-verification.md#status-labels)). This book replaces the workbook's PKI Modernization Guide with one ordered book. Every external claim was first checked against a primary source between October 20 and November 2, 2026 and carries a footnote; later additions and checks are dated in the footnotes. The guide's PowerShell assessment module isn't reproduced here: it stays in the repository's [`archive/b07-pki/`](https://github.com/WhalerMike/modernization-workbook/tree/main/archive/b07-pki) folder, with the rest of the original guide, until it has had a technical review. The guide's old address forwards to this page.
:::

::: {.callout-tip}
## Download and present
**[b07-pki-bundle.docx](../../../downloads/b07-pki-bundle.docx)**: the whole book as one Word document, regenerated on every site deploy.

**15-minute presentation (about 13 minutes narrated)**: the Why / What / Who / How deck and its narrated, self-running edition, with built-in captions, are on the [Presentations](../../presentations/index.md#book-07) page.

**Technical deep dive (about 50 minutes live, 23 narrated)**: hardening AD CS, the target PKI, device and user certificates and decommissioning, in modules on the [Presentations](../../presentations/index.md#technical-b07) page.

**Executive briefing (about 30 minutes live, 13 narrated)**: for the CIO, CISO, PKI and CA administrators and authorizing officials: the two clocks of cutover and expiry, shrinking lifetimes, the AD CS inventory, four issuers instead of one, who owns the CA, the waves and retiring AD CS last, with each decision's owner and timing, on the [Presentations](../../presentations/index.md#executive-b07) page.

**Under review**: an implementation guide, [Certificate Lifecycle on CyberArk Certificate Manager](../guides/cyberark-certificate-lifecycle.md), builds this book's certificate lifecycle on the program's CLM platform. An explainer, [Certificates, Tokens and Keys Across the Hybrid Estate](../explainers/hybrid-credentials.md), follows SQL Server with Entra ID, the clouds' key vaults, PIV and RADIUS through coexistence to after AD, with who issues and who renews each credential.
:::

Every other migration in this workbook changes which system answers "who is this?" Certificates are how that answer gets proved: domain controllers prove themselves with them, Wi-Fi and VPN trust devices because of them, servers encrypt with them, and PIV cards are them. They also run on their own clock. A certificate issued last year keeps working after the directory it came from is cut over, right up to the day it expires and finds nothing to renew it. That's why the PKI can't be retired on the directory's schedule. The target isn't one replacement for AD CS but four issuers, each serving the subjects only it can: Microsoft Cloud PKI for Intune-managed devices, a smaller and hardened AD CS for what still depends on Active Directory, the Federal PKI for PIV, and a public CA for names the internet must trust. One lifecycle platform keeps them owned and renewed. For this program that platform is CyberArk Certificate Manager (now part of Palo Alto Networks), because the program already has a CyberArk relationship and doesn't need a second certificate-lifecycle vendor.

## Why, what, who, how

| | Question | Chapters |
|---|---|---|
| **Why** | Why do certificates outlive every migration? | [01](01-why-certificates-outlive-every-migration.md) |
| **What** | What AD CS holds up today, how to harden what stays, what the target PKI is, and the PIV credential that cloud authentication accepts | [02](02-what-ad-cs-holds-up.md), [03](03-hardening-what-stays.md), [04](04-the-target-pki.md), [09](09-federal-workforce-credentials.md) |
| **Who** | Who decides and who does the work for the certificate estate | [05](05-who-owns-the-certificate-estate.md) |
| **How** | Issue device and user certificates, run both PKIs through the migration, and keep the estate renewed and checkable until the old CAs retire | [06](06-device-and-user-certificates.md), [07](07-coexistence-and-migration.md), [08](08-lifecycle-monitoring-and-decommissioning.md) |

Appendices: [A — Cloud PKI and CBA deployment checklists](appendix-a-deployment-checklists.md) · [B — Certificate template migration matrix](appendix-b-template-migration-matrix.md) · [C — Anatomy of the CLM platform](appendix-c-anatomy-of-the-clm-platform.md)

## Reading paths

- **Executives (20 minutes):** Chapters 01, 04 and 05, or the 15-minute presentation.
- **Architects:** Chapters 01–05, then 07.
- **PKI, identity and endpoint engineers:** Chapters 02–03 and 06–08, with Appendices A and B at hand.
- **Security operations and assessors:** Chapters 03, 05, 08 and 09.
- **Identity and credentialing teams:** Chapters 04, 06 and 09.

## Where this book sits in the workbook

This is Book 07 of the [Federal Modernization Workbook](../index.md). [Book 02 — Identity & Directory](../b02-identity/04-the-hidden-migration-surface.md) finds the PKI as one of the hidden dependencies on Active Directory. [Book 03 — HR-Driven Identity](../b03-hr-identity/09-credentials-and-certificates.md) covers PIV issuance and termination. [Book 05 — Devices & Endpoints](../b05-devices/index.md) covers targeting and the crosswalk row for certificate profiles (Chapter 06 of this book covers the profiles), and [Book 06 — Data Platform](../b06-data-platform/22-where-sql-server-touches-adcs.md) covers where SQL Server depends on AD CS. For control-level depth on certificates, tokens and cryptographic identity, see the Federal Compliance book [Certificates, Tokens and Cryptographic Identity](https://github.com/WhalerMike/modernization-workbook/blob/main/docs/compliance/Vol_I_Book_03_Certificates_Tokens_Cryptographic_Identity.md).

{{< include ../b00-orientation/_implementation-conventions.md >}}

## Chapters

::: {#chapters}
:::

<!-- revisions:start: generated by scripts/generate_revisions.py from data/editions.yml; edit those, not this section -->

## Version and revision history {#version-history}

**Version 2.5**, in [edition 2026.12.4](../../about/archive.md#edition-2026-12-4) (December 10, 2026). Every edition is kept on the [Archive](../../about/archive.md) page; every change between editions is in the [commit history](https://github.com/WhalerMike/modernization-workbook/commits/main/docs/books/b07-pki).

| Version | Edition | Date | Changes |
|---|---|---|---|
| 2.5 | [2026.12.4](../../about/archive.md#edition-2026-12-4) | 2026-12-10 | Record edition 2026.12.3: ZTA and Book 11 decks re-recorded, zta-results -Detail ([#1004](https://github.com/WhalerMike/modernization-workbook/pull/1004)) |
| 2.4 | [2026.12.3](../../about/archive.md#edition-2026-12-3) | 2026-12-10 | Record edition 2026.12.2: the 8 re-recorded decks ([#988](https://github.com/WhalerMike/modernization-workbook/pull/988)); Cite SP 800-78-5 (PIV algorithms) and OMB M-21-30 (critical software) ([#992](https://github.com/WhalerMike/modernization-workbook/pull/992)) |
| 2.3 | [2026.12.2](../../about/archive.md#edition-2026-12-2) | 2026-12-06 | Record edition 2026.12.1: every deck with a video, and the narration audio on a companion Release ([#986](https://github.com/WhalerMike/modernization-workbook/pull/986)) |
| 2.2 | [2026.12.1](../../about/archive.md#edition-2026-12-1) | 2026-12-06 | Record edition 2026.12: 42 re-recorded decks, every published deck and the Word editions ([#983](https://github.com/WhalerMike/modernization-workbook/pull/983)) |
| 2.1 | [2026.12](../../about/archive.md#edition-2026-12) | 2026-12-05 | Record Release 2.0 (edition 2026.11.5, the baseline) ([#494](https://github.com/WhalerMike/modernization-workbook/pull/494)); Source watch 2026-11-09: b06-09 ([#500](https://github.com/WhalerMike/modernization-workbook/pull/500)); Source watch 2026-11-02: Books 00-11 ([#506](https://github.com/WhalerMike/modernization-workbook/pull/506)); Deck pass (books): decks match their pages after the Nov 9 PRs ([#524](https://github.com/WhalerMike/modernization-workbook/pull/524)); Learn gaps, Books 05-07, 11-12 and the Intune track: citations and small additions ([#540](https://github.com/WhalerMike/modernization-workbook/pull/540)); Deck pass videos: captions, chapters and durations for the re-recorded decks ([#545](https://github.com/WhalerMike/modernization-workbook/pull/545)); Zero Trust closure, Phase 1: conventions (Book 00 Appendix D), Book 11 closure method, coverage tracker ([#555](https://github.com/WhalerMike/modernization-workbook/pull/555)); ZTA closure: Books 02, 07, 08, 17 (B02-01, B02-02, B07-01, B08-01, B17-01, CM-03/05/07 parts) ([#561](https://github.com/WhalerMike/modernization-workbook/pull/561)); and 22 more ([all changes](https://github.com/WhalerMike/modernization-workbook/compare/edition-2026.11.5...edition-2026.12)) |
| 2.0 | [2026.11.5](../../about/archive.md#edition-2026-11-5) | 2026-11-08 | Release 2.0, the baseline: checked against every other book; Draft becomes Baseline; Edition 2026.11.4: record the edition and point deck links at it ([#362](https://github.com/WhalerMike/modernization-workbook/pull/362)); Book 07: fix confirmed crosswalk errors (PIV issuer, profile pointers, renewal engines, trust-store wording, at-a-glance table, Appendix C) ([#385](https://github.com/WhalerMike/modernization-workbook/pull/385)); External Partner Person: light edits to existing pages, held findings, links (E0 to E9) ([#419](https://github.com/WhalerMike/modernization-workbook/pull/419)); Book 07: fix 25 inconsistency findings (servers, roles, terms, counts) ([#427](https://github.com/WhalerMike/modernization-workbook/pull/427)); Decisions pass, Books 05-12: apply Mike's calls and take-the-recommendation items ([#453](https://github.com/WhalerMike/modernization-workbook/pull/453)); Claim language: supports, not satisfies (rule, check, first sweep) ([#474](https://github.com/WhalerMike/modernization-workbook/pull/474)); Release 2.0: Draft becomes Baseline ([#491](https://github.com/WhalerMike/modernization-workbook/pull/491)) |
| 1.5 | [2026.11.4](../../about/archive.md#edition-2026-11-4) | 2026-11-05 | Sweep stale wording, and link sources on every deck ([#361](https://github.com/WhalerMike/modernization-workbook/pull/361)) |
| 1.4 | [2026.11.3](../../about/archive.md#edition-2026-11-3) | 2026-11-05 | Book decks: narration names the book or the original source, and 68 videos re-exported ([#344](https://github.com/WhalerMike/modernization-workbook/pull/344)) |
| 1.3 | [2026.11.2](../../about/archive.md#edition-2026-11-2) | 2026-11-02 | Book 07, Chapter 09: federal workforce credentials, PIV, derived PIV and cloud authentication ([#319](https://github.com/WhalerMike/modernization-workbook/pull/319)) |
| 1.2 | [2026.11.1](../../about/archive.md#edition-2026-11-1) | 2026-11-01 | Edition 2026.11: record the edition, and publish the four gate-level decks and videos ([#282](https://github.com/WhalerMike/modernization-workbook/pull/282)) |
| 1.1 | [2026.11](../../about/archive.md#edition-2026-11) | 2026-11-01 | Move the decks and narration audio out of git, onto edition 2026.10 ([#260](https://github.com/WhalerMike/modernization-workbook/pull/260)); Retire Research: move each page to a home by type (guides, training, reference, evaluations, explainers) ([#269](https://github.com/WhalerMike/modernization-workbook/pull/269)); Content rules: one home per type, and the federal layers every guide carries ([#271](https://github.com/WhalerMike/modernization-workbook/pull/271)) |
| 1.0 | [2026.10](../../about/archive.md#edition-2026-10) | 2026-10-31 | First edition (20 merged changes since the book began) |

: Versions of this book, newest first {.striped .hover}

<!-- revisions:end -->

