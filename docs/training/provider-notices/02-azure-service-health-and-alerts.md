---
title: "Module 2: Azure Service Health and alerts"
description: "Gate G1 and workbook Chapter 01: read every Service Health event for the subscriptions in scope through Azure Resource Graph with Learn's own sample queries, with Reader and Service Health Security Reader; merge one event across subscriptions; make retirements and security advisories action required by a stated rule; and plan Service Health alerts at scale with the built-in Azure Policy definition, applied only with its approved SHA-256. About 55 minutes, with a lab on fixtures and a test subscription lab."
doc-type: training-module
research-status: draft
research-type: training module
research-book: "Book 15"
series-order: 2
review-status: approved
reviewed-sha256: e473db27c08a6b6ae2d24c0a67c88e9cb1d658a77182025125ce8868e64a9528
last-reviewed: 2027-01-01
---
# Module 2: Azure Service Health and alerts {.unnumbered}

*Part of the [Provider Notices learning path](index.md). Gate G1 Azure Service Health. Workbook [Chapter 01](../../project-plans/developer-workbooks/provider-notices/01-the-notice-record-and-azure-service-health.md). About 55 minutes.*

**Watch:** the narrated deck for this module (about 14 minutes, captions): [▶ Watch](../../presentations/watch.html?v=Training_PN_Module_2_Narrated) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/Training_PN_Module_2_Narrated.mp4) · [Deck source](https://github.com/WhalerMike/modernization-workbook/tree/main/presentations/training-pn-module-2) · [Script](https://github.com/WhalerMike/modernization-workbook/blob/main/presentations/training-pn-module-2/Training_PN_Module_2_Narration_Script.md) · [Captions](https://github.com/WhalerMike/modernization-workbook/blob/main/presentations/training-pn-module-2/Training_PN_Module_2_Narrated.vtt). The deck files join the next edition.

**Also:** the chapter's narrated tour, about 12 minutes: [▶ Watch](../../presentations/watch.html?v=DW_PN_01_Notice_Record_Azure_Service_Health_Narrated).

![The module in one picture.](../../images/diagrams/training/art/tr-pn-02-opening.png){#fig-tr-pn-02-opening fig-alt="Azure: Nobody Calls You: Module 2. Unless you set the alarm. Step 1, Azure posts it: In Service Health. Step 2, We read it: Once a week or more. Step 3, Set an alarm everywhere: One rule does it for all. Step 4, Someone says yes: Then the rule goes in. A new subscription has no alarm: Unless a rule puts one there."}

## Introduction (3 minutes)

Service Health is where Azure publishes service issues, planned maintenance, health advisories (retirements among them) and security advisories for a subscription. The portal tells nobody unless someone created a Service Health alert, and an alert fires only for the subscriptions, services and regions its rule names. Resource Graph's `ServiceHealthResources` table answers the same questions for every subscription in scope with one query, and Microsoft Learn publishes the queries.

In this module you read the fixture subscriptions with the kit's query, built from Learn's samples, and then plan the built-in Azure Policy that creates Service Health alerts in every subscription. The plan changes nothing until someone approves its hash.

**The federal requirement.** Gate G1 supports SA-9 c, SI-5 a and CA-7. The gate's output is evidence for these controls; your organization still sets their parameters, policy and procedures, and the assessor decides whether each is satisfied. The guide's [Step 1](../../books/guides/provider-notices-implementation.md#step-1-azure-service-health) names them, and the workbook chapter's [Federal requirements and evidence](../../project-plans/developer-workbooks/provider-notices/01-the-notice-record-and-azure-service-health.md#federal-requirements-and-evidence) table has a row for every lab step.

| Requirement | KSI | Evidence |
|---|---|---|
| SA-9 c: monitor the provider's control compliance | KSI-SCR-MIT, KSI-SCR-MON | `Get-PnRequiredPermission -Provider azure`: Reader, and Service Health Security Reader for security advisories, nothing that writes |
| SA-9 c; SI-5 a: receive advisories | KSI-SCR-MIT, KSI-SCR-MON | `raw/azure.json`, `notices.json`, `manifest.json` with every call and its role |
| SI-5; CA-7: the alert path between collections | KSI-SCR-MON, KSI-MLA-EVC | The alert plan, `results.json`, and the change record that approved the hash |
| CM-3; CP-2: the assignment removed by an approved rollback | KSI-CMT-LMC, KSI-RPL-ARP | The change record (Lab 2) |

{{< include ../_ksi-explainer.md >}}

The guide's [Evidence](../../books/guides/provider-notices-implementation.md#evidence) section explains both.

## Learning objectives (1 minute)

After this module, you'll be able to:

- name the least-privileged roles that read Service Health, and the one a security advisory's sensitive fields need;
- compare the kit's events query with Learn's samples;
- collect the fixture subscriptions and read each event's kind and action date;
- plan Service Health alerts at scale with Azure Policy, and show that fixture mode never applies the plan.

## Prerequisites (1 minute)

- [Module 1](01-why-provider-notices-go-unread.md): the record and its action basis.
- Optional: [Book 12, Chapter 04](../../books/b12-security-operations/04-platform-and-m365-telemetry.md), which sends the Azure activity log's `ServiceHealth` category to the workspace.

## Unit 1: What the gate asks for (8 minutes)

Read the guide's [Step 1](../../books/guides/provider-notices-implementation.md#step-1-azure-service-health): grant the reader its roles, sign in to the right cloud, collect, and alert at scale. Then read its Government-cloud availability and Interim path paragraphs, and the Validate (G1) callout at the end of the step: the collection passes when every subscription's events are listed and each security advisory has its summary.

## Unit 2: The collector and the alert policy (12 minutes)

Read the workbook chapter in this order:

- [What Microsoft gives you](../../project-plans/developer-workbooks/provider-notices/01-the-notice-record-and-azure-service-health.md#what-microsoft-gives-you) and [What it leaves to you](../../project-plans/developer-workbooks/provider-notices/01-the-notice-record-and-azure-service-health.md#what-it-leaves-to-you): one query from five samples, rows merged by tracking ID, and the kit's action rule.
- [The Azure collector](../../project-plans/developer-workbooks/provider-notices/01-the-notice-record-and-azure-service-health.md#the-azure-collector): each `EventType` mapped to a kind, and the source link on the cloud's own Resource Manager host.
- [The alert policy](../../project-plans/developer-workbooks/provider-notices/01-the-notice-record-and-azure-service-health.md#the-alert-policy): the built-in definition, the managed identity's role, the remediation, and why a resource group scope is refused.
- [Dangers](../../project-plans/developer-workbooks/provider-notices/01-the-notice-record-and-azure-service-health.md#dangers): Reader alone, the wrong cloud, and alert rules edited by hand.

## Exercise: Lab 1, fixtures, no tenant (20 minutes)

This is the workbook's [Chapter 01, Lab 1](../../project-plans/developer-workbooks/provider-notices/01-the-notice-record-and-azure-service-health.md#lab-1-fixtures-no-tenant), which explains each result, without its steps 5 and 6 (the retirement in full and the fingerprints), which Module 1 ran. So this lab's steps 5 to 7 are the chapter's steps 7 to 9. The subscriptions are fictional.

<!-- labs:begin lab-1-commands (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-note #lab-1-commands collapse="false" title="Every command in Lab 1"}
Every command in this lab, in order. Each step below says what it does and what to look for.

```powershell
Set-Location C:\FMWLabs\provider-notices-code\provider-notices

$Run = "C:\FMWLabs\results\provider-notices-02-azure-service-health-and-alerts\lab1\$(Get-Date -AsUTC -Format 'yyyy-MM-ddTHHmmssZ')"
New-Item -ItemType Directory -Path $Run -Force | Out-Null
$Run

# Step 1: List what Azure needs
Import-Module ./powershell/ProviderNotices/ProviderNotices.psm1
Get-PnRequiredPermission -Provider azure | Format-List | Out-String -Width 400

# Step 2: Read the kit's events query
Get-PnAzureQuery -Name events

# Step 3: Collect Azure from the day-one fixtures
./Invoke-PnCollect.ps1 -SettingsPath tests/fixtures/settings.lab.json -FixturePath tests/fixtures/day1 -Provider azure -AsOf 2026-11-09T12:00:00Z -OutputPath "$Run\azure"

# Step 4: Read the records
Import-Csv "$Run\azure\notices.csv" | Format-Table kind, status, actionRequired, actionRequiredBy, title | Out-String -Width 400

# Step 5: Plan the Service Health alert policy
./deploy/New-PnAlertPolicy.ps1 -SettingsPath deploy/tests/fixtures/settings.production.json -FixturePath deploy/tests/fixtures/environment-production.json -OutputPath "$Run\alerts" -AsOf 2026-11-16T12:00:00Z

# Step 6: Try to apply it in fixture mode
try { ./deploy/New-PnAlertPolicy.ps1 -SettingsPath deploy/tests/fixtures/settings.production.json -FixturePath deploy/tests/fixtures/environment-production.json -OutputPath "$Run\alerts" -AsOf 2026-11-16T12:00:00Z -Apply -ApprovedSha256 ('0' * 64) } catch { $_.Exception.Message }

# Step 7: Run this chapter's tests
Invoke-Pester -Path tests/Collectors.Tests.ps1, tests/Normalizer.Tests.ps1 -FullNameFilter 'Azure Service Health*', 'The notice record*', 'The fingerprint*', 'Times and text*' -Output None -PassThru | Select-Object PassedCount, FailedCount

# After the steps
Get-ChildItem C:\FMWLabs\results\provider-notices-02-azure-service-health-and-alerts\lab1 -Name
```

:::

<!-- labs:end -->

<!-- lab-setup:begin lab-1 (generated by scripts/generate_labs.py from data/lab-setup.yml; not part of the reviewed page) -->

Every step runs in PowerShell 7, so you can follow it top to bottom in one window. Open **PowerShell 7** from the Start menu, then go to the kit's folder, where you unzipped it under [Get the code](index.md#get-the-code):

```powershell
Set-Location C:\FMWLabs\provider-notices-code\provider-notices
```

Then make this run's results folder. Its name is the date and time you start, in UTC, so each run keeps its own results and running the lab again never overwrites them:

```powershell
$Run = "C:\FMWLabs\results\provider-notices-02-azure-service-health-and-alerts\lab1\$(Get-Date -AsUTC -Format 'yyyy-MM-ddTHHmmssZ')"
New-Item -ItemType Directory -Path $Run -Force | Out-Null
$Run
```

Expected output, where `<run>` is your start time, such as `2026-11-25T143005Z`:

```text
C:\FMWLabs\results\provider-notices-02-azure-service-health-and-alerts\lab1\<run>
```

The run's date is only the folder's name. The data's date is `-AsOf`, which stays the same, so every run's results match this page. The results folder sits outside the kit, so unzipping a newer copy of the kit never touches it.

Prefer Git Bash? Go to the folder with `cd /c/FMWLabs/provider-notices-code/provider-notices`, then type `pwsh` to start PowerShell 7 and make the run folder there, as above: every step is a PowerShell command, and a `$Run` made in Git Bash wouldn't reach PowerShell. In a clone of the repository, use the `examples` folder of the same name.

<!-- lab-setup:end -->

1. **List what Azure needs:**

    ```powershell
    Import-Module ./powershell/ProviderNotices/ProviderNotices.psm1
    Get-PnRequiredPermission -Provider azure | Format-List | Out-String -Width 400
    ```

    Expected output:

    ```text
    Call        : azure-service-health-events
    Permissions : Reader on each subscription in scope
    Elevated    : Service Health Security Reader (or a role with Microsoft.ResourceHealth/events/fetchEventDetails/action, .../listSecurityAdvisoryImpactedResources/action and .../events/action) to see the sensitive fields of security advisories; Reader and Monitoring Reader can't
    Verified    : True
    Doc         : https://learn.microsoft.com/azure/service-health/subscription-vs-tenant

    Call        : azure-impacted-resources
    Permissions : Reader on each subscription in scope
    Elevated    : Service Health Security Reader for the impacted resources of a security advisory, which Learn always treats as sensitive
    Verified    : True
    Doc         : https://learn.microsoft.com/azure/service-health/impacted-resources-security
    ```

    Two calls, `azure-service-health-events` and `azure-impacted-resources`, each `Permissions : Reader on each subscription in scope`, with Service Health Security Reader as the elevated role, and `Verified : True`. `Out-String -Width 400` keeps each value on one line, whatever the width of your window.

2. **Read the kit's events query:**

    ```powershell
    Get-PnAzureQuery -Name events
    ```

    Expected output:

    ```text
    ServiceHealthResources | where type =~ 'Microsoft.ResourceHealth/events' | extend eventType = tostring(properties.EventType), eventSubType = tostring(properties.EventSubType), status = tostring(properties.Status), description = tostring(properties.Title), trackingId = tostring(properties.TrackingId), summary = tostring(properties.Summary), priority = properties.Priority, level = tostring(properties.Level), impactStartTime = todatetime(tolong(properties.ImpactStartTime)), impactMitigationTime = todatetime(tolong(properties.ImpactMitigationTime)), lastUpdateTime = properties.LastUpdateTime, impact = properties.Impact | where (eventType in ('HealthAdvisory', 'SecurityAdvisory', 'PlannedMaintenance') and impactMitigationTime > now()) or (eventType == 'ServiceIssue' and status == 'Active') | project subscriptionId, trackingId, eventType, eventSubType, status, description, summary, priority, level, impactStartTime, impactMitigationTime, lastUpdateTime, impact | order by trackingId asc, subscriptionId asc
    ```

    One query that starts `ServiceHealthResources | where type =~ 'Microsoft.ResourceHealth/events'`: Learn's all-active filter, with the retirement sample's `eventSubType` and the impact times converted with `todatetime(tolong(...))`.

3. **Collect Azure from the day-one fixtures:**

    ```powershell
    ./Invoke-PnCollect.ps1 -SettingsPath tests/fixtures/settings.lab.json -FixturePath tests/fixtures/day1 -Provider azure -AsOf 2026-11-09T12:00:00Z -OutputPath "$Run\azure"
    ```

    Expected output:

    ```text
    Collected as of 2026-11-09T12:00:00Z (Fixture mode, environment lab)

    Provider Cloud        Notices   Open   Action  By kind
    azure    AzureCloud         5      5        2  advisory 1, incident 1, maintenance 1, retirement 1, security 1

    5 notices, each valid against schema/notice.schema.json. Written to C:\FMWLabs\results\provider-notices-02-azure-service-health-and-alerts\lab1\<run>\azure: notices.json, notices.csv, raw/, manifest.json
    ```

    Five notices from six rows: the incident's rows from two subscriptions are one notice.

4. **Read the records:**

    ```powershell
    Import-Csv "$Run\azure\notices.csv" | Format-Table kind, status, actionRequired, actionRequiredBy, title | Out-String -Width 400
    ```

    Expected output:

    ```text
    kind        status actionRequired actionRequiredBy     title
    ----        ------ -------------- ----------------     -----
    incident    open   false                               Virtual Machines - East US - Connectivity issues
    advisory    open   false                               Update clients to TLS 1.2 or later for Azure Storage
    maintenance open   false                               Planned maintenance: Virtual Machines in East US 2
    retirement  open   true           2027-09-30T00:00:00Z Retirement: Basic SKU public IP addresses
    security    open   true                                Security advisory: action recommended for Azure Kubernetes Service clusters
    ```

    The retirement is due at the advisory's end; the security advisory needs action with no date, for the ISSO to review.

5. **Plan the Service Health alert policy:**

    ```powershell
    ./deploy/New-PnAlertPolicy.ps1 -SettingsPath deploy/tests/fixtures/settings.production.json -FixturePath deploy/tests/fixtures/environment-production.json -OutputPath "$Run\alerts" -AsOf 2026-11-16T12:00:00Z
    ```

    Expected output:

    ```text
    AL-01  WouldApply  az policy assignment create --name pn-service-health-alerts --display-name Configure subscriptions to enable Service Health Monitoring Alert Rules --policy 98903777-a9f6-47f5-90a9-acaf62ab01a8 --scope /providers/Microsoft.Management/managementGroups/mg-contoso-example --mi-system-assigned --location eastus --role /providers/Microsoft.Authorization/roleDefinitions/00000000-0000-0000-0000-00000000e001 --identity-scope /providers/Microsoft.Management/managementGroups/mg-contoso-example
    AL-02  WouldApply  az policy remediation create --name pn-service-health-alerts-remediation --policy-assignment /providers/Microsoft.Management/managementGroups/mg-contoso-example/providers/Microsoft.Authorization/policyAssignments/pn-service-health-alerts --management-group mg-contoso-example

    Plan SHA-256: 6a1ec6adbd50bc2cec2bcc803ee45629bc0a0d7de416fcafd3216db443a4a3b7
    Dry run: nothing changed. To apply, add -Apply -ApprovedSha256 <the hash above> after the change record approves it.
    ```

    Two `WouldApply` steps: `AL-01`, `az policy assignment create` for the definition `98903777-a9f6-47f5-90a9-acaf62ab01a8` at the management group `mg-contoso-example` with a system-assigned identity, `--role` and `--identity-scope`; and `AL-02`, `az policy remediation create`. Then `Plan SHA-256: 6a1ec6adbd50bc2cec2bcc803ee45629bc0a0d7de416fcafd3216db443a4a3b7` and `Dry run: nothing changed.` The role ID in the fixture is made up; Lab 2 reads the real one.

6. **Try to apply it in fixture mode:**

    ```powershell
    try { ./deploy/New-PnAlertPolicy.ps1 -SettingsPath deploy/tests/fixtures/settings.production.json -FixturePath deploy/tests/fixtures/environment-production.json -OutputPath "$Run\alerts" -AsOf 2026-11-16T12:00:00Z -Apply -ApprovedSha256 ('0' * 64) } catch { $_.Exception.Message }
    ```

    Expected output, the error's message:

    ```text
    Fixture mode never applies.
    ```

    The script refuses before it reads the hash. `try` and `catch` print the message and keep the window going.

7. **Run this chapter's tests:**

    ```powershell
    Invoke-Pester -Path tests/Collectors.Tests.ps1, tests/Normalizer.Tests.ps1 -FullNameFilter 'Azure Service Health*', 'The notice record*', 'The fingerprint*', 'Times and text*' -Output None -PassThru | Select-Object PassedCount, FailedCount
    ```

    Expected output:

    ```text
    PassedCount FailedCount
    ----------- -----------
             26           0
    ```

<!-- lab-setup:begin lab-1-close (generated by scripts/generate_labs.py from data/lab-setup.yml; not part of the reviewed page) -->

Nothing to clean up: the kit's folder is as you unzipped it, and this run's results stay in `$Run`. List every run you've made of this lab:

```powershell
Get-ChildItem C:\FMWLabs\results\provider-notices-02-azure-service-health-and-alerts\lab1 -Name
```

Expected output: one line per run, oldest first, the last one this run:

```text
<run>
```

<!-- lab-setup:end -->

## Exercise: Lab 2, a test subscription (5 minutes to read)

*Not run by the authors.* Follow the workbook's [Chapter 01, Lab 2](../../project-plans/developer-workbooks/provider-notices/01-the-notice-record-and-azure-service-health.md#lab-2-a-test-subscription). It has the exact commands.

<!-- labs:begin module-lab-2-commands (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-note #module-lab-2-commands collapse="false" title="The Lab 2 commands, against your test environment"}
Every command in [Chapter 01, Lab 2](../../project-plans/developer-workbooks/provider-notices/01-the-notice-record-and-azure-service-health.md#lab-2-a-test-subscription), in order, against your test environment, never production.

Replace each `<placeholder>` with your test environment's value.

The chapter's steps say what each command does and what to look for.

```powershell
# Step 1: Grant the reader its roles
az role assignment create --assignee <reader-object-id> --role "Reader" --scope /subscriptions/<subscription-id>
az role assignment create --assignee <reader-object-id> --role "Service Health Security Reader" --scope /subscriptions/<subscription-id>

# Step 2: Sign in as the reader, in the right cloud, with the Resource Graph extension
az cloud set --name AzureCloud
az login
az extension add --name resource-graph

# Step 3: Cross-check with Learn's own query, then collect
az graph query -q "ServiceHealthResources | where type =~ 'Microsoft.ResourceHealth/events' | extend eventType = properties.EventType, status = properties.Status, impactMitigationTime = properties.ImpactMitigationTime | where (eventType in ('HealthAdvisory', 'SecurityAdvisory', 'PlannedMaintenance') and impactMitigationTime > now()) or (eventType == 'ServiceIssue' and status == 'Active') | summarize count() by tostring(eventType)" --subscriptions <subscription-id>
./Invoke-PnCollect.ps1 -SettingsPath <settings-file> -Provider azure -OutputPath out/azure-test
Import-Csv out/azure-test/notices.csv | Group-Object kind | Format-Table Name, Count

# Step 4: Plan the alert policy at the test subscription
az policy definition show --name 98903777-a9f6-47f5-90a9-acaf62ab01a8 --query "{name: displayName, roles: policyRule.then.details.roleDefinitionIds}"
./deploy/New-PnAlertPolicy.ps1 -SettingsPath <settings-file> -OutputPath out/alerts-test

# Step 5: Apply it with the approved hash, and check the remediation and the alert rule
./deploy/New-PnAlertPolicy.ps1 -SettingsPath <settings-file> -OutputPath out/alerts-test -Apply -ApprovedSha256 <plan-sha256>
az policy remediation show --name pn-service-health-alerts-remediation
az monitor activity-log alert list --resource-group rg-serviceHealthAlert --output table

# Step 6: Back it out
./deploy/Invoke-PnRollback.ps1 -SettingsPath <settings-file> -OutputPath out/rollback-test
./deploy/Invoke-PnRollback.ps1 -SettingsPath <settings-file> -OutputPath out/rollback-test -Apply -ApprovedSha256 <rollback-sha256>
az group delete --name rg-serviceHealthAlert --yes
az role assignment delete --assignee <reader-object-id> --role "Service Health Security Reader" --scope /subscriptions/<subscription-id>
az role assignment delete --assignee <reader-object-id> --role "Reader" --scope /subscriptions/<subscription-id>
Remove-Item -Recurse -Force out/azure-test, out/alerts-test, out/rollback-test
```
:::

<!-- labs:end -->

- **You need:** an Azure test subscription in a test tenant, never production; a reader identity; a person who can create policy and role assignments there; and a second person to approve the plan's hash. The subscription may have no Service Health events, which is a valid result.
- **What you do:** grant Reader and Service Health Security Reader, sign in, cross-check Learn's own query against the collection, plan the alert policy at the subscription, apply it with the approved hash, and check the remediation and the alert rule.
- **Back-out:** step 6 plans and applies the rollback with its approved hash, deletes what the remediation created in the test subscription, and removes the reader's roles.

## Knowledge check (5 minutes)

1. A security advisory's summary is empty in the record. What is the likely cause?
    a. Microsoft hasn't written it yet
    b. The reader holds Reader but not Service Health Security Reader, which the sensitive fields need
    c. The query filtered it out
    d. The advisory is closed
2. The same incident appears in two subscriptions. How many notices does the kit write?
    a. Two, one per subscription
    b. One: rows are merged by tracking ID
    c. None until it closes
    d. One per region
3. How does the kit tell a retirement from a general health advisory?
    a. By the title
    b. A `HealthAdvisory` with `EventSubType` `Retirement` is a retirement
    c. By the priority
    d. It can't; both are advisories
4. What does `New-PnAlertPolicy.ps1` do without `-Apply`?
    a. It assigns the policy and skips remediation
    b. It writes a plan of two steps, prints its SHA-256 and changes nothing
    c. It edits the existing alert rules
    d. It creates the alert rule directly in each subscription
5. Someone wants to change the alert rule the policy created. What should they do?
    a. Edit the rule in the portal
    b. Delete the rule and create a new one
    c. Change the assignment's parameters and remediate again, because remediation may overwrite a hand edit
    d. Assign the policy at a resource group instead

::: {.callout-tip collapse="true"}
## Check your answers
1. **b.** Taught in [What Microsoft gives you](../../project-plans/developer-workbooks/provider-notices/01-the-notice-record-and-azure-service-health.md#what-microsoft-gives-you) and the chapter's [Dangers](../../project-plans/developer-workbooks/provider-notices/01-the-notice-record-and-azure-service-health.md#dangers).
2. **b.** Taught in [What it leaves to you](../../project-plans/developer-workbooks/provider-notices/01-the-notice-record-and-azure-service-health.md#what-it-leaves-to-you).
3. **b.** Taught in [The Azure collector](../../project-plans/developer-workbooks/provider-notices/01-the-notice-record-and-azure-service-health.md#the-azure-collector).
4. **b.** Taught in [The alert policy](../../project-plans/developer-workbooks/provider-notices/01-the-notice-record-and-azure-service-health.md#the-alert-policy).
5. **c.** Taught in the guide's [Step 1](../../books/guides/provider-notices-implementation.md#step-1-azure-service-health) and the chapter's [Dangers](../../project-plans/developer-workbooks/provider-notices/01-the-notice-record-and-azure-service-health.md#dangers).
:::

## Summary (2 minutes)

You listed the two roles Azure's reader needs, read the kit's query against Learn's samples, collected five notices from the fixture subscriptions, and planned Service Health alerts at the management group as a plan that fixture mode refuses to apply.

**The evidence an ISSO keeps** for G1 from this module: `raw/azure.json`, `notices.json`, `notices.csv` and `manifest.json`, dated; the permission list from step 1; the alert `plan.json` with its SHA-256, and in Lab 2 the change record that approved it and the `results.json` of the apply. Before shipping, work through the chapter's [Checklist](../../project-plans/developer-workbooks/provider-notices/01-the-notice-record-and-azure-service-health.md#checklist).

**Next:** [Module 3: Microsoft 365 Message center](03-microsoft-365-message-center.md).
