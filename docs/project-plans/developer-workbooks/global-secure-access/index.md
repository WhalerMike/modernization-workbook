---
title: "Building Global Secure Access"
subtitle: "A developer workbook for the Global Secure Access implementation guide"
description: "A developer workbook for deploying Microsoft Entra Internet Access and Private Access as the identity-aware network layer: a code-first companion for the developers who build the reads, checks, change plans, metrics and evidence behind the Global Secure Access implementation guide's twelve steps. Each chapter starts from Microsoft Learn, builds tested code in examples/global-secure-access, runs a lab against a fictional tenant's fixtures with no tenant, then a step in a test tenant, and lists the verified Graph facts, GCC availability with interim paths, the requirements and KSIs, the dangers and a checklist. The last chapter is the runbook for test and production."
doc-type: section-landing
fmw-eyebrow: "Projects · Developer workbook"
audience: [Technical]
family: dw-global-secure-access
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
reviewed-sha256: 167002b54f7f7f7369038a441f6ce079a7142eecfdcf8c42142aba4828686275
last-reviewed: 2027-01-01
---
# Building Global Secure Access {.unnumbered}

*A developer workbook for the Global Secure Access implementation guide*

![The workbook in one picture.](../../../images/diagrams/workbooks/art/dw-gsa-path.png){#fig-dw-gsa-path fig-alt="Chapter overview. Build the Checks for the New Network Door: Nine chapters. Part 1, Get ready: Chapters 1 to 3. Decide, in writing; Logs first; Is the app on each PC? Part 2, Turn it on: Chapters 4 and 5. Microsoft 365; Only from our network. Part 3, Go further: Chapters 6 and 7. Our own apps; The internet. Part 4, Group by group: Chapters 8 and 9. Go, or not yet?; Test, then production. How a change is made: As a plan (Someone reads it and says yes); With a fingerprint (If the plan changes, it will not run). Logs first. Then people."}

::: {.callout-important appearance="default"}
## Status: approved
All nine chapters are written and approved. An approved page that changes goes back on the weekly source watch issue's list for review. Every external claim carries a note and a read date against Microsoft Learn or a workbook page, and each chapter keeps its verification log in the repository. The code is illustrative: its 70 tests pass against a fictional tenant's fixtures, but it has not been run against a live tenant, and no Lab 2 has been run by the authors. Chapter 09, the deployment runbook, hasn't been run against a live tenant. Every chapter has a narrated tour, listed under *Narrated chapter tours* below, and the story deck *One Pilot Ring, Decision to Go* is listed under *Reading paths*.
:::

The [Global Secure Access implementation guide](../../../books/guides/global-secure-access-implementation.md) deploys Microsoft's security service edge in twelve steps, in a run order that puts the logs before anything is enforced and nothing before its path exists. The guide holds Learn's commands, the authority labels, the RACI, the metrics and the requirements; the design is [Book 09, Chapter 05](../../../books/b09-network/05-sd-wan-sase-and-governed-transport.md#microsofts-security-service-edge-global-secure-access). Those tell an operator what to configure and how to prove it. They don't give anyone the software that reads the tenant, checks it against each step, keeps the changes as reviewed files a second person approves, and hands the ISSO evidence an assessor can re-hash.

This workbook is that software, in the repository's [`examples/global-secure-access`](https://github.com/WhalerMike/modernization-workbook/tree/main/examples/global-secure-access) folder. Each chapter begins with Microsoft Learn's own procedure or request, says what it leaves to the agency, and builds only that, with tests. Each has a lab that runs on a laptop against one fictional tenant, `contoso.example`, seen during its pilot and two weeks later, then a short step in a test tenant with a way to back it out. Each lists the Graph facts the code depends on (endpoint, least-privileged permission, GCC availability, release stage), footnoted to Microsoft Learn with the date the page was read, the requirements and KSIs its output supports, the dangers and a checklist.

**GCC.** The target is Microsoft 365 GCC (Moderate), which uses the worldwide endpoints `graph.microsoft.com`, `login.microsoftonline.com` and `management.azure.com`.[^gsawi-deployments] Learn states that Global Secure Access is available in GCC for the product as a whole; a preview feature's GCC availability is *not yet specified*.[^gsawi-limits] The kit carries the guide's availability table and fails a decision that relies on such a feature without an approved exception, naming the guide's interim path instead (Chapter 01). Most of the network access API is beta: Learn says beta APIs "are subject to change" and aren't supported in production applications, so the kit runs it interactively, signed in as a person, never on a schedule.[^gsawi-beta]

## How each chapter is built

| Section | What it holds |
|---|---|
| Goal and audience | What you will build, and who should read it |
| Start with Microsoft's documentation | What Learn gives you, and what it leaves to you, as a table of gaps pinned by tests |
| The code | The checks or scripts the chapter adds, and the tests |
| Lab 1: fixtures, no tenant | Exact commands on the fictional tenant, with the kit's real output |
| Lab 2: a test tenant | Exact commands in a test tenant, with a back-out step; not run by the authors |
| Verified facts | Endpoints, least-privileged permissions, GCC availability and release stage, each footnoted |
| Federal requirements and evidence | What each output proves, the SP 800-53 controls it supports and the KSIs it aligns to |
| Dangers and checklist | What breaks in production, the guard for it, and what a reviewer checks |

*Design guidance* in this workbook is the workbook's recommendation, which the agency adopts or changes, not a vendor statement.

## Chapters

Two chapters for each module of the learning path, in the guide's run order, and the runbook.

| # | Chapter | Guide steps | What you build | Status |
|---|---|---|---|---|
| 01 | [Decision, licensing and GCC availability](01-decision-licensing-and-gcc-availability.md) | 1 | The call list, the availability table with interim paths, and checks GSA-DEC-01 to -09 on each function's decision record | Written |
| 02 | [The configuration export and logs first](02-configuration-export-and-logs-first.md) | 2, 12.1 | One read-only collection with a hashed manifest that later chapters refuse to read if it changed; the architecture record and the network diagnostic setting checked before any pilot | Written |
| 03 | [The client and its coverage](03-the-client-and-its-coverage.md) | 3 | A device script for the guide's Validate values; coverage against Intune's count; version, IPv4, DNS over HTTPS, health and hardening from ring 2 | Written |
| 04 | [Microsoft traffic and change plans](04-microsoft-traffic-and-change-plans.md) | 4 | The profile, signaling and the sign-in share; the plan every change goes through, applied only with its approved SHA-256 | Written |
| 05 | [The compliant network and tenant restrictions](05-compliant-network-and-tenant-restrictions.md) | 7, 8 | The compliant network policy, ready to enforce only after a clean report-only period and `-AllowEnforce`; TRv2 default, registered partners and tagging | Written |
| 06 | [Private applications and administrative paths](06-private-apps-and-admin-paths.md) | 6, 10 | Connector resilience; narrow, non-overlapping segments; group assignments; per-app policies; phishing-resistant RDP and SSH; Quick Access to zero | Written |
| 07 | [Internet Access, QUIC and TLS inspection](07-internet-access-and-tls-inspection.md) | 5, 9 | Security profiles and categories; governed bypasses; QUIC by the interim path; the inspection certificate, CA, privacy scope and failure share | Written |
| 08 | [Rings, metrics and the evidence package](08-rings-metrics-and-evidence.md) | 11, 12 | Telemetry freshness and CISA telemetry; the guide's eight metrics; the ring exit and Go or No-go; the rollback plan; hashed, chained evidence | Written |
| 09 | [Deploying to test and production](09-deploying-to-test-and-production.md) | 11 | The runbook: settings per environment, preflight PF-01 to -06, staged enable, smoke test, rollback, go/no-go, production by ring | Written; not run against a live tenant |

<!-- tour:begin (generated by the tour build; not part of the reviewed page) -->

## Narrated chapter tours

Every chapter has a narrated tour: a deck in Why, What, Who and How order, a self-running edition with captions, and a video. The tours were recorded between November 17, 2026 and December 5, 2026 from the approved chapters, and a tour is re-recorded when its chapter changes. All of them are also on the [Watch page](../../../presentations/watch.md).

| # | Chapter | Watch | Length | Deck | Narrated deck |
|---|---|---|---|---|---|
| 01 | [Decision, Licensing and GCC Availability](01-decision-licensing-and-gcc-availability.md) | [▶ Watch](../../../presentations/watch.html?v=DW_GSA_01_Decision_Licensing_GCC_Narrated) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/DW_GSA_01_Decision_Licensing_GCC_Narrated.mp4) | 8 min | [DW_GSA_01_Decision_Licensing_GCC.pptx](https://github.com/WhalerMike/modernization-workbook/tree/main/presentations/dw-gsa-01-decision-licensing-gcc) | [Narrated](https://github.com/WhalerMike/modernization-workbook/tree/main/presentations/dw-gsa-01-decision-licensing-gcc) |
| 02 | [The Configuration Export and Logs First](02-configuration-export-and-logs-first.md) | [▶ Watch](../../../presentations/watch.html?v=DW_GSA_02_Configuration_Export_Logs_Narrated) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/DW_GSA_02_Configuration_Export_Logs_Narrated.mp4) | 7 min | [DW_GSA_02_Configuration_Export_Logs.pptx](https://github.com/WhalerMike/modernization-workbook/tree/main/presentations/dw-gsa-02-configuration-export-logs) | [Narrated](https://github.com/WhalerMike/modernization-workbook/tree/main/presentations/dw-gsa-02-configuration-export-logs) |
| 03 | [The Client and Its Coverage](03-the-client-and-its-coverage.md) | [▶ Watch](../../../presentations/watch.html?v=DW_GSA_03_Client_Coverage_Narrated) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/DW_GSA_03_Client_Coverage_Narrated.mp4) | 7 min | [DW_GSA_03_Client_Coverage.pptx](https://github.com/WhalerMike/modernization-workbook/tree/main/presentations/dw-gsa-03-client-coverage) | [Narrated](https://github.com/WhalerMike/modernization-workbook/tree/main/presentations/dw-gsa-03-client-coverage) |
| 04 | [Microsoft Traffic and Change Plans](04-microsoft-traffic-and-change-plans.md) | [▶ Watch](../../../presentations/watch.html?v=DW_GSA_04_Microsoft_Traffic_Plans_Narrated) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/DW_GSA_04_Microsoft_Traffic_Plans_Narrated.mp4) | 7 min | [DW_GSA_04_Microsoft_Traffic_Plans.pptx](https://github.com/WhalerMike/modernization-workbook/tree/main/presentations/dw-gsa-04-microsoft-traffic-plans) | [Narrated](https://github.com/WhalerMike/modernization-workbook/tree/main/presentations/dw-gsa-04-microsoft-traffic-plans) |
| 05 | [The Compliant Network and Tenant Restrictions](05-compliant-network-and-tenant-restrictions.md) | [▶ Watch](../../../presentations/watch.html?v=DW_GSA_05_Compliant_Network_Tenant_Restrictions_Narrated) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/DW_GSA_05_Compliant_Network_Tenant_Restrictions_Narrated.mp4) | 7 min | [DW_GSA_05_Compliant_Network_Tenant_Restrictions.pptx](https://github.com/WhalerMike/modernization-workbook/tree/main/presentations/dw-gsa-05-compliant-network-tenant-restrictions) | [Narrated](https://github.com/WhalerMike/modernization-workbook/tree/main/presentations/dw-gsa-05-compliant-network-tenant-restrictions) |
| 06 | [Private Applications and Administrative Paths](06-private-apps-and-admin-paths.md) | [▶ Watch](../../../presentations/watch.html?v=DW_GSA_06_Private_Apps_Admin_Paths_Narrated) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/DW_GSA_06_Private_Apps_Admin_Paths_Narrated.mp4) | 8 min | [DW_GSA_06_Private_Apps_Admin_Paths.pptx](https://github.com/WhalerMike/modernization-workbook/tree/main/presentations/dw-gsa-06-private-apps-admin-paths) | [Narrated](https://github.com/WhalerMike/modernization-workbook/tree/main/presentations/dw-gsa-06-private-apps-admin-paths) |
| 07 | [Internet Access, QUIC and TLS Inspection](07-internet-access-and-tls-inspection.md) | [▶ Watch](../../../presentations/watch.html?v=DW_GSA_07_Internet_Access_TLS_Narrated) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/DW_GSA_07_Internet_Access_TLS_Narrated.mp4) | 8 min | [DW_GSA_07_Internet_Access_TLS.pptx](https://github.com/WhalerMike/modernization-workbook/tree/main/presentations/dw-gsa-07-internet-access-tls) | [Narrated](https://github.com/WhalerMike/modernization-workbook/tree/main/presentations/dw-gsa-07-internet-access-tls) |
| 08 | [Rings, Metrics and the Evidence Package](08-rings-metrics-and-evidence.md) | [▶ Watch](../../../presentations/watch.html?v=DW_GSA_08_Rings_Metrics_Evidence_Narrated) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/DW_GSA_08_Rings_Metrics_Evidence_Narrated.mp4) | 8 min | [DW_GSA_08_Rings_Metrics_Evidence.pptx](https://github.com/WhalerMike/modernization-workbook/tree/main/presentations/dw-gsa-08-rings-metrics-evidence) | [Narrated](https://github.com/WhalerMike/modernization-workbook/tree/main/presentations/dw-gsa-08-rings-metrics-evidence) |
| 09 | [Deploying to Test and Production](09-deploying-to-test-and-production.md) | [▶ Watch](../../../presentations/watch.html?v=DW_GSA_09_Deploying_Test_Production_Narrated) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/DW_GSA_09_Deploying_Test_Production_Narrated.mp4) | 7 min | [DW_GSA_09_Deploying_Test_Production.pptx](https://github.com/WhalerMike/modernization-workbook/tree/main/presentations/dw-gsa-09-deploying-test-production) | [Narrated](https://github.com/WhalerMike/modernization-workbook/tree/main/presentations/dw-gsa-09-deploying-test-production) |

<!-- tour:end -->

## Reading paths

- **Anyone, first:** the story deck *One Pilot Ring, Decision to Go*, about 17 minutes with captions, which follows the pilot ring of one fictional tenant, `contoso.example`, from the decision to Go or No-go, and the same tenant two weeks later at ring 1, through every chapter, with the kit's own fixtures, a "Try it" command and a one-question check per scene: [▶ Watch](../../../presentations/watch.html?v=GSA_Story_One_Pilot_Ring_Narrated) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/GSA_Story_One_Pilot_Ring_Narrated.mp4) · [Deck source](https://github.com/WhalerMike/modernization-workbook/tree/main/presentations/gsa-story-one-pilot-ring) · [Script](https://github.com/WhalerMike/modernization-workbook/blob/main/presentations/gsa-story-one-pilot-ring/GSA_Story_One_Pilot_Ring_Narration_Script.md) · [Captions](https://github.com/WhalerMike/modernization-workbook/blob/main/presentations/gsa-story-one-pilot-ring/GSA_Story_One_Pilot_Ring_Narrated.vtt).
- **Developers new to the project:** the guide's [How to read this guide](../../../books/guides/global-secure-access-implementation.md#how-to-read) and [GCC table](../../../books/guides/global-secure-access-implementation.md#availability), then Chapter 01.
- **The platform owner:** Chapters 02, 04 and 06, then Chapter 09.
- **The policy owner:** Chapter 01's decision records, Chapter 05's enforcement gate and Chapter 07's bypasses and privacy scope.
- **ISSOs and reviewers of the code:** each chapter's requirements table and checklist, and Chapter 08's evidence.
- **Learners:** the [learning path](../../../training/global-secure-access/index.md), whose six modules each link two chapters' Lab 1 and run the guide's Lab 2.

## Where this workbook sits

This is one of the [developer workbooks](../index.md) under Projects in the Federal Modernization Workbook, the fourth piece of the [Global Secure Access implementation guide](../../../books/guides/global-secure-access-implementation.md#how-to-read) beside its narrated deck and [learning path](../../../training/global-secure-access/index.md). It links instead of rebuilding: the emergency access accounts and the privileged groups behind the administrative apps are [*Building Privileged Access*](../privileged-access/index.md)'s; the closure register that turns a Zero Trust Assessment's network findings into register entries is the [Zero Trust Assessment results kit](https://github.com/WhalerMike/modernization-workbook/tree/main/examples/zta-results)'s, whose `network-access` family points at the guide; and scheduled drift comparison is the [drift pipeline](https://github.com/WhalerMike/modernization-workbook/tree/main/examples/drift-pipeline)'s. The code downloads as one zip, [global-secure-access-code.zip](../../../../downloads/global-secure-access-code.zip), from the [Downloads](../../../downloads.md) page, and the [Labs](../../../training/labs.md#gsa) page lists every lab.

## Chapters

::: {#chapters}
:::

<!-- revisions:start: generated by scripts/generate_revisions.py from data/editions.yml; edit those, not this section -->

## Version and revision history {#version-history}

**Version 1.4**, in [edition 2026.12.4](../../../about/archive.md#edition-2026-12-4) (December 10, 2026). Every edition is kept on the [Archive](../../../about/archive.md) page; every change between editions is in the [commit history](https://github.com/WhalerMike/modernization-workbook/commits/main/docs/project-plans/developer-workbooks/global-secure-access).

| Version | Edition | Date | Changes |
|---|---|---|---|
| 1.4 | [2026.12.4](../../../about/archive.md#edition-2026-12-4) | 2026-12-10 | Record edition 2026.12.3: ZTA and Book 11 decks re-recorded, zta-results -Detail ([#1004](https://github.com/WhalerMike/modernization-workbook/pull/1004)) |
| 1.3 | [2026.12.3](../../../about/archive.md#edition-2026-12-3) | 2026-12-10 | Record edition 2026.12.2: the 8 re-recorded decks ([#988](https://github.com/WhalerMike/modernization-workbook/pull/988)) |
| 1.2 | [2026.12.2](../../../about/archive.md#edition-2026-12-2) | 2026-12-06 | Record edition 2026.12.1: every deck with a video, and the narration audio on a companion Release ([#986](https://github.com/WhalerMike/modernization-workbook/pull/986)) |
| 1.1 | [2026.12.1](../../../about/archive.md#edition-2026-12-1) | 2026-12-06 | Record edition 2026.12: 42 re-recorded decks, every published deck and the Word editions ([#983](https://github.com/WhalerMike/modernization-workbook/pull/983)) |
| 1.0 | [2026.12](../../../about/archive.md#edition-2026-12) | 2026-12-05 | Global Secure Access: kit and developer workbook ([#645](https://github.com/WhalerMike/modernization-workbook/pull/645)); Developer workbooks (Defender XDR, GSA, Azure Security): videos and manifest ([#652](https://github.com/WhalerMike/modernization-workbook/pull/652)); Approve all waiting pages (Nov 18) and the accepted decisions ([#653](https://github.com/WhalerMike/modernization-workbook/pull/653)); Tour blocks for approved workbooks; approve the 13 waiting pages ([#661](https://github.com/WhalerMike/modernization-workbook/pull/661)); Approved status on the workbook indexes, the Azure Security guide and the Book 18 deck ([#672](https://github.com/WhalerMike/modernization-workbook/pull/672)); Approve nine pages after the status wording fixes ([#672](https://github.com/WhalerMike/modernization-workbook/pull/672)) ([#673](https://github.com/WhalerMike/modernization-workbook/pull/673)); Workbook labs: Global Secure Access ([#818](https://github.com/WhalerMike/modernization-workbook/pull/818)); Approve the lab pages from the procedure rollout (105 pages) ([#828](https://github.com/WhalerMike/modernization-workbook/pull/828)); and 10 more ([all changes](https://github.com/WhalerMike/modernization-workbook/compare/edition-2026.11.5...edition-2026.12)) |

: Versions of this workbook, newest first {.striped .hover}

<!-- revisions:end -->

[^gsawi-deployments]: Microsoft Learn, "Microsoft Graph national cloud deployments," <https://learn.microsoft.com/graph/deployments> (read for the program's other workbooks; carried).
[^gsawi-limits]: Microsoft Learn, "Known limitations for Global Secure Access," Global Secure Access in Government Cloud, <https://learn.microsoft.com/entra/global-secure-access/reference-current-known-limitations> (read November 11, 2026, for the guide).
[^gsawi-beta]: Microsoft Learn, the beta notice on each Microsoft Graph beta page, for example "List forwardingProfiles," <https://learn.microsoft.com/graph/api/networkaccess-networkaccessroot-list-forwardingprofiles?view=graph-rest-beta> (accessed November 17, 2026).
