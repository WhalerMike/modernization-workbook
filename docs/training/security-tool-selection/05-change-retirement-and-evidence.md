---
title: "Module 5: Change, retirement and evidence"
description: "Guide Steps 7 and 8: move with no day unwatched, carry the detections and logs across, remove every trace of the old tool, and reopen the decision when the facts change. Lab 1 on fixtures; Lab 2 looks for a product in a test tenant's software inventory."
doc-type: training-module
research-status: draft
research-type: training module
series-order: 5
review-status: approved
reviewed-sha256: 9c014ffffa9b0a4d5ddb1f449bef5b01eeceadbba673d696ccf45a976801a337
last-reviewed: 2027-01-01
---
# Module 5: Change, retirement and evidence {.unnumbered}

*Part of the [Security Tool Selection learning path](index.md). Guide [Step 7](../../books/guides/security-tool-selection-implementation.md#step-7-make-the-change-safely) and [Step 8](../../books/guides/security-tool-selection-implementation.md#step-8-retire-the-overlap-and-reassess). About 40 minutes, plus Lab 1 and Lab 2.*

![The module in one picture.](../../images/diagrams/training/art/tr-sts-05-opening.png){#fig-tr-sts-05-opening fig-alt="The Old Tool Is Gone. Is It? Module 5. Most trouble comes after you choose. A PC: Nobody watches it now. A rule: It did not move to the new tool. A key: It still works a year later. Old logs: Who keeps them? The new tool must report before the old one leaves: Not one day without a guard. Some steps cannot be undone: Read about those first."}

## Introduction (2 minutes) {#sts-m5-introduction}

The decision is made, and now the agency has two tools, two teams and a date. Most of the risk is here: a device nobody watches, a rule that didn't move, an API key that still works a year later.

## Learning objectives (1 minute) {#sts-m5-objectives}

By the end of this module, you'll be able to:

- plan a change in which the new tool reports before the old one leaves;
- decide what happens to each old detection and each old log;
- list what a retired security tool leaves behind;
- name the events that reopen the decision.

## Prerequisites (1 minute) {#sts-m5-prerequisites}

The path's [prerequisites](index.md#sts-prerequisites), and the kit unzipped as [Get the code](index.md#get-the-code) says.

## Unit 1: A change with no gap (12 minutes) {#sts-m5-unit-1}

Read the guide's [Step 7](../../books/guides/security-tool-selection-implementation.md#step-7-make-the-change-safely). Overlap, then remove. Then read the three checks in [Chapter 07](../../project-plans/developer-workbooks/security-tool-selection/07-the-change-and-the-retirement.md#the-code): unwatched days, detections and logs.

Plan the rollback early. On a server with tamper protection, Defender Antivirus can go from passive to active, but not back ([Step 7](../../books/guides/security-tool-selection-implementation.md#step-7-make-the-change-safely)).

![The new tool reports before the old one leaves.](../../images/diagrams/guides/art/tools-new-in-old-out.png){#fig-tools-new-in-old-out fig-alt="New One In. Then Old One Out. Never a day with nobody watching. Step 1, The old tool: Still on. Step 2, Add the new tool: On the same PC. Step 3, Does it report? Check, do not guess. Step 4, Now remove the old one: Then the next group. Turning off an old log system? Move its logs first. You may have to keep them for years."}

## Unit 2: Nothing left behind (8 minutes) {#sts-m5-unit-2}

Read the first half of the guide's [Step 8](../../books/guides/security-tool-selection-implementation.md#step-8-retire-the-overlap-and-reassess) and the kinds of leftover in [Chapter 07](../../project-plans/developer-workbooks/security-tool-selection/07-the-change-and-the-retirement.md#the-code). The agent is the easy part. Accounts, keys, exclusions and firewall rules stay until someone removes them.

![What a retired security tool leaves behind.](../../images/diagrams/guides/art/tools-really-gone.png){#fig-tools-really-gone fig-alt="Is It Really Gone? Old tools leave things behind. The program: On a PC someone forgot. Its accounts and keys: They still open doors. Its safe list: Folders nobody scans. Your data: On their servers. The contract: It renews by itself. Searched, and found nothing? Did the same search find it before? If not, it proves nothing."}

## Unit 3: When the facts change (8 minutes) {#sts-m5-unit-3}

Read the rest of [Step 8](../../books/guides/security-tool-selection-implementation.md#step-8-retire-the-overlap-and-reassess), then how [Chapter 08](../../project-plans/developer-workbooks/security-tool-selection/08-reassessment-and-evidence.md#the-code) finds triggers and keeps evidence. [Chapter 09](../../project-plans/developer-workbooks/security-tool-selection/09-deploying-to-test-and-production.md#the-code) puts only that check on a schedule. The decision itself stays with people.

## Exercise: Lab 1, fixtures, no tenant (20 minutes) {#sts-m5-lab-1}

Run the developer workbook's [Chapter 07 Lab 1](../../project-plans/developer-workbooks/security-tool-selection/07-the-change-and-the-retirement.md#lab-1-fixtures-no-tenant), [Chapter 08 Lab 1](../../project-plans/developer-workbooks/security-tool-selection/08-reassessment-and-evidence.md#lab-1-fixtures-no-tenant) and [Chapter 09 Lab 1](../../project-plans/developer-workbooks/security-tool-selection/09-deploying-to-test-and-production.md#lab-1-fixtures-no-tenant). The exact commands are there with what each printed, and they're also listed below.

<!-- labs:begin module-lab-1-commands (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-note #module-lab-1-commands collapse="false" title="The Lab 1 commands, on the fixtures"}
Every command in the 3 chapters' labs, chapter by chapter, in order, on the kit's fixtures, with no tenant.

The chapter's steps say what each command does and what to look for.

**[Chapter 07 Lab 1](../../project-plans/developer-workbooks/security-tool-selection/07-the-change-and-the-retirement.md#lab-1-fixtures-no-tenant)**

```powershell
Set-Location C:\FMWLabs\security-tool-selection-code\security-tool-selection

$Run = "C:\FMWLabs\results\security-tool-selection-07\lab1\$(Get-Date -AsUTC -Format 'yyyy-MM-ddTHHmmssZ')"
New-Item -ItemType Directory -Path $Run -Force | Out-Null
$Run

# Step 1: Check the move
./Invoke-TsChange.ps1 -SettingsPath tests/fixtures/settings.lab.json -OutputPath "$Run/change" -AsOf 2026-09-21T12:00:00Z

# Step 2: Read the unwatched days
Import-Csv "$Run/change/monitoring-gaps.csv" | Format-Table -AutoSize

# Step 3: Check the retirement
./Invoke-TsRetirement.ps1 -SettingsPath tests/fixtures/settings.lab.json -OutputPath "$Run/retirement" -AsOf 2026-10-30T12:00:00Z

# Step 4: Run the chapter's tests
Invoke-Pester -Path tests/Kit.Tests.ps1 -TagFilter ch07 -Output None -PassThru | Select-Object PassedCount, FailedCount

# After the steps
Get-ChildItem C:\FMWLabs\results\security-tool-selection-07\lab1 -Name
```

**[Chapter 08 Lab 1](../../project-plans/developer-workbooks/security-tool-selection/08-reassessment-and-evidence.md#lab-1-fixtures-no-tenant)**

```powershell
Set-Location C:\FMWLabs\security-tool-selection-code\security-tool-selection

$Run = "C:\FMWLabs\results\security-tool-selection-08\lab1\$(Get-Date -AsUTC -Format 'yyyy-MM-ddTHHmmssZ')"
New-Item -ItemType Directory -Path $Run -Force | Out-Null
$Run

# Step 1: Compare June with December
./Invoke-TsReassess.ps1 -SettingsPath tests/fixtures/settings.reassess.json -BaselinePath tests/fixtures/snapshots/2026-06-22 -SnapshotPath tests/fixtures/snapshots/2026-12-15 -OutputPath "$Run/reassess" -AsOf 2026-12-15T12:00:00Z

# Step 2: Run the whole case, with evidence
./Invoke-TsCaseRun.ps1 -SettingsPath tests/fixtures/settings.lab.json -SnapshotPath tests/fixtures/snapshots/2026-06-22 -RunRoot "$Run/case" -EvidencePath "$Run/evidence" -AsOf 2026-10-30T12:00:00Z

# Step 3: Verify the evidence
./Invoke-TsEvidence.ps1 -EvidencePath "$Run/evidence" -Check

# Step 4: Run the chapter's tests
Invoke-Pester -Path tests/Evidence.Tests.ps1 -TagFilter ch08 -Output None -PassThru | Select-Object PassedCount, FailedCount

# After the steps
Get-ChildItem C:\FMWLabs\results\security-tool-selection-08\lab1 -Name
```

**[Chapter 09 Lab 1](../../project-plans/developer-workbooks/security-tool-selection/09-deploying-to-test-and-production.md#lab-1-fixtures-no-tenant)**

```powershell
Set-Location C:\FMWLabs\security-tool-selection-code\security-tool-selection

$Run = "C:\FMWLabs\results\security-tool-selection-09\lab1\$(Get-Date -AsUTC -Format 'yyyy-MM-ddTHHmmssZ')"
New-Item -ItemType Directory -Path $Run -Force | Out-Null
$Run

# Step 1: Read the settings template
Get-Content deploy/settings.template.json

# Step 2: Run the chapter's tests
Invoke-Pester -Path deploy/tests -Output None -PassThru | Select-Object PassedCount, FailedCount

# After the steps
Get-ChildItem C:\FMWLabs\results\security-tool-selection-09\lab1 -Name
```
:::

<!-- labs:end -->

- **What you'll see:** a device with two unwatched days, a rule moved but never tested, a log with no home, a working API key, and a new security plan in the licenses.
- **What to look for:** what the kit accepts as proof. An empty software query counts only if the same query found the product before.
- **Back-out:** nothing to delete. Results go to a dated folder under `C:\FMWLabs\results`.

## Exercise: Lab 2, a test tenant {#sts-m5-lab-2}

*Not timed. Not run by the authors. Never production.*

<!-- labs:begin lab-2-commands (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-note #lab-2-commands collapse="false" title="Every command in Lab 2"}
Every command in this lab, in order. Each step below says what it does and what to look for.

```powershell
# Step 1: Sign in
Connect-MgGraph -Environment Global -TenantId <tenant-id> -Scopes ThreatHunting.Read.All -NoWelcome

# Step 2: Look for the vendor's software
$kql = @'
DeviceTvmSoftwareInventory
| where SoftwareVendor has "<vendor>"
| summarize Devices = dcount(DeviceId) by SoftwareVendor, SoftwareName, SoftwareVersion
'@
$body = @{ Query = $kql } | ConvertTo-Json
$answer = Invoke-MgGraphRequest -Method POST -Uri 'v1.0/security/runHuntingQuery' -Body $body -ContentType 'application/json'
$answer.results | ForEach-Object { [pscustomobject]$_ } | Format-Table -AutoSize

# Step 3: Back it out
Disconnect-MgGraph | Out-Null
```

:::

<!-- labs:end -->

You check that the software query can find a product, as the guide's G8 Validate step asks you to do before a retirement. Every step reads.

- **You need:** a test tenant with Defender Vulnerability Management data, an account with the delegated permission `ThreatHunting.Read.All` and a role that can read device data.
- **You'll replace:** `<tenant-id>` and `<vendor>` (a vendor whose software is on a test device).

1. **Sign in.**

    ```powershell
    Connect-MgGraph -Environment Global -TenantId <tenant-id> -Scopes ThreatHunting.Read.All -NoWelcome
    ```

2. **Look for the vendor's software.**

    ```powershell
    $kql = @'
    DeviceTvmSoftwareInventory
    | where SoftwareVendor has "<vendor>"
    | summarize Devices = dcount(DeviceId) by SoftwareVendor, SoftwareName, SoftwareVersion
    '@
    $body = @{ Query = $kql } | ConvertTo-Json
    $answer = Invoke-MgGraphRequest -Method POST -Uri 'v1.0/security/runHuntingQuery' -Body $body -ContentType 'application/json'
    $answer.results | ForEach-Object { [pscustomobject]$_ } | Format-Table -AutoSize
    ```

    Expected result: at least one row before a retirement. After it, the guide's pass condition is no rows.

3. **Back it out.**

    ```powershell
    Disconnect-MgGraph | Out-Null
    ```

    Nothing changed in the tenant.

## Knowledge check (5 minutes) {#sts-m5-knowledge-check}

1. When is the old agent removed from a device?
    a. Before the new one is installed.
    b. After the new one reports from that device.
    c. On the contract's last day.

2. The software query for the old vendor returns nothing. When is that proof?
    a. When the same query found the product before the retirement.
    b. Always.
    c. Never.

3. A shortlisted tool's FedRAMP listing changes. What happens?
    a. Nothing until the yearly review.
    b. The contract ends.
    c. It's a trigger: look at the decision again, and record what was done.

4. Which part of this work runs on a schedule?
    a. The decision.
    b. The read-only reassessment.
    c. The retirement.

::: {.callout-tip collapse="true"}
## Check your answers
1. **b.** [The guide's G7](../../books/guides/security-tool-selection-implementation.md#step-7-make-the-change-safely).
2. **a.** [Chapter 07](../../project-plans/developer-workbooks/security-tool-selection/07-the-change-and-the-retirement.md#the-code).
3. **c.** [Chapter 08](../../project-plans/developer-workbooks/security-tool-selection/08-reassessment-and-evidence.md#the-code).
4. **b.** [Chapter 09](../../project-plans/developer-workbooks/security-tool-selection/09-deploying-to-test-and-production.md#the-code).
:::

## Summary (1 minute) {#sts-m5-summary}

Overlap before you remove, take everything out, and let a change in the facts reopen the decision. **Federal requirements:** this module's gates support CM-3, SI-4 and AU-11 (G7), with KSI-CMT-LMC, KSI-MLA-RVL and KSI-MLA-OSM, and CM-8, AC-2 and MP-6 (G8), with KSI-PIY-GIV and KSI-IAM-APM, as the guide's [Requirements and KSIs](../../books/guides/security-tool-selection-implementation.md#requirements-and-ksis) table sets out. The agency's assessor decides whether a control is satisfied.

## Continue the path

[← Previous: Module 4 — Gaps and the decision](04-gaps-and-the-decision.md) · [Path index](index.md)
