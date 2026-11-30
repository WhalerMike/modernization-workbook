---
title: "Module 6: Conditional Access for workload identities"
description: "Gate G4 and workbook Chapter 08: hold CA015 and CA037 as reviewed files, scoped to Tier 1 single-tenant service principals by object ID, ring by ring; check them before merge and against the tenant; create every policy report-only; summarize the service principal sign-ins; and enforce a ring only with D-NP5, -AllowEnforce and the reviewed summary's hash. About 65 minutes, with a lab on fixtures and a test tenant lab."
doc-type: training-module
research-status: draft
research-type: training module
research-book: "Books 02, 04"
series-order: 6
review-status: approved
reviewed-sha256: ba1b6bf0538d580bdcd4aa0c4d8a1c68e2c87d1b4944bc734604866805684125
last-reviewed: 2026-11-26
---
# Module 6: Conditional Access for workload identities {.unnumbered}

*Part of the [Non-Person Identity learning path](index.md). Gate G4 Least privilege. Workbook [Chapter 08](../../project-plans/developer-workbooks/non-person-identity/08-conditional-access-for-workload-identities.md). About 65 minutes.*

**Watch:** the narrated deck for this module: [Deck](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.11.5/Training_NPI_Module_6.pptx) · [▶ Watch](../../presentations/watch.html?v=Training_NPI_Module_6_Narrated) (about 15 minutes, captions) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/Training_NPI_Module_6_Narrated.mp4) · [Script](https://github.com/WhalerMike/modernization-workbook/blob/main/presentations/training-npi-module-6/Training_NPI_Module_6_Narration_Script.md) · [Captions](https://github.com/WhalerMike/modernization-workbook/blob/main/presentations/training-npi-module-6/Training_NPI_Module_6_Narrated.vtt).

**Also:** the chapter's narrated tour, about 11 minutes: [▶ Watch](../../presentations/watch.html?v=DW_NPI_08_Workload_CA_Narrated).

## Introduction (3 minutes)

Conditional Access for workload identities is narrow. Block is the only grant control. It covers single-tenant service principals registered in your tenant, and nothing else: not Microsoft or SaaS apps, not multitenant apps, not managed identities. A policy assigned to a group that holds a service principal isn't enforced for it. And Workload ID Premium is needed to create or change these policies.

So the scope matters as much as the policy. In this module you hold the program's two policies, CA015 (location) and CA037 (high risk), as reviewed files, scoped by object ID ring by ring. Every policy is created report-only. A ring is enforced only after a person reviews its sign-ins, the CISO records decision D-NP5, and the change says `-AllowEnforce`.

**The federal requirement.** This is the Conditional Access part of Gate G4 (the guide's Step 4e). The guide's [Validate (G4 Least privilege)](../../books/guides/non-person-identity-implementation.md#step-4-cut-privilege) step names AC-6, AC-6(5) and IA-9, and the workbook chapter's [Federal requirements and evidence](../../project-plans/developer-workbooks/non-person-identity/08-conditional-access-for-workload-identities.md#federal-requirements-and-evidence) table has a row for every lab step.

| Requirement | KSI | Evidence |
|---|---|---|
| AC-3 Access Enforcement; IA-9 Service Identification and Authentication | KSI-IAM-ELP (AC-3); none cites IA-9 | The scope file; `findings.json`, NPI-WCA-01 to -09 |
| AC-6 Least Privilege; CM-5 Access Restrictions for Change | KSI-IAM-ELP, KSI-IAM-JIT (AC-6); KSI-CMT-RVP (CM-5) | The permissions for `wca-read`, `wca-signins` and `wca-apply` |
| CM-6 Configuration Settings; CM-3(2) Testing, Validation, and Documentation of Changes | KSI-SVC-ACM, KSI-MLA-EVC (CM-6); KSI-CMT-VTD (CM-3(2)) | The pre-merge check; the files in `workload-ca/` |
| AU-6 Audit Record Review; CA-7 Continuous Monitoring | KSI-MLA-RVL (AU-6); KSI-MLA-EVC (CA-7) | `signin-summary.json` and its SHA-256 |
| CM-4(2) Verification of Controls | KSI-CMT-VTD, KSI-CMT-LMC | The held, enforced and edited plans |
| SI-4 System Monitoring | KSI-IAM-SUS, KSI-MLA-RVL, KSI-SVC-EIS | `alert-rule.json` |

{{< include ../_ksi-explainer.md >}}

The guide's [Evidence](../../books/guides/non-person-identity-implementation.md#evidence) section explains both.

## Learning objectives (1 minute)

After this module, you'll be able to:

- state the four limits of Conditional Access for workload identities, and what covers the identities outside them;
- explain why each policy is rendered once per ring and always created report-only;
- run the pre-merge check, the tenant check and the plan, and read what each reports;
- read a sign-in summary and say whether a ring is ready for enforcement;
- show a ring held without `-AllowEnforce`, enforced with it, and held again with an edited summary.

## Prerequisites (1 minute)

- [Module 5](05-least-privilege.md): this module is the other half of Gate G4.
- [Module 1](01-inventory.md): the scope names service principals by the enterprise application's object ID, as the register records them.

## Unit 1: What the gate asks for (7 minutes)

Read the guide's [Step 4](../../books/guides/non-person-identity-implementation.md#step-4-cut-privilege), sub-steps 4d (custom security attributes and app filters, which waits for a tenant check in GCC, [WD-176](../../about/decision-register.md#wd-176)) and 4e (Conditional Access for workload identities, and its limits). Then read the guide's [licenses](../../books/guides/non-person-identity-implementation.md#licenses) table: Conditional Access for workload identities needs Workload ID Premium.

## Unit 2: The limits and the scope (10 minutes)

Read the workbook chapter in this order:

- [The context the code depends on](../../project-plans/developer-workbooks/non-person-identity/08-conditional-access-for-workload-identities.md#the-context-the-code-depends-on): Learn's limits, CA015 and CA037, and decisions D-NP4 and D-NP5.
- [The files](../../project-plans/developer-workbooks/non-person-identity/08-conditional-access-for-workload-identities.md#the-files): the scope file, and one policy per ring *(design guidance)*.
- [The pre-merge check](../../project-plans/developer-workbooks/non-person-identity/08-conditional-access-for-workload-identities.md#the-pre-merge-check): NPI-WCA-01 to -09.

## Unit 3: Plan, sign-ins and enforcement (10 minutes)

- [The plan, the dry run and the writes](../../project-plans/developer-workbooks/non-person-identity/08-conditional-access-for-workload-identities.md#the-plan-the-dry-run-and-the-writes): Create, Update, NoChange, Blocked, Held and NotInRepository. The code has no delete.
- [Enforcement, ring by ring](../../project-plans/developer-workbooks/non-person-identity/08-conditional-access-for-workload-identities.md#enforcement-ring-by-ring): the five conditions.
- [The sign-in reader](../../project-plans/developer-workbooks/non-person-identity/08-conditional-access-for-workload-identities.md#the-sign-in-reader): the beta filter, the header for report-only results, and the four statuses.
- [Least privilege](../../project-plans/developer-workbooks/non-person-identity/08-conditional-access-for-workload-identities.md#least-privilege): three tasks, three sets of permissions.

![A workload identity Conditional Access policy reaches only single-tenant service principals assigned directly, blocks on location or service principal risk, and is enforced only after report-only, a sign-in review and the CISO's decision.](../../images/diagrams/guides/svg/npi-workload-conditional-access.svg){#fig-npi-workload-conditional-access fig-alt="A diagram in three bands. The top band is a slate frame labeled Who a workload identity policy can target. It holds three boxes. A red box, Not covered: managed identity, governed by role assignments and access reviews. A blue box in the middle, In scope: single-tenant service principal, registered in this tenant and assigned directly, not through a group. A red box, Not covered: Microsoft, SaaS and multitenant apps. Two blue arrows run from the in-scope box down to two blue boxes. Condition, Location: block outside the networks it runs from (CA015). Condition, Service principal risk: block at high risk from ID Protection (CA037). A line of text below them reads: Block is the only grant control. Creating or changing these policies needs Workload ID Premium. The bottom band is four numbered boxes joined by arrows, left to right. 1, Report-only (amber): every policy is created this way. 2, Sign-in review (violet): service principal sign-ins, at least 14 days. 3, CISO decision (amber): D-NP5, enforce, extend, or enforce with exclusions. 4, Enforce (green): ring by ring, each after the one before."}

## Exercise: Lab 1, fixtures, no tenant (25 minutes)

This is the workbook's [Chapter 08, Lab 1](../../project-plans/developer-workbooks/non-person-identity/08-conditional-access-for-workload-identities.md#lab-1-fixtures-no-tenant), which explains each result. The tenant is fictional, and its egress ranges are documentation ranges.

<!-- labs:begin lab-1-commands (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-note #lab-1-commands collapse="false" title="Every command in Lab 1"}
Every command in this lab, in order. Each step below says what it does and what to look for.

```powershell
Set-Location C:\FMWLabs\non-person-identity-code\non-person-identity

$Run = "C:\FMWLabs\results\non-person-identity-06-conditional-access\lab1\$(Get-Date -AsUTC -Format 'yyyy-MM-ddTHHmmssZ')"
New-Item -ItemType Directory -Path $Run -Force | Out-Null
$Run

# Step 1: Check Learn's sample and page as published
Invoke-Pester -Path tests/NpiWorkloadCa.Tests.ps1 -FullNameFilter '*(Learn), run as published*' -Output None -PassThru |
    Select-Object PassedCount, FailedCount, NotRunCount

# Step 2: List what each task needs
Import-Module ./powershell/NpiWorkloadCa/NpiWorkloadCa.psm1
foreach ($t in 'wca-read', 'wca-signins', 'wca-apply') { "$t : " + ((Get-NpiWcaRequiredPermission -Task $t).GraphPermissions -join ', ') }

# Step 3: Run the pre-merge check on the files and the fixture scope
./Invoke-NpiWorkloadCa.ps1 -Mode Check -ScopePath tests/fixtures/ch08/scope.json -AsOf 2026-10-30T12:00:00
"Succeeded: $?"

# Step 4: Run the same check on Learn's sample
Test-NpiWcaPolicyBody -Body (Read-NpiWcaLearnSample -Path ../third_party/entra-workload-identity-ca-page/workload-identity.md) -EgressName NL-WorkloadEgress -Name learn-sample |
    Format-Table Rule, Severity

# Step 5: Check the scope against the fictional tenant and plan, sending nothing
./Invoke-NpiWorkloadCa.ps1 -Mode Plan -Cloud gcc -ScopePath tests/fixtures/ch08/scope.json -FixturePath tests/fixtures/ch08/tenant.json -OutputPath "$Run\wca"
Get-Content "$Run\wca\plan.json" -Raw | ConvertFrom-Json | Format-Table Kind, Name, Action

# Step 6: Read the service principal sign-ins and summarize them
./Invoke-NpiWorkloadCa.ps1 -Mode SignIns -Cloud gcc -ScopePath tests/fixtures/ch08/scope.json -FixturePath tests/fixtures/ch08/tenant.json -From 2026-10-12 -To 2026-10-30T12:00:00 -OutputPath "$Run\wca-signins"

# Step 7: Apply against the fake, twice
$scope = Read-NpiWcaScope -Path tests/fixtures/ch08/scope.json
$repo = Read-NpiWcaRepository
$asOf = [datetime]'2026-10-30T12:00:00'
$fake = New-NpiWcaFixtureInvoker -Path tests/fixtures/ch08/tenant.json -Cloud gcc
$findings = @(Test-NpiWcaRepository -Repository $repo -Scope $scope -AsOf $asOf)
foreach ($pass in 1..2) {
    $client = New-NpiWcaClient -Cloud gcc -Task wca-apply -Invoke $fake.Invoke
    $plan = Get-NpiWcaPlan -Repository $repo -Scope $scope -Tenant (Get-NpiWcaTenant -Client $client) -Enforcement (Get-NpiWcaEnforcement -Scope $scope) -AsOf $asOf
    $sent = @(Invoke-NpiWcaPlan -Client $client -Plan $plan -Findings $findings | Where-Object Sent)
    "Run ${pass}: $($sent.Count) sent"
}
$fake.Tenant.policies | Where-Object { $_.displayName -like 'CA0*' } | ForEach-Object { '{0,-50} {1}' -f $_.displayName, $_.state }

# Step 8: Try to enforce Ring 1, without and with -AllowEnforce
$sha = (Get-FileHash "$Run\wca-signins\signin-summary.json" -Algorithm SHA256).Hash.ToLower()
$s = Get-Content tests/fixtures/ch08/scope.json -Raw | ConvertFrom-Json -AsHashtable
$s.enforcement = @{ decision = @{ id = 'D-NP5'; outcome = 'Enforce'; decidedBy = 'CISO'; decidedOn = '2026-10-30' }
                    rings = @(@{ ring = 'Ring1'; enforce = $true; signInReview = $sha; reviewedBy = 'ISSO'; reviewedOn = '2026-10-30' }); exclusions = @() }
$s | ConvertTo-Json -Depth 10 | Set-Content "$Run\scope-ring1.json"
./Invoke-NpiWorkloadCa.ps1 -Mode Plan -Cloud gcc -ScopePath "$Run\scope-ring1.json" -FixturePath tests/fixtures/ch08/tenant.json -OutputPath "$Run\wca-held"
./Invoke-NpiWorkloadCa.ps1 -Mode Plan -Cloud gcc -ScopePath "$Run\scope-ring1.json" -FixturePath tests/fixtures/ch08/tenant.json -OutputPath "$Run\wca-enforce" -AllowEnforce -SignInSummaryPath "$Run\wca-signins\signin-summary.json"

# Step 8: Try to enforce Ring 1, without and with -AllowEnforce
Copy-Item "$Run\wca-signins\signin-summary.json" "$Run\signin-summary-edited.json"
Add-Content "$Run\signin-summary-edited.json" ' ' -NoNewline
./Invoke-NpiWorkloadCa.ps1 -Mode Plan -Cloud gcc -ScopePath "$Run\scope-ring1.json" -FixturePath tests/fixtures/ch08/tenant.json -OutputPath "$Run\wca-edited" -AllowEnforce -SignInSummaryPath "$Run\signin-summary-edited.json"

# Step 9: Read the alert definition
(Get-Content "$Run\wca\alert-rule.json" -Raw | ConvertFrom-Json).query

# Step 10: Run the tests
Invoke-Pester -Path tests

# After the steps
Get-ChildItem C:\FMWLabs\results\non-person-identity-06-conditional-access\lab1 -Name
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
$Run = "C:\FMWLabs\results\non-person-identity-06-conditional-access\lab1\$(Get-Date -AsUTC -Format 'yyyy-MM-ddTHHmmssZ')"
New-Item -ItemType Directory -Path $Run -Force | Out-Null
$Run
```

Expected output, where `<run>` is your start time, such as `2026-11-25T143005Z`:

```text
C:\FMWLabs\results\non-person-identity-06-conditional-access\lab1\<run>
```

The run's date is only the folder's name. The data's dates are the fixtures' own, which stay the same, so every run's results match this page. The results folder sits outside the kit, so unzipping a newer copy of the kit never touches it.

Prefer Git Bash? Go to the folder with `cd /c/FMWLabs/non-person-identity-code/non-person-identity`, then type `pwsh` to start PowerShell 7 and make the run folder there, as above: every step is a PowerShell command, and a `$Run` made in Git Bash wouldn't reach PowerShell. In a clone of the repository, use the `examples` folder of the same name.

<!-- lab-setup:end -->

1. **Check Learn's sample and page as published:**

    ```powershell
    Invoke-Pester -Path tests/NpiWorkloadCa.Tests.ps1 -FullNameFilter '*(Learn), run as published*' -Output None -PassThru |
        Select-Object PassedCount, FailedCount, NotRunCount
    ```

    Expected output:

    ```text
    PassedCount FailedCount NotRunCount
    ----------- ----------- -----------
              9           0          39
    ```

2. **List what each task needs:**

    ```powershell
    Import-Module ./powershell/NpiWorkloadCa/NpiWorkloadCa.psm1
    foreach ($t in 'wca-read', 'wca-signins', 'wca-apply') { "$t : " + ((Get-NpiWcaRequiredPermission -Task $t).GraphPermissions -join ', ') }
    ```

    Expected output:

    ```text
    wca-read : Application.Read.All, Policy.Read.All
    wca-signins : AuditLog.Read.All, Policy.Read.ConditionalAccess
    wca-apply : Application.Read.All, Policy.Read.All, Policy.ReadWrite.ConditionalAccess
    ```

3. **Run the pre-merge check on the files and the fixture scope.** `-AsOf` fixes the date the check evaluates the scope's dates against, so your output matches this page; `$?` says whether the script succeeded:

    ```powershell
    ./Invoke-NpiWorkloadCa.ps1 -Mode Check -ScopePath tests/fixtures/ch08/scope.json -AsOf 2026-10-30T12:00:00
    "Succeeded: $?"
    ```

    Expected output:

    ```text
    Pre-merge check: 0 Finding, 0 Warn, 0 Info
    Succeeded: True
    ```

    With no Finding the script exits with code 0. A Finding exits with code 1 and fails the pipeline.

4. **Run the same check on Learn's sample:**

    ```powershell
    Test-NpiWcaPolicyBody -Body (Read-NpiWcaLearnSample -Path ../third_party/entra-workload-identity-ca-page/workload-identity.md) -EgressName NL-WorkloadEgress -Name learn-sample |
        Format-Table Rule, Severity
    ```

    Expected output, five Findings:

    ```text
    Rule       Severity
    ----       --------
    NPI-WCA-01 Finding
    NPI-WCA-01 Finding
    NPI-WCA-07 Finding
    NPI-WCA-07 Finding
    NPI-WCA-08 Finding
    ```

5. **Check the scope against the fictional tenant and plan, sending nothing:**

    ```powershell
    ./Invoke-NpiWorkloadCa.ps1 -Mode Plan -Cloud gcc -ScopePath tests/fixtures/ch08/scope.json -FixturePath tests/fixtures/ch08/tenant.json -OutputPath "$Run\wca"
    Get-Content "$Run\wca\plan.json" -Raw | ConvertFrom-Json | Format-Table Kind, Name, Action
    ```

    Expected output:

    ```text
    Checks: 0 Finding, 0 Warn, 2 Info
    Plan: 3 Create, 1 NoChange, 1 NotInRepository, 1 Update
    Dry run: 4 request(s) written to requests.json, none sent; rerun with -Apply to send them

    Kind     Name                                                  Action
    ----     ----                                                  ------
    location NL-WorkloadEgress                                     Update
    policy   CA015-ServiceAccounts-LocationRestriction-Ring1       NoChange
    policy   CA037-WorkloadIdentities-HighRisk-Block-Ring1         Create
    policy   CA015-ServiceAccounts-LocationRestriction-Ring2       Create
    policy   CA037-WorkloadIdentities-HighRisk-Block-Ring2         Create
    policy   Workloads - block outside office (made in the portal) NotInRepository
    ```

    The portal-made policy is `NotInRepository`: reported and left alone. The two Info are Legacy Reports and Build Pipeline, eligible but not Tier 1.

6. **Read the service principal sign-ins and summarize them:**

    ```powershell
    ./Invoke-NpiWorkloadCa.ps1 -Mode SignIns -Cloud gcc -ScopePath tests/fixtures/ch08/scope.json -FixturePath tests/fixtures/ch08/tenant.json -From 2026-10-12 -To 2026-10-30T12:00:00 -OutputPath "$Run\wca-signins"
    ```

    Expected output:

    ```text
    Service principal sign-ins 2026-10-12T00:00:00Z to 2026-10-30T12:00:00Z (18 days): 6 read
    Ring1: ready for enforcement
      Mail Automation  Clear        sign-ins 1
      Payroll Export   Clear        sign-ins 2
    Ring2: not ready
      Deploy Bot       WouldBlock   sign-ins 2; outside the egress ranges: 203.0.113.7
      HR Connector     NoSignIns    sign-ins 0
    Summary SHA-256: da391f12869037f18d222c223d38990565bd37b3bf115cb8d70617e44d6dc26b
    ```

7. **Apply against the fake, twice:**

    ```powershell
    $scope = Read-NpiWcaScope -Path tests/fixtures/ch08/scope.json
    $repo = Read-NpiWcaRepository
    $asOf = [datetime]'2026-10-30T12:00:00'
    $fake = New-NpiWcaFixtureInvoker -Path tests/fixtures/ch08/tenant.json -Cloud gcc
    $findings = @(Test-NpiWcaRepository -Repository $repo -Scope $scope -AsOf $asOf)
    foreach ($pass in 1..2) {
        $client = New-NpiWcaClient -Cloud gcc -Task wca-apply -Invoke $fake.Invoke
        $plan = Get-NpiWcaPlan -Repository $repo -Scope $scope -Tenant (Get-NpiWcaTenant -Client $client) -Enforcement (Get-NpiWcaEnforcement -Scope $scope) -AsOf $asOf
        $sent = @(Invoke-NpiWcaPlan -Client $client -Plan $plan -Findings $findings | Where-Object Sent)
        "Run ${pass}: $($sent.Count) sent"
    }
    $fake.Tenant.policies | Where-Object { $_.displayName -like 'CA0*' } | ForEach-Object { '{0,-50} {1}' -f $_.displayName, $_.state }
    ```

    Expected output:

    ```text
    Run 1: 4 sent
    Run 2: 0 sent
    CA001-AllUsers-BlockLegacyAuthentication           enabled
    CA015-ServiceAccounts-LocationRestriction-Ring1    enabledForReportingButNotEnforced
    CA037-WorkloadIdentities-HighRisk-Block-Ring1      enabledForReportingButNotEnforced
    CA015-ServiceAccounts-LocationRestriction-Ring2    enabledForReportingButNotEnforced
    CA037-WorkloadIdentities-HighRisk-Block-Ring2      enabledForReportingButNotEnforced
    ```

    Every CA015 and CA037 policy is `enabledForReportingButNotEnforced`. CA001, a user policy, stays `enabled` and untouched.

8. **Try to enforce Ring 1, without and with `-AllowEnforce`:**

    ```powershell
    $sha = (Get-FileHash "$Run\wca-signins\signin-summary.json" -Algorithm SHA256).Hash.ToLower()
    $s = Get-Content tests/fixtures/ch08/scope.json -Raw | ConvertFrom-Json -AsHashtable
    $s.enforcement = @{ decision = @{ id = 'D-NP5'; outcome = 'Enforce'; decidedBy = 'CISO'; decidedOn = '2026-10-30' }
                        rings = @(@{ ring = 'Ring1'; enforce = $true; signInReview = $sha; reviewedBy = 'ISSO'; reviewedOn = '2026-10-30' }); exclusions = @() }
    $s | ConvertTo-Json -Depth 10 | Set-Content "$Run\scope-ring1.json"
    ./Invoke-NpiWorkloadCa.ps1 -Mode Plan -Cloud gcc -ScopePath "$Run\scope-ring1.json" -FixturePath tests/fixtures/ch08/tenant.json -OutputPath "$Run\wca-held"
    ./Invoke-NpiWorkloadCa.ps1 -Mode Plan -Cloud gcc -ScopePath "$Run\scope-ring1.json" -FixturePath tests/fixtures/ch08/tenant.json -OutputPath "$Run\wca-enforce" -AllowEnforce -SignInSummaryPath "$Run\wca-signins\signin-summary.json"
    ```

    Expected output:

    ```text
    Checks: 0 Finding, 0 Warn, 2 Info
    Plan: 3 Create, 1 Held, 1 NotInRepository, 1 Update
    Dry run: 4 request(s) written to requests.json, none sent; rerun with -Apply to send them
    Checks: 0 Finding, 0 Warn, 2 Info
    Plan: 3 Create, 1 NotInRepository, 2 Update
    Dry run: 5 request(s) written to requests.json, none sent; rerun with -Apply to send them
    ```

    Without `-AllowEnforce` Ring 1 is `Held`; with it, CA015-Ring1 goes from report-only to enabled. Now change one byte of the summary and plan again:

    ```powershell
    Copy-Item "$Run\wca-signins\signin-summary.json" "$Run\signin-summary-edited.json"
    Add-Content "$Run\signin-summary-edited.json" ' ' -NoNewline
    ./Invoke-NpiWorkloadCa.ps1 -Mode Plan -Cloud gcc -ScopePath "$Run\scope-ring1.json" -FixturePath tests/fixtures/ch08/tenant.json -OutputPath "$Run\wca-edited" -AllowEnforce -SignInSummaryPath "$Run\signin-summary-edited.json"
    ```

    Expected output:

    ```text
    Checks: 0 Finding, 0 Warn, 2 Info
    Plan: 3 Create, 1 Held, 1 NotInRepository, 1 Update
    Dry run: 4 request(s) written to requests.json, none sent; rerun with -Apply to send them
    ```

    Ring 1 is held again: the edited summary's SHA-256 isn't the one the reviewer recorded.

9. **Read the alert definition:**

    ```powershell
    (Get-Content "$Run\wca\alert-rule.json" -Raw | ConvertFrom-Json).query
    ```

    Expected output:

    ```text
    AADServicePrincipalSignInLogs
    | where tostring(ResultType) == "53003"
    | where ServicePrincipalId in ("5b000000-0000-4000-8000-000000000001", "5b000000-0000-4000-8000-000000000002", "5b000000-0000-4000-8000-000000000006", "5b000000-0000-4000-8000-000000000007")
    | project TimeGenerated, ServicePrincipalId, AppId, IPAddress, ResultType, ConditionalAccessPolicies
    ```

    A query over `AADServicePrincipalSignInLogs` for `tostring(ResultType) == "53003"` and the four in-scope object IDs.

10. **Run the tests:**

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
Get-ChildItem C:\FMWLabs\results\non-person-identity-06-conditional-access\lab1 -Name
```

Expected output: one line per run, oldest first, the last one this run:

```text
<run>
```

<!-- lab-setup:end -->

## Exercise: Lab 2, your test tenant (5 minutes to read)

*Not run by the authors.* Follow the workbook's [Chapter 08, Lab 2](../../project-plans/developer-workbooks/non-person-identity/08-conditional-access-for-workload-identities.md#lab-2-test-tenant). It has the exact commands.

<!-- labs:begin module-lab-2-commands (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-note #module-lab-2-commands collapse="false" title="The Lab 2 commands, against your test environment"}
Every command in [Chapter 08, Lab 2](../../project-plans/developer-workbooks/non-person-identity/08-conditional-access-for-workload-identities.md#lab-2-test-tenant), in order, against your test environment, never production.

Replace each `<placeholder>` with your test environment's value.

The chapter's steps say what each command does and what to look for.

```powershell
# Step 1: Write the scope
$s = Get-Content tests/fixtures/ch08/scope.json -Raw | ConvertFrom-Json -AsHashtable
$s.tenantId = '<tenant-id>'
$s.inScope = @(@{ objectId = '<test-app-sp-object-id>'; appId = '<test-app-client-id>'; name = '<test-app-name>'; tier = 'Tier1'; servicePrincipalType = 'Application'; signInAudience = 'AzureADMyOrg'; ring = 'Ring1'; record = '<record>' })
$s.egress.ranges = @('<egress-ip>/32')
$s.licensing = @{ decision = 'D-NP4'; outcome = '<d-np4-outcome>'; decidedBy = '<decided-by>'; decidedOn = '<decided-on>' }
$s.microsoftOwnerTenantIds = @('<microsoft-owner-tenant-id>')
$s.outOfScope = @()

# Step 1: Write the scope
$s.outOfScope += @{ objectId = '<object-id>'; name = '<name>'; class = '<class>'; control = '<control>'; reviewedBy = '<reviewed-by>'; reviewedOn = '<reviewed-on>' }

# Step 1: Write the scope
$s | ConvertTo-Json -Depth 10 | Set-Content my-scope.json

# Step 2: Register the reading app
Connect-MgGraph -Environment Global -TenantId <tenant-id> -Scopes Application.ReadWrite.All, AppRoleAssignment.ReadWrite.All -NoWelcome
$cert = New-SelfSignedCertificate -Subject 'CN=<reading-app-name>' -CertStoreLocation Cert:\CurrentUser\My -KeyExportPolicy NonExportable -KeySpec Signature -KeyLength 2048 -KeyAlgorithm RSA -HashAlgorithm SHA256 -NotAfter (Get-Date).AddDays(90)
$app = New-MgApplication -BodyParameter @{ displayName = '<reading-app-name>'; signInAudience = 'AzureADMyOrg' }
Update-MgApplication -ApplicationId $app.Id -BodyParameter @{ keyCredentials = @(@{ type = 'AsymmetricX509Cert'; usage = 'Verify'; key = [Convert]::ToBase64String($cert.RawData); displayName = 'CN=<reading-app-name>' }) }
$sp = New-MgServicePrincipal -BodyParameter @{ appId = $app.AppId }
$graph = Get-MgServicePrincipal -Filter "appId eq '00000003-0000-0000-c000-000000000000'"
foreach ($p in 'Application.Read.All', 'Policy.Read.All') {
    $role = $graph.AppRoles | Where-Object { $_.Value -eq $p -and $_.AllowedMemberTypes -contains 'Application' }
    New-MgServicePrincipalAppRoleAssignedTo -ServicePrincipalId $graph.Id -BodyParameter @{ principalId = $sp.Id; resourceId = $graph.Id; appRoleId = $role.Id } | Out-Null
}
[pscustomobject]@{ AppId = $app.AppId; Thumbprint = $cert.Thumbprint }
Get-MgServicePrincipalAppRoleAssignment -ServicePrincipalId $sp.Id | ForEach-Object { $id = $_.AppRoleId; ($graph.AppRoles | Where-Object Id -eq $id).Value }

# Step 3: Plan, sending nothing
Connect-MgGraph -Environment Global -TenantId <tenant-id> -ClientId <app-id> -CertificateThumbprint <thumbprint>
./Invoke-NpiWorkloadCa.ps1 -Mode Check -ScopePath my-scope.json
./Invoke-NpiWorkloadCa.ps1 -Mode Plan -Cloud gcc -ScopePath my-scope.json -OutputPath out/wca-test

# Step 3: Plan, sending nothing
Get-Content out/wca-test/plan.json -Raw | ConvertFrom-Json | Format-Table Kind, Name, Action
Get-Content out/wca-test/requests.json -Raw

# Step 4: Apply, report-only
$planSha = (Get-Content out/wca-test/manifest.json -Raw | ConvertFrom-Json).files.'plan.json'

# Step 4: Apply, report-only
Disconnect-MgGraph
Connect-MgGraph -Environment Global -TenantId <tenant-id> -Scopes Policy.Read.All,Policy.ReadWrite.ConditionalAccess,Application.Read.All
./Invoke-NpiWorkloadCa.ps1 -Mode Plan -Cloud gcc -ScopePath my-scope.json -OutputPath out/wca-test-apply -Apply -ApprovedPlanSha256 $planSha
./Invoke-NpiWorkloadCa.ps1 -Mode Plan -Cloud gcc -ScopePath my-scope.json -OutputPath out/wca-test-dry2
$planSha2 = (Get-Content out/wca-test-dry2/manifest.json -Raw | ConvertFrom-Json).files.'plan.json'
./Invoke-NpiWorkloadCa.ps1 -Mode Plan -Cloud gcc -ScopePath my-scope.json -OutputPath out/wca-test-apply2 -Apply -ApprovedPlanSha256 $planSha2

# Step 5: Generate sign-ins and read them
Connect-MgGraph -Environment Global -TenantId <tenant-id> -ClientId <test-app-client-id> -CertificateThumbprint <test-app-thumbprint>
Disconnect-MgGraph

# Step 5: Generate sign-ins and read them
Connect-MgGraph -Environment Global -TenantId <tenant-id> -ClientId <signins-app-id> -CertificateThumbprint <signins-thumbprint>
./Invoke-NpiWorkloadCa.ps1 -Mode SignIns -Cloud gcc -ScopePath my-scope.json -From <from> -To <to> -OutputPath out/wca-test-signins

# Step 6: Enforce Ring 1 in a separate change
Connect-MgGraph -Environment Global -TenantId <tenant-id> -ClientId <signins-app-id> -CertificateThumbprint <signins-thumbprint>
./Invoke-NpiWorkloadCa.ps1 -Mode SignIns -Cloud gcc -ScopePath my-scope.json -From <enforce-from> -To <enforce-to> -OutputPath out/wca-test-signins-14d
$sha = (Get-FileHash out/wca-test-signins-14d/signin-summary.json -Algorithm SHA256).Hash.ToLower()
$s = Get-Content my-scope.json -Raw | ConvertFrom-Json -AsHashtable
$s.enforcement = @{ decision = @{ id = 'D-NP5'; outcome = 'Enforce'; decidedBy = '<d-np5-decided-by>'; decidedOn = '<d-np5-decided-on>' }
                    rings = @(@{ ring = 'Ring1'; enforce = $true; signInReview = $sha; reviewedBy = '<reviewer>'; reviewedOn = '<reviewed-on-n5>' }); exclusions = @() }
$s | ConvertTo-Json -Depth 10 | Set-Content my-scope.json

# Step 6: Enforce Ring 1 in a separate change
Connect-MgGraph -Environment Global -TenantId <tenant-id> -Scopes Policy.Read.All,Policy.ReadWrite.ConditionalAccess,Application.Read.All
./Invoke-NpiWorkloadCa.ps1 -Mode Plan -Cloud gcc -ScopePath my-scope.json -OutputPath out/wca-test-enforce-dry -AllowEnforce -SignInSummaryPath out/wca-test-signins-14d/signin-summary.json
$planSha = (Get-Content out/wca-test-enforce-dry/manifest.json -Raw | ConvertFrom-Json).files.'plan.json'
./Invoke-NpiWorkloadCa.ps1 -Mode Plan -Cloud gcc -ScopePath my-scope.json -OutputPath out/wca-test-enforce -Apply -AllowEnforce -SignInSummaryPath out/wca-test-signins-14d/signin-summary.json -ApprovedPlanSha256 $planSha
./Invoke-NpiWorkloadCa.ps1 -Mode Plan -Cloud gcc -ScopePath my-scope.json -OutputPath out/wca-test-enforce2-dry -AllowEnforce -SignInSummaryPath out/wca-test-signins-14d/signin-summary.json
$planSha2 = (Get-Content out/wca-test-enforce2-dry/manifest.json -Raw | ConvertFrom-Json).files.'plan.json'
./Invoke-NpiWorkloadCa.ps1 -Mode Plan -Cloud gcc -ScopePath my-scope.json -OutputPath out/wca-test-enforce2 -Apply -AllowEnforce -SignInSummaryPath out/wca-test-signins-14d/signin-summary.json -ApprovedPlanSha256 $planSha2

# Step 6: Enforce Ring 1 in a separate change
Connect-MgGraph -Environment Global -TenantId <tenant-id> -ClientId <test-app-client-id> -CertificateThumbprint <test-app-thumbprint>

# Step 7: Back it out
$s = Get-Content my-scope.json -Raw | ConvertFrom-Json -AsHashtable
$s.enforcement.rings = @()
$s | ConvertTo-Json -Depth 10 | Set-Content my-scope.json
./Invoke-NpiWorkloadCa.ps1 -Mode Plan -Cloud gcc -ScopePath my-scope.json -OutputPath out/wca-test-backout-dry
$planSha = (Get-Content out/wca-test-backout-dry/manifest.json -Raw | ConvertFrom-Json).files.'plan.json'
./Invoke-NpiWorkloadCa.ps1 -Mode Plan -Cloud gcc -ScopePath my-scope.json -OutputPath out/wca-test-backout -Apply -ApprovedPlanSha256 $planSha

# Step 7: Back it out
Remove-Item -Recurse -Force out/wca-test*
Remove-Item my-scope.json
```
:::

<!-- labs:end -->

- **You need:** a test tenant in the worldwide or GCC cloud, never production, with a Workload ID Premium trial or license; one test app registration with a certificate; and a host whose public egress address you know.
- **What you do:** write a scope with the test app's enterprise application object ID in Ring 1, plan with a reader app, apply report-only, generate sign-ins from inside and outside the egress range, then, in a separate change after at least 14 days with the ring `Clear`, enforce Ring 1 and see a token from outside the range blocked.
- **Back-out:** step 7 removes Ring 1 from the enforcement record and applies, so both policies return to report-only. Then you turn them off or delete them by hand (the code never deletes), delete the named location, remove `Policy.ReadWrite.ConditionalAccess`, delete the apps and their certificates, and delete the `out` folders.

## Knowledge check (5 minutes)

1. A policy is assigned to a group that contains a Tier 1 service principal. What happens?
    a. It's enforced for every member of the group
    b. It isn't enforced for the service principal; it has to be assigned directly, by the enterprise application's object ID
    c. It's enforced only in report-only mode
    d. It applies to managed identities in the group too
2. How are managed identities governed, since this Conditional Access doesn't cover them?
    a. Through a group-assigned policy
    b. Through their role assignments and access reviews, recorded as out of scope with the control that covers them
    c. Through CA037
    d. They aren't governed
3. A new CA037 policy is created on the same run that enforces its ring. What state is it created in?
    a. Enabled
    b. Report-only; it turns on in the next run
    c. Off
    d. Deleted
4. Which of these is *not* one of the conditions for enforcing a ring?
    a. A D-NP5 record that marks the ring
    b. `-AllowEnforce` on the run
    c. A sign-in summary whose SHA-256 the ring's record cites, showing the ring ready
    d. Deleting the portal-made policy that isn't in the repository
5. Ring 2 is `not ready`. Why?
    a. Deploy Bot signed in from `203.0.113.7`, outside the egress ranges, so it's `WouldBlock`
    b. Ring 2 has no policies
    c. Ring 2's principals are managed identities
    d. The window is under 14 days

::: {.callout-tip collapse="true"}
## Check your answers
1. **b.** Learn: assign directly. Taught in [The context the code depends on](../../project-plans/developer-workbooks/non-person-identity/08-conditional-access-for-workload-identities.md#the-context-the-code-depends-on) and the guide's [Step 4](../../books/guides/non-person-identity-implementation.md#step-4-cut-privilege).
2. **b.** Taught in the guide's [Step 4](../../books/guides/non-person-identity-implementation.md#step-4-cut-privilege) (4e) and the chapter's [pre-merge check](../../project-plans/developer-workbooks/non-person-identity/08-conditional-access-for-workload-identities.md#the-pre-merge-check), NPI-WCA-06.
3. **b.** Taught in [Enforcement, ring by ring](../../project-plans/developer-workbooks/non-person-identity/08-conditional-access-for-workload-identities.md#enforcement-ring-by-ring).
4. **d.** A policy not in the repository is reported and never deleted. Taught in [The plan, the dry run and the writes](../../project-plans/developer-workbooks/non-person-identity/08-conditional-access-for-workload-identities.md#the-plan-the-dry-run-and-the-writes) and [Enforcement, ring by ring](../../project-plans/developer-workbooks/non-person-identity/08-conditional-access-for-workload-identities.md#enforcement-ring-by-ring).
5. **a.** A ring is ready only when every principal is `Clear`. Taught in [The sign-in reader](../../project-plans/developer-workbooks/non-person-identity/08-conditional-access-for-workload-identities.md#the-sign-in-reader) and [Lab 1](../../project-plans/developer-workbooks/non-person-identity/08-conditional-access-for-workload-identities.md#lab-1-fixtures-no-tenant), step 6.
:::

## Summary (2 minutes)

You checked the policy files and failed Learn's sample against the same rules, planned against a fictional tenant, created every policy report-only, summarized the service principal sign-ins, and saw a ring enforced only with D-NP5, `-AllowEnforce` and the reviewed summary, and held again when the summary changed.

**The evidence an ISSO keeps** for the Conditional Access part of G4: the scope file, the pre-merge check, `findings.json`, `plan.json` and `requests.json`, `signin-summary.json` with the hash the D-NP5 record cites, `alert-rule.json` and each run's `manifest.json`, dated. Before shipping, work through the chapter's [Checklist](../../project-plans/developer-workbooks/non-person-identity/08-conditional-access-for-workload-identities.md#checklist).

**Next:** [Module 7: Convert to managed identities and federation](07-federation-and-managed-identities.md).
