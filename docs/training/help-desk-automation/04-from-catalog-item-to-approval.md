---
title: "Module 4: From catalog item to approval"
description: "Book 15, Chapter 12's request-driven tasks and workbook Chapter 04: four ServiceNow catalog items that carry typed variables and never a command, the fields that record the agent's identity verification and join the ticket to SailPoint, the hand-off through the agency's system access management tool, and one SailPoint access profile per task whose approval scheme decides it. ServiceNow records; SailPoint approves. About 40 minutes, with a lab on the templates and fixtures and a SailPoint sandbox lab."
doc-type: training-module
research-status: draft
research-type: training module
research-book: "Book 15"
series-order: 4
review-status: approved
reviewed-sha256: fcccbcc736b713a3804da72874138b1fb922c4d746f4cc1395a7156aa225cfcf
last-reviewed: 2027-01-01
---
# Module 4: From catalog item to approval {.unnumbered}

*Part of the [Help Desk Automation learning path](index.md). Book 15, Chapter 12, tasks 1, 2, 4 and 5. Workbook [Chapter 04](../../project-plans/developer-workbooks/help-desk-automation/04-requests-in-servicenow-and-sailpoint.md). About 40 minutes.*

![The module in one picture.](../../images/diagrams/training/art/tr-hd-04-opening.png){#fig-tr-hd-04-opening fig-alt="From a Form to a Yes: Module 4. Each system has one job. Step 1, You fill in the form: In ServiceNow. Step 2, The desk checks it is you: For a reset. Step 3, Someone says yes: In SailPoint. Step 4, The job is ready: Now a machine can do it. The ticket says 'approved'? That does not count. Only SailPoint's yes counts."}

## Introduction (3 minutes)

A request that can say anything has to be read by a person. [WD-182](../../about/decision-register.md#wd-182) makes every request-driven task a ServiceNow catalog item with typed variables, handed through the agency's system access management tool to SailPoint, whose approval scheme for that task decides it. ServiceNow records the request and never approves it ([recommendation WD-174](../../about/decision-register.md#wd-174)). The pipeline reads each approval back from SailPoint with one scope, `idn:access-request-status:read`. [WD-184](../../about/decision-register.md#wd-184), a draft amendment to WD-182 awaiting approval, has the test stage prove that the pipeline's API client can make that read. If it can't, the pipeline uses a dedicated identity's personal access token holding only that scope.

In this module you read the kit's templates for both systems and the fixture queue's approvals, so you can say for each task what the requester types, what the agent records and who approves.

**The federal requirement.**

| Requirement | KSI | Evidence |
|---|---|---|
| AC-2; AC-6; CM-3: a request carries only typed variables | KSI-CMT-LMC | The catalog item definitions |
| AC-2; IA-5; IA-12: each task approved in SailPoint by its own scheme | KSI-IAM-JIT | The access profiles |
| IA-5; IA-12: a reset waits for recorded verification | — | The verification fields and the hand-off |

Each KSI appears only beside a control it cites in [Book 13, Appendix A](../../books/b13-governance/appendix-a-requirements-mapping.md): KSI-IAM-JIT lists IA-4, IA-4(4) and IA-7, not IA-5 or IA-12; KSI-IAM-SUS lists AC-2, AC-2(1) and AC-2(3), not IA-5 or IA-12. A row whose evidence supports none of an indicator's controls doesn't name it, and a row left with no indicator shows —.

The configuration supports these controls; the assessor decides them *(design guidance for the KSI mapping)*.

## Learning objectives (1 minute)

After this module, you'll be able to:

- list each catalog item's variables, and say which two need the agent's verification;
- name the field that ties a ServiceNow request to its SailPoint approval, and who writes it;
- read an access profile's approval scheme;
- say why the authenticator reset has two approval steps.

## Prerequisites (1 minute)

- [Module 1](01-parameters-travel-commands-dont.md).
- The [Ticket-to-Machine learning path](../ticket-to-machine/index.md)'s [Module 2](../ticket-to-machine/02-boundary-and-least-privilege.md), for how the kit's clients reach ServiceNow and SailPoint.

## Unit 1: The front door (10 minutes)

Read the chapter's [What they give you](../../project-plans/developer-workbooks/help-desk-automation/04-requests-in-servicenow-and-sailpoint.md#what-they-give-you) and [What they leave to you](../../project-plans/developer-workbooks/help-desk-automation/04-requests-in-servicenow-and-sailpoint.md#what-they-leave-to-you), then [The catalog items and their fields](../../project-plans/developer-workbooks/help-desk-automation/04-requests-in-servicenow-and-sailpoint.md#the-catalog-items-and-their-fields) and [The hand-off](../../project-plans/developer-workbooks/help-desk-automation/04-requests-in-servicenow-and-sailpoint.md#the-hand-off).

## Unit 2: The approval (5 minutes)

Read [The access profiles](../../project-plans/developer-workbooks/help-desk-automation/04-requests-in-servicenow-and-sailpoint.md#the-access-profiles), [The tie to the code](../../project-plans/developer-workbooks/help-desk-automation/04-requests-in-servicenow-and-sailpoint.md#the-tie-to-the-code) and the [Dangers](../../project-plans/developer-workbooks/help-desk-automation/04-requests-in-servicenow-and-sailpoint.md#dangers).

## Exercise: Lab 1, fixtures, no tenant (15 minutes)

This is the workbook's [Chapter 04, Lab 1](../../project-plans/developer-workbooks/help-desk-automation/04-requests-in-servicenow-and-sailpoint.md#lab-1-fixtures-no-tenant), without the hand-off's states (step 4). It reads templates and fixtures only and writes nothing, so it needs no results folder.

<!-- labs:begin lab-1-commands (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-note #lab-1-commands collapse="false" title="Every command in Lab 1"}
Every command in this lab, in order. Each step below says what it does and what to look for.

```powershell
Set-Location C:\FMWLabs\help-desk-automation

# Step 1: Read the four catalog items as the pipeline reads them
Import-Module ./powershell/HelpDeskAutomation/HelpDeskAutomation.psm1 -Force
$cfg = Get-HtConfig request-items
$cfg.items.Keys | Sort-Object | ForEach-Object { [pscustomobject]@{ Item = $_; Task = $cfg.items[$_].task; Variables = $cfg.items[$_].variables -join ', '; Verification = $cfg.items[$_].verification } } | Format-Table -AutoSize | Out-String -Width 400

# Step 2: Check the ServiceNow template against it
$ci = Get-Content servicenow/catalog-items.json -Raw | ConvertFrom-Json
'Items in both: ' + @(Compare-Object ($ci.items.name | Sort-Object) ($cfg.items.Keys | Sort-Object) -IncludeEqual -ExcludeDifferent).Count
'Variables named command: ' + @($ci.items.variables.name | Where-Object { $_ -eq 'command' }).Count

# Step 3: Read the fields added to the requested item
$ci.requestedItemFields | Format-Table name, type -AutoSize | Out-String -Width 400

# Step 4: Read each access profile's approval scheme
$ap = Get-Content sailpoint/access-profiles.json -Raw | ConvertFrom-Json
$ap.accessProfiles | ForEach-Object { [pscustomobject]@{ Profile = $_.name; Approvers = ($_.accessRequestConfig.approvalSchemes | ForEach-Object approverType) -join ' then ' } } | Format-Table -AutoSize | Out-String -Width 400

# Step 5: Read the fixture queue's approvals as SailPoint would report them
$rq = Get-Content tests/fixtures/requests.json -Raw | ConvertFrom-Json -AsHashtable
$rq.isc.Keys | Sort-Object | ForEach-Object { [pscustomobject]@{ Request = $_; State = $rq.isc[$_][0].state; Approvals = (@($rq.isc[$_][0].approvalDetails) | ForEach-Object { $_.status }) -join ', ' } } | Format-Table -AutoSize | Out-String -Width 400

# Step 6: Run the chapter's test
Invoke-Pester -Path tests -FullNameFilter '*templates parse*' -Output None -PassThru | Select-Object PassedCount, FailedCount
```

:::

<!-- labs:end -->

Open **PowerShell 7** and go to the kit's folder:

```powershell
Set-Location C:\FMWLabs\help-desk-automation
```

1. **Read the four catalog items as the pipeline reads them:**

    ```powershell
    Import-Module ./powershell/HelpDeskAutomation/HelpDeskAutomation.psm1 -Force
    $cfg = Get-HtConfig request-items
    $cfg.items.Keys | Sort-Object | ForEach-Object { [pscustomobject]@{ Item = $_; Task = $cfg.items[$_].task; Variables = $cfg.items[$_].variables -join ', '; Verification = $cfg.items[$_].verification } } | Format-Table -AutoSize | Out-String -Width 400
    ```

    Expected output:

    ```text
    Item                                    Task                Variables                                                         Verification
    ----                                    ----                ---------                                                         ------------
    Authenticator reset                     authenticator-reset user_principal_name                                                       True
    Cloud account for a partner or lab user account-create      given_name, surname, user_principal_name, usage_location, profile        False
    Password reset                          password-reset      user_principal_name                                                       True
    Typed user change                       typed-change        user_principal_name, change_id, value                                    False
    ```

2. **Check the ServiceNow template against it:**

    ```powershell
    $ci = Get-Content servicenow/catalog-items.json -Raw | ConvertFrom-Json
    'Items in both: ' + @(Compare-Object ($ci.items.name | Sort-Object) ($cfg.items.Keys | Sort-Object) -IncludeEqual -ExcludeDifferent).Count
    'Variables named command: ' + @($ci.items.variables.name | Where-Object { $_ -eq 'command' }).Count
    ```

    Expected output:

    ```text
    Items in both: 4

    Variables named command: 0
    ```

3. **Read the fields added to the requested item:**

    ```powershell
    $ci.requestedItemFields | Format-Table name, type -AutoSize | Out-String -Width 400
    ```

    Expected output:

    ```text
    name                           type
    ----                           ----
    u_automation_state             choice
    u_isc_access_request_id        string
    u_identity_verified_by         reference
    u_identity_verification_method choice
    u_one_time_secret              password2
    ```

    `u_isc_access_request_id` is the join: only the hand-off writes it, and the pipeline uses it to re-read SailPoint.

4. **Read each access profile's approval scheme:**

    ```powershell
    $ap = Get-Content sailpoint/access-profiles.json -Raw | ConvertFrom-Json
    $ap.accessProfiles | ForEach-Object { [pscustomobject]@{ Profile = $_.name; Approvers = ($_.accessRequestConfig.approvalSchemes | ForEach-Object approverType) -join ' then ' } } | Format-Table -AutoSize | Out-String -Width 400
    ```

    Expected output:

    ```text
    Profile                              Approvers
    -------                              ---------
    Help Desk Task - Typed User Change   MANAGER then GOVERNANCE_GROUP
    Help Desk Task - Password Reset      GOVERNANCE_GROUP
    Help Desk Task - Authenticator Reset MANAGER then GOVERNANCE_GROUP
    Help Desk Task - Cloud Account       MANAGER then GOVERNANCE_GROUP
    ```

5. **Read the fixture queue's approvals as SailPoint would report them:**

    ```powershell
    $rq = Get-Content tests/fixtures/requests.json -Raw | ConvertFrom-Json -AsHashtable
    $rq.isc.Keys | Sort-Object | ForEach-Object { [pscustomobject]@{ Request = $_; State = $rq.isc[$_][0].state; Approvals = (@($rq.isc[$_][0].approvalDetails) | ForEach-Object { $_.status }) -join ', ' } } | Format-Table -AutoSize | Out-String -Width 400
    ```

    Expected output:

    ```text
    Request State     Approvals
    ------- -----     ---------
    AR-1    EXECUTING APPROVED
    AR-11   EXECUTING PENDING
    AR-2    EXECUTING APPROVED
    AR-3    EXECUTING APPROVED
    AR-4    EXECUTING APPROVED
    AR-5    EXECUTING APPROVED
    AR-6    EXECUTING APPROVED
    AR-7    REJECTED  REJECTED
    AR-8    EXECUTING APPROVED
    AR-9    EXECUTING APPROVED
    ```

    Module 5 shows what the pipeline does with the rejected `AR-7` and the pending `AR-11`.

6. **Run the chapter's test:**

    ```powershell
    Invoke-Pester -Path tests -FullNameFilter '*templates parse*' -Output None -PassThru | Select-Object PassedCount, FailedCount
    ```

    Expected output:

    ```text
    PassedCount FailedCount
    ----------- -----------
              1           0
    ```

Nothing to clean up: the lab wrote no files.

## Exercise: Lab 2, a SailPoint sandbox and a ServiceNow developer instance (5 minutes to read)

*Not run by the authors.* Follow the workbook's [Chapter 04, Lab 2](../../project-plans/developer-workbooks/help-desk-automation/04-requests-in-servicenow-and-sailpoint.md#lab-2-a-sailpoint-sandbox-and-a-servicenow-developer-instance). It has the exact commands.

<!-- labs:begin module-lab-2-commands (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-note #module-lab-2-commands collapse="false" title="The Lab 2 commands, against your test environment"}
Every command in [Chapter 04, Lab 2](../../project-plans/developer-workbooks/help-desk-automation/04-requests-in-servicenow-and-sailpoint.md#lab-2-a-sailpoint-sandbox-and-a-servicenow-developer-instance), in order, against your test environment, never production.

Replace each `<placeholder>` with your test environment's value.

The chapter's steps say what each command does and what to look for.

```powershell
# Step 1: Get a SailPoint token
$isc = 'https://<tenant>.api.identitynow.com'
$tok = (Invoke-RestMethod -Method POST -Uri "$isc/oauth/token" -ContentType 'application/x-www-form-urlencoded' -Body @{ grant_type = 'client_credentials'; client_id = '<pat-client-id>'; client_secret = '<pat-client-secret>' }).access_token
$h = @{ Authorization = "Bearer $tok"; Accept = 'application/json' }

# Step 2: Create the four access profiles from your copy, and keep their ids
$made = foreach ($p in (Get-Content '<profiles-file>' -Raw | ConvertFrom-Json).accessProfiles) {
    Invoke-RestMethod -Method POST -Uri "$isc/v3/access-profiles" -Headers $h -ContentType 'application/json' -Body ($p | ConvertTo-Json -Depth 8)
}
$made | Format-Table id, name -AutoSize | Out-String -Width 200

# Step 3: Read them back, and compare each approval scheme with the template
foreach ($m in $made) { $r = Invoke-RestMethod -Uri "$isc/v3/access-profiles/$($m.id)" -Headers $h; '{0}: {1}' -f $r.name, (($r.accessRequestConfig.approvalSchemes | ForEach-Object approverType) -join ' then ') }

# Step 4: Check the developer instance's catalog items and their variables against the template
$sn = 'https://<instance>.service-now.com/api/now/table'
$cred = [pscredential]::new('<admin-user>', (ConvertTo-SecureString '<admin-password>' -AsPlainText -Force))
$names = (Get-HtConfig request-items).items.Keys -join ','
(Invoke-RestMethod -Uri "$sn/item_option_new?sysparm_query=cat_item.nameIN$names&sysparm_fields=name,cat_item.name" -Credential $cred -Authentication Basic -Headers @{ Accept = 'application/json' }).result | Sort-Object 'cat_item.name', name | Format-Table 'cat_item.name', name -AutoSize | Out-String -Width 200

# Step 5: Back out
foreach ($m in $made) { Invoke-RestMethod -Method DELETE -Uri "$isc/v3/access-profiles/$($m.id)" -Headers $h | Out-Null; "deleted $($m.name)" }
foreach ($m in $made) { try { Invoke-RestMethod -Uri "$isc/v3/access-profiles/$($m.id)" -Headers $h | Out-Null; "$($m.name) still exists" } catch { "$($m.name): $($_.Exception.Response.StatusCode)" } }
Remove-Variable tok, h, cred
```
:::

<!-- labs:end -->

- **You need:** a SailPoint sandbox with a personal access token for a user at `ORG_ADMIN`, the source, entitlements and governance groups the profiles name, and a ServiceNow developer instance with the four items built from the template.
- **What you do:** create the four access profiles, read their schemes back, and check the instance's item variables against the template.
- **Back-out:** step 5 deletes the four profiles and checks each is gone.

## Knowledge check (5 minutes)

1. Which item has no variable for a command?
    a. Only the typed user change
    b. All four
    c. Only the resets
    d. None; each has a free-text field
2. Who writes `u_isc_access_request_id`?
    a. The requester
    b. The agent
    c. The hand-off, when the agency's system access management tool returns SailPoint's id
    d. The pipeline
3. A password reset arrives with no verification recorded. Where does the hand-off leave it?
    a. `ready`
    b. `awaiting-approval`, until the agent records who verified the person and how
    c. `failed`
    d. `done`
4. Which system approves a help desk task?
    a. ServiceNow, through a required field
    b. SailPoint, through the task's access profile
    c. The pipeline
    d. The agent
5. Why two approval steps for an authenticator reset?
    a. SailPoint requires two for every profile
    b. After the reset, the next person to register a method controls the account: the highest-risk task on the desk
    c. The password reset has two as well
    d. To slow the desk down

::: {.callout-tip collapse="true"}
## Check your answers
1. **b.** Taught in [The catalog items and their fields](../../project-plans/developer-workbooks/help-desk-automation/04-requests-in-servicenow-and-sailpoint.md#the-catalog-items-and-their-fields).
2. **c.** Taught in [The hand-off](../../project-plans/developer-workbooks/help-desk-automation/04-requests-in-servicenow-and-sailpoint.md#the-hand-off).
3. **b.** Taught in [The hand-off](../../project-plans/developer-workbooks/help-desk-automation/04-requests-in-servicenow-and-sailpoint.md#the-hand-off).
4. **b.** Taught in [What they give you](../../project-plans/developer-workbooks/help-desk-automation/04-requests-in-servicenow-and-sailpoint.md#what-they-give-you).
5. **b.** Taught in Book 15's [authenticator reset](../../books/b15-day2-operations/12-the-day-two-runbook.md#authenticator-mfa-reset) and [The access profiles](../../project-plans/developer-workbooks/help-desk-automation/04-requests-in-servicenow-and-sailpoint.md#the-access-profiles).
:::

## Summary (2 minutes)

You read the four catalog items and their fields, checked the ServiceNow template against the code's configuration, read each task's approval scheme, and read the fixture queue's approvals.

**The evidence an ISSO keeps** from this module: the catalog item definitions and the access profiles, as configured. Before shipping, work through the chapter's [Checklist](../../project-plans/developer-workbooks/help-desk-automation/04-requests-in-servicenow-and-sailpoint.md#checklist).

**Next:** [Module 5: The pipeline and the separate channel](05-the-pipeline-and-the-separate-channel.md).
