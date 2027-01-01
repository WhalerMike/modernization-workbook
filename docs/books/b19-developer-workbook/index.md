---
title: "Book 19 — Building the Attribute-Driven Migration"
subtitle: "Why the Attribute-Driven Migration needs code with tests, not only runbooks: the HR middleware, Graph clients for GCC, validation kit checks, dynamic rules as code, Lifecycle Workflows extensions, Group Policy and machine configuration as code, Ansible beside Arc, and drift pipelines that hand evidence to the ISSO"
description: "Book 19 of the Federal Modernization Workbook: a developer workbook for the Attribute-Driven Migration project, a code-first companion for the developers who build its middleware, automation, checks and pipelines. Each chapter builds on runnable code in the repository's examples folder, runs a lab against fixtures with no tenant, then a step in a test tenant, and lists the verified Graph and Azure facts, the dangers and a checklist."
doc-type: section-landing
audience: [Technical]
family: b19-developer-workbook
book: B19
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
aliases:
  - /docs/project-plans/developer-workbooks/attribute-driven-migration/index.html
review-status: approved
reviewed-sha256: ef4a4d43b4908b3af5e57c927a48fd32c9b714a9bd84ea60cf47fc10edde2979
last-reviewed: 2026-12-02
---
# Book 19 — Building the Attribute-Driven Migration {.unnumbered}

*A developer workbook for the Attribute-Driven Migration project*

