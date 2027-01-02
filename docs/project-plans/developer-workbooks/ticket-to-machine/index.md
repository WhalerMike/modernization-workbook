---
title: "Building Ticket-to-Machine"
subtitle: "A developer workbook for the Ticket-to-Machine loop on ServiceNow and SailPoint"
description: "A developer workbook for the Ticket-to-Machine loop on ServiceNow and SailPoint Identity Security Cloud: a code-first companion for the developers who build the typed identity finding, the ServiceNow and SailPoint clients and their least privilege, drift events raised as typed tasks, the re-read rule that closes a finding only on evidence, the drift reconciliation, the evidence records an ISSO reads, the one-writer-per-attribute check, and a runbook that deploys the kit to a test environment and then to production. Each chapter builds tested code in the repository's examples folder, runs a lab against fixtures with no tenant, then a step in a ServiceNow developer instance or a SailPoint sandbox, and lists the verified vendor facts, the federal requirements and evidence, the dangers and a checklist."
doc-type: section-landing
fmw-eyebrow: "Projects · Developer workbook"
audience: [Technical]
family: dw-ticket-to-machine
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
lifecycle_review: 2027-05-01
review-status: approved
reviewed-sha256: 6f09acb286292bddc2971661feba122705633cae12354b73070fb0e39e594448
last-reviewed: 2027-01-01
---
# Building Ticket-to-Machine {.unnumbered}

*A developer workbook for the Ticket-to-Machine loop on ServiceNow and SailPoint*

