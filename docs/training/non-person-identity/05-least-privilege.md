---
title: "Module 5: Cut the privilege of service principals"
description: "Gate G4 and workbook Chapter 07: sweep every service principal's application permissions, delegated grants, directory roles and managed identities' Azure roles, flag broad grants without a current exception, hand privileged service principals to the Privileged Access plan, build the quarterly owner review, and apply only the owners' decisions through a plan whose SHA-256 a reviewer approved. About 60 minutes, with a lab on fixtures and a test tenant lab."
doc-type: training-module
research-status: draft
research-type: training module
research-book: "Books 02, 04"
series-order: 5
review-status: approved
reviewed-sha256: 7ea58fc4b26d3f0df1530f01a181757f020192927f41c83ed0b07a59fdb5fcfa
last-reviewed: 2027-01-01
---
# Module 5: Cut the privilege of service principals {.unnumbered}

*Part of the [Non-Person Identity learning path](index.md). Gate G4 Least privilege. Workbook [Chapter 07](../../project-plans/developer-workbooks/non-person-identity/07-least-privilege-for-service-principals.md). About 60 minutes.*

**Watch:** the narrated deck for this module: [Deck](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/Training_NPI_Module_5.pptx) · [▶ Watch](../../presentations/watch.html?v=Training_NPI_Module_5_Narrated) (about 15 minutes, captions) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/Training_NPI_Module_5_Narrated.mp4) · [Script](https://github.com/WhalerMike/modernization-workbook/blob/main/presentations/training-npi-module-5/Training_NPI_Module_5_Narration_Script.md) · [Captions](https://github.com/WhalerMike/modernization-workbook/blob/main/presentations/training-npi-module-5/Training_NPI_Module_5_Narrated.vtt).

**Also:** the chapter's narrated tour, about 11 minutes: [▶ Watch](../../presentations/watch.html?v=DW_NPI_07_Least_Privilege_Narrated).

![The module in one picture.](../../images/diagrams/training/art/tr-npi-05-opening.png){#fig-tr-npi-05-opening fig-alt="Take Away What It Does Not Need: Module 5. 'Just to make it work' lasts for years. Step 1, List what each app can do: All of it. Step 2, Find the big ones: Like 'write to everything' Step 3, Ask the owner: Keep, shrink or remove? Step 4, Remove the access: Never the app. Some are very powerful: If it can give itself more access, the Privileged Access team takes it."}

## Introduction (3 minutes)

A workload can use its access faster and more widely than any person. An application permission gives an app everything its scope allows, across the tenant. A permission like `Directory.ReadWrite.All` granted "to make it work" stays until someone takes it away.

In this module you sweep every service principal for what it holds, flag the broad grants that have no current exception, and hand the privileged ones to the Privileged Access plan. Then you turn the owners' decisions into a plan. Nothing is removed until a second person approves the plan's SHA-256, and the code removes a grant, never an app.

**The federal requirement.** Gate G4 supports NIST SP 800-53 AC-6, AC-6(5) and IA-9. The gate's output is evidence for these controls; your organization still sets their parameters, policy and procedures, and the assessor decides whether each is satisfied. The guide's [Validate (G4 Least privilege)](../../books/guides/non-person-identity-implementation.md#step-4-cut-privilege) step names them, and the workbook chapter's [Federal requirements and evidence](../../project-plans/developer-workbooks/non-person-identity/07-least-privilege-for-service-principals.md#federal-requirements-and-evidence) table has a row for every lab step.

| Requirement | KSI | Evidence |
|---|---|---|
| AC-6 Least Privilege | KSI-IAM-ELP, KSI-IAM-JIT | `sweep.json`, `identities.json`, `skipped.json`; `findings.json`, NPI-LP-01 to -07 and -09 |
| AC-6(5) Privileged Accounts | KSI-IAM-SNU, KSI-IAM-JIT | `pa-handoff.json`; NPI-LP-08 |
| AC-6(7) Review of User Privileges | KSI-IAM-AAM, KSI-IAM-JIT | `owner-review.csv`, `review-status.json` |
| CM-3 Configuration Change Control; CM-5 Access Restrictions for Change | KSI-CMT-LMC, KSI-CMT-RVP | `lp-plan.json` and its SHA-256; `results.json` and `manifest.json` from the dry run and the apply |
| AC-5 Separation of Duties | KSI-IAM-JIT | The plan's SHA-256, approved by a second person |
| AU-9 and SI-7, the run's integrity | KSI-MLA-OSM (AU-9); KSI-SVC-VRI (SI-7) | `manifest.json` in each output folder |

{{< include ../_ksi-explainer.md >}}

The guide's [Evidence](../../books/guides/non-person-identity-implementation.md#evidence) section explains both.

## Learning objectives (1 minute)

After this module, you'll be able to:

- explain the difference between an application permission and a delegated grant, and why the type matters more than the name;
- name what makes a grant broad, and what a recorded exception must hold;
- say which service principals go to the Privileged Access plan, and why this chapter doesn't sweep them;
- run the sweep, read the owner review and the plan, and show the write path refusing a plan nobody approved.

## Prerequisites (1 minute)

- [Module 1](01-inventory.md): the sweep reads Chapter 01's register and checks it against its manifest.
- [Module 2](02-owners-and-the-orphan-rule.md): the owner review sends each row to the owners Module 2 checks.
- [Microsoft Automation, Module 1: permissions](../ms-automation-foundations.md#permissions).

## Unit 1: What the gate asks for (8 minutes)

Read the guide's [Step 4](../../books/guides/non-person-identity-implementation.md#step-4-cut-privilege), sub-steps 4a to 4c: Graph permissions by type, [directory roles](../../books/guides/non-person-identity-implementation.md#directory-roles) and Azure RBAC. Sub-steps 4d and 4e are Module 6's. Then read the guide's [Dangers](../../books/guides/non-person-identity-implementation.md#dangers) rows on privileged service principals and on "disabled" not being revoked.

## Unit 2: The sweep and the rule (10 minutes)

Read the workbook chapter in this order:

- [The rule the code holds](../../project-plans/developer-workbooks/non-person-identity/07-least-privilege-for-service-principals.md#the-rule-the-code-holds): owners review every grant, no broad permission without a justification, Learn's narrower replacement, managed identities' roles at the resource, and "remove the grant, never the app".
- [The sweep](../../project-plans/developer-workbooks/non-person-identity/07-least-privilege-for-service-principals.md#the-sweep) and [The check](../../project-plans/developer-workbooks/non-person-identity/07-least-privilege-for-service-principals.md#the-check): NPI-LP-01 to -09, and the four escalation permissions that hand a service principal off whole.
- [The quarterly owner review](../../project-plans/developer-workbooks/non-person-identity/07-least-privilege-for-service-principals.md#the-quarterly-owner-review): only decisions dated this quarter count.

![How a permission request is approved, from Book 04, Chapter 06: admin consent requests pass a security review and then the approver their tier requires, and application permissions and critical scopes escalate regardless of tier.](../../images/diagrams/b04-access/art/ch06-approval-chain-by-tier.png){#fig-ch06-approval-chain-by-tier fig-alt="A top-to-bottom flow. A gray request card, application owner submits, lists scopes by exact name, justification per scope, and a least-privilege analysis. It leads to an orange security review card, governance analyst checks, asking whether delegated permissions can be used and whether a narrower scope is available. The review branches to three cards in a row: green R3, application owner approves with the governance officer informed; orange R2, owner confirms and governance officer approves; red R1, governance officer approves with the CISO notified. A separate red escalation card, application permission or critical scope, treated as R1, with critical scopes needing the governance officer and the CISO, has a dashed arrow labeled forces into the R1 card. All three tier cards lead to a blue grant card: a role holder grants in Entra ID, with Microsoft Graph application permissions granted by a Privileged Role Administrator, logged, and the registry updated."}

## Unit 3: The plan and the write path (6 minutes)

- [The plan](../../project-plans/developer-workbooks/non-person-identity/07-least-privilege-for-service-principals.md#the-plan): one action per broad grant and per decided change. Only `RemoveAppRole` and `NarrowGrant` write.
- [The separate write path](../../project-plans/developer-workbooks/non-person-identity/07-least-privilege-for-service-principals.md#the-separate-write-path): the approved hash, seven days, a re-read before each write, and a person with Privileged Role Administrator, never an unattended app.

![Grant the replacement before removing the broad permission.](../../images/diagrams/training/art/tr-npi-05-swap-first.png){#fig-tr-npi-05-swap-first fig-alt="Swap First, Then Remove: So nothing breaks. Step 1, It has the big one: 'Every site' Step 2, Add the small one: 'Only this site' Step 3, Check it is there: Look again. Step 4, Now take the big one away: The app still works. The other way around? The app stops in the gap between the two."}

## Exercise: Lab 1, fixtures, no tenant (22 minutes)

This is the workbook's [Chapter 07, Lab 1](../../project-plans/developer-workbooks/non-person-identity/07-least-privilege-for-service-principals.md#lab-1-fixtures-no-tenant), which explains each result. The estate is fictional.

<!-- labs:begin lab-1-commands (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-note #lab-1-commands collapse="false" title="Every command in Lab 1"}
Every command in this lab, in order. Each step below says what it does and what to look for.

```powershell
Set-Location C:\FMWLabs\non-person-identity-code\non-person-identity

$Run = "C:\FMWLabs\results\non-person-identity-05-least-privilege\lab1\$(Get-Date -AsUTC -Format 'yyyy-MM-ddTHHmmssZ')"
New-Item -ItemType Directory -Path $Run -Force | Out-Null
$Run

./Invoke-NpiInventory.ps1 -Cloud gcc -FixturePath tests/fixtures/estate.json -OutputPath "$Run\inventory"

# Step 1: Run Learn's script against the stand-ins
Import-Module ../lab-tools/powershell/FmwLabTools/FmwLabTools.psd1
Invoke-FmwLabTest -Path tests/NpiLeastPrivilegeSamples.Tests.ps1

# Step 2: List what each task needs
Import-Module ./powershell/NpiLeastPrivilege/NpiLeastPrivilege.psm1
foreach ($t in 'least-privilege', 'least-privilege-apply') { $p = Get-NpiLpRequiredPermission -Task $t; "$t : " + (@($p.GraphPermissions) + @($p.AzureRoles) -join ', ') }

# Step 3: Sweep, check, and build the review and the plan
./Invoke-NpiLeastPrivilege.ps1 -Cloud gcc -RegisterRun "$Run\inventory" -FixturePath tests/fixtures/ch07/estate-ch07.json -InputPath tests/fixtures/ch07/inputs -OutputPath "$Run\least-privilege"

# Step 4: Read the findings and the hand-off
Get-Content "$Run\least-privilege\findings.json" -Raw | ConvertFrom-Json | Group-Object Rule | Format-Table Name, Count
Get-Content "$Run\least-privilege\pa-handoff.json" -Raw | ConvertFrom-Json | Format-Table Name, Reasons -Wrap

# Step 5: Read the open rows of the owner review
Import-Csv "$Run\least-privilege\owner-review.csv" | Where-Object { -not $_.Decision } | Format-Table Name, Kind, Permission, Broad, LastDecision -AutoSize

# Step 6: Read the plan
Get-Content "$Run\least-privilege\lp-plan.json" -Raw | ConvertFrom-Json | Select-Object -ExpandProperty actions | Format-Table Action, Name, Write

# Step 7: Dry-run the plan with its approved hash
$sha = (Get-FileHash "$Run\least-privilege\lp-plan.json" -Algorithm SHA256).Hash.ToLower()
./Invoke-NpiLeastPrivilegeAction.ps1 -Cloud gcc -PlanPath "$Run\least-privilege\lp-plan.json" -ApprovedSha256 $sha -FixturePath tests/fixtures/ch07/estate-ch07.json -OutputPath "$Run\lp-dryrun"

# Step 8: Apply it to the fake, then try a hash nobody approved
./Invoke-NpiLeastPrivilegeAction.ps1 -Cloud gcc -PlanPath "$Run\least-privilege\lp-plan.json" -ApprovedSha256 $sha -FixturePath tests/fixtures/ch07/estate-ch07.json -OutputPath "$Run\lp-apply" -Apply
try { ./Invoke-NpiLeastPrivilegeAction.ps1 -Cloud gcc -PlanPath "$Run\least-privilege\lp-plan.json" -ApprovedSha256 ('0' * 64) -FixturePath tests/fixtures/ch07/estate-ch07.json -OutputPath "$Run\lp-x" } catch { $_.Exception.Message }

# Step 9: Run the tests
Invoke-Pester -Path tests

# After the steps
Get-ChildItem C:\FMWLabs\results\non-person-identity-05-least-privilege\lab1 -Name
```

:::

<!-- labs:end -->

<!-- lab-setup:begin lab-1 (generated by scripts/generate_labs.py from data/lab-setup.yml; not part of the reviewed page) -->

Every step runs in PowerShell 7, so you can follow it top to bottom in one window. Open **PowerShell 7** from the Start menu, then go to the kit's folder, where you unzipped it under [Get the code](index.md#get-the-code):

```powershell
Set-Location C:\FMWLabs\non-person-identity-code\non-person-identity
```

Then make this run's results folder. Its name is the date and time you start, in UTC, so each run keeps its own results and running the lab again never overwrites them:

```powershell
$Run = "C:\FMWLabs\results\non-person-identity-05-least-privilege\lab1\$(Get-Date -AsUTC -Format 'yyyy-MM-ddTHHmmssZ')"
New-Item -ItemType Directory -Path $Run -Force | Out-Null
$Run
```

Expected output, where `<run>` is your start time, such as `2026-11-25T143005Z`:

```text
C:\FMWLabs\results\non-person-identity-05-least-privilege\lab1\<run>
```

The run's date is only the folder's name. The data's dates are the fixtures' own, which stay the same, so every run's results match this page. The results folder sits outside the kit, so unzipping a newer copy of the kit never touches it.

Prefer Git Bash? Go to the folder with `cd /c/FMWLabs/non-person-identity-code/non-person-identity`, then type `pwsh` to start PowerShell 7 and make the run folder there, as above: every step is a PowerShell command, and a `$Run` made in Git Bash wouldn't reach PowerShell. In a clone of the repository, use the `examples` folder of the same name.

<!-- lab-setup:end -->

First make Chapter 01's register:

```powershell
./Invoke-NpiInventory.ps1 -Cloud gcc -FixturePath tests/fixtures/estate.json -OutputPath "$Run\inventory"
```

Expected output, the three lines of Module 1's step 3:

```text
Register: 35 identities (AD 15, Entra 20); risk HIGH 8, LOW 19, MEDIUM 8
Findings: 8 Finding, 11 Warn, 3 Info; 3 handed to the Data Platform plan
Written to C:\FMWLabs\results\non-person-identity-05-least-privilege\lab1\<run>\inventory (manifest.json: tenant c0ffee00-0000-4000-8000-000000000001, every request, a SHA-256 per file)
```

1. **Run Learn's script against the stand-ins:**

    ```powershell
    Import-Module ../lab-tools/powershell/FmwLabTools/FmwLabTools.psd1
    Invoke-FmwLabTest -Path tests/NpiLeastPrivilegeSamples.Tests.ps1
    ```

    Expected output:

    ```text
    PassedCount FailedCount NotRunCount
    ----------- ----------- -----------
             10           0           0
    ```

2. **List what each task needs:**

    ```powershell
    Import-Module ./powershell/NpiLeastPrivilege/NpiLeastPrivilege.psm1
    foreach ($t in 'least-privilege', 'least-privilege-apply') { $p = Get-NpiLpRequiredPermission -Task $t; "$t : " + (@($p.GraphPermissions) + @($p.AzureRoles) -join ', ') }
    ```

    Expected output:

    ```text
    least-privilege : Application.Read.All, Directory.Read.All, RoleManagement.Read.Directory, Reader
    least-privilege-apply : Application.Read.All, AppRoleAssignment.ReadWrite.All, DelegatedPermissionGrant.ReadWrite.All, Directory.Read.All
    ```

    The sweep only reads. The write task is separate.

3. **Sweep, check, and build the review and the plan:**

    ```powershell
    ./Invoke-NpiLeastPrivilege.ps1 -Cloud gcc -RegisterRun "$Run\inventory" -FixturePath tests/fixtures/ch07/estate-ch07.json -InputPath tests/fixtures/ch07/inputs -OutputPath "$Run\least-privilege"
    ```

    Expected output:

    ```text
    Sweep: 11 service principals, 20 grants (12 Application, 5 AzureRole, 3 Delegated); 2 skipped; 3 handed to the Privileged Access plan
    Findings: 7 Finding, 3 Warn, 3 Info
    Owner review 2026-Q4: 15 rows, 9 decided, 6 open, 4 changes pending; closed: False
    Plan: 11 actions, 3 of them writes (1 NarrowGrant, 2 RemoveAppRole); nothing sent
    Plan SHA-256: fca44f9f423c5c3590bf1b90b36e13a8cc9c4565dc0fdb30c9d6ef4ce1a1a0f8
    ```

    The two skipped are the agent identity and its blueprint, which are Module 9's.

4. **Read the findings and the hand-off:**

    ```powershell
    Get-Content "$Run\least-privilege\findings.json" -Raw | ConvertFrom-Json | Group-Object Rule | Format-Table Name, Count
    Get-Content "$Run\least-privilege\pa-handoff.json" -Raw | ConvertFrom-Json | Format-Table Name, Reasons -Wrap
    ```

    Expected output:

    ```text
    Name      Count
    ----      -----
    NPI-LP-01     2
    NPI-LP-02     1
    NPI-LP-03     1
    NPI-LP-04     1
    NPI-LP-05     1
    NPI-LP-06     2
    NPI-LP-07     1
    NPI-LP-08     3
    NPI-LP-09     1


    Name           Reasons
    ----           -------
    Build Pipeline RoleManagement.ReadWrite.Directory (can grant itself more)
    Deploy Bot     directory role: Cloud Application Administrator; Application.ReadWrite.All (can grant itself more)
    id-deploy      Contributor at subscription scope (a privileged administrator role)
    ```

    The hand-off lists Build Pipeline, Deploy Bot and id-deploy.

5. **Read the open rows of the owner review:**

    ```powershell
    Import-Csv "$Run\least-privilege\owner-review.csv" | Where-Object { -not $_.Decision } | Format-Table Name, Kind, Permission, Broad, LastDecision -AutoSize
    ```

    Expected output, six open rows:

    ```text
    Name            Kind        Permission                                   Broad LastDecision
    ----            ----        ----------                                   ----- ------------
    Legacy Reports  Application unknown:a0000000-0000-4000-8000-0000000000ff False
    Mail Automation Application Mail.ReadWrite                               True
    vm-batch01      Application User.Read.All                                False Keep on 2026-07-15, an earlier quarter
    vm-batch01      AzureRole   Reader                                       False
    vm-batch01      AzureRole   Reader                                       True
    Mail Automation Delegated   User.Read                                    False
    ```

    vm-batch01's `User.Read.All` shows `Keep on 2026-07-15, an earlier quarter`, so it's open again.

6. **Read the plan:**

    ```powershell
    Get-Content "$Run\least-privilege\lp-plan.json" -Raw | ConvertFrom-Json | Select-Object -ExpandProperty actions | Format-Table Action, Name, Write
    ```

    Expected output, eleven actions:

    ```text
    Action             Name            Write
    ------             ----            -----
    HandedOff          Build Pipeline  False
    HandedOff          Deploy Bot      False
    HandedOff          id-deploy       False
    RemoveAppRole      HR Connector     True
    Kept               Vendor Portal   False
    RemoveAppRole      Mail Automation  True
    Kept               Mail Automation False
    AwaitOwnerDecision Mail Automation False
    RescopeByOwner     vm-batch01      False
    AwaitOwnerDecision vm-batch01      False
    NarrowGrant        Partner CRM      True
    ```

    Three write: `RemoveAppRole` for HR Connector and for Mail Automation, and `NarrowGrant` for Partner CRM.

7. **Dry-run the plan with its approved hash:**

    ```powershell
    $sha = (Get-FileHash "$Run\least-privilege\lp-plan.json" -Algorithm SHA256).Hash.ToLower()
    ./Invoke-NpiLeastPrivilegeAction.ps1 -Cloud gcc -PlanPath "$Run\least-privilege\lp-plan.json" -ApprovedSha256 $sha -FixturePath tests/fixtures/ch07/estate-ch07.json -OutputPath "$Run\lp-dryrun"
    ```

    Expected output:

    ```text
    DryRun: 3 WouldSend
      WouldSend RemoveAppRole DELETE https://graph.microsoft.com/v1.0/servicePrincipals/5b000000-0000-4000-8000-000000000010/appRoleAssignedTo/ar-10
      WouldSend RemoveAppRole DELETE https://graph.microsoft.com/v1.0/servicePrincipals/5b000000-0000-4000-8000-000000000010/appRoleAssignedTo/ar-01
      WouldSend NarrowGrant   PATCH  https://graph.microsoft.com/v1.0/oauth2PermissionGrants/og-01
    ```

    Two `DELETE` requests go through `5b000000-0000-4000-8000-000000000010`, Microsoft Graph's service principal, and one `PATCH` of `oauth2PermissionGrants/og-01`.

8. **Apply it to the fake, then try a hash nobody approved.** The refusal is an error; `try` and `catch` print its message and keep the window going:

    ```powershell
    ./Invoke-NpiLeastPrivilegeAction.ps1 -Cloud gcc -PlanPath "$Run\least-privilege\lp-plan.json" -ApprovedSha256 $sha -FixturePath tests/fixtures/ch07/estate-ch07.json -OutputPath "$Run\lp-apply" -Apply
    try { ./Invoke-NpiLeastPrivilegeAction.ps1 -Cloud gcc -PlanPath "$Run\least-privilege\lp-plan.json" -ApprovedSha256 ('0' * 64) -FixturePath tests/fixtures/ch07/estate-ch07.json -OutputPath "$Run\lp-x" } catch { $_.Exception.Message }
    ```

    Expected output:

    ```text
    Apply: 3 Sent
      Sent      RemoveAppRole DELETE https://graph.microsoft.com/v1.0/servicePrincipals/5b000000-0000-4000-8000-000000000010/appRoleAssignedTo/ar-10
      Sent      RemoveAppRole DELETE https://graph.microsoft.com/v1.0/servicePrincipals/5b000000-0000-4000-8000-000000000010/appRoleAssignedTo/ar-01
      Sent      NarrowGrant   PATCH  https://graph.microsoft.com/v1.0/oauth2PermissionGrants/og-01
    The plan's SHA-256 is fca44f9f423c5c3590bf1b90b36e13a8cc9c4565dc0fdb30c9d6ef4ce1a1a0f8, not the approved 0000000000000000000000000000000000000000000000000000000000000000; refusing to run a plan nobody reviewed.
    ```

9. **Run the tests:**

    ```powershell
    Invoke-Pester -Path tests
    ```

    It prints a line for each test file, with the time it took, then this last line:

    ```text
    Tests Passed: 567, Failed: 0, Skipped: 0, Inconclusive: 0, NotRun: 0
    ```

<!-- lab-setup:begin lab-1-close (generated by scripts/generate_labs.py from data/lab-setup.yml; not part of the reviewed page) -->

Nothing to clean up: the kit's folder is as you unzipped it, and this run's results stay in `$Run`. List every run you've made of this lab:

```powershell
Get-ChildItem C:\FMWLabs\results\non-person-identity-05-least-privilege\lab1 -Name
```

Expected output: one line per run, oldest first, the last one this run:

```text
<run>
```

<!-- lab-setup:end -->

## Exercise: Lab 2, your test tenant (5 minutes to read)

*Not run by the authors.* Follow the workbook's [Chapter 07, Lab 2](../../project-plans/developer-workbooks/non-person-identity/07-least-privilege-for-service-principals.md#lab-2-test-tenant). It has the exact commands.

<!-- labs:begin module-lab-2-commands (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-note #module-lab-2-commands collapse="false" title="The Lab 2 commands, against your test environment"}
Every command in [Chapter 07, Lab 2](../../project-plans/developer-workbooks/non-person-identity/07-least-privilege-for-service-principals.md#lab-2-test-tenant), in order, against your test environment, never production.

Replace each `<placeholder>` with your test environment's value.

The chapter's steps say what each command does and what to look for.

```powershell
# Step 1: Make a test grant to sweep
Connect-MgGraph -Environment Global -TenantId <tenant-id> -Scopes AppRoleAssignment.ReadWrite.All, Application.Read.All
$graph = Invoke-MgGraphRequest -Uri "https://graph.microsoft.com/v1.0/servicePrincipals(appId='00000003-0000-0000-c000-000000000000')?`$select=id,appId,appRoles"
foreach ($perm in 'Directory.ReadWrite.All', 'User.Read.All') {
    $role = $graph.appRoles | Where-Object value -eq $perm
    Invoke-MgGraphRequest -Method POST -Uri "https://graph.microsoft.com/v1.0/servicePrincipals/$($graph.id)/appRoleAssignedTo" -Body @{ principalId = '<test-sp-object-id>'; resourceId = $graph.id; appRoleId = $role.id }
}

# Step 1: Make a test grant to sweep
New-Item -ItemType Directory -Force <inputs> | Out-Null
foreach ($f in 'owner-decisions', 'permission-exceptions') { Get-Content tests/fixtures/ch07/inputs/$f.csv -TotalCount 1 | Set-Content <inputs>/$f.csv }
Set-Content <inputs>/azure-scopes.csv 'Scope', '/providers/Microsoft.Management/managementGroups/<management-group-id>', '/subscriptions/<subscription-id>'
Connect-MgGraph -Environment Global -TenantId <tenant-id> -ClientId <inventory-app-id> -CertificateThumbprint <inventory-thumbprint>
Connect-AzAccount -ServicePrincipal -Environment AzureCloud -Tenant <tenant-id> -ApplicationId <inventory-app-id> -CertificateThumbprint <inventory-thumbprint>
./Invoke-NpiInventory.ps1 -Cloud gcc -TenantId <tenant-id> -Domain <test-domain> -OutputPath out/inventory-test

# Step 2: Run the sweep
Connect-MgGraph -Environment Global -TenantId <tenant-id> -ClientId <app-id> -CertificateThumbprint <thumbprint>
Connect-AzAccount -ServicePrincipal -Environment AzureCloud -Tenant <tenant-id> -ApplicationId <app-id> -CertificateThumbprint <thumbprint>
./Invoke-NpiLeastPrivilege.ps1 -Cloud gcc -RegisterRun out/inventory-test -InputPath <inputs> -OutputPath out/lp-test
Get-Content out/lp-test/findings.json -Raw | ConvertFrom-Json | Format-Table Rule, Severity, Object -Wrap

# Step 3: Decide and review
$row = Import-Csv out/lp-test/owner-review.csv | Where-Object { $_.Name -eq '<test-app-name>' -and $_.Permission -eq 'Directory.ReadWrite.All' }
Add-Content <inputs>/owner-decisions.csv "$($row.Key),Remove,,,<owner-upn>,$(Get-Date -Format yyyy-MM-dd)"
./Invoke-NpiLeastPrivilege.ps1 -Cloud gcc -RegisterRun out/inventory-test -InputPath <inputs> -OutputPath out/lp-test

# Step 3: Decide and review
(Get-FileHash out/lp-test/lp-plan.json -Algorithm SHA256).Hash.ToLower()

# Step 4: Dry-run, then apply
Connect-MgGraph -Environment Global -TenantId <tenant-id> -Scopes Application.Read.All, AppRoleAssignment.ReadWrite.All, DelegatedPermissionGrant.ReadWrite.All, Directory.Read.All
./Invoke-NpiLeastPrivilegeAction.ps1 -Cloud gcc -PlanPath out/lp-test/lp-plan.json -ApprovedSha256 <sha> -OutputPath out/lp-test-dry
./Invoke-NpiLeastPrivilegeAction.ps1 -Cloud gcc -PlanPath out/lp-test/lp-plan.json -ApprovedSha256 <sha> -OutputPath out/lp-test-apply -Apply

# Step 4: Dry-run, then apply
$ura = (Invoke-MgGraphRequest -Uri https://graph.microsoft.com/v1.0/servicePrincipals/<test-sp-object-id>/appRoleAssignments).value | Where-Object appRoleId -eq ($graph.appRoles | Where-Object value -eq 'User.Read.All').id
Remove-MgServicePrincipalAppRoleAssignedTo -ServicePrincipalId <test-sp-object-id> -AppRoleAssignmentId $ura.id

# Step 5: Check the result
Connect-MgGraph -Environment Global -TenantId <tenant-id> -ClientId <app-id> -CertificateThumbprint <thumbprint>
Connect-AzAccount -ServicePrincipal -Environment AzureCloud -Tenant <tenant-id> -ApplicationId <app-id> -CertificateThumbprint <thumbprint>
./Invoke-NpiLeastPrivilege.ps1 -Cloud gcc -RegisterRun out/inventory-test -InputPath <inputs> -OutputPath out/lp-test-after
Import-Csv out/lp-test-after/owner-review.csv | Where-Object Name -eq '<test-app-name>' | Format-Table Kind, Permission, Decision
(Invoke-MgGraphRequest -Uri "https://graph.microsoft.com/v1.0/roleManagement/directory/roleAssignments?`$filter=principalId eq '<test-sp-object-id>'").value.Count

# Step 6: Back it out
Connect-MgGraph -Environment Global -TenantId <tenant-id> -Scopes AppRoleAssignment.ReadWrite.All, Application.Read.All
$role = $graph.appRoles | Where-Object value -eq 'Directory.ReadWrite.All'
Invoke-MgGraphRequest -Method POST -Uri "https://graph.microsoft.com/v1.0/servicePrincipals/$($graph.id)/appRoleAssignedTo" -Body @{ principalId = '<test-sp-object-id>'; resourceId = $graph.id; appRoleId = $role.id }

# Step 6: Back it out
$role = $graph.appRoles | Where-Object value -eq 'User.Read.All'
Invoke-MgGraphRequest -Method POST -Uri "https://graph.microsoft.com/v1.0/servicePrincipals/$($graph.id)/appRoleAssignedTo" -Body @{ principalId = '<test-sp-object-id>'; resourceId = $graph.id; appRoleId = $role.id }

# Step 6: Back it out
Remove-Item -Recurse -Force out/lp-test*
```
:::

<!-- labs:end -->

- **You need:** a test tenant in the worldwide or GCC cloud and a test subscription, never production; a test app registration and a test user-assigned managed identity; a reader app with `Application.Read.All`, `Directory.Read.All`, `RoleManagement.Read.Directory` and Reader; and a person with Privileged Role Administrator for the write.
- **What you do:** grant the test app `Directory.ReadWrite.All`, sweep it, record the owner's `Remove` decision, have a second person approve the plan's SHA-256, dry-run and apply it, and confirm on the next sweep and in the audit log that the grant is gone.
- **Back-out:** step 6 grants the removed permissions again with Learn's grant request, removes the test identity's role assignments, deletes the test identity and the test app registration, and deletes the `out` folders.

## Knowledge check (5 minutes)

1. Learn's review script would remove every delegated grant on an app. What does the example remove?
    a. The whole service principal
    b. Only the grants an owner decided to remove or narrow, through a plan whose SHA-256 a reviewer approved
    c. Every broad grant, without asking
    d. Nothing; it only reports
2. Deploy Bot holds `Application.ReadWrite.All` and a directory role. What does the sweep do with it?
    a. Raises NPI-LP-01 and plans a removal
    b. Hands it whole to the Privileged Access plan (NPI-LP-08), and leaves it out of the owner review
    c. Deletes the role assignment
    d. Skips it as an agent identity
3. HR Connector's `Sites.FullControl.All` is removed in the plan. Why is the removal safe to send?
    a. Its replacement, `Sites.Selected`, is already granted; a `Remove` that names a replacement waits until it is
    b. The exception is still current
    c. SharePoint ignores application permissions
    d. The app is deactivated first
4. Who sends the plan's writes in a live run?
    a. An unattended app holding `AppRoleAssignment.ReadWrite.All`
    b. A person, signed in with Privileged Role Administrator, in a delegated session
    c. The reader app from step 2
    d. Any application owner
5. vm-batch01's owner decided `Keep` on July 15. Why is its row open in the 2026-Q4 review?
    a. Only decisions dated this quarter count; earlier ones show as `LastDecision`
    b. `Keep` isn't a valid decision
    c. Managed identities can't be kept
    d. The register's hash changed

::: {.callout-tip collapse="true"}
## Check your answers
1. **b.** Remove the grant, never the app, and only after review. Taught in [The rule the code holds](../../project-plans/developer-workbooks/non-person-identity/07-least-privilege-for-service-principals.md#the-rule-the-code-holds) and the chapter's [Dangers](../../project-plans/developer-workbooks/non-person-identity/07-least-privilege-for-service-principals.md#dangers).
2. **b.** A directory role or an escalation permission hands the identity to the Privileged Access plan (A3.4). Taught in [The check](../../project-plans/developer-workbooks/non-person-identity/07-least-privilege-for-service-principals.md#the-check).
3. **a.** `AwaitReplacement` holds a removal until the replacement is granted, and the precheck checks it again. Taught in [The plan](../../project-plans/developer-workbooks/non-person-identity/07-least-privilege-for-service-principals.md#the-plan) and [Lab 1](../../project-plans/developer-workbooks/non-person-identity/07-least-privilege-for-service-principals.md#lab-1-fixtures-no-tenant), step 6.
4. **b.** The write permissions can grant authorization themselves, so the write path is a person's delegated session. Taught in [The separate write path](../../project-plans/developer-workbooks/non-person-identity/07-least-privilege-for-service-principals.md#the-separate-write-path).
5. **a.** Taught in [The quarterly owner review](../../project-plans/developer-workbooks/non-person-identity/07-least-privilege-for-service-principals.md#the-quarterly-owner-review).
:::

## Summary (2 minutes)

You swept 11 service principals and 20 grants, found the broad grants with no current exception, handed three privileged service principals to the Privileged Access plan, read the open rows of the quarter's owner review, and applied three approved changes to the fake. The write path refused a plan nobody reviewed.

**The evidence an ISSO keeps** for G4 from this module: `sweep.json`, `findings.json`, `pa-handoff.json`, `owner-review.csv`, `review-status.json`, `lp-plan.json` with its approved SHA-256, and the apply folder's `results.json` and `manifest.json`, dated. Before shipping, work through the chapter's [Checklist](../../project-plans/developer-workbooks/non-person-identity/07-least-privilege-for-service-principals.md#checklist).

**Next:** [Module 6: Conditional Access for workload identities](06-conditional-access.md).
