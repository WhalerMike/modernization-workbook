---
title: "Book 11 — Zero Trust & Assessment"
subtitle: "Why Zero Trust is a property of the whole agency, not a product: what the mandates actually require, how SCuBA and the assessment tools fit, who owns it, and how to assess honestly and turn the findings into a program"
description: "Book 11 of the Federal Modernization Workbook: Zero Trust as a whole-agency property, governance principles, what CISA's maturity model and M-22-09 require, SCuBA and BOD 25-01, ScubaGear and Microsoft's Zero Trust Assessment, networks and virtualized estates beyond Microsoft 365, who owns Zero Trust, closing before assessing, running the assessment, and evidence rather than verdicts."
doc-type: section-landing
audience: [Executive, Technical, Customer]
family: b11-zero-trust
book: B11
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

# Book 11 — Zero Trust & Assessment: A Whole-Agency Property {.unnumbered}

::: {.callout-important appearance="default"}
## Status — baseline book
This book is part of Release 2.0, the workbook's baseline edition: it is complete, checked against every other book and approved by the workbook's editor, and later changes are tracked against Release 2.0. Baseline is not a claim of independent peer review ([Status labels](../../about/sources-and-verification.md#status-labels)). This book replaces the workbook's Zero Trust whitepapers (whole-agency unification, governance principles and governance model, the ScubaGear integration, the SCuBA and Zero Trust Assessment relationship, and closing BOD 25-01 before assessing), the Zero Trust executive brief, the assessment guide and the Zero Trust spec. Every external claim was first checked against a primary source between October 21 and October 31, 2026 and carries a footnote with its access date; later additions and checks are dated in the footnotes. The earlier pages are kept in the repository's [`archive/b11-zero-trust/`](https://github.com/WhalerMike/modernization-workbook/tree/main/archive/b11-zero-trust) folder, and their old addresses forward to the chapters that replaced them. <!-- claims-ok: closing findings, a whitepaper's subject -->
:::

::: {.callout-tip}
## Download and present
**[b11-zero-trust-bundle.docx](../../../downloads/b11-zero-trust-bundle.docx)**: the whole book as one Word document, regenerated on every site deploy.

**15-minute presentation (about 13 minutes narrated)**: the Why / What / Who / How deck is on the [Presentations](../../presentations/index.md#book-11) page.

**Executive briefing (about 30 minutes live, 22 narrated)**: for CISOs and authorizing officials, on the [Presentations](../../presentations/index.md#executive-b11) page.

**Technical deep dive (about 50 minutes live, 18 narrated)**: the mandates, BOD 25-01 and the two assessment tools, ownership and closing before assessing, and running the assessment for evidence, in modules on the [Presentations](../../presentations/index.md#technical-b11) page.
:::

Zero Trust maturity is a property of the whole agency: its identities, devices, networks, applications and data, across every cloud, every on-premises system and every virtualized estate. No single product or tenant score can certify it, because each tool sees only the part of the estate it was built for, and an attacker needs only the part nobody assessed. A whole-agency picture needs one naming and identity plane underneath the tools. CISA's Zero Trust Maturity Model and OMB M-22-09 set the direction; CISA's SCuBA baselines and BOD 25-01 set the required configuration for the agency's cloud tenants. The order matters: close the known BOD 25-01 findings before assessing, so the assessment measures the target state rather than gaps everyone already knew about. And the assessment tools, CISA's ScubaGear and Microsoft's Zero Trust Assessment, produce evidence for the program to act on, not verdicts to report.

## Why, what, who, how

| | Question | Chapters |
|---|---|---|
| **Why** | Why is Zero Trust a whole-agency property, and what principles govern it? | [01](01-a-whole-agency-property.md), [02](02-governance-principles.md) |
| **What** | What the mandates actually require, what SCuBA and BOD 25-01 demand, how the two assessment tools relate, and what lies beyond Microsoft 365 | [03](03-what-the-mandates-require.md), [04](04-scuba-and-bod-25-01.md), [05](05-two-assessment-tools.md), [06](06-beyond-microsoft-365.md) |
| **Who** | Who owns Zero Trust, pillar by pillar | [07](07-who-owns-zero-trust.md) |
| **How** | Close before you assess, run the assessment and ingest its evidence, and turn findings into a program | [08](08-close-before-you-assess.md), [09](09-running-the-assessment.md), [10](10-evidence-not-verdicts.md) |

Appendix: [A — Requirements mapping: pillars, controls and books](appendix-a-requirements-mapping.md)

## Reading paths

- **Executives (20 minutes):** Chapters 01, 03 and 07, or the 15-minute presentation.
- **CISO staff and architects:** Chapters 01–06, then 10.
- **Assessment and SOC teams:** Chapters 04, 05, 08 and 09.
- **Authorizing officials:** Chapters 03, 08 and 10, with Appendix A.

## Where this book sits in the workbook

This is Book 11 of the [Federal Modernization Workbook](../index.md). The pillars are carried in depth elsewhere: identity in [Book 02](../b02-identity/index.md) and [Book 03](../b03-hr-identity/index.md), access in [Book 04](../b04-access/index.md), devices in [Book 05](../b05-devices/index.md), networks in [Book 08](../b08-ddi/index.md) and [Book 09](../b09-network/index.md), and the cloud boundary in [Book 10](../b10-cloud-boundary/index.md). [Appendix A](appendix-a-requirements-mapping.md) maps each pillar and control to the book that closes it.

{{< include ../b00-orientation/_implementation-conventions.md >}}

## Chapters

::: {#chapters}
:::

<!-- revisions:start: generated by scripts/generate_revisions.py from data/editions.yml; edit those, not this section -->

## Version and revision history {#version-history}

**Version 2.5**, in [edition 2026.12.4](../../about/archive.md#edition-2026-12-4) (December 10, 2026). Every edition is kept on the [Archive](../../about/archive.md) page; every change between editions is in the [commit history](https://github.com/WhalerMike/modernization-workbook/commits/main/docs/books/b11-zero-trust).

| Version | Edition | Date | Changes |
|---|---|---|---|
| 2.5 | [2026.12.4](../../about/archive.md#edition-2026-12-4) | 2026-12-10 | Record edition 2026.12.3: ZTA and Book 11 decks re-recorded, zta-results -Detail ([#1004](https://github.com/WhalerMike/modernization-workbook/pull/1004)) |
| 2.4 | [2026.12.3](../../about/archive.md#edition-2026-12-3) | 2026-12-10 | Record edition 2026.12.2: the 8 re-recorded decks ([#988](https://github.com/WhalerMike/modernization-workbook/pull/988)); ZTA: Learn's Nov 15 revision in Book 11, training and decks; add to the Microsoft Practice Crosswalk ([#995](https://github.com/WhalerMike/modernization-workbook/pull/995)); Book 11 decks: ScubaGear 2.0.0, re-recorded ([#1001](https://github.com/WhalerMike/modernization-workbook/pull/1001)) |
| 2.3 | [2026.12.2](../../about/archive.md#edition-2026-12-2) | 2026-12-06 | Record edition 2026.12.1: every deck with a video, and the narration audio on a companion Release ([#986](https://github.com/WhalerMike/modernization-workbook/pull/986)) |
| 2.2 | [2026.12.1](../../about/archive.md#edition-2026-12-1) | 2026-12-06 | Record edition 2026.12: 42 re-recorded decks, every published deck and the Word editions ([#983](https://github.com/WhalerMike/modernization-workbook/pull/983)) |
| 2.1 | [2026.12](../../about/archive.md#edition-2026-12) | 2026-12-05 | Record Release 2.0 (edition 2026.11.5, the baseline) ([#494](https://github.com/WhalerMike/modernization-workbook/pull/494)); Source watch 2026-11-02: Books 12-19 and the rest ([#509](https://github.com/WhalerMike/modernization-workbook/pull/509)); Deck pass (books): decks match their pages after the Nov 9 PRs ([#524](https://github.com/WhalerMike/modernization-workbook/pull/524)); Learn gaps, Books 05-07, 11-12 and the Intune track: citations and small additions ([#540](https://github.com/WhalerMike/modernization-workbook/pull/540)); Zero Trust closure, Phase 1: conventions (Book 00 Appendix D), Book 11 closure method, coverage tracker ([#555](https://github.com/WhalerMike/modernization-workbook/pull/555)); ZTA closure, Phase 4: Books 11-14 procedure sections, CM-02 Book 13 part, Book 12 links ([#573](https://github.com/WhalerMike/modernization-workbook/pull/573)); ZTA closure: Zero Trust Assessment implementation guide (Phase 5, part 2) ([#581](https://github.com/WhalerMike/modernization-workbook/pull/581)); ZTA closure: Zero Trust Assessment learning path and labs (Phase 5, part 3) ([#585](https://github.com/WhalerMike/modernization-workbook/pull/585)); and 10 more ([all changes](https://github.com/WhalerMike/modernization-workbook/compare/edition-2026.11.5...edition-2026.12)) |
| 2.0 | [2026.11.5](../../about/archive.md#edition-2026-11-5) | 2026-11-08 | Release 2.0, the baseline: checked against every other book; Draft becomes Baseline; Edition 2026.11.4: record the edition and point deck links at it ([#362](https://github.com/WhalerMike/modernization-workbook/pull/362)); Book 11: fix confirmed crosswalk errors (vendor-tool wording, Book 09/12/02 pointers, drift classes, Appendix A) ([#386](https://github.com/WhalerMike/modernization-workbook/pull/386)); External Partner Person: light edits to existing pages, held findings, links (E0 to E9) ([#419](https://github.com/WhalerMike/modernization-workbook/pull/419)); Book 11: fix 19 cross-page inconsistencies (Security Suite, pillars, stall point, role set, Book 12/13 links, drift status, dates) ([#433](https://github.com/WhalerMike/modernization-workbook/pull/433)); Nov 8 fixes: Start Here about 7 minutes; BOD 25-01 reporting methods per CISA; EO 14144 4(c) in Book 08; SP access review stage ([#466](https://github.com/WhalerMike/modernization-workbook/pull/466)); Claim language: supports, not satisfies (rule, check, first sweep) ([#474](https://github.com/WhalerMike/modernization-workbook/pull/474)); Consistency read C (Books 10 to 14): BOD 25-01 methods, anchor, closes-to-supports ([#480](https://github.com/WhalerMike/modernization-workbook/pull/480)); and 4 more ([all changes](https://github.com/WhalerMike/modernization-workbook/compare/edition-2026.11.4...edition-2026.11.5)) |
| 1.4 | [2026.11.4](../../about/archive.md#edition-2026-11-4) | 2026-11-05 | Sweep stale wording, and link sources on every deck ([#361](https://github.com/WhalerMike/modernization-workbook/pull/361)) |
| 1.3 | [2026.11.3](../../about/archive.md#edition-2026-11-3) | 2026-11-05 | Book decks: narration names the book or the original source, and 68 videos re-exported ([#344](https://github.com/WhalerMike/modernization-workbook/pull/344)) |
| 1.2 | [2026.11.1](../../about/archive.md#edition-2026-11-1) | 2026-11-01 | Edition 2026.11: record the edition, and publish the four gate-level decks and videos ([#282](https://github.com/WhalerMike/modernization-workbook/pull/282)) |
| 1.1 | [2026.11](../../about/archive.md#edition-2026-11) | 2026-11-01 | Move the decks and narration audio out of git, onto edition 2026.10 ([#260](https://github.com/WhalerMike/modernization-workbook/pull/260)); Cite CISA's Hybrid Identity Solutions Guidance and its sources ([#265](https://github.com/WhalerMike/modernization-workbook/pull/265)) |
| 1.0 | [2026.10](../../about/archive.md#edition-2026-10) | 2026-10-31 | First edition (17 merged changes since the book began) |

: Versions of this book, newest first {.striped .hover}

<!-- revisions:end -->
