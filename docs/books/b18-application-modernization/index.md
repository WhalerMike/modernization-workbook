---
title: "Book 18 — Application Modernization"
subtitle: "Why modernizing thousands of legacy mission applications is a portfolio decision, not a rewrite: triage, the target reference architecture, moving the data off Db2 and Oracle, generative and agentic AI with sponsors, compliance by design, architecture governance, a runnable reference implementation, TOGAF and Zachman, and running the portfolio in waves"
description: "Book 18 of the Federal Modernization Workbook: how an agency with thousands of legacy mission applications decides, one application at a time, whether to retire, retain, rehost, replatform, refactor or rebuild it; the target reference architecture of Java and Spring Boot services, React front ends, Node.js where it fits, API-first contracts and containers; moving data from Db2 and Oracle to PostgreSQL or SQL Server with schema conversion, validation, cut-over and coexistence; generative and agentic AI with an identity and a sponsor for every agent; NIST SP 800-53, privacy, data governance and OMB Circular A-130 built into the design; the review board, standards, patterns and gates that govern it; a runnable reference implementation; the mapping to TOGAF and Zachman; and running the portfolio in waves."
doc-type: section-landing
audience: [Executive, Technical, Customer]
family: b18-application-modernization
book: B18
listing:
  - id: chapters
    contents:
      - "[0-9][0-9]-*.md"
    type: table
    fields: [title, description]
    sort: "series-order asc"
    sort-ui: false
    filter-ui: false
lifecycle: active
tiers_adopted: []
lifecycle_review: 2027-04-01
---

# Book 18 — Application Modernization: A Portfolio, Not a Rewrite {.unnumbered}

