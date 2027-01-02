---
title: "Module 4: Cost and the portal move"
description: "Guide Steps 6 and 7: cut cost without blinding a rule, and move to the Defender portal before March 31, 2027 without breaking the automation. Lab 1 on fixtures; Lab 2 measures a test workspace's billable volume and finds automation rules the move affects."
doc-type: training-module
research-status: draft
research-type: training module
series-order: 4
review-status: approved
reviewed-sha256: 13a7008bb0596511d4e395a155f2a2602154fb7fba75b3ac981a164a6e61f114
last-reviewed: 2027-01-01
---
# Module 4: Cost and the portal move {.unnumbered}

*Part of the [Microsoft Sentinel learning path](index.md). Guide [Step 6](../../books/guides/sentinel-implementation.md#step-6-control-the-cost) and [Step 7](../../books/guides/sentinel-implementation.md#step-7-move-to-the-defender-portal). About 40 minutes, plus Lab 1 and Lab 2.*

![The module in one picture.](../../images/diagrams/training/art/tr-sen-04-opening.png){#fig-tr-sen-04-opening fig-alt="It Looks Done. Wait Until Monday. Module 4. Two changes that fool people. The bill went down: Good. But look again. Does a rule still need that log?; Test the rule after the cut. We moved to the new portal: Good. But look again. Does a ticket still open?; Does the right person get it? Sentinel leaves the Azure portal on March 31, 2027: Count back from that day, and start now."}

## Introduction (2 minutes) {#sen-m4-introduction}

These two changes have something in common: each looks finished long before it is. A smaller bill can hide a rule that stopped seeing its events. A portal move can succeed on Friday and leave the ticketing broken on Monday.

## Learning objectives (1 minute) {#sen-m4-objectives}

By the end of this module, you'll be able to:

- measure billable volume by table, and find data nobody reads;
- decide what has to happen before and after each cut;
- name the fields that change when Defender makes the incidents;
- plan a start-to-finish test of the move.

## Prerequisites (1 minute) {#sen-m4-prerequisites}

The path's [prerequisites](index.md#sen-prerequisites), and the kit unzipped as [Get the code](index.md#get-the-code) says.

## Unit 1: Cost without blind spots (10 minutes) {#sen-m4-unit-1}

Read the guide's [Step 6](../../books/guides/sentinel-implementation.md#step-6-control-the-cost), and follow its order for cutting. Then read the `CUT` row in [Chapter 06](../../project-plans/developer-workbooks/microsoft-sentinel/06-cost-without-blind-spots.md#the-code). A cut needs three things: a change record, the detection engineer's agreement, and a test that ran after the cut.

The daily cap isn't on the list of savings. When a workspace reaches it, collection of billable logs stops for the rest of the day.

![The order for cutting cost.](../../images/diagrams/guides/art/sentinel-cut-this-first.png){#fig-sentinel-cut-this-first fig-alt="Do Not Save Money by Going Blind: What to cut first. 1. Logs that arrive twice: Cut one. 2. Events nobody needs: Stop them at the source. 3. Logs that are not about security: Put them somewhere cheaper. 4. Copies that Defender already has: It keeps 30 days. Never: a log that a rule reads: In cheap storage, the rule cannot read it. After each cut, test the rules again: Do they still go off?"}

## Unit 2: The portal move (15 minutes) {#sen-m4-unit-2}

Read the guide's [Step 7](../../books/guides/sentinel-implementation.md#step-7-move-to-the-defender-portal). Support for Sentinel in the Azure portal ends on March 31, 2027, so start with the date and count back.

Then read [Chapter 07](../../project-plans/developer-workbooks/microsoft-sentinel/07-the-move-to-the-defender-portal.md#the-code) and look at its `AU` rows. An automation rule that depends on an incident's title, description or provider can act on the wrong incidents after the move, or on none. Read the rollback in Step 7 too: disconnecting the workspace also disconnects the Defender XDR connector.

![What changes when the workspace moves to the Defender portal.](../../images/diagrams/guides/art/sentinel-what-breaks.png){#fig-sentinel-what-breaks fig-alt="The Portal Is Moving. What Breaks? Your data stays where it is. The way alerts come in changes. Rules that ask 'who made this?': Now it always says Microsoft XDR. Tickets that copy the description: That part will be blank. Rules that look at the title: Titles can change. Several alerts: May become one. Trial alerts: You cannot see them there. Move the test one first: Follow one real example from alert to closed ticket."}

## Exercise: Lab 1, fixtures, no tenant (20 minutes) {#sen-m4-lab-1}

Run the developer workbook's [Chapter 06 Lab 1](../../project-plans/developer-workbooks/microsoft-sentinel/06-cost-without-blind-spots.md#lab-1-fixtures-no-tenant) and [Chapter 07 Lab 1](../../project-plans/developer-workbooks/microsoft-sentinel/07-the-move-to-the-defender-portal.md#lab-1-fixtures-no-tenant). The exact commands are there with what each printed, and they're also listed below.

<!-- labs:begin module-lab-1-commands (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-note #module-lab-1-commands collapse="false" title="The Lab 1 commands, on the fixtures"}
Every command in the 2 chapters' labs, chapter by chapter, in order, on the kit's fixtures, with no tenant.

The chapter's steps say what each command does and what to look for.

**[Chapter 06 Lab 1](../../project-plans/developer-workbooks/microsoft-sentinel/06-cost-without-blind-spots.md#lab-1-fixtures-no-tenant)**

```powershell
Set-Location C:\FMWLabs\microsoft-sentinel-code\microsoft-sentinel

$Run = "C:\FMWLabs\results\microsoft-sentinel-06\lab1\$(Get-Date -AsUTC -Format 'yyyy-MM-ddTHHmmssZ')"
New-Item -ItemType Directory -Path $Run -Force | Out-Null
$Run

# Step 1: Find what the money buys
./Invoke-SnCost.ps1 -SettingsPath tests/fixtures/settings.october.json -SnapshotPath tests/fixtures/snapshots/2026-10-05 -OutputPath "$Run/cost-october" -AsOf 2026-10-05T12:00:00Z

# Step 2: Run it again after the fixes
./Invoke-SnCost.ps1 -SettingsPath tests/fixtures/settings.november.json -SnapshotPath tests/fixtures/snapshots/2026-11-30 -OutputPath "$Run/cost-november" -AsOf 2026-11-30T12:00:00Z

# Step 3: Run the chapter's tests
Invoke-Pester -Path tests/Kit.Tests.ps1 -TagFilter ch06 -Output None -PassThru | Select-Object PassedCount, FailedCount

# After the steps
Get-ChildItem C:\FMWLabs\results\microsoft-sentinel-06\lab1 -Name
```

**[Chapter 07 Lab 1](../../project-plans/developer-workbooks/microsoft-sentinel/07-the-move-to-the-defender-portal.md#lab-1-fixtures-no-tenant)**

```powershell
Set-Location C:\FMWLabs\microsoft-sentinel-code\microsoft-sentinel

$Run = "C:\FMWLabs\results\microsoft-sentinel-07\lab1\$(Get-Date -AsUTC -Format 'yyyy-MM-ddTHHmmssZ')"
New-Item -ItemType Directory -Path $Run -Force | Out-Null
$Run

# Step 1: See what is left to do
./Invoke-SnMove.ps1 -SettingsPath tests/fixtures/settings.october.json -SnapshotPath tests/fixtures/snapshots/2026-10-05 -OutputPath "$Run/move-october" -AsOf 2026-10-05T12:00:00Z

# Step 2: Check the result after the move
./Invoke-SnMove.ps1 -SettingsPath tests/fixtures/settings.november.json -SnapshotPath tests/fixtures/snapshots/2026-11-30 -OutputPath "$Run/move-november" -AsOf 2026-11-30T12:00:00Z

# Step 3: Run the chapter's tests
Invoke-Pester -Path tests/Kit.Tests.ps1 -TagFilter ch07 -Output None -PassThru | Select-Object PassedCount, FailedCount

# After the steps
Get-ChildItem C:\FMWLabs\results\microsoft-sentinel-07\lab1 -Name
```
:::

<!-- labs:end -->

- **What you'll see:** an application log that is 17 percent of the volume and that no rule reads, a cut nobody tested, two automation rules the move would break, and a runbook that links to the old portal.
- **What to look for:** `CUT-01`. It explains the drop that Module 2 found.
- **Back-out:** nothing to delete. Results go to a dated folder under `C:\FMWLabs\results`.

## Exercise: Lab 2, a test workspace {#sen-m4-lab-2}

*Not timed. Not run by the authors. Never production.*

<!-- labs:begin lab-2-commands (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-note #lab-2-commands collapse="false" title="Every command in Lab 2"}
Every command in this lab, in order. Each step below says what it does and what to look for.

```powershell
# Step 1: Sign in
Connect-AzAccount -Environment AzureCloud -Tenant <tenant-id> -Subscription <subscription-id>

# Step 2: Find the workspace's ID
$workspace = Get-AzOperationalInsightsWorkspace -ResourceGroupName <resource-group> -Name <workspace-name>
$id = $workspace.CustomerId

# Step 3: Measure the billable volume by table
$query = @'
Usage
| where TimeGenerated > ago(32d)
| where StartTime >= startofday(ago(31d)) and EndTime < startofday(now())
| where IsBillable == true
| summarize BillableGB = round(sum(Quantity) / 1000., 2) by DataType
| sort by BillableGB desc
'@
(Invoke-AzOperationalInsightsQuery -WorkspaceId $id -Query $query).Results | Format-Table -AutoSize

# Step 4: Find automation rules that use a changed field
$path = '/subscriptions/<subscription-id>/resourceGroups/<resource-group>/providers/Microsoft.OperationalInsights/workspaces/<workspace-name>/providers/Microsoft.SecurityInsights/automationRules?api-version=2025-09-01'
$automation = while ($path) {
  $page = (Invoke-AzRestMethod -Method GET -Path $path).Content | ConvertFrom-Json
  $page.value
  $path = if ($page.nextLink) { ([uri]$page.nextLink).PathAndQuery }
}
$automation | ForEach-Object {
  $json = $_ | ConvertTo-Json -Depth 20
  foreach ($field in 'IncidentTitle', 'IncidentDescription', 'IncidentProviderName') {
    if ($json -match $field) { [pscustomobject]@{ Rule = $_.properties.displayName; Uses = $field } }
  }
}

# Step 5: Back it out
Disconnect-AzAccount | Out-Null
```

:::

<!-- labs:end -->

You measure billable volume and list the automation rules to fix, as the guide's G6 and G7 Validate steps do. Every step reads.

- **You need:** a test workspace with Sentinel turned on, an account with Microsoft Sentinel Reader on it, and the Az.Accounts and Az.OperationalInsights modules.
- **You'll replace:** `<tenant-id>`, `<subscription-id>`, `<resource-group>` and `<workspace-name>` (the last three are also in step 4).

1. **Sign in.**

    ```powershell
    Connect-AzAccount -Environment AzureCloud -Tenant <tenant-id> -Subscription <subscription-id>
    ```

    A GCC tenant's workspace is in commercial Azure, so the environment is `AzureCloud`.

2. **Find the workspace's ID.**

    ```powershell
    $workspace = Get-AzOperationalInsightsWorkspace -ResourceGroupName <resource-group> -Name <workspace-name>
    $id = $workspace.CustomerId
    ```

3. **Measure the billable volume by table.**

    ```powershell
    $query = @'
    Usage
    | where TimeGenerated > ago(32d)
    | where StartTime >= startofday(ago(31d)) and EndTime < startofday(now())
    | where IsBillable == true
    | summarize BillableGB = round(sum(Quantity) / 1000., 2) by DataType
    | sort by BillableGB desc
    '@
    (Invoke-AzOperationalInsightsQuery -WorkspaceId $id -Query $query).Results | Format-Table -AutoSize
    ```

    Expected result, as the guide states it: the five largest tables are on the source register, each with a rule or a written reason.

4. **Find automation rules that use a changed field.**

    ```powershell
    $path = '/subscriptions/<subscription-id>/resourceGroups/<resource-group>/providers/Microsoft.OperationalInsights/workspaces/<workspace-name>/providers/Microsoft.SecurityInsights/automationRules?api-version=2025-09-01'
    $automation = while ($path) {
      $page = (Invoke-AzRestMethod -Method GET -Path $path).Content | ConvertFrom-Json
      $page.value
      $path = if ($page.nextLink) { ([uri]$page.nextLink).PathAndQuery }
    }
    $automation | ForEach-Object {
      $json = $_ | ConvertTo-Json -Depth 20
      foreach ($field in 'IncidentTitle', 'IncidentDescription', 'IncidentProviderName') {
        if ($json -match $field) { [pscustomobject]@{ Rule = $_.properties.displayName; Uses = $field } }
      }
    }
    ```

    Expected result, as the guide states it: no rows, or each rule listed has been tested since the move. Playbooks aren't covered: search their definitions for the same fields.

5. **Back it out.**

    ```powershell
    Disconnect-AzAccount | Out-Null
    ```

    Nothing changed in Azure.

## Knowledge check (5 minutes) {#sen-m4-knowledge-check}

1. A table feeds a rule, and someone wants to collect fewer events. Who has to agree first?
    a. Nobody, if a change record exists.
    b. The detection engineer.
    c. The budget owner only.

2. When does a rule's test show that a cut was safe?
    a. When it ran after the cut.
    b. When it ran in the last year.
    c. When it ran in production.

3. After the move, what is the incident provider of an incident from a Sentinel rule?
    a. *Azure Sentinel*.
    b. The name of the rule.
    c. *Microsoft XDR*.

4. An automation rule closes incidents whose title contains a certain word. What should it use instead after the move?
    a. The analytics rule's name.
    b. The incident's description.
    c. A longer word.

::: {.callout-tip collapse="true"}
## Check your answers
1. **b.** [The guide's G6](../../books/guides/sentinel-implementation.md#step-6-control-the-cost).
2. **a.** An earlier test says nothing about the smaller data ([Chapter 06](../../project-plans/developer-workbooks/microsoft-sentinel/06-cost-without-blind-spots.md#the-code)).
3. **c.** So a condition on the provider no longer separates Sentinel's incidents from Defender's ([the guide's G7](../../books/guides/sentinel-implementation.md#step-7-move-to-the-defender-portal)).
4. **a.** Defender can change the title ([the guide's G7](../../books/guides/sentinel-implementation.md#step-7-move-to-the-defender-portal)).
:::

## Summary (1 minute) {#sen-m4-summary}

Retest after every cut, fix the automation before the move, and follow one event all the way to a closed ticket. **Federal requirements:** this module's gates support AU-4 (G6), with no KSI claimed, and IR-4, CM-3 and AU-6 (G7), with KSI-INR-RIR, KSI-CMT-LMC and KSI-MLA-RVL, as the guide's [Requirements and KSIs](../../books/guides/sentinel-implementation.md#requirements-and-ksis) table sets out. The agency's assessor decides whether a control is satisfied.

## Continue the path

[← Previous: Module 3 — Rules as code](03-rules-as-code.md) · [Path index](index.md) · [Next: Module 5 — The monthly run and its evidence →](05-the-monthly-run-and-its-evidence.md)
