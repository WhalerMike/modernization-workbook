---
title: "Book 10 — Cloud Boundary & Landing Zone"
subtitle: "Why the authorization boundary, not the product catalog, decides what an agency can use: what changed at FedRAMP, what GCC leaves out, how the landing zone makes the boundary concrete, who owns it, and how to compensate and evidence it"
description: "Book 10 of the Federal Modernization Workbook: the invisible boundary, FedRAMP's 2026 rules, GCC and the commercial feature gap, the landing zone, IPAM and network as code, the front door, who owns the boundary, in-boundary equivalents and documented exceptions, alternative collaboration paths, and evidencing the boundary in the authorization package."
doc-type: section-landing
audience: [Executive, Technical, Customer]
family: b10-cloud-boundary
book: B10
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

# Book 10 — Cloud Boundary & Landing Zone: What the Boundary Lets You Use {.unnumbered}

::: {.callout-important appearance="default"}
## Status — baseline book
This book is part of Release 2.0, the workbook's baseline edition: it is complete, checked against every other book and approved by the workbook's editor, and later changes are tracked against Release 2.0. Baseline is not a claim of independent peer review ([Status labels](../../about/sources-and-verification.md#status-labels)). This book replaces the workbook's Boundary Impact Model, the cloud boundary case studies, the FedRAMP 20x feature-gap whitepaper, the Google Workspace collaboration path, the cloud modernization spec and the platform host's Git server interface paper. Every external claim was checked against a primary source from October 20, 2026 and carries a footnote with its date. The earlier pages are kept in the repository's [`archive/b10-cloud-boundary/`](https://github.com/WhalerMike/modernization-workbook/tree/main/archive/b10-cloud-boundary) folder, and their old addresses forward to the chapters that replaced them.
:::

::: {.callout-tip}
## Download and present
**[b10-cloud-boundary-bundle.docx](../../../downloads/b10-cloud-boundary-bundle.docx)**: the whole book as one Word document, regenerated on every site deploy.

**15-minute presentation (about 14 minutes narrated)**: the Why / What / Who / How deck is on the [Presentations](../../presentations/index.md#book-10) page.

**Executive briefing (about 30 minutes live, 22 narrated)**: for authorizing officials and ISSOs, on the [Presentations](../../presentations/index.md#executive-b10) page.

**Technical deep dive (about 50 minutes live, 20 narrated)**: the boundary and the 2026 FedRAMP rules, GCC and the feature gap, the landing zone, IPAM as code and the front door, and the authorization package, in modules on the [Presentations](../../presentations/index.md#technical-b10) page.
:::

A cloud product's feature list describes the commercial service. What an agency can actually use is decided by three separate checks, each with its own owner. First, the provider documents, feature by feature, what its government cloud environment leaves out: Microsoft's network connectivity reporting in the Microsoft 365 admin center, for example, supports commercial tenants and not GCC Moderate.[^c00-netconn] Second, FedRAMP certifies a named cloud service offering at a Certification Class, and the provider's assessment scope says what that certification covers; Microsoft 365 GCC, for example, is listed as FedRAMP Certified at Class D.[^c00-marketplace] Third, the agency authorizes its own system: FedRAMP says each agency "still authorizes its own federal information systems."[^c00-fedramp-use] A feature can pass one check and fail another, so none of them stands in for the other two. The book's worked case is Microsoft 365 GCC and commercial Azure, where Microsoft lists each security feature as generally available, in preview or not available.[^c00-azfeature] Much of what these checks remove is invisible. A feature that isn't offered in a government cloud rarely announces itself; a design simply depends on it, and the gap surfaces later as missing data or a capability that never arrives. FedRAMP's 2026 rules changed the vocabulary (services are certified in Classes A through D, and "the boundary" is now a set of scope rules rather than a drawn shape) and gave agencies more to ask a provider for. The landing zone is where the boundary becomes concrete, in management groups, subscriptions, policy, address authority and the front door every change passes through. When a capability is outside the boundary, an agency has three responses: compensate in-boundary, use a documented exception, or choose an alternative path, and in every case evidence the choice in its own authorization package. Going without the capability is also a legitimate outcome when someone decides it and records it.

## Why, what, who, how

| | Question | Chapters |
|---|---|---|
| **Why** | Why does the boundary decide what you can use, and why is so much of it invisible? | [01](01-why-the-boundary-decides.md), [02](02-the-invisible-boundary.md) |
| **What** | What changed at FedRAMP, what GCC leaves out, and how the landing zone, IPAM, network as code and the front door make the boundary concrete | [03](03-what-changed-at-fedramp.md), [04](04-gcc-and-the-feature-gap.md), [05](05-the-landing-zone.md), [06](06-ipam-and-network-as-code.md), [07](07-the-front-door.md) |
| **Who** | Who owns the boundary, and who decides inside it | [08](08-who-owns-the-boundary.md) |
| **How** | Compensate or take a documented exception, choose an alternative path when that's the honest answer, and evidence the boundary in the authorization package | [09](09-equivalents-and-exceptions.md), [10](10-alternative-collaboration-paths.md), [11](11-the-authorization-package.md) |

Appendices: [A — What to ask a cloud provider for](appendix-a-what-to-ask-for.md) · [B — Platform host interface reference](appendix-b-platform-host-interfaces.md)

## Reading paths

- **Executives (20 minutes):** Chapters 01, 04 and 08, or the 15-minute presentation.
- **Architects:** Chapters 01–07, then 09.
- **Authorizing officials and ISSOs:** Chapters 02, 03, 08, 09 and 11, with Appendix A.
- **Cloud platform engineers:** Chapters 05–07, with Appendix B.

## Where this book sits in the workbook

This is Book 10 of the [Federal Modernization Workbook](../index.md). [Book 08 — DNS, DHCP & IPAM](../b08-ddi/index.md) owns the name and address layer the landing zone depends on, and [Book 09 — Network & Transport](../b09-network/index.md) the TIC 3.0 and transport decisions at its edge. [Book 04 — Access & Privilege](../b04-access/index.md) carries Conditional Access, and [Book 01, Chapter 03](../b01-transformation-arc/03-platform-foundation.md) the platform host whose interfaces Appendix B lists. For control-level depth, the Federal Compliance volumes on the [cloud landing zone](https://github.com/WhalerMike/modernization-workbook/blob/main/docs/compliance/Vol_I_Book_01_Cloud_Landing_Zone_IPAM_FedRAMP.md), [landing zone and network as code](https://github.com/WhalerMike/modernization-workbook/blob/main/docs/compliance/Vol_VI_Book_01_Landing_Zone_Network_as_Code.md) and [the landing zone front door](https://github.com/WhalerMike/modernization-workbook/blob/main/docs/compliance/Vol_IX_Book_02_Landing_Zone_Front_Door.md) remain in the repository.

{{< include ../b00-orientation/_implementation-conventions.md >}}

## Chapters

::: {#chapters}
:::

<!-- revisions:start: generated by scripts/generate_revisions.py from data/editions.yml; edit those, not this section -->

## Version and revision history {#version-history}

**Version 2.5**, in [edition 2026.12.4](../../about/archive.md#edition-2026-12-4) (December 10, 2026). Every edition is kept on the [Archive](../../about/archive.md) page; every change between editions is in the [commit history](https://github.com/WhalerMike/modernization-workbook/commits/main/docs/books/b10-cloud-boundary).

| Version | Edition | Date | Changes |
|---|---|---|---|
| 2.5 | [2026.12.4](../../about/archive.md#edition-2026-12-4) | 2026-12-10 | Re-record the five decks that still said MSO365MT ([#1003](https://github.com/WhalerMike/modernization-workbook/pull/1003)); Book 10: GCC relies on both Azure Government and Azure Commercial ([#1005](https://github.com/WhalerMike/modernization-workbook/pull/1005)); Record edition 2026.12.3: ZTA and Book 11 decks re-recorded, zta-results -Detail ([#1004](https://github.com/WhalerMike/modernization-workbook/pull/1004)) |
| 2.4 | [2026.12.3](../../about/archive.md#edition-2026-12-3) | 2026-12-10 | Record edition 2026.12.2: the 8 re-recorded decks ([#988](https://github.com/WhalerMike/modernization-workbook/pull/988)) |
| 2.3 | [2026.12.2](../../about/archive.md#edition-2026-12-2) | 2026-12-06 | Record edition 2026.12.1: every deck with a video, and the narration audio on a companion Release ([#986](https://github.com/WhalerMike/modernization-workbook/pull/986)) |
| 2.2 | [2026.12.1](../../about/archive.md#edition-2026-12-1) | 2026-12-06 | Record edition 2026.12: 42 re-recorded decks, every published deck and the Word editions ([#983](https://github.com/WhalerMike/modernization-workbook/pull/983)) |
| 2.1 | [2026.12](../../about/archive.md#edition-2026-12) | 2026-12-05 | Record Release 2.0 (edition 2026.11.5, the baseline) ([#494](https://github.com/WhalerMike/modernization-workbook/pull/494)); Held items after the baseline: Books 03, 04, 05, 08 and 10 ([#495](https://github.com/WhalerMike/modernization-workbook/pull/495)); Source watch 2026-11-09: Books 10-19 (issue #499) ([#503](https://github.com/WhalerMike/modernization-workbook/pull/503)); Deck pass (books): decks match their pages after the Nov 9 PRs ([#524](https://github.com/WhalerMike/modernization-workbook/pull/524)); Deck pass videos: captions, chapters and durations for the re-recorded decks ([#545](https://github.com/WhalerMike/modernization-workbook/pull/545)); Global Secure Access in Books 09 and 10, and Entra data residency in Book 14 Ch08 ([#547](https://github.com/WhalerMike/modernization-workbook/pull/547)); Zero Trust closure, Phase 1: conventions (Book 00 Appendix D), Book 11 closure method, coverage tracker ([#555](https://github.com/WhalerMike/modernization-workbook/pull/555)); ZTA closure: Books 15, 09, 10 (B15-01, B15-02, B09-01, B10-01; CM-01, CM-10, CM-11 parts) ([#563](https://github.com/WhalerMike/modernization-workbook/pull/563)); and 26 more ([all changes](https://github.com/WhalerMike/modernization-workbook/compare/edition-2026.11.5...edition-2026.12)) |
| 2.0 | [2026.11.5](../../about/archive.md#edition-2026-11-5) | 2026-11-08 | Release 2.0, the baseline: checked against every other book; Draft becomes Baseline; Edition 2026.11.4: record the edition and point deck links at it ([#362](https://github.com/WhalerMike/modernization-workbook/pull/362)); Book 10: fix confirmed crosswalk errors (GCC example counts, egress allowlist, POA&M vs exception, table description) ([#399](https://github.com/WhalerMike/modernization-workbook/pull/399)); Book 10: make chapter terms, cites and Rev5 dates agree (inconsistency wave) ([#432](https://github.com/WhalerMike/modernization-workbook/pull/432)); Decisions pass, Books 05-12: apply Mike's calls and take-the-recommendation items ([#453](https://github.com/WhalerMike/modernization-workbook/pull/453)); Claim language: supports, not satisfies (rule, check, first sweep) ([#474](https://github.com/WhalerMike/modernization-workbook/pull/474)); Decisions 10-27 (Nov 8): Books 10-19, guides, training, help desk guide ([#487](https://github.com/WhalerMike/modernization-workbook/pull/487)); Decks: supports, not satisfies (wording, narration, re-rendered videos) ([#489](https://github.com/WhalerMike/modernization-workbook/pull/489)); and 1 more ([all changes](https://github.com/WhalerMike/modernization-workbook/compare/edition-2026.11.4...edition-2026.11.5)) |
| 1.4 | [2026.11.4](../../about/archive.md#edition-2026-11-4) | 2026-11-05 | Sweep stale wording, and link sources on every deck ([#361](https://github.com/WhalerMike/modernization-workbook/pull/361)) |
| 1.3 | [2026.11.3](../../about/archive.md#edition-2026-11-3) | 2026-11-05 | Book decks: narration names the book or the original source, and 68 videos re-exported ([#344](https://github.com/WhalerMike/modernization-workbook/pull/344)) |
| 1.2 | [2026.11.1](../../about/archive.md#edition-2026-11-1) | 2026-11-01 | Edition 2026.11: record the edition, and publish the four gate-level decks and videos ([#282](https://github.com/WhalerMike/modernization-workbook/pull/282)) |
| 1.1 | [2026.11](../../about/archive.md#edition-2026-11) | 2026-11-01 | Move the decks and narration audio out of git, onto edition 2026.10 ([#260](https://github.com/WhalerMike/modernization-workbook/pull/260)); Retire Research: move each page to a home by type (guides, training, reference, evaluations, explainers) ([#269](https://github.com/WhalerMike/modernization-workbook/pull/269)); Content rules: one home per type, and the federal layers every guide carries ([#271](https://github.com/WhalerMike/modernization-workbook/pull/271)) |
| 1.0 | [2026.10](../../about/archive.md#edition-2026-10) | 2026-10-31 | First edition (17 merged changes since the book began) |

: Versions of this book, newest first {.striped .hover}

<!-- revisions:end -->

[^c00-netconn]: Microsoft Learn, "Network connectivity in the Microsoft 365 Admin Center," <https://learn.microsoft.com/en-us/microsoft-365/enterprise/office-365-network-mac-perf-overview?view=o365-worldwide> (accessed Oct 21, 2026).
[^c00-marketplace]: FedRAMP Marketplace product data, <https://www.fedramp.gov/marketplace/products.json>, `last_change` 2026-10-21T16:12:00Z (accessed Oct 21, 2026). Listing MSO365MT, "Microsoft 365 Government Community Cloud & Supporting Services": `status` FedRAMP Certified, `cert_class` Class C. Re-read Dec 10, 2026 (`last_change` 2026-12-10T05:01:55Z): MSO365MT no longer listed; listing MSO365MTA, the same offering name: `status` FedRAMP Certified, `cert_class` Class D, `cert_date` 2026-10-19.
[^c00-fedramp-use]: FedRAMP, "Using a FedRAMP Certified Cloud Service," *FedRAMP Consolidated Rules for 2026*, <https://www.fedramp.gov/2026/agencies/use/> (accessed Oct 21, 2026).
[^c00-azfeature]: Microsoft Learn, "Cloud feature availability for US Government customers," <https://learn.microsoft.com/azure/security/fundamentals/feature-availability> (accessed Oct 21, 2026).