![The workbook in one picture.](../../../images/diagrams/workbooks/art/dw-ttm-path.png){#fig-dw-ttm-path fig-alt="Chapter overview. Build the Loop, Piece by Piece: Nine chapters. Each one adds working code. Part 1, The task: Chapters 1 to 3. What a good task looks like; Small keys only. Part 2, The loop: Chapters 4 to 6. A change makes a task; Look again, then close; Find what was missed. Part 3, The proof: Chapters 7 and 8. Records nobody can edit; One writer for each fact. Part 4, Go live: Chapter 9. Test, then production. Almost every chapter has two labs: Lab 1 (On your laptop, with made-up data); Lab 2 (In a test system). Start with Chapter 1. Everything else uses its task."}

::: {.callout-important appearance="default"}
## Status: approved
All nine chapters are written. This page was approved in the owner's review of the November 2, 2026 packet, and an approved page that changes goes back on the weekly source watch issue's list. Chapters 01 to 08 have narrated tours, recorded on November 1, 2026; Chapter 09 has none. Every vendor fact was checked against ServiceNow's, SailPoint's or Microsoft's own documentation, or the FedRAMP Marketplace, on November 1, 2026 (Chapter 09 on November 2, 2026) and carries a note, and each chapter keeps its verification log in the repository. The code is illustrative. Its tests pass against fixtures and mocked responses, but it has not been run against a live ServiceNow instance or SailPoint tenant, and nobody has yet followed Chapter 09's deployment runbook on one.
:::

::: {.callout-note}
## An example, not an endorsement
[Book 13's Ticket-to-Machine loop](../../../books/b13-governance/appendix-b-ticket-to-machine-reference.md) is vendor-neutral on purpose. This workbook builds it on two named products, ServiceNow and SailPoint Identity Security Cloud (ISC), because the program's example guide and kit use them. Other products can fill the same slots, and naming these is not a recommendation by any agency.
:::

[Book 13, Chapter 10](../../../books/b13-governance/10-ticket-to-machine.md) argues that a ticket should authorize a machine, not send a person to a console, and that a finding closes only when a re-read proves the result. [Appendix B](../../../books/b13-governance/appendix-b-ticket-to-machine-reference.md) gives the loop, the five-clause request chain, the lanes, the tempo and the evidence record. The example guide [Ticket-to-Machine on ServiceNow and SailPoint](../../../books/guides/ttm-servicenow-sailpoint.md) walks that loop through two products and finds four gaps between them and the loop. The implementation example [Integrating ServiceNow and SailPoint (Pass 1)](../../../books/guides/snow-sailpoint-integration-kit.md) explains a kit of scripts, [`examples/servicenow-sailpoint`](https://github.com/WhalerMike/modernization-workbook/tree/main/examples/servicenow-sailpoint), that has three builds covering four of the loop's five steps. Those say what the loop must do and what the kit does. They don't teach a developer to extend, test and ship that code.

This workbook does. It is code first. Each chapter starts from the code already in the kit, adds what the chapter needs, with tests, and runs a lab on a laptop against the kit's fixtures with no tenant at all. Then it gives the smallest step in a ServiceNow Personal Developer Instance or a SailPoint sandbox tenant, with a way to back it out. Each lists the vendor facts the code depends on (endpoints, authentication, the least-privileged role or scope, FedRAMP status), footnoted to the vendor's own page with the date it was read, then what the chapter's output proves and for whom, the dangers and a checklist.

The estate is a FedRAMP Moderate civilian one: ServiceNow's Government Community Cloud (FedRAMP High) as the front door and the record, SailPoint ISC (FedRAMP Moderate) for identity governance,[^ttmi-fedramp] and Microsoft 365 GCC for the directory, which uses the worldwide endpoints `login.microsoftonline.com` and `graph.microsoft.com`.[^ttmi-deployments] Every chapter says where an endpoint or a feature's availability matters.

## The pieces and how they connect

| Piece | What it is | Where |
|---|---|---|
| Book chapters | The vendor-neutral design: the tempo, the qualifying change classes, the actuation ladder and the five-clause chain, the lanes and the evidence record | [Book 13, Chapter 10](../../../books/b13-governance/10-ticket-to-machine.md) and [Appendix B](../../../books/b13-governance/appendix-b-ticket-to-machine-reference.md); the drift classes in [Book 03, Chapter 11](../../../books/b03-hr-identity/11-drift-metrics-and-evidence.md) |
| Example guide | The loop on ServiceNow and SailPoint, the four gaps, and each product's federal status | [Ticket-to-Machine on ServiceNow and SailPoint](../../../books/guides/ttm-servicenow-sailpoint.md) |
| Implementation example | Pass 1 of the kit: drift to a typed task, the re-read rule, the drift reconciliation; and what Pass 2 plans | [Integrating ServiceNow and SailPoint (Pass 1)](../../../books/guides/snow-sailpoint-integration-kit.md) |
| Developer workbook | This workbook: nine chapters, eight building on the kit with labs and tests and a deployment runbook for a test environment and production | [Chapters](#chapters-table) below |
| Code | The kit: ISC workflows, the ServiceNow Scripted REST resource and business rule, Python and PowerShell clients, fixtures and tests, and this workbook's additions | [`examples/servicenow-sailpoint` on GitHub](https://github.com/WhalerMike/modernization-workbook/tree/main/examples/servicenow-sailpoint) |
| Decks and videos | The narrated deck for Book 13's Appendix B, the narrated research deck for the example guide, and the guide's two-part implementation series | [Presentations](../../../presentations/index.md#reference-b13) · [Implementation series](../../../presentations/index.md#implementation-ttm-servicenow-sailpoint-part-1) · [▶ Watch the example guide's deck](../../../presentations/watch.html?v=Research_TTM_ServiceNow_SailPoint_Narrated) |
| Story deck | One narrated deck, about 21 minutes, that follows one fictional person's drifted department through every chapter, with the kit's own fixtures, a "Try it" command and a one-question check per scene | *One Drift Case, End to End*: [Deck](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/TTM_Story_One_Drift_Case.pptx) · [Narrated deck](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/TTM_Story_One_Drift_Case_Narrated.pptx) (about 21 minutes, captions) · [▶ Watch](../../../presentations/watch.html?v=TTM_Story_One_Drift_Case_Narrated) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/TTM_Story_One_Drift_Case_Narrated.mp4) |
| Training | A learning path built from the example guide, the decks and this workbook's labs: seven modules with exercises and knowledge checks | [Learning path: Ticket-to-Machine on ServiceNow and SailPoint](../../../training/ticket-to-machine/index.md) |
| Word edition | This workbook as one document | [building-ticket-to-machine-bundle.docx](../../../../downloads/building-ticket-to-machine-bundle.docx) |

How they connect: the book chapters set what the loop must prove. The example guide says where the two products fall short of it. The implementation example says what the kit builds to close the gap. This workbook builds on the kit, chapter by chapter, and every chapter's lab runs the kit's own code. The decks present the book and the guide; the [training path](../../../training/ticket-to-machine/index.md) links this workbook's labs rather than repeating them.

## How each chapter is built

| Section | What it holds |
|---|---|
| Goal and audience | What you will build, and who should read it |
| The code | What exists in the kit, what this chapter adds, and the tests |
| Lab 1: fixtures, no tenant | Commands that run on a laptop against the kit's fixtures, with the expected output. Every one was run before it was written down |
| Lab 2: a test instance | The smallest step in a ServiceNow Personal Developer Instance or a SailPoint sandbox, and how to back it out. Not run by the authors |
| The verified facts | Endpoints, authentication, the least-privileged role or scope, FedRAMP status, each footnoted to the vendor's page |
| Federal requirements and evidence | What the chapter's output proves, for which control or requirement, and who keeps it |
| Dangers | What breaks in production, and the guard the code has for it |
| Checklist | What a reviewer checks before the code ships |

*Design guidance* marks the workbook's own recommendations, which the agency adopts or changes; *(inference)* marks a mapping the vendor doesn't state. Where a vendor's documentation doesn't settle a point, the chapter says so under "What couldn't be verified" and the kit's README keeps it on the verify list.

## Chapters {#chapters-table}

The arc follows the loop's five steps and the kit's three builds. Chapter 01 sets the record every other chapter writes or reads. Chapters 02 and 03 build the two clients and fix their least privilege before any call is made. Chapters 04 to 06 are the kit's Builds 1 to 3. Chapter 07 turns closed findings into the evidence an ISSO reads, and Chapter 08 builds the one Pass 2 check that runs offline today. Chapter 09 is the runbook that takes the kit from a developer instance to a test environment and then to production.

| # | Chapter | Loop step | Builds on | What you build | Status |
|---|---|---|---|---|---|
| 01 | [The loop and the typed task](01-the-loop-and-the-typed-task.md) | 3 Raise a typed task | The data contract in the kit's README and the Scripted REST script | `finding_contract.py`: the contract checked before posting, mirrored from the script by a test; the de-duplication key and the tempo | Written |
| 02 | [The ServiceNow client and least privilege](02-servicenow-client-and-least-privilege.md) | 3, 5 | `kit_common.py` (tokens, paging, retries) | `config/calls.json`, every call with its task and least privilege; `kit_calls.py`; a test that fails on any undeclared call; the ServiceNow roles split by task | Written |
| 03 | [The SailPoint client and its scopes](03-sailpoint-client-and-scopes.md) | 1, 2, 5 | `kit_common.py`'s ISC token, search and list paging | The ISC and Graph rows of the call list, and a comparison of an API client's granted scopes with what each task needs | Written |
| 04 | [Drift to a typed task](04-drift-to-a-typed-task.md) | 2, 3 (Build 1) | The ISC workflows and the Scripted REST resource | `workflow_payload.py`: each workflow's body resolved against a sample event and checked; two fixes, multivalued changes reverted and the attribute in the de-duplication key | Written |
| 05 | [The re-read rule](05-the-re-read-rule.md) | 5 (Build 2, Gap 1) | The business rule and `reread_verification.py` | An offline mode over saved records and reads, and a guard that never verifies an intended state with nothing to check | Written |
| 06 | [Drift reconciliation](06-drift-reconciliation.md) | 1, 2 (Build 3) | `identity_drift.py` | `drift_compare.py`: run over run, new, persisting and resolved, refusing runs that computed different classes | Written |
| 07 | [Evidence records for Book 13 and the ISSO](07-evidence-records.md) | 5, clause 5 | The re-read client's evidence and Book 13's record shape | `evidence_export.py`: one record per closed finding, integrity and window checks, a manifest and a hash chain, and a verifier | Written |
| 08 | [One writer per attribute](08-one-writer-per-attribute.md) | Pass 2, gap 4 | The kit page's plan for Pass 2 | `writer_check.py`: Entra inbound provisioning's mappings and SailPoint's provisioning policies compared, offline | Written |
| 09 | [Deploying to test and production](09-deploying-to-test-and-production.md) | 1, 2, 3 and 5, gates G1, G3, G4, G6 and G7 | Chapters 01 to 08 and the guide's gates and rollback | The runbook, and `deploy/`: one settings file per environment, a pre-flight check, the workflows rendered per environment, a synthetic-worker smoke test, a rollback plan and check | Written; not run live |

Pass 2's other items, one approver per authority class, change records on demand, the SailPoint half of the evidence export and email intake, need a live instance or product internals the documentation doesn't give, so no chapter builds them yet.

<!-- tour:begin (generated by the tour build; not part of the reviewed page) -->

## Narrated chapter tours

Chapters 01 to 08 each have a narrated tour: a deck in Why, What, Who and How order, a self-running edition with captions, and a video. The tours were recorded between November 1, 2026 and November 16, 2026 from the approved chapters, and a tour is re-recorded when its chapter changes. All of them are also on the [Watch page](../../../presentations/watch.md).

| # | Chapter | Watch | Length | Deck | Narrated deck |
|---|---|---|---|---|---|
| 01 | [The Loop and the Typed Task](01-the-loop-and-the-typed-task.md) | [▶ Watch](../../../presentations/watch.html?v=DW_TTM_01_Loop_Typed_Task_Narrated) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/DW_TTM_01_Loop_Typed_Task_Narrated.mp4) | 10 min | [DW_TTM_01_Loop_Typed_Task.pptx](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_TTM_01_Loop_Typed_Task.pptx) | [Narrated](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_TTM_01_Loop_Typed_Task_Narrated.pptx) |
| 02 | [The ServiceNow Client and Least Privilege](02-servicenow-client-and-least-privilege.md) | [▶ Watch](../../../presentations/watch.html?v=DW_TTM_02_ServiceNow_Least_Privilege_Narrated) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/DW_TTM_02_ServiceNow_Least_Privilege_Narrated.mp4) | 9 min | [DW_TTM_02_ServiceNow_Least_Privilege.pptx](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_TTM_02_ServiceNow_Least_Privilege.pptx) | [Narrated](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_TTM_02_ServiceNow_Least_Privilege_Narrated.pptx) |
| 03 | [The SailPoint Client and Its Scopes](03-sailpoint-client-and-scopes.md) | [▶ Watch](../../../presentations/watch.html?v=DW_TTM_03_SailPoint_Scopes_Narrated) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/DW_TTM_03_SailPoint_Scopes_Narrated.mp4) | 10 min | [DW_TTM_03_SailPoint_Scopes.pptx](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_TTM_03_SailPoint_Scopes.pptx) | [Narrated](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_TTM_03_SailPoint_Scopes_Narrated.pptx) |
| 04 | [Drift to a Typed Task](04-drift-to-a-typed-task.md) | [▶ Watch](../../../presentations/watch.html?v=DW_TTM_04_Drift_Typed_Task_Narrated) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/DW_TTM_04_Drift_Typed_Task_Narrated.mp4) | 10 min | [DW_TTM_04_Drift_Typed_Task.pptx](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_TTM_04_Drift_Typed_Task.pptx) | [Narrated](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_TTM_04_Drift_Typed_Task_Narrated.pptx) |
| 05 | [The Re-read Rule](05-the-re-read-rule.md) | [▶ Watch](../../../presentations/watch.html?v=DW_TTM_05_Reread_Rule_Narrated) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/DW_TTM_05_Reread_Rule_Narrated.mp4) | 10 min | [DW_TTM_05_Reread_Rule.pptx](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_TTM_05_Reread_Rule.pptx) | [Narrated](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_TTM_05_Reread_Rule_Narrated.pptx) |
| 06 | [Drift Reconciliation](06-drift-reconciliation.md) | [▶ Watch](../../../presentations/watch.html?v=DW_TTM_06_Drift_Reconciliation_Narrated) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/DW_TTM_06_Drift_Reconciliation_Narrated.mp4) | 9 min | [DW_TTM_06_Drift_Reconciliation.pptx](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_TTM_06_Drift_Reconciliation.pptx) | [Narrated](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_TTM_06_Drift_Reconciliation_Narrated.pptx) |
| 07 | [Evidence Records for Book 13 and the ISSO](07-evidence-records.md) | [▶ Watch](../../../presentations/watch.html?v=DW_TTM_07_Evidence_Records_Narrated) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/DW_TTM_07_Evidence_Records_Narrated.mp4) | 9 min | [DW_TTM_07_Evidence_Records.pptx](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_TTM_07_Evidence_Records.pptx) | [Narrated](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_TTM_07_Evidence_Records_Narrated.pptx) |
| 08 | [One Writer per Attribute](08-one-writer-per-attribute.md) | [▶ Watch](../../../presentations/watch.html?v=DW_TTM_08_One_Writer_Per_Attribute_Narrated) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/DW_TTM_08_One_Writer_Per_Attribute_Narrated.mp4) | 9 min | [DW_TTM_08_One_Writer_Per_Attribute.pptx](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_TTM_08_One_Writer_Per_Attribute.pptx) | [Narrated](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_TTM_08_One_Writer_Per_Attribute_Narrated.pptx) |

