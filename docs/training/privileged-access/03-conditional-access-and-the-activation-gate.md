---
title: "Module 3: Conditional Access for administrators and the activation gate"
description: "Workbook Chapter 03 and the plan's A1.5, A2.3, A2.5 and A2.6: keep the administrator policies, the privileged authentication strength and authentication contexts c1 and c2 as reviewed JSON, check them before merge (PA-CA-01 to PA-CA-09, with the emergency exclusion), plan against the tenant, create every new policy report-only, and enforce only on purpose. About 55 minutes, with a lab on fixtures and a test tenant lab."
doc-type: training-module
research-status: draft
research-type: training module
research-book: "Book 04"
series-order: 3
review-status: approved
reviewed-sha256: 954c6e49cfad3f2d69a5417ed8efdbe175c6092f7a9a563de7ef5673adb13abe
last-reviewed: 2026-12-02
---
# Module 3: Conditional Access for administrators and the activation gate {.unnumbered}

*Part of the [Privileged Access learning path](index.md). Plan Phase 1, task A1.5, and Phase 2, tasks A2.3, A2.5 and A2.6. Workbook [Chapter 03](../../project-plans/developer-workbooks/privileged-access/03-conditional-access-for-administrators.md). About 55 minutes.*

**Watch:** the narrated deck for this module: [Deck](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/Training_PA_Module_3.pptx) · [▶ Watch](../../presentations/watch.html?v=Training_PA_Module_3_Narrated) (about 14 minutes, captions) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/Training_PA_Module_3_Narrated.mp4) · [Script](https://github.com/WhalerMike/modernization-workbook/blob/main/presentations/training-pa-module-3/Training_PA_Module_3_Narration_Script.md) · [Captions](https://github.com/WhalerMike/modernization-workbook/blob/main/presentations/training-pa-module-3/Training_PA_Module_3_Narrated.vtt).

![The module in one picture.](../../images/diagrams/training/art/tr-pa-03-opening.png){#fig-tr-pa-03-opening fig-alt="Prove It Is You. Then Prove It Again. Module 3. Once to sign in, and once to get power. Step 1, Sign in: With your card or a passkey. Step 2, On a good PC: That we manage. Step 3, Ask for the role: Show the card again. Step 4, Now you have it: For a short time. Turn the rule on before a role asks for it: A rule that only reports does not count."}

## Introduction (3 minutes)

An administrator should sign in with a phishing-resistant method, from a compliant device, on a trusted network. And at the moment they activate a privileged role, they should prove it again. That second proof is the activation gate: authentication context `c1` and its policy `PIM-Activation-c1`. PIM can require the context only after its policy exists and is On.

In this module you keep the administrator policies, the gate and the privileged authentication strength as files. You check them before they merge, plan what a run would change in the tenant, and see the code create every new policy report-only.

::: {.callout-important}
## The lockout check for this module
This is the first module that writes, so it is the first that could lock people out. Two guards stand between the files and the tenant:

- **PA-CA-01** fails any policy file that isn't disabled and doesn't exclude the emergency access exclusion group. Every file carries the exclusion whatever its state, except a named report-only instrument such as CA090, because a file is enforced by changing one word. *Design guidance.*
- **`-Apply` refuses to start** if the pre-merge check has a Finding, or if any policy it would write leaves out the emergency access exclusion group.

Before Lab 2 enforces anything, build Module 2's emergency accounts and confirm one can sign in. Register a phishing-resistant method for each test administrator first: Learn warns that enabling the policy first risks locking you out. The plan's A2.6 tests an emergency sign-in before and after each ring is enforced.
:::

**The federal requirement.** The policy files, the check and the plan are the evidence for the plan's tasks A1.5, A2.3, A2.5 and A2.6. They support NIST SP 800-53 IA-2(1), OMB M-22-09 and BOD 25-01's MS.AAD.3.6v1 (phishing-resistant MFA for administrators), AC-6(1) and AC-6(10) for the activation gate, and CM-3 for every change. The full table is the chapter's [Federal requirements and evidence](../../project-plans/developer-workbooks/privileged-access/03-conditional-access-for-administrators.md#federal-requirements-and-evidence).

| Requirement | KSI | Evidence |
|---|---|---|
| IA-2(1); OMB M-22-09; MS.AAD.3.6v1 | KSI-IAM-APM | The strength file and `CA003`, with PA-CA-06 and PA-CA-07 in the check's output |
| AC-6(1) and AC-6(10), a fresh proof at elevation | KSI-IAM-JIT | `PIM-Activation-c1.json`, `ProtectedActions-c2.json` and the contexts, with PA-CA-04, 05 and 08 |
| AC-2, the emergency accounts stay usable | KSI-IAM-JIT | PA-CA-01 in the pull request's check run |
| CM-3 and CM-3(2), the change reviewed and tested before it's made | KSI-CMT-LMC, KSI-CMT-RMV, KSI-CMT-VTD | The pre-merge check; `plan.json` and `requests.json` from the dry run |
| AC-6, least privilege for the identity that plans and the one that applies | KSI-IAM-ELP | Three read permissions; apply adds two write permissions and nothing else |

KSIs are FedRAMP 20x indicators for cloud service providers. The agency authorizes its own system and lines this evidence up with what its providers report against them; it doesn't report KSIs itself ([Book 00, Appendix B](../../books/b00-orientation/appendix-b-engagement-archetype.md)).

## Learning objectives (1 minute)

After this module, you'll be able to:

- explain the order Learn sets for an authentication context and its policy, and why report-only doesn't count;
- run the pre-merge check and say which rules are Learn's and which are the program's;
- explain how the code treats report-only policies and the emergency exclusion;
- read a plan: Create, Update, NoChange, Blocked, Held, Differs and NotInRepository;
- explain why every new policy is created report-only and why the code never deletes.

## Prerequisites (1 minute)

- [Module 2](02-emergency-access-first.md): the emergency accounts and their exclusion group.
- [Book 04, Chapter 07's Wave 2](../../books/b04-access/07-the-conditional-access-policy-library.md#wave-2-administrators): the administrator policies CA003, CA004, CA005, CA025 and CA027, plus CA026, which is in Wave 2 but isn't a file in the kit yet.

## Unit 1: The gate and its order (8 minutes)

Read the chapter's [The context the code depends on](../../project-plans/developer-workbooks/privileged-access/03-conditional-access-for-administrators.md#the-context-the-code-depends-on). Three pieces of Book 04 meet here: the Wave 2 administrator policies, the activation gate from [Chapter 08's Step 2](../../books/b04-access/08-pim-self-request-with-approval.md#step-2-build-the-authentication-context-and-its-policy), and the custom strength in [Appendix A](../../books/b04-access/appendix-a-conditional-access-templates.md#custom-authentication-strength).

Learn sets the order, and the chapter quotes it:

- Create and enable the Conditional Access policy for a context before you select that context in PIM.
- If no policy targets the context, PIM falls back to MFA, but not when the policy is off, report-only, or excludes the user.
- Don't scope the policy to both the context and a directory role: at activation the user doesn't hold the role yet.

So this chapter builds the gate and leaves it unselected. Module 4 selects `c1` only after this module's run shows `PIM-Activation-c1` is On.

![The activation this module's gate protects, from Book 04, Chapter 08: the administrator requests the role, completes a fresh authentication context, waits for an approver outside their tier, and holds the role only until the requested end time.](../../images/diagrams/b04-access/art/ch08-activation-sequence.png){#fig-ch08-activation-sequence fig-alt="A sequence diagram with four participants: an eligible administrator on a standard account and a PAW, Privileged Identity Management with the role's settings, Conditional Access with the authentication context policy, and an approver group outside the requester's tier. Step 1, the administrator asks PIM to activate the role, with a duration within the maximum, a justification and a ticket number. Step 2, PIM tells Conditional Access an authentication context is required. Step 3, Conditional Access requires a fresh phishing-resistant sign-in with sign-in frequency every time. Step 4, the administrator resubmits the request with the new claim. PIM marks the request pending approval. Step 5, PIM sends the approval request by email and in Approve requests. A green frame, approved within 24 hours: step 6, the approver approves with their own justification; step 7, the role is active until the requested end time; at expiry it returns to eligible with no action needed. An orange frame, denied or no decision in 24 hours: step 6, the approver denies with justification or the request expires; step 7, the role stays eligible and a new request is needed. A purple note across the bottom says every step lands in the Microsoft Entra audit log, which keeps 30 days, and diagnostic settings export it to the log workspace for the retention AU-11 requires."}

## Unit 2: The check, report-only and the plan (10 minutes)

Read three sections:

- [The pre-merge check](../../project-plans/developer-workbooks/privileged-access/03-conditional-access-for-administrators.md#the-pre-merge-check): PA-CA-01 to PA-CA-09. On the repository as merged, it passes with five Warn, which are rollout decisions, not mistakes.
- [Report-only policies and the emergency exclusion](../../project-plans/developer-workbooks/privileged-access/03-conditional-access-for-administrators.md#report-only-policies-and-the-emergency-exclusion): Learn doesn't require the exclusion on a report-only policy, and Book 04, Chapter 10's rule is stricter. The code keeps the exclusion on every file, except a named report-only instrument such as CA090, which is Info.
- [The plan, the dry run and the writes](../../project-plans/developer-workbooks/privileged-access/03-conditional-access-for-administrators.md#the-plan-the-dry-run-and-the-writes): the seven plan actions, and rollback by changing a file's state, never by deleting ([Book 04, Chapter 07](../../books/b04-access/07-the-conditional-access-policy-library.md#rollback)).

![Turn the policy on before a role depends on it.](../../images/diagrams/guides/art/pa-impl-check-before-roles.png){#fig-pa-impl-check-before-roles fig-alt="Turn the Check On Before You Use It: A switch in the wrong order does nothing. Step 1, Make the check: 'Sign in again, with a strong key' Step 2, Watch it for a week: It blocks nobody yet. Step 3, Turn it on: For real. Step 4, Now tell the roles to use it: Not before. Did you use it while it was still 'watch only'? Then nothing is checked, and nobody tells you. The check is a Conditional Access policy for an authentication context. PIM does not fall back to MFA when that policy is report-only."}

## Exercise: Lab 1, fixtures, no tenant (25 minutes)

This is the workbook's [Lab 1](../../project-plans/developer-workbooks/privileged-access/03-conditional-access-for-administrators.md#lab-1-fixtures-no-tenant).

<!-- labs:begin lab-1-commands (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-note #lab-1-commands collapse="false" title="Every command in Lab 1"}
Every command in this lab, in order. Each step below says what it does and what to look for.

```powershell
Set-Location C:\FMWLabs\privileged-access-code\privileged-access

$Run = "C:\FMWLabs\results\privileged-access-03-conditional-access-and-the-activation-gate\lab1\$(Get-Date -AsUTC -Format 'yyyy-MM-ddTHHmmssZ')"
New-Item -ItemType Directory -Path $Run -Force | Out-Null
$Run

# Step 1: Check Microsoft's template as published
Invoke-Pester -Path tests/ConditionalAccess.Tests.ps1 -FullNameFilter '*Get conditionalAccessTemplate*' -Output None -PassThru |
    Select-Object PassedCount, FailedCount

# Step 2: List the permissions each task needs
Import-Module ./powershell/PaConditionalAccess/PaConditionalAccess.psm1
(Get-PaCaRequiredPermission -Task ca-read).GraphPermissions -join ', '
(Get-PaCaRequiredPermission -Task ca-apply).GraphPermissions -join ', '

# Step 3: Run the pre-merge check on the repository's files
./Invoke-PaCaAdmin.ps1 -CheckOnly -MapPath tests/fixtures/ch03/tenant-map.json

# Step 4: Run the same check on Microsoft's template
$t = Read-PaCaTemplatePage -Path ../third_party/conditional-access-template-page/conditionalaccesstemplate-get.md
$repo = Read-PaCaRepository -Path ca-policies -MapPath tests/fixtures/ch03/tenant-map.json
Test-PaCaPolicyBody -Body (ConvertFrom-PaCaTemplate -Template $t) -Repository $repo | Format-Table Rule, Severity

# Step 5: Plan against the fictional tenant, sending nothing
./Invoke-PaCaAdmin.ps1 -Cloud gcc -MapPath tests/fixtures/ch03/tenant-map.json -FixturePath tests/fixtures/ch03/tenant.json -OutputPath "$Run\ca"
Get-Content "$Run\ca\plan.json" -Raw | ConvertFrom-Json | Format-Table Kind, Name, Action

# Step 6: Apply against the fake, three times
$fake = New-PaCaFixtureInvoker -Path tests/fixtures/ch03/tenant.json -Cloud gcc
$findings = Test-PaCaRepository -Repository $repo
foreach ($run in 1..3) {
    $client = New-PaCaClient -Cloud gcc -Invoke $fake.Invoke -Apply
    $plan = Get-PaCaPlan -Repository $repo -Tenant (Get-PaCaTenant -Client $client)
    $sent = @(Invoke-PaCaPlan -Client $client -Plan $plan -Findings $findings -EmergencyGroupId $repo.EmergencyGroupId | Where-Object Sent)
    "Run ${run}: $($sent.Count) sent"
}
($fake.Tenant.policies | Where-Object displayName -EQ 'PIM-Activation-c1').state

# Step 7: Run the tests, then list your runs
Invoke-Pester -Path tests

# Step 7: Run the tests, then list your runs
Get-ChildItem C:\FMWLabs\results\privileged-access-03-conditional-access-and-the-activation-gate\lab1 -Name
```

:::

<!-- labs:end -->

<!-- lab-setup:begin lab-1 (generated by scripts/generate_labs.py from data/lab-setup.yml; not part of the reviewed page) -->

Every step runs in PowerShell 7, so you can follow it top to bottom in one window (step 6 uses the `$repo` that step 4 loads). Open **PowerShell 7** from the Start menu, then go to the kit's folder, where you unzipped it under [Get the code](index.md#get-the-code):

```powershell
Set-Location C:\FMWLabs\privileged-access-code\privileged-access
```

Then make this run's results folder. Its name is the date and time you start, in UTC, so each run keeps its own results and running the lab again never overwrites them:

```powershell
$Run = "C:\FMWLabs\results\privileged-access-03-conditional-access-and-the-activation-gate\lab1\$(Get-Date -AsUTC -Format 'yyyy-MM-ddTHHmmssZ')"
New-Item -ItemType Directory -Path $Run -Force | Out-Null
$Run
```

Expected output, where `<run>` is your start time, such as `2026-11-25T143005Z`:

```text
C:\FMWLabs\results\privileged-access-03-conditional-access-and-the-activation-gate\lab1\<run>
```

The run's date is only the folder's name. The data's dates are the fixtures' own, and `-AsOf` where a step passes it; they stay the same, so every run's findings match this page. The results folder sits outside the kit, so unzipping a newer copy of the kit never touches it.

Prefer Git Bash? Go to the folder with `cd /c/FMWLabs/privileged-access-code/privileged-access`, then type `pwsh` to start PowerShell 7 and make the run folder there, as above: every step is a PowerShell command, and a `$Run` made in Git Bash wouldn't reach PowerShell. In a clone of the repository, use the `examples` folder of the same name.

<!-- lab-setup:end -->

1. **Check Microsoft's template as published:**

    ```powershell
    Invoke-Pester -Path tests/ConditionalAccess.Tests.ps1 -FullNameFilter '*Get conditionalAccessTemplate*' -Output None -PassThru |
        Select-Object PassedCount, FailedCount
    ```

    Expected output:

    ```text
    PassedCount FailedCount
    ----------- -----------
              7           0
    ```

2. **List the permissions each task needs:**

    ```powershell
    Import-Module ./powershell/PaConditionalAccess/PaConditionalAccess.psm1
    (Get-PaCaRequiredPermission -Task ca-read).GraphPermissions -join ', '
    (Get-PaCaRequiredPermission -Task ca-apply).GraphPermissions -join ', '
    ```

    Expected output:

    ```text
    AuthenticationContext.Read.All, Policy.Read.All, Policy.Read.AuthenticationMethod
    AuthenticationContext.Read.All, AuthenticationContext.ReadWrite.All, Policy.Read.All, Policy.Read.AuthenticationMethod, Policy.ReadWrite.ConditionalAccess
    ```

3. **Run the pre-merge check on the repository's files:**

    ```powershell
    ./Invoke-PaCaAdmin.ps1 -CheckOnly -MapPath tests/fixtures/ch03/tenant-map.json
    ```

    Expected output:

    ```text
    Pre-merge check: 0 Finding, 5 Warn, 0 Info
    ```

    A Finding would print its rule and file and exit with code 1, which fails the pipeline.

4. **Run the same check on Microsoft's template:**

    ```powershell
    $t = Read-PaCaTemplatePage -Path ../third_party/conditional-access-template-page/conditionalaccesstemplate-get.md
    $repo = Read-PaCaRepository -Path ca-policies -MapPath tests/fixtures/ch03/tenant-map.json
    Test-PaCaPolicyBody -Body (ConvertFrom-PaCaTemplate -Template $t) -Repository $repo | Format-Table Rule, Severity
    ```

    Expected output:

    ```text
    Rule     Severity
    ----     --------
    PA-CA-01 Finding
    PA-CA-03 Finding
    PA-CA-06 Warn
    PA-CA-07 Warn
    ```

    Microsoft's template has no emergency exclusion (PA-CA-01), display text in `excludeUsers` (PA-CA-03), plain MFA (PA-CA-06), and 12 of Learn's 14 roles missing (PA-CA-07).

5. **Plan against the fictional tenant, sending nothing:**

    ```powershell
    ./Invoke-PaCaAdmin.ps1 -Cloud gcc -MapPath tests/fixtures/ch03/tenant-map.json -FixturePath tests/fixtures/ch03/tenant.json -OutputPath "$Run\ca"
    Get-Content "$Run\ca\plan.json" -Raw | ConvertFrom-Json | Format-Table Kind, Name, Action
    ```

    Expected output:

    ```text
    Pre-merge check: 0 Finding, 5 Warn, 0 Info
    Plan: 3 Blocked, 4 Create, 1 NoChange, 1 NotInRepository, 2 Update
    Dry run: 6 request(s) written to requests.json, none sent; rerun with -Apply to send them
    Written to C:\FMWLabs\results\privileged-access-03-conditional-access-and-the-activation-gate\lab1\<run>\ca (manifest.json lists every request and file hash)

    Kind     Name                                             Action
    ----     ----                                             ------
    context  c1                                               Create
    context  c2                                               Update
    strength FMP-Privileged-SeparateDevice                    Create
    policy   CA003-Admins-RequirePhishResistantMFA            Blocked
    policy   CA004-Admins-RequireCompliantDevice              Update
    policy   CA005-Admins-BlockUntrustedLocations             NoChange
    policy   CA025-Admins-BlockNonPAW                         Create
    policy   CA027-AllUsers-AzureManagement-BlockNonOperators Create
    policy   PIM-Activation-c1                                Blocked
    policy   ProtectedActions-c2                              Blocked
    policy   CA001-AllUsers-BlockLegacyAuth                   NotInRepository
    ```

    CA003 and the two context policies are Blocked: the strength, and for the context policies `c1`, don't exist yet. CA001 is in the tenant but not in the files, so it's reported, never deleted.

6. **Apply against the fake, three times:**

    ```powershell
    $fake = New-PaCaFixtureInvoker -Path tests/fixtures/ch03/tenant.json -Cloud gcc
    $findings = Test-PaCaRepository -Repository $repo
    foreach ($run in 1..3) {
        $client = New-PaCaClient -Cloud gcc -Invoke $fake.Invoke -Apply
        $plan = Get-PaCaPlan -Repository $repo -Tenant (Get-PaCaTenant -Client $client)
        $sent = @(Invoke-PaCaPlan -Client $client -Plan $plan -Findings $findings -EmergencyGroupId $repo.EmergencyGroupId | Where-Object Sent)
        "Run ${run}: $($sent.Count) sent"
    }
    ($fake.Tenant.policies | Where-Object displayName -EQ 'PIM-Activation-c1').state
    ```

    Expected output:

    ```text
    Run 1: 6 sent
    Run 2: 3 sent
    Run 3: 0 sent
    enabledForReportingButNotEnforced
    ```

    The first run creates the contexts and the strength; the second the three policies that needed them, report-only; the third finds nothing to do. The gate is still report-only.

7. **Run the tests, then list your runs:**

    ```powershell
    Invoke-Pester -Path tests
    ```

    Expected output: a line for each of the nine test files with its run time, then `Tests completed in` and the time the run took, and last:

    ```text
    Tests Passed: 330, Failed: 0, Skipped: 0, Inconclusive: 0, NotRun: 0
    ```

    <!-- lab-setup:begin lab-1-close (generated by scripts/generate_labs.py from data/lab-setup.yml; not part of the reviewed page) -->

    Nothing to clean up: the kit's folder is as you unzipped it, and this run's results stay in `$Run`. List every run you've made of this lab:

    ```powershell
    Get-ChildItem C:\FMWLabs\results\privileged-access-03-conditional-access-and-the-activation-gate\lab1 -Name
    ```

    Expected output: one line per run, oldest first, the last one this run:

    ```text
    <run>
    ```

    <!-- lab-setup:end -->

## Exercise: Lab 2, your test tenant (5 minutes to read)

*Not run by this path's authors.* Follow the workbook's [Lab 2](../../project-plans/developer-workbooks/privileged-access/03-conditional-access-for-administrators.md#lab-2-test-tenant) in a test tenant in the worldwide or GCC cloud with Microsoft Entra ID P1, never production. Don't select `c1` in PIM in this lab; Module 4 does that.

<!-- labs:begin module-lab-2-commands (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-note #module-lab-2-commands collapse="false" title="The Lab 2 commands, against your test environment"}
Every command in [Lab 2](../../project-plans/developer-workbooks/privileged-access/03-conditional-access-for-administrators.md#lab-2-test-tenant), in order, against your test environment, never production.

Replace each `<placeholder>` with your test environment's value.

The chapter's steps say what each command does and what to look for.

```powershell
# Step 1: Write your map
$map = Get-Content tests/fixtures/ch03/tenant-map.json -Raw | ConvertFrom-Json
$map.'{group:CA-Exclude-EmergencyAccess}' = '<emergency-group-id>'
$map.'{group:CA-Persona-Admins}' = '<admins-group-id>'
$map.'{group:CA-Access-AzureOperators}' = '<azure-operators-group-id>'
$map.'{location:NL-TrustedNetworks}' = '<trusted-location-id>'
$map.'{aaguid:approved-key-model-1}' = '<key-model-1-aaguid>'
$map.'{aaguid:approved-key-model-2}' = '<key-model-2-aaguid>'
$map | ConvertTo-Json | Set-Content my-map.json

# Step 2: Register the app
Connect-MgGraph -Environment Global -TenantId <tenant-id> -Scopes 'Application.ReadWrite.All', 'AppRoleAssignment.ReadWrite.All' -NoWelcome
Import-Module ../lab-tools/powershell/FmwLabTools/FmwLabTools.psd1
New-FmwLabApp -Name 'pa-lab-ca-admin' -Permission 'AuthenticationContext.Read.All', 'Policy.Read.All', 'Policy.Read.AuthenticationMethod' | Format-List

# Step 3: Plan, sending nothing
Connect-MgGraph -Environment Global -TenantId <tenant-id> -ClientId <app-id> -CertificateThumbprint <thumbprint>
./Invoke-PaCaAdmin.ps1 -Cloud gcc -MapPath my-map.json -OutputPath out/ca-test -TenantId <tenant-id>

# Step 3: Plan, sending nothing
Get-Content out/ca-test/plan.json -Raw | ConvertFrom-Json | Format-Table Kind, Name, Action, @{ n = 'Changes'; e = { $_.Changes -join ', ' } }
Get-Content out/ca-test/requests.json

# Step 4: Apply, report-only
Connect-MgGraph -Environment Global -TenantId <tenant-id> -ClientId <app-id> -CertificateThumbprint <thumbprint>
./Invoke-PaCaAdmin.ps1 -Cloud gcc -MapPath my-map.json -OutputPath out/ca-test-apply1 -TenantId <tenant-id> -Apply
./Invoke-PaCaAdmin.ps1 -Cloud gcc -MapPath my-map.json -OutputPath out/ca-test-apply2 -TenantId <tenant-id> -Apply

# Step 5: Watch report-only
Connect-MgGraph -Environment Global -TenantId <tenant-id> -Scopes 'AuditLog.Read.All', 'Policy.Read.ConditionalAccess' -NoWelcome
$since = (Get-Date).ToUniversalTime().AddHours(-2).ToString('yyyy-MM-ddTHH:mm:ssZ')
foreach ($upn in '<test-admin-upn>', '<ea1-upn>') {
    $uri = "v1.0/auditLogs/signIns?`$filter=userPrincipalName eq '$upn' and createdDateTime ge $since"
    (Invoke-MgGraphRequest -Method GET -Uri $uri -Headers @{ Prefer = 'include-unknown-enum-members' }).value | ForEach-Object {
        $s = $_
        $s.appliedConditionalAccessPolicies | Where-Object { $_.result -like 'reportOnly*' } |
            ForEach-Object { [pscustomobject]@{ User = $upn; Time = $s.createdDateTime; Policy = $_.displayName; Result = $_.result } }
    } | Format-Table User, Time, Policy, Result
}

# Step 6: Enforce the gate alone
$f = 'ca-policies/policies/PIM-Activation-c1.json'
(Get-Content $f -Raw) -replace '"state":\s*"[^"]+"', '"state": "enabled"' | Set-Content $f -NoNewline
./Invoke-PaCaAdmin.ps1 -Cloud gcc -MapPath my-map.json -OutputPath out/ca-test-enforce -TenantId <tenant-id> -Apply -AllowEnforce

# Step 7: Back it out
$made = Get-Content out/ca-test/plan.json -Raw | ConvertFrom-Json | Where-Object { $_.Kind -eq 'policy' -and $_.Action -in 'Create', 'Blocked' } | ForEach-Object Name
foreach ($n in $made) { $f = "ca-policies/policies/$n.json"; (Get-Content $f -Raw) -replace '"state":\s*"[^"]+"', '"state": "disabled"' | Set-Content $f -NoNewline }
foreach ($f in 'ca-policies/contexts/c1.json', 'ca-policies/contexts/c2.json') { (Get-Content $f -Raw) -replace '"isAvailable":\s*true', '"isAvailable": false' | Set-Content $f -NoNewline }
./Invoke-PaCaAdmin.ps1 -Cloud gcc -MapPath my-map.json -OutputPath out/ca-test-backout -TenantId <tenant-id> -Apply

# Step 7: Back it out
Remove-Item -Recurse -Force out/ca-test*
```
:::

<!-- labs:end -->

- **What you do:** write your tenant's map, register a reader app, plan, apply twice report-only, watch report-only results in the sign-in log, then enforce the gate alone with `-AllowEnforce`.
- **Permissions:** the three read permissions from step 2; for the apply, `Policy.ReadWrite.ConditionalAccess` and `AuthenticationContext.ReadWrite.All` added, and nothing else.
- **Back-out:** step 7 sets each file the lab created to `disabled` and the contexts' `isAvailable` to false, then applies. Turning a policy off needs no `-AllowEnforce`, and nothing is deleted.

## Knowledge check (5 minutes)

1. `PIM-Activation-c1` is report-only, and PIM requires context `c1` on activation. What happens?
    a. The activation asks for the strength and a compliant device.
    b. PIM's MFA fallback doesn't trigger, because the policy is report-only; that's why the gate must be On first.
    c. PIM refuses every activation.
    d. Report-only policies are enforced for PIM.
2. Why must the activation policy not target both context `c1` and a directory role?
    a. Graph rejects the policy.
    b. At activation the user doesn't hold the role yet, so the policy wouldn't apply.
    c. It doubles the sign-in prompts.
    d. Roles can't be targeted by Conditional Access.
3. A new policy file is applied for the first time. What state does the code create it in?
    a. Enabled.
    b. Disabled.
    c. Report-only; enforcing is a separate change that needs `-AllowEnforce`.
    d. Whatever the tenant's default is.
4. A policy is in the tenant but not in the files. What does the plan do?
    a. Deletes it.
    b. Reports it as NotInRepository and never deletes it.
    c. Imports it into the files.
    d. Disables it.

::: {.callout-tip collapse="true"}
## Check your answers
1. **b.** Taught in [The context the code depends on](../../project-plans/developer-workbooks/privileged-access/03-conditional-access-for-administrators.md#the-context-the-code-depends-on).
2. **b.** Taught in the same section; PA-CA-05 in [The pre-merge check](../../project-plans/developer-workbooks/privileged-access/03-conditional-access-for-administrators.md#the-pre-merge-check) enforces it.
3. **c.** Taught in [The plan, the dry run and the writes](../../project-plans/developer-workbooks/privileged-access/03-conditional-access-for-administrators.md#the-plan-the-dry-run-and-the-writes), and seen in Lab 1, step 6.
4. **b.** Taught in [The plan, the dry run and the writes](../../project-plans/developer-workbooks/privileged-access/03-conditional-access-for-administrators.md#the-plan-the-dry-run-and-the-writes), and seen for CA001 in Lab 1, step 5.
:::

## Summary (2 minutes)

You checked the administrator policies and the activation gate before merge, saw Microsoft's own template fail the program's stricter rules, planned against a tenant, and applied three times until nothing was left to change, with the gate still report-only.

**The evidence an ISSO keeps:** the reviewed policy files and the pull request's check run; each run's `plan.json` and `requests.json` with its manifest; the Entra audit records of the creates; and the pull request that changed the gate's state to enabled. The full list is in the chapter's [Federal requirements and evidence](../../project-plans/developer-workbooks/privileged-access/03-conditional-access-for-administrators.md#federal-requirements-and-evidence); before the code ships, work through its [checklist](../../project-plans/developer-workbooks/privileged-access/03-conditional-access-for-administrators.md#checklist).

**Next:** [Module 4: PIM for Microsoft Entra roles as code](04-pim-for-entra-roles.md).
