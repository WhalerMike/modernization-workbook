---
title: "Building Privileged Access"
subtitle: "A developer workbook for the Privileged Access & Administrative Identity project"
description: "A developer workbook for the Privileged Access & Administrative Identity project: a code-first companion for the developers who build its inventory, emergency access checks, PIM settings as code, Conditional Access for administrators, access reviews and evidence. Each chapter starts from Microsoft Learn and Microsoft's own samples, builds tested code in the repository's examples folder, runs a lab against fixtures with no tenant, then a step in a test tenant, and lists the verified Graph and Azure facts, the dangers and a checklist."
doc-type: section-landing
fmw-eyebrow: "Projects · Developer workbook"
audience: [Technical]
family: dw-privileged-access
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
review-status: approved
reviewed-sha256: 7300ab339b632fdb3d20f0e1d811094187925b085c0ff49d4234110058eff3d2
last-reviewed: 2027-01-01
---
# Building Privileged Access {.unnumbered}

*A developer workbook for the Privileged Access & Administrative Identity project*

![The workbook in one picture.](../../../images/diagrams/workbooks/art/dw-pa-path.png){#fig-dw-pa-path fig-alt="Chapter overview. Build It So Nobody Is Locked Out: Nine chapters. The order matters. Part 1, Look: Chapters 1 and 2. Who has power now?; Emergency accounts first. Part 2, Set the gate: Chapters 3 and 4. A strong sign-in; Ask, and get a yes. Part 3, Cover it all: Chapters 5 to 7. Groups; Azure; Ask again each month or quarter. Part 4, Prove it: Chapters 8 and 9. Every use, on record; Test, then production. Almost every chapter has two labs: Lab 1 (On your laptop, with no tenant); Lab 2 (In a test tenant). Emergency accounts first. Then everything else."}

::: {.callout-important appearance="default"}
## Status: approved
All nine chapters are written and approved. Narrated tours were recorded on November 2, 2026 for Chapters 01 to 08. Chapter 09, the deployment runbook, hasn't been run against a live tenant. An approved page that changes goes back on the weekly source watch issue's list for review. Every external claim carries a note and a read date against Microsoft Learn or a workbook chapter, and each chapter keeps its verification log in the repository. The code is illustrative. Its tests pass against fixtures, but it has not been run against a production tenant.
:::

The [Privileged Access & Administrative Identity project](../../privileged-access.md) builds the privileged half of [Book 04](../../../books/b04-access/index.md): emergency access first, then PIM self-request with approval for one role class, then every tier, then the evidence and the residual risk. Its operator material already exists: Book 04's [privileged tiers](../../../books/b04-access/04-privileged-roles-and-tiers.md), the [PIM build](../../../books/b04-access/08-pim-self-request-with-approval.md), the [role settings reference](../../../books/b04-access/appendix-b-pim-role-settings.md), the [reviews](../../../books/b04-access/09-access-governance.md) and [access as code](../../../books/b04-access/10-access-as-code-and-evidence.md), and the project plan with its gates. Those tell an operator what to configure and how to prove it. They don't teach anyone to build the software that reads the privileged estate, holds its settings as reviewed code, and hands the ISSO evidence a reviewer can check.

This workbook is for the developers who build that software. It is code first, and it starts from Microsoft. Each chapter begins with Microsoft Learn's own procedure or sample, runs it offline against fakes, and builds only what it leaves out, in the repository's [`examples`](https://github.com/WhalerMike/modernization-workbook/tree/main/examples) folder, with tests. Each has a lab that runs on a laptop against fixtures with no tenant at all, then a short step in a test tenant with a way to back it out. Each lists the Graph and Azure facts the code depends on (endpoints, the least-privileged permission, availability in GCC, release stage), footnoted to Microsoft Learn with the date the page was read, then the dangers and a checklist. The last chapter is a runbook: it takes the kit from the labs to a live test tenant, then to production, with the same commands and one settings file per environment.

The target estate is Microsoft 365 GCC (Moderate) with commercial Azure. GCC uses the worldwide endpoints: `login.microsoftonline.com`, `graph.microsoft.com` and `management.azure.com`.[^pai-deployments] Every chapter says so where an endpoint matters.

## How each chapter is built

| Section | What it holds |
|---|---|
| Goal and audience | What you will build, and who should read it |
| Start with Microsoft's sample | What Learn or Microsoft's sample gives you, the pinned copy, and what it leaves to you, as a table of gaps pinned by tests |
| The code | The example it builds, what it adds to Microsoft's sample, and the tests |
| Lab 1: fixtures, no tenant | Steps you can run anywhere, with the expected output |
| Lab 2: test tenant | The smallest change a test tenant needs, and how to back it out |
| Verified facts | Endpoints, least-privileged permissions, GCC availability and release stage, each footnoted |
| Dangers | What breaks in production, and the guard the code has for it |
| Checklist | What a reviewer checks before the code ships |

*Design guidance* in this workbook is marked as such: it is the workbook's recommendation, which the agency adopts or changes, not a vendor statement. Preview and beta features carry their stage wherever they appear.

## Chapters

The outline follows the project plan's phases and Book 04, Chapter 08's build order, which the plan calls fixed: emergency access first, then the activation policy, then the role settings, "because switching on approval before the emergency accounts exist is the one sequence that locks the agency out."

| # | Chapter | Plan phase | Starts from | What you build | Status |
|---|---|---|---|---|---|
| 01 | [Privileged inventory as code](01-privileged-inventory-as-code.md) | Phase 0, A0.1, A0.2, Gate 0 | Learn's samples for listing Microsoft Entra role assignments (pinned in `examples/third_party/entra-role-assignments-page`), then `examples/privileged-access` | One read of every privileged assignment: Entra roles active and eligible, groups expanded to members, Azure role assignment and eligibility schedules, each row given a tier, findings for standing privilege, direct assignments, unnamed groups, unclassified roles, too many Global Administrators or subscription owners, and a manifest with a hash per file | Written |
| 02 | [Emergency access accounts as code](02-emergency-access-as-code.md) | Phase 0, A0.4; Phase 1, A1.1 | Learn's emergency access standard and its alert queries (pinned in `examples/third_party/entra-emergency-access-page`), then `examples/privileged-access` | A check of each account against the standard (cloud-only, permanent active Global Administrator, phishing-resistant methods only, excluded from every enforced policy, validated within 90 days), and the alert as an ARM template that also sees non-interactive sign-ins and audit events | Written |
| 03 | [Conditional Access for administrators and the activation gate](03-conditional-access-for-administrators.md) | Phase 1, A1.5; Phase 2, A2.3, A2.5 to A2.6 | Microsoft's Conditional Access template for administrators as Graph JSON (pinned in `examples/third_party/conditional-access-template-page`), then `examples/privileged-access` | Authentication contexts c1 and c2, the privileged strength and the administrator policies as reviewed JSON; a pre-merge check (PA-CA-01 to PA-CA-09) including the emergency exclusion; a diff against the tenant and a dry run, with every new policy created report-only and enforcement only with `-AllowEnforce` | Written |
| 04 | [PIM for Microsoft Entra roles as code](04-pim-for-entra-roles-as-code.md) | Phase 1, A1.6; Phase 2, A2.1 to A2.2; Phase 3, A3.1 | Learn's Update rules in PIM samples and PIM role-assignment tutorial (pinned in `examples/third_party/graph-pim-rules-pages`), then `examples/privileged-access` | Appendix B as one reviewed JSON file per role, applied through `roleManagementPolicies` rules with a diff and a dry run, read and write permissions split by task, conversion of standing assignments after confirmed activation, a guard against the documented lockout, a back-out from `before.json`, active assignments capped at 15 days, and rollout waves starting with Tier 1 | Written |
| 05 | [PIM for Groups and the PRV groups](05-pim-for-groups.md) | Phase 2, A2.1; Phase 3, A3.3 | Microsoft's PIM for Groups request samples (pinned in `examples/third_party/graph-pim-for-groups-pages`), then `examples/privileged-access` | The PRV role-assignable groups, their member and owner schedules and two PIM policies as reviewed JSON; a read first, findings PA-PG-01 to -09, a plan with a diff, a dry run unless `-Apply`, guards G1 to G7 and least privilege per call; access packages deferred | Written |
| 06 | [PIM for Azure resources](06-pim-for-azure-resources.md) | Phase 3, A3.2 | Learn's PIM for Azure resources REST walkthroughs and Microsoft's REST examples (pinned in `examples/third_party/azure-pim-rest-examples`), then `examples/privileged-access` | Role management policies by tier at every management group, subscription and resource group; eligible assignments as reviewed JSON with a diff, a dry run and `-Apply`; standing Owner, Contributor and User Access Administrator found and converted to eligible; Reader to read, User Access Administrator to apply | Written |
| 07 | [Access reviews of privileged roles](07-access-reviews-of-privileged-roles.md) | Phase 2, A2.7; Phase 3, A3.7 | Learn's access reviews API tutorial for administrative roles (pinned in `examples/third_party/graph-access-reviews-roles-tutorial`), then `examples/privileged-access` | Review series for Entra roles (users), each PRV group's membership, and Azure roles (preview) as reviewed JSON, checked (including the guard that keeps the emergency accounts' Global Administrator on silence), a dry run and diff before `-Apply`, least privilege per task, and the decisions read back as evidence | Written |
| 08 | [Evidence and drift for the ISSO](08-evidence-and-drift.md) | Phase 3, A3.6; Phase 4, A4.3 | Learn's PIM audit history queries (pinned in `examples/third_party/entra-pim-audit-page`), then the first workbook's drift pipeline | A scheduled run of Chapter 01's inventory, Chapter 02's check and the PIM audit evidence from Graph, a comparison by fingerprint that treats Tier 0 drift as an incident and keeps names out of the tracker, packages with a SHA-256 per file, the tenant ID and a hash chain, and a period summary for Gate 4 | Written |
| 09 | [Deploying to test and production](09-deploying-to-test-and-production.md) | Phases 1 to 4, Gates 1 to 4 | Learn's PIM deployment plan (pilot, testing and rollback), then Chapters 02 to 08's entry scripts | A runbook of exact commands: one settings file per environment with no secrets; pre-flight checks that verify the emergency access accounts and their exclusion from every Conditional Access policy first (PA-DEP-01 to -06, -08 and -09); Stage 1 in a live test tenant in a lockout-safe order, a smoke test with a synthetic administrator and a rehearsed rollback; go/no-go criteria; Stage 2 in production with conversion in waves and a first week of drift; the evidence the ISSO keeps. Not yet run against a live tenant | Written |

Microsoft Entra ID Governance, which PIM and access reviews use, is available in GCC.[^pai-availability]

<!-- tour:begin (generated by the tour build; not part of the reviewed page) -->

## Narrated chapter tours

Chapters 01 to 08 each have a narrated tour: a deck in Why, What, Who and How order, a self-running edition with captions, and a video. The tours were recorded between November 16, 2026 and December 5, 2026 from the approved chapters, and a tour is re-recorded when its chapter changes. All of them are also on the [Watch page](../../../presentations/watch.md).

| # | Chapter | Watch | Length | Deck | Narrated deck |
|---|---|---|---|---|---|
| 01 | [Privileged Inventory as Code](01-privileged-inventory-as-code.md) | [▶ Watch](../../../presentations/watch.html?v=DW_PA_01_Privileged_Inventory_Narrated) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/DW_PA_01_Privileged_Inventory_Narrated.mp4) | 11 min | [DW_PA_01_Privileged_Inventory.pptx](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_PA_01_Privileged_Inventory.pptx) | [Narrated](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_PA_01_Privileged_Inventory_Narrated.pptx) |
| 02 | [Emergency Access Accounts as Code](02-emergency-access-as-code.md) | [▶ Watch](../../../presentations/watch.html?v=DW_PA_02_Emergency_Access_Narrated) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/DW_PA_02_Emergency_Access_Narrated.mp4) | 10 min | [DW_PA_02_Emergency_Access.pptx](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_PA_02_Emergency_Access.pptx) | [Narrated](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_PA_02_Emergency_Access_Narrated.pptx) |
| 03 | [Conditional Access for Administrators and the Activation Gate](03-conditional-access-for-administrators.md) | [▶ Watch](../../../presentations/watch.html?v=DW_PA_03_CA_Activation_Gate_Narrated) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/DW_PA_03_CA_Activation_Gate_Narrated.mp4) | 11 min | [DW_PA_03_CA_Activation_Gate.pptx](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_PA_03_CA_Activation_Gate.pptx) | [Narrated](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_PA_03_CA_Activation_Gate_Narrated.pptx) |
| 04 | [PIM for Microsoft Entra Roles as Code](04-pim-for-entra-roles-as-code.md) | [▶ Watch](../../../presentations/watch.html?v=DW_PA_04_PIM_Entra_Roles_Narrated) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/DW_PA_04_PIM_Entra_Roles_Narrated.mp4) | 11 min | [DW_PA_04_PIM_Entra_Roles.pptx](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_PA_04_PIM_Entra_Roles.pptx) | [Narrated](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_PA_04_PIM_Entra_Roles_Narrated.pptx) |
| 05 | [PIM for Groups and the PRV Groups](05-pim-for-groups.md) | [▶ Watch](../../../presentations/watch.html?v=DW_PA_05_PIM_for_Groups_Narrated) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/DW_PA_05_PIM_for_Groups_Narrated.mp4) | 11 min | [DW_PA_05_PIM_for_Groups.pptx](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_PA_05_PIM_for_Groups.pptx) | [Narrated](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_PA_05_PIM_for_Groups_Narrated.pptx) |
| 06 | [PIM for Azure Resources](06-pim-for-azure-resources.md) | [▶ Watch](../../../presentations/watch.html?v=DW_PA_06_PIM_Azure_Resources_Narrated) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/DW_PA_06_PIM_Azure_Resources_Narrated.mp4) | 12 min | [DW_PA_06_PIM_Azure_Resources.pptx](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_PA_06_PIM_Azure_Resources.pptx) | [Narrated](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_PA_06_PIM_Azure_Resources_Narrated.pptx) |
| 07 | [Access Reviews of Privileged Roles](07-access-reviews-of-privileged-roles.md) | [▶ Watch](../../../presentations/watch.html?v=DW_PA_07_Access_Reviews_Narrated) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/DW_PA_07_Access_Reviews_Narrated.mp4) | 12 min | [DW_PA_07_Access_Reviews.pptx](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_PA_07_Access_Reviews.pptx) | [Narrated](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_PA_07_Access_Reviews_Narrated.pptx) |
| 08 | [Evidence and Drift for the ISSO](08-evidence-and-drift.md) | [▶ Watch](../../../presentations/watch.html?v=DW_PA_08_Evidence_Drift_Narrated) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/DW_PA_08_Evidence_Drift_Narrated.mp4) | 12 min | [DW_PA_08_Evidence_Drift.pptx](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_PA_08_Evidence_Drift.pptx) | [Narrated](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_PA_08_Evidence_Drift_Narrated.pptx) |

