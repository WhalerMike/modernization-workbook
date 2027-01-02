---
title: "Building Information Protection"
subtitle: "A developer workbook for the information protection implementation guide"
description: "A developer workbook for the information protection implementation guide: a code-first companion for the developers who build the read-only checks that prove Microsoft Purview is doing what Book 20 and the agency's plan say. The Security & Compliance and Exchange Online read path and the Purview role register; the configuration baseline export of Book 20, Chapter 12; the class register against the tenant's sensitive information types; labels, label policies and container labels against the plan; Rights Management with the super user feature off, message encryption and mail flow rules; DLP and auto-labeling from simulation to enforcement with the exception register; audit and the synthetic events; drift between two exports with the change tickets that explain it, the metrics and the evidence chain; and a runbook for test and production. Each chapter builds on tested code in the repository's examples folder, runs a lab against fixtures with no tenant, then a step in a test tenant, and lists the verified facts, the federal requirements and evidence, the dangers and a checklist."
doc-type: section-landing
fmw-eyebrow: "Projects · Developer workbook"
audience: [Technical]
family: dw-information-protection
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
reviewed-sha256: d4a5e9edd3f9bded534df97ac91bb563fe583d9f9bba75ffd926776e1f273b6b
last-reviewed: 2027-01-01
---
# Building Information Protection {.unnumbered}

*A developer workbook for the information protection implementation guide*

