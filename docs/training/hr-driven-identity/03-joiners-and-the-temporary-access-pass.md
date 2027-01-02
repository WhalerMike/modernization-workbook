---
title: "Module 3: Make joiners ready on day one"
description: "Gate G3 and workbook Chapter 03: keep Lifecycle Workflows definitions as reviewed code, lint them (scope by code, the Temporary Access Pass's lifetime and one-time use, access by package, execution limits, the 50-workflow budget), plan each change as a new workflow or a new version, and measure day-one readiness. About 50 minutes, with a lab on fixtures and a test tenant lab."
doc-type: training-module
research-status: draft
research-type: training module
research-book: "Book 03"
series-order: 3
review-status: approved
reviewed-sha256: a97e01a22e61c434a167f9d34cb0db2bfa11c5dc7bc7781f2343f270b57eff2b
last-reviewed: 2026-12-02
---
# Module 3: Make joiners ready on day one {.unnumbered}

*Part of the [HR-Driven Identity learning path](index.md). Gate G3 Joiners. Workbook [Chapter 03](../../project-plans/developer-workbooks/hr-driven-identity/03-joiner-workflows-as-code.md). About 50 minutes.*

**Watch:** the narrated deck for this module: [Deck](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/Training_HR_Module_3.pptx) · [▶ Watch](../../presentations/watch.html?v=Training_HR_Module_3_Narrated) (about 13 minutes, captions) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/Training_HR_Module_3_Narrated.mp4) · [Script](https://github.com/WhalerMike/modernization-workbook/blob/main/presentations/training-hr-module-3/Training_HR_Module_3_Narration_Script.md) · [Captions](https://github.com/WhalerMike/modernization-workbook/blob/main/presentations/training-hr-module-3/Training_HR_Module_3_Narrated.vtt).

![The module in one picture.](../../images/diagrams/training/art/tr-hri-03-opening.png){#fig-tr-hri-03-opening fig-alt="Were They Ready at 8 A.M.? Module 3. Count it. Do not guess. The account is on. It has a license. It has basic access. There is a way to sign in: Until the card comes. Three out of four is 'not ready': All four, or it does not count. Keep the steps in files: So nobody can change them by hand without a second look."}

## Introduction (3 minutes)

The pipeline sends a new hire's account early, disabled. On the first morning, that person needs an enabled account, a license, baseline access and a way to sign in before their PIV card is bound. Lifecycle Workflows can do all of that, but each workflow is a definition someone can change in the portal, and Learn makes every change a new version rather than an in-place update.

In this module you keep the workflows as reviewed files, lint them before they reach the tenant, plan each change against what the tenant holds, and measure how many hires were actually ready on day one.

**The federal requirement.** This gate supports NIST SP 800-53 AC-2(1) (automated system account management), IA-5 (the initial authenticator is time-limited and goes to an accountable person) and OMB M-22-09's phishing-resistant MFA, which the Temporary Access Pass bridges to. The gate's output is evidence for these controls; your organization still sets their parameters, policy and procedures, and the assessor decides whether each is satisfied. The requirements and evidence are in the [Gate 3 requirements table](../../books/guides/hr-driven-identity-implementation.md#step-3-make-joiners-ready-on-day-one) (under **Federal requirements and evidence** in Step 3) and the workbook chapter's [Federal requirements and evidence](../../project-plans/developer-workbooks/hr-driven-identity/03-joiner-workflows-as-code.md#federal-requirements-and-evidence).

| Requirement | KSI | Evidence |
|---|---|---|
| AC-2(1), automated account management | KSI-IAM-JIT | The workflow files, and each plan's `plan.json` with its `manifest.json` |
| IA-5, the initial authenticator | KSI-IAM-APM | The lint's clean run; the TAP policy export |
| OMB M-22-09, phishing-resistant MFA | KSI-IAM-APM, as Book 02, Chapter 10 maps it | Accounts still on a pass past the agreed window, as findings |
| CA-7, the day-one readiness rate | KSI-MLA-EVC | The readiness `summary.json` per start date |

KSIs are FedRAMP 20x indicators for cloud service providers: the agency authorizes its own system and lines this evidence up with what its providers report against them, and it doesn't report KSIs itself ([Book 00, Appendix B](../../books/b00-orientation/appendix-b-engagement-archetype.md)). Each KSI lists the row's control among its related SP 800-53 controls on [FedRAMP's Key Security Indicators page](https://www.fedramp.gov/2026/reference/key-security-indicators/) (read November 2, 2026); which file supports which indicator is the program's mapping *(design guidance)*. The workbook chapter's table has a row for every lab step.

## Learning objectives (1 minute)

After this module, you'll be able to:

- explain why workflows belong in reviewed files, and how the plan decides between a create and a new version;
- run the workflow lint and explain the Temporary Access Pass findings (JW-05);
- explain why the workflow budget is held to 50;
- measure the day-one readiness rate (Book 03's joiner readiness rate) and say what makes a hire ready.

## Prerequisites (1 minute)

- [Module 1](01-one-writer-per-state.md): in this program the pipeline's `active` value, not the day-one workflow, enables the account at hire.
- [Module 2](02-contractor-sources.md), for the contractor leaver workflow the files include.

## Unit 1: The joiner in the guide and the book (7 minutes)

Read the guide's [Step 3](../../books/guides/hr-driven-identity-implementation.md#step-3-make-joiners-ready-on-day-one). Pay attention to three things:

- the two tenant ceilings Learn gives (50 on the licensing page, 100 on the service limits page), and why the guide budgets to 50;
- the conditions for the Temporary Access Pass task, and Learn's recommended 24-hour maximum for a pass sent to a new hire;
- baseline access by package, never by a direct group add.

Then read the design in [Book 03, Chapter 08](../../books/b03-hr-identity/08-joiner-mover-leaver.md): its [guardrails at agency scale](../../books/b03-hr-identity/08-joiner-mover-leaver.md#guardrails-at-agency-scale) and its [triggers and schedule](../../books/b03-hr-identity/08-joiner-mover-leaver.md#triggers-and-schedule).

![Who does what for a joiner, from Book 03, Chapter 08: inbound provisioning creates the account from the HR event, and Lifecycle Workflows make the existing account ready, including the Temporary Access Pass task.](../../images/diagrams/b03-hr-identity/art/ch08-provisioning-and-workflows.png){#fig-ch08-provisioning-and-workflows fig-alt="Two Microsoft services share the work. An HR event, an effective-dated personnel action, goes to inbound provisioning, which creates the account, keeps attributes current, and enables or disables it from HR status. Dates and status pass to Lifecycle Workflows, which act only on users who already exist: pre-hire and day-one tasks, mover re-evaluation, leaver tasks. Custom task extensions carry the steps outside Entra: card management, Intune and applications."}

## Unit 2: The lint, the plan and readiness (8 minutes)

Read four sections of workbook Chapter 03:

- [The workflow files](../../project-plans/developer-workbooks/hr-driven-identity/03-joiner-workflows-as-code.md#the-workflow-files): six files, all scoped on codes, never on names.
- [The lint](../../project-plans/developer-workbooks/hr-driven-identity/03-joiner-workflows-as-code.md#the-lint): JW-01 to JW-12 and JW-14, with JW-15 raised by the plan, and which come from Learn and which are design guidance.
- [The plan](../../project-plans/developer-workbooks/hr-driven-identity/03-joiner-workflows-as-code.md#the-plan): match by display name, then create, new version, or leave alone.
- [Day-one readiness](../../project-plans/developer-workbooks/hr-driven-identity/03-joiner-workflows-as-code.md#day-one-readiness): the four things a ready hire has.

![How a new hire signs in before the card is issued.](../../images/diagrams/guides/art/hri-impl-first-morning.png){#fig-hri-impl-first-morning fig-alt="The First Morning: How a new person gets in before they have a card. Step 1, Before day one: The account is ready, but off. Step 2, Day one: It turns on. Step 3, A short pass: It goes to their manager. It ends soon. Step 4, The PIV card: Now the pass is not needed. Did it work? Count how many people were ready at the start of day one. The short pass is a Temporary Access Pass."}

## Exercise: Lab 1, fixtures, no tenant (20 minutes)

This is the workbook's [Lab 1](../../project-plans/developer-workbooks/hr-driven-identity/03-joiner-workflows-as-code.md#lab-1-fixtures-no-tenant).

<!-- labs:begin lab-1-commands (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-note #lab-1-commands collapse="false" title="Every command in Lab 1"}
Every command in this lab, in order. Each step below says what it does and what to look for.

```powershell
Set-Location C:\FMWLabs\hr-driven-identity-code\hr-lifecycle

$Run = "C:\FMWLabs\results\hr-driven-identity-03-joiners-and-the-temporary-access-pass\lab1\$(Get-Date -AsUTC -Format 'yyyy-MM-ddTHHmmssZ')"
New-Item -ItemType Directory -Path $Run -Force | Out-Null
$Run

# Step 1
python python/graph_export.py --task joiner-plan --list
python python/graph_export.py --task joiner-readiness --list

# Step 2
python python/joiner_workflows.py lint config/workflows --budget 50

# Step 3
python python/joiner_workflows.py lint tests/fixtures/ch03/bad-workflows --budget 2

# Step 4
python python/joiner_workflows.py plan config/workflows --current tests/fixtures/ch03/workflows.json --out "$Run\ch03\plan"

# Step 4
python python/joiner_workflows.py plan tests/fixtures/ch03/bad-workflows --current tests/fixtures/ch03/workflows.json --out "$Run\ch03\plan-bad"

# Step 5
python python/joiner_workflows.py readiness --hires tests/fixtures/ch03/hr-hires.csv --users tests/fixtures/ch03/hire-users.json --prehire-results tests/fixtures/ch03/prehire-results.json --assignments tests/fixtures/ch03/joiner-assignments.json --workflows config/workflows --as-of 2026-11-02T08:00:00Z --cloud gcc --out "$Run\ch03\readiness"

# Step 6
python -m pytest -q -p no:cacheprovider tests

# Step 6
Get-ChildItem C:\FMWLabs\results\hr-driven-identity-03-joiners-and-the-temporary-access-pass\lab1 -Name
```

:::

<!-- labs:end -->

<!-- lab-setup:begin lab-1 (generated by scripts/generate_labs.py from data/lab-setup.yml; not part of the reviewed page) -->

Every step runs in PowerShell 7, the Python commands included, so you can follow it top to bottom in one window. Open **PowerShell 7** from the Start menu, then go to the kit's folder, where you unzipped it under [Get the code](index.md#get-the-code):

```powershell
Set-Location C:\FMWLabs\hr-driven-identity-code\hr-lifecycle
```

Then make this run's results folder. Its name is the date and time you start, in UTC, so each run keeps its own results and running the lab again never overwrites them:

```powershell
$Run = "C:\FMWLabs\results\hr-driven-identity-03-joiners-and-the-temporary-access-pass\lab1\$(Get-Date -AsUTC -Format 'yyyy-MM-ddTHHmmssZ')"
New-Item -ItemType Directory -Path $Run -Force | Out-Null
$Run
```

Expected output, where `<run>` is your start time, such as `2026-11-25T143005Z`:

```text
C:\FMWLabs\results\hr-driven-identity-03-joiners-and-the-temporary-access-pass\lab1\<run>
```

The run's date is only the folder's name. The data's date is `--as-of`, which stays the same, so every run's results match this page. The results folder sits outside the kit, so unzipping a newer copy of the kit never touches it.

Prefer Git Bash? Go to the folder with `cd /c/FMWLabs/hr-driven-identity-code/hr-lifecycle`, make the run folder with `Run=/c/FMWLabs/results/hr-driven-identity-03-joiners-and-the-temporary-access-pass/lab1/$(date -u +%Y-%m-%dT%H%M%SZ); mkdir -p "$Run"`, and every step runs the same there. In a clone of the repository, use the `examples` folder of the same name.

<!-- lab-setup:end -->

1. List the reads and their permissions:

    ```powershell
    python python/graph_export.py --task joiner-plan --list
    python python/graph_export.py --task joiner-readiness --list
    ```

    Expected output:

    ```text
    Task joiner-plan: LifecycleWorkflows-Workflow.Read.All
      GET /identityGovernance/lifecycleWorkflows/workflows  [LifecycleWorkflows-Workflow.Read.All]
    Task joiner-readiness: EntitlementManagement.Read.All, LifecycleWorkflows-Reports.Read.All, User-LifeCycleInfo.Read.All, User.Read.All
      GET /users  [User-LifeCycleInfo.Read.All, User.Read.All]
      GET /identityGovernance/lifecycleWorkflows/workflows/{workflowId}/userProcessingResults  [LifecycleWorkflows-Reports.Read.All]
      GET /identityGovernance/entitlementManagement/assignments  [EntitlementManagement.Read.All]
    ```

    The plan needs only `LifecycleWorkflows-Workflow.Read.All`. Readiness needs `EntitlementManagement.Read.All`, `LifecycleWorkflows-Reports.Read.All`, `User-LifeCycleInfo.Read.All` and `User.Read.All`, for three GET calls.

2. Lint the program's workflows:

    ```powershell
    python python/joiner_workflows.py lint config/workflows --budget 50
    ```

    Expected output:

    ```text
    Workflows: 6 files, budget 50
    Lint: 0 Finding, 0 Warn, 0 Info
    ```

3. Lint three broken copies, with a budget of two to see JW-07:

    ```powershell
    python python/joiner_workflows.py lint tests/fixtures/ch03/bad-workflows --budget 2
    ```

    Expected output:

    ```text
    Workflows: 3 files, budget 2
    Lint: 7 Finding, 4 Warn, 0 Info
      JW-03 Finding: Bad-DayOne-GroupAdd: offsetInDays 200 is outside -180 to 180
      JW-04 Finding: Bad-Leaver-DeleteSameDay: a leaver workflow triggered on employeeHireDate
      JW-07 Finding: workflow count: 3 workflows over the budget of 2 (Learn's licensing page says 50, its limits page 100)
      JW-08 Finding: Bad-PreHire-ByDepartment: scheduled with no execution limit recorded; set it in the admin center (Learn: not in the API) and record it in _program
      JW-09 Finding: Bad-DayOne-GroupAdd: joiner adds the user to groups directly; give baseline access by access package
      JW-11 Finding: Bad-Leaver-DeleteSameDay: delete and disable in one workflow; delete in a separate post-separation workflow
      JW-12 Finding: Bad-Leaver-DeleteSameDay: scope rule uses manager, which Learn doesn't list for a workflow scope
      JW-02 Warn: Bad-PreHire-ByDepartment: scope rule uses no coded attribute (employeeType or the coded extension slots); scope by code, not by name
      JW-02 Warn: Bad-PreHire-ByDepartment: scope rule reads the display value department; a renamed organization silently drops users
      JW-05 Warn: Bad-PreHire-ByDepartment: TAP lifetime 4320 minutes; Learn recommends at most 24 hours for a new hire
      JW-05 Warn: Bad-PreHire-ByDepartment: TAP isn't one-time use; the tenant policy can force it (design guidance: do)
    ```

    The exit code is 2 (type `$LASTEXITCODE` to see it). The two JW-05 Warns are a pass lifetime of 4,320 minutes, over the 24 hours Learn recommends for a new hire, and a pass that isn't one-time use.

4. Plan against the tenant's export:

    ```powershell
    python python/joiner_workflows.py plan config/workflows --current tests/fixtures/ch03/workflows.json --out "$Run\ch03\plan"
    ```

    Expected output:

    ```text
      none        JML-Leaver-LastDay-Contractors
      new-version JML-Joiner-DayOne-Employees
      create      JML-Leaver-LastDay-Employees
      none        JML-Mover-OrgCode
      none        JML-Leaver-PostSeparation-Employees
      none        JML-Joiner-PreHire-Employees
    Plan: 0 Finding, 1 Warn, 0 Info
    Plan written to C:/FMWLabs/results/hr-driven-identity-03-joiners-and-the-temporary-access-pass/lab1/<run>/ch03/plan/plan.json; nothing was sent
    ```

    The Warn is JW-15 for `Onboard Marketing (legacy)`, a portal-made workflow no file defines. Now try the same plan on the broken folder:

    ```powershell
    python python/joiner_workflows.py plan tests/fixtures/ch03/bad-workflows --current tests/fixtures/ch03/workflows.json --out "$Run\ch03\plan-bad"
    ```

    Expected output:

    ```text
    error: the files have lint findings; fix them before planning
    ```

    It stops there, with exit code 1, and writes no plan.

5. Measure day one:

    ```powershell
    python python/joiner_workflows.py readiness --hires tests/fixtures/ch03/hr-hires.csv --users tests/fixtures/ch03/hire-users.json --prehire-results tests/fixtures/ch03/prehire-results.json --assignments tests/fixtures/ch03/joiner-assignments.json --workflows config/workflows --as-of 2026-11-02T08:00:00Z --cloud gcc --out "$Run\ch03\readiness"
    ```

    Expected output:

    ```text
    Day one 2026-11-02: 1 of 4 hires ready (25%)
    Readiness: 0 Finding, 3 Warn, 0 Info
    ```

    `summary.json` holds the rate, 0.25, which Module 7 reads.

6. Run the tests:

    ```powershell
    python -m pytest -q -p no:cacheprovider tests
    ```

    Expected: the last line is `57 passed` and the time the run took.

    <!-- lab-setup:begin lab-1-close (generated by scripts/generate_labs.py from data/lab-setup.yml; not part of the reviewed page) -->

    Nothing to clean up: the kit's folder is as you unzipped it, and this run's results stay in `$Run`. List every run you've made of this lab:

    ```powershell
    Get-ChildItem C:\FMWLabs\results\hr-driven-identity-03-joiners-and-the-temporary-access-pass\lab1 -Name
    ```

    Expected output: one line per run, oldest first, the last one this run:

    ```text
    <run>
    ```

    <!-- lab-setup:end -->

## Exercise: Lab 2, your test tenant (5 minutes to read)

*Not run by the authors.* Follow the workbook's [Lab 2](../../project-plans/developer-workbooks/hr-driven-identity/03-joiner-workflows-as-code.md#lab-2-test-tenant) in a worldwide or GCC test tenant with Microsoft Entra ID Governance trial or test licenses, never production, and test users whose hire date is a few days away.

<!-- labs:begin module-lab-2-commands (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-note #module-lab-2-commands collapse="false" title="The Lab 2 commands, against your test environment"}
Every command in [Lab 2](../../project-plans/developer-workbooks/hr-driven-identity/03-joiner-workflows-as-code.md#lab-2-test-tenant), in order, against your test environment, never production.

Replace each `<placeholder>` with your test environment's value.

The chapter's steps say what each command does and what to look for.

In a POSIX shell (Git Bash on Windows):

```bash
# Step 1: Export
export HRLC_GRAPH_TOKEN='<graph-token>'
python python/graph_export.py --task joiner-plan --cloud gcc --out exports/joiner

# Step 2: Plan
python -c "import json; p='config/workflows/pre-hire.json'; d=json.load(open(p)); d['executionConditions']['trigger']['offsetInDays'] = -5; json.dump(d, open(p, 'w'), indent=2)"
python python/joiner_workflows.py plan config/workflows --current exports/joiner/workflows.json --out out/ch03/plan
```

In PowerShell 7:

```powershell
# Step 3: Send one change
Connect-MgGraph -Environment Global -TenantId <tenant-id> -Scopes LifecycleWorkflows-Workflow.ReadWrite.All

# Step 3: Send one change
New-MgIdentityGovernanceLifecycleWorkflow -BodyParameter (Get-Content out/ch03/plan/bodies/<file> -Raw | ConvertFrom-Json -AsHashtable)

# Step 3: Send one change
New-MgIdentityGovernanceLifecycleWorkflowNewVersion -WorkflowId <workflow-id> -BodyParameter (Get-Content out/ch03/plan/bodies/<file> -Raw | ConvertFrom-Json -AsHashtable)

# Step 4: Set the execution limit
../validation-kit/Invoke-ValidationKit.ps1 -OutputPath out/ch03-vk -CheckId VK-HR-06

# Step 5: Check the pass
Connect-MgGraph -Environment Global -TenantId <tenant-id> -Scopes 'Policy.Read.AuthenticationMethod', 'UserAuthenticationMethod.Read.All', 'User.Read.All', 'LifecycleWorkflows-Workflow.ReadWrite.All', 'LifecycleWorkflows-Reports.Read.All' -NoWelcome
$tap = Invoke-MgGraphRequest -Method GET -Uri 'https://graph.microsoft.com/v1.0/policies/authenticationMethodsPolicy/authenticationMethodConfigurations/temporaryAccessPass'
$taskArgs = (Get-Content config/workflows/pre-hire.json -Raw | ConvertFrom-Json).tasks.arguments
[pscustomobject]@{ state = $tap.state; minimumLifetimeInMinutes = $tap.minimumLifetimeInMinutes; maximumLifetimeInMinutes = $tap.maximumLifetimeInMinutes; policyIsUsableOnce = $tap.isUsableOnce; fileLifetimeMinutes = ($taskArgs | Where-Object name -like 'tapLifetime*').value; fileIsUsableOnce = ($taskArgs | Where-Object name -eq 'tapIsUsableOnce').value } | Format-List
$hire = Get-MgUser -UserId '<test-hire-upn>'
Get-MgUserAuthenticationMethod -UserId $hire.Id | ForEach-Object { $_.AdditionalProperties['@odata.type'] }
Initialize-MgIdentityGovernanceLifecycleWorkflow -WorkflowId <prehire-workflow-id> -BodyParameter @{ subjects = @(@{ id = $hire.Id }) }
do {
    Start-Sleep -Seconds 60
    $upr = Get-MgIdentityGovernanceLifecycleWorkflowUserProcessingResult -WorkflowId <prehire-workflow-id> -All | Where-Object { $_.Subject.Id -eq $hire.Id -and $_.WorkflowExecutionType -eq 'onDemand' } | Sort-Object ScheduledDateTime | Select-Object -Last 1
} until ($upr.ProcessingStatus -in 'completed', 'completedWithErrors', 'failed', 'canceled')
Get-MgIdentityGovernanceLifecycleWorkflowUserProcessingResultTaskProcessingResult -WorkflowId <prehire-workflow-id> -UserProcessingResultId $upr.Id | Format-List @{ n = 'Task'; e = { $_.Task.DisplayName } }, ProcessingStatus, FailureReason
```

In a POSIX shell (Git Bash on Windows):

```bash
# Step 6: Measure
python python/graph_export.py --task joiner-readiness --cloud gcc --param workflowId=<prehire-workflow-id> --out exports/readiness
python python/joiner_workflows.py readiness --hires my-hires.csv --users exports/readiness/hire-users.json \
    --prehire-results exports/readiness/joiner-results.json --assignments exports/readiness/joiner-assignments.json \
    --workflows config/workflows --as-of <start-date> --cloud gcc --out out/ch03/readiness-test
```

In PowerShell 7:

```powershell
# Step 7: Back it out
Remove-MgIdentityGovernanceLifecycleWorkflow -WorkflowId <workflow-id>
```

In a POSIX shell (Git Bash on Windows):

```bash
# Step 7: Back it out
git checkout -- config/workflows/pre-hire.json
python python/graph_export.py --task joiner-plan --cloud gcc --out exports/joiner-after
python python/joiner_workflows.py plan config/workflows --current exports/joiner-after/workflows.json --out out/ch03/plan-restore
```

In PowerShell 7:

```powershell
# Step 7: Back it out
New-MgIdentityGovernanceLifecycleWorkflowNewVersion -WorkflowId <workflow-id> -BodyParameter (Get-Content out/ch03/plan-restore/bodies/<file> -Raw | ConvertFrom-Json -AsHashtable)
```

In a POSIX shell (Git Bash on Windows):

```bash
# Step 7: Back it out
rm -rf exports out/ch03 out/ch03-vk
```
:::

<!-- labs:end -->

- **What you do:** export the tenant's workflows, plan one change, send it with Graph PowerShell as a Lifecycle Workflows Administrator, set the execution limit in the admin center, check that the manager receives the pass, and measure readiness on the start date.
- **Permissions:** a reader app with a certificate holding `LifecycleWorkflows-Workflow.Read.All` for the plan, plus `EntitlementManagement.Read.All`, `LifecycleWorkflows-Reports.Read.All`, `User-LifeCycleInfo.Read.All` and `User.Read.All` for the readiness measure; the Lifecycle Workflows Administrator role to send the change.
- **Back-out:** delete a workflow the lab created (it can be restored for 30 days), or send the previous file's body as a further version; remove the reader app, its permission and certificate; delete the export and output folders.

To run this read-only assessment for real, outside the lab, see [Assessments you can run against production](../../reference/permissions-by-run.md#production-assessments).

## Knowledge check (5 minutes)

1. You change the pre-hire workflow's offset in its file. What does `plan` produce for it?
    a. A body for `createNewVersion`, because Learn makes a definition change a new version
    b. A PATCH that updates the workflow in place
    c. A delete and a create
    d. Nothing, because offsets aren't compared
2. Learn's licensing page says 50 workflows and its service limits page says 100. What does the guide budget to?
    a. 100, the higher figure
    b. 50, until Microsoft reconciles them
    c. 25, the task limit
    d. No budget; the tenant enforces it
3. JW-05 warns about a pass lifetime of 4,320 minutes. Why?
    a. The tenant policy can't go above 4,320 minutes
    b. Learn recommends at most 24 hours for a pass sent to a new hire
    c. Passes over three days can't be one-time use
    d. The lint rejects any lifetime above 60 minutes
4. Which hire counts as ready on day one?
    a. One whose account exists, even if disabled
    b. One whose pre-hire workflow ran, whatever its result
    c. One whose account exists and is enabled, holds a license, has the onboarding package delivered and has a completed pre-hire run
    d. One whose manager received the pass

::: {.callout-tip collapse="true"}
## Check your answers
1. **a.** A changed file becomes `{"workflow": ...}` for `createNewVersion`; a file with no match becomes a create. Taught in [The plan](../../project-plans/developer-workbooks/hr-driven-identity/03-joiner-workflows-as-code.md#the-plan).
2. **b.** Budget to 50 *(design guidance)*. Taught in the guide's [Step 3](../../books/guides/hr-driven-identity-implementation.md#step-3-make-joiners-ready-on-day-one).
3. **b.** Learn recommends a 24-hour maximum for a new hire's pass; the tenant allows 10 minutes to 30 days. Taught in [The lint](../../project-plans/developer-workbooks/hr-driven-identity/03-joiner-workflows-as-code.md#the-lint) and the guide's [Step 3](../../books/guides/hr-driven-identity-implementation.md#step-3-make-joiners-ready-on-day-one).
4. **c.** All four conditions. Taught in [Day-one readiness](../../project-plans/developer-workbooks/hr-driven-identity/03-joiner-workflows-as-code.md#day-one-readiness).
:::

## Summary (2 minutes)

You linted six workflow files and three broken ones, planned a create and a new version against a tenant export, saw a portal-made workflow flagged, and measured a day-one readiness rate of 25 percent.

**The evidence an ISSO keeps** for Gate 3: the reviewed workflow files and the plan that changed each version, with its manifest; the lint's clean run, showing a one-time pass of at most 24 hours and an execution limit on every scheduled workflow; the readiness summary per start date; and the workflows' run history exported past Entra's 30-day view. The full list is in the workbook's [Federal requirements and evidence](../../project-plans/developer-workbooks/hr-driven-identity/03-joiner-workflows-as-code.md#federal-requirements-and-evidence).

**Next:** [Module 4: Assign access from attributes and review what a move leaves](04-access-and-movers.md).
