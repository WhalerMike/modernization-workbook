---
title: "Module 12: Migrate a service account, from a user account to a gMSA, a dMSA or Microsoft Entra"
description: "The companion guide Service Accounts, with the developer workbook's Chapters 05 and 06: compare the kinds of service identity, choose a target with the decision path, follow Microsoft Learn's steps for a user account to a gMSA, to a Windows Server 2025 dMSA and to a Microsoft Entra workload identity, and see the kit plan the same moves on fixtures, approved by hash, with a 30-day parallel run and never a delete. About 65 minutes, with a lab on fixtures and a test domain lab."
doc-type: training-module
research-status: draft
research-type: training module
research-book: "Books 02, 04"
series-order: 12
review-status: approved
reviewed-sha256: e27c1723a1c924dd14fa98f5376a49c1cfe5e732d65bc7c1489c057baf6174cd
last-reviewed: 2026-12-06
---
# Module 12: Migrate a service account, from a user account to a gMSA, a dMSA or Microsoft Entra {.unnumbered}

*Part of the [Non-Person Identity learning path](index.md). The companion guide [*Service Accounts: From User Accounts to gMSAs to Microsoft Entra Workload Identities*](../../books/guides/service-account-migration.md), with workbook [Chapter 06](../../project-plans/developer-workbooks/non-person-identity/06-gmsa-dmsa-and-the-kerberos-island.md) and [Chapter 05](../../project-plans/developer-workbooks/non-person-identity/05-workload-identity-federation-and-managed-identities.md). About 65 minutes.*

