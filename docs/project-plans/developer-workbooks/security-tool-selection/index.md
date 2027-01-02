---
title: "Building Security Tool Selection"
subtitle: "A developer workbook for the security tool selection implementation guide"
description: "A developer workbook for the security tool selection guide: the read-only checks that turn a choice between an owned security tool and a specialist into data an assessor can follow. The tool register against the tenant's licenses, the requirement record and pilot plan, FedRAMP status, coverage against the inventory, test results, effort and cost, the gap and decision records, the change and the retirement, and the triggers that reopen a decision. Nine chapters follow one fictional case, each with a lab on fixtures and one of your own."
doc-type: section-landing
fmw-eyebrow: "Projects · Developer workbook"
audience: [Technical]
family: dw-security-tool-selection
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
lifecycle_review: 2027-06-15
review-status: approved
reviewed-sha256: d9b9d793526b8d86f83d95cb2f79ea13543ec009778a034d9657209efeb9db17
last-reviewed: 2027-01-01
---
# Building Security Tool Selection {.unnumbered}

*A developer workbook for the security tool selection implementation guide*

![The workbook in one picture.](../../../images/diagrams/workbooks/art/dw-sts-path.png){#fig-dw-sts-path fig-alt="Chapter overview. A Choice Others Can Check: Nine chapters. The code checks the facts. People choose. Part 1, Before: Chapters 1 to 3. What do we own?; What do we need?; May we use it? Part 2, Test: Chapters 4 and 5. How many PCs?; What did it catch? Part 3, Choose: Chapters 6 and 7. Write it down; Change over. Part 4, After: Chapters 8 and 9. Is it still right?; Test, then production. Every chapter has two labs: Lab 1 (One made-up agency picks a tool); Lab 2 (Your own test, or your own choice). No chapter tells you which tool to buy."}

::: {.callout-important appearance="default"}
## Status: approved
All nine chapters are written and approved. An approved page that changes goes back on the weekly source watch issue's list for review. The code is illustrative. Its tests pass on fictional files, and it hasn't been run in a live tenant. Microsoft and FedRAMP facts were checked on December 15, 2026, and the verification log is in the repository.
:::

The [security tool selection guide](../../../books/guides/security-tool-selection-implementation.md) gives an agency eight gates for choosing between a security tool it already owns and a specialist product. Each gate has a check that a person can do by hand.

This workbook turns those checks into code. Every number in the decision then leads back to a file, and a later change in the facts reopens the decision.

The code is in [`examples/security-tool-selection`](https://github.com/WhalerMike/modernization-workbook/tree/main/examples/security-tool-selection). It needs PowerShell 7.1 or later. Each chapter except the last has two labs:

- **Lab 1** runs on a laptop with fictional files and no tenant.
- **Lab 2** uses a test tenant or a case of your own, with a way to back it out.

Chapter 09 is the deployment runbook. Its Lab 1 runs the runbook's tests.

**What the kit doesn't do.** It gives no score and names no winner. The CISO decides, and the authorizing official decides each remaining gap. It writes nothing to the tenant, and it moves and removes nothing.

## One case, followed through

The fixtures tell one story about a fictional agency, Contoso, in Microsoft 365 GCC. Its SOC knows Fabrikam Endpoint well. Its licenses already include Microsoft Defender for Endpoint, which nobody has turned on. The Fabrikam contract's notice date is September 30.

Each chapter finds at least one planted problem, such as a device that nobody watched for two days. The products, vendors, prices and results are made up. They say nothing about how real products compare.

## The pieces and how they connect

| Chapter | Guide gates | Kit |
|---|---|---|
| [01 What the agency owns](01-what-the-agency-owns.md) | G1 | `Export-TsSnapshot.ps1`, `Invoke-TsInventory.ps1` |
| [02 The requirement and the pilot plan](02-the-requirement-and-the-pilot-plan.md) | G2, G4 | `Invoke-TsRequirement.ps1` |
| [03 The shortlist and FedRAMP](03-the-shortlist-and-fedramp.md) | G3 | `Invoke-TsAuthorization.ps1` |
| [04 Coverage against the inventory](04-coverage-against-the-inventory.md) | G5, G7 | `Invoke-TsCoverage.ps1` |
| [05 Detections, effort and cost](05-detections-effort-and-cost.md) | G5 | `Invoke-TsPilot.ps1` |
| [06 Gaps and the decision](06-gaps-and-the-decision.md) | G6 | `Invoke-TsDecision.ps1` |
| [07 The change and the retirement](07-the-change-and-the-retirement.md) | G7, G8 | `Invoke-TsChange.ps1`, `Invoke-TsRetirement.ps1` |
| [08 Reassessment and evidence](08-reassessment-and-evidence.md) | G8 | `Invoke-TsReassess.ps1`, `Invoke-TsCaseRun.ps1`, `Invoke-TsEvidence.ps1` |
| [09 Deploying to test and production](09-deploying-to-test-and-production.md) | G8 | `deploy/` |

: Chapters, the gates they serve and the kit {.striped .hover}

The kit makes two reads: the tenant's licenses through Microsoft Graph, and the public FedRAMP Marketplace data. Everything else is a CSV or JSON file that the team fills from a template. The labs show how to export the device and software lists from a tool's own console or query.

The examples follow endpoint detection. The checks work the same way for the other nine functions in `config/functions.json`, such as SIEM or email security. For a SIEM, the inventory lists log sources in place of devices.

## Before you start

- PowerShell 7.1 or later and Pester 5 for Lab 1. Nothing else.
- The Microsoft.Graph.Authentication and Microsoft.Graph.Identity.DirectoryManagement modules for a live snapshot.
- A test tenant, never production, for the labs that say so.
- Real inputs stay inside the agency's boundary ([the kit's README](https://github.com/WhalerMike/modernization-workbook/blob/main/examples/security-tool-selection/README.md#your-inputs-stay-at-work)).

## Get the code {#get-the-code}

Download [security-tool-selection-code.zip](../../../../downloads/security-tool-selection-code.zip) to your Downloads folder. The commands unzip it into `C:\FMWLabs\security-tool-selection-code`, so you work in `C:\FMWLabs\security-tool-selection-code\security-tool-selection`. Every Lab 1 command runs from there, as it does from `examples/security-tool-selection` in a clone of the repository.

In PowerShell 7:

```powershell
Expand-Archive -Path $HOME\Downloads\security-tool-selection-code.zip -DestinationPath C:\FMWLabs\security-tool-selection-code -Force
Set-Location C:\FMWLabs\security-tool-selection-code\security-tool-selection
Get-ChildItem C:\FMWLabs\security-tool-selection-code -Recurse -File | Unblock-File
```

In Bash on Linux or macOS, which use `~/FMWLabs` in place of `C:\FMWLabs`:

```bash
mkdir -p ~/FMWLabs
unzip -o ~/Downloads/security-tool-selection-code.zip -d ~/FMWLabs/security-tool-selection-code
cd ~/FMWLabs/security-tool-selection-code/security-tool-selection
```

[Set Up for the Labs](../../../training/lab-setup.md) covers PowerShell 7, Pester and Git Bash.

## Chapters

::: {#chapters}
:::

<!-- revisions:start: generated by scripts/generate_revisions.py from data/editions.yml; edit those, not this section -->

## Version and revision history {#version-history}

This workbook has not been published in an edition yet. Each edition is kept, with its Word editions, decks and videos, on the [Archive](../../../about/archive.md) page. Every change so far is in the [commit history](https://github.com/WhalerMike/modernization-workbook/commits/main/docs/project-plans/developer-workbooks/security-tool-selection).

<!-- revisions:end -->
