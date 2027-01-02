---
title: "Module 7: Access reviews of privileged roles"
description: "Workbook Chapter 07 and the plan's A2.7 and A3.7: define every privileged access review series as reviewed JSON (Entra roles, PRV group membership, Azure roles in preview), check each body (PA-AR-01 to PA-AR-14, including the guard that keeps the emergency accounts' Global Administrator on silence), dry-run and diff before -Apply, never delete, and read the decisions back as evidence (PA-AR-E01 to PA-AR-E08). About 55 minutes, with a lab on fixtures and a test tenant lab."
doc-type: training-module
research-status: draft
research-type: training module
research-book: "Book 04"
series-order: 7
review-status: approved
reviewed-sha256: 8b7ec285430f98100de52b009f74727cabe5453b0d3d0ef71347e8e7fc060e1c
last-reviewed: 2027-01-01
---
# Module 7: Access reviews of privileged roles {.unnumbered}

*Part of the [Privileged Access learning path](index.md). Plan Phase 2, task A2.7, and Phase 3, task A3.7. Workbook [Chapter 07](../../project-plans/developer-workbooks/privileged-access/07-access-reviews-of-privileged-roles.md). About 55 minutes.*

**Watch:** the narrated deck for this module: [Deck](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/Training_PA_Module_7.pptx) · [▶ Watch](../../presentations/watch.html?v=Training_PA_Module_7_Narrated) (about 13 minutes, captions) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/Training_PA_Module_7_Narrated.mp4) · [Script](https://github.com/WhalerMike/modernization-workbook/blob/main/presentations/training-pa-module-7/Training_PA_Module_7_Narration_Script.md) · [Captions](https://github.com/WhalerMike/modernization-workbook/blob/main/presentations/training-pa-module-7/Training_PA_Module_7_Narrated.vtt).

![The module in one picture.](../../images/diagrams/training/art/tr-pa-07-opening.png){#fig-tr-pa-07-opening fig-alt="Do They Still Need It? Module 7. Ask again and again. Step 1, Each role: Has its own review. Step 2, Tier 0: every month: The rest: every three months. Step 3, Someone who knows: Says keep, or remove. Step 4, It happens by itself: And we keep the answer. Nobody answered? Then the access goes away. But never the emergency accounts."}

## Introduction (3 minutes)

The approval gate controls the use of privilege. Reviews control who keeps the eligibility. Book 04 creates one recurring review per role, Tier 0 monthly and the rest quarterly, with auto-apply on and "remove access" when reviewers don't respond. A review set up by hand drifts: a reviewer leaves, a duration is shortened, auto-apply is switched off for one cycle and never back on.

In this module you define every privileged review series as code. You show a reviewer what a change will do before it reaches the tenant, apply it with the least permission that can, and hand the ISSO the decisions each review produced.

::: {.callout-important}
## The lockout check for this module
The emergency accounts hold Global Administrator as permanent active assignments. A review of Global Administrator that covers active assignments, with "remove access" on silence and auto-apply on, removes them if the reviewers miss one month.

- **PA-AR-06** fails a review that would do that. A review that covers the emergency accounts' Global Administrator uses "no change" on silence, and an unreviewed item becomes an evidence finding instead (PA-AR-E04). That's the owner's decision, and [Book 04, Chapter 08's Step 8](../../books/b04-access/08-pim-self-request-with-approval.md#step-8-access-reviews-of-eligibility) records the exception.
- **PA-AR-E08** reports an emergency account that a reviewer denied.
- `-Apply` refuses a plan with any Finding, and the code never deletes a series: deleting a definition deletes its decisions, which are evidence.
:::

**The federal requirement.** The review series and their decisions are the evidence for the plan's tasks A2.7 and A3.7. They support NIST SP 800-53 AC-6(7) (review of user privileges), AC-2 (account review), AC-5 (separation of duties) and AU-11 (retention). AC-6(7) and AC-2 leave the frequency to the organization; monthly for Tier 0 and quarterly for the rest is the workbook's recommendation for decision D-A6, which the agency makes *(design guidance)*. The full table is the chapter's [Federal requirements and evidence](../../project-plans/developer-workbooks/privileged-access/07-access-reviews-of-privileged-roles.md#federal-requirements-and-evidence).

| Requirement | KSI | Evidence |
|---|---|---|
| AC-6(7) and AC-2: every privileged role and PRV group has a series with reviewers who aren't the assignees, a fallback, auto-apply, justification and the tier's cadence | KSI-IAM-AAM, KSI-IAM-JIT | PA-AR-01, 02, 05, 08, 09 and 14 in `findings.json` |
| AC-6(7), AC-2 and AC-5: each decision, and what went wrong | KSI-IAM-AAM, KSI-IAM-JIT | `decisions.csv`, `instances.json`, and PA-AR-E01 to E08 in `findings.json` |
| AC-2: the emergency accounts stay usable | KSI-IAM-JIT | The PA-AR-06 refusal |
| CM-3: what a run would change, and an apply that never deletes | KSI-CMT-LMC, KSI-CMT-RMV | `plan.json` and `bodies/`; `results.json` |
| AU-11: the evidence exported before a series is deleted | KSI-MLA-OSM | The exported evidence folder, in the evidence store |
| AC-6, least privilege for each identity | KSI-IAM-ELP | `AccessReview.Read.All` and Reader to plan and read evidence; write only to apply |

KSIs are FedRAMP 20x indicators for cloud service providers. The agency authorizes its own system and lines this evidence up with what its providers report against them; it doesn't report KSIs itself ([Book 00, Appendix B](../../books/b00-orientation/appendix-b-engagement-archetype.md)).

## Learning objectives (1 minute)

After this module, you'll be able to:

- explain why privileged reviews belong in code, and what licensing they need;
- name the series the program defines and the cadence for each tier;
- explain the PA-AR-06 guard and why it changes the program's own setting;
- read a plan's actions: Create, Update, Replace, NoChange, Unmanaged and Conflict;
- read the evidence findings, PA-AR-E01 to PA-AR-E08.

## Prerequisites (1 minute)

- [Module 2](02-emergency-access-first.md): the emergency accounts PA-AR-06 protects.
- [Module 5](05-pim-for-groups.md): the PRV groups, each reviewed through its own membership series.

## Unit 1: Why reviews, and the series (8 minutes)

Read the chapter's [Why reviews, and why as code](../../project-plans/developer-workbooks/privileged-access/07-access-reviews-of-privileged-roles.md#why-reviews-and-why-as-code) and [What it costs, and where it runs](../../project-plans/developer-workbooks/privileged-access/07-access-reviews-of-privileged-roles.md#what-it-costs-and-where-it-runs). The program budgets Microsoft Entra ID Governance for every reviewer and every reviewed privileged user, the stricter of two Learn pages.

Then read [The reviewed JSON](../../project-plans/developer-workbooks/privileged-access/07-access-reviews-of-privileged-roles.md#the-reviewed-json) and [The bodies](../../project-plans/developer-workbooks/privileged-access/07-access-reviews-of-privileged-roles.md#the-bodies). Note:

- Seven series follow [Book 04, Chapter 09's schedule](../../books/b04-access/09-access-governance.md#cadence): Entra roles, PRV group membership (PIM for Groups reviews are in preview), and an Azure role series through a preview API. The Azure series is a Tier 0 series, so it runs monthly with the other Tier 0 roles; Chapter 09 puts the remaining Azure roles at quarterly.
- A role series covers users. Groups that hold the role are reviewed through their own membership series, and PA-AR-14 flags a group without one.

![One review instance, from Book 04, Chapter 09: a snapshot of access goes to reviewers, unanswered items fall to the fallback reviewer and then to the no-response default, auto-apply removes denials, and the decisions become evidence.](../../images/diagrams/b04-access/art/ch09-review-instance.png){#fig-ch09-review-instance fig-alt="Left to right. A gray box, instance starts, takes a snapshot of who holds the access. It feeds a purple box, reviewers decide, listing owner, manager, sponsor or self, with justification and recommendations. An orange box, fallback reviewer, receives items where there is no manager or owner, and feeds back into the reviewers box. The reviewers box feeds an orange box, no-response default, listing no change, remove, approve, or take recommendations. That feeds a green box, auto-apply, which removes denied access at the end of the instance. A dashed arrow from auto-apply leads to a gray box, evidence: results CSV, review history, audit records."}

## Unit 2: The checks, the plan and the evidence (10 minutes)

Read three sections:

- [The checks](../../project-plans/developer-workbooks/privileged-access/07-access-reviews-of-privileged-roles.md#the-checks): PA-AR-01 to PA-AR-14. PA-AR-01 is the first: no reviewers means Graph treats the review as a self-review.
- [The dry run, the diff and `-Apply`](../../project-plans/developer-workbooks/privileged-access/07-access-reviews-of-privileged-roles.md#the-dry-run-the-diff-and--apply): a scope change or a change of group reviewers is a Replace, which needs a person, because the update API doesn't take it.
- [The evidence](../../project-plans/developer-workbooks/privileged-access/07-access-reviews-of-privileged-roles.md#the-evidence): each decision becomes a row, and eight checks find missing series, overdue instances, denials not applied, silent defaults, approvals without a reason, self-reviews, bulk decisions, and a denied emergency account.

![What happens when a reviewer does not respond.](../../images/diagrams/guides/art/pa-impl-nobody-answers.png){#fig-pa-impl-nobody-answers fig-alt="What If Nobody Answers the Review? Silence has to mean something. Most roles: No answer? Take it away. They can ask again; Nothing is lost. Global Administrator: No answer? Leave it. Raise a flag. The emergency accounts are in here; You must not lose them. Nobody reviews their own access: Someone else has to look."}

## Exercise: Lab 1, fixtures, no tenant (25 minutes)

This is the workbook's [Lab 1](../../project-plans/developer-workbooks/privileged-access/07-access-reviews-of-privileged-roles.md#lab-1-fixtures-no-tenant).

<!-- labs:begin lab-1-commands (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-note #lab-1-commands collapse="false" title="Every command in Lab 1"}
Every command in this lab, in order. Each step below says what it does and what to look for.

```powershell
Set-Location C:\FMWLabs\privileged-access-code\privileged-access

$Run = "C:\FMWLabs\results\privileged-access-07-access-reviews\lab1\$(Get-Date -AsUTC -Format 'yyyy-MM-ddTHHmmssZ')"
New-Item -ItemType Directory -Path $Run -Force | Out-Null
$Run

# Step 1: Run Learn's tutorial against the fake
Invoke-Pester -Path tests/AccessReviews.Tests.ps1 -FullNameFilter '*(Learn), run as published*' -Output None -PassThru |
    Select-Object PassedCount, FailedCount

# Step 2: List each task's permissions
Import-Module ./powershell/PaAccessReviews/PaAccessReviews.psm1
'access-reviews-plan', 'access-reviews-apply', 'access-reviews-evidence' | ForEach-Object { Get-PaArRequiredPermission -Task $_ } |
    Format-Table Task, GraphPermissions, AzureRoles -AutoSize

# Step 3: Run the dry run
./Invoke-PaAccessReviews.ps1 -Cloud gcc -Mode Plan -ConfigPath tests/fixtures/ch07/access-reviews.json `
    -FixturePath tests/fixtures/ch07/tenant.json -AsOf 2026-10-30 -OutputPath "$Run\reviews-plan"

# Step 4: Read the diff
Get-Content "$Run\reviews-plan\plan.json" -Raw | ConvertFrom-Json | Format-Table name, action, @{ n = 'changes'; e = { $_.changes -join ', ' } }

# Step 5: Check Learn's body with the example's rules
. ./tests/AccessReviewsSampleHarness.ps1
Test-PaArDefinition -Body (Get-ArTutorialCreateRequest).Body -AsOf 2026-10-30 | Format-Table Rule, Severity

# Step 6: Apply in the fake
./Invoke-PaAccessReviews.ps1 -Cloud gcc -Mode Plan -ConfigPath tests/fixtures/ch07/access-reviews.json `
    -FixturePath tests/fixtures/ch07/tenant.json -AsOf 2026-10-30 -OutputPath "$Run\reviews-apply" -Apply
Get-Content "$Run\reviews-apply\results.json" -Raw | ConvertFrom-Json | Format-Table Name, Action, Result, Note | Out-String -Width 250

# Step 7: Read the evidence
./Invoke-PaAccessReviews.ps1 -Cloud gcc -Mode Evidence -ConfigPath tests/fixtures/ch07/access-reviews.json `
    -FixturePath tests/fixtures/ch07/tenant.json -AsOf 2026-10-30 -OutputPath "$Run\reviews-evidence"
Get-Content "$Run\reviews-evidence\findings.json" -Raw | ConvertFrom-Json | Format-Table Rule, Severity, Object

# Step 8: See the lockout guard
$c = Read-PaArConfig tests/fixtures/ch07/access-reviews.json
($c.reviews | Where-Object name -EQ 'PAR-T0-GlobalAdministrator-Monthly').defaultDecision = 'Deny'
$client = New-PaArClient -Cloud gcc -Task access-reviews-apply -Invoke (New-PaArFake -Path tests/fixtures/ch07/tenant.json).Invoke
try { Invoke-PaArApply -Client $client -Plan (Get-PaArPlan -Client $client -Config $c -AsOf 2026-10-30) -Apply } catch { $_.Exception.Message }

# Step 9: Run the tests, then list your runs
Invoke-Pester -Path tests

# Step 9: Run the tests, then list your runs
Get-ChildItem C:\FMWLabs\results\privileged-access-07-access-reviews\lab1 -Name
```

:::

<!-- labs:end -->

<!-- lab-setup:begin lab-1 (generated by scripts/generate_labs.py from data/lab-setup.yml; not part of the reviewed page) -->

Every step runs in PowerShell 7, so you can follow it top to bottom in one window. Open **PowerShell 7** from the Start menu, then go to the kit's folder, where you unzipped it under [Get the code](index.md#get-the-code):

```powershell
Set-Location C:\FMWLabs\privileged-access-code\privileged-access
```

Then make this run's results folder. Its name is the date and time you start, in UTC, so each run keeps its own results and running the lab again never overwrites them:

```powershell
$Run = "C:\FMWLabs\results\privileged-access-07-access-reviews\lab1\$(Get-Date -AsUTC -Format 'yyyy-MM-ddTHHmmssZ')"
New-Item -ItemType Directory -Path $Run -Force | Out-Null
$Run
```

Expected output, where `<run>` is your start time, such as `2026-11-25T143005Z`:

```text
C:\FMWLabs\results\privileged-access-07-access-reviews\lab1\<run>
```

The run's date is only the folder's name. The data's dates are the fixtures' own, and `-AsOf` where a step passes it; they stay the same, so every run's findings match this page. The results folder sits outside the kit, so unzipping a newer copy of the kit never touches it.

Prefer Git Bash? Go to the folder with `cd /c/FMWLabs/privileged-access-code/privileged-access`, then type `pwsh` to start PowerShell 7 and make the run folder there, as above: every step is a PowerShell command, and a `$Run` made in Git Bash wouldn't reach PowerShell. In a clone of the repository, use the `examples` folder of the same name.

<!-- lab-setup:end -->

1. **Run Learn's tutorial against the fake:**

    ```powershell
    Invoke-Pester -Path tests/AccessReviews.Tests.ps1 -FullNameFilter '*(Learn), run as published*' -Output None -PassThru |
        Select-Object PassedCount, FailedCount
    ```

    Expected output:

    ```text
    PassedCount FailedCount
    ----------- -----------
             11           0
    ```

    The third test shows the tutorial's POST, sent twice, leaves two series with the same name.

2. **List each task's permissions:**

    ```powershell
    Import-Module ./powershell/PaAccessReviews/PaAccessReviews.psm1
    'access-reviews-plan', 'access-reviews-apply', 'access-reviews-evidence' | ForEach-Object { Get-PaArRequiredPermission -Task $_ } |
        Format-Table Task, GraphPermissions, AzureRoles -AutoSize
    ```

    Expected output:

    ```text
    Task                    GraphPermissions             AzureRoles
    ----                    ----------------             ----------
    access-reviews-plan     {AccessReview.Read.All}      {Reader}
    access-reviews-apply    {AccessReview.ReadWrite.All} {User Access Administrator}
    access-reviews-evidence {AccessReview.Read.All}      {Reader}
    ```

3. **Run the dry run:**

    ```powershell
    ./Invoke-PaAccessReviews.ps1 -Cloud gcc -Mode Plan -ConfigPath tests/fixtures/ch07/access-reviews.json `
        -FixturePath tests/fixtures/ch07/tenant.json -AsOf 2026-10-30 -OutputPath "$Run\reviews-plan"
    ```

    Expected output:

    ```text
    Plan: 1 Create, 2 Update, 1 Replace, 3 NoChange, 1 Unmanaged
    Checks: 0 Finding, 1 Warn, 1 Info
    Dry run: nothing sent (2 write(s) would be sent with -Apply)
    Written to C:\FMWLabs\results\privileged-access-07-access-reviews\lab1\<run>\reviews-plan (manifest.json lists every request and file hash)
    ```

4. **Read the diff:**

    ```powershell
    Get-Content "$Run\reviews-plan\plan.json" -Raw | ConvertFrom-Json | Format-Table name, action, @{ n = 'changes'; e = { $_.changes -join ', ' } }
    ```

    Expected output:

    ```text
    name                                       action    changes
    ----                                       ------    -------
    PAR-T0-GlobalAdministrator-Monthly         Update    settings.instanceDurationInDays
    PAR-T0-PrivilegedRoleAdministrator-Monthly Create
    PAR-T1-ExchangeAdministrator-Quarterly     Replace   reviewers
    PAR-PRV-T0-GlobalAdmin-Monthly             NoChange
    PAR-PRV-T0-PrivRoleAdmin-Monthly           NoChange
    PAR-PRV-T1-ExchangeAdmin-Quarterly         NoChange
    PAR-AZ-T0-Owner-Platform-Monthly           Update    settings.instanceDurationInDays
    PAR-T0-SecurityAdministrator-Monthly       Unmanaged
    ```

    The two writes the dry run counts are the Graph ones; the Azure update needs `-IncludePreview`. `bodies/` holds each request body for review.

5. **Check Learn's body with the example's rules:**

    ```powershell
    . ./tests/AccessReviewsSampleHarness.ps1
    Test-PaArDefinition -Body (Get-ArTutorialCreateRequest).Body -AsOf 2026-10-30 | Format-Table Rule, Severity
    ```

    Expected output:

    ```text
    Rule     Severity
    ----     --------
    PA-AR-02 Finding
    PA-AR-03 Finding
    PA-AR-05 Finding
    PA-AR-07 Warn
    PA-AR-10 Warn
    ```

6. **Apply in the fake:**

    ```powershell
    ./Invoke-PaAccessReviews.ps1 -Cloud gcc -Mode Plan -ConfigPath tests/fixtures/ch07/access-reviews.json `
        -FixturePath tests/fixtures/ch07/tenant.json -AsOf 2026-10-30 -OutputPath "$Run\reviews-apply" -Apply
    Get-Content "$Run\reviews-apply\results.json" -Raw | ConvertFrom-Json | Format-Table Name, Action, Result, Note | Out-String -Width 250
    ```

    Expected output:

    ```text
    Plan: 1 Create, 2 Update, 1 Replace, 3 NoChange, 1 Unmanaged
    Checks: 0 Finding, 1 Warn, 1 Info
    Applied: 2 write(s) sent; Replace and Unmanaged series are left for a person
    Written to C:\FMWLabs\results\privileged-access-07-access-reviews\lab1\<run>\reviews-apply (manifest.json lists every request and file hash)

    Name                                       Action    Result  Note
    ----                                       ------    ------  ----
    PAR-T0-GlobalAdministrator-Monthly         Update    Sent    read back
    PAR-T0-PrivilegedRoleAdministrator-Monthly Create    Sent    read back
    PAR-T1-ExchangeAdministrator-Quarterly     Replace   Skipped needs a person: export its evidence, delete it in the portal, rerun
    PAR-PRV-T0-GlobalAdmin-Monthly             NoChange  Skipped matches the tenant
    PAR-PRV-T0-PrivRoleAdmin-Monthly           NoChange  Skipped matches the tenant
    PAR-PRV-T1-ExchangeAdmin-Quarterly         NoChange  Skipped matches the tenant
    PAR-AZ-T0-Owner-Platform-Monthly           Update    Skipped Azure role reviews use a preview API; pass -IncludePreview
    PAR-T0-SecurityAdministrator-Monthly       Unmanaged Skipped not in the reviewed JSON; never deleted
    ```

7. **Read the evidence:**

    ```powershell
    ./Invoke-PaAccessReviews.ps1 -Cloud gcc -Mode Evidence -ConfigPath tests/fixtures/ch07/access-reviews.json `
        -FixturePath tests/fixtures/ch07/tenant.json -AsOf 2026-10-30 -OutputPath "$Run\reviews-evidence"
    Get-Content "$Run\reviews-evidence\findings.json" -Raw | ConvertFrom-Json | Format-Table Rule, Severity, Object
    ```

    Expected output:

    ```text
    Evidence: 18 decisions in 7 instances; 7 Finding, 2 Warn
    Written to C:\FMWLabs\results\privileged-access-07-access-reviews\lab1\<run>\reviews-evidence (manifest.json lists every request and file hash)

    Rule      Severity Object
    ----      -------- ------
    PA-AR-E01 Finding  PAR-T0-PrivilegedRoleAdministrator-Monthly
    PA-AR-E02 Finding  PAR-PRV-T0-GlobalAdmin-Monthly
    PA-AR-E08 Finding  PAR-T0-GlobalAdministrator-Monthly / Emergency Access 02
    PA-AR-E04 Finding  PAR-T0-GlobalAdministrator-Monthly / Frank Ode
    PA-AR-E05 Finding  PAR-T1-ExchangeAdministrator-Quarterly / Carl Ops
    PA-AR-E03 Finding  PAR-T1-ExchangeAdministrator-Quarterly / Frank Ode
    PA-AR-E04 Warn     PAR-T1-ExchangeAdministrator-Quarterly / Gina Lee
    PA-AR-E06 Finding  PAR-PRV-T0-GlobalAdmin-Monthly / Bo Chen
    PA-AR-E07 Warn     PAR-T1-ExchangeAdministrator-Quarterly / reviewer a0000000-0000-4000-8000-000000000013
    ```

    PA-AR-E08: a reviewer denied `Emergency Access 02` in October. The chapter's step 7 explains each row.

8. **See the lockout guard:**

    ```powershell
    $c = Read-PaArConfig tests/fixtures/ch07/access-reviews.json
    ($c.reviews | Where-Object name -EQ 'PAR-T0-GlobalAdministrator-Monthly').defaultDecision = 'Deny'
    $client = New-PaArClient -Cloud gcc -Task access-reviews-apply -Invoke (New-PaArFake -Path tests/fixtures/ch07/tenant.json).Invoke
    try { Invoke-PaArApply -Client $client -Plan (Get-PaArPlan -Client $client -Config $c -AsOf 2026-10-30) -Apply } catch { $_.Exception.Message }
    ```

    Expected output:

    ```text
    Refusing -Apply: the plan has 1 Finding(s): PA-AR-06 PAR-T0-GlobalAdministrator-Monthly
    ```

    Nothing is sent.

9. **Run the tests, then list your runs:**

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
    Get-ChildItem C:\FMWLabs\results\privileged-access-07-access-reviews\lab1 -Name
    ```

    Expected output: one line per run, oldest first, the last one this run:

    ```text
    <run>
    ```

    <!-- lab-setup:end -->

## Exercise: Lab 2, your test tenant (5 minutes to read)

*Not run by this path's authors.* Follow the workbook's [Lab 2](../../project-plans/developer-workbooks/privileged-access/07-access-reviews-of-privileged-roles.md#lab-2-test-tenant) in a test tenant in the worldwide or GCC cloud with Microsoft Entra ID Governance (a trial will do) and, for the optional Azure step, a test Azure subscription. Never production. Pick a role with no real holders, such as Reports Reader, not Global Administrator.

<!-- labs:begin module-lab-2-commands (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-note #module-lab-2-commands collapse="false" title="The Lab 2 commands, against your test environment"}
Every command in [Lab 2](../../project-plans/developer-workbooks/privileged-access/07-access-reviews-of-privileged-roles.md#lab-2-test-tenant), in order, against your test environment, never production.

Replace each `<placeholder>` with your test environment's value.

The chapter's steps say what each command does and what to look for.

```powershell
# Step 1: Register two apps
Connect-MgGraph -Environment Global -TenantId <tenant-id> -Scopes 'Application.ReadWrite.All', 'AppRoleAssignment.ReadWrite.All' -NoWelcome
Import-Module ../lab-tools/powershell/FmwLabTools/FmwLabTools.psd1
New-FmwLabApp -Name 'pa-lab-access-reviews-reader' -Permission 'AccessReview.Read.All' | Format-List
New-FmwLabApp -Name 'pa-lab-access-reviews-applier' -Permission 'AccessReview.ReadWrite.All' | Format-List

# Step 1: Register two apps
Connect-MgGraph -Environment Global -TenantId <tenant-id> -Scopes 'Group.ReadWrite.All', 'GroupMember.ReadWrite.All' -NoWelcome
foreach ($g in @(@{ name = 'PAR-Lab-Reviewers'; member = '<reviewer-user-object-id>' }, @{ name = 'PAR-Lab-Fallback'; member = '<fallback-user-object-id>' })) {
    $grp = New-MgGroup -DisplayName $g.name -MailEnabled:$false -MailNickname $g.name -SecurityEnabled
    New-MgGroupMember -GroupId $grp.Id -DirectoryObjectId $g.member
    [pscustomobject]@{ Group = $g.name; Id = $grp.Id } | Format-List
}

# Step 2: Write a test JSON
$c = Get-Content tests/fixtures/ch07/access-reviews.json -Raw | ConvertFrom-Json
$c.emergencyAccountIds = @('<ea1-object-id>', '<ea2-object-id>')
$c.defaults.startDate = (Get-Date).ToUniversalTime().ToString('yyyy-MM-dd')
$c.defaults.instanceDurationInDays = 1
$c.reviews = @([pscustomobject]@{ name = 'PAR-RO-ReportsReader-Lab'; kind = 'entraRole'; tier = 'RO'; roleTemplateId = '4a5d8f65-41da-4de4-8968-e035b65339cf'
    eligibleGroupIds = @(); assignments = 'activeAndEligible'; cadence = 'quarterly'
    reviewers = @(@{ group = '<reviewer-group-id>' }); fallbackReviewers = @(@{ group = '<fallback-group-id>' })
    descriptionForReviewers = 'Lab review of the test role. Approve only the test user.' })
$c | ConvertTo-Json -Depth 8 | Set-Content test-reviews.json

# Step 2: Write a test JSON
Connect-MgGraph -Environment Global -TenantId <tenant-id> -ClientId <reader-app-id> -CertificateThumbprint <thumbprint>
./Invoke-PaAccessReviews.ps1 -Cloud gcc -Mode Plan -ConfigPath test-reviews.json -OutputPath out/t-plan -SkipAzure -TenantId <tenant-id>

# Step 3: Apply as the applier
Get-ChildItem out/t-plan/bodies | ForEach-Object { $_.Name; Get-Content $_.FullName }
Connect-MgGraph -Environment Global -TenantId <tenant-id> -ClientId <applier-app-id> -CertificateThumbprint <thumbprint>
./Invoke-PaAccessReviews.ps1 -Cloud gcc -Mode Plan -ConfigPath test-reviews.json -OutputPath out/t-apply -SkipAzure -TenantId <tenant-id> -Apply
Get-Content out/t-apply/results.json -Raw | ConvertFrom-Json | Format-Table Name, Action, Result, Note

# Step 3: Apply as the applier
./Invoke-PaAccessReviews.ps1 -Cloud gcc -Mode Plan -ConfigPath test-reviews.json -OutputPath out/t-plan2 -SkipAzure -TenantId <tenant-id>

# Step 3: Apply as the applier
$c = Get-Content test-reviews.json -Raw | ConvertFrom-Json
$c.defaults.instanceDurationInDays = 2
$c | ConvertTo-Json -Depth 8 | Set-Content test-reviews.json
./Invoke-PaAccessReviews.ps1 -Cloud gcc -Mode Plan -ConfigPath test-reviews.json -OutputPath out/t-apply2 -SkipAzure -TenantId <tenant-id> -Apply

# Step 4: Review and close one instance
$defId = (Get-Content out/t-plan2/plan.json -Raw | ConvertFrom-Json | Where-Object name -EQ 'PAR-RO-ReportsReader-Lab').id
Connect-MgGraph -Environment Global -TenantId <tenant-id> -Scopes 'AccessReview.ReadWrite.All' -NoWelcome
$base = "v1.0/identityGovernance/accessReviews/definitions/$defId/instances"
$inst = (Invoke-MgGraphRequest -Method GET -Uri "$base/filterByCurrentUser(on='reviewer')").value | Where-Object { $_.status -eq 'InProgress' } | Select-Object -First 1
$dec = (Invoke-MgGraphRequest -Method GET -Uri "$base/$($inst.id)/decisions/filterByCurrentUser(on='reviewer')").value | Where-Object { $_.principal.id -eq '<test-user-object-id>' }
Invoke-MgGraphRequest -Method PATCH -Uri "$base/$($inst.id)/decisions/$($dec.id)" -Body (@{ decision = 'Approve'; justification = 'Lab: the test user still needs Reports Reader' } | ConvertTo-Json)

# Step 4: Review and close one instance
Connect-MgGraph -Environment Global -TenantId <tenant-id> -ClientId <applier-app-id> -CertificateThumbprint <thumbprint>
Invoke-MgGraphRequest -Method POST -Uri "$base/$($inst.id)/stop"
(Invoke-MgGraphRequest -Method GET -Uri "$base/$($inst.id)").status

# Step 5: Read the evidence
Connect-MgGraph -Environment Global -TenantId <tenant-id> -ClientId <reader-app-id> -CertificateThumbprint <thumbprint>
./Invoke-PaAccessReviews.ps1 -Cloud gcc -Mode Evidence -ConfigPath test-reviews.json -OutputPath out/t-evidence -SkipAzure -TenantId <tenant-id>
Import-Csv out/t-evidence/decisions.csv | Format-List

# Step 6: Optional, Azure (preview)
Connect-AzAccount -Environment AzureCloud -Tenant <tenant-id>
Connect-MgGraph -Environment Global -TenantId <tenant-id> -ClientId <applier-app-id> -CertificateThumbprint <thumbprint>
./Invoke-PaAccessReviews.ps1 -Cloud gcc -Mode Plan -ConfigPath test-reviews.json -OutputPath out/t-azure -TenantId <tenant-id> -Apply -IncludePreview

# Step 7: Back out
Remove-Item -Recurse -Force out/t-*
```
:::

<!-- labs:end -->

- **What you do:** register a reader app and an applier app, write a test JSON with one series, dry-run as the reader, apply after a second person reads `bodies/`, close one instance as a test reviewer, and read the evidence.
- **Permissions:** `AccessReview.Read.All` for the reader; `AccessReview.ReadWrite.All` for the applier; User Access Administrator only for the optional Azure series.
- **Back-out:** step 7 exports the evidence first, then deletes the test series in the admin center (the code never deletes), the apps, their certificates and the test groups, and deletes `out/t-*`.

## Knowledge check (5 minutes)

1. A Global Administrator review covers active assignments, with "Deny" on silence and auto-apply on. What does PA-AR-06 do?
    a. Nothing; Deny is the program's default.
    b. Fails it, because missing one month would remove the emergency accounts' Global Administrator.
    c. Turns auto-apply off.
    d. Removes the emergency accounts from the review.
2. A review definition has no reviewers. Why is that a Finding?
    a. Graph rejects it.
    b. Graph treats no reviewers as a self-review, and assignees never review themselves.
    c. It can't be scheduled.
    d. It costs more licenses.
3. The plan shows a series as Replace. What does `-Apply` do with it?
    a. Deletes and recreates it.
    b. Skips it: the update API doesn't take a new scope or new group reviewers, so a person exports its evidence and replaces it.
    c. PUTs the new scope.
    d. Marks it Unmanaged.
4. What does PA-AR-E04 report?
    a. A reviewer who approved their own access.
    b. An item not reviewed in a closed instance, so the no-response default decided.
    c. A series missing from the tenant.
    d. A denial that didn't apply.

::: {.callout-tip collapse="true"}
## Check your answers
1. **b.** Taught in [The checks](../../project-plans/developer-workbooks/privileged-access/07-access-reviews-of-privileged-roles.md#the-checks), the paragraph after the table, and seen in Lab 1, step 8.
2. **b.** Taught in [The checks](../../project-plans/developer-workbooks/privileged-access/07-access-reviews-of-privileged-roles.md#the-checks) (PA-AR-01).
3. **b.** Taught in [The dry run, the diff and `-Apply`](../../project-plans/developer-workbooks/privileged-access/07-access-reviews-of-privileged-roles.md#the-dry-run-the-diff-and--apply), and seen in Lab 1, step 6.
4. **b.** Taught in [The evidence](../../project-plans/developer-workbooks/privileged-access/07-access-reviews-of-privileged-roles.md#the-evidence).
:::

## Summary (2 minutes)

You planned seven review series against a fictional tenant, saw Learn's tutorial body fail the program's rules, applied two writes and left the Replace and the unmanaged series to a person, read 18 decisions and their findings, and saw the lockout guard refuse a review that would remove the emergency accounts.

**The evidence an ISSO keeps:** the reviewed JSON and each plan's `bodies/`; each apply's `results.json`; and each evidence run's `decisions.csv`, `instances.json` and `findings.json`, in the access-controlled evidence store, because they name people. The full list is in the chapter's [Federal requirements and evidence](../../project-plans/developer-workbooks/privileged-access/07-access-reviews-of-privileged-roles.md#federal-requirements-and-evidence); before the code ships, work through its [checklist](../../project-plans/developer-workbooks/privileged-access/07-access-reviews-of-privileged-roles.md#checklist).

**Next:** [Module 8: Evidence and drift for the ISSO](08-evidence-and-drift.md).