::: {.callout-important appearance="default"}
## Status: approved
Chapters 01 to 10 are written, and the owner had approved every page by November 3, 2026. Chapter 11, proving AD is retired at program gate G5, was added on November 27, 2026 and awaits review. A page that changes after its approval goes back on the weekly source watch list until it is approved again. Chapters 01 to 09 each have a narrated deck and video, listed under [Narrated chapter tours](#narrated-chapter-tours). Every external claim was first checked against Microsoft Learn or a workbook chapter between October 30 and November 2, 2026 and carries a note; later additions and checks are dated in the notes, and each chapter keeps its verification log in the repository. The code is illustrative. Its tests pass against fixtures, but it has not been run against a production tenant.
:::

The [Attribute-Driven Migration](../guides/attribute-driven-migration.md) moves an agency from Active Directory to Microsoft Entra ID by placing every person, device and server in policy through attributes instead of OU placement. Its operator material already exists: the companion guide, the [implementation guide](../guides/attribute-driven-migration-implementation.md) with its ten gates, the [project plan](../../project-plans/attribute-driven-migration.md) and the narrated decks. Those tell an operator what to do and how to prove it was done. They don't teach anyone to build the software the migration runs on: the middleware between the HR system and Entra ID, the Graph clients, the checks that prove each gate, the rule library, the workflow extensions, and the pipelines that catch drift and hand evidence to the ISSO.

This workbook is for the developers who build those pieces. It is code first. Each chapter starts from working code in the repository's [`examples`](https://github.com/WhalerMike/modernization-workbook/tree/main/examples) folder, extends it where the chapter needs to, and adds tests. Each has a lab that runs on a laptop against fixtures with no tenant at all, then a short step in a test tenant. Each lists the Graph and Azure facts the code depends on (endpoints, the least-privileged permission, availability in GCC), footnoted to Microsoft Learn with the date the page was read, then the dangers and a checklist.

## This workbook or the implementation guide? {#workbook-or-guide}

The project has two long documents, and they do different jobs. [Attribute-Driven Migration: An Implementation Guide](../guides/attribute-driven-migration-implementation.md) is for the people who **run** the migration. This workbook is for the people who **build the software** the migration runs on.

| | The implementation guide | This developer workbook |
|---|---|---|
| Reader | Operators, migration leads and ISSOs | Developers and platform engineers |
| Question it answers | What has to be true at each gate, and how do I prove it? | How do I build, test and ship the code that makes it true? |
| Shape | Ten gates, from reading the OU tree (Gate 0) to keeping attributes true (Gate 9). Each has prerequisites, steps, a **Validate** step, rollback and evidence | Ten code chapters, each starting from code in the `examples` folder, with a lab against fixtures, a test-tenant step, verified Graph and Azure facts, dangers and a checklist |
| You finish with | A migrated estate and the evidence package for each gate | Middleware, Graph clients, validation checks, rule libraries, workflow extensions and drift pipelines, with passing tests |
| Download | [attribute-driven-migration-implementation-guide.docx](../../../downloads/attribute-driven-migration-implementation-guide.docx) | [attribute-driven-migration-code.zip](../../../downloads/attribute-driven-migration-code.zip) |

: The implementation guide and the developer workbook {.striped .hover}

They meet at the **Validate** step. Each gate in the guide names a validation kit check, and [Chapter 03](03-writing-a-validation-kit-check.md) teaches how to write one. Read the guide first if you need to know what the migration has to achieve, and the workbook when you have to build part of it.

## The pieces and how they connect

![The pieces of the Attribute-Driven Migration project and how they connect.](../../images/diagrams/developer-workbooks/svg/adm-pieces.svg){#fig-adm-pieces fig-alt="Six boxes. The project plan, top left, sets the gates of the implementation guide, top center, which runs the migration as ten gates from reading the OU tree to keeping attributes true. An arrow from the guide down to this developer workbook, center, is labeled what each gate needs built; the workbook's nine chapters are code first. An arrow from the workbook down to the code, bottom center, the repository's examples folder with its kits and pinned Microsoft samples, is labeled chapters build on it, with tests. A line from the guide around the left side to the code is labeled each gate's Validate step runs a validation kit check. On the right, presentations, decks and narrated videos, receive arrows from the guide, decks follow the gates, and from the workbook, a tour per chapter. The code points right to one download, attribute-driven-migration-code.zip, every folder with its tests."}

| Piece | What it is | Where |
|---|---|---|
| Project plan | The phases, owners, dates and exit criteria the gates are scheduled against | [Attribute-Driven Migration project plan](../../project-plans/attribute-driven-migration.md) |
| Implementation guide | The operator's guide: ten gates, each with steps, a **Validate** step, rollback and evidence. It says what has to be true at each gate; this workbook builds the software that makes it true | [Attribute-Driven Migration: An Implementation Guide](../guides/attribute-driven-migration-implementation.md) |
| Developer workbook | This workbook: ten code chapters, each building on code in the repository, with labs and tests, and a deployment runbook | [Chapters](#chapters-table) below |
| Presentations | The two-part technical deep dive and the three-part deeper dive follow the guide's gates. Chapters 01 to 09 also have a narrated tour: a deck and a video | [Presentations](../../presentations/index.md) · [Narrated chapter tours](#narrated-chapter-tours) |
| Code | The `examples` folders the chapters build on, and the Microsoft samples they start from, pinned unmodified under `third_party` with their licenses | [`examples` on GitHub](https://github.com/WhalerMike/modernization-workbook/tree/main/examples) |
| Code download | Every folder the ten code chapters use, in one zip, with its tests and fixtures. Each script also has a `.txt` copy for mail systems that block scripts | [attribute-driven-migration-code.zip](../../../downloads/attribute-driven-migration-code.zip) |

The zip holds `hcm-entra` (Chapters 01, 02 and 09), `ms-automation` (02), `validation-kit` (02, 03, 04, 06 and 09), `dynamic-rules` (02, 04 and 09), `lifecycle-extensions` (05), `group-policy-as-code` (06), `machine-configuration` (07 and 09), `ansible` (08), `drift-pipeline` (09) and `ad-retirement-evidence` (11), and the pinned samples each chapter starts from.

## How each chapter is built

| Section | What it holds |
|---|---|
| Goal and audience | What you will build, and who should read it |
| The code | The example it builds on, what this chapter adds, and the tests |
| Lab 1: fixtures, no tenant | Steps you can run anywhere, with the expected output |
| Lab 2: test tenant | The smallest change a test tenant needs, and how to back it out |
| Verified facts | Endpoints, least-privileged permissions, national cloud availability and release stage, each footnoted |
| Dangers | What breaks in production, and the guard the code has for it |
| Checklist | What a reviewer checks before the code ships |

*Design guidance* in this workbook is marked as such: it is the workbook's recommended position, not a vendor statement. Preview and beta features carry their stage wherever they appear.

## Chapters {#chapters-table}

| # | Chapter | Builds on | What you build | Status |
|---|---|---|---|---|
| 01 | [The HR-to-Entra middleware](01-the-hr-to-entra-middleware.md) | Microsoft's CSV2SCIM sample (pinned in `examples/third_party/csv2scim`), then `examples/hcm-entra` | Start from Microsoft's sample, then add what it leaves to you: validation that fails closed, quarantine, ordering, a mass-disable hold, pacing, the right Graph host for GCC, least privilege, and a provenance manifest | Approved |
| 02 | [Graph clients for GCC](02-graph-clients-for-government-clouds.md) | Microsoft's Graph SDK national cloud snippets (pinned in `examples/third_party/msgraph-snippets-python`), then `examples/ms-automation` | One client pattern for worldwide and GCC: GCC on the worldwide endpoints with commercial Resource Manager, the token authority and hosts from one table, every call declared with its least-privileged permission and checked against the token, paging with `@odata.nextLink`, `Retry-After`, and beta calls the run doesn't depend on | Approved |
| 03 | [Writing a validation kit check](03-writing-a-validation-kit-check.md) | `examples/validation-kit` | A new check, VK-SYNC-02, from the catalog entry through pass and fail fixtures and Pester tests to the GET-only safety rule, and what to do when the read needs a privileged role | Approved |
| 04 | [Dynamic rules as code](04-dynamic-rules-as-code.md) | Learn's dynamic membership processing samples (pinned in `examples/third_party/dynamic-membership-samples`), then `examples/dynamic-rules` | A rule library in Git: one file per group with tests, an offline evaluator and a linter for the guards every user rule needs, a shadow diff in the pull request, comparison with the beta `evaluateDynamicMembership` action (VK-DG-03), and an incident path that resumes only what it paused | Approved |
| 05 | [Lifecycle Workflows custom extensions](05-lifecycle-workflows-custom-extensions.md) | Learn's Logic App definition for custom task extensions (pinned in `examples/third_party/lifecycle-workflows-logic-app`), then `examples/lifecycle-extensions` | Start from Learn's definition, then add what it leaves to you: one reusable Logic App per integration with its own managed identity, a checked callback path, a callback on failure, the Graph host for each US cloud, idempotency, retries inside the callback timeout, proof-of-possession authorization from a reviewed registry, and Book 03's leaver order | Approved |
| 06 | [Moving Group Policy as code](06-group-policy-as-code.md) | Microsoft's settings catalog samples (pinned in `examples/third_party/mggraph-intune-samples`), `examples/validation-kit` (VK-INT-07), then `examples/group-policy-as-code` | Read Group Policy analytics (beta) into a per-setting move plan, keep settings catalog policies as reviewed JSON with an owner and decisions, lint them, diff them against the tenant, and create only what is missing, with least privilege per call and a host per cloud | Approved |
| 07 | [Machine configuration packages](07-machine-configuration-packages.md) | Learn's GuestConfiguration procedure and Microsoft's samples (pinned in `examples/third_party/guest-configuration-samples`), then `examples/machine-configuration` | Follow Learn's cmdlets from DSC configuration to policy definition, then add what they leave to you: a MOF free of build-host data that compiles to the same bytes every time, package and definition checks against a release registry, the owner tag filter, Arc scope, and a provenance manifest | Approved |
| 08 | [Ansible beside Arc](08-ansible-beside-arc.md) | Microsoft's `azure_arc` role (pinned in `examples/third_party/azure-arc-role`), then `examples/ansible` | Start from Microsoft's role, then add what it leaves to you: the `patch_owner` column and a CMDB inventory that reads both owners into the `ConfigOwner` and `PatchOwner` tags, a wave plan before every run, a dry run the role can't do, canary batches, and commercial Azure for a GCC estate | Approved |
| 09 | [Drift pipelines and evidence to the ISSO](09-drift-pipelines-and-evidence.md) | Learn's Azure Login OIDC sample workflows (pinned in `examples/third_party/azure-login-oidc-sample`), then the kits' run outputs in `examples/drift-pipeline` | Start from Learn's sample, then add what it leaves to you: a schedule, pinned actions, sign-in and Graph host for GCC, a comparison of each run with the last that never treats a failed read as a fix, findings opened and closed by fingerprint without names, and an evidence package with a SHA-256 per file, the other kits' provenance and a hash chain | Approved |
| 10 | [Deploying to test and production](10-deploying-to-test-and-production.md) | `examples/drift-pipeline/deploy`, and the commands of Chapters 01 to 09 | A runbook in exact commands from the chapters' test-tenant steps to a live test environment, then production in waves: one settings file per stage with no secrets, a pre-flight check, a smoke test that says go or no-go, a recorded rollback, and the evidence the ISSO keeps. Not run against a live tenant | Approved |
| 11 | [Proving AD is retired](11-proving-ad-is-retired.md) | `examples/ad-retirement-evidence` | Program gate G5 as evidence: start from Learn's demotion, metadata cleanup, DC locator and event pages, then add what they leave to you: every domain controller, NTDS Settings object, DC locator record, trust, SPN and sign-in compared with the island register, end-of-life dates that fail when they pass, and a packet with a SHA-256 per file that is the same bytes in Windows PowerShell 5.1 and PowerShell 7 | Draft, review pending |

Chapter 02 is the foundation the other chapters lean on: read it before you build a new Graph or Azure client of your own. Chapters 01, 03 and 04 were written first, because their code already existed.

### Changes from the first outline

- **Chapter 01 starts from Microsoft's sample.** Microsoft publishes CSV2SCIM for this integration and documents it on Learn. The chapter runs it first, on the same HR fixture, and builds the hardened client only for what the sample leaves out. The repository keeps a pinned copy so the labs stay stable.
- **Chapter 03's worked example is a new check.** The outline proposed walking through an existing check. The chapter builds VK-SYNC-02 instead, because its live read needs Global Administrator, which makes it the clearest case for the kit's rule that a read-only check still has to ask for the least privilege it can.
- **Chapter 04 is written without the agents' user account clause.** Learn says an agent's user account is evaluated by user-based membership rules like any other user, and that a rule can exclude such accounts, but its rule property tables, read again on October 30, 2026, don't name the property to use.[^i-agentusers] The chapter says so instead of guessing; the clause, and VK-DG-01's and DR-03's guards, follow when Learn documents it. The chapter also starts from Learn's dynamic membership processing samples, the only Microsoft samples for this area.
- **Chapter 07 follows Learn's procedure and checks between its steps.** The outline had the chapter build its own pipeline around the cmdlets. Running Learn's commands showed the gaps sit between the steps, not in them, so the build calls the cmdlets in Learn's order and checks each output. Signing stays Learn's procedure, unwrapped, and the agent-side test runs on a disposable server in Lab 2, because Learn says it installs the agent and needs elevation.
- **Chapter 08 added one input first.** The [Ansible guide](../guides/ansible-configuration-automation.md) names a `patch_owner` field in the CMDB, which the sample CMDB export in `examples/ansible` didn't carry. The chapter added the column, with tests, before relying on it.

<!-- tour:begin (generated by the tour build; not part of the reviewed page) -->

## Narrated chapter tours

Chapters 01 to 09 each have a narrated tour: a deck in Why, What, Who and How order, a self-running edition with captions, and a video. The tours were recorded between November 16, 2026 and December 5, 2026 from the approved chapters, and a tour is re-recorded when its chapter changes. All of them are also on the [Watch page](../../presentations/watch.md).

| # | Chapter | Watch | Length | Deck | Narrated deck |
|---|---|---|---|---|---|
| 01 | [The HR-to-Entra Middleware](01-the-hr-to-entra-middleware.md) | [▶ Watch](../../presentations/watch.html?v=DW_ADM_01_HR_Entra_Middleware_Narrated) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/DW_ADM_01_HR_Entra_Middleware_Narrated.mp4) | 11 min | [DW_ADM_01_HR_Entra_Middleware.pptx](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_ADM_01_HR_Entra_Middleware.pptx) | [Narrated](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_ADM_01_HR_Entra_Middleware_Narrated.pptx) |
| 02 | [Graph Clients for GCC](02-graph-clients-for-government-clouds.md) | [▶ Watch](../../presentations/watch.html?v=DW_ADM_02_Graph_Clients_Narrated) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/DW_ADM_02_Graph_Clients_Narrated.mp4) | 11 min | [DW_ADM_02_Graph_Clients.pptx](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_ADM_02_Graph_Clients.pptx) | [Narrated](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_ADM_02_Graph_Clients_Narrated.pptx) |
| 03 | [Writing a Validation Kit Check](03-writing-a-validation-kit-check.md) | [▶ Watch](../../presentations/watch.html?v=DW_ADM_03_Validation_Kit_Check_Narrated) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/DW_ADM_03_Validation_Kit_Check_Narrated.mp4) | 11 min | [DW_ADM_03_Validation_Kit_Check.pptx](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_ADM_03_Validation_Kit_Check.pptx) | [Narrated](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_ADM_03_Validation_Kit_Check_Narrated.pptx) |
| 04 | [Dynamic Rules as Code](04-dynamic-rules-as-code.md) | [▶ Watch](../../presentations/watch.html?v=DW_ADM_04_Dynamic_Rules_Narrated) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/DW_ADM_04_Dynamic_Rules_Narrated.mp4) | 10 min | [DW_ADM_04_Dynamic_Rules.pptx](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_ADM_04_Dynamic_Rules.pptx) | [Narrated](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_ADM_04_Dynamic_Rules_Narrated.pptx) |
| 05 | [Lifecycle Workflows Custom Extensions](05-lifecycle-workflows-custom-extensions.md) | [▶ Watch](../../presentations/watch.html?v=DW_ADM_05_Lifecycle_Extensions_Narrated) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/DW_ADM_05_Lifecycle_Extensions_Narrated.mp4) | 12 min | [DW_ADM_05_Lifecycle_Extensions.pptx](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_ADM_05_Lifecycle_Extensions.pptx) | [Narrated](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_ADM_05_Lifecycle_Extensions_Narrated.pptx) |
| 06 | [Moving Group Policy as Code](06-group-policy-as-code.md) | [▶ Watch](../../presentations/watch.html?v=DW_ADM_06_Group_Policy_as_Code_Narrated) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/DW_ADM_06_Group_Policy_as_Code_Narrated.mp4) | 11 min | [DW_ADM_06_Group_Policy_as_Code.pptx](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_ADM_06_Group_Policy_as_Code.pptx) | [Narrated](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_ADM_06_Group_Policy_as_Code_Narrated.pptx) |
| 07 | [Machine Configuration Packages](07-machine-configuration-packages.md) | [▶ Watch](../../presentations/watch.html?v=DW_ADM_07_Machine_Configuration_Narrated) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/DW_ADM_07_Machine_Configuration_Narrated.mp4) | 11 min | [DW_ADM_07_Machine_Configuration.pptx](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_ADM_07_Machine_Configuration.pptx) | [Narrated](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_ADM_07_Machine_Configuration_Narrated.pptx) |
| 08 | [Ansible Beside Arc](08-ansible-beside-arc.md) | [▶ Watch](../../presentations/watch.html?v=DW_ADM_08_Ansible_Beside_Arc_Narrated) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/DW_ADM_08_Ansible_Beside_Arc_Narrated.mp4) | 11 min | [DW_ADM_08_Ansible_Beside_Arc.pptx](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_ADM_08_Ansible_Beside_Arc.pptx) | [Narrated](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_ADM_08_Ansible_Beside_Arc_Narrated.pptx) |
| 09 | [Drift Pipelines and Evidence to the ISSO](09-drift-pipelines-and-evidence.md) | [▶ Watch](../../presentations/watch.html?v=DW_ADM_09_Drift_Pipelines_Evidence_Narrated) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/DW_ADM_09_Drift_Pipelines_Evidence_Narrated.mp4) | 11 min | [DW_ADM_09_Drift_Pipelines_Evidence.pptx](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_ADM_09_Drift_Pipelines_Evidence.pptx) | [Narrated](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_ADM_09_Drift_Pipelines_Evidence_Narrated.pptx) |