<!-- tour:end -->

## Reading paths

- **Developers new to the project:** Book 04, [Chapter 04](../../../books/b04-access/04-privileged-roles-and-tiers.md) for the tiers, then Chapter 01.
- **Developers building the foundation (the plan's Phase 1):** Chapter 02 before anything else, then Chapters 03 and 04, in that order.
- **Platform engineers for Azure:** Chapter 01's "The rows" section and Lab 1's Azure scopes, then Chapter 06.
- **ISSOs and reviewers of the code:** the checklists at the end of each chapter, and the manifests the runs write.
- **Operators deploying the kit:** Chapter 09, after Lab 2 of Chapters 02 to 08.
- **Operators and ISSOs running the rollout:** the [Privileged Access implementation guide](../../../books/guides/privileged-access-implementation.md), which takes Chapters 01 to 08 as eight gates, emergency access first, each with its federal requirements, a read-only check from the kit and rollback.
- **Learners:** the [Privileged Access learning path](../../../training/privileged-access/index.md), one module for each of Chapters 01 to 08, each ending with a knowledge check.

## Where this workbook sits

This is the developer workbook for the [Privileged Access & Administrative Identity project](../../privileged-access.md), one of the [developer workbooks](../index.md) under Projects in the Federal Modernization Workbook. The privileged model, the build and its evidence are [Book 04](../../../books/b04-access/index.md), Chapters 04 to 10 and [Appendix B](../../../books/b04-access/appendix-b-pim-role-settings.md). The Graph client pattern every chapter follows, one cloud table, a declared call list with its least-privileged permission and no default cloud, is the first workbook's [Chapter 02](../../../books/b19-developer-workbook/02-graph-clients-for-government-clouds.md). The drift and evidence pipeline Chapter 08 extends is the first workbook's [Chapter 09](../../../books/b19-developer-workbook/09-drift-pipelines-and-evidence.md). The [learning path](../../../training/privileged-access/index.md) teaches Chapters 01 to 08 as eight modules, each with the chapter's Lab 1 as an exercise and a knowledge check.

## Chapters

::: {#chapters}
:::

<!-- revisions:start: generated by scripts/generate_revisions.py from data/editions.yml; edit those, not this section -->

## Version and revision history {#version-history}

**Version 2.5**, in [edition 2026.12.4](../../../about/archive.md#edition-2026-12-4) (December 10, 2026). Every edition is kept on the [Archive](../../../about/archive.md) page; every change between editions is in the [commit history](https://github.com/WhalerMike/modernization-workbook/commits/main/docs/project-plans/developer-workbooks/privileged-access).

| Version | Edition | Date | Changes |
|---|---|---|---|
| 2.5 | [2026.12.4](../../../about/archive.md#edition-2026-12-4) | 2026-12-10 | Record edition 2026.12.3: ZTA and Book 11 decks re-recorded, zta-results -Detail ([#1004](https://github.com/WhalerMike/modernization-workbook/pull/1004)) |
| 2.4 | [2026.12.3](../../../about/archive.md#edition-2026-12-3) | 2026-12-10 | Record edition 2026.12.2: the 8 re-recorded decks ([#988](https://github.com/WhalerMike/modernization-workbook/pull/988)) |
| 2.3 | [2026.12.2](../../../about/archive.md#edition-2026-12-2) | 2026-12-06 | Record edition 2026.12.1: every deck with a video, and the narration audio on a companion Release ([#986](https://github.com/WhalerMike/modernization-workbook/pull/986)) |
| 2.2 | [2026.12.1](../../../about/archive.md#edition-2026-12-1) | 2026-12-06 | Record edition 2026.12: 42 re-recorded decks, every published deck and the Word editions ([#983](https://github.com/WhalerMike/modernization-workbook/pull/983)) |
| 2.1 | [2026.12](../../../about/archive.md#edition-2026-12) | 2026-12-05 | Record Release 2.0 (edition 2026.11.5, the baseline) ([#494](https://github.com/WhalerMike/modernization-workbook/pull/494)); Privileged Access kit: c1 on PIM for Groups, library policy names, Tier 1 role owner, alert check in Module 4 ([#501](https://github.com/WhalerMike/modernization-workbook/pull/501)); Approve 43 gated pages (Nov 9, after the held items and Source watch) ([#514](https://github.com/WhalerMike/modernization-workbook/pull/514)); WIP: Learn gaps b16-19-rest (citations, small additions, app proxy and secure hybrid access) ([#542](https://github.com/WhalerMike/modernization-workbook/pull/542)); GCC Moderate only: remove GCC High and DoD (plans-ref) ([#615](https://github.com/WhalerMike/modernization-workbook/pull/615)); GCC Moderate only: remove GCC High and DoD (kits) ([#621](https://github.com/WhalerMike/modernization-workbook/pull/621)); Commercial Azure and PIV only: remove Azure Government and CAC (kits) ([#626](https://github.com/WhalerMike/modernization-workbook/pull/626)); Developer workbooks: match test counts to the kits ([#636](https://github.com/WhalerMike/modernization-workbook/pull/636)); and 16 more ([all changes](https://github.com/WhalerMike/modernization-workbook/compare/edition-2026.11.5...edition-2026.12)) |
| 2.0 | [2026.11.5](../../../about/archive.md#edition-2026-11-5) | 2026-11-08 | Release 2.0, the baseline: checked against every other book; Draft becomes Baseline; Edition 2026.11.4: record the edition and point deck links at it ([#362](https://github.com/WhalerMike/modernization-workbook/pull/362)); Privileged access workbook: fix confirmed crosswalk errors ([#408](https://github.com/WhalerMike/modernization-workbook/pull/408)); Privileged access workbook: fix 22 inconsistency findings ([#448](https://github.com/WhalerMike/modernization-workbook/pull/448)); Approve 116 gated pages (Nov 7); fix RMF map stale-review test ([#457](https://github.com/WhalerMike/modernization-workbook/pull/457)); Decisions of Nov 8, items 1-9 (Books 00-08) ([#486](https://github.com/WhalerMike/modernization-workbook/pull/486)); Approve 15 gated pages (Nov 8, after the consistency read) ([#490](https://github.com/WhalerMike/modernization-workbook/pull/490)); Release 2.0: Draft becomes Baseline ([#491](https://github.com/WhalerMike/modernization-workbook/pull/491)) |
| 1.5 | [2026.11.4](../../../about/archive.md#edition-2026-11-4) | 2026-11-05 | Deck and audio links point at edition 2026.11.4 |
| 1.4 | [2026.11.3](../../../about/archive.md#edition-2026-11-3) | 2026-11-05 | Privileged Access: fixes found preparing a live test-tenant run ([#332](https://github.com/WhalerMike/modernization-workbook/pull/332)); PIM alert check: a refused role policy read is a Finding, not the end of the run ([#333](https://github.com/WhalerMike/modernization-workbook/pull/333)); Review gate: Mike's approval of the 53 pages in the November 2 review packet ([#334](https://github.com/WhalerMike/modernization-workbook/pull/334)) |
| 1.3 | [2026.11.2](../../../about/archive.md#edition-2026-11-2) | 2026-11-02 | HR-Driven Identity labs: exact commands for every step, real output, commands lists ([#293](https://github.com/WhalerMike/modernization-workbook/pull/293)); Privileged Access labs: exact commands for every step, real output, commands lists ([#294](https://github.com/WhalerMike/modernization-workbook/pull/294)); Non-Person Identity labs: exact commands for every step, real output, commands lists ([#295](https://github.com/WhalerMike/modernization-workbook/pull/295)); Tours: HR-Driven Identity's seven chapter tours, and the Privileged Access, Non-Person Identity and Book 19 tours with real kit output ([#297](https://github.com/WhalerMike/modernization-workbook/pull/297)); Lab command lists: the cleanup after the last step is labeled "After the steps", not with the step before it ([#300](https://github.com/WhalerMike/modernization-workbook/pull/300)); Privileged Access workbook: federal requirements and evidence for chapters 01-08 ([#312](https://github.com/WhalerMike/modernization-workbook/pull/312)); Building Privileged Access, Chapter 09: deploying to test and production ([#311](https://github.com/WhalerMike/modernization-workbook/pull/311)); Privileged Access learning path: eight modules ([#322](https://github.com/WhalerMike/modernization-workbook/pull/322)); and 3 more ([all changes](https://github.com/WhalerMike/modernization-workbook/compare/edition-2026.11.1...edition-2026.11.2)) |
| 1.2 | [2026.11.1](../../../about/archive.md#edition-2026-11-1) | 2026-11-01 | Edition 2026.11: record the edition, and publish the four gate-level decks and videos ([#282](https://github.com/WhalerMike/modernization-workbook/pull/282)) |
| 1.1 | [2026.11](../../../about/archive.md#edition-2026-11) | 2026-11-01 | Move the decks and narration audio out of git, onto edition 2026.10 ([#260](https://github.com/WhalerMike/modernization-workbook/pull/260)); Restore the developer workbook as Book 19, and the ADM implementation guide to Books > Guides ([#270](https://github.com/WhalerMike/modernization-workbook/pull/270)) |
| 1.0 | [2026.10](../../../about/archive.md#edition-2026-10) | 2026-10-31 | First edition (12 merged changes since the workbook began) |

: Versions of this workbook, newest first {.striped .hover}

<!-- revisions:end -->

[^pai-deployments]: Microsoft Learn, "Microsoft Graph national cloud deployments," <https://learn.microsoft.com/graph/deployments> (accessed Oct 30, 2026).
[^pai-availability]: Microsoft Learn, "Microsoft Entra feature availability," other Microsoft Entra products, <https://learn.microsoft.com/entra/identity/authentication/feature-availability> (accessed Oct 30, 2026).
