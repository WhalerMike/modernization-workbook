---
title: "Book 14 — Federal Compliance & Authorization"
subtitle: "Why every control needs proof, not a promise: the federal clock, the Moderate baseline and the crosswalk, closure with proof, the program-management, contingency, supply-chain, privacy and training controls, who owns compliance, and the authorization package"
description: "Book 14 of the Federal Modernization Workbook: proof rather than promise, the federal compliance clock, the NIST Moderate baseline and FedRAMP classes, the control crosswalk, closing controls with their proof, program management, contingency planning, supply chain risk management, privacy and PII processing, training and awareness controls, who owns compliance, the authorization package and continuous monitoring, and a map of the Federal Compliance series."
doc-type: section-landing
audience: [Executive, Technical, Customer]
family: b14-compliance
book: B14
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

# Book 14 — Federal Compliance & Authorization: Proof, Not a Promise {.unnumbered}

::: {.callout-important appearance="default"}
## Status — baseline book
This book is part of Release 2.0, the workbook's baseline edition: it is complete, checked against every other book and approved by the workbook's editor, and later changes are tracked against Release 2.0. [Appendix H](appendix-h-ad-forest-recovery.md), on recovering Active Directory, and [Appendix I](appendix-i-closing-a-systems-authorization.md), on closing a retired system's authorization, were added after Release 2.0 and are drafts until the next baseline edition. Baseline is not a claim of independent peer review ([Status labels](../../about/sources-and-verification.md#status-labels)). This book replaces the Federal Compliance series' orientation volume (its executive summary and brief, control crosswalk and product inventory questionnaire), the governance and assurance volume, the series overviews and volume summaries, the evidence contract specification, the federal compliance whitepaper, the test-plan catalog and the supply-chain project charter and plan. The series' other volumes stay in the repository for control-level depth, and [Chapter 12](12-the-series-as-a-map.md) maps each one to the book that carries it. Every external claim was checked against a primary source from October 21, 2026, as each note records. The replaced pages are kept in the repository's [`archive/b14-compliance/`](https://github.com/WhalerMike/modernization-workbook/tree/main/archive/b14-compliance) folder, and their old addresses forward to the chapters that replaced them.
:::

::: {.callout-tip}
## Download and present
**[b14-compliance-bundle.docx](../../../downloads/b14-compliance-bundle.docx)**: the whole book as one Word document, regenerated on every site deploy.

**15-minute presentation (about 11 minutes narrated)**: the Why / What / Who / How deck is on the [Presentations](../../presentations/index.md#book-14) page.

**Executive briefing (about 30 minutes live, 15 narrated)**: for authorizing officials, the CISO, CIO and ISSOs: proof over promises, the federal clock, closure with proof, who owns compliance and the authorization package, with each decision's owner and timing, on the [Presentations](../../presentations/index.md#executive-b14) page.
:::

A control that is described in a plan but can't be shown working is a promise. An authorization built on promises decays the day after the assessment. Book 14 is about the proof. It starts with who owes which proof: the cloud provider proves its service under FedRAMP's 2026 rules, the agency proves its own system and its own controls, and the authorizing official alone decides whether the residual risk is acceptable. It sets out the federal clock that now drives the work, from BOD 26-04's remediation timelines to M-26-15's post-quantum plan. It keeps two facts apart that are often blurred: what NIST's Moderate baseline contains and what FedRAMP's classes contain. Then it works through the control families the other books don't carry in depth: program management, contingency planning, supply chain risk management, privacy and PII processing, and training and awareness. The rule throughout is that a control closes only when the mechanism that closes it exists and its proof is recorded. The book ends with the authorization package itself, continuous monitoring and ongoing authorization, and a map of the whole Federal Compliance series to the books that carry it.

## Why, what, who, how

| | Question | Chapters |
|---|---|---|
| **Why** | Why does every control need proof, not a promise, and what does the federal clock require now? | [01](01-proof-not-a-promise.md), [02](02-the-federal-clock.md) |
| **What** | The baseline and the crosswalk, closure with proof, and the program-management, contingency, supply-chain, privacy and training controls | [03](03-the-baseline-and-the-crosswalk.md), [04](04-closure-with-proof.md), [05](05-program-management-controls.md), [06](06-contingency-and-continuity.md), [07](07-supply-chain-risk-management.md), [08](08-privacy-pii-processing.md), [09](09-training-and-awareness-controls.md) |
| **Who** | Who owns compliance, from the ISSO to the authorizing official | [10](10-who-owns-compliance.md) |
| **How** | Build the authorization package and run continuous monitoring, and use the series as a map | [11](11-the-authorization-package.md), [12](12-the-series-as-a-map.md) |

Appendices: [A — Control crosswalk](appendix-a-control-crosswalk.md) · [B — Product inventory questionnaire](appendix-b-product-inventory-questionnaire.md) · [C — Security assessment plan template](appendix-c-security-assessment-plan-template.md) · [D — Security assessment report template](appendix-d-security-assessment-report-template.md) · [E — Security impact analysis template](appendix-e-security-impact-analysis-template.md) · [F — Categorization walk-through](appendix-f-categorization-walkthrough.md) · [G — Prepare-step templates](appendix-g-prepare-step-templates.md) · [H — Recovering Active Directory during the hybrid period](appendix-h-ad-forest-recovery.md) · [I — Closing a retired system's authorization](appendix-i-closing-a-systems-authorization.md)

## Reading paths

- **Executives (20 minutes):** Chapters 01, 02 and 10, or the 15-minute presentation.
- **ISSOs and compliance teams:** Chapters 03, 04 and 11, with Appendices A and B. **Control assessors and system owners:** Chapter 11 with Appendices C, D and E.
- **Authorizing officials:** Chapters 01, 02, 10 and 11.
- **Privacy offices:** Chapter 08. **Supply chain and acquisition:** Chapter 07. **Continuity planners:** Chapter 06, with Appendix H for Active Directory forest recovery.
- **Anyone choosing what to read next:** Chapter 12.

## Where this book sits in the workbook

This is Book 14 of the [Federal Modernization Workbook](../index.md). The evidence contract it relies on is in [Book 12, Chapter 02](../b12-security-operations/02-the-evidence-contract.md); evidence over attestation, the drift model and reciprocity are in [Book 13](../b13-governance/index.md); and the FedRAMP 2026 rules and the authorization boundary in [Book 10](../b10-cloud-boundary/index.md). Training in depth is [Book 16](../b16-people/index.md).

{{< include ../b00-orientation/_implementation-conventions.md >}}

## Chapters

::: {#chapters}
:::

<!-- revisions:start: generated by scripts/generate_revisions.py from data/editions.yml; edit those, not this section -->

## Version and revision history {#version-history}

**Version 2.5**, in [edition 2026.12.4](../../about/archive.md#edition-2026-12-4) (December 10, 2026). Every edition is kept on the [Archive](../../about/archive.md) page; every change between editions is in the [commit history](https://github.com/WhalerMike/modernization-workbook/commits/main/docs/books/b14-compliance).

| Version | Edition | Date | Changes |
|---|---|---|---|
| 2.5 | [2026.12.4](../../about/archive.md#edition-2026-12-4) | 2026-12-10 | Record edition 2026.12.3: ZTA and Book 11 decks re-recorded, zta-results -Detail ([#1004](https://github.com/WhalerMike/modernization-workbook/pull/1004)) |
| 2.4 | [2026.12.3](../../about/archive.md#edition-2026-12-3) | 2026-12-10 | Record edition 2026.12.2: the 8 re-recorded decks ([#988](https://github.com/WhalerMike/modernization-workbook/pull/988)); Cite SP 800-78-5 (PIV algorithms) and OMB M-21-30 (critical software) ([#992](https://github.com/WhalerMike/modernization-workbook/pull/992)) |
| 2.3 | [2026.12.2](../../about/archive.md#edition-2026-12-2) | 2026-12-06 | Record edition 2026.12.1: every deck with a video, and the narration audio on a companion Release ([#986](https://github.com/WhalerMike/modernization-workbook/pull/986)) |
| 2.2 | [2026.12.1](../../about/archive.md#edition-2026-12-1) | 2026-12-06 | Record edition 2026.12: 42 re-recorded decks, every published deck and the Word editions ([#983](https://github.com/WhalerMike/modernization-workbook/pull/983)) |
| 2.1 | [2026.12](../../about/archive.md#edition-2026-12) | 2026-12-05 | Record Release 2.0 (edition 2026.11.5, the baseline) ([#494](https://github.com/WhalerMike/modernization-workbook/pull/494)); Held items, books-b: Books 12, 16, 18 and 19 after the baseline ([#497](https://github.com/WhalerMike/modernization-workbook/pull/497)); Source watch 2026-11-09: Books 10-19 (issue #499) ([#503](https://github.com/WhalerMike/modernization-workbook/pull/503)); Source watch 2026-11-02: Books 12-19 and the rest ([#509](https://github.com/WhalerMike/modernization-workbook/pull/509)); Source watch follow-ups: IR 8547 final dates, Arc agent end dates, Ansible doc links ([#511](https://github.com/WhalerMike/modernization-workbook/pull/511)); Learn gaps, Books 00, 01, 09 and 14: citations, additions and an AD forest recovery runbook ([#543](https://github.com/WhalerMike/modernization-workbook/pull/543)); Global Secure Access in Books 09 and 10, and Entra data residency in Book 14 Ch08 ([#547](https://github.com/WhalerMike/modernization-workbook/pull/547)); Zero Trust closure, Phase 1: conventions (Book 00 Appendix D), Book 11 closure method, coverage tracker ([#555](https://github.com/WhalerMike/modernization-workbook/pull/555)); and 19 more ([all changes](https://github.com/WhalerMike/modernization-workbook/compare/edition-2026.11.5...edition-2026.12)) |
| 2.0 | [2026.11.5](../../about/archive.md#edition-2026-11-5) | 2026-11-08 | Release 2.0, the baseline: checked against every other book; Draft becomes Baseline; Edition 2026.11.4: record the edition and point deck links at it ([#362](https://github.com/WhalerMike/modernization-workbook/pull/362)); Approve Book 19's index and the Source Register; settle the sweep's judgment calls ([#365](https://github.com/WhalerMike/modernization-workbook/pull/365)); Book 14: fix confirmed crosswalk errors (AT-2(3), PT-6, PT-8 rows, SR citations, Book 07 classes, pointers, matrix) ([#382](https://github.com/WhalerMike/modernization-workbook/pull/382)); Book 14: SAP, SAR and CM-4 impact analysis templates with Copilot prompts (Appendices C-E) ([#395](https://github.com/WhalerMike/modernization-workbook/pull/395)); Book 14 Appendix C: categorization walk-through (P-12, C-1..C-3) ([#394](https://github.com/WhalerMike/modernization-workbook/pull/394)); Book 14 Appendix C: Prepare-step templates (P-2, P-14, P-6) with Copilot prompts ([#392](https://github.com/WhalerMike/modernization-workbook/pull/392)); Book 14: re-render two figures, add PM-18/PM-19, fix Appendix D kit row, Appendix F/G links, P-6 reference ([#415](https://github.com/WhalerMike/modernization-workbook/pull/415)); and 10 more ([all changes](https://github.com/WhalerMike/modernization-workbook/compare/edition-2026.11.4...edition-2026.11.5)) |
| 1.5 | [2026.11.4](../../about/archive.md#edition-2026-11-4) | 2026-11-05 | Approve ten pages on Mike's word, and drop two names from the briefs ([#360](https://github.com/WhalerMike/modernization-workbook/pull/360)); Sweep stale wording, and link sources on every deck ([#361](https://github.com/WhalerMike/modernization-workbook/pull/361)) |
| 1.4 | [2026.11.3](../../about/archive.md#edition-2026-11-3) | 2026-11-05 | Book decks: narration names the book or the original source, and 68 videos re-exported ([#344](https://github.com/WhalerMike/modernization-workbook/pull/344)) |
| 1.3 | [2026.11.2](../../about/archive.md#edition-2026-11-2) | 2026-11-02 | Book 14, Ch 03: the privacy baseline holds all eight PT controls, PT-1 to PT-8 ([#320](https://github.com/WhalerMike/modernization-workbook/pull/320)) |
| 1.2 | [2026.11.1](../../about/archive.md#edition-2026-11-1) | 2026-11-01 | Edition 2026.11: record the edition, and publish the four gate-level decks and videos ([#282](https://github.com/WhalerMike/modernization-workbook/pull/282)) |
| 1.1 | [2026.11](../../about/archive.md#edition-2026-11) | 2026-11-01 | Move the decks and narration audio out of git, onto edition 2026.10 ([#260](https://github.com/WhalerMike/modernization-workbook/pull/260)) |
| 1.0 | [2026.10](../../about/archive.md#edition-2026-10) | 2026-10-31 | First edition (15 merged changes since the book began) |

: Versions of this book, newest first {.striped .hover}

<!-- revisions:end -->
