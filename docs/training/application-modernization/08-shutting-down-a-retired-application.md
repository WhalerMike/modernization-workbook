---
title: "Module 8: Shutting down a retired application"
description: "Workbook Chapter 08 and Book 18 Appendix B: an application the portfolio retires or replaces, checked against the six shutdown gates by the app-retirement kit. Write the decommission plan after the removal date and before the switch-off, read what blocks each gate and the commands each owning team runs, see a sign-in left on caught, and show from the manifest that the plan you file is the plan the kit wrote. About 45 minutes, with a lab on a fictional application and a test-tenant lab."
doc-type: training-module
research-status: draft
research-type: training module
research-book: "Book 18"
series-order: 8
review-status: approved
reviewed-sha256: 5b858802f659fbef630f1cb323369fd637b72f42ce443ff2cce7d3b4def77c49
last-reviewed: 2027-01-01
---
# Module 8: Shutting down a retired application {.unnumbered}

*Part of the [Application Modernization learning path](index.md), as an appendix module: take it when an application retires, not as the next step after Module 7. Book 18, [Appendix B](../../books/b18-application-modernization/appendix-b-shutting-down-a-retired-application.md). Workbook [Chapter 08](../../project-plans/developer-workbooks/application-modernization/08-shutting-down-a-retired-application.md). About 45 minutes.*

