---
title: "Module 3: The morning checks on a schedule"
description: "Book 15, Chapter 12's sixth, seventh and eighth tasks and workbook Chapter 03: the morning synchronization check from the cloud side with what changed since yesterday, the custom role review against an approved register, and the check that each server forwards its event logs through Azure Monitor Agent instead of to a share; each a read-only job with a dated, hashed run folder that exits 2 on findings. About 50 minutes, with a lab on fixtures and a test tenant and subscription lab."
doc-type: training-module
research-status: draft
research-type: training module
research-book: "Book 15"
series-order: 3
review-status: approved
reviewed-sha256: 71c7ba84a8af05b025469d04ca34be0e53d9cfa1cad53dc8cdd60d869c37b2f1
last-reviewed: 2027-01-01
---
# Module 3: The morning checks on a schedule {.unnumbered}

*Part of the [Help Desk Automation learning path](index.md). Book 15, Chapter 12, tasks 6, 7 and 8. Workbook [Chapter 03](../../project-plans/developer-workbooks/help-desk-automation/03-scheduled-checks-sync-roles-and-logs.md). About 50 minutes.*

![The module in one picture.](../../images/diagrams/training/art/tr-hd-03-opening.png){#fig-tr-hd-03-opening fig-alt="Three Checks Before Coffee: Module 3. A machine looks. You read one page. Did the accounts sync? From AD to the cloud. Did a role change? It should be just what we approved. Is a server silent? Its logs should be leaving. It tells you what is new since yesterday: So you do not read the same thing again. No page this morning? That is a problem too. Find out why."}

## Introduction (3 minutes)

Three of the desk's standing chores answer questions a read-only job can answer before anyone arrives: did synchronization run, and did anything break; does every custom role still have exactly its approved permissions; and is every server still sending its event logs somewhere the administrators can't change them. Each job here reads with the help desk audit reader app, writes a dated folder whose manifest hashes every file, and exits 2 when it found something, so the scheduler's history shows it.

**The federal requirement.**

| Requirement | KSI | Evidence |
|---|---|---|
| CA-7; SI-4; AU-6; CP-9: synchronization and service health every morning | KSI-MLA-EVC | `status.json`, `report.md`, `findings.json` |
| AC-2; AC-6; AC-6(7): custom roles against the approved register | KSI-IAM-ELP; KSI-IAM-JIT | `roles.json`, `findings.json` |
| AU-2; AU-6; AU-9; AU-11: event logs forwarded, not written to a share | KSI-MLA-OSM; KSI-MLA-LET; KSI-MLA-RVL | `servers.json`, `findings.json`, the data collection rule |

KSI-MLA-OSM appears only beside a control it cites: [Book 13, Appendix A](../../books/b13-governance/appendix-a-requirements-mapping.md) lists AU-6(1), AU-6(3) and AU-6(4) among that indicator's related controls, not AU-6, CA-7, CP-9 or SI-4, so a row whose evidence supports those controls doesn't name it.

The outputs support these controls; the assessor decides them. KSIs are FedRAMP 20x indicators for cloud service providers; the mapping is the program's *(design guidance)*.

## Learning objectives (1 minute)

After this module, you'll be able to:

- say when the synchronization check calls a cycle late, and why;
- read the morning report's "changed since the last run";
- name the four role review findings;
- tell a server that isn't associated with the rule from one that has gone silent;
- run a job as the scheduled task would and read its exit code.

## Prerequisites (1 minute)

- [Module 2](02-consent-requests-and-the-approver.md), which ran the consent job the same way.
- Book 15, Chapter 12's [morning synchronization check](../../books/b15-day2-operations/12-the-day-two-runbook.md#the-morning-synchronization-check), [event-log handling](../../books/b15-day2-operations/12-the-day-two-runbook.md#event-log-handling) and [custom administrative roles](../../books/b15-day2-operations/12-the-day-two-runbook.md#custom-administrative-roles).

## Unit 1: The three checks (10 minutes)

Read the chapter's [What Microsoft gives you](../../project-plans/developer-workbooks/help-desk-automation/03-scheduled-checks-sync-roles-and-logs.md#what-microsoft-gives-you), [What it leaves to you](../../project-plans/developer-workbooks/help-desk-automation/03-scheduled-checks-sync-roles-and-logs.md#what-it-leaves-to-you) and [The three checks](../../project-plans/developer-workbooks/help-desk-automation/03-scheduled-checks-sync-roles-and-logs.md#the-three-checks).

## Unit 2: The rule and the runner (5 minutes)

Read [The data collection rule](../../project-plans/developer-workbooks/help-desk-automation/03-scheduled-checks-sync-roles-and-logs.md#the-data-collection-rule) and [The job runner](../../project-plans/developer-workbooks/help-desk-automation/03-scheduled-checks-sync-roles-and-logs.md#the-job-runner), then the [Dangers](../../project-plans/developer-workbooks/help-desk-automation/03-scheduled-checks-sync-roles-and-logs.md#dangers).

## Exercise: Lab 1, fixtures, no tenant (25 minutes)

This is the workbook's [Chapter 03, Lab 1](../../project-plans/developer-workbooks/help-desk-automation/03-scheduled-checks-sync-roles-and-logs.md#lab-1-fixtures-no-tenant), without the late synchronization, the rule's template and the task list (steps 4, 7 and 9). The tenant and servers are fictional.

<!-- labs:begin lab-1-commands (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-note #lab-1-commands collapse="false" title="Every command in Lab 1"}
Every command in this lab, in order. Each step below says what it does and what to look for.

```powershell
Set-Location C:\FMWLabs\help-desk-automation

$Run = "C:\FMWLabs\results\help-desk-automation-03-the-morning-checks-on-a-schedule\lab1\$(Get-Date -AsUTC -Format 'yyyy-MM-ddTHHmmssZ')"
New-Item -ItemType Directory -Path $Run -Force | Out-Null
$Run

# Step 1: List what the three checks need
Import-Module ./powershell/HelpDeskAutomation/HelpDeskAutomation.psm1 -Force
'sync-check', 'role-review', 'log-forwarding-check' | ForEach-Object { Get-HtRequiredPermission -Task $_ } | Format-List | Out-String -Width 400

# Step 2: Run the synchronization check against yesterday's run, and read the report
Invoke-HtSyncCheck -OutputPath "$Run\sync" -FixturePath tests/fixtures -PreviousPath tests/fixtures/previous-sync -AsOf 2026-11-27T12:00:00Z | Format-List | Out-String -Width 400
Get-Content "$Run\sync\report.md"

# Step 3: Review the custom roles
Invoke-HtRoleReview -OutputPath "$Run\roles" -FixturePath tests/fixtures -AsOf 2026-11-27T12:00:00Z | Format-List | Out-String -Width 400
(Get-Content "$Run\roles\findings.json" -Raw | ConvertFrom-Json) | Format-Table Rule, Severity, Issue -AutoSize | Out-String -Width 400

# Step 4: Check the event-log forwarding
Test-HtLogForwarding -OutputPath "$Run\logs" -FixturePath tests/fixtures -AsOf 2026-11-27T12:00:00Z | Format-List | Out-String -Width 400
(Get-Content "$Run\logs\findings.json" -Raw | ConvertFrom-Json) | Format-Table Rule, Object, Issue -AutoSize | Out-String -Width 400

# Step 5: Run the synchronization job as its scheduled task would
$s = Get-Content tests/fixtures/settings.fixture.json -Raw | ConvertFrom-Json
$s.runsPath = "$Run\runs"
$s | ConvertTo-Json | Set-Content "$Run\settings.json"
& { ./deploy/Invoke-HtScheduledRun.ps1 -Job sync -SettingsPath "$Run\settings.json" -FixturePath tests/fixtures -AsOf 2026-11-27T12:00:00Z | Out-Null; "Exit code: $LASTEXITCODE" }
Get-ChildItem "$Run\runs\sync" -Name

# Step 6: Run the chapter's tests
Invoke-Pester -Path tests -FullNameFilter 'Morning synchronization check*', 'Custom role review*', 'Event-log forwarding check*', 'The platform host jobs*' -Output None -PassThru | Select-Object PassedCount, FailedCount

# After the steps
Get-ChildItem C:\FMWLabs\results\help-desk-automation-03-the-morning-checks-on-a-schedule\lab1 -Name
```

:::

<!-- labs:end -->

<!-- lab-setup:begin lab-1 (generated by scripts/generate_labs.py from data/lab-setup.yml; not part of the reviewed page) -->

Every step runs in PowerShell 7, so you can follow it top to bottom in one window. Open **PowerShell 7** from the Start menu, then go to the kit's folder, where you unzipped it under [Get the code](index.md#get-the-code):

```powershell
Set-Location C:\FMWLabs\help-desk-automation
```

Then make this run's results folder. Its name is the date and time you start, in UTC, so each run keeps its own results and running the lab again never overwrites them:

```powershell
$Run = "C:\FMWLabs\results\help-desk-automation-03-the-morning-checks-on-a-schedule\lab1\$(Get-Date -AsUTC -Format 'yyyy-MM-ddTHHmmssZ')"
New-Item -ItemType Directory -Path $Run -Force | Out-Null
$Run
```

Expected output, where `<run>` is your start time, such as `2026-11-25T143005Z`:

```text
C:\FMWLabs\results\help-desk-automation-03-the-morning-checks-on-a-schedule\lab1\<run>
```

<!-- lab-setup:end -->

1. **List what the three checks need:**

    ```powershell
    Import-Module ./powershell/HelpDeskAutomation/HelpDeskAutomation.psm1 -Force
    'sync-check', 'role-review', 'log-forwarding-check' | ForEach-Object { Get-HtRequiredPermission -Task $_ } | Format-List | Out-String -Width 400
    ```

    Expected output:

    ```text
    Task             : sync-check
    Mode             : read
    GraphPermissions : {Organization.Read.All, User.Read.All, ServiceHealth.Read.All}
    AzureRoles       : {}

    Task             : role-review
    Mode             : read
    GraphPermissions : {RoleManagement.Read.Directory, DeviceManagementRBAC.Read.All}
    AzureRoles       : {}

    Task             : log-forwarding-check
    Mode             : read
    GraphPermissions : {}
    AzureRoles       : {Reader, Log Analytics Reader}
    ```

2. **Run the synchronization check against yesterday's run, and read the report:**

    ```powershell
    Invoke-HtSyncCheck -OutputPath "$Run\sync" -FixturePath tests/fixtures -PreviousPath tests/fixtures/previous-sync -AsOf 2026-11-27T12:00:00Z | Format-List | Out-String -Width 400
    Get-Content "$Run\sync\report.md"
    ```

    Expected output:

    ```text
    LastSyncAgeMinutes : 18
    ProvisioningErrors : 2
    ServicesDown       : 1
    Findings           : 3
    Changed            : 3
    OutputPath         : C:\FMWLabs\results\help-desk-automation-03-the-morning-checks-on-a-schedule\lab1\<run>\sync

    # Morning synchronization report, 2026-11-27

    - Last synchronization: 2026-11-27T11:42:00Z (18 minutes ago)
    - Provisioning errors: 2
    - Services not operational: Exchange Online (serviceDegradation)

    ## Changed since the last run

    - Provisioning errors: 1 -> 2
    - New error objects: a1000000-0000-4000-8000-000000000105
    - Exchange Online: serviceOperational -> serviceDegradation

    ## Findings (each becomes a ticket)

    - HT-SY-02 a1000000-0000-4000-8000-000000000105: A provisioning error (PropertyConflict) on this user
    - HT-SY-02 a1000000-0000-4000-8000-000000000106: A provisioning error (PropertyConflict) on this user
    - HT-SY-03 Exchange Online: Service status serviceDegradation
    ```

    Eighteen minutes since the last cycle is on time: two missed 30-minute cycles, 90 minutes, would be late.

3. **Review the custom roles:**

    ```powershell
    Invoke-HtRoleReview -OutputPath "$Run\roles" -FixturePath tests/fixtures -AsOf 2026-11-27T12:00:00Z | Format-List | Out-String -Width 400
    (Get-Content "$Run\roles\findings.json" -Raw | ConvertFrom-Json) | Format-Table Rule, Severity, Issue -AutoSize | Out-String -Width 400
    ```

    Expected output:

    ```text
    CustomRoles : 3
    Findings    : 3
    Warnings    : 1
    OutputPath  : C:\FMWLabs\results\help-desk-automation-03-the-morning-checks-on-a-schedule\lab1\<run>\roles

    Rule     Severity Issue
    ----     -------- -----
    HT-RR-03 Finding  Last reviewed 2026-07-15, more than 90 days ago
    HT-RR-04 Warn     Holds 'Help Desk Password Reset Tier 2 (fictional)' directly, not through GRP-HelpDesk-Tier2
    HT-RR-01 Finding  Custom directory role 'Temporary Contractor Admin (fictional)' isn't in the register
    HT-RR-02 Finding  Permissions differ from the register: added Microsoft.Intune_RemoteTasks_Wipe; missing
    ```

4. **Check the event-log forwarding:**

    ```powershell
    Test-HtLogForwarding -OutputPath "$Run\logs" -FixturePath tests/fixtures -AsOf 2026-11-27T12:00:00Z | Format-List | Out-String -Width 400
    (Get-Content "$Run\logs\findings.json" -Raw | ConvertFrom-Json) | Format-Table Rule, Object, Issue -AutoSize | Out-String -Width 400
    ```

    Expected output:

    ```text
    Servers    : 2
    Findings   : 2
    OutputPath : C:\FMWLabs\results\help-desk-automation-03-the-morning-checks-on-a-schedule\lab1\<run>\logs

    Rule     Object Issue
    ----     ------ -----
    HT-LF-02 SYNC02 Not associated with the data collection rule dcr-windows-events-identity-servers
    HT-LF-03 SYNC02 No event in the workspace for 16 hours (limit 6)
    ```

5. **Run the synchronization job as its scheduled task would.** The fixture settings write to `out/runs` in the kit's folder; this step points them at `$Run` instead:

    ```powershell
    $s = Get-Content tests/fixtures/settings.fixture.json -Raw | ConvertFrom-Json
    $s.runsPath = "$Run\runs"
    $s | ConvertTo-Json | Set-Content "$Run\settings.json"
    & { ./deploy/Invoke-HtScheduledRun.ps1 -Job sync -SettingsPath "$Run\settings.json" -FixturePath tests/fixtures -AsOf 2026-11-27T12:00:00Z | Out-Null; "Exit code: $LASTEXITCODE" }
    Get-ChildItem "$Run\runs\sync" -Name
    ```

    Expected output:

    ```text
    Exit code: 2

    <run>
    ```

    Exit code 2: the run has findings. The folder is named for the run's time, in UTC.

6. **Run the chapter's tests:**

    ```powershell
    Invoke-Pester -Path tests -FullNameFilter 'Morning synchronization check*', 'Custom role review*', 'Event-log forwarding check*', 'The platform host jobs*' -Output None -PassThru | Select-Object PassedCount, FailedCount
    ```

    Expected output:

    ```text
    PassedCount FailedCount
    ----------- -----------
             22           0
    ```

<!-- lab-setup:begin lab-1-close (generated by scripts/generate_labs.py from data/lab-setup.yml; not part of the reviewed page) -->

Nothing to clean up: this run's results stay in `$Run`. List every run you've made of this lab:

```powershell
Get-ChildItem C:\FMWLabs\results\help-desk-automation-03-the-morning-checks-on-a-schedule\lab1 -Name
```

Expected output: one line per run, oldest first, the last one this run:

```text
<run>
```

<!-- lab-setup:end -->

## Exercise: Lab 2, a test tenant and subscription (5 minutes to read)

*Not run by the authors.* Follow the workbook's [Chapter 03, Lab 2](../../project-plans/developer-workbooks/help-desk-automation/03-scheduled-checks-sync-roles-and-logs.md#lab-2-a-test-tenant-and-subscription). It has the exact commands.

<!-- labs:begin module-lab-2-commands (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-note #module-lab-2-commands collapse="false" title="The Lab 2 commands, against your test environment"}
Every command in [Chapter 03, Lab 2](../../project-plans/developer-workbooks/help-desk-automation/03-scheduled-checks-sync-roles-and-logs.md#lab-2-a-test-tenant-and-subscription), in order, against your test environment, never production.

Replace each `<placeholder>` with your test environment's value.

The chapter's steps say what each command does and what to look for.

```powershell
# Step 1: Make your copies of the two settings files
New-Item -ItemType Directory -Force out/config-test | Out-Null
Copy-Item config/role-register.json out/config-test/role-register.json
$l = Get-Content config/log-forwarding.json -Raw | ConvertFrom-Json
$l.workspaceId = '<workspace-id>'; $l.servers = @('<arc-server>')
$l | ConvertTo-Json | Set-Content out/config-test/log-forwarding.json

# Step 2: Sign in to Graph with the two checks' permissions, and run them
Import-Module ./powershell/HelpDeskAutomation/HelpDeskAutomation.psm1 -Force
Connect-MgGraph -Environment Global -TenantId <tenant-id> -Scopes ((Get-HtRequiredPermission -Task sync-check).GraphPermissions + (Get-HtRequiredPermission -Task role-review).GraphPermissions) -NoWelcome
Invoke-HtSyncCheck -OutputPath out/sync-test | Format-List
Get-Content out/sync-test/report.md
Invoke-HtRoleReview -OutputPath out/roles-test -RegisterPath out/config-test/role-register.json | Format-List
Get-Content out/roles-test/roles.json

# Step 3: Sign in to Azure and run the log check
Connect-AzAccount -Environment AzureCloud -Tenant <tenant-id> -Subscription <subscription-id>
Test-HtLogForwarding -OutputPath out/logs-test -SettingsPath out/config-test/log-forwarding.json | Format-List
Get-Content out/logs-test/servers.json

# Step 4: Back out
Disconnect-MgGraph
Disconnect-AzAccount | Out-Null
Remove-Item -Recurse -Force out/config-test, out/sync-test, out/roles-test, out/logs-test
```
:::

<!-- labs:end -->

- **You need:** a Microsoft Entra test tenant synchronizing a test forest, an Intune license, and an Azure test subscription with an Arc-enabled test server.
- **What you do:** run the three checks with read permissions only; the fictional role register won't match, so every custom role is HT-RR-01, and `roles.json` is what the agency's register is written from.
- **Back-out:** sign out of Graph and Azure and delete the copies and run folders; the lab changes nothing.

## Knowledge check (5 minutes)

1. Why is 90 minutes the synchronization check's limit?
    a. Learn sets it
    b. Two missed cycles of Entra Connect's 30-minute default
    c. The scheduler runs every 90 minutes
    d. It is the Microsoft 365 service health interval
2. What replaces the bold text in the old morning report?
    a. A screenshot
    b. A computed comparison with the previous run's `status.json`
    c. An email to the identity engineer
    d. Nothing
3. An Intune custom role gained a device wipe permission. Which finding?
    a. HT-RR-01
    b. HT-RR-02, permissions differ from the register
    c. HT-RR-03
    d. HT-RR-04
4. A server is associated with the rule but sent no event for 16 hours. Which finding?
    a. HT-LF-01
    b. HT-LF-02
    c. HT-LF-03, silent for longer than the limit
    d. None
5. Why does a job exit 2 on findings?
    a. To stop the scheduler
    b. So Task Scheduler's history shows it, and a finding becomes a ticket
    c. To retry
    d. Because it failed

::: {.callout-tip collapse="true"}
## Check your answers
1. **b.** Taught in [What it leaves to you](../../project-plans/developer-workbooks/help-desk-automation/03-scheduled-checks-sync-roles-and-logs.md#what-it-leaves-to-you).
2. **b.** Taught in [The three checks](../../project-plans/developer-workbooks/help-desk-automation/03-scheduled-checks-sync-roles-and-logs.md#the-three-checks).
3. **b.** Taught in [What it leaves to you](../../project-plans/developer-workbooks/help-desk-automation/03-scheduled-checks-sync-roles-and-logs.md#what-it-leaves-to-you).
4. **c.** Taught in [What it leaves to you](../../project-plans/developer-workbooks/help-desk-automation/03-scheduled-checks-sync-roles-and-logs.md#what-it-leaves-to-you).
5. **b.** Taught in [The job runner](../../project-plans/developer-workbooks/help-desk-automation/03-scheduled-checks-sync-roles-and-logs.md#the-job-runner).
:::

## Summary (2 minutes)

You ran the three read-only checks on the fixtures, read what changed since yesterday, the role findings and the forwarding findings, and ran one job as its scheduled task would.

**The evidence an ISSO keeps** from this module: each job's dated run folders with their manifests, and the data collection rule's deployment. Before shipping, work through the chapter's [Checklist](../../project-plans/developer-workbooks/help-desk-automation/03-scheduled-checks-sync-roles-and-logs.md#checklist).

**Next:** [Module 4: From catalog item to approval](04-from-catalog-item-to-approval.md).