<!-- tour:end -->

## Reading paths

- **Developers new to the loop:** [Book 13, Appendix B](../../../books/b13-governance/appendix-b-ticket-to-machine-reference.md) for the loop and the evidence record, then Chapter 01.
- **Developers building the ServiceNow side:** Chapters 01, 02, 04 and 05, in that order.
- **Identity engineers on the SailPoint side:** Chapters 03, 04 and 06, then 08.
- **ISSOs and reviewers of the code:** Chapter 07, then the checklist and the federal requirements section of every chapter.
- **Deployers and change managers:** Chapter 09, after Chapters 02 and 03 for the integration identities.

## Where this workbook sits

This is one of the [developer workbooks](../index.md) under Projects in the Federal Modernization Workbook. Its design is [Book 13](../../../books/b13-governance/index.md), Chapter 10 and Appendix B; its drift classes are [Book 03, Chapter 11](../../../books/b03-hr-identity/11-drift-metrics-and-evidence.md)'s; its intake and authority split are [Book 15, Chapter 03](../../../books/b15-day2-operations/03-intake-triage-and-routing.md)'s. The loop's actuation ceiling for each pilot class is decision D-M4 in the [Continuous Monitoring project plan](../../continuous-monitoring.md). Where an agency has no identity governance product, [Book 15, Chapter 13](../../../books/b15-day2-operations/13-building-day-two-automation-in-house.md) describes building the ServiceNow side in house; this workbook's ServiceNow chapters apply there too.

