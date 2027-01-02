---
title: "Module 1: Owned tools and the requirement"
description: "Guide Steps 1 and 2: record every security tool and unused license, give each function one of four marks, and write a requirement that names no product. Lab 1 on fixtures; Lab 2 exports a test tenant's licenses."
doc-type: training-module
research-status: draft
research-type: training module
series-order: 1
review-status: approved
reviewed-sha256: f3debb4b8490ac6dd82682438b9d74db1d38c3792943713c1d22ce18a5be3711
last-reviewed: 2027-01-01
---
# Module 1: Owned tools and the requirement {.unnumbered}

*Part of the [Security Tool Selection learning path](index.md). Guide [Step 1](../../books/guides/security-tool-selection-implementation.md#step-1-record-what-the-agency-owns) and [Step 2](../../books/guides/security-tool-selection-implementation.md#step-2-write-the-requirement). About 35 minutes, plus Lab 1 and Lab 2.*

![The module in one picture.](../../images/diagrams/training/art/tr-sts-01-opening.png){#fig-tr-sts-01-opening fig-alt="Do Not Start With a Demo: Module 1. Every tool looks good in a demo. Step 1, What do we own? Is it turned on? Step 2, What must it do? One line for each thing. Step 3, How will we test it? And what is a pass? Step 4, Now look at tools: Not before. Only one tool can pass your list? Then you wrote down a tool, not a need."}

## Introduction (2 minutes) {#sts-m1-introduction}

Most comparisons start with a product demonstration. This one starts with a list. The agency can't choose between an owned tool and a specialist until it knows what it owns, and it can't compare anything until it has written down what the tool must do.

## Learning objectives (1 minute) {#sts-m1-objectives}

By the end of this module, you'll be able to:

- mark each security function *one tool*, *overlap*, *owned but off* or *nothing*;
- explain why a provisioned license isn't a working control;
- write a requirement with a source, a test and a pass mark;
- spot a requirement that only one product could pass.

## Prerequisites (1 minute) {#sts-m1-prerequisites}

The path's [prerequisites](index.md#sts-prerequisites), and the kit unzipped as [Get the code](index.md#get-the-code) says.

## Unit 1: What the agency owns (10 minutes) {#sts-m1-unit-1}

Read the guide's [Step 1](../../books/guides/security-tool-selection-implementation.md#step-1-record-what-the-agency-owns). The license list comes from Microsoft Graph, and the rest from [Book 14's questionnaire](../../books/b14-compliance/appendix-b-product-inventory-questionnaire.md#security-operations). Then read how the kit compares the two in [Chapter 01](../../project-plans/developer-workbooks/security-tool-selection/01-what-the-agency-owns.md#the-code).

Watch for the mark *owned but off*. It means the agency may already be paying for the answer. It doesn't mean the owned tool is good enough: that's what the pilot is for.

![The four marks for a security function.](../../images/diagrams/guides/art/tools-four-marks.png){#fig-tools-four-marks fig-alt="Give Each Job One of Four Marks: Which one is it for you? One tool: Good. Leave it. Overlap: Two tools, one job. Owned, but off: You pay, and nobody uses it. Nothing: Nobody is watching. 'On' in the license list does not mean it works: It may not cover a single PC."}

## Unit 2: The requirement (12 minutes) {#sts-m1-unit-2}

Read the guide's [Step 2](../../books/guides/security-tool-selection-implementation.md#step-2-write-the-requirement) and its [requirement record](../../books/guides/security-tool-selection-implementation.md#requirement-record). Each *must* needs a federal source or a risk the CISO has signed.

Try this with the example table: cover the product names in your head and ask which tools could pass each line. If only one could, the line describes a product. [Chapter 02](../../project-plans/developer-workbooks/security-tool-selection/02-the-requirement-and-the-pilot-plan.md#the-code) shows what a script can catch, and what still needs a person from outside the project.

![A requirement any product can be tested against.](../../images/diagrams/guides/art/tools-name-no-product.png){#fig-tools-name-no-product fig-alt="Write What You Need. Name No Product. If you copy a brochure, you will buy the brochure. Not like this: A product in disguise. 'Must have SuperScan AI'; Only one company can pass. Like this: A test anyone can take. 'Cut off a PC in 15 minutes'; You can time it. Ask someone from another team to read it: Can they tell which one you like? Then write it again. SuperScan AI is a made-up name, and 15 minutes is an example."}

## Exercise: Lab 1, fixtures, no tenant (20 minutes) {#sts-m1-lab-1}

Run the developer workbook's [Chapter 01 Lab 1](../../project-plans/developer-workbooks/security-tool-selection/01-what-the-agency-owns.md#lab-1-fixtures-no-tenant) and [Chapter 02 Lab 1](../../project-plans/developer-workbooks/security-tool-selection/02-the-requirement-and-the-pilot-plan.md#lab-1-fixtures-no-tenant). The exact commands are there with what each printed, and they're also listed below.

<!-- labs:begin module-lab-1-commands (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-note #module-lab-1-commands collapse="false" title="The Lab 1 commands, on the fixtures"}
Every command in the 2 chapters' labs, chapter by chapter, in order, on the kit's fixtures, with no tenant.

The chapter's steps say what each command does and what to look for.

**[Chapter 01 Lab 1](../../project-plans/developer-workbooks/security-tool-selection/01-what-the-agency-owns.md#lab-1-fixtures-no-tenant)**

```powershell
Set-Location C:\FMWLabs\security-tool-selection-code\security-tool-selection

$Run = "C:\FMWLabs\results\security-tool-selection-01\lab1\$(Get-Date -AsUTC -Format 'yyyy-MM-ddTHHmmssZ')"
New-Item -ItemType Directory -Path $Run -Force | Out-Null
$Run

# Step 1: Export the snapshot from the fictional tenant
./Export-TsSnapshot.ps1 -SettingsPath tests/fixtures/settings.lab.json -FixturePath tests/fixtures/tenant-june -OutputPath "$Run/snapshot" -AsOf 2026-06-22T12:00:00Z

# Step 2: Check the register against it
./Invoke-TsInventory.ps1 -SettingsPath tests/fixtures/settings.lab.json -SnapshotPath "$Run/snapshot" -OutputPath "$Run/inventory" -AsOf 2026-06-22T12:00:00Z

# Step 3: See how many licenses the owned endpoint plan covers
Import-Csv "$Run/inventory/owned-plans.csv" | Where-Object Function -EQ 'endpoint-detection' | Format-Table -AutoSize

# Step 4: Run the chapter's tests
Invoke-Pester -Path tests/Kit.Tests.ps1 -TagFilter ch01 -Output None -PassThru | Select-Object PassedCount, FailedCount

# After the steps
Get-ChildItem C:\FMWLabs\results\security-tool-selection-01\lab1 -Name
```

**[Chapter 02 Lab 1](../../project-plans/developer-workbooks/security-tool-selection/02-the-requirement-and-the-pilot-plan.md#lab-1-fixtures-no-tenant)**

```powershell
Set-Location C:\FMWLabs\security-tool-selection-code\security-tool-selection

$Run = "C:\FMWLabs\results\security-tool-selection-02\lab1\$(Get-Date -AsUTC -Format 'yyyy-MM-ddTHHmmssZ')"
New-Item -ItemType Directory -Path $Run -Force | Out-Null
$Run

# Step 1: Check the draft record
./Invoke-TsRequirement.ps1 -SettingsPath tests/fixtures/settings.draft-shortlist.json -OutputPath "$Run/draft" -AsOf 2026-06-22T12:00:00Z

# Step 2: Check the signed record
./Invoke-TsRequirement.ps1 -SettingsPath tests/fixtures/settings.lab.json -OutputPath "$Run/signed" -AsOf 2026-06-22T12:00:00Z

# Step 3: Run the chapter's tests
Invoke-Pester -Path tests/Kit.Tests.ps1 -TagFilter ch02 -Output None -PassThru | Select-Object PassedCount, FailedCount

# After the steps
Get-ChildItem C:\FMWLabs\results\security-tool-selection-02\lab1 -Name
```
:::

<!-- labs:end -->

- **What you'll see:** an owned endpoint tool that is switched off, a security plan that isn't in the register, a scanner with no owner, and a draft requirement that names today's product.
- **What to look for:** the `TL-01` row. The notice date sets the whole case's deadline.
- **Back-out:** nothing to delete. Results go to a dated folder under `C:\FMWLabs\results`.

## Exercise: Lab 2, a test tenant {#sts-m1-lab-2}

*Not timed. Not run by the authors. Never production.*

<!-- labs:begin lab-2-commands (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-note #lab-2-commands collapse="false" title="Every command in Lab 2"}
Every command in this lab, in order. Each step below says what it does and what to look for.

```powershell
# Step 1: Sign in
Connect-MgGraph -Environment Global -TenantId <tenant-id> -Scopes LicenseAssignment.Read.All -NoWelcome

# Step 2: Export the service plans
Get-MgSubscribedSku -All | ForEach-Object {
  $sku = $_.SkuPartNumber
  $_.ServicePlans | Select-Object @{ n = 'Sku'; e = { $sku } }, ServicePlanName, ProvisioningStatus
} | Export-Csv "<evidence-folder>/service-plans.csv" -NoTypeInformation

# Step 3: Back it out
Disconnect-MgGraph | Out-Null
```

:::

<!-- labs:end -->

You export the tenant's licenses and service plans, as the guide's G1 Validate step does. Every step reads.

- **You need:** a test tenant, an account with the delegated permission `LicenseAssignment.Read.All`, and the Microsoft.Graph.Identity.DirectoryManagement module.
- **You'll replace:** `<tenant-id>` and `<evidence-folder>` (a folder inside the agency's boundary).

1. **Sign in.**

    ```powershell
    Connect-MgGraph -Environment Global -TenantId <tenant-id> -Scopes LicenseAssignment.Read.All -NoWelcome
    ```

2. **Export the service plans.**

    ```powershell
    Get-MgSubscribedSku -All | ForEach-Object {
      $sku = $_.SkuPartNumber
      $_.ServicePlans | Select-Object @{ n = 'Sku'; e = { $sku } }, ServicePlanName, ProvisioningStatus
    } | Export-Csv "<evidence-folder>/service-plans.csv" -NoTypeInformation
    ```

    Expected result, as the guide states it: every security service plan in the file appears in the questionnaire, in use or not.

3. **Back it out.**

    ```powershell
    Disconnect-MgGraph | Out-Null
    ```

    Nothing changed in the tenant.

## Knowledge check (5 minutes) {#sts-m1-knowledge-check}

1. A service plan's `ProvisioningStatus` is `Success`. What does that show?
    a. The feature is configured.
    b. The service is provisioned.
    c. Every device is covered.

2. A function has an active specialist tool, and the licenses include a Microsoft tool that nobody uses. Which mark does it get?
    a. Overlap.
    b. One tool.
    c. Owned but off.

3. What does a *must* need?
    a. A federal source, or a risk the CISO has signed.
    b. A vendor that can meet it.
    c. Agreement from every analyst.

4. Why does someone outside the project read the requirement record?
    a. To approve the budget.
    b. To see whether it describes one product without naming it.
    c. To check the spelling of product names.

::: {.callout-tip collapse="true"}
## Check your answers
1. **b.** It doesn't mean anyone configured it or that it covers a device ([the guide's G1](../../books/guides/security-tool-selection-implementation.md#step-1-record-what-the-agency-owns)).
2. **c.** *Overlap* needs two active tools ([Chapter 01](../../project-plans/developer-workbooks/security-tool-selection/01-what-the-agency-owns.md#the-code)).
3. **a.** [The guide's G2](../../books/guides/security-tool-selection-implementation.md#step-2-write-the-requirement).
4. **b.** A script finds a product's name, but not a description that fits only one product ([Chapter 02](../../project-plans/developer-workbooks/security-tool-selection/02-the-requirement-and-the-pilot-plan.md#what-it-leaves-to-you)).
:::

## Summary (1 minute) {#sts-m1-summary}

Know what you own, mark every function, and write what the tool must do before anyone names one. **Federal requirements:** this module's gates support CM-8 (G1), with KSI-PIY-GIV, and SA-4 (G2), with no KSI claimed, as the guide's [Requirements and KSIs](../../books/guides/security-tool-selection-implementation.md#requirements-and-ksis) table sets out. The agency's assessor decides whether a control is satisfied.

## Continue the path

[Path index](index.md) · [Next: Module 2 — The shortlist and the pilot plan →](02-the-shortlist-and-the-pilot-plan.md)
