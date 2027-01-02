---
title: "Module 3: The side-by-side pilot"
description: "Guide Step 5: run two tools on the same devices without letting them fight, measure coverage against the inventory, record every test for every tool, and log hours and cost honestly. Lab 1 on fixtures; Lab 2 reads one test device's antivirus mode."
doc-type: training-module
research-status: draft
research-type: training module
series-order: 3
review-status: approved
reviewed-sha256: f886793d765dc9eb610f0abb606d3651a9cdc1ac9ee91807a850e96c5039c127
last-reviewed: 2027-01-01
---
# Module 3: The side-by-side pilot {.unnumbered}

*Part of the [Security Tool Selection learning path](index.md). Guide [Step 5](../../books/guides/security-tool-selection-implementation.md#step-5-run-the-tools-side-by-side). About 40 minutes, plus Lab 1 and Lab 2.*

![The module in one picture.](../../images/diagrams/training/art/tr-sts-03-opening.png){#fig-tr-sts-03-opening fig-alt="Is the Test Fair? Module 3. Four things to measure. Four ways to fool yourself. How many PCs does it cover? Count against your own list, not the tool's. What does it catch? If it missed one, write that down too. How much work is it? Did they really open both tools? What does it cost? All the years, not just the first. A tool that only watches cannot show you how it stops things: So you are testing what it sees, and nothing more."}

## Introduction (2 minutes) {#sts-m3-introduction}

Two security products on one device can slow it down or block each other. Two products on different devices can't be compared. This module covers the way between, and then the four things a pilot measures: coverage, detection, effort and cost.

## Learning objectives (1 minute) {#sts-m3-objectives}

By the end of this module, you'll be able to:

- run Microsoft Defender Antivirus beside another product without two active antivirus engines;
- say what a passive pilot can't show;
- measure coverage against the inventory instead of a console;
- spot an unfair comparison of hours or cost.

## Prerequisites (1 minute) {#sts-m3-prerequisites}

The path's [prerequisites](index.md#sts-prerequisites), and the kit unzipped as [Get the code](index.md#get-the-code) says.

## Unit 1: Side by side, safely (12 minutes) {#sts-m3-unit-1}

Read [Endpoint tools](../../books/guides/security-tool-selection-implementation.md#endpoint-tools) in the guide's Step 5: one product protects while the other watches. On Windows Server, passive mode has to be set before onboarding. Then read [SIEM](../../books/guides/security-tool-selection-implementation.md#siem-tools), where both tools need the same events for a short time, and the [table of other functions](../../books/guides/security-tool-selection-implementation.md#other-tools).

Keep one limit in mind. Passive mode turns off prevention features, so a passive pilot compares detection only.

![One product protects while the other watches.](../../images/diagrams/guides/art/tools-one-watches.png){#fig-tools-one-watches fig-alt="One Protects. One Watches. Two active tools on one PC can fight. The tool you have now: Active. It stops threats; Nothing changes for users. The one you are testing: Passive. It only watches; It tells you what it saw. Watching is not blocking: To test blocking, give each tool its own group of PCs. This is how Microsoft Defender Antivirus can run beside another product."}

## Unit 2: Four measures (14 minutes) {#sts-m3-unit-2}

Read how [Chapter 04](../../project-plans/developer-workbooks/security-tool-selection/04-coverage-against-the-inventory.md#the-code) measures coverage. A device that stopped reporting last month isn't covered, and a name the inventory doesn't have isn't extra credit.

Then read how [Chapter 05](../../project-plans/developer-workbooks/security-tool-selection/05-detections-effort-and-cost.md#the-code) checks results, hours and cost. Each rule there closes a way to flatter one tool, usually by accident: a retest that hides a miss, an analyst who never opened the other console, or a first-year price used for three years.

![Coverage measured against the agency's own inventory.](../../images/diagrams/guides/art/tools-covered-of-what.png){#fig-tools-covered-of-what fig-alt="'100 Percent Covered.' Of What? A tool cannot see what it never met. This is an example. The tool says: 100 of 100 PCs: All the ones it knows. Your own list says: 125 PCs: All the ones you have. So the real answer is: 80 percent. Who are the other 25? And if the tool has a PC that is not on your list? Fix the list. The numbers are made up."}

## Exercise: Lab 1, fixtures, no tenant (20 minutes) {#sts-m3-lab-1}

Run the developer workbook's [Chapter 04 Lab 1](../../project-plans/developer-workbooks/security-tool-selection/04-coverage-against-the-inventory.md#lab-1-fixtures-no-tenant) and [Chapter 05 Lab 1](../../project-plans/developer-workbooks/security-tool-selection/05-detections-effort-and-cost.md#lab-1-fixtures-no-tenant). The exact commands are there with what each printed, and they're also listed below.

<!-- labs:begin module-lab-1-commands (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-note #module-lab-1-commands collapse="false" title="The Lab 1 commands, on the fixtures"}
Every command in the 2 chapters' labs, chapter by chapter, in order, on the kit's fixtures, with no tenant.

The chapter's steps say what each command does and what to look for.

**[Chapter 04 Lab 1](../../project-plans/developer-workbooks/security-tool-selection/04-coverage-against-the-inventory.md#lab-1-fixtures-no-tenant)**

```powershell
Set-Location C:\FMWLabs\security-tool-selection-code\security-tool-selection

$Run = "C:\FMWLabs\results\security-tool-selection-04\lab1\$(Get-Date -AsUTC -Format 'yyyy-MM-ddTHHmmssZ')"
New-Item -ItemType Directory -Path $Run -Force | Out-Null
$Run

# Step 1: Measure both tools on the pilot's last day
./Invoke-TsCoverage.ps1 -SettingsPath tests/fixtures/settings.lab.json -OutputPath "$Run/coverage" -AsOf 2026-07-31T12:00:00Z

# Step 2: Read coverage by platform
Import-Csv "$Run/coverage/coverage.csv" | Format-Table -AutoSize

# Step 3: Run the chapter's tests
Invoke-Pester -Path tests/Kit.Tests.ps1 -TagFilter ch04 -Output None -PassThru | Select-Object PassedCount, FailedCount

# After the steps
Get-ChildItem C:\FMWLabs\results\security-tool-selection-04\lab1 -Name
```

**[Chapter 05 Lab 1](../../project-plans/developer-workbooks/security-tool-selection/05-detections-effort-and-cost.md#lab-1-fixtures-no-tenant)**

```powershell
Set-Location C:\FMWLabs\security-tool-selection-code\security-tool-selection

$Run = "C:\FMWLabs\results\security-tool-selection-05\lab1\$(Get-Date -AsUTC -Format 'yyyy-MM-ddTHHmmssZ')"
New-Item -ItemType Directory -Path $Run -Force | Out-Null
$Run

# Step 1: Check the pilot's results
./Invoke-TsPilot.ps1 -SettingsPath tests/fixtures/settings.lab.json -OutputPath "$Run/pilot" -AsOf 2026-07-31T12:00:00Z

# Step 2: Read the cost over three years
Import-Csv "$Run/pilot/cost.csv" | Format-Table -AutoSize

# Step 3: Run the chapter's tests
Invoke-Pester -Path tests/Kit.Tests.ps1 -TagFilter ch05 -Output None -PassThru | Select-Object PassedCount, FailedCount

# After the steps
Get-ChildItem C:\FMWLabs\results\security-tool-selection-05\lab1 -Name
```
:::

<!-- labs:end -->

- **What you'll see:** a device that went silent, two Linux servers with no agent, a device with two active antivirus products, and a result that passed only on the second try.
- **What to look for:** the platform table in Chapter 04. One tool's total of 83.3% hides a zero for Linux.
- **Back-out:** nothing to delete. Results go to a dated folder under `C:\FMWLabs\results`.

## Exercise: Lab 2, one test device {#sts-m3-lab-2}

*Not timed. Not run by the authors. Never production.*

<!-- labs:begin lab-2-commands (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-note #lab-2-commands collapse="false" title="Every command in Lab 2"}
Every command in this lab, in order. Each step below says what it does and what to look for.

```powershell
# Step 1: Read the mode, on the device
Get-MpComputerStatus | Select-Object AMRunningMode, RealTimeProtectionEnabled
```

:::

<!-- labs:end -->

You read a Windows test device's antivirus mode, as the guide's G5 Validate step does.

- **You need:** a Windows test device onboarded to Defender for Endpoint, with another antivirus product installed if you can.
- **You'll replace:** nothing.

1. **Read the mode, on the device.**

    ```powershell
    Get-MpComputerStatus | Select-Object AMRunningMode, RealTimeProtectionEnabled
    ```

    Expected result, as the guide states it: passive on a pilot device, or EDR block mode if the plan turned that on. `Normal` beside another active product means two products are protecting the device: stop and fix it. There is nothing to back out.

## Knowledge check (5 minutes) {#sts-m3-knowledge-check}

1. `AMRunningMode` is `Normal` on a pilot device that also runs today's antivirus product. What does it mean?
    a. The pilot is set up correctly.
    b. Defender is off.
    c. Two products are active on one device.

2. Defender ran in passive mode for the whole pilot. Which comparison is fair?
    a. Prevention.
    b. Detection.
    c. Both.

3. A tool reports from a device that isn't in the inventory. How do you count it?
    a. As an inventory problem to fix.
    b. As extra coverage.
    c. As a covered device.

4. One analyst worked only the familiar console. What is wrong with the hours?
    a. Nothing, if the total is right.
    b. They can't be compared.
    c. They should be doubled.

::: {.callout-tip collapse="true"}
## Check your answers
1. **c.** [The guide's G5](../../books/guides/security-tool-selection-implementation.md#step-5-run-the-tools-side-by-side).
2. **b.** Passive mode turns off prevention features ([the guide](../../books/guides/security-tool-selection-implementation.md#endpoint-tools)).
3. **a.** [Chapter 04](../../project-plans/developer-workbooks/security-tool-selection/04-coverage-against-the-inventory.md#the-code).
4. **b.** [Chapter 05](../../project-plans/developer-workbooks/security-tool-selection/05-detections-effort-and-cost.md#the-code).
:::

## Summary (1 minute) {#sts-m3-summary}

Give both tools the same devices, tests and analysts, and measure against the inventory. **Federal requirements:** this module's gate supports SI-4, AU-6 and CA-2 (G5), with KSI-MLA-RVL and KSI-PIY-RIS, as the guide's [Requirements and KSIs](../../books/guides/security-tool-selection-implementation.md#requirements-and-ksis) table sets out. The agency's assessor decides whether a control is satisfied.

## Continue the path

[← Previous: Module 2 — The shortlist and the pilot plan](02-the-shortlist-and-the-pilot-plan.md) · [Path index](index.md) · [Next: Module 4 — Gaps and the decision →](04-gaps-and-the-decision.md)