![The workbook in one picture.](../../../images/diagrams/workbooks/art/dw-ip-path.png){#fig-dw-ip-path fig-alt="Chapter overview. Is the Data Really Protected? Nine chapters. The code only reads. Part 1, Read: Chapters 1 to 3. Who can look?; Take a picture; What data is there? Part 2, Compare: Chapters 4 and 5. The labels; The locks. Part 3, Watch: Chapters 6 and 7. What is stopped?; Does the log work? Part 4, Prove: Chapters 8 and 9. Each month; Test, then production. The tool is Microsoft Purview: The plan is a file (The code compares Purview with it). If they are not the same, someone has to say why."}

::: {.callout-important appearance="default"}
## Status: approved
All nine chapters are written and approved. An approved page that changes goes back on the weekly source watch issue's list for review. Chapter 09, the deployment runbook, hasn't been run against a live tenant. Every Microsoft fact was checked on Microsoft Learn, on November 11, 2026 for Book 20 and on November 24, 2026 for the pages this workbook adds, and the verification log is in the repository. The code is illustrative: its tests pass against fictional fixtures and stand-in runners, and it has not been run against a production tenant. Every chapter has a narrated tour, and the story deck *One Tax Label, Every Check* follows one label through all nine; both are listed under *Narrated chapter tours* below.
:::

The [information protection implementation guide](../../../books/guides/information-protection-implementation.md) builds [Book 20](../../../books/b20-information-protection/index.md) in twelve gates, from the data classes and the inventory through labels, Rights Management, message encryption, DLP, auto-labeling, audit and AI data security to operations. Each gate says what done looks like and gives a read-only Validate command from Learn. It doesn't build the software that runs those reads every month, compares them with the agency's plan, notices what changed and keeps the evidence.

This workbook builds that software. It is code first. Each chapter starts from the guide's Validate step and the Book 20 procedure behind it. It then walks through the code in [`examples/information-protection`](https://github.com/WhalerMike/modernization-workbook/tree/main/examples/information-protection) that runs the reads at tenant scale, with tests. Each chapter has two labs:

- **Lab 1** runs on a laptop against a fictional tenant, with no tenant at all.
- **Lab 2** is a short step in a test tenant, with a way to back it out.

Each chapter also lists the facts the code depends on, footnoted to Learn, the federal requirement the step supports with its KSI and what the ISSO keeps, the dangers, and a checklist.

The target is a civilian agency at FedRAMP Moderate in Microsoft 365 GCC. The kit runs in PowerShell 7 and uses three shells, one at a time:

- **Security & Compliance PowerShell and Exchange Online PowerShell**, from the ExchangeOnlineManagement module. Both connect the same way in Microsoft 365 and in GCC.
- **The AIPService module**, for the Rights Management configuration.

It writes nothing to the tenant. Two of the guide's Validate steps stay manual:

- **SharePoint tenant settings.** In PowerShell 7, Learn documents the SharePoint module only through Windows PowerShell 5.1 compatibility.
- **DSPM for AI.** It has no read cmdlet.

## The pieces and how they connect

The agency's plan and registers, and a monthly export of the tenant, feed seven checks. Two exports a month apart feed the drift check, with the change list that explains them. Every run becomes a hashed, chained evidence record.

| Chapter | Guide gates | Kit |
|---|---|---|
| [01 Access and the read path](01-access-and-the-read-path.md) | G1, G10 | `Invoke-IpAccess.ps1`; `config/calls.json` |
| [02 The baseline export](02-the-baseline-export.md) | G12 | `Export-IpBaseline.ps1` |
| [03 The data inventory](03-the-data-inventory.md) | G1 | `Invoke-IpInventory.ps1` |
| [04 Labels, policies and containers](04-labels-policies-and-containers.md) | G2, G3, G4 | `Invoke-IpLabels.ps1` |
| [05 Rights Management and message encryption](05-rights-management-and-message-encryption.md) | G5, G6, G7 | `Invoke-IpProtection.ps1` |
| [06 DLP and auto-labeling](06-dlp-and-auto-labeling.md) | G8, G9, G11 | `Invoke-IpDlp.ps1`, `Invoke-IpAutoLabel.ps1` |
| [07 Audit and the synthetic events](07-audit-and-the-synthetic-events.md) | G10, G11 | `Search-IpSyntheticEvents.ps1`, `Invoke-IpAudit.ps1` |
| [08 Drift, metrics and the monthly evidence run](08-drift-metrics-and-the-monthly-evidence-run.md) | G12 | `Invoke-IpDrift.ps1`, `Invoke-IpMonthlyRun.ps1`, `Invoke-IpEvidence.ps1` |
| [09 Deploying to test and production](09-deploying-to-test-and-production.md) | G12 | `deploy/` |

: Chapters, the gates they serve and the kit {.striped .hover}

**What the kit reads, and what it doesn't.** It reads the configuration that decides protection: the labels and their rights, the policies that publish them, the modes of DLP and auto-labeling, the Rights Management and mail settings, audit, and the role groups. It doesn't read content or user activity. The exceptions are the content explorer counts in Chapter 03 and the synthetic-event search in Chapter 07, which reads only the test user's events.

## Before you start

- PowerShell 7.1 or later and Pester 5 for Lab 1; nothing else.
- For Lab 2, a test tenant, never production. Use an account that holds the read roles in `config/calls.json` through PIM, with PowerShell 7.6 for ExchangeOnlineManagement 3.10 or later, and AIPService 3.1.0.0 or later.
- The fixtures are fictional (`contoso.example`). Your own plan, registers and exports stay inside the agency's boundary ([the kit's README](https://github.com/WhalerMike/modernization-workbook/blob/main/examples/information-protection/README.md#your-inputs-stay-at-work)).

## Chapters

::: {#chapters}
:::

<!-- tour:begin (generated by the tour build; not part of the reviewed page) -->

## Narrated chapter tours

Every chapter has a narrated tour: a deck in Why, What, Who and How order, a self-running edition with captions, and a video. The tours were recorded on December 5, 2026 from the approved chapters, and a tour is re-recorded when its chapter changes. All of them are also on the [Watch page](../../../presentations/watch.md).

| # | Chapter | Watch | Length | Deck | Narrated deck |
|---|---|---|---|---|---|
| 01 | [Access and the Read Path](01-access-and-the-read-path.md) | [▶ Watch](../../../presentations/watch.html?v=DW_IP_01_Access_Read_Path_Narrated) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/DW_IP_01_Access_Read_Path_Narrated.mp4) | 10 min | [DW_IP_01_Access_Read_Path.pptx](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_IP_01_Access_Read_Path.pptx) | [Narrated](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_IP_01_Access_Read_Path_Narrated.pptx) |
| 02 | [The Baseline Export](02-the-baseline-export.md) | [▶ Watch](../../../presentations/watch.html?v=DW_IP_02_Baseline_Export_Narrated) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/DW_IP_02_Baseline_Export_Narrated.mp4) | 11 min | [DW_IP_02_Baseline_Export.pptx](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_IP_02_Baseline_Export.pptx) | [Narrated](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_IP_02_Baseline_Export_Narrated.pptx) |
| 03 | [The Data Inventory](03-the-data-inventory.md) | [▶ Watch](../../../presentations/watch.html?v=DW_IP_03_Data_Inventory_Narrated) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/DW_IP_03_Data_Inventory_Narrated.mp4) | 8 min | [DW_IP_03_Data_Inventory.pptx](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_IP_03_Data_Inventory.pptx) | [Narrated](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_IP_03_Data_Inventory_Narrated.pptx) |
| 04 | [Labels, Policies and Containers](04-labels-policies-and-containers.md) | [▶ Watch](../../../presentations/watch.html?v=DW_IP_04_Labels_Policies_Containers_Narrated) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/DW_IP_04_Labels_Policies_Containers_Narrated.mp4) | 9 min | [DW_IP_04_Labels_Policies_Containers.pptx](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_IP_04_Labels_Policies_Containers.pptx) | [Narrated](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_IP_04_Labels_Policies_Containers_Narrated.pptx) |
| 05 | [Rights Management and Message Encryption](05-rights-management-and-message-encryption.md) | [▶ Watch](../../../presentations/watch.html?v=DW_IP_05_Rights_Management_Encryption_Narrated) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/DW_IP_05_Rights_Management_Encryption_Narrated.mp4) | 8 min | [DW_IP_05_Rights_Management_Encryption.pptx](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_IP_05_Rights_Management_Encryption.pptx) | [Narrated](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_IP_05_Rights_Management_Encryption_Narrated.pptx) |
| 06 | [DLP and Auto-Labeling](06-dlp-and-auto-labeling.md) | [▶ Watch](../../../presentations/watch.html?v=DW_IP_06_DLP_Auto_Labeling_Narrated) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/DW_IP_06_DLP_Auto_Labeling_Narrated.mp4) | 9 min | [DW_IP_06_DLP_Auto_Labeling.pptx](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_IP_06_DLP_Auto_Labeling.pptx) | [Narrated](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_IP_06_DLP_Auto_Labeling_Narrated.pptx) |
| 07 | [Audit and the Synthetic Events](07-audit-and-the-synthetic-events.md) | [▶ Watch](../../../presentations/watch.html?v=DW_IP_07_Audit_Synthetic_Events_Narrated) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/DW_IP_07_Audit_Synthetic_Events_Narrated.mp4) | 8 min | [DW_IP_07_Audit_Synthetic_Events.pptx](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_IP_07_Audit_Synthetic_Events.pptx) | [Narrated](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_IP_07_Audit_Synthetic_Events_Narrated.pptx) |
| 08 | [Drift, Metrics and the Monthly Evidence Run](08-drift-metrics-and-the-monthly-evidence-run.md) | [▶ Watch](../../../presentations/watch.html?v=DW_IP_08_Drift_Metrics_Evidence_Narrated) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/DW_IP_08_Drift_Metrics_Evidence_Narrated.mp4) | 10 min | [DW_IP_08_Drift_Metrics_Evidence.pptx](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_IP_08_Drift_Metrics_Evidence.pptx) | [Narrated](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_IP_08_Drift_Metrics_Evidence_Narrated.pptx) |
| 09 | [Deploying to Test and Production](09-deploying-to-test-and-production.md) | [▶ Watch](../../../presentations/watch.html?v=DW_IP_09_Deploying_Test_Production_Narrated) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/DW_IP_09_Deploying_Test_Production_Narrated.mp4) | 9 min | [DW_IP_09_Deploying_Test_Production.pptx](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_IP_09_Deploying_Test_Production.pptx) | [Narrated](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/DW_IP_09_Deploying_Test_Production_Narrated.pptx) |

