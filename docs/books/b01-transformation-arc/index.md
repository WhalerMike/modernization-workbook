---
title: "Book 01 — The Transformation Arc"
subtitle: "Client-server to hybrid cloud: why modernization is so hard, what changes across identity, policy, services, compute and access, who leads it, and how to analyze, plan and deliver it in gated phases"
description: "Book 01 of the Federal Modernization Workbook: the end-to-end move from a domain-joined client/server estate to cloud identity, cloud device management and governed hybrid operations, and the map to the books that carry each part in depth."
doc-type: section-landing
audience: [Executive, Technical, Customer]
family: b01-transformation-arc
book: B01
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

# Book 01 — The Transformation Arc: Client-Server to Hybrid Cloud {.unnumbered}

::: {.callout-important appearance="default"}
## Status — baseline book
This book is part of Release 2.0, the workbook's baseline edition: it is complete, checked against every other book and approved by the workbook's editor, and later changes are tracked against Release 2.0. Baseline is not a claim of independent peer review ([Status labels](../../about/sources-and-verification.md#status-labels)). This book replaces the workbook's *Client-Server to Hybrid-Cloud* series, the *Modernization Journey* whitepaper, the modernization overview page and an earlier copy of the series' opening chapters. Every external claim was checked against a primary source on October 20–25, 2026 and carries a footnote. The earlier pages are kept in the repository's [`archive/b01-transformation-arc/`](https://github.com/WhalerMike/modernization-workbook/tree/main/archive/b01-transformation-arc) folder, and their old addresses forward to the chapters that replaced them.
:::

::: {.callout-note}
## Guidance, not policy
The Federal Modernization Workbook is independent guidance. It isn't federal policy or an official government publication. Where it says a federal document requires something, it cites that document, and the document governs; [Appendix A](appendix-a-requirements-mapping.md) maps each requirement to its source. The program design (the five prerequisites, the gates, the phases and the rollback points) is the workbook's own recommendation. The target state assumes Microsoft's cloud: Microsoft Entra ID, Microsoft Intune, Azure Arc and the Microsoft 365 government clouds. [Appendix B](appendix-b-applicability.md) says where that applies and what changes on other platforms.
:::

::: {.callout-tip}
## Download and present
**[b01-transformation-arc-bundle.docx](../../../downloads/b01-transformation-arc-bundle.docx)**: the whole book as one Word document, regenerated on every site deploy.

**15-minute presentation (about 15 minutes narrated)**: the Why / What / Who / How deck and its narrated, self-running edition, with built-in captions, are on the [Presentations](../../presentations/index.md#book-01) page.

**Executive briefing (about 30 minutes live, 25 narrated)**: the transformation at decision level, who leads it and the roadmap's gates, on the [Presentations](../../presentations/index.md#executive-b01) page.
:::

Most agencies run on a client/server estate built around Active Directory, and for twenty years that directory quietly did governance nobody wrote down. Where a user or a computer sat in the tree decided what it could reach, which settings it received and who could change it; its domain controllers answered names, issued certificates and authorized network access. Moving to cloud identity, cloud device management and hybrid operations removes that machinery piece by piece, and each piece fails in its own way, often long after the cutover is declared done. That is why modernization is hard: it is a governance rebuild, not a platform swap. This book is the arc of that rebuild from end to end. It analyzes the estate before anything moves, plans the work as gated phases with a rollback at every step, and treats leadership's job as conducting the orchestra rather than playing the instruments. It is also the map of the workbook: each chapter carries the argument at the level of the whole program and links the book that owns the detail.

## Why, what, who, how

| | Question | Chapters |
|---|---|---|
| **Why** | Why is modernization so hard, and what governance was hiding in the directory? | [01](01-why-modernization-is-hard.md), [02](02-the-problem.md) |
| **What** | What changes: the platform foundation, identity, policy, network services, compute and the access plane | [03](03-platform-foundation.md), [04](04-identity-transformation.md), [05](05-policy-transformation.md), [06](06-network-services.md), [07](07-compute-transformation.md), [08](08-access-plane.md) |
| **Who** | Who leads, decides and does the work across the program | [09](09-who-leads-the-transformation.md) |
| **How** | Analyze the estate, turn the analysis into a plan and deliver it, and follow the migration roadmap | [10](10-analyzing-the-estate.md), [11](11-analysis-plan-delivery.md), [12](12-migration-roadmap.md) |

Appendices: [A — Requirements mapping](appendix-a-requirements-mapping.md) · [B — Applicability](appendix-b-applicability.md)

## The books behind each chapter

| Book 01 chapter | Carried in depth by |
|---|---|
| [04 Identity transformation](04-identity-transformation.md) | [Book 02 — Identity & Directory](../b02-identity/index.md), [Book 03 — HR-Driven Identity](../b03-hr-identity/index.md) |
| [05 Policy transformation](05-policy-transformation.md), [07 Compute transformation](07-compute-transformation.md) | [Book 05 — Devices & Endpoints](../b05-devices/index.md), [Book 06 — Data Platform](../b06-data-platform/index.md) |
| [06 Network services](06-network-services.md) | [Book 08 — DNS, DHCP & IPAM](../b08-ddi/index.md), [Book 09 — Network & Transport](../b09-network/index.md) |
| [08 The access plane](08-access-plane.md) | [Book 04 — Access & Privilege](../b04-access/index.md), [Book 07 — PKI & Certificates](../b07-pki/index.md) |

## Reading paths

- **Executives (20 minutes):** Chapters 01, 02 and 09, or the 15-minute presentation.
- **Architects:** Chapters 01–08, then 12.
- **Program managers:** Chapters 09–12, with Appendix A.
- **New to the workbook:** this book first, then the book for your part of the estate.

## Where this book sits in the workbook

This is Book 01 of the [Federal Modernization Workbook](../index.md), and its overview. The other published books each take one part of the arc and carry it in depth; see the table above.

{{< include ../b00-orientation/_implementation-conventions.md >}}

## Chapters

::: {#chapters}
:::

<!-- revisions:start: generated by scripts/generate_revisions.py from data/editions.yml; edit those, not this section -->

## Version and revision history {#version-history}

**Version 2.5**, in [edition 2026.12.4](../../about/archive.md#edition-2026-12-4) (December 10, 2026). Every edition is kept on the [Archive](../../about/archive.md) page; every change between editions is in the [commit history](https://github.com/WhalerMike/modernization-workbook/commits/main/docs/books/b01-transformation-arc).

| Version | Edition | Date | Changes |
|---|---|---|---|
| 2.5 | [2026.12.4](../../about/archive.md#edition-2026-12-4) | 2026-12-10 | Re-record the five decks that still said MSO365MT ([#1003](https://github.com/WhalerMike/modernization-workbook/pull/1003)); Record edition 2026.12.3: ZTA and Book 11 decks re-recorded, zta-results -Detail ([#1004](https://github.com/WhalerMike/modernization-workbook/pull/1004)) |
| 2.4 | [2026.12.3](../../about/archive.md#edition-2026-12-3) | 2026-12-10 | Record edition 2026.12.2: the 8 re-recorded decks ([#988](https://github.com/WhalerMike/modernization-workbook/pull/988)) |
| 2.3 | [2026.12.2](../../about/archive.md#edition-2026-12-2) | 2026-12-06 | Record edition 2026.12.1: every deck with a video, and the narration audio on a companion Release ([#986](https://github.com/WhalerMike/modernization-workbook/pull/986)) |
| 2.2 | [2026.12.1](../../about/archive.md#edition-2026-12-1) | 2026-12-06 | Record edition 2026.12: 42 re-recorded decks, every published deck and the Word editions ([#983](https://github.com/WhalerMike/modernization-workbook/pull/983)) |
| 2.1 | [2026.12](../../about/archive.md#edition-2026-12) | 2026-12-05 | Record Release 2.0 (edition 2026.11.5, the baseline) ([#494](https://github.com/WhalerMike/modernization-workbook/pull/494)); Learn gaps, Books 00, 01, 09 and 14: citations, additions and an AD forest recovery runbook ([#543](https://github.com/WhalerMike/modernization-workbook/pull/543)); Zero Trust closure, Phase 1: conventions (Book 00 Appendix D), Book 11 closure method, coverage tracker ([#555](https://github.com/WhalerMike/modernization-workbook/pull/555)); Windows Server 2025 retirements: one status table, dMSA requirements, coexistence ([#618](https://github.com/WhalerMike/modernization-workbook/pull/618)); GCC Moderate only: remove GCC High and DoD (books-a) ([#616](https://github.com/WhalerMike/modernization-workbook/pull/616)); Commercial Azure and PIV only: remove Azure Government and CAC (rest) ([#625](https://github.com/WhalerMike/modernization-workbook/pull/625)); Commercial Azure and PIV only: remove Azure Government and CAC (books) ([#624](https://github.com/WhalerMike/modernization-workbook/pull/624)); Deck pass 3: books (GCC Moderate and commercial Azure only) ([#630](https://github.com/WhalerMike/modernization-workbook/pull/630)); and 8 more ([all changes](https://github.com/WhalerMike/modernization-workbook/compare/edition-2026.11.5...edition-2026.12)) |
| 2.0 | [2026.11.5](../../about/archive.md#edition-2026-11-5) | 2026-11-08 | Release 2.0, the baseline: checked against every other book; Draft becomes Baseline; Edition 2026.11.4: record the edition and point deck links at it ([#362](https://github.com/WhalerMike/modernization-workbook/pull/362)); Book 01: fix confirmed crosswalk errors (appendix A rows, Ch 05, 07, 08, 09, 10, 11, 12) ([#376](https://github.com/WhalerMike/modernization-workbook/pull/376)); Book 01: resolve inconsistency findings (14 fixed, 4 held for decision) ([#424](https://github.com/WhalerMike/modernization-workbook/pull/424)); Books 00-03: decision fixes (AU naming, tiers, durations, drift ceilings, figures, ownership) ([#452](https://github.com/WhalerMike/modernization-workbook/pull/452)); Claim language: supports, not satisfies (rule, check, first sweep) ([#474](https://github.com/WhalerMike/modernization-workbook/pull/474)); Consistency read A (Books 00-04): risk-tier notation, memberOf, emergency accounts ([#482](https://github.com/WhalerMike/modernization-workbook/pull/482)); Decisions of Nov 8, items 1-9 (Books 00-08) ([#486](https://github.com/WhalerMike/modernization-workbook/pull/486)); and 2 more ([all changes](https://github.com/WhalerMike/modernization-workbook/compare/edition-2026.11.4...edition-2026.11.5)) |
| 1.4 | [2026.11.4](../../about/archive.md#edition-2026-11-4) | 2026-11-05 | Sweep stale wording, and link sources on every deck ([#361](https://github.com/WhalerMike/modernization-workbook/pull/361)) |
| 1.3 | [2026.11.3](../../about/archive.md#edition-2026-11-3) | 2026-11-05 | Book decks: narration names the book or the original source, and 68 videos re-exported ([#344](https://github.com/WhalerMike/modernization-workbook/pull/344)); Windows Server standard across the books, guide, Arc policy and endpoint plan ([#353](https://github.com/WhalerMike/modernization-workbook/pull/353)); Decks and narration: the Windows Server standard in ten decks ([#355](https://github.com/WhalerMike/modernization-workbook/pull/355)) |
| 1.2 | [2026.11.1](../../about/archive.md#edition-2026-11-1) | 2026-11-01 | Edition 2026.11: record the edition, and publish the four gate-level decks and videos ([#282](https://github.com/WhalerMike/modernization-workbook/pull/282)) |
| 1.1 | [2026.11](../../about/archive.md#edition-2026-11) | 2026-11-01 | Move the decks and narration audio out of git, onto edition 2026.10 ([#260](https://github.com/WhalerMike/modernization-workbook/pull/260)) |
| 1.0 | [2026.10](../../about/archive.md#edition-2026-10) | 2026-10-31 | First edition (20 merged changes since the book began) |

: Versions of this book, newest first {.striped .hover}

<!-- revisions:end -->