![The module in one picture.](../../images/diagrams/training/art/tr-am-08-opening.png){#fig-tr-am-08-opening fig-alt="An App Is More Than the App: Module 8. It has pieces in eight places. Other teams own most of them. Its sign-in: In Entra. Its names: In DNS. Its certificates: They keep renewing. Its accounts: In Active Directory. Its firewall rules: A door still open. Its alarms: They still watch for it. Its licenses: We still pay. Its line on the list: Of everything we own. Do not delete anything yet: Turn it off first. Wait 30 days. You can still go back. The list of everything the agency owns is the CMDB. Thirty days is the recommended design."}

## Introduction (3 minutes)

An application switched off in one change still has DNS records, certificates, accounts, firewall rules, monitoring sources and licenses in systems it doesn't own. In this module you write the decommission plan for a fictional application at two points in its retirement, read which gate it's blocked at, catch a switch-off that didn't happen, and show that an edited plan no longer matches its manifest.

**The federal requirement.** The output of this module's lab is evidence for these controls; your organization still sets their parameters, policy and procedures, and the assessor decides whether each is satisfied. The workbook chapter's [Federal requirements and evidence](../../project-plans/developer-workbooks/application-modernization/08-shutting-down-a-retired-application.md#federal-requirements-and-evidence) table has a row for each, and the kit's `config/requirements.json` holds the mapping.

| Requirement | KSI | Evidence |
|---|---|---|
| CM-8, System Component Inventory | KSI-PIY-GIV | The footprint's items, each flagged until removed |
| AC-2, Account Management | — | The accounts and registration on the removal list |
| AC-2(3), Disable Accounts | KSI-IAM-AAM | The switch-off: sign-in and the service accounts disabled when no longer needed |
| CA-3, Information Exchange | — | The dependents checked against the quiet date |
| SR-12, Component Disposal | — | The removal commands and each team's record |
| SI-12, Information Management and Retention | — | The records officer's confirmation at R3 |
| CM-3, Configuration Change Control | KSI-CMT-LMC | Each removal command, run in its own change at its gate |

{{< include ../_ksi-explainer.md >}}

## Learning objectives (1 minute)

After this module, you'll be able to:

- write an application's decommission plan at any of its gates, and say which gate blocks it and why;
- hand each owning team its removal commands, and keep every removal in its own change;
- tell a switch-off that happened from one that didn't, from the plan;
- show that the plan you file with the authorization closure is the plan the kit wrote.

## Prerequisites (1 minute)

- Book 18's [Appendix B](../../books/b18-application-modernization/appendix-b-shutting-down-a-retired-application.md): ten minutes. No earlier module is needed.

## Unit 1: The six gates (6 minutes)

Read Book 18's [Appendix B](../../books/b18-application-modernization/appendix-b-shutting-down-a-retired-application.md): the six gates and who signs each, the footprint, and the commands. Then skim Book 14's [Appendix I](../../books/b14-compliance/appendix-i-closing-a-systems-authorization.md), the authorization closure the last gate waits for.

## Unit 2: The gates in code (6 minutes)

Read the workbook chapter's [What they leave to you](../../project-plans/developer-workbooks/application-modernization/08-shutting-down-a-retired-application.md#what-they-leave-to-you), [The code](../../project-plans/developer-workbooks/application-modernization/08-shutting-down-a-retired-application.md#the-code) and its [Dangers](../../project-plans/developer-workbooks/application-modernization/08-shutting-down-a-retired-application.md#dangers).

![The six gates for turning off an application.](../../images/diagrams/b18-application-modernization/art/apB-turning-off-an-app.png){#fig-apB-turning-off-an-app fig-alt="Turning Off an App for Good: Six gates. You can go back until the fifth. Step 1, Decide: The owner agrees. Step 2, Is it quiet? Nobody uses it. Step 3, Save the records: The records officer signs. Step 4, Switch it off: Wait 30 days. Step 5, Remove it: Every piece of it. Step 6, Close it: End its approval. What apps leave behind: DNS names, certificates, accounts, firewall rules, licenses. The 30 days is this workbook's recommendation."}

## Exercise: Lab 1, fixtures, no tenant (20 minutes)

This is the workbook's [Chapter 08, Lab 1](../../project-plans/developer-workbooks/application-modernization/08-shutting-down-a-retired-application.md#lab-1-fixtures-no-tenant), split into steps. You need PowerShell 7.1 or later and Pester 5. The application is fictional: nothing signs in, and nothing is sent.

<!-- labs:begin lab-1-commands (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-note #lab-1-commands collapse="false" title="Every command in Lab 1"}
Every command in this lab, in order. Each step below says what it does and what to look for.

```powershell
Expand-Archive -Path $HOME\Downloads\app-retirement.zip -DestinationPath C:\FMWLabs\app-retirement -Force
Get-ChildItem C:\FMWLabs\app-retirement -Recurse -File | Unblock-File

Set-Location C:\FMWLabs\app-retirement

$Run = "C:\FMWLabs\results\application-modernization-08-shutting-down-a-retired-application\lab1\$(Get-Date -AsUTC -Format 'yyyy-MM-ddTHHmmssZ')"
New-Item -ItemType Directory -Path $Run -Force | Out-Null
$Run

# Step 1: Write the plan after the removal date
./Invoke-ArtPlan.ps1 -FootprintPath tests/fixtures/footprint.json -OutputPath "$Run\retire" -AsOf 2026-12-10

# Step 2: Read the findings
Get-Content "$Run\retire\findings.json" | ConvertFrom-Json | Format-Table Rule, Severity, Gate, Object

# Step 3: Read the plan
Get-Content "$Run\retire\plan.md"

# Step 4: The same application before its switch-off date
./Invoke-ArtPlan.ps1 -FootprintPath tests/fixtures/footprint.json -OutputPath "$Run\retire-early" -AsOf 2026-10-30
Get-Content "$Run\retire-early\findings.json" | ConvertFrom-Json | Format-Table Rule, Severity, Gate, Object

# Step 5: Leave sign-in on, and sign in after the quiet date
Import-Module ./powershell/AppRetirement/AppRetirement.psm1 -Force
$fp = Get-ArtFootprint -Path tests/fixtures/footprint.json
$fp.entraApps[0].accountEnabled = $true; $fp.entraApps[0].lastSignIn = '2026-10-25T09:00:00Z'
(Test-ArtRetirement -Footprint $fp -AsOf 2026-12-10).Findings | Where-Object Gate -in 'R2', 'R4' | Format-Table Rule, Gate, Object, Issue

# Step 6: Check the manifest
$m = Get-Content "$Run\retire\manifest.json" -Raw | ConvertFrom-Json
"Controls: $($m.controls -join ', ')"; "KSIs: $($m.ksis -join ', ')"
$m.footprint.sha256 -eq (Get-ArtSha256 tests/fixtures/footprint.json)
$m.files | ForEach-Object { [pscustomobject]@{ File = $_.path; Matches = $_.sha256 -eq (Get-ArtSha256 "$Run\retire\$($_.path)") } }

# Step 7: Edit the plan, and check again
Add-Content "$Run\retire\plan.md" 'R5 met (edited)'
$m.files | ForEach-Object { [pscustomobject]@{ File = $_.path; Matches = $_.sha256 -eq (Get-ArtSha256 "$Run\retire\$($_.path)") } }

# Step 8: Run the kit's tests
Invoke-Pester -Path tests -Output None -PassThru | Select-Object PassedCount, FailedCount

# After the steps
Get-ChildItem C:\FMWLabs\results\application-modernization-08-shutting-down-a-retired-application\lab1 -Name
```

:::

<!-- labs:end -->

This module uses its own kit. Download [app-retirement.zip](../../../downloads/app-retirement.zip) to your Downloads folder and unzip it into `C:\FMWLabs\app-retirement`, in PowerShell:

```powershell
Expand-Archive -Path $HOME\Downloads\app-retirement.zip -DestinationPath C:\FMWLabs\app-retirement -Force
Get-ChildItem C:\FMWLabs\app-retirement -Recurse -File | Unblock-File
```

<!-- lab-setup:begin lab-1 (generated by scripts/generate_labs.py from data/lab-setup.yml; not part of the reviewed page) -->

Every step runs in PowerShell 7, so you can follow it top to bottom in one window. Open **PowerShell 7** from the Start menu, then go to the kit's folder:

```powershell
Set-Location C:\FMWLabs\app-retirement
```

Then make this run's results folder. Its name is the date and time you start, in UTC, so each run keeps its own results and running the lab again never overwrites them:

```powershell
$Run = "C:\FMWLabs\results\application-modernization-08-shutting-down-a-retired-application\lab1\$(Get-Date -AsUTC -Format 'yyyy-MM-ddTHHmmssZ')"
New-Item -ItemType Directory -Path $Run -Force | Out-Null
$Run
```

Expected output, where `<run>` is your start time, such as `2026-11-25T143005Z`:

```text
C:\FMWLabs\results\application-modernization-08-shutting-down-a-retired-application\lab1\<run>
```

The run's date is only the folder's name. The data's dates are the fixture's and `-AsOf`, which stay the same, so every run's results match this page, hashes included. The results folder sits outside the kit, so unzipping a newer copy of the kit never touches it. In a clone of the repository, use the `examples` folder of the same name.

<!-- lab-setup:end -->

1. **Write the plan after the removal date:**

    ```powershell
    ./Invoke-ArtPlan.ps1 -FootprintPath tests/fixtures/footprint.json -OutputPath "$Run\retire" -AsOf 2026-12-10
    ```

    Expected output:

    ```text
    Application : Grants Tracker (fictional)
    Gates       : R1=met R2=blocked R3=met R4=met R5=blocked R6=pending
    Findings    : 7
    Warnings    : 1
    OutputPath  : C:\FMWLabs\results\application-modernization-08-shutting-down-a-retired-application\lab1\<run>\retire
    ```

    R2 and R5 are blocked, so the script exits with 2, which stops a pipeline that runs it.

2. **Read the findings:**

    ```powershell
    Get-Content "$Run\retire\findings.json" | ConvertFrom-Json | Format-Table Rule, Severity, Gate, Object
    ```

    Expected output:

    ```text
    Rule   Severity Gate Object
    ----   -------- ---- ------
    ART-03 Finding  R2   Payments Gateway (fictional)
    ART-07 Finding  R5   DNS record: grants.corp.contoso.example A
    ART-07 Finding  R5   Certificate: CN=grants.corp.contoso.example
    ART-07 Finding  R5   Account (user): svc-grants
    ART-07 Finding  R5   Account (gmsa): gmsa-grantsjob$
    ART-06 Warn     R5   Firewall rule: FW-2291 Users to grants:443
    ART-07 Finding  R5   Monitoring source: Grants Tracker IIS logs (fictional)
    ART-07 Finding  R5   License: Reporting add-on (fictional) x40
    ```

    A payments system still called the application after the quiet date, six items are past their removal date, and a firewall rule was removed inside the reversible window.

3. **Read the plan:**

    ```powershell
    Get-Content "$Run\retire\plan.md"
    ```

    The plan starts with the gates and their state, then the findings, then the commands for the owning teams:

    ```text
    # Decommission plan: Grants Tracker (fictional), 2026-12-10

    Disposition: Replace by Grants module of the shared service (fictional). Decision PORT-2026-118. Quiet from 2026-10-20; switch off 2026-11-03; remove from 2026-12-03.

    | Gate | State |
    |---|---|
    | R1 Decide | met |
    | R2 Quiet | blocked |
    | R3 Records | met |
    | R4 Switch off | met |
    | R5 Remove | blocked |
    | R6 Close | pending |
    ```

    Its commands section holds `Update-MgServicePrincipal`, `Remove-MgApplication`, `Remove-DnsServerResourceRecord` and one `Disable-ADAccount`, for the gMSA: `svc-grants` was already disabled at the switch-off. The workbook chapter shows the whole plan.

4. **The same application before its switch-off date:**

    ```powershell
    ./Invoke-ArtPlan.ps1 -FootprintPath tests/fixtures/footprint.json -OutputPath "$Run\retire-early" -AsOf 2026-10-30
    Get-Content "$Run\retire-early\findings.json" | ConvertFrom-Json | Format-Table Rule, Severity, Gate, Object
    ```

    Expected output:

    ```text
    Application : Grants Tracker (fictional)
    Gates       : R1=met R2=blocked R3=met R4=pending R5=pending R6=pending
    Findings    : 1
    Warnings    : 1
    OutputPath  : C:\FMWLabs\results\application-modernization-08-shutting-down-a-retired-application\lab1\<run>\retire-early


    Rule   Severity Gate Object
    ----   -------- ---- ------
    ART-03 Finding  R2   Payments Gateway (fictional)
    ART-06 Warn     R5   Firewall rule: FW-2291 Users to grants:443
    ```

    Nothing is overdue yet, and the payments system is found before the switch-off, while it's still cheap to fix.

5. **Leave sign-in on, and sign in after the quiet date:**

    ```powershell
    Import-Module ./powershell/AppRetirement/AppRetirement.psm1 -Force
    $fp = Get-ArtFootprint -Path tests/fixtures/footprint.json
    $fp.entraApps[0].accountEnabled = $true; $fp.entraApps[0].lastSignIn = '2026-10-25T09:00:00Z'
    (Test-ArtRetirement -Footprint $fp -AsOf 2026-12-10).Findings | Where-Object Gate -in 'R2', 'R4' | Format-Table Rule, Gate, Object, Issue
    ```

    Expected output, in a window 120 characters wide:

    ```text
    Rule   Gate Object                       Issue
    ----   ---- ------                       -----
    ART-03 R2   Payments Gateway (fictional) Called the application on 2026-10-28, after the quiet date 2026-10-20
    ART-04 R2   Grants Tracker (fictional)   Signed in to on 2026-10-25T09:00:00Z, after the quiet date
    ART-05 R4   Grants Tracker (fictional)   Sign-in is still enabled after the switch-off date
    ```

6. **Check the manifest:**

    ```powershell
    $m = Get-Content "$Run\retire\manifest.json" -Raw | ConvertFrom-Json
    "Controls: $($m.controls -join ', ')"; "KSIs: $($m.ksis -join ', ')"
    $m.footprint.sha256 -eq (Get-ArtSha256 tests/fixtures/footprint.json)
    $m.files | ForEach-Object { [pscustomobject]@{ File = $_.path; Matches = $_.sha256 -eq (Get-ArtSha256 "$Run\retire\$($_.path)") } }
    ```

    Expected output:

    ```text
    Controls: CM-8, AC-2, AC-2(3), CA-3, SR-12, SI-12, CM-3
    KSIs: KSI-PIY-GIV, KSI-IAM-AAM, KSI-CMT-LMC
    True

    File          Matches
    ----          -------
    findings.json    True
    plan.json        True
    plan.md          True
    ```

7. **Edit the plan, and check again:**

    ```powershell
    Add-Content "$Run\retire\plan.md" 'R5 met (edited)'
    $m.files | ForEach-Object { [pscustomobject]@{ File = $_.path; Matches = $_.sha256 -eq (Get-ArtSha256 "$Run\retire\$($_.path)") } }
    ```

    Expected output:

    ```text
    File          Matches
    ----          -------
    findings.json    True
    plan.json        True
    plan.md         False
    ```

    The manifest shows the edit; it doesn't stop one, so the ISSO files the plan where only they can write.

8. **Run the kit's tests:**

    ```powershell
    Invoke-Pester -Path tests -Output None -PassThru | Select-Object PassedCount, FailedCount
    ```

    Expected output:

    ```text
    PassedCount FailedCount
    ----------- -----------
             15           0
    ```

<!-- lab-setup:begin lab-1-close (generated by scripts/generate_labs.py from data/lab-setup.yml; not part of the reviewed page) -->

Nothing to clean up: the kit's folder is as you unzipped it, and this run's results stay in `$Run`. List every run you've made of this lab:

```powershell
Get-ChildItem C:\FMWLabs\results\application-modernization-08-shutting-down-a-retired-application\lab1 -Name
```

Expected output: one line per run, oldest first, the last one this run:

```text
<run>
```

<!-- lab-setup:end -->

## Exercise: Lab 2, a test tenant (5 minutes to read)

*Not run by the authors.* Follow the workbook's [Chapter 08, Lab 2](../../project-plans/developer-workbooks/application-modernization/08-shutting-down-a-retired-application.md#lab-2-a-test-tenant). It has the exact commands.

<!-- labs:begin module-lab-2-commands (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-note #module-lab-2-commands collapse="false" title="The Lab 2 commands, against your test environment"}
Every command in [Chapter 08, Lab 2](../../project-plans/developer-workbooks/application-modernization/08-shutting-down-a-retired-application.md#lab-2-a-test-tenant), in order, against your test environment, never production.

Replace each `<placeholder>` with your test environment's value.

The chapter's steps say what each command does and what to look for.

```powershell
# Step 1: Sign in, and create the application to retire
Connect-MgGraph -TenantId <test-tenant-id> -Scopes 'Application.ReadWrite.All','AuditLog.Read.All' -NoWelcome
$app = New-MgApplication -DisplayName 'Retirement lab (test)'
$sp = New-MgServicePrincipal -AppId $app.AppId
$app.AppId

# Step 2: Write its footprint
New-Item -ItemType Directory -Force out/lab | Out-Null
$fp = Get-Content tests/fixtures/footprint.json -Raw | ConvertFrom-Json -AsHashtable
$fp.application.name = 'Retirement lab (test)'
$fp.entraApps = @(@{ appId = $app.AppId; displayName = 'Retirement lab (test)'; accountEnabled = $true; lastSignIn = $null })
foreach ($k in 'dns', 'certificates', 'accounts', 'firewallRules', 'monitoring', 'licenses', 'dependents') { $fp[$k] = @() }
$today = (Get-Date).ToUniversalTime().Date
$fp.schedule = @{ quietFrom = $today.AddDays(-14).ToString('yyyy-MM-dd'); switchOff = $today.AddDays(-1).ToString('yyyy-MM-dd'); removeAfterDays = 30 }
$fp | ConvertTo-Json -Depth 5 | Set-Content out/lab/footprint.json

# Step 3: Write the plan from the live sign-in state
./Invoke-ArtPlan.ps1 -FootprintPath out/lab/footprint.json -OutputPath out/lab/plan-1 -ReadEntra
Get-Content out/lab/plan-1/findings.json | ConvertFrom-Json | Format-Table Rule, Gate, Object, Issue

# Step 4: Switch it off with the plan's R4 command, and write the plan again
Update-MgServicePrincipal -ServicePrincipalId $sp.Id -AccountEnabled:$false
./Invoke-ArtPlan.ps1 -FootprintPath out/lab/footprint.json -OutputPath out/lab/plan-2 -ReadEntra
Get-Content out/lab/plan-2/plan.json

# Step 5: Back it out
Update-MgServicePrincipal -ServicePrincipalId $sp.Id -AccountEnabled:$true
(Get-MgServicePrincipal -ServicePrincipalId $sp.Id -Property accountEnabled).AccountEnabled
Remove-MgServicePrincipal -ServicePrincipalId $sp.Id
Remove-MgApplication -ApplicationId $app.Id
Remove-Item -Recurse -Force out/lab
Disconnect-MgGraph
```
:::

<!-- labs:end -->

- **You need:** a Microsoft Entra test tenant, never production; the `Microsoft.Graph.Authentication` and `Microsoft.Graph.Applications` modules; a test account with Cloud Application Administrator and Reports Reader.
- **What you do:** create a throwaway app registration, write its footprint, write the plan from its live sign-in state, switch it off with the plan's own R4 command, and write the plan again.
- **Back-out:** turn sign-in back on, then delete the throwaway app registration and the lab's files.

## Knowledge check (5 minutes)

1. The plan shows R2 `blocked` before the switch-off date. What does that mean?
    a. The plan is wrong until the switch-off
    b. A dependent system or a sign-in reached the application after the quiet date, and the owner has to explain or fix it before switching off
    c. The records officer hasn't signed
    d. A DNS record is left
2. A firewall rule was removed two weeks after the switch-off. Why is it a warning?
    a. Firewall rules can't be removed
    b. It was removed inside the reversible window, so it can't be put back if someone objects before the window ends
    c. The kit removed it
    d. It should have been removed first
3. Why does the kit print the removal commands instead of running them?
    a. It can't sign in
    b. Each removal belongs to its owning team, in its own change at its gate, and a test keeps the kit read only
    c. The commands are illustrative only
    d. PowerShell can't remove DNS records
4. What does the manifest show the ISSO at R6?
    a. That the application was retired correctly
    b. That the plan filed is the plan the kit wrote, file by file, and which controls and KSIs its evidence supports
    c. That the authorizing official signed
    d. That every item was removed

::: {.callout-tip collapse="true"}
## Check your answers
1. **b.** Taught in Lab 1, step 4.
2. **b.** Taught in [What they leave to you](../../project-plans/developer-workbooks/application-modernization/08-shutting-down-a-retired-application.md#what-they-leave-to-you).
3. **b.** Taught in [Dangers](../../project-plans/developer-workbooks/application-modernization/08-shutting-down-a-retired-application.md#dangers).
4. **b.** Taught in Lab 1, steps 6 and 7.
:::

## Summary (2 minutes)

You wrote the plan after the removal date and before the switch-off, read what blocked R2 and R5, caught a sign-in left on, and showed that an edited plan no longer matches its manifest.

**The evidence an ISSO keeps** from this module: the last plan before R6 (`plan.md`, `plan.json`, `findings.json`) with its `manifest.json`, filed with the closure record of [Book 14, Appendix I](../../books/b14-compliance/appendix-i-closing-a-systems-authorization.md), and each owning team's removal record. Before shipping, work through the chapter's [Checklist](../../project-plans/developer-workbooks/application-modernization/08-shutting-down-a-retired-application.md#checklist).

**Next:** the workbook's [reading paths](../../project-plans/developer-workbooks/application-modernization/index.md#reading-paths), and the path's [summary](index.md#what-youll-be-able-to-do).
