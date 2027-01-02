---
title: "Module 3: Decide each identity's target"
description: "Gate G2 and workbook Chapter 03: turn Book 02's migration path matrix into a proposed target for every identity, check each owner's disposition against it, put HIGH-risk accounts in the first wave with a rollback, and scope Workload ID Premium. About 55 minutes, with a lab on fixtures and a test tenant lab."
doc-type: training-module
research-status: draft
research-type: training module
research-book: "Books 02, 04"
series-order: 3
review-status: approved
reviewed-sha256: a9d1c31b58f0e344b72704393677a4fc996b9999aff3cdfe9089704dc07bc599
last-reviewed: 2027-01-01
---
# Module 3: Decide each identity's target {.unnumbered}

*Part of the [Non-Person Identity learning path](index.md). Gate G2 Decision. Workbook [Chapter 03](../../project-plans/developer-workbooks/non-person-identity/03-the-migration-path-matrix-as-code.md). About 55 minutes.*

**Watch:** the narrated deck for this module: [Deck](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/Training_NPI_Module_3.pptx) · [▶ Watch](../../presentations/watch.html?v=Training_NPI_Module_3_Narrated) (about 13 minutes, captions) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/Training_NPI_Module_3_Narrated.mp4) · [Script](https://github.com/WhalerMike/modernization-workbook/blob/main/presentations/training-npi-module-3/Training_NPI_Module_3_Narration_Script.md) · [Captions](https://github.com/WhalerMike/modernization-workbook/blob/main/presentations/training-npi-module-3/Training_NPI_Module_3_Narrated.vtt).

**Also:** the chapter's narrated tour, about 11 minutes: [▶ Watch](../../presentations/watch.html?v=DW_NPI_03_Migration_Path_Matrix_Narrated).

![The module in one picture.](../../images/diagrams/training/art/tr-npi-03-opening.png){#fig-tr-npi-03-opening fig-alt="Where Should Each One Go? Module 3. Five places, and one short stay. Retire it: Nobody needs it. gMSA or dMSA: It still needs Kerberos. Windows changes the password. Managed identity: It runs in Azure, or on an Arc server. Federated credential: Another system already vouches for it. Certificate: Nothing else fits. Not ready for any of these? It can stay for a short time, with a signed yes and an end date."}

## Introduction (3 minutes)

Each identity ends in one of five places: retire it, move it to a gMSA or dMSA, or move it to a managed identity, a federated credential or a certificate. When none of the five fits yet, the account takes a time-limited exception on the Kerberos island (`Keep` or `KeepKerberos`), with the authorizing official's acceptance and an end date. Book 02's matrix decides by account type and by where the workload runs. Its rule: no stored secrets.

Three things are easy to blur, and the code keeps them apart. The matrix *proposes* a target. The application owner *decides* the disposition. The ISSO checks the *gate*. In this module you run all three on the fixtures and read why Gate 2 isn't met yet.

**The federal requirement.** Gate G2 supports NIST SP 800-53 AC-2 and IA-5. The gate's output is evidence for these controls; your organization still sets their parameters, policy and procedures, and the assessor decides whether each is satisfied. The guide's [Validate (G2 Decision)](../../books/guides/non-person-identity-implementation.md#step-2-decide-each-identitys-target) step names them, and the workbook chapter's [Federal requirements and evidence](../../project-plans/developer-workbooks/non-person-identity/03-the-migration-path-matrix-as-code.md#federal-requirements-and-evidence) table has a row for every lab step.

| Requirement | KSI | Evidence |
|---|---|---|
| AC-2 Account Management; IA-5 Authenticator Management | KSI-IAM-SNU | `proposals.json`; `config/migration-matrix.json`; `decisions.json` |
| AC-6(5) Privileged Accounts (HIGH-risk first) | KSI-IAM-SNU, KSI-IAM-JIT | `findings.json`, NPI-MAT-01 to -09 |
| CM-3 Configuration Change Control (waves and rollback) | KSI-CMT-RVP | `waves.json` |
| AC-3 Access Enforcement (D-NP4 scope) | KSI-IAM-ELP, KSI-IAM-JIT | `workload-id-premium.json` |
| CA-7 Continuous Monitoring (gate status) | KSI-MLA-EVC | `gate2.json` |

{{< include ../_ksi-explainer.md >}}

## Learning objectives (1 minute)

After this module, you'll be able to:

- explain the difference between the matrix's proposal, the owner's disposition and Gate 2;
- name the target the matrix proposes for each account type and workload location;
- run the matrix on the fixtures and explain each finding;
- read a wave's rollback, and which identities Conditional Access for workload identities can cover now and after conversion.

## Prerequisites (1 minute)

- [Module 1](01-inventory.md) and [Module 2](02-owners-and-the-orphan-rule.md): the matrix reads both runs.
- [Book 02, Chapter 09: the migration path matrix](../../books/b02-identity/09-building-the-entra-target.md#the-migration-path-matrix).

## Unit 1: The decision in the guide (7 minutes)

Read the guide's [Step 2](../../books/guides/non-person-identity-implementation.md#step-2-decide-each-identitys-target): the condensed decision table, the order of work (high-risk accounts first), and the gMSA prerequisite, a KDS root key.

![The ordered decision, from the service account guide: the first yes is the target, five targets plus the time-limited Keep and KeepKerberos exception, and question 9 puts any target that still needs Kerberos on the island list.](../../images/diagrams/guides/art/service-identity-decision-path.png){#fig-service-identity-decision-path fig-alt="Where Should This Identity Go? Ask in order. Stop at the first yes. 1. Is it unused, or does nobody own it? Retire it. 2. Is it in Azure, or moving there? A managed identity. 3. Is it on a platform that can vouch for it? A federated credential (no key). 4. Is it on premises, but calls Microsoft cloud services? Azure Arc's identity, or an app with a certificate. 5. Is it a gMSA or dMSA that stays? Keep it, with an end date. 6. Can it only be an old-style account? Keep it, if the official agrees, with an end date. 7. Is every server on Windows Server 2025? A dMSA. 8. None of these? A gMSA. Does it also need Kerberos for something with no cloud version? Then it goes on the 'island' list too, with an end date. The eight questions follow the service account guide's decision path. A workload that calls the cloud and also needs Kerberos takes question 4's answer and then goes on from question 5 for its second identity. A dMSA also needs a Windows Server 2025 domain controller. An old-style single-server managed account (sMSA) is replaced by a gMSA. An account with unconstrained delegation is moved to constrained delegation first."}

## Unit 2: The matrix as code (12 minutes)

Read the workbook chapter in this order:

- [The decisions the code holds](../../project-plans/developer-workbooks/non-person-identity/03-the-migration-path-matrix-as-code.md#the-decisions-the-code-holds): proposal, disposition and gate, Learn's order of preference, and the Workload ID Premium decision D-NP4.
- [The proposal (NP2.1)](../../project-plans/developer-workbooks/non-person-identity/03-the-migration-path-matrix-as-code.md#the-proposal-np2.1): matrix rows M01 to M19.
- [The disposition (D-NP3) and the waves (NP2.2)](../../project-plans/developer-workbooks/non-person-identity/03-the-migration-path-matrix-as-code.md#the-disposition-d-np3-and-the-waves-np2.2): NPI-MAT-01 to -09, and how each wave's rollback is built.
- [Gate 2](../../project-plans/developer-workbooks/non-person-identity/03-the-migration-path-matrix-as-code.md#gate-2): met only with no open Finding.

![The proposal, the disposition and the gate check are separate.](../../images/diagrams/training/art/tr-npi-03-three-jobs.png){#fig-tr-npi-03-three-jobs fig-alt="Three Jobs, Three Hands: Do not mix them up. Step 1, The table suggests: 'This could be a managed identity' Step 2, The owner decides: One account at a time. Step 3, The security officer checks: Is anything still open? A suggestion is not a decision: Nothing moves until the owner has said so."}

## Exercise: Lab 1, fixtures, no tenant (20 minutes)

This is the workbook's [Chapter 03, Lab 1](../../project-plans/developer-workbooks/non-person-identity/03-the-migration-path-matrix-as-code.md#lab-1-fixtures-no-tenant), which explains each result. The estate is fictional.

<!-- labs:begin lab-1-commands (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-note #lab-1-commands collapse="false" title="Every command in Lab 1"}
Every command in this lab, in order. Each step below says what it does and what to look for.

```powershell
Set-Location C:\FMWLabs\non-person-identity-code\non-person-identity

$Run = "C:\FMWLabs\results\non-person-identity-03-decide-the-target\lab1\$(Get-Date -AsUTC -Format 'yyyy-MM-ddTHHmmssZ')"
New-Item -ItemType Directory -Path $Run -Force | Out-Null
$Run

# Step 1: Evaluate Learn's tables as published
Import-Module ../lab-tools/powershell/FmwLabTools/FmwLabTools.psd1
Invoke-FmwLabTest -Path tests/NpiMatrix.Tests.ps1 -FullNameFilter '*Chapter 03*'

# Step 2: List what the task needs
Import-Module ./powershell/NpiMatrix/NpiMatrix.psm1
$p = Get-NpiMatrixRequiredPermission; $p.GraphPermissions -join ', '; $p.Methods -join ', '

# Step 3: Run Chapters 01 and 02, then the matrix
./Invoke-NpiInventory.ps1 -Cloud gcc -FixturePath tests/fixtures/estate.json -OutputPath "$Run\inventory" | Out-Null
./Invoke-NpiOwnership.ps1 -Cloud gcc -RegisterRun "$Run\inventory" -FixturePath tests/fixtures/estate.json -InputPath tests/fixtures/inputs -OutputPath "$Run\ownership" | Out-Null
./Invoke-NpiMatrix.ps1 -Cloud gcc -RegisterRun "$Run\inventory" -OwnershipRun "$Run\ownership" -InputPath tests/fixtures/ch03/inputs -FixturePath tests/fixtures/estate.json -SkuFixturePath tests/fixtures/ch03/subscribed-skus.json -OutputPath "$Run\matrix"

# Step 4: Read the proposals
Get-Content "$Run\matrix\proposals.json" -Raw | ConvertFrom-Json | Where-Object Scope -eq 'Matrix' | Format-Table Name, Risk, Location, MatrixRow, Proposed

# Step 5: Read the findings
Get-Content "$Run\matrix\findings.json" -Raw | ConvertFrom-Json | Format-Table Rule, Severity, Object

# Step 6: Read the waves and their rollback
Get-Content "$Run\matrix\waves.json" -Raw | ConvertFrom-Json | ForEach-Object { "Wave $($_.Wave): $(@($_.Members.Name) -join ', '); rollback owner '$($_.RollbackOwner)'"; $_.Rollback | ForEach-Object { "  $_" } }

# Step 7: Read the Workload ID Premium scope
$s = Get-Content "$Run\matrix\workload-id-premium.json" -Raw | ConvertFrom-Json
$s.conditionalAccessEligibleNow.Count; $s.conditionalAccessEligibleAfter.Count; $s.options | ConvertTo-Json -Compress

# Step 8: Run the tests
Invoke-Pester -Path tests

# After the steps
Get-ChildItem C:\FMWLabs\results\non-person-identity-03-decide-the-target\lab1 -Name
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
$Run = "C:\FMWLabs\results\non-person-identity-03-decide-the-target\lab1\$(Get-Date -AsUTC -Format 'yyyy-MM-ddTHHmmssZ')"
New-Item -ItemType Directory -Path $Run -Force | Out-Null
$Run
```

Expected output, where `<run>` is your start time, such as `2026-11-25T143005Z`:

```text
C:\FMWLabs\results\non-person-identity-03-decide-the-target\lab1\<run>
```

The run's date is only the folder's name. The data's dates are the fixtures' own, which stay the same, so every run's results match this page. The results folder sits outside the kit, so unzipping a newer copy of the kit never touches it.

Prefer Git Bash? Go to the folder with `cd /c/FMWLabs/non-person-identity-code/non-person-identity`, then type `pwsh` to start PowerShell 7 and make the run folder there, as above: every step is a PowerShell command, and a `$Run` made in Git Bash wouldn't reach PowerShell. In a clone of the repository, use the `examples` folder of the same name.

<!-- lab-setup:end -->

1. **Evaluate Learn's tables as published:**

    ```powershell
    Import-Module ../lab-tools/powershell/FmwLabTools/FmwLabTools.psd1
    Invoke-FmwLabTest -Path tests/NpiMatrix.Tests.ps1 -FullNameFilter '*Chapter 03*'
    ```

    Expected output:

    ```text
    PassedCount FailedCount NotRunCount
    ----------- ----------- -----------
             12           0          31
    ```

    The 31 not run are the example's own tests.

2. **List what the task needs:**

    ```powershell
    Import-Module ./powershell/NpiMatrix/NpiMatrix.psm1
    $p = Get-NpiMatrixRequiredPermission; $p.GraphPermissions -join ', '; $p.Methods -join ', '
    ```

    Expected output:

    ```text
    LicenseAssignment.Read.All, User.Read.All
    GET
    ```

3. **Run Chapters 01 and 02, then the matrix:**

    ```powershell
    ./Invoke-NpiInventory.ps1 -Cloud gcc -FixturePath tests/fixtures/estate.json -OutputPath "$Run\inventory" | Out-Null
    ./Invoke-NpiOwnership.ps1 -Cloud gcc -RegisterRun "$Run\inventory" -FixturePath tests/fixtures/estate.json -InputPath tests/fixtures/inputs -OutputPath "$Run\ownership" | Out-Null
    ./Invoke-NpiMatrix.ps1 -Cloud gcc -RegisterRun "$Run\inventory" -OwnershipRun "$Run\ownership" -InputPath tests/fixtures/ch03/inputs -FixturePath tests/fixtures/estate.json -SkuFixturePath tests/fixtures/ch03/subscribed-skus.json -OutputPath "$Run\matrix"
    ```

    Expected output:

    ```text
    Matrix: 21 identities in scope, 20 proposed (1 AppRegistrationFederated, 2 dMSA, 2 gMSA, 7 Keep, 2 ManagedIdentity, 6 Retire); 3 handed off, 1 to confirm first, 10 out of scope
    Dispositions: 18 decided of 22; waves 1 (1, 1 HIGH), 2 (4, 1 HIGH)
    Workload ID Premium (D-NP4): Tier1, 2 in scope; tenant holds 2 enabled units
    Findings: 7 Finding, 4 Warn, 1 Info
    Gate 2: not met (Every account has a disposition and a target from the matrix: 3; HIGH-risk accounts in the first wave: 1; Every kept Kerberos account has an SPN owner: 1; Waves and their rollback recorded: 1; Workload ID Premium scope decided (D-NP4): 1)
    ```

    The last line reports Gate 2, with the open findings for each of its five criteria.

4. **Read the proposals:**

    ```powershell
    Get-Content "$Run\matrix\proposals.json" -Raw | ConvertFrom-Json | Where-Object Scope -eq 'Matrix' | Format-Table Name, Risk, Location, MatrixRow, Proposed
    ```

    Expected output:

    ```text
    Name               Risk   Location         MatrixRow Proposed
    ----               ----   --------         --------- --------
    svc-hrsync         HIGH   OnPremKerberos   M06       dMSA
    svc-backup         HIGH                    R         Retire
    svc-oldftp         HIGH                    R         Retire
    svc-reports        LOW                     R         Retire
    sa-printsvc        LOW                     R         Retire
    svc-webfront       HIGH   OnPremKerberos   M06       dMSA
    svc-intranet       MEDIUM OnPremKerberos   M07       gMSA
    msa-print01$       MEDIUM OnPremKerberos   M08       gMSA
    gmsa-web$          MEDIUM OnPremKerberos   M11       Keep
    gmsa-ops$          HIGH   OnPremKerberos   M11       Keep
    dmsa-hrsync$       LOW    OnPremKerberos   M13       Keep
    Payroll Export     MEDIUM Azure            M14       ManagedIdentity
    HR Connector       LOW
    Legacy Reports     MEDIUM                  R         Retire
    Build Pipeline     LOW    OidcIssuer       M18       Keep
    Vendor Portal      LOW    EntraApiNoIssuer M18       Keep
    Mail Automation    HIGH   OidcIssuer       M15       AppRegistrationFederated
    Deploy Bot         LOW    Azure            M14       ManagedIdentity
    Old SAML Connector MEDIUM                  R         Retire
    vm-batch01         LOW    Azure            M19       Keep
    id-deploy          LOW    Azure            M19       Keep
    ```

    Six Retire: Module 2's orphans and the disabled accounts. `svc-hrsync` and `svc-webfront` go to a dMSA (M06). Payroll Export and Deploy Bot go to a managed identity (M14), and Mail Automation to a federated credential (M15). HR Connector has no proposal: nobody recorded where it runs.

5. **Read the findings:**

    ```powershell
    Get-Content "$Run\matrix\findings.json" -Raw | ConvertFrom-Json | Format-Table Rule, Severity, Object
    ```

    Expected output, twelve rows:

    ```text
    Rule       Severity Object
    ----       -------- ------
    NPI-MAT-07 Finding  svc-hrsync (Traditional)
    NPI-MAT-01 Finding  svc-oldftp (Traditional)
    NPI-MAT-01 Info     jdoe (Traditional)
    NPI-MAT-06 Finding  svc-webfront (Traditional)
    NPI-MAT-07 Warn     svc-webfront (Traditional)
    NPI-MAT-07 Warn     gmsa-ops$ (gMSA)
    NPI-MAT-05 Finding  dmsa-hrsync$ (dMSA)
    NPI-MAT-02 Finding  HR Connector (AppRegistration)
    NPI-MAT-04 Warn     Deploy Bot (AppRegistration)
    NPI-MAT-08 Finding  Wave 2
    NPI-MAT-09 Warn     Payroll Export (AppRegistration)
    NPI-MAT-09 Finding  Vendor Portal (AppRegistration)
    ```

    `svc-hrsync` is HIGH-risk but in wave 2 (NPI-MAT-07). `svc-webfront` is kept on Kerberos with no SPN owner (NPI-MAT-06). `dmsa-hrsync$` has no end date (NPI-MAT-05): it must end by the island's end of life, recorded by D08. Vendor Portal is multitenant, so Conditional Access can't cover it (NPI-MAT-09).

6. **Read the waves and their rollback:**

    ```powershell
    Get-Content "$Run\matrix\waves.json" -Raw | ConvertFrom-Json | ForEach-Object { "Wave $($_.Wave): $(@($_.Members.Name) -join ', '); rollback owner '$($_.RollbackOwner)'"; $_.Rollback | ForEach-Object { "  $_" } }
    ```

    Expected output:

    ```text
    Wave 1: Mail Automation; rollback owner 'carol@contoso.example'
      AppRegistrationFederated: Re-enable the legacy account or credential; revert the application's configuration; remove the federated credential
    Wave 2: svc-hrsync, svc-intranet, msa-print01$, Payroll Export; rollback owner ''
      dMSA: Undo-ADServiceAccountMigration (Learn's undo for a dMSA migration); the superseded account is kept, never deleted
      gMSA: Re-enable the legacy account; set the service back to it
      ManagedIdentity: Re-enable the legacy account; revert the application's configuration to it
    ```

    Wave 2 holds `svc-intranet`, which its owner re-platforms to the gMSA the matrix proposes. It has no rollback owner. That is NPI-MAT-08.

7. **Read the Workload ID Premium scope:**

    ```powershell
    $s = Get-Content "$Run\matrix\workload-id-premium.json" -Raw | ConvertFrom-Json
    $s.conditionalAccessEligibleNow.Count; $s.conditionalAccessEligibleAfter.Count; $s.options | ConvertTo-Json -Compress
    ```

    Expected output:

    ```text
    6
    4
    {"Tier1":2,"Wide":4,"None":0}
    ```

    Six single-tenant app registrations can be covered today, and four after conversion.

8. **Run the tests:**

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
Get-ChildItem C:\FMWLabs\results\non-person-identity-03-decide-the-target\lab1 -Name
```

Expected output: one line per run, oldest first, the last one this run:

```text
<run>
```

<!-- lab-setup:end -->

## Exercise: Lab 2, your test tenant (5 minutes to read)

*Not run by the authors.* Follow the workbook's [Chapter 03, Lab 2](../../project-plans/developer-workbooks/non-person-identity/03-the-migration-path-matrix-as-code.md#lab-2-test-tenant). It has the exact commands.

<!-- labs:begin module-lab-2-commands (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-note #module-lab-2-commands collapse="false" title="The Lab 2 commands, against your test environment"}
Every command in [Chapter 03, Lab 2](../../project-plans/developer-workbooks/non-person-identity/03-the-migration-path-matrix-as-code.md#lab-2-test-tenant), in order, against your test environment, never production.

Replace each `<placeholder>` with your test environment's value.

The chapter's steps say what each command does and what to look for.

```powershell
# Step 1: Grant the two application permissions
Connect-MgGraph -Environment Global -TenantId <tenant-id> -Scopes Application.Read.All, AppRoleAssignment.ReadWrite.All -NoWelcome
Import-Module ../lab-tools/powershell/FmwLabTools/FmwLabTools.psd1
$sp = Get-MgServicePrincipal -Filter "appId eq '<app-id>'"
Grant-FmwGraphPermission -ServicePrincipalId $sp.Id -Permission 'LicenseAssignment.Read.All', 'User.Read.All'
Get-MgServicePrincipalAppRoleAssignment -ServicePrincipalId $sp.Id | Select-Object ResourceDisplayName, AppRoleId

# Step 2: Write the inputs
New-Item -ItemType Directory -Force <inputs> | Out-Null
foreach ($f in 'workloads', 'dispositions', 'waves') { Get-Content tests/fixtures/ch03/inputs/$f.csv -TotalCount 1 | Set-Content <inputs>/$f.csv }
$d = Get-Content tests/fixtures/ch03/inputs/program-dates.json -Raw | ConvertFrom-Json; $d.d08LegacyAuthEndDate = '<d08-date>'; $d.g5AdRetired = '<g5-date>'; $d.d11.islandEndOfLife = '<island-eol>'; $d | ConvertTo-Json -Depth 5 | Set-Content <inputs>/program-dates.json

# Step 2: Write the inputs
Add-Content <inputs>/workloads.csv '<identity-id>,<location>,<mi-supported>,<dmsa>,<issuer>,<your-upn>'
Add-Content <inputs>/dispositions.csv '<identity-id>,<disposition>,<target>,1,<your-upn>,<decided-on>,,,,'

# Step 2: Write the inputs
Add-Content <inputs>/waves.csv '1,Test wave,<wave-start>,30,<rollback-owner-upn>,<decided-on>'
@{ decision = 'Tier1'; decidedBy = '<your-upn>'; decidedOn = '<decided-on>'; tier1 = @('<tier1-app-id>'); compensatingControls = @() } | ConvertTo-Json | Set-Content <inputs>/workload-id-premium.json

# Step 3: Run it
Connect-MgGraph -Environment Global -TenantId <tenant-id> -ClientId <app-id> -CertificateThumbprint <thumbprint>
./Invoke-NpiMatrix.ps1 -Cloud gcc -RegisterRun out/inventory-test -OwnershipRun out/ownership-test -InputPath <inputs> -OutputPath out/matrix-test

# Step 4: Check the license read
(Get-Content out/matrix-test/workload-id-premium.json -Raw | ConvertFrom-Json).tenant | ConvertTo-Json -Depth 10

# Step 6: Back it out
Remove-Item -Recurse -Force out/matrix-test
```

Steps with no command, done in the portal or by hand as the chapter's step says:

- **Step 5:** Check eligibility against the admin center
:::

<!-- labs:end -->

- **You need:** a test tenant in the worldwide or GCC cloud, never production, with fictional people, and the Lab 2 runs of Modules 1 and 2 (`out/inventory-test`, `out/ownership-test`). The run only reads.
- **What you do:** grant `User.Read.All` and `LicenseAssignment.Read.All` to Module 1's reader app, write the owners' inputs for the test accounts, run the matrix, record what the license read shows, and check in the admin center which principals Conditional Access can target.
- **Back-out:** step 6 removes the two permissions and deletes `out/matrix-test`.

To run this read-only assessment for real, outside the lab, see [Assessments you can run against production](../../reference/permissions-by-run.md#production-assessments).

## Knowledge check (5 minutes)

1. Who decides an identity's disposition?
    a. The matrix
    b. The application owner, account by account (D-NP3)
    c. The ISSO
    d. The validation kit
2. An owner wants to move a gMSA to a dMSA. What does the code report?
    a. Nothing: it's allowed
    b. A Finding (NPI-MAT-03): an MSA or gMSA can't be migrated to a dMSA
    c. An Info only
    d. A retirement proposal
3. A HIGH-risk account is scheduled for re-platforming in wave 2. What happens?
    a. NPI-MAT-07 raises a Finding: HIGH-risk accounts go in wave 1
    b. Nothing, as long as wave 2 has a rollback
    c. The code moves it to wave 1 and sends nothing else
    d. It's retired
4. Why can't Conditional Access for workload identities cover Payroll Export after conversion?
    a. It will be deleted
    b. Its owner's decision moves it to a managed identity, and managed identities aren't covered
    c. It's multitenant
    d. It has no license
5. When is Gate 2 met?
    a. When every identity has a proposal
    b. When the waves are written
    c. Only when no finding of severity Finding is open
    d. When the CISO signs D-NP4

::: {.callout-tip collapse="true"}
## Check your answers
1. **b.** The matrix proposes; the owner decides. Taught in [The decisions the code holds](../../project-plans/developer-workbooks/non-person-identity/03-the-migration-path-matrix-as-code.md#the-decisions-the-code-holds).
2. **b.** Taught in [The disposition (D-NP3) and the waves (NP2.2)](../../project-plans/developer-workbooks/non-person-identity/03-the-migration-path-matrix-as-code.md#the-disposition-d-np3-and-the-waves-np2.2) and the guide's [Step 2](../../books/guides/non-person-identity-implementation.md#step-2-decide-each-identitys-target).
3. **a.** Taught in [The disposition (D-NP3) and the waves (NP2.2)](../../project-plans/developer-workbooks/non-person-identity/03-the-migration-path-matrix-as-code.md#the-disposition-d-np3-and-the-waves-np2.2).
4. **b.** Taught in [The decisions the code holds](../../project-plans/developer-workbooks/non-person-identity/03-the-migration-path-matrix-as-code.md#the-decisions-the-code-holds) and shown in Lab 1, step 5.
5. **c.** Taught in [Gate 2](../../project-plans/developer-workbooks/non-person-identity/03-the-migration-path-matrix-as-code.md#gate-2).
:::

## Summary (2 minutes)

You proposed a target for 20 identities, checked the owners' dispositions, read two waves and their rollback, and scoped Workload ID Premium. Gate 2 isn't met on the fixtures, and you can say why.

**The evidence an ISSO keeps** for G2 from this module: `proposals.json`, `decisions.json`, `waves.json`, `workload-id-premium.json`, `findings.json`, `gate2.json` and the `manifest.json` that hashes them and the inputs, dated. Before shipping, work through the chapter's [Checklist](../../project-plans/developer-workbooks/non-person-identity/03-the-migration-path-matrix-as-code.md#checklist).

**Next:** [Module 4: Set the credential rules](04-credential-rules.md).