## Chapters

::: {#chapters}
:::

<!-- revisions:start: generated by scripts/generate_revisions.py from data/editions.yml; edit those, not this section -->

## Version and revision history {#version-history}

**Version 2.5**, in [edition 2026.12.4](../../../about/archive.md#edition-2026-12-4) (December 10, 2026). Every edition is kept on the [Archive](../../../about/archive.md) page; every change between editions is in the [commit history](https://github.com/WhalerMike/modernization-workbook/commits/main/docs/project-plans/developer-workbooks/ticket-to-machine).

| Version | Edition | Date | Changes |
|---|---|---|---|
| 2.5 | [2026.12.4](../../../about/archive.md#edition-2026-12-4) | 2026-12-10 | Record edition 2026.12.3: ZTA and Book 11 decks re-recorded, zta-results -Detail ([#1004](https://github.com/WhalerMike/modernization-workbook/pull/1004)) |
| 2.4 | [2026.12.3](../../../about/archive.md#edition-2026-12-3) | 2026-12-10 | Record edition 2026.12.2: the 8 re-recorded decks ([#988](https://github.com/WhalerMike/modernization-workbook/pull/988)); Ticket to Machine: Node.js 24 or later (LTS), not 18 ([#991](https://github.com/WhalerMike/modernization-workbook/pull/991)) |
| 2.3 | [2026.12.2](../../../about/archive.md#edition-2026-12-2) | 2026-12-06 | Record edition 2026.12.1: every deck with a video, and the narration audio on a companion Release ([#986](https://github.com/WhalerMike/modernization-workbook/pull/986)) |
| 2.2 | [2026.12.1](../../../about/archive.md#edition-2026-12-1) | 2026-12-06 | Record edition 2026.12: 42 re-recorded decks, every published deck and the Word editions ([#983](https://github.com/WhalerMike/modernization-workbook/pull/983)) |
| 2.1 | [2026.12](../../../about/archive.md#edition-2026-12) | 2026-12-05 | Record Release 2.0 (edition 2026.11.5, the baseline) ([#494](https://github.com/WhalerMike/modernization-workbook/pull/494)); TTM kit: orphan_account is a human-decision class ([#504](https://github.com/WhalerMike/modernization-workbook/pull/504)); Source watch 2026-11-09: dw-res ([#507](https://github.com/WhalerMike/modernization-workbook/pull/507)); Approve 43 gated pages (Nov 9, after the held items and Source watch) ([#514](https://github.com/WhalerMike/modernization-workbook/pull/514)); GCC Moderate only: remove GCC High and DoD (plans-ref) ([#615](https://github.com/WhalerMike/modernization-workbook/pull/615)); GCC Moderate only: remove GCC High and DoD (kits) ([#621](https://github.com/WhalerMike/modernization-workbook/pull/621)); Developer workbooks: match test counts to the kits ([#636](https://github.com/WhalerMike/modernization-workbook/pull/636)); Deck pass 3: videos and manifest (chapter tours) ([#640](https://github.com/WhalerMike/modernization-workbook/pull/640)); and 8 more ([all changes](https://github.com/WhalerMike/modernization-workbook/compare/edition-2026.11.5...edition-2026.12)) |
| 2.0 | [2026.11.5](../../../about/archive.md#edition-2026-11-5) | 2026-11-08 | Release 2.0, the baseline: checked against every other book; Draft becomes Baseline; Edition 2026.11.4: record the edition and point deck links at it ([#362](https://github.com/WhalerMike/modernization-workbook/pull/362)); Review gate ignores the edition tag in deck links; four decks build again ([#363](https://github.com/WhalerMike/modernization-workbook/pull/363)); Reword the evidence export summary: closed, not closed on a re-read ([#384](https://github.com/WhalerMike/modernization-workbook/pull/384)); Workbooks HR and ticket-to-machine: fix confirmed crosswalk errors (pre-flight order, test evidence, VK-HR-06 limit, JW rule count, ISC clients) ([#409](https://github.com/WhalerMike/modernization-workbook/pull/409)); Apply the open-choice decisions: text, plans, training, reference, register ([#416](https://github.com/WhalerMike/modernization-workbook/pull/416)); HR-driven identity and Ticket-to-Machine workbooks: fix inconsistency findings ([#449](https://github.com/WhalerMike/modernization-workbook/pull/449)); Approve 116 gated pages (Nov 7); fix RMF map stale-review test ([#457](https://github.com/WhalerMike/modernization-workbook/pull/457)); and 1 more ([all changes](https://github.com/WhalerMike/modernization-workbook/compare/edition-2026.11.4...edition-2026.11.5)) |
| 1.4 | [2026.11.4](../../../about/archive.md#edition-2026-11-4) | 2026-11-05 | Approve ten pages on Mike's word, and drop two names from the briefs ([#360](https://github.com/WhalerMike/modernization-workbook/pull/360)) |
| 1.3 | [2026.11.3](../../../about/archive.md#edition-2026-11-3) | 2026-11-05 | Review gate: Mike's approval of the 53 pages in the November 2 review packet ([#334](https://github.com/WhalerMike/modernization-workbook/pull/334)) |
| 1.2 | [2026.11.2](../../../about/archive.md#edition-2026-11-2) | 2026-11-02 | Ticket-to-Machine: real kit output in the labs and on the tours' Lab 1 slides ([#288](https://github.com/WhalerMike/modernization-workbook/pull/288)); HR-Driven Identity labs: exact commands for every step, real output, commands lists ([#293](https://github.com/WhalerMike/modernization-workbook/pull/293)); Ticket-to-Machine: federal requirements, KSIs and evidence for every scripted kit action ([#301](https://github.com/WhalerMike/modernization-workbook/pull/301)); Building Ticket-to-Machine, Chapter 09: deploying to test and production ([#302](https://github.com/WhalerMike/modernization-workbook/pull/302)) |
| 1.1 | [2026.11.1](../../../about/archive.md#edition-2026-11-1) | 2026-11-01 | Edition 2026.11: record the edition, and publish the four gate-level decks and videos ([#282](https://github.com/WhalerMike/modernization-workbook/pull/282)); Building Ticket-to-Machine: a narrated story deck and eight chapter tours (sources) ([#283](https://github.com/WhalerMike/modernization-workbook/pull/283)) |
| 1.0 | [2026.11](../../../about/archive.md#edition-2026-11) | 2026-11-01 | Building Ticket-to-Machine: a developer workbook with labs ([#275](https://github.com/WhalerMike/modernization-workbook/pull/275)); Learning path: Ticket-to-Machine on ServiceNow and SailPoint ([#277](https://github.com/WhalerMike/modernization-workbook/pull/277)); Learning path: HR-Driven Identity in Microsoft Entra ID ([#278](https://github.com/WhalerMike/modernization-workbook/pull/278)); Gate-level deck series for HR-Driven Identity and Ticket-to-Machine (sources) ([#280](https://github.com/WhalerMike/modernization-workbook/pull/280)) |

: Versions of this workbook, newest first {.striped .hover}

<!-- revisions:end -->

[^ttmi-fedramp]: FedRAMP Marketplace data, <https://www.fedramp.gov/marketplace/products.json> (last change November 1, 2026): ServiceNow Government Community Cloud (F1305072116), FedRAMP Certified, High, JAB, authorized August 12, 2019; SailPoint Identity Security Cloud (FR2001938710A), FedRAMP Certified, Moderate, agency path, authorized June 5, 2024 (read November 1, 2026).
[^ttmi-deployments]: Microsoft Learn, "Microsoft Graph national cloud deployments," service root endpoints, <https://learn.microsoft.com/graph/deployments> (read November 1, 2026).
