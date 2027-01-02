---
title: "Building Microsoft Sentinel"
subtitle: "A developer workbook for the Microsoft Sentinel implementation guide"
description: "A developer workbook for the Microsoft Sentinel guide: read-only checks that compare one Sentinel workspace with the agency's source register and rule library. What the workspace holds, the register itself, delivery, retention, rules as code, cost, the move to the Defender portal, and a monthly run that reports every change nobody recorded. Nine chapters follow one fictional workspace from October to December, each with a lab on fixtures and one in a test workspace."
doc-type: section-landing
fmw-eyebrow: "Projects · Developer workbook"
audience: [Technical]
family: dw-microsoft-sentinel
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
lifecycle_review: 2027-06-16
review-status: approved
reviewed-sha256: 3a41db3a48fb187c25f6e9278a9cf594ede8bccf99d381e983e792bb6d5a0a49
last-reviewed: 2027-01-01
---
# Building Microsoft Sentinel {.unnumbered}

*A developer workbook for the Microsoft Sentinel implementation guide*

![The workbook in one picture.](../../../images/diagrams/workbooks/art/dw-sen-path.png){#fig-dw-sen-path fig-alt="Chapter overview. Is Sentinel Really Watching? Nine chapters. The checks only read. Part 1, Know: Chapters 1 and 2. What is in there?; What should be? Part 2, Trust: Chapters 3 to 5. Do logs still come?; Do we keep them?; Are the rules ours? Part 3, Change: Chapters 6 and 7. Pay less, safely; Move the portal. Part 4, Keep: Chapters 8 and 9. Each month; Test, then production. One made-up agency, all the way through: You follow it from chapter to chapter (And you find what it missed). Quiet does not mean safe."}

::: {.callout-important appearance="default"}
## Status: approved
All nine chapters are written and approved. An approved page that changes goes back on the weekly source watch issue's list for review. The code is illustrative. Its tests pass on fictional files. It hasn't been run in a live tenant, none of the queries has been run, and the Bicep template hasn't been compiled. Microsoft facts were checked on December 16, 2026, and the verification log is in the repository.
:::

The [Microsoft Sentinel guide](../../../books/guides/sentinel-implementation.md) gives an agency eight gates for running Sentinel as a working detection service. Each gate has a check that a person can do by hand.

This workbook turns those checks into code. It compares the workspace with two files the agency keeps: the **source register**, which says what should arrive, and the **rule library**, which says what should run. Any difference is a finding until someone fixes it or writes down why it's there.

The code is in [`examples/microsoft-sentinel`](https://github.com/WhalerMike/modernization-workbook/tree/main/examples/microsoft-sentinel). It needs PowerShell 7.1 or later. Each chapter except the last has two labs:

- **Lab 1** runs on a laptop with fictional files and no tenant.
- **Lab 2** uses a test workspace or files of your own, with a way to back it out.

Chapter 09 is the deployment runbook. Its Lab 1 runs the runbook's tests.

**What the kit doesn't do.** It changes nothing in Azure. People deploy rules, change retention and cut data, each under a change record, and the kit checks the result. It can show that a rule matches its reviewed version. It can't show that the rule would catch an attacker.

## One workspace, followed through

The fixtures tell one story about a fictional agency, Contoso, with one Sentinel workspace.

- **October 5.** The first look. Every check finds something, such as a source nobody connected and a rule that Sentinel turned off by itself.
- **November 30.** The agency has worked through the gates and moved to the Defender portal. The same checks pass.
- **December 14.** Two weeks later, two things have changed that nobody wrote down.

The people, systems and numbers are made up.

## The pieces and how they connect

| Chapter | Guide gate | Kit |
|---|---|---|
| [01 What the workspace holds](01-what-the-workspace-holds.md) | G1 | `Export-SnSnapshot.ps1`, `Invoke-SnInventory.ps1` |
| [02 The source register](02-the-source-register.md) | G2 | `Invoke-SnRegister.ps1` |
| [03 Proving delivery](03-proving-delivery.md) | G3 | `Invoke-SnDelivery.ps1` |
| [04 Retention and tiers](04-retention-and-tiers.md) | G4 | `Invoke-SnRetention.ps1` |
| [05 Rules as code](05-rules-as-code.md) | G5 | `Invoke-SnRules.ps1`, `rules/`, `deploy/rules.bicep` |
| [06 Cost without blind spots](06-cost-without-blind-spots.md) | G6 | `Invoke-SnCost.ps1` |
| [07 The move to the Defender portal](07-the-move-to-the-defender-portal.md) | G7 | `Invoke-SnMove.ps1` |
| [08 Operating and evidence](08-operating-and-evidence.md) | G8 | `Invoke-SnOperate.ps1`, `Invoke-SnCaseRun.ps1`, `Invoke-SnEvidence.ps1` |
| [09 Deploying to test and production](09-deploying-to-test-and-production.md) | G8 | `deploy/` |

: Chapters, the gates they serve and the kit {.striped .hover}

One snapshot feeds Chapters 01 and 03 to 08. It makes eight reads through Azure Resource Manager and six log queries, all listed in `config/calls.json`, and one role covers them: Microsoft Sentinel Reader.

Related kits answer different questions. The [daily checks workbook](../daily-checks/index.md) is the SOC's daily screen, and [Building Defender XDR](../defender-xdr/index.md) checks how Defender is configured.

## Before you start

- PowerShell 7.1 or later and Pester 5 for Lab 1. Nothing else.
- The Az.Accounts and Az.OperationalInsights modules for a live snapshot.
- A test workspace with Sentinel turned on, never production, for the labs that say so.
- Real inputs stay inside the agency's boundary ([the kit's README](https://github.com/WhalerMike/modernization-workbook/blob/main/examples/microsoft-sentinel/README.md)).

## Get the code {#get-the-code}

Download [microsoft-sentinel-code.zip](../../../../downloads/microsoft-sentinel-code.zip) to your Downloads folder. The commands unzip it into `C:\FMWLabs\microsoft-sentinel-code`, so you work in `C:\FMWLabs\microsoft-sentinel-code\microsoft-sentinel`. Every Lab 1 command runs from there, as it does from `examples/microsoft-sentinel` in a clone of the repository.

In PowerShell 7:

```powershell
Expand-Archive -Path $HOME\Downloads\microsoft-sentinel-code.zip -DestinationPath C:\FMWLabs\microsoft-sentinel-code -Force
Set-Location C:\FMWLabs\microsoft-sentinel-code\microsoft-sentinel
Get-ChildItem C:\FMWLabs\microsoft-sentinel-code -Recurse -File | Unblock-File
```

In Bash on Linux or macOS, which use `~/FMWLabs` in place of `C:\FMWLabs`:

```bash
mkdir -p ~/FMWLabs
unzip -o ~/Downloads/microsoft-sentinel-code.zip -d ~/FMWLabs/microsoft-sentinel-code
cd ~/FMWLabs/microsoft-sentinel-code/microsoft-sentinel
```

[Set Up for the Labs](../../../training/lab-setup.md) covers PowerShell 7, Pester and Git Bash.

## Chapters

::: {#chapters}
:::

<!-- revisions:start: generated by scripts/generate_revisions.py from data/editions.yml; edit those, not this section -->

## Version and revision history {#version-history}

This workbook has not been published in an edition yet. Each edition is kept, with its Word editions, decks and videos, on the [Archive](../../../about/archive.md) page. Every change so far is in the [commit history](https://github.com/WhalerMike/modernization-workbook/commits/main/docs/project-plans/developer-workbooks/microsoft-sentinel).

<!-- revisions:end -->