::: {.callout-important appearance="default"}
## Status — baseline book
This book is part of Release 2.0, the workbook's baseline edition: it is complete, checked against every other book and approved by the workbook's editor, and later changes are tracked against Release 2.0. [Appendix A](appendix-a-identity-remediation-work-packages.md), the identity remediation work packages, and [Appendix B](appendix-b-shutting-down-a-retired-application.md), on shutting down a retired application, were added after Release 2.0 and are drafts until the next baseline edition. Baseline is not a claim of independent peer review ([Status labels](../../about/sources-and-verification.md#status-labels)). This book is new material; it replaces no earlier workbook pages. Every external claim was first checked against a primary source between October 28 and November 2, 2026 and carries a note; later additions and checks are dated in the notes, and each chapter keeps its verification log in the repository. Product versions and support windows (Java, Spring Boot, Node.js, React, PostgreSQL) and the status of migration tools are stated as of the dates in the notes. The reference implementation in Chapter 08 is illustrative: its tests pass against a real PostgreSQL engine, but it has not been run against a real Db2 or Oracle database or in production.
:::

::: {.callout-tip}
## Download, run and present
**[b18-application-modernization-bundle.docx](../../../downloads/b18-application-modernization-bundle.docx)**: the whole book as one Word document, regenerated on every site deploy.

**Reference implementation**: a Spring Boot service over PostgreSQL, a React front end, a Db2/Oracle to PostgreSQL migration with row-count, checksum and aggregate validation, and an agentic AI pattern with a stub model, in the repository's [`examples/app-modernization`](https://github.com/WhalerMike/modernization-workbook/tree/main/examples/app-modernization) folder. [Chapter 08](08-the-reference-implementation.md) walks through it.

**15-minute presentation (about 10 minutes narrated)**: the Why / What / Who / How deck is on the [Presentations](../../presentations/index.md#book-18) page.

**Executive briefing (about 30 minutes live, 14 narrated)**: for the CIO, chief architect, portfolio owners, CISO, privacy officer and authorizing officials: the application as the unit of decision, triage, one target architecture, proving the data, AI with a sponsor, compliance by design and the decisions to make, on the [Presentations](../../presentations/index.md#executive-b18) page.

**Technical deep dive (about 50 minutes live, 21 narrated)**: triage scoring, the target architecture, moving and proving the data, AI guardrails, controls and gates, the reference implementation, TOGAF and Zachman, and the waves, in modules on the [Presentations](../../presentations/index.md#technical-b18) page.
:::

Most agencies run hundreds or thousands of mission applications, many of them written decades ago on mainframes, in COBOL, PL/SQL or early Java, against Db2 or Oracle databases, by people who have since retired. Each one works, after a fashion, and each one costs more to keep running every year. The temptation is a grand rewrite. It rarely ends well: the program runs years late, the old system keeps running beside it, and the knowledge buried in the old code is lost on the way. Book 18 treats application modernization as a portfolio problem instead. The unit of decision is the application. Each one gets a disposition (retire, retain, rehost, replatform, refactor or rebuild) from a scored triage that can be run across thousands of applications, not a study per system. The ones that change land on one target reference architecture, so the agency builds and authorizes a pattern once and reuses it. Their data moves with proof that nothing was lost. Generative and agentic AI join the architecture only with an identity and an accountable owner for every agent. And the whole portfolio runs under standards, patterns and review gates that produce the evidence federal compliance asks for, mapped to the TOGAF and Zachman frameworks architects already use, and delivered in waves.

## Why, what, who, how

| | Question | Chapters |
|---|---|---|
| **Why** | Why is application modernization a portfolio decision, not a rewrite? | [01](01-a-portfolio-not-a-rewrite.md) |
| **What** | Triage, the target reference architecture, moving the data, generative and agentic AI, and compliance by design | [02](02-triaging-the-portfolio.md), [03](03-the-target-reference-architecture.md), [04](04-moving-the-data.md), [05](05-generative-and-agentic-ai.md), [06](06-compliance-by-design.md) |
| **Who** | Who governs the architecture: the review board, standards, patterns and gates | [07](07-who-governs-the-architecture.md) |
| **How** | The reference implementation, the TOGAF and Zachman mapping, running the portfolio in waves, and the identity remediation work packages | [08](08-the-reference-implementation.md), [09](09-togaf-and-zachman.md), [10](10-running-the-portfolio-in-waves.md) |

Appendices: [A — Identity remediation work packages](appendix-a-identity-remediation-work-packages.md) · [B — Shutting down a retired or replaced application](appendix-b-shutting-down-a-retired-application.md)

## Reading paths

- **Executives, CIOs and portfolio owners (20 minutes):** Chapters 01, 02 and 10.
- **Enterprise and solution architects:** Chapters 03, 07 and 09.
- **Database and data teams:** Chapter 04, with [Book 06](../b06-data-platform/index.md) when the target is SQL Server.
- **AI and application teams:** Chapters 05 and 08, with [Book 17](../b17-ai-identity/index.md).
- **ISSOs, privacy officers and authorizing officials:** Chapter 06, with [Book 14](../b14-compliance/index.md).
- **Identity engineers fixing application findings:** Chapter 02's [identity and access intake fields](02-triaging-the-portfolio.md#identity-and-access-intake-fields), Chapter 10's [identity remediation factory](10-running-the-portfolio-in-waves.md#identity-remediation-factory) and Appendix A.

## Where this book sits in the workbook

This is Book 18 of the [Federal Modernization Workbook](../index.md). The program's phases and gates, which the waves in Chapter 10 follow, are in [Book 01, Chapter 12](../b01-transformation-arc/12-migration-roadmap.md); decision rights in [Book 00, Chapter 07](../b00-orientation/07-who-runs-the-program.md). The identity side of a SQL Server target, from Windows Authentication to Microsoft Entra ID and connection strings, is [Book 06](../b06-data-platform/index.md). The cloud boundary the target platform runs in is [Book 10](../b10-cloud-boundary/index.md); change control and provenance [Book 13](../b13-governance/index.md); authorization, supply chain and privacy controls [Book 14](../b14-compliance/index.md); and identities and owners for AI agents [Book 17](../b17-ai-identity/index.md).

{{< include ../b00-orientation/_implementation-conventions.md >}}

## Chapters

::: {#chapters}
:::

<!-- revisions:start: generated by scripts/generate_revisions.py from data/editions.yml; edit those, not this section -->

## Version and revision history {#version-history}

**Version 2.5**, in [edition 2026.12.4](../../about/archive.md#edition-2026-12-4) (December 10, 2026). Every edition is kept on the [Archive](../../about/archive.md) page; every change between editions is in the [commit history](https://github.com/WhalerMike/modernization-workbook/commits/main/docs/books/b18-application-modernization).

| Version | Edition | Date | Changes |
|---|---|---|---|
| 2.5 | [2026.12.4](../../about/archive.md#edition-2026-12-4) | 2026-12-10 | Record edition 2026.12.3: ZTA and Book 11 decks re-recorded, zta-results -Detail ([#1004](https://github.com/WhalerMike/modernization-workbook/pull/1004)) |
| 2.4 | [2026.12.3](../../about/archive.md#edition-2026-12-3) | 2026-12-10 | Record edition 2026.12.2: the 8 re-recorded decks ([#988](https://github.com/WhalerMike/modernization-workbook/pull/988)) |
| 2.3 | [2026.12.2](../../about/archive.md#edition-2026-12-2) | 2026-12-06 | Record edition 2026.12.1: every deck with a video, and the narration audio on a companion Release ([#986](https://github.com/WhalerMike/modernization-workbook/pull/986)) |
| 2.2 | [2026.12.1](../../about/archive.md#edition-2026-12-1) | 2026-12-06 | Record edition 2026.12: 42 re-recorded decks, every published deck and the Word editions ([#983](https://github.com/WhalerMike/modernization-workbook/pull/983)) |
| 2.1 | [2026.12](../../about/archive.md#edition-2026-12) | 2026-12-05 | Record Release 2.0 (edition 2026.11.5, the baseline) ([#494](https://github.com/WhalerMike/modernization-workbook/pull/494)); Held items, books-b: Books 12, 16, 18 and 19 after the baseline ([#497](https://github.com/WhalerMike/modernization-workbook/pull/497)); Source watch 2026-11-02: Books 12-19 and the rest ([#509](https://github.com/WhalerMike/modernization-workbook/pull/509)); Deck pass (books): decks match their pages after the Nov 9 PRs ([#524](https://github.com/WhalerMike/modernization-workbook/pull/524)); WIP: Learn gaps b16-19-rest (citations, small additions, app proxy and secure hybrid access) ([#542](https://github.com/WhalerMike/modernization-workbook/pull/542)); Zero Trust closure, Phase 1: conventions (Book 00 Appendix D), Book 11 closure method, coverage tracker ([#555](https://github.com/WhalerMike/modernization-workbook/pull/555)); ZTA closure: Books 13 and 18, application governance, secrets, drift exports and remediation factory ([#566](https://github.com/WhalerMike/modernization-workbook/pull/566)); ZTA closure, Phase 4: Books 15 to 19 (conventions on procedure sections; nav, Book 20 and Book 04 links) ([#576](https://github.com/WhalerMike/modernization-workbook/pull/576)); and 21 more ([all changes](https://github.com/WhalerMike/modernization-workbook/compare/edition-2026.11.5...edition-2026.12)) |
| 2.0 | [2026.11.5](../../about/archive.md#edition-2026-11-5) | 2026-11-08 | Release 2.0, the baseline: checked against every other book; Draft becomes Baseline; Edition 2026.11.4: record the edition and point deck links at it ([#362](https://github.com/WhalerMike/modernization-workbook/pull/362)); Book 18: fix confirmed crosswalk errors (rule 7 override, dependency axis and scoring, cross-chapter pointers, decision rights) ([#381](https://github.com/WhalerMike/modernization-workbook/pull/381)); Book 18: fix inconsistency findings (triage record, sponsor, gates, roles, dates) ([#440](https://github.com/WhalerMike/modernization-workbook/pull/440)); Decisions fix pass for Books 13 to 19: Book 18 gates and roles, Db2 spelling, Book 15 approvers, Book 16 criteria, Book 17 roles, Book 13 drift mapping ([#456](https://github.com/WhalerMike/modernization-workbook/pull/456)); Db2 spelling: Downloads, home page, app-modernization example, Book 18 brief and verification ([#458](https://github.com/WhalerMike/modernization-workbook/pull/458)); Decks: match Books 04, 16 and 18 pages after the Nov 7 decisions passes ([#460](https://github.com/WhalerMike/modernization-workbook/pull/460)); Re-render five videos after the #460 deck wording changes ([#461](https://github.com/WhalerMike/modernization-workbook/pull/461)); and 6 more ([all changes](https://github.com/WhalerMike/modernization-workbook/compare/edition-2026.11.4...edition-2026.11.5)) |
| 1.5 | [2026.11.4](../../about/archive.md#edition-2026-11-4) | 2026-11-05 | Sweep stale wording, and link sources on every deck ([#361](https://github.com/WhalerMike/modernization-workbook/pull/361)) |
| 1.4 | [2026.11.3](../../about/archive.md#edition-2026-11-3) | 2026-11-05 | Book decks: narration names the book or the original source, and 68 videos re-exported ([#344](https://github.com/WhalerMike/modernization-workbook/pull/344)) |
| 1.3 | [2026.11.2](../../about/archive.md#edition-2026-11-2) | 2026-11-02 | Section 508: accessibility gates in Books 18 and 16, notes in Books 04 and 15 ([#314](https://github.com/WhalerMike/modernization-workbook/pull/314)); Privacy for workforce identity: Book 03 Chapter 14, and privacy sections in six books ([#317](https://github.com/WhalerMike/modernization-workbook/pull/317)) |
| 1.2 | [2026.11.1](../../about/archive.md#edition-2026-11-1) | 2026-11-01 | Edition 2026.11: record the edition, and publish the four gate-level decks and videos ([#282](https://github.com/WhalerMike/modernization-workbook/pull/282)) |
| 1.1 | [2026.11](../../about/archive.md#edition-2026-11) | 2026-11-01 | Move the decks and narration audio out of git, onto edition 2026.10 ([#260](https://github.com/WhalerMike/modernization-workbook/pull/260)); Retire Research: move each page to a home by type (guides, training, reference, evaluations, explainers) ([#269](https://github.com/WhalerMike/modernization-workbook/pull/269)) |
| 1.0 | [2026.10](../../about/archive.md#edition-2026-10) | 2026-10-31 | First edition (5 merged changes since the book began) |

: Versions of this book, newest first {.striped .hover}

<!-- revisions:end -->
