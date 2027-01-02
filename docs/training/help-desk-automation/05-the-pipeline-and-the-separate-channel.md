---
title: "Module 5: The pipeline and the separate channel"
description: "Book 15, Chapter 12's request-driven tasks and workbook Chapter 05: the pipeline that works the ServiceNow items SailPoint has approved, re-reads each approval instead of trusting the ticket, refuses what it must (HT-RQ-01 to HT-RQ-05), runs the kit's own script for each task, and hands a one-time secret only to a restricted field for the verifying agent, cleared after two hours. About 50 minutes, with a lab on fixtures and a test tenant, instance and sandbox lab."
doc-type: training-module
research-status: draft
research-type: training module
research-book: "Book 15"
series-order: 5
review-status: approved
reviewed-sha256: feb738d89bff6cfed1c97f063e3bf93db85c22396f3583db0cb87a894b1f5a45
last-reviewed: 2027-01-01
---
# Module 5: The pipeline and the separate channel {.unnumbered}

*Part of the [Help Desk Automation learning path](index.md). Book 15, Chapter 12, tasks 1, 2, 4 and 5. Workbook [Chapter 05](../../project-plans/developer-workbooks/help-desk-automation/05-the-request-pipeline-and-the-one-time-secret.md). About 50 minutes.*

![The module in one picture.](../../images/diagrams/training/art/tr-hd-05-opening.png){#fig-tr-hd-05-opening fig-alt="The New Password Goes by Another Road: Module 5. Not in the email. Not in the ticket notes. Step 1, Every five minutes: A machine looks for work. Step 2, It asks SailPoint again: Is it still a yes? Step 3, It makes a new password: Then you change it. Step 4, The desk reads it to you: On the phone, for example. After two hours it is erased: From the one box that held it. The person is an administrator? The machine will not touch it. A person must do that one."}

## Introduction (3 minutes)

Every five minutes, a scheduled task on the platform host, under its own gMSA, works the queue Module 4 fills. It believes SailPoint, not the ticket: it re-reads each approval by its access request id, the re-read rule the [Ticket-to-Machine learning path's Module 6](../ticket-to-machine/06-actuation-and-the-re-read.md) teaches, applied to the approval. It acts only through the kit's scripts, and when a task produces a secret (a temporary password or a Temporary Access Pass) it hands it to one place: a restricted field the verifying agent reads to the person on a channel the request didn't come in on.

**The federal requirement.**

| Requirement | KSI | Evidence |
|---|---|---|
| AC-2; AC-6; CM-3: a typed change only after approval, through Module 1's checks | KSI-CMT-LMC; KSI-IAM-JIT | `evidence.json` and the plan |
| IA-5; AC-2: a password reset that forces a change at next sign-in | KSI-IAM-JIT | `evidence.json` |
| IA-5; IA-2; IA-12; SI-4: an authenticator reset with a single-use, 60-minute pass | KSI-IAM-SUS | `evidence.json` |
| AC-2; AC-6; IA-5: a cloud account from an approved profile | — | `evidence.json` |

KSI-IAM-JIT appears only beside a control it cites: [Book 13, Appendix A](../../books/b13-governance/appendix-a-requirements-mapping.md) lists IA-4, IA-4(4) and IA-7 among that indicator's related controls, not IA-2, IA-5, IA-12 or SI-4, so a row whose evidence supports those controls doesn't name it.

The pipeline's records support these controls; the assessor decides them *(design guidance for the KSI mapping)*. KSI-IAM-AAM appears only beside AC-2(3): [Book 13, Appendix A](../../books/b13-governance/appendix-a-requirements-mapping.md) lists AC-2(2), AC-2(3) and AC-2(13) among that indicator's related controls, not AC-2 itself, so the account-creation row, which disables no account, shows no KSI (—).

## Learning objectives (1 minute)

After this module, you'll be able to:

- say why the pipeline ran, left waiting or refused each item, by rule;
- name the one place a one-time secret goes, and three it never goes;
- show that the pipeline won't run as the assessment gMSA;
- say how the pipeline proves its SailPoint token when it signs in, and why its secrets are files only its gMSA can decrypt ([recommendation WD-184](../../about/decision-register.md#wd-184)).

## Prerequisites (1 minute)

- [Module 4](04-from-catalog-item-to-approval.md) and [Module 1](01-parameters-travel-commands-dont.md).

## Unit 1: The queue and its refusals (10 minutes)

Read the chapter's [What Microsoft Learn gives you](../../project-plans/developer-workbooks/help-desk-automation/05-the-request-pipeline-and-the-one-time-secret.md#what-microsoft-learn-gives-you), [What SailPoint gives you](../../project-plans/developer-workbooks/help-desk-automation/05-the-request-pipeline-and-the-one-time-secret.md#what-sailpoint-gives-you) and [The queue](../../project-plans/developer-workbooks/help-desk-automation/05-the-request-pipeline-and-the-one-time-secret.md#the-queue).

## Unit 2: The secret and the task (8 minutes)

Read [Signing in](../../project-plans/developer-workbooks/help-desk-automation/05-the-request-pipeline-and-the-one-time-secret.md#signing-in), [The one-time secret](../../project-plans/developer-workbooks/help-desk-automation/05-the-request-pipeline-and-the-one-time-secret.md#the-one-time-secret), [The scheduled task](../../project-plans/developer-workbooks/help-desk-automation/05-the-request-pipeline-and-the-one-time-secret.md#the-scheduled-task), the chapter's *Not yet specified* list under [Verified facts](../../project-plans/developer-workbooks/help-desk-automation/05-the-request-pipeline-and-the-one-time-secret.md#verified-facts), and its [Dangers](../../project-plans/developer-workbooks/help-desk-automation/05-the-request-pipeline-and-the-one-time-secret.md#dangers).

## Exercise: Lab 1, fixtures, no tenant (20 minutes)

This is the workbook's [Chapter 05, Lab 1](../../project-plans/developer-workbooks/help-desk-automation/05-the-request-pipeline-and-the-one-time-secret.md#lab-1-fixtures-no-tenant), without its permission list, the clearing job, the secret-in-settings refusal and the secret script's dry run (steps 1, 7, 10 and 11). The queue is fictional, and fixture mode writes nothing to any system.

<!-- labs:begin lab-1-commands (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-note #lab-1-commands collapse="false" title="Every command in Lab 1"}
Every command in this lab, in order. Each step below says what it does and what to look for.

```powershell
Set-Location C:\FMWLabs\help-desk-automation

$Run = "C:\FMWLabs\results\help-desk-automation-05-the-pipeline-and-the-separate-channel\lab1\$(Get-Date -AsUTC -Format 'yyyy-MM-ddTHHmmssZ')"
New-Item -ItemType Directory -Path $Run -Force | Out-Null
$Run

# Step 1: Work the queue as a dry run
Import-Module ./powershell/HelpDeskAutomation/HelpDeskAutomation.psm1 -Force
Invoke-HtRequestQueue -OutputPath "$Run\queue" -FixturePath tests/fixtures -AsOf 2026-11-27T12:00:00Z | Format-Table Number, Task, State, Reason -AutoSize | Out-String -Width 400

# Step 2: Work it for real, against the fixtures
Invoke-HtRequestQueue -OutputPath "$Run\queue-apply" -FixturePath tests/fixtures -Apply -AsOf 2026-11-27T12:00:00Z | Format-Table Number, Task, State, SecretIssued -AutoSize | Out-String -Width 400

# Step 3: Look for the fixture's pass, FIXTURE-TAP, in every file the run wrote
'Files holding the pass: ' + @(Get-ChildItem "$Run\queue-apply" -Recurse -File | Select-String -Pattern 'FIXTURE-TAP' -List).Count

# Step 4: Read the authenticator reset's result
(Get-Content "$Run\queue-apply\RITM0010004\evidence.json" -Raw | ConvertFrom-Json).result | ConvertTo-Json

# Step 5: Print the pipeline's scheduled task, then try to give it the assessment gMSA
./deploy/Register-HtRequestPipeline.ps1 -SettingsPath tests/fixtures/requests-settings.fixture.json | Format-List Task, When, RunAs, Registered | Out-String -Width 400
$s = Get-Content tests/fixtures/requests-settings.fixture.json -Raw | ConvertFrom-Json
$s.runAs = 'CONTOSO\gmsa-fmpassess$'
$s | ConvertTo-Json | Set-Content "$Run\assess-settings.json"
try { ./deploy/Register-HtRequestPipeline.ps1 -SettingsPath "$Run\assess-settings.json" } catch { $_.Exception.Message }

# Step 6: Run the chapter's tests
Invoke-Pester -Path tests -FullNameFilter 'The approved-request pipeline*', 'The request pipeline on the platform host*', 'The pipeline''s sign-in and secrets*' -Output None -PassThru | Select-Object PassedCount, FailedCount

# After the steps
Get-ChildItem C:\FMWLabs\results\help-desk-automation-05-the-pipeline-and-the-separate-channel\lab1 -Name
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
$Run = "C:\FMWLabs\results\help-desk-automation-05-the-pipeline-and-the-separate-channel\lab1\$(Get-Date -AsUTC -Format 'yyyy-MM-ddTHHmmssZ')"
New-Item -ItemType Directory -Path $Run -Force | Out-Null
$Run
```

Expected output, where `<run>` is your start time, such as `2026-11-25T143005Z`:

```text
C:\FMWLabs\results\help-desk-automation-05-the-pipeline-and-the-separate-channel\lab1\<run>
```

<!-- lab-setup:end -->

1. **Work the queue as a dry run:**

    ```powershell
    Import-Module ./powershell/HelpDeskAutomation/HelpDeskAutomation.psm1 -Force
    Invoke-HtRequestQueue -OutputPath "$Run\queue" -FixturePath tests/fixtures -AsOf 2026-11-27T12:00:00Z | Format-Table Number, Task, State, Reason -AutoSize | Out-String -Width 400
    ```

    Expected output:

    ```text
    Number      Task                State   Reason
    ------      ----                -----   ------
    RITM0010001 typed-change        dry-run
    RITM0010002 password-reset      dry-run
    RITM0010003 authenticator-reset manual  HT-RQ-04: the user holds a directory role; a Privileged Authentication Administrator acts by hand
    RITM0010004 authenticator-reset dry-run
    RITM0010005 password-reset      failed  HT-RQ-01: no identity verification recorded (who verified, and how)
    RITM0010006 account-create      dry-run
    RITM0010007 typed-change        failed  HT-RQ-02: SailPoint shows the request REJECTED
    RITM0010008 typed-change        failed  HT-RQ-03: the requester approved their own request
    RITM0010009                     manual  HT-RQ-05: 'Run this PowerShell for me' isn't one of the pipeline's catalog items
    RITM0010011 typed-change        waiting An approval is still pending in SailPoint
    ```

    Four would run, one waits for a pending approval, and five are refused, one for each of HT-RQ-01 to HT-RQ-05.

2. **Work it for real, against the fixtures:**

    ```powershell
    Invoke-HtRequestQueue -OutputPath "$Run\queue-apply" -FixturePath tests/fixtures -Apply -AsOf 2026-11-27T12:00:00Z | Format-Table Number, Task, State, SecretIssued -AutoSize | Out-String -Width 400
    ```

    Expected output:

    ```text
    Number      Task                State   SecretIssued
    ------      ----                -----   ------------
    RITM0010001 typed-change        done           False
    RITM0010002 password-reset      done            True
    RITM0010003 authenticator-reset manual         False
    RITM0010004 authenticator-reset done            True
    RITM0010005 password-reset      failed         False
    RITM0010006 account-create      done            True
    RITM0010007 typed-change        failed         False
    RITM0010008 typed-change        failed         False
    RITM0010009                     manual         False
    RITM0010011 typed-change        waiting        False
    ```

3. **Look for the fixture's pass, `FIXTURE-TAP`, in every file the run wrote:**

    ```powershell
    'Files holding the pass: ' + @(Get-ChildItem "$Run\queue-apply" -Recurse -File | Select-String -Pattern 'FIXTURE-TAP' -List).Count
    ```

    Expected output:

    ```text
    Files holding the pass: 0
    ```

4. **Read the authenticator reset's result:**

    ```powershell
    (Get-Content "$Run\queue-apply\RITM0010004\evidence.json" -Raw | ConvertFrom-Json).result | ConvertTo-Json
    ```

    Expected output:

    ```text
    {
      "userId": "a1000000-0000-4000-8000-000000000104",
      "removed": [
        "authenticator:m1",
        "phone:3179e48a-750b-4051-897c-87b9720928f7"
      ],
      "temporaryAccessPass": {
        "lifetimeInMinutes": 60,
        "isUsableOnce": true
      },
      "delivered": "restricted field, read to the person by the verified agent"
    }
    ```

    Two methods removed, a pass for 60 minutes, single use, and no pass in the file.

5. **Print the pipeline's scheduled task, then try to give it the assessment gMSA:**

    ```powershell
    ./deploy/Register-HtRequestPipeline.ps1 -SettingsPath tests/fixtures/requests-settings.fixture.json | Format-List Task, When, RunAs, Registered | Out-String -Width 400
    $s = Get-Content tests/fixtures/requests-settings.fixture.json -Raw | ConvertFrom-Json
    $s.runAs = 'CONTOSO\gmsa-fmpassess$'
    $s | ConvertTo-Json | Set-Content "$Run\assess-settings.json"
    try { ./deploy/Register-HtRequestPipeline.ps1 -SettingsPath "$Run\assess-settings.json" } catch { $_.Exception.Message }
    ```

    Expected output:

    ```text
    Task       : FMW Help Desk - Request pipeline
    When       : every 5 minutes
    RunAs      : CONTOSO\gmsa-fmphelpdsk$
    Registered : False

    The request pipeline writes; it never runs as the assessment gMSA (WD-181, WD-182).
    ```

6. **Run the chapter's tests:**

    ```powershell
    Invoke-Pester -Path tests -FullNameFilter 'The approved-request pipeline*', 'The request pipeline on the platform host*', 'The pipeline''s sign-in and secrets*' -Output None -PassThru | Select-Object PassedCount, FailedCount
    ```

    Expected output:

    ```text
    PassedCount FailedCount
    ----------- -----------
             31           0
    ```

<!-- lab-setup:begin lab-1-close (generated by scripts/generate_labs.py from data/lab-setup.yml; not part of the reviewed page) -->

Nothing to clean up: this run's results stay in `$Run`. List every run you've made of this lab:

```powershell
Get-ChildItem C:\FMWLabs\results\help-desk-automation-05-the-pipeline-and-the-separate-channel\lab1 -Name
```

Expected output: one line per run, oldest first, the last one this run:

```text
<run>
```

<!-- lab-setup:end -->

## Exercise: Lab 2, a test tenant, instance and sandbox (5 minutes to read)

*Not run by the authors.* Follow the workbook's [Chapter 05, Lab 2](../../project-plans/developer-workbooks/help-desk-automation/05-the-request-pipeline-and-the-one-time-secret.md#lab-2-a-test-tenant-instance-and-sandbox). It has the exact commands.

<!-- labs:begin module-lab-2-commands (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-note #module-lab-2-commands collapse="false" title="The Lab 2 commands, against your test environment"}
Every command in [Chapter 05, Lab 2](../../project-plans/developer-workbooks/help-desk-automation/05-the-request-pipeline-and-the-one-time-secret.md#lab-2-a-test-tenant-instance-and-sandbox), in order, against your test environment, never production.

Replace each `<placeholder>` with your test environment's value.

The chapter's steps say what each command does and what to look for.

```powershell
# Step 1: Write the lab's settings, and protect the two secrets for yourself
New-Item -ItemType Directory -Force out | Out-Null
icacls out /inheritance:r /grant:r "$([Security.Principal.WindowsIdentity]::GetCurrent().Name):(OI)(CI)F" | Out-Null
Import-Module ./powershell/HelpDeskAutomation/HelpDeskAutomation.psm1 -Force
$s = Get-Content deploy/requests-settings.template.json -Raw | ConvertFrom-Json -AsHashtable
$s.Remove('_comment'); $s.tenantId = '<tenant-id>'; $s.serviceNowUrl = 'https://<instance>.service-now.com'; $s.serviceNowClientId = '<sn-client-id>'
$s.iscApiUrl = 'https://<tenant>.api.identitynow.com'; $s.iscCredential = '<isc-credential>'; $s.iscClientId = '<isc-client-id>'; $s.runsPath = 'out/request-runs-test'
$s.serviceNowSecretFile = 'out/servicenow.secret'; $s.iscSecretFile = 'out/sailpoint.secret'; $s.credentialAdmins = ''
$s | ConvertTo-Json | Set-Content out/requests-settings.test.json
Protect-HtSecretFile -Path out/servicenow.secret -Secret (Read-Host -AsSecureString 'ServiceNow client secret')
Protect-HtSecretFile -Path out/sailpoint.secret -Secret (Read-Host -AsSecureString 'SailPoint client or token secret')

# Step 2: Sign in to the three systems, and prove the SailPoint token
Connect-MgGraph -Environment Global -TenantId <tenant-id> -Scopes ((Get-HtRequiredPermission -Task request-queue).GraphPermissions + (Get-HtRequiredPermission -Task typed-change-apply).GraphPermissions | Sort-Object -Unique) -NoWelcome
Connect-HtRequestSystems -Settings (Get-Content out/requests-settings.test.json -Raw | ConvertFrom-Json -AsHashtable)

# Step 3: Work the queue as a dry run
Invoke-HtRequestQueue -OutputPath out/queue-test | Format-Table Number, Task, State, Reason -AutoSize | Out-String -Width 250
Get-Content out/queue-test/plans/<ritm-number>/plan.json

# Step 4: Work it for real, and read the ticket back
Invoke-HtRequestQueue -OutputPath out/queue-test-apply -Apply | Format-Table Number, Task, State, Reason -AutoSize | Out-String -Width 250
$cred = [pscredential]::new('<admin-user>', (ConvertTo-SecureString '<admin-password>' -AsPlainText -Force))
(Invoke-RestMethod -Uri "https://<instance>.service-now.com/api/now/table/sc_req_item/<ritm-sys-id>?sysparm_fields=number,u_automation_state" -Credential $cred -Authentication Basic -Headers @{ Accept = 'application/json' }).result
(Invoke-RestMethod -Uri "https://<instance>.service-now.com/api/now/table/sys_attachment?sysparm_query=table_sys_id=<ritm-sys-id>&sysparm_fields=file_name" -Credential $cred -Authentication Basic -Headers @{ Accept = 'application/json' }).result

# Step 5: Back it out
$b = New-HtTypedChangePlan -RequestId REQ-2026-0603 -User <test-user-upn> -ChangeId set-department -Value '<old-value>' -OutputPath out/backout
Invoke-HtTypedChange -PlanPath $b.PlanPath -ApprovedPlanSha256 $b.PlanSha256 -OutputPath out/backout -Apply | Format-List
Invoke-RestMethod -Method PATCH -Uri "https://<instance>.service-now.com/api/now/table/sc_req_item/<ritm-sys-id>" -Credential $cred -Authentication Basic -ContentType 'application/json' -Body '{"u_automation_state": "manual"}' | Out-Null
Disconnect-MgGraph
Remove-Item -Recurse -Force out
```
:::

<!-- labs:end -->

- **You need:** a Microsoft Entra test tenant, the ServiceNow developer instance and SailPoint sandbox from Module 4's Lab 2, and one approved **Typed user change** item for a cloud-only test user, the only item marked ready.
- **What you do:** sign in to the three systems, work the queue as a dry run, then for real, and read the ticket's state and attachment back.
- **Back-out:** step 5 puts the user's value back with Module 1's functions, marks the item `manual`, signs out and deletes `out`, with the two DPAPI-protected secret files step 1 wrote.

## Knowledge check (5 minutes)

1. The ticket says "approved", but SailPoint shows the request `REJECTED`. What does the pipeline do?
    a. Runs it: the ticket says approved
    b. Refuses it (HT-RQ-02): it re-reads SailPoint, not the ticket
    c. Waits
    d. Asks the agent
2. A user who holds a directory role asks for an authenticator reset. What happens?
    a. The pipeline resets it with the worker app
    b. HT-RQ-04: it goes to a Privileged Authentication Administrator, by hand
    c. It waits for a second approval
    d. It is refused as invalid
3. Where does a one-time secret go?
    a. A work note
    b. The evidence file, encrypted
    c. Only the restricted field the verifying agent reads, cleared after two hours
    d. An email to the requester
4. Why does the pipeline never run as `gmsa-fmpassess$`?
    a. That gMSA has no password
    b. The pipeline writes; keeping it apart means a compromise of a read-only job can't change users
    c. Task Scheduler forbids it
    d. The assessment gMSA is for SQL Server only
5. The pipeline signs in to SailPoint with its API client, and the status read returns 403. What happens?
    a. Every item fails with HT-RQ-02, as if nothing were approved
    b. The run stops with HT-RQ-06 and names the fix: a dedicated identity's personal access token holding only `idn:access-request-status:read`
    c. The pipeline retries with an administrator's password
    d. The pipeline skips the approval check

::: {.callout-tip collapse="true"}
## Check your answers
1. **b.** Taught in [The queue](../../project-plans/developer-workbooks/help-desk-automation/05-the-request-pipeline-and-the-one-time-secret.md#the-queue).
2. **b.** Taught in [What they leave to you](../../project-plans/developer-workbooks/help-desk-automation/05-the-request-pipeline-and-the-one-time-secret.md#what-they-leave-to-you).
3. **c.** Taught in [The one-time secret](../../project-plans/developer-workbooks/help-desk-automation/05-the-request-pipeline-and-the-one-time-secret.md#the-one-time-secret).
4. **b.** Taught in [The scheduled task](../../project-plans/developer-workbooks/help-desk-automation/05-the-request-pipeline-and-the-one-time-secret.md#the-scheduled-task) and the [Dangers](../../project-plans/developer-workbooks/help-desk-automation/05-the-request-pipeline-and-the-one-time-secret.md#dangers).
5. **b.** Taught in [Signing in](../../project-plans/developer-workbooks/help-desk-automation/05-the-request-pipeline-and-the-one-time-secret.md#signing-in) and the chapter's [Verified facts](../../project-plans/developer-workbooks/help-desk-automation/05-the-request-pipeline-and-the-one-time-secret.md#verified-facts).
:::

## Summary (2 minutes)

You worked the fixture queue as a dry run and for real, read each refusal by its rule, proved the pass reached no file, read an authenticator reset's result, and saw the pipeline refuse the assessment gMSA.

**The evidence an ISSO keeps** from this module: every worked item's `evidence.json`, attached to its ticket with a work note holding its SHA-256, and each run's `queue.json`. Before shipping, work through the chapter's [Checklist](../../project-plans/developer-workbooks/help-desk-automation/05-the-request-pipeline-and-the-one-time-secret.md#checklist).

**Next:** [Module 6: Deploying to test and production (optional)](06-deploying-to-test-and-production.md).
