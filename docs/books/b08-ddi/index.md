---
title: "Book 08 — DNS, DHCP & IPAM"
subtitle: "Governing DNS, DHCP and IPAM as the hybrid multi-cloud control plane: why DNS is now the control plane, what has to change, who owns it, and how to migrate and run it"
description: "Book 08 of the Federal Modernization Workbook: why DNS is now the control plane, split-brain DNS, federal requirements, the Active Directory DNS departure, edge interception and encrypted DNS, DNS identity and DNSSEC, cloud private endpoints and IPAM, the reference architecture and its five critical decisions, who owns DNS, DHCP and IPAM, the migration sequence, operating the control plane, and platform selection, cost and residual risk."
doc-type: section-landing
audience: [Executive, Technical, Customer]
family: b08-ddi
book: B08
aliases:
  - /docs/whitepapers/next-generation-ddi.html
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

# Book 08 — DNS, DHCP & IPAM: The Hybrid Multi-Cloud Control Plane {.unnumbered}

::: {.callout-important appearance="default"}
## Status — baseline book
This book is part of Release 2.0, the workbook's baseline edition: it is complete, checked against every other book and approved by the workbook's editor, and later changes are tracked against Release 2.0. Baseline is not a claim of independent peer review ([Status labels](../../about/sources-and-verification.md#status-labels)). This book brings together the workbook's Next Generation DDI series, the Next Generation DNS whitepaper, the DNS Modernization Guide and the DNS record-type reference. Every external claim was first checked against a primary source on October 20, 2026 and carries a footnote; later additions and checks are dated in the footnotes. The earlier pages are kept in the repository's [`archive/b08-ddi/`](https://github.com/WhalerMike/modernization-workbook/tree/main/archive/b08-ddi) folder, and their old addresses forward to the chapters that replaced them.
:::

::: {.callout-tip}
## Download and present
**[b08-ddi-bundle.docx](../../../downloads/b08-ddi-bundle.docx)**: the whole book as one Word document, regenerated on every site deploy.

**15-minute presentation (about 13 minutes narrated)**: the Why / What / Who / How deck and its narrated, self-running edition, with built-in captions, are on the [Presentations](../../presentations/index.md#book-08) page.

**Technical deep dive (about 50 minutes live, 22 narrated)**: the AD DNS departure, DNSSEC, private endpoints and IPAM and the migration sequence, in modules on the [Presentations](../../presentations/index.md#technical-b08) page.

**Executive briefing (about 30 minutes live, 14 narrated)**: for the CIO, CISO and infrastructure lead: DNS as the control plane, encrypted and protective DNS, leaving AD DNS, the platform and source-of-truth decision, who decides what and retiring AD DNS through gates, with each decision's owner and timing, on the [Presentations](../../presentations/index.md#executive-b08) page.

**Under review**: a vendor-neutral briefing, [What a Federal DDI Platform Must Do](../explainers/ddi-platform-requirements.md), and a product deep dive, [Infoblox DDI for Federal Agencies](../../evaluations/infoblox-ddi-federal.md), and an implementation guide, [Implementing Book 08 on Infoblox NIOS](../guides/infoblox-nios-implementation.md).
:::

DNS was designed to answer one question: what is the address for this name? In a hybrid multi-cloud agency it now does far more. It publishes private endpoints, selects SaaS front doors, enforces security policy, anchors certificate validation and defines the application surface that Zero Trust policy is written against. Most agencies still run it as a commodity utility spread across independent platforms: Active Directory DNS or an on-premises DDI grid, AWS Route 53, Azure DNS, Google Cloud DNS, Oracle Cloud Infrastructure DNS and VMware NSX. The result is split-brain DNS that breaks private connectivity, certificate trust and Layer 7 policy at once, and that shows up as certificate errors and access denials rather than DNS errors. This book makes the case for one authoritative DDI policy plane, and walks through who owns it, how to get there and how to run it.

## Why, what, who, how

![The book's four questions and the chapters that answer each.](../../images/diagrams/b08-ddi/art/series-00-reading-path.png){fig-alt="The book in four questions. Why, the problem: Chapters 01 DNS is the control plane, 02 split-brain DNS and 03 federal requirements. What, the hard parts and the answer: Chapters 04 leaving AD DNS, 05 edge interception, 06 DNS identity and DNSSEC, 07 private endpoints and IPAM, and 08 reference architecture. Who, the owners: Chapter 09 who owns DNS, DHCP and IPAM. How, running it: Chapters 10 migration sequence, 11 operating the plane, and 12 selection, cost and risk."}

| | Question | Chapters |
|---|---|---|
| **Why** | Why is DNS now the control plane, why does split-brain DNS follow, and what do federal requirements demand? | [01](01-dns-is-the-control-plane.md), [02](02-split-brain-dns.md), [03](03-federal-requirements.md) |
| **What** | What the hard surfaces are, from AD DNS to cloud private endpoints, and what architecture answers them | [04](04-active-directory-dns-departure.md), [05](05-edge-interception-and-bypass.md), [06](06-dns-identity-and-dnssec.md), [07](07-cloud-private-endpoints-and-ipam.md), [08](08-reference-architecture.md) |
| **Who** | Who decides and who does the work for DNS, DHCP and IPAM | [09](09-who-owns-dns.md) |
| **How** | Migrate in six phases, operate and evidence the control plane, and choose a platform knowing the cost and residual risk | [10](10-migration-sequence.md), [11](11-operating-the-control-plane.md), [12](12-selection-cost-and-residual-risk.md) |

Appendices: [A — DNS record types and ecosystem integrations](appendix-a-dns-record-types.md) · [B — Requirements mapping and sources](appendix-b-requirements-mapping.md) · [C — Applicability](appendix-c-applicability.md)

Start with [Appendix C](appendix-c-applicability.md) if you work in a FedRAMP High or air-gapped environment. It sets out which statements in the chapters change at higher impact levels.

## The canonical sequence

Every chapter aligns to one sequence. It is the order in which the work is done, and the order in which evidence accumulates:

**Inventory → Coexist → Migrate authority → Federate clouds → Decommission AD DNS and DHCP → Harden and evidence**

Five configuration decisions carry most of the risk along the way. [Chapter 08](08-reference-architecture.md) recommends a choice for each, with its reasons, and the agency's choice is checked in [Chapter 11](11-operating-the-control-plane.md):

| Decision | Recommended in | Phase |
|----|----|----|
| 1. redirect-dns targets a network-addressable agency resolver | Ch 05, Ch 08 | Migrate authority |
| 2. The agency resolver is the first hop; other resolvers are its forwarders | Ch 05, Ch 08 | Migrate authority |
| 3. The policy plane holds every per-cloud conditional forwarding rule | Ch 07, Ch 08 | Federate clouds |
| 4. AD DNS is inventoried before any domain controller goes; locator records move last | Ch 04, Ch 08, Ch 10 | Inventory, Decommission |
| 5. OCSP and CRL endpoints resolve from every origin | Ch 06, Ch 08 | Federate clouds, Harden |

## Reading paths

- **Executives (20 minutes):** Chapters 01, 03, 08 and 09, or the 15-minute presentation.
- **Enterprise and network architects:** Chapters 01, 02, 07, 08, then 10.
- **Identity architects:** Chapters 04 and 06, then 10.
- **Network and security engineers:** Chapters 05, 06, 07 and 10, with Appendix A at hand.
- **Program managers:** Chapters 01, 09, 10 and 12.
- **FedRAMP High or air-gapped readers:** Appendix C, then Chapters 03, 05, 07 and 11.

## Where this book sits in the workbook

This is Book 08 of the [Federal Modernization Workbook](../index.md). [Book 02 — Identity & Directory](../b02-identity/04-the-hidden-migration-surface.md) finds DNS, DHCP and IPAM among the hidden dependencies on Active Directory. [Book 05 — Devices & Endpoints](../b05-devices/index.md) moves the clients whose resolver settings change here, and [Book 07 — PKI & Certificates](../b07-pki/index.md) depends on the revocation endpoints this book keeps resolvable. For the implementation and control-closure detail, see the Federal Compliance volume on [Multi-Cloud DDI automation](https://github.com/WhalerMike/modernization-workbook/blob/main/docs/compliance/Vol_VIII_Book_00_DDI_Automation_Overview.md) and the [landing zone and IPAM](https://github.com/WhalerMike/modernization-workbook/blob/main/docs/compliance/Vol_I_Book_01_Cloud_Landing_Zone_IPAM_FedRAMP.md) book; for the services view inside the wider program, see [Book 01, Chapter 06](../b01-transformation-arc/06-network-services.md).

Platform-specific examples are illustrative; evaluate every option against the architectural requirement of a single authoritative policy plane. Footnotes cite primary sources (federal documents, IETF standards and the cloud providers' own documentation) wherever one exists; the few third-party sources are labeled as such, and [Appendix B](appendix-b-requirements-mapping.md) lists both groups separately.

{{< include ../b00-orientation/_implementation-conventions.md >}}

## Chapters

::: {#chapters}
:::

<!-- revisions:start: generated by scripts/generate_revisions.py from data/editions.yml; edit those, not this section -->

## Version and revision history {#version-history}

**Version 2.5**, in [edition 2026.12.4](../../about/archive.md#edition-2026-12-4) (December 10, 2026). Every edition is kept on the [Archive](../../about/archive.md) page; every change between editions is in the [commit history](https://github.com/WhalerMike/modernization-workbook/commits/main/docs/books/b08-ddi).

| Version | Edition | Date | Changes |
|---|---|---|---|
| 2.5 | [2026.12.4](../../about/archive.md#edition-2026-12-4) | 2026-12-10 | Re-record the five decks that still said MSO365MT ([#1003](https://github.com/WhalerMike/modernization-workbook/pull/1003)); Record edition 2026.12.3: ZTA and Book 11 decks re-recorded, zta-results -Detail ([#1004](https://github.com/WhalerMike/modernization-workbook/pull/1004)) |
| 2.4 | [2026.12.3](../../about/archive.md#edition-2026-12-3) | 2026-12-10 | Record edition 2026.12.2: the 8 re-recorded decks ([#988](https://github.com/WhalerMike/modernization-workbook/pull/988)) |
| 2.3 | [2026.12.2](../../about/archive.md#edition-2026-12-2) | 2026-12-06 | Record edition 2026.12.1: every deck with a video, and the narration audio on a companion Release ([#986](https://github.com/WhalerMike/modernization-workbook/pull/986)) |
| 2.2 | [2026.12.1](../../about/archive.md#edition-2026-12-1) | 2026-12-06 | Record edition 2026.12: 42 re-recorded decks, every published deck and the Word editions ([#983](https://github.com/WhalerMike/modernization-workbook/pull/983)) |
| 2.1 | [2026.12](../../about/archive.md#edition-2026-12) | 2026-12-05 | Record Release 2.0 (edition 2026.11.5, the baseline) ([#494](https://github.com/WhalerMike/modernization-workbook/pull/494)); Held items after the baseline: Books 03, 04, 05, 08 and 10 ([#495](https://github.com/WhalerMike/modernization-workbook/pull/495)); Source watch 2026-11-09: b06-09 ([#500](https://github.com/WhalerMike/modernization-workbook/pull/500)); Source watch 2026-11-02: Books 00-11 ([#506](https://github.com/WhalerMike/modernization-workbook/pull/506)); Source watch 2026-11-02: Books 12-19 and the rest ([#509](https://github.com/WhalerMike/modernization-workbook/pull/509)); Zero Trust closure, Phase 1: conventions (Book 00 Appendix D), Book 11 closure method, coverage tracker ([#555](https://github.com/WhalerMike/modernization-workbook/pull/555)); ZTA closure: Books 02, 07, 08, 17 (B02-01, B02-02, B07-01, B08-01, B17-01, CM-03/05/07 parts) ([#561](https://github.com/WhalerMike/modernization-workbook/pull/561)); ZTA closure, Phase 4: Books 07, 08, 09 and 10 procedure sections (G-01..G-08) and guide cross-links ([#574](https://github.com/WhalerMike/modernization-workbook/pull/574)); and 21 more ([all changes](https://github.com/WhalerMike/modernization-workbook/compare/edition-2026.11.5...edition-2026.12)) |
| 2.0 | [2026.11.5](../../about/archive.md#edition-2026-11-5) | 2026-11-08 | Release 2.0, the baseline: checked against every other book; Draft becomes Baseline; Edition 2026.11.4: record the edition and point deck links at it ([#362](https://github.com/WhalerMike/modernization-workbook/pull/362)); Book 08: fix confirmed crosswalk errors (Protective DNS timing, DC DNS role, locator records, DoH, ownership, sources) ([#387](https://github.com/WhalerMike/modernization-workbook/pull/387)); Figures, kit and config: Entra Domain Services diagram, CLM figure, Book 17 figures, hcm-entra slots 4-6, NPI apply hash and operator ([#418](https://github.com/WhalerMike/modernization-workbook/pull/418)); Book 08: fix inconsistency findings (sources, should/must, rollback, GCC-Moderate, Oracle, certification wording) ([#430](https://github.com/WhalerMike/modernization-workbook/pull/430)); Decisions pass, Books 05-12: apply Mike's calls and take-the-recommendation items ([#453](https://github.com/WhalerMike/modernization-workbook/pull/453)); Nov 8 fixes: Start Here about 7 minutes; BOD 25-01 reporting methods per CISA; EO 14144 4(c) in Book 08; SP access review stage ([#466](https://github.com/WhalerMike/modernization-workbook/pull/466)); Claim language: supports, not satisfies (rule, check, first sweep) ([#474](https://github.com/WhalerMike/modernization-workbook/pull/474)); and 1 more ([all changes](https://github.com/WhalerMike/modernization-workbook/compare/edition-2026.11.4...edition-2026.11.5)) |
| 1.4 | [2026.11.4](../../about/archive.md#edition-2026-11-4) | 2026-11-05 | Sweep stale wording, and link sources on every deck ([#361](https://github.com/WhalerMike/modernization-workbook/pull/361)) |
| 1.3 | [2026.11.3](../../about/archive.md#edition-2026-11-3) | 2026-11-05 | Book decks: narration names the book or the original source, and 68 videos re-exported ([#344](https://github.com/WhalerMike/modernization-workbook/pull/344)) |
| 1.2 | [2026.11.1](../../about/archive.md#edition-2026-11-1) | 2026-11-01 | Edition 2026.11: record the edition, and publish the four gate-level decks and videos ([#282](https://github.com/WhalerMike/modernization-workbook/pull/282)) |
| 1.1 | [2026.11](../../about/archive.md#edition-2026-11) | 2026-11-01 | Move the decks and narration audio out of git, onto edition 2026.10 ([#260](https://github.com/WhalerMike/modernization-workbook/pull/260)); Cloud DNS research page: add Oracle Cloud, close the GovCloud query-logging item ([#262](https://github.com/WhalerMike/modernization-workbook/pull/262)); Retire Research: move each page to a home by type (guides, training, reference, evaluations, explainers) ([#269](https://github.com/WhalerMike/modernization-workbook/pull/269)); Content rules: one home per type, and the federal layers every guide carries ([#271](https://github.com/WhalerMike/modernization-workbook/pull/271)) |
| 1.0 | [2026.10](../../about/archive.md#edition-2026-10) | 2026-10-31 | First edition (23 merged changes since the book began) |

: Versions of this book, newest first {.striped .hover}

<!-- revisions:end -->