<!-- tour:end -->

## Reading paths

- **Developers new to the migration:** the [companion guide](../guides/attribute-driven-migration.md) first, then Chapter 01.
- **Developers extending the validation kit:** Chapter 03, then Chapter 04.
- **Platform and pipeline engineers:** Chapter 07, then 08 and 09.
- **ISSOs and reviewers of the code:** the checklists at the end of each chapter, and Chapter 09.
- **Gate owners for program G5:** Chapter 11, after [Book 00, Chapter 10](../b00-orientation/10-retirement-steady-state-and-success.md#phase-5-ad-ds-retirement).

## Where this workbook sits

This is Book 19 of the [Federal Modernization Workbook](../index.md): the developer workbook for the [Attribute-Driven Migration project](../../project-plans/attribute-driven-migration.md). The developer workbooks for other projects are under [Projects](../../project-plans/developer-workbooks/index.md). The HR side of the migration, its schema and its lifecycle rules are [Book 03](../b03-hr-identity/index.md). The directory, sync and matching are [Book 02](../b02-identity/index.md). Devices, Intune and Azure Arc are [Book 05](../b05-devices/index.md). Change control, provenance and the drift engine are [Book 13](../b13-governance/index.md). The gates each chapter's code proves are in the [implementation guide](../guides/attribute-driven-migration-implementation.md).

{{< include ../b00-orientation/_implementation-conventions.md >}}

## Chapters

::: {#chapters}
:::

<!-- revisions:start: generated by scripts/generate_revisions.py from data/editions.yml; edit those, not this section -->

## Version and revision history {#version-history}

**Version 2.5**, in [edition 2026.12.4](../../about/archive.md#edition-2026-12-4) (December 10, 2026). Every edition is kept on the [Archive](../../about/archive.md) page; every change between editions is in the [commit history](https://github.com/WhalerMike/modernization-workbook/commits/main/docs/books/b19-developer-workbook).

| Version | Edition | Date | Changes |
|---|---|---|---|
| 2.5 | [2026.12.4](../../about/archive.md#edition-2026-12-4) | 2026-12-10 | Re-record the five decks that still said MSO365MT ([#1003](https://github.com/WhalerMike/modernization-workbook/pull/1003)); Record edition 2026.12.3: ZTA and Book 11 decks re-recorded, zta-results -Detail ([#1004](https://github.com/WhalerMike/modernization-workbook/pull/1004)) |
| 2.4 | [2026.12.3](../../about/archive.md#edition-2026-12-3) | 2026-12-10 | Record edition 2026.12.2: the 8 re-recorded decks ([#988](https://github.com/WhalerMike/modernization-workbook/pull/988)) |
| 2.3 | [2026.12.2](../../about/archive.md#edition-2026-12-2) | 2026-12-06 | Record edition 2026.12.1: every deck with a video, and the narration audio on a companion Release ([#986](https://github.com/WhalerMike/modernization-workbook/pull/986)) |
| 2.2 | [2026.12.1](../../about/archive.md#edition-2026-12-1) | 2026-12-06 | Record edition 2026.12: 42 re-recorded decks, every published deck and the Word editions ([#983](https://github.com/WhalerMike/modernization-workbook/pull/983)); Re-approve the six waiting pages: Book 19 Ch 03, NPI index and Module 10, training index, Labs, Source Register ([#985](https://github.com/WhalerMike/modernization-workbook/pull/985)) |
| 2.1 | [2026.12](../../about/archive.md#edition-2026-12) | 2026-12-05 | Record Release 2.0 (edition 2026.11.5, the baseline) ([#494](https://github.com/WhalerMike/modernization-workbook/pull/494)); Held items, books-b: Books 12, 16, 18 and 19 after the baseline ([#497](https://github.com/WhalerMike/modernization-workbook/pull/497)); Source watch 2026-11-09: Books 10-19 (issue #499) ([#503](https://github.com/WhalerMike/modernization-workbook/pull/503)); Approve 43 gated pages (Nov 9, after the held items and Source watch) ([#514](https://github.com/WhalerMike/modernization-workbook/pull/514)); WIP: Learn gaps b16-19-rest (citations, small additions, app proxy and secure hybrid access) ([#542](https://github.com/WhalerMike/modernization-workbook/pull/542)); Zero Trust closure, Phase 1: conventions (Book 00 Appendix D), Book 11 closure method, coverage tracker ([#555](https://github.com/WhalerMike/modernization-workbook/pull/555)); Microsoft automation training, Module 4: Azure Arc ([#556](https://github.com/WhalerMike/modernization-workbook/pull/556)); ZTA closure, Phase 4: Books 15 to 19 (conventions on procedure sections; nav, Book 20 and Book 04 links) ([#576](https://github.com/WhalerMike/modernization-workbook/pull/576)); and 27 more ([all changes](https://github.com/WhalerMike/modernization-workbook/compare/edition-2026.11.5...edition-2026.12)) |
| 2.0 | [2026.11.5](../../about/archive.md#edition-2026-11-5) | 2026-11-08 | Release 2.0, the baseline: checked against every other book; Draft becomes Baseline; Edition 2026.11.4: record the edition and point deck links at it ([#362](https://github.com/WhalerMike/modernization-workbook/pull/362)); Approve Book 19's index and the Source Register; settle the sweep's judgment calls ([#365](https://github.com/WhalerMike/modernization-workbook/pull/365)); Book 19: fix confirmed crosswalk errors ([#377](https://github.com/WhalerMike/modernization-workbook/pull/377)); Book 19 Ch 09: OSCAL export lab step ([#401](https://github.com/WhalerMike/modernization-workbook/pull/401)); Apply the open-choice decisions: text, plans, training, reference, register ([#416](https://github.com/WhalerMike/modernization-workbook/pull/416)); Book 19: fix inconsistency findings ([#439](https://github.com/WhalerMike/modernization-workbook/pull/439)); Decisions fix pass for Books 13 to 19: Book 18 gates and roles, Db2 spelling, Book 15 approvers, Book 16 criteria, Book 17 roles, Book 13 drift mapping ([#456](https://github.com/WhalerMike/modernization-workbook/pull/456)); and 6 more ([all changes](https://github.com/WhalerMike/modernization-workbook/compare/edition-2026.11.4...edition-2026.11.5)) |
| 1.5 | [2026.11.4](../../about/archive.md#edition-2026-11-4) | 2026-11-05 | Sweep stale wording, and link sources on every deck ([#361](https://github.com/WhalerMike/modernization-workbook/pull/361)) |
| 1.4 | [2026.11.3](../../about/archive.md#edition-2026-11-3) | 2026-11-05 | Review gate: Mike's approval of the 53 pages in the November 2 review packet ([#334](https://github.com/WhalerMike/modernization-workbook/pull/334)); Review gate: cover the guides and training; document the VK-DG-03 exception ([#336](https://github.com/WhalerMike/modernization-workbook/pull/336)); Review gate: Mike's approval of four pages changed on November 3 ([#341](https://github.com/WhalerMike/modernization-workbook/pull/341)) |
| 1.3 | [2026.11.2](../../about/archive.md#edition-2026-11-2) | 2026-11-02 | HR-Driven Identity labs: exact commands for every step, real output, commands lists ([#293](https://github.com/WhalerMike/modernization-workbook/pull/293)); Book 19 and Microsoft Automation labs: exact commands for every step, real output, commands lists ([#296](https://github.com/WhalerMike/modernization-workbook/pull/296)); Tours: HR-Driven Identity's seven chapter tours, and the Privileged Access, Non-Person Identity and Book 19 tours with real kit output ([#297](https://github.com/WhalerMike/modernization-workbook/pull/297)); Book 19: federal requirements and evidence for every scripted kit action ([#306](https://github.com/WhalerMike/modernization-workbook/pull/306)); Book 19, Chapter 10: deploying to test and production ([#307](https://github.com/WhalerMike/modernization-workbook/pull/307)) |
| 1.2 | [2026.11.1](../../about/archive.md#edition-2026-11-1) | 2026-11-01 | Edition 2026.11: record the edition, and publish the four gate-level decks and videos ([#282](https://github.com/WhalerMike/modernization-workbook/pull/282)) |
| 1.1 | [2026.11](../../about/archive.md#edition-2026-11) | 2026-11-01 | Restore the developer workbook as Book 19, and the ADM implementation guide to Books > Guides ([#270](https://github.com/WhalerMike/modernization-workbook/pull/270)) |
| 1.0 | [2026.10](../../about/archive.md#edition-2026-10) | 2026-10-31 | First edition (18 merged changes since the workbook began) |

: Versions of this book, newest first {.striped .hover}

<!-- revisions:end -->

[^i-agentusers]: Microsoft Learn, "Manage rules for dynamic membership groups in Microsoft Entra ID," <https://learn.microsoft.com/entra/identity/users/groups-dynamic-membership> (accessed Oct 30, 2026).