**The story deck, *One Tax Label, Every Check*** (about 19 minutes, captions) follows one fictional label through all nine chapters, with a "Try it" slide per chapter and eight one-question checks: [▶ Watch](../../../presentations/watch.html?v=IP_Story_One_Tax_Label_Narrated) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/IP_Story_One_Tax_Label_Narrated.mp4) · [Deck](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/IP_Story_One_Tax_Label.pptx) · [Narrated deck](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/IP_Story_One_Tax_Label_Narrated.pptx) · [Script](https://github.com/WhalerMike/modernization-workbook/blob/main/presentations/ip-story-one-tax-label/IP_Story_One_Tax_Label_Narration_Script.md) · [Captions](https://github.com/WhalerMike/modernization-workbook/blob/main/presentations/ip-story-one-tax-label/IP_Story_One_Tax_Label_Narrated.vtt).

<!-- tour:end -->

<!-- revisions:start: generated by scripts/generate_revisions.py from data/editions.yml; edit those, not this section -->

## Version and revision history {#version-history}

**Version 1.4**, in [edition 2026.12.4](../../../about/archive.md#edition-2026-12-4) (December 10, 2026). Every edition is kept on the [Archive](../../../about/archive.md) page; every change between editions is in the [commit history](https://github.com/WhalerMike/modernization-workbook/commits/main/docs/project-plans/developer-workbooks/information-protection).

| Version | Edition | Date | Changes |
|---|---|---|---|
| 1.4 | [2026.12.4](../../../about/archive.md#edition-2026-12-4) | 2026-12-10 | Record edition 2026.12.3: ZTA and Book 11 decks re-recorded, zta-results -Detail ([#1004](https://github.com/WhalerMike/modernization-workbook/pull/1004)) |
| 1.3 | [2026.12.3](../../../about/archive.md#edition-2026-12-3) | 2026-12-10 | Record edition 2026.12.2: the 8 re-recorded decks ([#988](https://github.com/WhalerMike/modernization-workbook/pull/988)); Fix stale deck and status text after edition 2026.12.2 ([#989](https://github.com/WhalerMike/modernization-workbook/pull/989)) |
| 1.2 | [2026.12.2](../../../about/archive.md#edition-2026-12-2) | 2026-12-06 | Record edition 2026.12.1: every deck with a video, and the narration audio on a companion Release ([#986](https://github.com/WhalerMike/modernization-workbook/pull/986)); Re-record 8 decks, chapter times from the edition decks, IP video links ([#987](https://github.com/WhalerMike/modernization-workbook/pull/987)) |
| 1.1 | [2026.12.1](../../../about/archive.md#edition-2026-12-1) | 2026-12-06 | Record edition 2026.12: 42 re-recorded decks, every published deck and the Word editions ([#983](https://github.com/WhalerMike/modernization-workbook/pull/983)) |
| 1.0 | [2026.12](../../../about/archive.md#edition-2026-12) | 2026-12-05 | Information Protection, phase 3: the learning path (five modules) ([#756](https://github.com/WhalerMike/modernization-workbook/pull/756)); Approve all waiting gated pages (Nov 25) ([#768](https://github.com/WhalerMike/modernization-workbook/pull/768)); Workbook labs: Information Protection ([#817](https://github.com/WhalerMike/modernization-workbook/pull/817)); Approve the lab pages from the procedure rollout (105 pages) ([#828](https://github.com/WhalerMike/modernization-workbook/pull/828)); Labs: show the summaries the kits print as formatted tables ([#853](https://github.com/WhalerMike/modernization-workbook/pull/853)); Read-only Lab 2s point to the production assessments; labs still never touch production ([#877](https://github.com/WhalerMike/modernization-workbook/pull/877)); Approve: 131 waiting pages, WD-184, WD-185 (option 2) and WD-186 ([#887](https://github.com/WhalerMike/modernization-workbook/pull/887)); KSI baseline emptied: each held pairing names the control its indicator cites, or drops the KSI ([#888](https://github.com/WhalerMike/modernization-workbook/pull/888)); and 4 more ([all changes](https://github.com/WhalerMike/modernization-workbook/compare/edition-2026.11.5...edition-2026.12)) |

: Versions of this workbook, newest first {.striped .hover}

<!-- revisions:end -->
