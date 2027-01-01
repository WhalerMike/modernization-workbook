---
title: "Book 13 — Governance, Drift & Evidence"
subtitle: "Why compliance decays the day after the audit: one authoritative record, controlled and provenanced change, deterministic rules, continuous drift detection, system-produced evidence, adapters, and a tempo where routine remediation goes to a machine"
description: "Book 13 of the Federal Modernization Workbook: why point-in-time compliance decays, drift as the primary threat, one authoritative record and its six planes, change control and provenance, deterministic governance and the three-layer rule model, the drift engine, evidence over attestation, the adapter model, who governs, ticket to machine, reciprocity and ongoing authorization, governance at scale, and records, evidence and retention."
doc-type: section-landing
audience: [Executive, Technical, Customer]
family: b13-governance
book: B13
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

# Book 13 — Governance, Drift & Evidence: Governance That Doesn't Decay {.unnumbered}

::: {.callout-important appearance="default"}
## Status — baseline book
This book is part of Release 2.0, the workbook's baseline edition: it is complete, checked against every other book and approved by the workbook's editor, and later changes are tracked against Release 2.0. [Chapter 14](14-application-secret-and-configuration-governance.md), on applications, secrets and configuration drift, and [Appendix C](appendix-c-enterprise-entity-model.md), the enterprise entity model, were added after Release 2.0 and are drafts until the next baseline edition. Baseline is not a claim of independent peer review ([Status labels](../../about/sources-and-verification.md#status-labels)). This book replaces the workbook's executive governance series, its architecture doctrine pages (single source of truth, the six planes, change control and provenance, the three-layer rule model, the drift engine, the evidence chain), the governance executive briefs, the modernization governance and ticket-to-machine whitepapers, and the continuous-monitoring project charter and plan. Every external claim was checked against a primary source and carries a note with its own check date. The earlier pages are kept in the repository's [`archive/b13-governance/`](https://github.com/WhalerMike/modernization-workbook/tree/main/archive/b13-governance) folder, and their old addresses forward to the chapters that replaced them.
:::

::: {.callout-tip}
## Download and present
**[b13-governance-bundle.docx](../../../downloads/b13-governance-bundle.docx)**: the whole book as one Word document, regenerated on every site deploy.

**15-minute presentation (about 13 minutes narrated)**: the Why / What / Who / How deck is on the [Presentations](../../presentations/index.md#book-13) page.

**Ticket-to-Machine reference (about 10 minutes narrated)**: Appendix B as a narrated walk-through of the coordination loop, the lanes, the tempo and the worked examples, on the [Presentations](../../presentations/index.md#reference-b13) page.

**Technical deep dive (about 50 minutes live, 19 narrated)**: drift and the authoritative record, deterministic rules and the drift engine, evidence and adapters, and who governs, reciprocity and scale, in modules on the [Presentations](../../presentations/index.md#technical-b13) page.

**Executive briefing (about 30 minutes live, 14 narrated)**: for the CIO, CISO, authorizing officials and program office: why compliance decays, one record and one change path, no new AD dependencies from G0, evidence that re-runs, the drift engine, exceptions and ongoing authorization, with each decision's owner and timing, on the [Presentations](../../presentations/index.md#executive-b13) page.
:::

A point-in-time assessment measures a moment. The estate starts drifting the next morning: a setting changes, an exception outlives its reason, a copy of the record starts being written to, and nothing fails loudly. NIST's own guidance calls traditional reauthorization "static" and says ongoing authorization isn't practical without substantial automation. Book 13 is about the governance that makes it practical. It starts from one authoritative record, a single source of truth whose every change is controlled and provenanced. Rules evaluate deterministically against that record, and a drift engine compares the actual state of every platform to it, continuously. Evidence is produced by the systems rather than attested by people, and adapters translate each platform into the same evidence. Routine remediation becomes a ticket to a machine, with people kept on the decisions that matter and the actuation ladder setting how far automation may go. Done that way, one body of continuously produced evidence supports each agency's ongoing authorization, and reuse of authorizations across agencies becomes a matter of evidence rather than paperwork. That evidence, and the authoritative record itself, are also federal records: [Chapter 13](13-records-evidence-and-retention.md) separates the program's meanings of "record" from the legal one and sets out the retention, hold and transfer rules that apply.

## Why, what, who, how

| | Question | Chapters |
|---|---|---|
| **Why** | Why does compliance decay the day after the audit, and why is drift the primary threat? | [01](01-why-governance-decays.md), [02](02-drift-is-the-primary-threat.md) |
| **What** | One authoritative record, controlled change, deterministic rules, the drift engine, evidence over attestation, and the adapters that make it platform-neutral | [03](03-one-authoritative-record.md), [04](04-change-control-and-provenance.md), [05](05-deterministic-governance.md), [06](06-the-drift-engine.md), [07](07-evidence-over-attestation.md), [08](08-the-adapter-model.md) |
| **Who** | Who keeps the record, approves rule changes, reviews drift and accepts exceptions | [09](09-who-governs.md) |
| **How** | Run at machine tempo, support reciprocity and ongoing authorization, govern at scale, keep the evidence as federal records, and govern applications, secrets and configuration drift | [10](10-ticket-to-machine.md), [11](11-reciprocity-and-one-authorization.md), [12](12-governance-at-scale.md), [13](13-records-evidence-and-retention.md), [14](14-application-secret-and-configuration-governance.md) |

Appendices: [A — Requirements mapping](appendix-a-requirements-mapping.md) · [B — Ticket-to-machine reference](appendix-b-ticket-to-machine-reference.md) · [C — The enterprise entity model](appendix-c-enterprise-entity-model.md)

## Reading paths

- **Executives (20 minutes):** Chapters 01, 09 and 11, or the 15-minute presentation.
- **Governance leads and stewards:** Chapters 03, 04, 06 and 09, then 12, with Appendix C for the entity model.
- **Engineers building the platform:** Chapters 05, 06, 07 and 08, with Appendix B.
- **Identity and platform engineers closing assessment findings:** Chapter 14, for the application governance record, secrets governance and configuration drift exports, then Chapter 12's [disposition register](12-governance-at-scale.md#disposition-register) for skipped and unevaluated results.
- **ISSOs and authorizing officials:** Chapters 01, 07, 09 and 11, with Appendix A.
- **Records officers:** Chapter 13, which separates the authoritative record and audit evidence from a federal record and says which records rules apply to the evidence the kits produce, then Chapter 09.

## Where this book sits in the workbook

This is Book 13 of the [Federal Modernization Workbook](../index.md). The principles it puts into operation are in [Book 00, Chapter 04](../b00-orientation/04-the-principles.md); the transformation engine and its actuation ladder in [Book 01, Chapter 11](../b01-transformation-arc/11-analysis-plan-delivery.md); the evidence contract and the security-operations side of continuous monitoring in [Book 12](../b12-security-operations/index.md); and the FedRAMP 2026 rules and the authorization boundary in [Book 10](../b10-cloud-boundary/index.md). The Federal Compliance [Governance Substrate Integration Overview](https://github.com/WhalerMike/modernization-workbook/blob/main/docs/compliance/Vol_X_Book_00_Governance_Substrate_Integration_Overview.md) remains in the repository for control-level depth.

{{< include ../b00-orientation/_implementation-conventions.md >}}

## Chapters

::: {#chapters}
:::

<!-- revisions:start: generated by scripts/generate_revisions.py from data/editions.yml; edit those, not this section -->

## Version and revision history {#version-history}

**Version 2.5**, in [edition 2026.12.4](../../about/archive.md#edition-2026-12-4) (December 10, 2026). Every edition is kept on the [Archive](../../about/archive.md) page; every change between editions is in the [commit history](https://github.com/WhalerMike/modernization-workbook/commits/main/docs/books/b13-governance).

| Version | Edition | Date | Changes |
|---|---|---|---|
| 2.5 | [2026.12.4](../../about/archive.md#edition-2026-12-4) | 2026-12-10 | Record edition 2026.12.3: ZTA and Book 11 decks re-recorded, zta-results -Detail ([#1004](https://github.com/WhalerMike/modernization-workbook/pull/1004)) |
| 2.4 | [2026.12.3](../../about/archive.md#edition-2026-12-3) | 2026-12-10 | Record edition 2026.12.2: the 8 re-recorded decks ([#988](https://github.com/WhalerMike/modernization-workbook/pull/988)) |
| 2.3 | [2026.12.2](../../about/archive.md#edition-2026-12-2) | 2026-12-06 | Record edition 2026.12.1: every deck with a video, and the narration audio on a companion Release ([#986](https://github.com/WhalerMike/modernization-workbook/pull/986)) |
| 2.2 | [2026.12.1](../../about/archive.md#edition-2026-12-1) | 2026-12-06 | Record edition 2026.12: 42 re-recorded decks, every published deck and the Word editions ([#983](https://github.com/WhalerMike/modernization-workbook/pull/983)) |
| 2.1 | [2026.12](../../about/archive.md#edition-2026-12) | 2026-12-05 | Record Release 2.0 (edition 2026.11.5, the baseline) ([#494](https://github.com/WhalerMike/modernization-workbook/pull/494)); Learn gaps, Books 04, 13 and 15: citations, small additions and a tenant strategy ([#539](https://github.com/WhalerMike/modernization-workbook/pull/539)); Zero Trust closure, Phase 1: conventions (Book 00 Appendix D), Book 11 closure method, coverage tracker ([#555](https://github.com/WhalerMike/modernization-workbook/pull/555)); ZTA closure: Books 13 and 18, application governance, secrets, drift exports and remediation factory ([#566](https://github.com/WhalerMike/modernization-workbook/pull/566)); ZTA closure, Phase 4: Books 11-14 procedure sections, CM-02 Book 13 part, Book 12 links ([#573](https://github.com/WhalerMike/modernization-workbook/pull/573)); Decisions of November 11, 2026: record and apply ([#584](https://github.com/WhalerMike/modernization-workbook/pull/584)); GCC Moderate only: remove GCC High and DoD (books-b) ([#613](https://github.com/WhalerMike/modernization-workbook/pull/613)); Commercial Azure and PIV only: remove Azure Government and CAC (books) ([#624](https://github.com/WhalerMike/modernization-workbook/pull/624)); and 16 more ([all changes](https://github.com/WhalerMike/modernization-workbook/compare/edition-2026.11.5...edition-2026.12)) |
| 2.0 | [2026.11.5](../../about/archive.md#edition-2026-11-5) | 2026-11-08 | Release 2.0, the baseline: checked against every other book; Draft becomes Baseline; Edition 2026.11.4: record the edition and point deck links at it ([#362](https://github.com/WhalerMike/modernization-workbook/pull/362)); Book 13: fix confirmed crosswalk errors (plane inputs, POA&M rule, exception approver, evidence-plane pointers, retention owner) ([#380](https://github.com/WhalerMike/modernization-workbook/pull/380)); External Partner Person: light edits to existing pages, held findings, links (E0 to E9) ([#419](https://github.com/WhalerMike/modernization-workbook/pull/419)); Book 13: fix inconsistency findings (terms, severities, escalation, record class, evidence bundle) ([#422](https://github.com/WhalerMike/modernization-workbook/pull/422)); Decisions fix pass for Books 13 to 19: Book 18 gates and roles, Db2 spelling, Book 15 approvers, Book 16 criteria, Book 17 roles, Book 13 drift mapping ([#456](https://github.com/WhalerMike/modernization-workbook/pull/456)); Claim language: supports, not satisfies (rule, check, first sweep) ([#474](https://github.com/WhalerMike/modernization-workbook/pull/474)); Consistency read C2: full read of Book 11 Ch07/08, Book 12 Ch12, Book 13 Ch05/06/App B ([#485](https://github.com/WhalerMike/modernization-workbook/pull/485)); and 3 more ([all changes](https://github.com/WhalerMike/modernization-workbook/compare/edition-2026.11.4...edition-2026.11.5)) |
| 1.5 | [2026.11.4](../../about/archive.md#edition-2026-11-4) | 2026-11-05 | Approve ten pages on Mike's word, and drop two names from the briefs ([#360](https://github.com/WhalerMike/modernization-workbook/pull/360)); Sweep stale wording, and link sources on every deck ([#361](https://github.com/WhalerMike/modernization-workbook/pull/361)) |
| 1.4 | [2026.11.3](../../about/archive.md#edition-2026-11-3) | 2026-11-05 | Book decks: narration names the book or the original source, and 68 videos re-exported ([#344](https://github.com/WhalerMike/modernization-workbook/pull/344)) |
| 1.3 | [2026.11.2](../../about/archive.md#edition-2026-11-2) | 2026-11-02 | Book 13, Chapter 13: records, evidence and retention ([#316](https://github.com/WhalerMike/modernization-workbook/pull/316)); Privacy for workforce identity: Book 03 Chapter 14, and privacy sections in six books ([#317](https://github.com/WhalerMike/modernization-workbook/pull/317)) |
| 1.2 | [2026.11.1](../../about/archive.md#edition-2026-11-1) | 2026-11-01 | Edition 2026.11: record the edition, and publish the four gate-level decks and videos ([#282](https://github.com/WhalerMike/modernization-workbook/pull/282)) |
| 1.1 | [2026.11](../../about/archive.md#edition-2026-11) | 2026-11-01 | Move the decks and narration audio out of git, onto edition 2026.10 ([#260](https://github.com/WhalerMike/modernization-workbook/pull/260)); Retire Research: move each page to a home by type (guides, training, reference, evaluations, explainers) ([#269](https://github.com/WhalerMike/modernization-workbook/pull/269)) |
| 1.0 | [2026.10](../../about/archive.md#edition-2026-10) | 2026-10-31 | First edition (17 merged changes since the book began) |

: Versions of this book, newest first {.striped .hover}

<!-- revisions:end -->