**Watch:** the narrated deck for this module: [Deck](https://github.com/WhalerMike/modernization-workbook/tree/main/presentations/training-npi-module-12) · [▶ Watch](../../presentations/watch.html?v=Training_NPI_Module_12_Narrated) (about 15 minutes, captions) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/Training_NPI_Module_12_Narrated.mp4) · [Script](https://github.com/WhalerMike/modernization-workbook/blob/main/presentations/training-npi-module-12/Training_NPI_Module_12_Narration_Script.md) · [Captions](https://github.com/WhalerMike/modernization-workbook/blob/main/presentations/training-npi-module-12/Training_NPI_Module_12_Narrated.vtt).

**Also:** the guide's narrated deck, about 27 minutes, with captions: [▶ Watch](../../presentations/watch.html?v=Guide_Service_Account_Migration_Narrated) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/Guide_Service_Account_Migration_Narrated.mp4) · [Script](https://github.com/WhalerMike/modernization-workbook/blob/main/presentations/guide-service-account-migration/Guide_Service_Account_Migration_Narration_Script.md) · [Captions](https://github.com/WhalerMike/modernization-workbook/blob/main/presentations/guide-service-account-migration/Guide_Service_Account_Migration_Narrated.vtt). The deck: [Deck](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/Guide_Service_Account_Migration.pptx) · [Narrated deck](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/Guide_Service_Account_Migration_Narrated.pptx).

## Introduction (3 minutes)

A service account's password is the one nobody changes, because changing it breaks something. Modules 7 and 8 taught the kit's plans for converting those accounts. This module takes one account at a time and walks it through each move by hand, with Microsoft Learn's own commands, so you know what the plans send before you approve one: a user account to a group managed service account (gMSA), the same account to a Windows Server 2025 delegated managed service account (dMSA), and an account to a Microsoft Entra workload identity once the workload moves or gains a cloud path. Then you watch the kit plan the same moves on fixtures.

Take it after Module 8, or on its own when you have one account to move. It adds no gate of its own: its moves are Gate G5's, and its rules are the track's.

**The federal requirement.** The guide's [Federal requirements and evidence](../../books/guides/service-account-migration.md#evidence) table has a row for every step; these are the rows this module practices:

| Step | Requirement it supports | KSI | Evidence the ISSO keeps |
|---|---|---|---|
| A3, B1 Create | AC-6 Least Privilege; IA-5 Authenticator Management; CM-3 Configuration Change Control | KSI-IAM-ELP; KSI-IAM-APM; KSI-CMT-LMC | The approved plan, with its SailPoint request and ServiceNow change, and the apply run's manifest (Chapter 06); `Get-ADServiceAccount` output |
| A4 Install and test | AC-6 | KSI-IAM-ELP | `Test-ADServiceAccount` `True` per host; `password-retrievers.json` |
| A6, B3 Parallel run and complete | AC-2(3) Disable Accounts; IA-5 | KSI-IAM-AAM; KSI-IAM-SNU | `HostChangedOn` or `MigrationStartedOn`; the disable or complete in the apply manifest |
| C1 to C4 Cloud identity | IA-9 Service Identification and Authentication (tailored in); IA-5; AC-6 | None for IA-9; KSI-IAM-SNU; KSI-IAM-ELP | Chapter 05's plan and apply manifests; Graph grants and role assignments |
| Island | CM-8 System Component Inventory; AC-2 Account Management | KSI-PIY-GIV; KSI-IAM-SNU | Chapter 06's `island-list.csv` |

KSIs are FedRAMP 20x indicators for cloud service providers. The agency lines this evidence up with what its providers report against them; it doesn't report KSIs itself. Which file supports which indicator is the program's mapping *(design guidance)*, as the guide says.

## Learning objectives (1 minute)

After this module, you'll be able to:

- compare a user account used as a service with an sMSA, a gMSA, a dMSA, a managed identity, an app registration with a certificate and a federated credential: who holds the credential, where it runs and how exposed it is to Kerberoasting;
- choose a target for a workload with the guide's decision path, and name the Chapter 03 disposition it lines up with;
- follow Learn's steps to move a user account to a gMSA and to a dMSA, with the checks that come before the switch and the rollback after it;
- say what moves to Microsoft Entra ID, what can't, and why a hybrid workload keeps both;
- match each step to the kit's plan action, and show that the plan runs only by its approved hash and never deletes.

## Prerequisites (1 minute)

- [Module 3](03-decide-the-target.md): the dispositions the decision path lines up with.
- [Module 8](08-gmsa-dmsa-and-the-kerberos-island.md) is recommended: this module reruns part of its lab and explains the Learn steps behind it.

## Unit 1: The kinds of service identity, and the decision path (8 minutes)

Read in the guide:

- [The kinds of service identity compared](../../books/guides/service-account-migration.md#comparison): the table, then the three things it makes plain. Note who manages each credential, and which kinds speak Kerberos.
- [The decision path](../../books/guides/service-account-migration.md#decision-path): questions 1 to 8 in order, the first "yes" is the target (a hybrid workload at question 4 takes two), then question 9 for the Kerberos island, each with its Chapter 03 disposition.
- [What the workbook recommends for every migration](../../books/guides/service-account-migration.md#rules): two owners and a sponsor, a reviewed disposition first, a 30-day parallel run, no client secrets, no privileged groups, and reviewed changes.

![The decision path this unit reads: questions 1 to 8 in order, the first yes is the target, a hybrid workload at question 4 takes a second disposition, and question 9 asks every target from questions 5 to 8 about the Kerberos island.](../../images/diagrams/guides/svg/service-identity-decision-path.svg){#fig-service-identity-decision-path fig-alt="A top-to-bottom ladder of eight questions, each with a yes arrow to its target on the right and a no arrow down to the next question. Question 1: disabled, unused, or no owner after inventory? Yes: retire it through the decommission process. Question 2: runs on an Azure resource, or moving to one? Yes: a managed identity, user-assigned preferred. Question 3: runs in CI/CD or on a platform with its own OIDC issuer? Yes: a federated credential, on an app registration or a user-assigned managed identity. Question 4: stays on premises but calls Microsoft Graph or Azure APIs? Yes: the Arc-enabled server's system-assigned managed identity, otherwise an app registration with a certificate; a dashed arrow labeled also needs Kerberos, a second disposition, leads from this target to question 5. Question 5: already a gMSA or dMSA, staying on premises? Yes, in amber: Keep, a time-limited exception, with an SPN owner and an end date no later than program G5. Question 6: must it stay a traditional account, because the service supports no managed account (an account with unconstrained delegation is moved to constrained delegation first, never kept)? Yes, in amber: KeepKerberos, a time-limited exception the authorizing official accepts, with an SPN owner and an end date by the standard's rule. Question 7: needs Kerberos, with a Windows Server 2025 domain controller and every host on 2025? Yes, in green: a dMSA, migrated from the old account, Migration B. Question 8: needs Kerberos in any other case, an sMSA too? Yes, in green: a gMSA, Migration A; an sMSA is replaced by a gMSA. Below, a violet card for question 9, asked for every target from questions 5 to 8: needs Kerberos to a resource with no Entra equivalent? If yes, it also goes on the Kerberos island list, with its end date, until that resource is retired or replatformed."}

## Unit 2: Migrations A and B, by hand (12 minutes)

Read in the guide:

- [Migration A: a user account to a gMSA](../../books/guides/service-account-migration.md#migration-a), steps A1 to A7 and its rollback. Watch for the order: one KDS root key for the forest and its 10-hour wait, then create, install and test on every host, then switch the workload and move the SPNs in one window.
- [Migration B: a user account to a dMSA](../../books/guides/service-account-migration.md#migration-b): Learn's limits first, then create, start, wait at least two ticket lifetimes and complete. The program's 30 days covers four.
- [Special cases Learn documents](../../books/guides/service-account-migration.md#special-cases): skim the table, and stop on failover clusters and Microsoft Entra Domain Services.

## Unit 3: Migration C, and what can't move (8 minutes)

Read in the guide:

- [Migration C: from AD to a Microsoft Entra workload identity](../../books/guides/service-account-migration.md#migration-c): Learn's order of preference for a credential, then the four targets (a user-assigned managed identity, an Arc-enabled server's identity, an app registration with a certificate, workload identity federation), the retirement, **What can't move** and the rollback.
- [Dangers and how to avoid them](../../books/guides/service-account-migration.md#dangers).
- The scripted versions: Chapter 06's [check and plan](../../project-plans/developer-workbooks/non-person-identity/06-gmsa-dmsa-and-the-kerberos-island.md#the-check-and-the-plan) and [what Learn's samples leave to you](../../project-plans/developer-workbooks/non-person-identity/06-gmsa-dmsa-and-the-kerberos-island.md#what-it-leaves-to-you); Chapter 05's [plan](../../project-plans/developer-workbooks/non-person-identity/05-workload-identity-federation-and-managed-identities.md#the-plan).

## Exercise: Lab 1, fixtures, no tenant (20 minutes)

This lab reruns parts of the workbook's [Chapter 06, Lab 1](../../project-plans/developer-workbooks/non-person-identity/06-gmsa-dmsa-and-the-kerberos-island.md#lab-1-fixtures-no-tenant) and [Chapter 05, Lab 1](../../project-plans/developer-workbooks/non-person-identity/05-workload-identity-federation-and-managed-identities.md#lab-1-fixtures-no-tenant), which explain each result, to show where each of the guide's migrations sits in the kit. The domain and tenant are fictional, nothing signs in, and nothing is sent.

<!-- labs:begin lab-1-commands (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-note #lab-1-commands collapse="false" title="Every command in Lab 1"}
Every command in this lab, in order. Each step below says what it does and what to look for.

```powershell
Set-Location C:\FMWLabs\non-person-identity-code\non-person-identity

$Run = "C:\FMWLabs\results\non-person-identity-12-service-account-migration\lab1\$(Get-Date -AsUTC -Format 'yyyy-MM-ddTHHmmssZ')"
New-Item -ItemType Directory -Path $Run -Force | Out-Null
$Run

# Step 1: Make the runs Chapter 06 reads
./Invoke-NpiInventory.ps1 -Cloud gcc -FixturePath tests/fixtures/estate.json -OutputPath "$Run\inventory" | Out-Null
./Invoke-NpiOwnership.ps1 -Cloud gcc -RegisterRun "$Run\inventory" -FixturePath tests/fixtures/estate.json -InputPath tests/fixtures/inputs -OutputPath "$Run\ownership" | Out-Null
./Invoke-NpiMatrix.ps1 -Cloud gcc -RegisterRun "$Run\inventory" -OwnershipRun "$Run\ownership" -InputPath tests/fixtures/ch03/inputs -FixturePath tests/fixtures/estate.json -SkuFixturePath tests/fixtures/ch03/subscribed-skus.json -OutputPath "$Run\matrix" | Out-Null

# Step 2: See Learn's gMSA, dMSA and KDS steps run against the stand-ins
(Invoke-Pester -Path tests/KerberosIslandSamples.Tests.ps1 -Output None -PassThru).Tests | ForEach-Object { "$($_.Result)  $($_.Name)" }

# Step 3: Check the Kerberos accounts and build the plan
./Invoke-NpiKerberosIsland.ps1 -Cloud gcc -RegisterRun "$Run\inventory" -MatrixRun "$Run\matrix" -ProgramDatesPath tests/fixtures/ch03/inputs/program-dates.json -FixturePath tests/fixtures/estate.json -KerberosFixturePath tests/fixtures/ch06/ad-kerberos.json -InputPath tests/fixtures/ch06/inputs -OutputPath "$Run\kerberos"

# Step 4: Read the two migrations the plan sends
(Get-Content "$Run\kerberos\kerberos-plan.json" -Raw | ConvertFrom-Json).actions | Where-Object Account -in 'svc-intranet', 'svc-hrsync' | Select-Object Action, Account, Cmdlet, Params | ConvertTo-Json -Depth 4

# Step 5: Dry-run the plan with its approved hash, as the pipeline
$sha = (Get-FileHash "$Run\kerberos\kerberos-plan.json" -Algorithm SHA256).Hash.ToLower()
./Invoke-NpiKerberosIslandAction.ps1 -PlanPath "$Run\kerberos\kerberos-plan.json" -ApprovedSha256 $sha -RunAs Pipeline -FixturePath tests/fixtures/estate.json -KerberosFixturePath tests/fixtures/ch06/ad-kerberos.json -OutputPath "$Run\kerberos-dryrun"

# Step 6: Build Chapter 05's conversion plan (Migration C)
./Invoke-NpiFederation.ps1 -Cloud gcc -ConversionsPath tests/fixtures/ch05/conversions.json -CutoverLogPath tests/fixtures/ch05/cutover-log.csv -FixturePath tests/fixtures/ch05/tenant.json -OutputPath "$Run\federation"

# Step 7: Read what each conversion replaces, and its parallel run
Get-Content "$Run\federation\conversion-records.json" -Raw | ConvertFrom-Json | ForEach-Object { [pscustomobject]@{ Id = $_.ConversionId; Legacy = $_.Legacy; Target = $_.TargetKind; Run = $_.ParallelRun.Status; Day = $_.ParallelRun.Day } } | Format-Table

# After the steps
Get-ChildItem C:\FMWLabs\results\non-person-identity-12-service-account-migration\lab1 -Name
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
$Run = "C:\FMWLabs\results\non-person-identity-12-service-account-migration\lab1\$(Get-Date -AsUTC -Format 'yyyy-MM-ddTHHmmssZ')"
New-Item -ItemType Directory -Path $Run -Force | Out-Null
$Run
```

Expected output, where `<run>` is your start time, such as `2026-11-25T143005Z`:

```text
C:\FMWLabs\results\non-person-identity-12-service-account-migration\lab1\<run>
```

The run's date is only the folder's name. The data's dates are the fixtures' own, which stay the same, so every run's results match this page. The results folder sits outside the kit, so unzipping a newer copy of the kit never touches it.

Prefer Git Bash? Go to the folder with `cd /c/FMWLabs/non-person-identity-code/non-person-identity`, then type `pwsh` to start PowerShell 7 and make the run folder there, as above: every step is a PowerShell command, and a `$Run` made in Git Bash wouldn't reach PowerShell. In a clone of the repository, use the `examples` folder of the same name.

<!-- lab-setup:end -->

1. **Make the runs Chapter 06 reads:**

    ```powershell
    ./Invoke-NpiInventory.ps1 -Cloud gcc -FixturePath tests/fixtures/estate.json -OutputPath "$Run\inventory" | Out-Null
    ./Invoke-NpiOwnership.ps1 -Cloud gcc -RegisterRun "$Run\inventory" -FixturePath tests/fixtures/estate.json -InputPath tests/fixtures/inputs -OutputPath "$Run\ownership" | Out-Null
    ./Invoke-NpiMatrix.ps1 -Cloud gcc -RegisterRun "$Run\inventory" -OwnershipRun "$Run\ownership" -InputPath tests/fixtures/ch03/inputs -FixturePath tests/fixtures/estate.json -SkuFixturePath tests/fixtures/ch03/subscribed-skus.json -OutputPath "$Run\matrix" | Out-Null
    ```

    It prints nothing. The three folders hold Chapter 01's register, Chapter 02's owners and Chapter 03's dispositions: no account moves without its disposition.

2. **See Learn's gMSA, dMSA and KDS steps run against the stand-ins:**

    ```powershell
    (Invoke-Pester -Path tests/KerberosIslandSamples.Tests.ps1 -Output None -PassThru).Tests | ForEach-Object { "$($_.Result)  $($_.Name)" }
    ```

    Expected output:

    ```text
    Passed  creates a dMSA with New-ADServiceAccount -CreateDelegatedServiceAccount and AES256: the model for CreateDmsa
    Passed  runs with placeholder names, and names the account differently in each step
    Passed  grants password retrieval to one machine typed by hand
    Passed  sets msDS-DelegatedMSAState with -Properties, which Set-ADServiceAccount doesn't take: it fails as published
    Passed  starts the migration with Start-ADServiceAccountMigration and a distinguished name: the model for StartDmsaMigration
    Passed  restarts every running service on the host, not only the ones that run as the account
    Passed  writes the registry on the host: a host step, outside Active Directory
    Passed  completes with the same two parameters, with no waiting step between start and complete
    Passed  warns never to delete the original account, and offers Undo and Reset
    Passed  checks the KDS root key with Get-KdsRootKey, which returns the root key value itself
    Passed  offers Add-KdsRootKey backdated 10 hours, which the KDS page reserves for a test environment with one domain controller
    Passed  states the limits the plan enforces: no MSA or gMSA to dMSA, unconstrained delegation stops, every host must support dMSA
    Passed  creates a gMSA with its retrievers at creation: the model for CreateGmsa
    Passed  gives templates with angle-bracket placeholders that don't parse as PowerShell
    Passed  sets no Kerberos encryption type on the gMSA
    Passed  leaves installing and uninstalling the gMSA to a person on each host
    Passed  ends its move to a gMSA by deleting the old service account identity
    ```

    Seventeen tests, each a fact about one of Learn's published procedures. Match them to the guide: B1 skips Learn's `msDS-DelegatedMSAState` step because it fails as published; B2 restarts only the service that uses the account; A3 adds `AES256`, which Learn's gMSA sample leaves out; A4 is a person's step on each host; and A7 disables the old account where Learn's Entra page deletes it.

3. **Check the Kerberos accounts and build the plan:**

    ```powershell
    ./Invoke-NpiKerberosIsland.ps1 -Cloud gcc -RegisterRun "$Run\inventory" -MatrixRun "$Run\matrix" -ProgramDatesPath tests/fixtures/ch03/inputs/program-dates.json -FixturePath tests/fixtures/estate.json -KerberosFixturePath tests/fixtures/ch06/ad-kerberos.json -InputPath tests/fixtures/ch06/inputs -OutputPath "$Run\kerberos"
    ```

    Expected output:

    ```text
    Kerberos accounts: 9 in scope; KDS root key Ready
    Findings: 6 Finding, 1 Warn, 2 Info
    Plan: 10 actions, 5 of them writes (1 CompleteDmsaMigration, 2 CreateGmsa, 2 SetRetrievers); nothing sent
    Run by: 1 person, 4 pipeline
    Island list: 6 accounts, 4 ready for P4.6; hand-off ready: False
    Reconciliation (D11 KerberosIsland): 1 HandedOff, 4 OnIslandList, 1 Unreconciled
    Plan SHA-256: a15bb0f11eb277056bb076fdbe5ee8c27e11dde42c872a954d9b63293d81f071
    ```

    `KDS root key Ready` is the guide's step A2: the check reads the key's start time, with a delegated read, and never creates a key.

4. **Read the two migrations the plan sends:**

    ```powershell
    (Get-Content "$Run\kerberos\kerberos-plan.json" -Raw | ConvertFrom-Json).actions | Where-Object Account -in 'svc-intranet', 'svc-hrsync' | Select-Object Action, Account, Cmdlet, Params | ConvertTo-Json -Depth 4
    ```

    Expected output:

    ```text
    [
      {
        "Action": "CompleteDmsaMigration",
        "Account": "svc-hrsync",
        "Cmdlet": "Complete-ADServiceAccountMigration",
        "Params": {
          "Identity": "dmsa-hrsync$",
          "SupersededAccount": "CN=svc-hrsync,OU=Service Accounts,DC=corp,DC=contoso,DC=example"
        }
      },
      {
        "Action": "CreateGmsa",
        "Account": "svc-intranet",
        "Cmdlet": "New-ADServiceAccount",
        "Params": {
          "Name": "gmsa-intranet",
          "DNSHostName": "gmsa-intranet.corp.contoso.example",
          "Path": "OU=Service Accounts,DC=corp,DC=contoso,DC=example",
          "PrincipalsAllowedToRetrieveManagedPassword": [
            "CN=DL-gMSA-intranet-Hosts,OU=Groups,DC=corp,DC=contoso,DC=example"
          ],
          "KerberosEncryptionType": "AES256",
          "ManagedPasswordIntervalInDays": 30
        }
      }
    ]
    ```

    `CreateGmsa` for `svc-intranet` is the guide's step A3 under the [managed service account standard](../../books/guides/msa-request-pack.md#msa-standard): a name, its DNS host name, the service-account OU (`-Path`), its one domain local group of hosts, `DL-gMSA-intranet-Hosts`, as the retrievers, `AES256` and the 30-day interval stated at creation. It isn't outbound-only, because it takes over `svc-intranet`'s SPNs. `CompleteDmsaMigration` for `svc-hrsync` is step B3, with the dMSA and the superseded account's distinguished name; its migration started 40 days before, more than the program's 30.

5. **Dry-run the plan with its approved hash, as the pipeline:**

    ```powershell
    $sha = (Get-FileHash "$Run\kerberos\kerberos-plan.json" -Algorithm SHA256).Hash.ToLower()
    ./Invoke-NpiKerberosIslandAction.ps1 -PlanPath "$Run\kerberos\kerberos-plan.json" -ApprovedSha256 $sha -RunAs Pipeline -FixturePath tests/fixtures/estate.json -KerberosFixturePath tests/fixtures/ch06/ad-kerberos.json -OutputPath "$Run\kerberos-dryrun"
    ```

    Expected output:

    ```text
    DryRun as Pipeline: 1 Refused, 4 WouldSend
      WouldSend  pipeline SetRetrievers         gmsa-ops$       Set-ADServiceAccount
      WouldSend  pipeline SetRetrievers         gmsa-web$       Set-ADServiceAccount
      WouldSend  pipeline CreateGmsa            msa-print01$    New-ADServiceAccount
      Refused    person   CompleteDmsaMigration svc-hrsync      Complete-ADServiceAccountMigration
      WouldSend  pipeline CreateGmsa            svc-intranet    New-ADServiceAccount
    ```

    The workbook's recommended rule that changes are reviewed: the write path sends only a plan whose SHA-256 was approved. The pipeline's gMSA sends the gMSA creations and retriever changes; the dMSA's completion, step B3, needs Domain Admins, so it's a person's and the pipeline refuses it ([recommendation WD-163](../../about/decision-register.md#wd-163)). `msa-print01$` is an sMSA, so it goes to a gMSA, never to a dMSA. No action deletes anything.

6. **Build Chapter 05's conversion plan (Migration C):**

    ```powershell
    ./Invoke-NpiFederation.ps1 -Cloud gcc -ConversionsPath tests/fixtures/ch05/conversions.json -CutoverLogPath tests/fixtures/ch05/cutover-log.csv -FixturePath tests/fixtures/ch05/tenant.json -OutputPath "$Run\federation"
    ```

    Expected output:

    ```text
    Conversions: 8 in 2 wave(s); token exchange tests: 4 passed, 2 failed
    Findings: 7 Finding, 1 Warn
    Plan: 20 actions, 4 of them writes (2 CreateCredential, 1 CreateIdentity, 1 DisableLegacy); nothing sent
    Parallel runs: conv-01 ReadyToDisableLegacy; conv-02 AwaitingCutover; conv-03 AwaitingCutover; conv-04 AwaitingCutover; conv-05 AwaitingCutover; conv-06 AwaitingCutover; conv-07 ParallelRunning; conv-08 LegacyStillInUse
    Plan SHA-256: 5ec0a52c70dc49ac6904c6923ac9b292e3c312d38594b6210cc9178c9f188bf2
    ```

7. **Read what each conversion replaces, and its parallel run:**

    ```powershell
    Get-Content "$Run\federation\conversion-records.json" -Raw | ConvertFrom-Json | ForEach-Object { [pscustomobject]@{ Id = $_.ConversionId; Legacy = $_.Legacy; Target = $_.TargetKind; Run = $_.ParallelRun.Status; Day = $_.ParallelRun.Day } } | Format-Table
    ```

    Expected output:

    ```text
    Id      Legacy                               Target              Run                  Day
    --      ------                               ------              ---                  ---
    conv-01 svc-hrsync                           managedIdentity     ReadyToDisableLegacy  40
    conv-02 Payroll Export secret payroll-2026   federatedCredential AwaitingCutover
    conv-03 svc-intranet                         federatedCredential AwaitingCutover
    conv-04 svc-webfront                         managedIdentity     AwaitingCutover
    conv-05 Mail Automation secret mail-secret   certificate         AwaitingCutover
    conv-06 svc-mailer                           certificate         AwaitingCutover
    conv-07 svc-batch                            managedIdentity     ParallelRunning       15
    conv-08 Legacy Reports secret reports-secret federatedCredential LegacyStillInUse      59
    ```

    Five AD accounts and three client secrets, each going to a managed identity, a federated credential or a certificate, and the plan holds each to Learn's order of preference: `conv-06` gives an Azure Functions app a certificate where a managed identity is available, and Chapter 05 flags it (NPI-WIF-01). `conv-01` has run 40 days on its user-assigned managed identity, so Chapter 05 shows its old account ready to disable. That row exercises the parallel run only: the program's target for `svc-hrsync` is a dMSA ([recommendation WD-123](../../about/decision-register.md#wd-123)), the `CompleteDmsaMigration` in step 4, so don't take it through the guide's step C5. `conv-08`'s old secret still signs in on day 59, so it stays. `svc-intranet` is in both plans: in Chapter 06's fixture it runs an IIS application pool on two hosts and gets a gMSA; in Chapter 05's it also deploys the intranet site from GitHub Actions and gets a federated credential. Each use gets its own target, as the guide's decision path says for a hybrid workload.

<!-- lab-setup:begin lab-1-close (generated by scripts/generate_labs.py from data/lab-setup.yml; not part of the reviewed page) -->

Nothing to clean up: the kit's folder is as you unzipped it, and this run's results stay in `$Run`. List every run you've made of this lab:

```powershell
Get-ChildItem C:\FMWLabs\results\non-person-identity-12-service-account-migration\lab1 -Name
```

Expected output: one line per run, oldest first, the last one this run:

```text
<run>
```

<!-- lab-setup:end -->

## Exercise: Lab 2, your test domain (5 minutes to read)

*Not run by the authors.* Two ways to do the moves for real, in a test domain, never production:

<!-- labs:begin module-lab-2-commands (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-note #module-lab-2-commands collapse="false" title="The Lab 2 commands, against your test environment"}
Every command in [Chapter 06, Lab 2](../../project-plans/developer-workbooks/non-person-identity/06-gmsa-dmsa-and-the-kerberos-island.md#lab-2-test-domain), in order, against your test environment, never production.

Replace each `<placeholder>` with your test environment's value.

The chapter's steps say what each command does and what to look for.

```powershell
# Step 1: Make two test accounts, and record their dispositions in Chapter 03
Connect-MgGraph -Environment Global -TenantId <tenant-id> -ClientId <inventory-app-id> -CertificateThumbprint <inventory-thumbprint>
Connect-AzAccount -ServicePrincipal -Environment AzureCloud -Tenant <tenant-id> -ApplicationId <inventory-app-id> -CertificateThumbprint <inventory-thumbprint>
./Invoke-NpiInventory.ps1 -Cloud gcc -TenantId <tenant-id> -Domain <test-domain> -OutputPath out/inventory-test

# Step 1: Make two test accounts, and record their dispositions in Chapter 03
New-Item -ItemType Directory -Force <inputs>, <ownership-inputs>, <matrix-inputs> | Out-Null
foreach ($f in 'application-owners', 'igo-confirmations', 'owner-claims', 'service-records') { Get-Content tests/fixtures/inputs/$f.csv -TotalCount 1 | Set-Content <ownership-inputs>/$f.csv }
Add-Content <ownership-inputs>/application-owners.csv '<test-account>,<your-upn>,TEST-0003', '<test-msa>$,<your-upn>,TEST-0003'
Add-Content <ownership-inputs>/service-records.csv 'TEST-0003,NPI test Kerberos service,Active,false'
./Invoke-NpiOwnership.ps1 -Cloud gcc -RegisterRun out/inventory-test -InputPath <ownership-inputs> -OutputPath out/kerberos-test-ownership

# Step 1: Make two test accounts, and record their dispositions in Chapter 03
foreach ($f in 'workloads', 'dispositions', 'waves') { Get-Content tests/fixtures/ch03/inputs/$f.csv -TotalCount 1 | Set-Content <matrix-inputs>/$f.csv }
$d = Get-Content tests/fixtures/ch03/inputs/program-dates.json -Raw | ConvertFrom-Json; $d.d08LegacyAuthEndDate = '<test-d08>'; $d.g5AdRetired = '<test-g5>'; $d.d11.islandEndOfLife = '<island-eol>'; $d | ConvertTo-Json -Depth 5 | Set-Content <matrix-inputs>/program-dates.json
$reg = Get-Content out/inventory-test/register.json -Raw | ConvertFrom-Json; $today = Get-Date -Format yyyy-MM-dd
$acct = ($reg | Where-Object Name -eq '<test-account>').IdentityId; $msa = ($reg | Where-Object Name -eq '<test-msa>$').IdentityId
Add-Content <matrix-inputs>/workloads.csv "$acct,OnPremKerberos,,Yes,,<your-upn>", "$msa,OnPremKerberos,,Yes,,<your-upn>"
Add-Content <matrix-inputs>/dispositions.csv "$acct,Replatform,dMSA,1,<your-upn>,$today,,,,", "$msa,Replatform,gMSA,1,<your-upn>,$today,,,,"
Add-Content <matrix-inputs>/waves.csv "1,Test wave,$today,30,<spn-owner-upn>,$today"
./Invoke-NpiMatrix.ps1 -Cloud gcc -RegisterRun out/inventory-test -OwnershipRun out/kerberos-test-ownership -InputPath <matrix-inputs> -OutputPath out/kerberos-test-matrix

# Step 1: Make two test accounts, and record their dispositions in Chapter 03
New-ADGroup -Name '<retriever-group>' -GroupScope DomainLocal -GroupCategory Security -Path '<groups-ou>' -Server <test-dc>
Add-ADGroupMember -Identity '<retriever-group>' -Members '<member-server>$' -Server <test-dc>
Get-ADGroup -Identity '<retriever-group>' -Server <test-dc> | Select-Object Name, GroupScope, DistinguishedName

# Step 1: Make two test accounts, and record their dispositions in Chapter 03
Get-Content tests/fixtures/ch06/inputs/kerberos-replatform.csv -TotalCount 1 | Set-Content <inputs>/kerberos-replatform.csv
Add-Content <inputs>/kerberos-replatform.csv '<test-account>,<new-dmsa>$,Service,<member-server>,<spn-owner-upn>,<end-date>,,,,,<request-id>,<change-record>,<dmsa-tags>', '<test-msa>$,<new-gmsa>$,<msa-workload>,<member-server>,<spn-owner-upn>,<end-date>,,,,,<request-id>,<change-record>,<gmsa-tags>'
@{ accounts = @{ '<new-gmsa>$' = @('<retriever-dn>') } } | ConvertTo-Json -Depth 5 | Set-Content <inputs>/password-retrievers.json
$a = Get-Content tests/fixtures/ch06/inputs/ad-standard.json -Raw | ConvertFrom-Json; $a.serviceAccountOu = '<service-account-ou>'; $a.holdingOu = '<holding-ou>'; $a | ConvertTo-Json | Set-Content <inputs>/ad-standard.json

# Step 2: Grant the read
$kds = "CN=Master Root Keys,CN=Group Key Distribution Service,CN=Services,$((Get-ADRootDSE -Server <test-dc>).configurationNamingContext)"
dsacls "\\<test-dc>\$kds" /G '<reader-account>:LC'
dsacls "\\<test-dc>\$kds" /G '<reader-account>:RP;msKds-UseStartTime' '<reader-account>:RP;msKds-CreateTime' /I:S
dsacls "\\<test-dc>\$kds" | Select-String -SimpleMatch '<reader-account>'

# Step 2: Grant the read
$kds = "CN=Master Root Keys,CN=Group Key Distribution Service,CN=Services,$((Get-ADRootDSE -Server <test-dc>).configurationNamingContext)"
Get-ADObject -SearchBase $kds -LDAPFilter '(objectClass=msKds-ProvRootKey)' -Properties msKds-UseStartTime, msKds-CreateTime -Server <test-dc> | Select-Object Name, msKds-UseStartTime, msKds-CreateTime

# Step 3: Run the check
./Invoke-NpiKerberosIsland.ps1 -Cloud gcc -RegisterRun out/inventory-test -MatrixRun out/kerberos-test-matrix -ProgramDatesPath <matrix-inputs>/program-dates.json -InputPath <inputs> -Server <test-dc> -OutputPath out/kerberos-test
Get-Content out/kerberos-test/kerberos-plan.json -Raw | ConvertFrom-Json | Select-Object -ExpandProperty actions | Format-Table Action, Account, Write, Cmdlet

# Step 3: Run the check
(Get-FileHash out/kerberos-test/kerberos-plan.json -Algorithm SHA256).Hash.ToLower()

# Step 4: Dry-run, then apply
./Invoke-NpiKerberosIslandAction.ps1 -PlanPath out/kerberos-test/kerberos-plan.json -ApprovedSha256 <sha> -RunAs Person -TestDomain -Server <test-dc> -OutputPath out/kerberos-test-dry
./Invoke-NpiKerberosIslandAction.ps1 -PlanPath out/kerberos-test/kerberos-plan.json -ApprovedSha256 <sha> -RunAs Person -TestDomain -Server <test-dc> -OutputPath out/kerberos-test-apply -Apply

# Step 5: Run the next plan
./Invoke-NpiKerberosIsland.ps1 -Cloud gcc -RegisterRun out/inventory-test -MatrixRun out/kerberos-test-matrix -ProgramDatesPath <matrix-inputs>/program-dates.json -InputPath <inputs> -Server <test-dc> -OutputPath out/kerberos-test-start
Get-Content out/kerberos-test-start/kerberos-plan.json -Raw | ConvertFrom-Json | Select-Object -ExpandProperty actions | Format-Table Action, Account, Write, Cmdlet

# Step 5: Run the next plan
./Invoke-NpiKerberosIslandAction.ps1 -PlanPath out/kerberos-test-start/kerberos-plan.json -ApprovedSha256 <sha2> -RunAs Person -Server <test-dc> -OutputPath out/kerberos-test-start-dry
./Invoke-NpiKerberosIslandAction.ps1 -PlanPath out/kerberos-test-start/kerberos-plan.json -ApprovedSha256 <sha2> -RunAs Person -Server <test-dc> -OutputPath out/kerberos-test-start-apply -Apply
$d = Import-Csv <inputs>/kerberos-replatform.csv
($d | Where-Object SamAccountName -eq '<test-account>').MigrationStartedOn = Get-Date -Format yyyy-MM-dd
$d | Export-Csv <inputs>/kerberos-replatform.csv -NoTypeInformation -UseQuotes AsNeeded

# Step 5: Run the next plan
New-ItemProperty -Path "HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System\Kerberos\Parameters" -Name "DelegatedMSAEnabled" -Value "1" -PropertyType "DWORD" -Force
Restart-Service -Name <test-service>

# Step 5: Run the next plan
Get-ADServiceAccount -Identity <new-dmsa> -Properties msDS-DelegatedMSAState -Server <test-dc> | Select-Object Name, msDS-DelegatedMSAState

# Step 6: Complete, or back out
./Invoke-NpiKerberosIsland.ps1 -Cloud gcc -RegisterRun out/inventory-test -MatrixRun out/kerberos-test-matrix -ProgramDatesPath <matrix-inputs>/program-dates.json -InputPath <inputs> -Server <test-dc> -OutputPath out/kerberos-test-complete

# Step 6: Complete, or back out
./Invoke-NpiKerberosIslandAction.ps1 -PlanPath out/kerberos-test-complete/kerberos-plan.json -ApprovedSha256 <sha3> -RunAs Person -Server <test-dc> -OutputPath out/kerberos-test-complete-dry
./Invoke-NpiKerberosIslandAction.ps1 -PlanPath out/kerberos-test-complete/kerberos-plan.json -ApprovedSha256 <sha3> -RunAs Person -Server <test-dc> -OutputPath out/kerberos-test-complete-apply -Apply
Get-ADUser -Identity <test-account> -Properties ServicePrincipalName -Server <test-dc> | Select-Object SamAccountName, Enabled, ServicePrincipalName
Get-ADServiceAccount -Identity <new-dmsa> -Properties ServicePrincipalName -Server <test-dc> | Select-Object Name, ServicePrincipalName

# Step 6: Complete, or back out
Undo-ADServiceAccountMigration -Identity <new-dmsa> -SupersededAccount "<test-account-dn>"
Enable-ADAccount -Identity <test-account>

# Step 6: Complete, or back out
Remove-Item -Recurse -Force out/kerberos-test*
```
:::

<!-- labs:end -->

- **By hand, one account:** the guide's [Migration A](../../books/guides/service-account-migration.md#migration-a), steps A1 to A7, with Learn's commands and the expected output after each one. You need a test domain with a KDS root key older than 10 hours, a test user account with an SPN, and a member server that runs a test service as it. Back out with the guide's **Rollback (A)**.
- **Through the kit:** the workbook's [Chapter 06, Lab 2](../../project-plans/developer-workbooks/non-person-identity/06-gmsa-dmsa-and-the-kerberos-island.md#lab-2-test-domain), which makes a traditional test account, a test MSA and the gMSA's domain local retriever group, applies the plan as a person in the test domain (`-RunAs Person -TestDomain`), and runs a dMSA migration to completion on a Windows Server 2025 domain. Its step 6 backs it out.

## Knowledge check (5 minutes)

1. A workload stays on premises and needs Kerberos. The domain has a Windows Server 2025 domain controller, but one of the two hosts that run the service is on Windows Server 2022. What's the target?
    a. A dMSA
    b. A gMSA
    c. A user-assigned managed identity
    d. Keep the user account with a longer password
2. How many KDS root keys does a forest need?
    a. One per domain
    b. One per domain controller
    c. One for the forest; more than one makes gMSAs fail after a password rotation
    d. One per gMSA
3. `Test-ADServiceAccount` returns `False` on one host. What do you do?
    a. Switch the service anyway and watch the logs
    b. Fix the host first: it isn't an allowed retriever, its group membership isn't current, or it doesn't support the account's encryption types
    c. Add the host to Domain Admins
    d. Create a second KDS root key
4. Learn's Entra page ends a move to a gMSA by deleting the old account. What does the program do?
    a. The same, right after the switch
    b. Disables it after a clean 30-day parallel run, and deletes it only later through the decommission process
    c. Leaves it enabled for good
    d. Resets its password and keeps both
5. A workload reads a file share with Kerberos and also calls Microsoft Graph, on a host with no Azure Arc agent. Where does it end up?
    a. A Microsoft Entra managed identity for both
    b. A gMSA or dMSA for the file share, and an app registration with a certificate for Graph
    c. An app registration with a client secret for both
    d. Nothing changes until the file share is retired

::: {.callout-tip collapse="true"}
## Check your answers
1. **b.** A dMSA needs every host that uses it on Windows Server 2025; otherwise the target is a gMSA. Taught in [The decision path](../../books/guides/service-account-migration.md#decision-path) and Migration B's [limits](../../books/guides/service-account-migration.md#migration-b).
2. **c.** Taught in [Migration A](../../books/guides/service-account-migration.md#migration-a), step A2, and [Dangers](../../books/guides/service-account-migration.md#dangers).
3. **b.** Taught in [Migration A](../../books/guides/service-account-migration.md#migration-a), step A4.
4. **b.** The workbook recommends the stricter reading. Taught in [What the workbook recommends for every migration](../../books/guides/service-account-migration.md#rules).
5. **b.** Nothing in Microsoft Entra ID speaks Kerberos for a service, and a managed identity needs an Azure resource or an Arc-enabled server. Taught in [The kinds of service identity compared](../../books/guides/service-account-migration.md#comparison) and [Migration C](../../books/guides/service-account-migration.md#migration-c), step C3 and **What can't move**.
:::

## Summary (2 minutes)

You compared the kinds of service identity, chose targets with the decision path, read Learn's steps for a user account to a gMSA, a dMSA and a Microsoft Entra workload identity, and saw the kit plan the same moves: a gMSA with the guide's four parameters, a dMSA migration completed after its parallel run, five AD accounts and three secrets converted in Learn's order of preference, and every plan sent only by its approved hash.

**The evidence an ISSO keeps** for a migration: the guide's [evidence table](../../books/guides/service-account-migration.md#evidence) by step, with the kit's `kerberos-plan.json` and `plan.json` and their approved SHA-256, the apply manifests, `Test-ADServiceAccount` per host, and `island-list.csv` for what stays. Before you move an account, work through the guide's [Checklist](../../books/guides/service-account-migration.md#checklist).

**Next:** back to the [learning path](index.md), or [Module 11: Deploy to test, then production](11-deploying-to-test-and-production.md) if you haven't taken it.
