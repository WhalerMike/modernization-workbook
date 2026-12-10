---
title: "Book 09 — Network & Transport"
subtitle: "Transport is a physics decision; control is a compliance decision: why physics decides the architecture, what TIC 3.0 and the network control plane require, who owns the network, and how to move branches without a compliance regression"
description: "Book 09 of the Federal Modernization Workbook: the speed-of-light floor, transport versus control, what TIC 3.0 and M-26-14 actually require, logical centralization and token-based security, SD-WAN and SASE, legacy protocols on re-routed paths, 802.1X and RADIUS, the reference architecture, who owns the network, the long interim, field-office WAN transformation, Microsoft 365 traffic, and sequencing, cost and evidence."
doc-type: section-landing
audience: [Executive, Technical, Customer]
family: b09-network
book: B09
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

# Book 09 — Network & Transport: Physics, Control and the Order of Operations {.unnumbered}

::: {.callout-important appearance="default"}
## Status — baseline book
This book is part of Release 2.0, the workbook's baseline edition: it is complete, checked against every other book and approved by the workbook's editor, and later changes are tracked against Release 2.0. Baseline is not a claim of independent peer review ([Status labels](../../about/sources-and-verification.md#status-labels)). This book brings together the workbook's *Physics of a Single Source of Truth* series, the branch-networking whitepapers (*The Branch Edge Gap*, *The Long Interim*, *SD-WAN vs. DIA Under TIC 3.0*, *Network Transport and Governance*, and the field-office WAN paper), the Microsoft 365 Optimize exemption instruments, and the short SD-WAN, SASE and RADIUS pages. Every external claim was checked against a primary source starting October 20, 2026, with later additions dated in their footnotes, and carries a footnote; third-party sources are labeled as such. The earlier pages are kept in the repository's [`archive/b09-network/`](https://github.com/WhalerMike/modernization-workbook/tree/main/archive/b09-network) folder, and their old addresses forward to the chapters that replaced them.
:::

::: {.callout-tip}
## Download and present
**[b09-network-bundle.docx](../../../downloads/b09-network-bundle.docx)**: the whole book as one Word document, regenerated on every site deploy.

**15-minute presentation (about 13 minutes narrated)**: the Why / What / Who / How deck and its narrated, self-running edition, with built-in captions, are on the [Presentations](../../presentations/index.md#book-09) page.

**Executive briefing (about 30 minutes live, 22 narrated)**: the decisions, their owners and timing, on the [Presentations](../../presentations/index.md#executive-b09) page.

**Technical deep dive (about 50 minutes live, 19 narrated)**: TIC 3.0 in practice, SD-WAN and SASE, network access control after AD, and the reference architecture, in modules on the [Presentations](../../presentations/index.md#technical-b09) page.

**SD-WAN technical deep dive (about 50 minutes live, 18 narrated)**: transport physics, the branch edge and TIC 3.0, securing and governing the fabric, and the field-office transformation, on the [Presentations](../../presentations/index.md#technical-b09-sdwan) page.

**SD-WAN executive business case (about 7 minutes narrated)**: the field-office WAN case from Chapter 11, its cost, roadmap, gates and the decision to ask for, on the [Presentations](../../presentations/index.md#executive-b09-sdwan) page. Research under review: the [SD-WAN platform deep dive](../../evaluations/sdwan-platform-deep-dive.md) and the [Cisco Catalyst SD-WAN implementation guide](../guides/cisco-sdwan-implementation.md).
:::

Every other book in this workbook moves something: identities, devices, databases, certificates, names. This one is about the paths they move over, and the one constraint no product removes. Light in fiber covers about 200 kilometers per millisecond, and conversational voice leaves the network roughly 70 to 100 milliseconds one way. A field office that hairpins through a distant data center spends much of that on the detour, and a faster circuit doesn't straighten the path. So the architecture follows physics: centralize the source of truth logically, then need less global synchronization rather than trying to make it faster. The second idea is the book's spine: **transport is a physics decision; control is a compliance decision.** Direct internet access, MPLS, satellite and 5G are pipes that support one control family, telecommunications diversity (CP-8 and SC-47). The governor above them, SD-WAN and the security service edge enforcing TIC 3.0 policy, provides the protection controls, leaves the agency and its assessor to own what is left, and is itself attack surface. Done in the wrong order, lighting up fast connections before the governor is live, modernization becomes a compliance regression with better latency.

## Why, what, who, how

| | Question | Chapters |
|---|---|---|
| **Why** | Why does physics decide the architecture, and why are transport and control separate decisions? | [01](01-why-physics-decides-the-architecture.md), [02](02-transport-is-physics-control-is-compliance.md) |
| **What** | What federal policy actually requires, and what the target network looks like: centralization and tokens, SD-WAN and SASE, legacy protocols on new paths, network access control and the reference architecture | [03](03-what-tic-3-requires.md), [04](04-logical-centralization-and-token-security.md), [05](05-sd-wan-sase-and-governed-transport.md), [06](06-legacy-protocols-on-re-routed-paths.md), [07](07-network-access-control.md), [08](08-reference-architecture.md) |
| **Who** | Who decides and who does the work for the network and its transport | [09](09-who-owns-the-network.md) |
| **How** | Hold a safe posture through the long interim, transform a field-office WAN, handle Microsoft 365 traffic, and sequence, cost and evidence the change | [10](10-the-long-interim.md), [11](11-field-office-wan-transformation.md), [12](12-microsoft-365-traffic.md), [13](13-sequencing-cost-and-evidence.md) |

Appendices: [A — Optimize exemption decision instruments](appendix-a-optimize-exemption-instruments.md) · [B — Requirements mapping and sources](appendix-b-requirements-mapping.md) · [C — Glossary](appendix-c-glossary.md)

## Reading paths

- **Executives (20 minutes):** Chapters 01, 02 and 13, or the 15-minute presentation.
- **Network and security architects:** Chapters 01–08, then 13.
- **Authorizing officials and boundary owners:** Chapters 02, 03, 09 and 12, with Appendices A and B.
- **Program managers and acquisition:** Chapters 09, 10, 11 and 13.
- **Identity and endpoint engineers:** Chapters 04, 06 and 07.

## Where this book sits in the workbook

This is Book 09 of the [Federal Modernization Workbook](../index.md). [Book 08 — DNS, DHCP & IPAM](../b08-ddi/index.md) governs the name layer that SD-WAN interception and encrypted DNS touch ([Chapter 05](../b08-ddi/05-edge-interception-and-bypass.md)). [Book 07 — PKI & Certificates](../b07-pki/index.md) issues the certificates 802.1X depends on, and [Book 04 — Access & Privilege](../b04-access/index.md) turns network location into one signal among many. [Book 05 — Devices & Endpoints](../b05-devices/index.md) and [Book 06 — Data Platform](../b06-data-platform/index.md) carry the device and database work that moves over these paths. For control-level depth, the Federal Compliance volumes on [802.1X network access control](https://github.com/WhalerMike/modernization-workbook/blob/main/docs/compliance/Vol_I_Book_02_Network_Access_Control_802_1X.md), [network modernization](https://github.com/WhalerMike/modernization-workbook/blob/main/docs/compliance/Vol_I_Book_05_Network_Modernization.md) and [telecommunications modernization](https://github.com/WhalerMike/modernization-workbook/blob/main/docs/compliance/Vol_I_Book_06_Federal_Telecommunications_Modernization.md) remain in the repository.

{{< include ../b00-orientation/_implementation-conventions.md >}}

## Chapters

::: {#chapters}
:::

<!-- revisions:start: generated by scripts/generate_revisions.py from data/editions.yml; edit those, not this section -->

## Version and revision history {#version-history}

**Version 2.5**, in [edition 2026.12.4](../../about/archive.md#edition-2026-12-4) (December 10, 2026). Every edition is kept on the [Archive](../../about/archive.md) page; every change between editions is in the [commit history](https://github.com/WhalerMike/modernization-workbook/commits/main/docs/books/b09-network).

| Version | Edition | Date | Changes |
|---|---|---|---|
| 2.5 | [2026.12.4](../../about/archive.md#edition-2026-12-4) | 2026-12-10 | Re-record the five decks that still said MSO365MT ([#1003](https://github.com/WhalerMike/modernization-workbook/pull/1003)); Record edition 2026.12.3: ZTA and Book 11 decks re-recorded, zta-results -Detail ([#1004](https://github.com/WhalerMike/modernization-workbook/pull/1004)) |
| 2.4 | [2026.12.3](../../about/archive.md#edition-2026-12-3) | 2026-12-10 | Record edition 2026.12.2: the 8 re-recorded decks ([#988](https://github.com/WhalerMike/modernization-workbook/pull/988)) |
| 2.3 | [2026.12.2](../../about/archive.md#edition-2026-12-2) | 2026-12-06 | Record edition 2026.12.1: every deck with a video, and the narration audio on a companion Release ([#986](https://github.com/WhalerMike/modernization-workbook/pull/986)) |
| 2.2 | [2026.12.1](../../about/archive.md#edition-2026-12-1) | 2026-12-06 | Record edition 2026.12: 42 re-recorded decks, every published deck and the Word editions ([#983](https://github.com/WhalerMike/modernization-workbook/pull/983)) |
| 2.1 | [2026.12](../../about/archive.md#edition-2026-12) | 2026-12-05 | Record Release 2.0 (edition 2026.11.5, the baseline) ([#494](https://github.com/WhalerMike/modernization-workbook/pull/494)); Source watch 2026-11-09: b06-09 ([#500](https://github.com/WhalerMike/modernization-workbook/pull/500)); Source watch 2026-11-02: Books 00-11 ([#506](https://github.com/WhalerMike/modernization-workbook/pull/506)); Book 09 Ch11: the DISA IIS 10.0 STIGs are the IIS hardening baseline ([#508](https://github.com/WhalerMike/modernization-workbook/pull/508)); Source watch 2026-11-02: Books 12-19 and the rest ([#509](https://github.com/WhalerMike/modernization-workbook/pull/509)); Deck pass (books): decks match their pages after the Nov 9 PRs ([#524](https://github.com/WhalerMike/modernization-workbook/pull/524)); Learn gaps, Books 00, 01, 09 and 14: citations, additions and an AD forest recovery runbook ([#543](https://github.com/WhalerMike/modernization-workbook/pull/543)); Global Secure Access in Books 09 and 10, and Entra data residency in Book 14 Ch08 ([#547](https://github.com/WhalerMike/modernization-workbook/pull/547)); and 16 more ([all changes](https://github.com/WhalerMike/modernization-workbook/compare/edition-2026.11.5...edition-2026.12)) |
| 2.0 | [2026.11.5](../../about/archive.md#edition-2026-11-5) | 2026-11-08 | Release 2.0, the baseline: checked against every other book; Draft becomes Baseline; Edition 2026.11.4: record the edition and point deck links at it ([#362](https://github.com/WhalerMike/modernization-workbook/pull/362)); Book 09: fix confirmed crosswalk error findings ([#372](https://github.com/WhalerMike/modernization-workbook/pull/372)); Book 09: MAB default to quarantine; re-time savings ramp to the roadmap ([#375](https://github.com/WhalerMike/modernization-workbook/pull/375)); Book 09: resolve 24 inconsistency findings (cutover gate, FedRAMP wording, glossary, cross-references) ([#431](https://github.com/WhalerMike/modernization-workbook/pull/431)); Decisions pass, Books 05-12: apply Mike's calls and take-the-recommendation items ([#453](https://github.com/WhalerMike/modernization-workbook/pull/453)); Claim language: supports, not satisfies (rule, check, first sweep) ([#474](https://github.com/WhalerMike/modernization-workbook/pull/474)); Content Delivery Modernization: distribution point consolidation guides, plan and kit ([#468](https://github.com/WhalerMike/modernization-workbook/pull/468)); and 4 more ([all changes](https://github.com/WhalerMike/modernization-workbook/compare/edition-2026.11.4...edition-2026.11.5)) |
| 1.4 | [2026.11.4](../../about/archive.md#edition-2026-11-4) | 2026-11-05 | Sweep stale wording, and link sources on every deck ([#361](https://github.com/WhalerMike/modernization-workbook/pull/361)) |
| 1.3 | [2026.11.3](../../about/archive.md#edition-2026-11-3) | 2026-11-05 | Book decks: narration names the book or the original source, and 68 videos re-exported ([#344](https://github.com/WhalerMike/modernization-workbook/pull/344)) |
| 1.2 | [2026.11.1](../../about/archive.md#edition-2026-11-1) | 2026-11-01 | Edition 2026.11: record the edition, and publish the four gate-level decks and videos ([#282](https://github.com/WhalerMike/modernization-workbook/pull/282)) |
| 1.1 | [2026.11](../../about/archive.md#edition-2026-11) | 2026-11-01 | Move the decks and narration audio out of git, onto edition 2026.10 ([#260](https://github.com/WhalerMike/modernization-workbook/pull/260)); Retire Research: move each page to a home by type (guides, training, reference, evaluations, explainers) ([#269](https://github.com/WhalerMike/modernization-workbook/pull/269)) |
| 1.0 | [2026.10](../../about/archive.md#edition-2026-10) | 2026-10-31 | First edition (22 merged changes since the book began) |

: Versions of this book, newest first {.striped .hover}

<!-- revisions:end -->
