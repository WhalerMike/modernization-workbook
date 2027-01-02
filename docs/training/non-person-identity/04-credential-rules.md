---
title: "Module 4: Set the credential rules"
description: "Gate G3 and workbook Chapter 04: hold the tenant's app management policy as reviewed JSON (no new secrets, certificates capped at 180 days, the app instance property lock), compare it with the tenant into a plan that never loosens a restriction, and plan certificate rotation through Key Vault with an owner's approval and an overlap. About 65 minutes, with a lab on fixtures and a test tenant lab."
doc-type: training-module
research-status: draft
research-type: training module
research-book: "Books 04, 17"
series-order: 4
review-status: approved
reviewed-sha256: 2721696fdc006eafea050ed49b7c18aee4131d4e7379967fd72a8dd0089c802e
last-reviewed: 2027-01-01
---
# Module 4: Set the credential rules {.unnumbered}

*Part of the [Non-Person Identity learning path](index.md). Gate G3 Credential rules. Workbook [Chapter 04](../../project-plans/developer-workbooks/non-person-identity/04-app-management-policies-and-certificate-rotation.md). About 65 minutes.*

**Watch:** the narrated deck for this module: [Deck](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/Training_NPI_Module_4.pptx) · [▶ Watch](../../presentations/watch.html?v=Training_NPI_Module_4_Narrated) (about 14 minutes, captions) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/Training_NPI_Module_4_Narrated.mp4) · [Script](https://github.com/WhalerMike/modernization-workbook/blob/main/presentations/training-npi-module-4/Training_NPI_Module_4_Narration_Script.md) · [Captions](https://github.com/WhalerMike/modernization-workbook/blob/main/presentations/training-npi-module-4/Training_NPI_Module_4_Narrated.vtt).

**Also:** the chapter's narrated tour, about 11 minutes: [▶ Watch](../../presentations/watch.html?v=DW_NPI_04_App_Policy_Rotation_Narrated).

![The module in one picture.](../../images/diagrams/training/art/tr-npi-04-opening.png){#fig-tr-npi-04-opening fig-alt="Set the Rules for Keys: Module 4. The tenant can say no for you. Step 1, Read the rules we have: Do not loosen any. Step 2, Block new passwords: For new apps. Step 3, Limit new certificates: 180 days at most. Step 4, Plan each renewal: With the owner. Apps that already have a password keep working: The rule stops new ones. You still have to replace the old ones."}

## Introduction (3 minutes)

The program's credential rules are short: no long-lived secrets; managed identities first, then federated credentials, then certificates; every certificate in a vault and on a rotation calendar. The tenant can enforce part of that itself, with an application management policy that blocks new secrets and caps new certificates at 180 days.

The rest needs code. Key Vault can renew a certificate, but Entra ID renews nothing on the app registration. In this module you compare the policy with the tenant, and you plan a rotation from renewal to removal, each write approved by its hash.

**The federal requirement.** Gate G3 supports NIST SP 800-53 IA-5(2), SC-12 and SC-17, and CISA SCuBA MS.AAD.5.5v1 to 5.7v1. The gate's output is evidence for these controls; your organization still sets their parameters, policy and procedures, and the assessor decides whether each is satisfied. Those three SCuBA policies are SHOULD policies, not BOD 25-01 required configurations. The guide's [Validate (G3 Credential rules)](../../books/guides/non-person-identity-implementation.md#step-3-set-the-credential-rules) step names them, and the workbook chapter's [Federal requirements and evidence](../../project-plans/developer-workbooks/non-person-identity/04-app-management-policies-and-certificate-rotation.md#federal-requirements-and-evidence) table has a row for every lab step.

| Requirement | KSI | Evidence |
|---|---|---|
| CM-6 Configuration Settings; SCuBA MS.AAD.5.5v1, 5.6v1 and 5.7v1 | KSI-SVC-ACM, KSI-MLA-EVC | `default-policy-before.json`, `policy-diff.json`; `config/app-management-policy.json` |
| IA-5 Authenticator Management | KSI-IAM-SNU | `policy-findings.json`, NPI-POL-01 to -06 |
| IA-5(2); SC-12; SC-17 | KSI-SVC-ASM, KSI-IAM-SNU | `rotation-plan.json`; `certificate-bindings.csv`; `rotation-findings.json`, NPI-ROT-01 to -07 |
| CM-3 Configuration Change Control; CM-5 Access Restrictions for Change | KSI-CMT-LMC, KSI-CMT-RVP; KSI-IAM-JIT | Each plan's approved SHA-256; `results.json` and `manifest.json` in each dry-run and apply folder |
| AC-6 Least Privilege | KSI-IAM-ELP, KSI-IAM-JIT | `Get-NpiCh04RequiredPermission` for each task |

KSIs are FedRAMP 20x indicators for cloud service providers. The agency lines this evidence up with what its providers report against them; it doesn't report KSIs itself. Which file supports which indicator is the program's mapping *(design guidance)*, and the SCuBA rows are mapped through CM-6.

## Learning objectives (1 minute)

After this module, you'll be able to:

- describe the tenant default policy and an app management policy, and how an exception overrides the default;
- explain why the policy plan never drops or loosens a restriction the tenant already holds;
- name the steps of a rotation, from the owner's approval to removing the old certificate;
- run both plans on the fixtures, dry-run them, and see the write path refuse a hash nobody approved.

## Prerequisites (1 minute)

- [Module 1](01-inventory.md): both plans read its register.
- [Module 3](03-decide-the-target.md): secrets aren't rotated, they're replaced by the target Module 3 decides.

## Unit 1: The rules in the guide (8 minutes)

Read the guide's [Step 3](../../books/guides/non-person-identity-implementation.md#step-3-set-the-credential-rules), all eight steps. Note three of them: the effective date that binds new registrations while old ones are fixed later; the two rotation numbers, 365 days for existing workloads and 180 days for new ones; and closing the loop between vault and directory, because a renewed certificate in Key Vault doesn't change the app registration.

## Unit 2: The policy and the rotation as code (15 minutes)

Read the workbook chapter in this order:

- [The rules the code holds](../../project-plans/developer-workbooks/non-person-identity/04-app-management-policies-and-certificate-rotation.md#the-rules-the-code-holds): the two kinds of policy, the program's policy *(design guidance)*, the app instance property lock, licensing and rotation.
- [The policy: read, compare, plan](../../project-plans/developer-workbooks/non-person-identity/04-app-management-policies-and-certificate-rotation.md#the-policy-read-compare-plan): `Add`, `Change`, `KeepStricter`, `KeepExisting`, and NPI-POL-01 to -06.
- [Rotation: the plan](../../project-plans/developer-workbooks/non-person-identity/04-app-management-policies-and-certificate-rotation.md#rotation-the-plan): each step, and NPI-ROT-01 to -07.
- [The separate write path](../../project-plans/developer-workbooks/non-person-identity/04-app-management-policies-and-certificate-rotation.md#the-separate-write-path): the bodies it allows, and the prechecks before each write.

![A workload identity uses a managed identity where it runs on Azure or an Arc-enabled server, federation where its platform issues trusted tokens, and otherwise a vaulted certificate; new client secrets are blocked. The agent version is Book 17, Chapter 06's credential order.](../../images/diagrams/guides/art/npi-impl-key-order.png){#fig-workload-credential-order fig-alt="Which Key Should It Use? Start at the top. Go down only if you must. No key at all: A managed identity. The platform takes care of it. A promise from another platform: A federated credential. Still no key to store. A certificate: In a vault, 180 days at most, with a date to renew it. A password (client secret): Only with a yes from two offices. Six months at most. In AWS and Oracle Cloud, it is the same idea: Use the platform's own ID. Saved keys are the exception. The two offices are the identity governance office and the CISO. 180 days is the workbook's recommended cap for new certificates."}

## Exercise: Lab 1, fixtures, no tenant (25 minutes)

This is the workbook's [Chapter 04, Lab 1](../../project-plans/developer-workbooks/non-person-identity/04-app-management-policies-and-certificate-rotation.md#lab-1-fixtures-no-tenant), which explains each result. The tenant and its key vault are fictional. Step 1 makes Chapter 01's register; the chapter's step 1 is this module's step 2, and so on.

<!-- labs:begin lab-1-commands (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-note #lab-1-commands collapse="false" title="Every command in Lab 1"}
Every command in this lab, in order. Each step below says what it does and what to look for.

```powershell
Set-Location C:\FMWLabs\non-person-identity-code\non-person-identity

$Run = "C:\FMWLabs\results\non-person-identity-04-credential-rules\lab1\$(Get-Date -AsUTC -Format 'yyyy-MM-ddTHHmmssZ')"
New-Item -ItemType Directory -Path $Run -Force | Out-Null
$Run

# Step 1: Make Chapter 01's register
./Invoke-NpiInventory.ps1 -Cloud gcc -FixturePath tests/fixtures/estate.json -OutputPath "$Run\inventory"

# Step 2: Send Microsoft's samples to the fakes
Import-Module ../lab-tools/powershell/FmwLabTools/FmwLabTools.psd1
Invoke-FmwLabTest -Path tests/NpiCredentialPolicy.Tests.ps1 -FullNameFilter '*Microsoft*samples*'

# Step 3: List what each task needs
Import-Module ./powershell/NpiCredentialPolicy/NpiCredentialPolicy.psm1
foreach ($t in 'app-policy', 'policy-apply', 'rotation', 'rotation-apply') { $p = Get-NpiCh04RequiredPermission -Task $t; "$t : " + (($p.GraphPermissions + $p.AzureRoles) -join ', ') }

# Step 4: Compare the policy and build its plan
./Invoke-NpiCredentialPolicy.ps1 -Cloud gcc -RegisterRun "$Run\inventory" -FixturePath tests/fixtures/ch04/tenant.json -OutputPath "$Run\policy"

# Step 5: Read the diff
Get-Content "$Run\policy\policy-diff.json" -Raw | ConvertFrom-Json | Format-Table Scope, RestrictionType, Change, Desired

# Step 6: Dry-run the policy plan with its approved hash, apply it to the fake, then try a hash nobody approved
$sha = (Get-FileHash "$Run\policy\policy-plan.json" -Algorithm SHA256).Hash.ToLower()
./Invoke-NpiCredentialAction.ps1 -Cloud gcc -PlanPath "$Run\policy\policy-plan.json" -ApprovedSha256 $sha -FixturePath tests/fixtures/ch04/tenant.json -OutputPath "$Run\policy-dryrun"
./Invoke-NpiCredentialAction.ps1 -Cloud gcc -PlanPath "$Run\policy\policy-plan.json" -ApprovedSha256 $sha -FixturePath tests/fixtures/ch04/tenant.json -OutputPath "$Run\policy-apply" -Apply
try { ./Invoke-NpiCredentialAction.ps1 -Cloud gcc -PlanPath "$Run\policy\policy-plan.json" -ApprovedSha256 ('0' * 64) -FixturePath tests/fixtures/ch04/tenant.json -OutputPath "$Run\policy-x" } catch { $_.Exception.Message }

# Step 7: Build the rotation plan
./Invoke-NpiRotation.ps1 -Cloud gcc -RegisterRun "$Run\inventory" -InputPath tests/fixtures/ch04/inputs -FixturePath tests/fixtures/ch04/tenant.json -OutputPath "$Run\rotation"

# Step 8: Read the plan
(Get-Content "$Run\rotation\rotation-plan.json" -Raw | ConvertFrom-Json).actions | Format-Table Action, Name, Write

# Step 9: Dry-run the rotation, then apply it to the fake
$sha = (Get-FileHash "$Run\rotation\rotation-plan.json" -Algorithm SHA256).Hash.ToLower()
./Invoke-NpiCredentialAction.ps1 -Cloud gcc -PlanPath "$Run\rotation\rotation-plan.json" -ApprovedSha256 $sha -FixturePath tests/fixtures/ch04/tenant.json -OutputPath "$Run\rotation-dryrun"
./Invoke-NpiCredentialAction.ps1 -Cloud gcc -PlanPath "$Run\rotation\rotation-plan.json" -ApprovedSha256 $sha -FixturePath tests/fixtures/ch04/tenant.json -OutputPath "$Run\rotation-apply" -Apply

# Step 10: Run the tests
Invoke-Pester -Path tests

# After the steps
Get-ChildItem C:\FMWLabs\results\non-person-identity-04-credential-rules\lab1 -Name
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
$Run = "C:\FMWLabs\results\non-person-identity-04-credential-rules\lab1\$(Get-Date -AsUTC -Format 'yyyy-MM-ddTHHmmssZ')"
New-Item -ItemType Directory -Path $Run -Force | Out-Null
$Run
```

Expected output, where `<run>` is your start time, such as `2026-11-25T143005Z`:

```text
C:\FMWLabs\results\non-person-identity-04-credential-rules\lab1\<run>
```

The run's date is only the folder's name. The data's dates are the fixtures' own, which stay the same, so every run's results match this page. The results folder sits outside the kit, so unzipping a newer copy of the kit never touches it.

Prefer Git Bash? Go to the folder with `cd /c/FMWLabs/non-person-identity-code/non-person-identity`, then type `pwsh` to start PowerShell 7 and make the run folder there, as above: every step is a PowerShell command, and a `$Run` made in Git Bash wouldn't reach PowerShell. In a clone of the repository, use the `examples` folder of the same name.

<!-- lab-setup:end -->

1. **Make Chapter 01's register:**

    ```powershell
    ./Invoke-NpiInventory.ps1 -Cloud gcc -FixturePath tests/fixtures/estate.json -OutputPath "$Run\inventory"
    ```

    Expected output, the three lines of Module 1's step 3:

    ```text
    Register: 35 identities (AD 15, Entra 20); risk HIGH 8, LOW 19, MEDIUM 8
    Findings: 8 Finding, 11 Warn, 3 Info; 3 handed to the Data Platform plan
    Written to C:\FMWLabs\results\non-person-identity-04-credential-rules\lab1\<run>\inventory (manifest.json: tenant c0ffee00-0000-4000-8000-000000000001, every request, a SHA-256 per file)
    ```

2. **Send Microsoft's samples to the fakes:**

    ```powershell
    Import-Module ../lab-tools/powershell/FmwLabTools/FmwLabTools.psd1
    Invoke-FmwLabTest -Path tests/NpiCredentialPolicy.Tests.ps1 -FullNameFilter '*Microsoft*samples*'
    ```

    Expected output:

    ```text
    PassedCount FailedCount NotRunCount
    ----------- ----------- -----------
             19           0          32
    ```

    The 32 not run are the code's own tests.

3. **List what each task needs:**

    ```powershell
    Import-Module ./powershell/NpiCredentialPolicy/NpiCredentialPolicy.psm1
    foreach ($t in 'app-policy', 'policy-apply', 'rotation', 'rotation-apply') { $p = Get-NpiCh04RequiredPermission -Task $t; "$t : " + (($p.GraphPermissions + $p.AzureRoles) -join ', ') }
    ```

    Expected output:

    ```text
    app-policy : Application.Read.All, Policy.Read.All
    policy-apply : Application.Read.All, Application.ReadWrite.All, Policy.Read.All, Policy.ReadWrite.ApplicationConfiguration
    rotation : Application.Read.All, User.Read.All, Key Vault Reader
    rotation-apply : Application.Read.All, Application.ReadWrite.All, Key Vault Certificates Officer, Key Vault Reader
    ```

4. **Compare the policy and build its plan:**

    ```powershell
    ./Invoke-NpiCredentialPolicy.ps1 -Cloud gcc -RegisterRun "$Run\inventory" -FixturePath tests/fixtures/ch04/tenant.json -OutputPath "$Run\policy"
    ```

    Expected output:

    ```text
    Policy: tenant default disabled; 1 app management policies; 7 app registrations
    Diff: 6 Add, 1 Change, 1 KeepExisting
    Findings: 12 Finding, 1 Warn, 1 Info
    Policy plan: 10 actions, 8 of them writes (1 AssignAppPolicy, 1 CreateAppPolicy, 5 LockApp, 1 PatchDefaultPolicy); nothing sent
    Plan SHA-256: 2d4c419a05b7792470e59a5969f94f1b6452cba079a47595336c4d451cbfa809
    ```

5. **Read the diff:**

    ```powershell
    Get-Content "$Run\policy\policy-diff.json" -Raw | ConvertFrom-Json | Format-Table Scope, RestrictionType, Change, Desired
    ```

    Expected output, eight rows:

    ```text
    Scope                        RestrictionType        Change       Desired
    -----                        ---------------        ------       -------
    policy                       isEnabled              Change       true
    applicationRestrictions      passwordAddition       Add          enabled for apps created after 2026-11-15
    applicationRestrictions      symmetricKeyAddition   Add          enabled for apps created after 2026-11-15
    applicationRestrictions      customPasswordAddition KeepExisting (not in the reviewed file)
    applicationRestrictions      asymmetricKeyLifetime  Add          enabled P180D for apps created after 2026-11-15
    servicePrincipalRestrictions passwordAddition       Add          enabled for apps created after 2026-11-15
    servicePrincipalRestrictions symmetricKeyAddition   Add          enabled for apps created after 2026-11-15
    servicePrincipalRestrictions asymmetricKeyLifetime  Add          enabled P180D for apps created after 2026-11-15
    ```

    `passwordAddition`, `symmetricKeyAddition` and `asymmetricKeyLifetime` (`P180D`) are added on both application and service principal objects, for apps created after 2026-11-15. The tenant's own `customPasswordAddition` is `KeepExisting`: it stays in the PATCH body.

6. **Dry-run the policy plan with its approved hash, apply it to the fake, then try a hash nobody approved.** The refusal is an error; `try` and `catch` print its message and keep the window going:

    ```powershell
    $sha = (Get-FileHash "$Run\policy\policy-plan.json" -Algorithm SHA256).Hash.ToLower()
    ./Invoke-NpiCredentialAction.ps1 -Cloud gcc -PlanPath "$Run\policy\policy-plan.json" -ApprovedSha256 $sha -FixturePath tests/fixtures/ch04/tenant.json -OutputPath "$Run\policy-dryrun"
    ./Invoke-NpiCredentialAction.ps1 -Cloud gcc -PlanPath "$Run\policy\policy-plan.json" -ApprovedSha256 $sha -FixturePath tests/fixtures/ch04/tenant.json -OutputPath "$Run\policy-apply" -Apply
    try { ./Invoke-NpiCredentialAction.ps1 -Cloud gcc -PlanPath "$Run\policy\policy-plan.json" -ApprovedSha256 ('0' * 64) -FixturePath tests/fixtures/ch04/tenant.json -OutputPath "$Run\policy-x" } catch { $_.Exception.Message }
    ```

    Expected output:

    ```text
    DryRun: 8 WouldSend
      WouldSend PatchDefaultPolicy   PATCH https://graph.microsoft.com/v1.0/policies/defaultAppManagementPolicy
      WouldSend CreateAppPolicy      POST  https://graph.microsoft.com/v1.0/policies/appManagementPolicies
      WouldSend AssignAppPolicy      POST  https://graph.microsoft.com/v1.0/applications/0a000000-0000-4000-8000-000000000006/appManagementPolicies/$ref
      WouldSend LockApp              PATCH https://graph.microsoft.com/v1.0/applications/0a000000-0000-4000-8000-000000000001
      WouldSend LockApp              PATCH https://graph.microsoft.com/v1.0/applications/0a000000-0000-4000-8000-000000000003
      WouldSend LockApp              PATCH https://graph.microsoft.com/v1.0/applications/0a000000-0000-4000-8000-000000000004
      WouldSend LockApp              PATCH https://graph.microsoft.com/v1.0/applications/0a000000-0000-4000-8000-000000000005
      WouldSend LockApp              PATCH https://graph.microsoft.com/v1.0/applications/0a000000-0000-4000-8000-000000000006
    Apply: 8 Sent
      Sent      PatchDefaultPolicy   PATCH https://graph.microsoft.com/v1.0/policies/defaultAppManagementPolicy
      Sent      CreateAppPolicy      POST  https://graph.microsoft.com/v1.0/policies/appManagementPolicies
      Sent      AssignAppPolicy      POST  https://graph.microsoft.com/v1.0/applications/0a000000-0000-4000-8000-000000000006/appManagementPolicies/$ref
      Sent      LockApp              PATCH https://graph.microsoft.com/v1.0/applications/0a000000-0000-4000-8000-000000000001
      Sent      LockApp              PATCH https://graph.microsoft.com/v1.0/applications/0a000000-0000-4000-8000-000000000003
      Sent      LockApp              PATCH https://graph.microsoft.com/v1.0/applications/0a000000-0000-4000-8000-000000000004
      Sent      LockApp              PATCH https://graph.microsoft.com/v1.0/applications/0a000000-0000-4000-8000-000000000005
      Sent      LockApp              PATCH https://graph.microsoft.com/v1.0/applications/0a000000-0000-4000-8000-000000000006
    The plan's SHA-256 is 2d4c419a05b7792470e59a5969f94f1b6452cba079a47595336c4d451cbfa809, not the approved 0000000000000000000000000000000000000000000000000000000000000000; refusing to run a plan nobody reviewed.
    ```

    The dry run lists one PATCH of the default policy, a policy create and its assignment, and five `LockApp` PATCHes; the apply sends the same eight.

7. **Build the rotation plan:**

    ```powershell
    ./Invoke-NpiRotation.ps1 -Cloud gcc -RegisterRun "$Run\inventory" -InputPath tests/fixtures/ch04/inputs -FixturePath tests/fixtures/ch04/tenant.json -OutputPath "$Run\rotation"
    ```

    Expected output:

    ```text
    Rotation: 7 app registrations read; 7 steps
    Findings: 2 Finding, 0 Warn, 3 Info; 0 requests for owners
    Rotation plan: 3 writes (1 AttachNewCertificate, 1 RemoveOldCertificate, 1 RenewInKeyVault); nothing sent
    Plan SHA-256: d54726465dddc6ccdf03d9df2137e77e31547e9aade890d11bd7053653fa0d8f
    ```

8. **Read the plan:**

    ```powershell
    (Get-Content "$Run\rotation\rotation-plan.json" -Raw | ConvertFrom-Json).actions | Format-Table Action, Name, Write
    ```

    Expected output:

    ```text
    Action               Name            Write
    ------               ----            -----
    AttachNewCertificate Deploy Bot       True
    RemoveOldCertificate HR Connector     True
    ReplaceSecret        Legacy Reports  False
    NoKeyVaultBinding    Legacy Reports  False
    ReplaceSecret        Mail Automation False
    ReplaceSecret        Payroll Export  False
    RenewInKeyVault      Vendor Portal    True
    ```

    Vendor Portal's certificate is due within 60 days and an owner approved: renew it in Key Vault. HR Connector's new certificate was verified and the 7-day overlap has passed: remove the old one. Three apps still hold secrets: replace them, don't rotate them.

9. **Dry-run the rotation, then apply it to the fake:**

    ```powershell
    $sha = (Get-FileHash "$Run\rotation\rotation-plan.json" -Algorithm SHA256).Hash.ToLower()
    ./Invoke-NpiCredentialAction.ps1 -Cloud gcc -PlanPath "$Run\rotation\rotation-plan.json" -ApprovedSha256 $sha -FixturePath tests/fixtures/ch04/tenant.json -OutputPath "$Run\rotation-dryrun"
    ./Invoke-NpiCredentialAction.ps1 -Cloud gcc -PlanPath "$Run\rotation\rotation-plan.json" -ApprovedSha256 $sha -FixturePath tests/fixtures/ch04/tenant.json -OutputPath "$Run\rotation-apply" -Apply
    ```

    Expected output:

    ```text
    DryRun: 3 WouldSend
      WouldSend AttachNewCertificate PATCH https://graph.microsoft.com/v1.0/applications/0a000000-0000-4000-8000-000000000007
      WouldSend RemoveOldCertificate PATCH https://graph.microsoft.com/v1.0/applications/0a000000-0000-4000-8000-000000000002
      WouldSend RenewInKeyVault      POST  https://kv-npi-contoso.vault.azure.net/certificates/vendor-portal/create?api-version=2025-07-01
    Apply: 3 Sent
      Sent      AttachNewCertificate PATCH https://graph.microsoft.com/v1.0/applications/0a000000-0000-4000-8000-000000000007
      Sent      RemoveOldCertificate PATCH https://graph.microsoft.com/v1.0/applications/0a000000-0000-4000-8000-000000000002
      Sent      RenewInKeyVault      POST  https://kv-npi-contoso.vault.azure.net/certificates/vendor-portal/create?api-version=2025-07-01
    ```

    For Vendor Portal, Key Vault created the next version; the next plan attaches it after a new review.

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
Get-ChildItem C:\FMWLabs\results\non-person-identity-04-credential-rules\lab1 -Name
```

Expected output: one line per run, oldest first, the last one this run:

```text
<run>
```

<!-- lab-setup:end -->

## Exercise: Lab 2, your test tenant (5 minutes to read)

*Not run by the authors.* Follow the workbook's [Chapter 04, Lab 2](../../project-plans/developer-workbooks/non-person-identity/04-app-management-policies-and-certificate-rotation.md#lab-2-test-tenant). It has the exact commands.

<!-- labs:begin module-lab-2-commands (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-note #module-lab-2-commands collapse="false" title="The Lab 2 commands, against your test environment"}
Every command in [Chapter 04, Lab 2](../../project-plans/developer-workbooks/non-person-identity/04-app-management-policies-and-certificate-rotation.md#lab-2-test-tenant), in order, against your test environment, never production.

Replace each `<placeholder>` with your test environment's value.

The chapter's steps say what each command does and what to look for.

```powershell
New-Item -ItemType Directory -Force <test-copy> | Out-Null
Copy-Item config/app-management-policy.json, config/rotation.json <test-copy>/

# Step 1: Prepare
Connect-AzAccount -Environment AzureCloud -Tenant <tenant-id>
$policy = New-AzKeyVaultCertificatePolicy -SecretContentType "application/x-pkcs12" -SubjectName "CN=npi-test-cert" -IssuerName "Self" -ValidityInMonths 5 -ReuseKeyOnRenewal
Add-AzKeyVaultCertificate -VaultName <vault-name> -Name npi-test-cert -CertificatePolicy $policy
Get-AzKeyVaultCertificateOperation -VaultName <vault-name> -Name npi-test-cert

# Step 1: Prepare
[IO.File]::WriteAllBytes("$PWD/npi-test-cert.cer", (Get-AzKeyVaultCertificate -VaultName <vault-name> -Name npi-test-cert).Certificate.RawData)

# Step 1: Prepare
New-Item -ItemType Directory -Force <inputs> | Out-Null
foreach ($f in 'certificate-bindings', 'rotation-approvals', 'rotation-verifications') { Get-Content tests/fixtures/ch04/inputs/$f.csv -TotalCount 1 | Set-Content <inputs>/$f.csv }
Add-Content <inputs>/certificate-bindings.csv '<cert-app-object-id>,npi-test-cert,<vault-name>,npi-test-cert'
(Get-Content <test-copy>/app-management-policy.json -Raw) -replace '"effectiveDate": "[^"]*"', ('"effectiveDate": "{0:yyyy-MM-dd}T00:00:00Z"' -f (Get-Date).AddDays(-1)) | Set-Content <test-copy>/app-management-policy.json -NoNewline
Connect-MgGraph -Environment Global -TenantId <tenant-id> -ClientId <inventory-app-id> -CertificateThumbprint <inventory-thumbprint>
Connect-AzAccount -ServicePrincipal -Environment AzureCloud -Tenant <tenant-id> -ApplicationId <inventory-app-id> -CertificateThumbprint <inventory-thumbprint>
./Invoke-NpiInventory.ps1 -Cloud gcc -TenantId <tenant-id> -Domain <test-domain> -OutputPath out/inventory-test

# Step 2: Read and plan the policy
Connect-MgGraph -Environment Global -TenantId <tenant-id> -ClientId <app-id> -CertificateThumbprint <thumbprint>
./Invoke-NpiCredentialPolicy.ps1 -Cloud gcc -RegisterRun out/inventory-test -ConfigPath <test-copy>/app-management-policy.json -OutputPath out/policy-test

# Step 2: Read and plan the policy
(Get-FileHash out/policy-test/policy-plan.json -Algorithm SHA256).Hash.ToLower()

# Step 3: Review, dry-run and apply
Connect-MgGraph -Environment Global -TenantId <tenant-id> -Scopes Application.Read.All, Application.ReadWrite.All, Policy.Read.All, Policy.ReadWrite.ApplicationConfiguration
./Invoke-NpiCredentialAction.ps1 -Cloud gcc -PlanPath out/policy-test/policy-plan.json -ApprovedSha256 <sha> -OutputPath out/policy-test-dry
./Invoke-NpiCredentialAction.ps1 -Cloud gcc -PlanPath out/policy-test/policy-plan.json -ApprovedSha256 <sha> -OutputPath out/policy-test-apply -Apply

# Step 3: Review, dry-run and apply
Invoke-MgGraphRequest -Uri https://graph.microsoft.com/v1.0/policies/defaultAppManagementPolicy | ConvertTo-Json -Depth 10

# Step 4: Check the policy
$policy12 = New-AzKeyVaultCertificatePolicy -SecretContentType "application/x-pkcs12" -SubjectName "CN=npi-test-cert-12m" -IssuerName "Self" -ValidityInMonths 12
Add-AzKeyVaultCertificate -VaultName <vault-name> -Name npi-test-cert-12m -CertificatePolicy $policy12
Get-AzKeyVaultCertificateOperation -VaultName <vault-name> -Name npi-test-cert-12m

# Step 4: Check the policy
[IO.File]::WriteAllBytes("$PWD/npi-test-cert-12m.cer", (Get-AzKeyVaultCertificate -VaultName <vault-name> -Name npi-test-cert-12m).Certificate.RawData)

# Step 4: Check the policy
(Invoke-MgGraphRequest -Uri "https://graph.microsoft.com/v1.0/applications/<cert-app-object-id>?`$select=servicePrincipalLockConfiguration").servicePrincipalLockConfiguration | ConvertTo-Json

# Step 5: Raise the rotation
(Get-Content <test-copy>/rotation.json -Raw) -replace '"raiseDays": \d+', '"raiseDays": 200' | Set-Content <test-copy>/rotation.json -NoNewline
Connect-MgGraph -Environment Global -TenantId <tenant-id> -Scopes Application.Read.All, User.Read.All
Connect-AzAccount -Environment AzureCloud -Tenant <tenant-id>
./Invoke-NpiRotation.ps1 -Cloud gcc -RegisterRun out/inventory-test -InputPath <inputs> -ConfigPath <test-copy>/rotation.json -PolicyPath <test-copy>/app-management-policy.json -OutputPath out/rotation-test
$req = Get-Content out/rotation-test/rotation-requests.json -Raw | ConvertFrom-Json | Where-Object Application -eq 'npi-test-cert'
$req | Format-List RequestId, Expires, Owners, Status

# Step 5: Raise the rotation
Add-Content <inputs>/rotation-approvals.csv "$($req.RequestId),<owner-upn>,$(Get-Date -Format yyyy-MM-dd)"
./Invoke-NpiRotation.ps1 -Cloud gcc -RegisterRun out/inventory-test -InputPath <inputs> -ConfigPath <test-copy>/rotation.json -PolicyPath <test-copy>/app-management-policy.json -OutputPath out/rotation-test-renew
(Get-Content out/rotation-test-renew/rotation-plan.json -Raw | ConvertFrom-Json).actions | Format-Table Action, Name, Write

# Step 6: Renew and attach
Connect-MgGraph -Environment Global -TenantId <tenant-id> -Scopes Application.Read.All, Application.ReadWrite.All, Policy.Read.All, Policy.ReadWrite.ApplicationConfiguration
Connect-AzAccount -Environment AzureCloud -Tenant <tenant-id>
./Invoke-NpiCredentialAction.ps1 -Cloud gcc -PlanPath out/rotation-test-renew/rotation-plan.json -ApprovedSha256 <sha2> -OutputPath out/rotation-test-renew-dry
./Invoke-NpiCredentialAction.ps1 -Cloud gcc -PlanPath out/rotation-test-renew/rotation-plan.json -ApprovedSha256 <sha2> -OutputPath out/rotation-test-renew-apply -Apply
./Invoke-NpiRotation.ps1 -Cloud gcc -RegisterRun out/inventory-test -InputPath <inputs> -ConfigPath <test-copy>/rotation.json -PolicyPath <test-copy>/app-management-policy.json -OutputPath out/rotation-test-attach

# Step 6: Renew and attach
./Invoke-NpiCredentialAction.ps1 -Cloud gcc -PlanPath out/rotation-test-attach/rotation-plan.json -ApprovedSha256 <sha3> -OutputPath out/rotation-test-attach-dry
./Invoke-NpiCredentialAction.ps1 -Cloud gcc -PlanPath out/rotation-test-attach/rotation-plan.json -ApprovedSha256 <sha3> -OutputPath out/rotation-test-attach-apply -Apply

# Step 7: Verify, then remove
Connect-MgGraph -Environment Global -TenantId <tenant-id> -ClientId <cert-app-client-id> -CertificateThumbprint <new-thumbprint>
Add-Content <inputs>/rotation-verifications.csv "$($req.RequestId),<new-thumbprint>,<owner-upn>,$(Get-Date -Format yyyy-MM-dd)"

# Step 7: Verify, then remove
Connect-MgGraph -Environment Global -TenantId <tenant-id> -Scopes Application.Read.All, Application.ReadWrite.All, Policy.Read.All, Policy.ReadWrite.ApplicationConfiguration
Connect-AzAccount -Environment AzureCloud -Tenant <tenant-id>
./Invoke-NpiRotation.ps1 -Cloud gcc -RegisterRun out/inventory-test -InputPath <inputs> -ConfigPath <test-copy>/rotation.json -PolicyPath <test-copy>/app-management-policy.json -OutputPath out/rotation-test-remove

# Step 7: Verify, then remove
./Invoke-NpiCredentialAction.ps1 -Cloud gcc -PlanPath out/rotation-test-remove/rotation-plan.json -ApprovedSha256 <sha4> -OutputPath out/rotation-test-remove-dry
./Invoke-NpiCredentialAction.ps1 -Cloud gcc -PlanPath out/rotation-test-remove/rotation-plan.json -ApprovedSha256 <sha4> -OutputPath out/rotation-test-remove-apply -Apply
(Invoke-MgGraphRequest -Uri https://graph.microsoft.com/v1.0/applications/<cert-app-object-id>).keyCredentials | ForEach-Object { '{0} {1}' -f $_.keyId, $_.endDateTime }

# Step 8: Back it out
Remove-Item -Recurse -Force out/policy-test*, out/rotation-test*
```
:::

<!-- labs:end -->

- **You need:** a test tenant in the worldwide or GCC cloud and a test key vault using Azure RBAC, never production, with fictional people, and Module 1's Lab 2 run (`out/inventory-test`).
- **What you do:** apply the policy from a test copy of the reviewed file, then check that the tenant refuses a new client secret and a 12-month certificate; then raise, approve, renew, attach, verify and remove a rotation for one test app, signed in as a person with Cloud Application Administrator and Key Vault Certificates Officer on the test vault.
- **Back-out:** step 8 is a person's PATCH of the default policy back to `default-policy-before.json`, because this code never loosens a policy. It also removes the test exception's assignment, deletes the test policy, both test apps and the test certificate, and deletes the `out` folders.

## Knowledge check (5 minutes)

1. Does the default app management policy stop tokens for an existing app that already holds a secret?
    a. Yes, at once
    b. No: neither kind of policy blocks token issuance for an existing app; only a create or update that breaks the policy is refused
    c. Only after 180 days
    d. Only for multitenant apps
2. The tenant already holds a restriction the reviewed file doesn't name. What does the plan do?
    a. Drops it from the PATCH body
    b. Sets it to disabled
    c. Keeps it as the tenant has it (`KeepExisting`)
    d. Refuses to run
3. Key Vault renewed a certificate on its own. What's still missing?
    a. Nothing: Entra ID picks it up
    b. The new certificate has to be added to the app registration, with the owner's approval, and the old one removed after the overlap
    c. A new client secret
    d. A new app registration
4. What does the rotation plan do with a client secret?
    a. Rotates it every 180 days
    b. Moves it into Key Vault
    c. Reports it for replacement by a certificate or a federated credential (`ReplaceSecret`)
    d. Deletes it
5. Does this chapter need Workload ID Premium?
    a. Yes, for app management policies
    b. No: Learn lists app management policies in both the free edition and Premium
    c. Only in GCC
    d. Only for the lock

::: {.callout-tip collapse="true"}
## Check your answers
1. **b.** Taught in [The rules the code holds](../../project-plans/developer-workbooks/non-person-identity/04-app-management-policies-and-certificate-rotation.md#the-rules-the-code-holds).
2. **c.** The PATCH never drops or loosens a live restriction. Taught in [The policy: read, compare, plan](../../project-plans/developer-workbooks/non-person-identity/04-app-management-policies-and-certificate-rotation.md#the-policy-read-compare-plan) and shown in Lab 1, step 5.
3. **b.** Taught in the guide's [Step 3](../../books/guides/non-person-identity-implementation.md#step-3-set-the-credential-rules) and [Rotation: the plan](../../project-plans/developer-workbooks/non-person-identity/04-app-management-policies-and-certificate-rotation.md#rotation-the-plan).
4. **c.** Taught in [Rotation: the plan](../../project-plans/developer-workbooks/non-person-identity/04-app-management-policies-and-certificate-rotation.md#rotation-the-plan).
5. **b.** Premium is what Module 6's Conditional Access needs. Taught in [The rules the code holds](../../project-plans/developer-workbooks/non-person-identity/04-app-management-policies-and-certificate-rotation.md#the-rules-the-code-holds).
:::

## Summary (2 minutes)

You compared a fictional tenant's default policy with the reviewed file, applied a plan that adds the program's restrictions and locks five apps, and carried three certificates through renewal, attach and removal on the fakes.

**The evidence an ISSO keeps** for G3 from this module: `default-policy-before.json`, `policy-diff.json`, both plans with their approved SHA-256, the findings, and the dry-run and apply folders with their `manifest.json`, dated; and, from Lab 2, the tenant's refusals and the ScubaGear result for MS.AAD.5.5v1 to 5.7v1. Before shipping, work through the chapter's [Checklist](../../project-plans/developer-workbooks/non-person-identity/04-app-management-policies-and-certificate-rotation.md#checklist).

**Next:** [Module 5: Cut the privilege of service principals](05-least-privilege.md).
