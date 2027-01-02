---
title: "Module 4: Assign access from attributes and review what a move leaves"
description: "Gate G4 and workbook Chapter 04: lint access package assignment policies before they reach the tenant (memberOf quarantine, overlapping automatic policies, rules on coded slots, a bounded grace period, privileged access kept out of rules, manager approval with a fallback), scan an export for memberOf, and list a mover's residual access for review. About 50 minutes, with a lab on fixtures and a test tenant lab."
doc-type: training-module
research-status: draft
research-type: training module
research-book: "Book 03"
series-order: 4
review-status: approved
reviewed-sha256: 27b02d676b23655468c8387120f87bd0845c7718f8c614d63bdebd0b386012b7
last-reviewed: 2026-12-02
---
# Module 4: Assign access from attributes and review what a move leaves {.unnumbered}

*Part of the [HR-Driven Identity learning path](index.md). Gate G4 Access and movers. Workbook [Chapter 04](../../project-plans/developer-workbooks/hr-driven-identity/04-access-from-attributes-and-the-mover-review.md). About 50 minutes.*

**Watch:** the narrated deck for this module: [Deck](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/Training_HR_Module_4.pptx) · [▶ Watch](../../presentations/watch.html?v=Training_HR_Module_4_Narrated) (about 13 minutes, captions) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/Training_HR_Module_4_Narrated.mp4) · [Script](https://github.com/WhalerMike/modernization-workbook/blob/main/presentations/training-hr-module-4/Training_HR_Module_4_Narration_Script.md) · [Captions](https://github.com/WhalerMike/modernization-workbook/blob/main/presentations/training-hr-module-4/Training_HR_Module_4_Narrated.vtt).

![The module in one picture.](../../images/diagrams/training/art/tr-hri-04-opening.png){#fig-tr-hri-04-opening fig-alt="New Department, New Access: Module 4. And what did they bring along? Step 1, HR says 'she moved': A new code. Step 2, The rule gives: What the new team needs. Step 3, The rule takes: What the old team gave. Step 4, What is left? Things she asked for herself. Her boss looks at what is left: Keep it, or take it away. Each one."}

## Introduction (3 minutes)

When HR moves a person to a new organization, a rule on the organization code should take away the old department's access and give the new one. Automatic assignment policies in entitlement management do that. But a rule can be wrong in ways the portal won't tell you: two policies on one package that a user matches at once, a rule that reads a display name, or a rule on `memberOf`, which Learn quarantines from November 3, 2026. And a rule can't see access the person was given by hand.

In this module you lint the policies before they reach the tenant, scan the tenant's policies for `memberOf`, and list what a move leaves behind for the supervisor of record to review.

**The federal requirement.** This gate supports NIST SP 800-53 AC-2 (authorize access on organization-defined attributes, and account review), AC-6 (least privilege), AC-5 (separation of duties), PS-5 (personnel transfer) and CISA SCuBA MS.AAD.7.5v1 (highly privileged roles only through a privileged access management system, required under BOD 25-01). The gate's output is evidence for these controls; your organization still sets their parameters, policy and procedures, and the assessor decides whether each is satisfied. The requirements and evidence are in the [Gate 4 requirements table](../../books/guides/hr-driven-identity-implementation.md#step-4-assign-access-from-attributes-and-review-what-a-move-leaves) (under **Federal requirements and evidence** in Step 4) and the workbook chapter's [Federal requirements and evidence](../../project-plans/developer-workbooks/hr-driven-identity/04-access-from-attributes-and-the-mover-review.md#federal-requirements-and-evidence).

| Requirement | KSI | Evidence |
|---|---|---|
| AC-2 and AC-6 | KSI-IAM-JIT; KSI-IAM-ELP | The policy files and the lint's clean run; `memberof-scan` with zero rows |
| SCuBA MS.AAD.7.5v1 | KSI-IAM-JIT, as Book 04, Chapter 10 maps PIM | AA-09's clean run |
| PS-5, personnel transfer | KSI-IAM-ELP, KSI-IAM-JIT | `residual-review.csv`, the manager's decisions, and `summary.json` |
| AC-5, separation of duties | KSI-IAM-JIT | The separation-of-duties settings in the package configuration |

KSIs are FedRAMP 20x indicators for cloud service providers: the agency authorizes its own system and lines this evidence up with what its providers report against them, and it doesn't report KSIs itself ([Book 00, Appendix B](../../books/b00-orientation/appendix-b-engagement-archetype.md)). Each KSI lists the row's control among its related SP 800-53 controls on [FedRAMP's Key Security Indicators page](https://www.fedramp.gov/2026/reference/key-security-indicators/) (read November 2, 2026); which file supports which indicator is the program's mapping *(design guidance)*. The workbook chapter's table has a row for every lab step.

## Learning objectives (1 minute)

After this module, you'll be able to:

- explain why each package gets one automatic policy and no rule uses `memberOf`;
- run the policy lint over a population and explain AA-01, AA-02 and AA-09;
- run the `memberOf` scan on an export of the tenant's policies;
- list a mover's residual access, classify each item, and read the transfer-to-review interval.

## Prerequisites (1 minute)

- [Module 1](01-one-writer-per-state.md): a move reaches the directory through the pipeline, never by hand.
- [Module 3](03-joiners-and-the-temporary-access-pass.md): the day-one workflow requests the onboarding package; department access comes from this gate.

## Unit 1: Access from attributes (7 minutes)

Read the guide's [Step 4](../../books/guides/hr-driven-identity-implementation.md#step-4-assign-access-from-attributes-and-review-what-a-move-leaves): one automatic policy per package, no `memberOf`, a grace period for movers, manager approval with a fallback, the mover workflow's residual review, and privileged access kept out of rules.

Then read the design in [Book 03, Chapter 10](../../books/b03-hr-identity/10-from-attributes-to-access.md): its [rule patterns](../../books/b03-hr-identity/10-from-attributes-to-access.md#rule-patterns), [access packages and access reviews](../../books/b03-hr-identity/10-from-attributes-to-access.md#access-packages-and-access-reviews), and [where dynamic membership stops](../../books/b03-hr-identity/10-from-attributes-to-access.md#where-dynamic-membership-stops). [Book 03, Chapter 08, Mover](../../books/b03-hr-identity/08-joiner-mover-leaver.md#mover) says what a move must start.

![Access from attributes, from Book 03, Chapter 10: the personnel record sets the attributes, rules turn them into dynamic groups and entitlements, and privileged access takes only eligibility from HR, never a standing assignment.](../../images/diagrams/b03-hr-identity/art/ch10-derivation-chain.png){#fig-ch10-derivation-chain fig-alt="A chain in one direction. The personnel record holds standard attributes and the action that set them. Stamped attributes carry codes in native and extension attributes. Dynamic groups use rules, so nobody joins by hand. Entitlements follow: applications, access packages and Conditional Access. Privileged access is separate: HR decides eligibility only, never standing access, through assigned groups and PIM."}

## Unit 2: The lint and the residual review (8 minutes)

Read three sections of workbook Chapter 04:

- [The policy files](../../project-plans/developer-workbooks/hr-driven-identity/04-access-from-attributes-and-the-mover-review.md#the-policy-files): two automatic policies on the organization code and worker type, and one request policy that grants eligibility only.
- [The lint](../../project-plans/developer-workbooks/hr-driven-identity/04-access-from-attributes-and-the-mover-review.md#the-lint): AA-01 to AA-09, and how the evaluator checks a rule over a population to find overlap.
- [The mover's residual review](../../project-plans/developer-workbooks/hr-driven-identity/04-access-from-attributes-and-the-mover-review.md#the-movers-residual-review): kept by rule, removed by rule after grace, package-managed, rule-managed, or sent to review.

![What happens to old access after a move.](../../images/diagrams/guides/art/hri-impl-new-job.png){#fig-hri-impl-new-job fig-alt="New Job. What About the Old Access? It should not come along. Old team: It goes. By itself; After a short handover. New team: It comes. By itself; Because HR changed the code. Everything else: Someone looks. Things given by hand; Keep it, or not? Admin access has no handover time: It goes at once."}

## Exercise: Lab 1, fixtures, no tenant (20 minutes)

This is the workbook's [Lab 1](../../project-plans/developer-workbooks/hr-driven-identity/04-access-from-attributes-and-the-mover-review.md#lab-1-fixtures-no-tenant).

<!-- labs:begin lab-1-commands (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-note #lab-1-commands collapse="false" title="Every command in Lab 1"}
Every command in this lab, in order. Each step below says what it does and what to look for.

```powershell
Set-Location C:\FMWLabs\hr-driven-identity-code\hr-lifecycle

$Run = "C:\FMWLabs\results\hr-driven-identity-04-access-and-movers\lab1\$(Get-Date -AsUTC -Format 'yyyy-MM-ddTHHmmssZ')"
New-Item -ItemType Directory -Path $Run -Force | Out-Null
$Run

# Step 1
python python/graph_export.py --task access-read --list

# Step 2
python python/access_assignment.py lint config/access --population tests/fixtures/ch04/population.json

# Step 3
python python/access_assignment.py lint tests/fixtures/ch04/bad-access --population tests/fixtures/ch04/population.json

# Step 4
python python/access_assignment.py memberof-scan --policies tests/fixtures/ch04/assignment-policies.json

# Step 5
python python/access_assignment.py residual --mover tests/fixtures/ch04/mover.json --assignments tests/fixtures/ch04/mover-assignments.json --memberships tests/fixtures/ch04/mover-memberships.json --policies config/access --as-of 2026-11-01T12:00:00Z --cloud gcc --out "$Run\ch04\residual"

# Step 5
Get-Content "$Run\ch04\residual\residual-review.csv"

# Step 6
python -m pytest -q -p no:cacheprovider tests

# Step 6
Get-ChildItem C:\FMWLabs\results\hr-driven-identity-04-access-and-movers\lab1 -Name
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
$Run = "C:\FMWLabs\results\hr-driven-identity-04-access-and-movers\lab1\$(Get-Date -AsUTC -Format 'yyyy-MM-ddTHHmmssZ')"
New-Item -ItemType Directory -Path $Run -Force | Out-Null
$Run
```

Expected output, where `<run>` is your start time, such as `2026-11-25T143005Z`:

```text
C:\FMWLabs\results\hr-driven-identity-04-access-and-movers\lab1\<run>
```

The run's date is only the folder's name. The data's date is `--as-of`, which stays the same, so every run's results match this page. The results folder sits outside the kit, so unzipping a newer copy of the kit never touches it.

Prefer Git Bash? Go to the folder with `cd /c/FMWLabs/hr-driven-identity-code/hr-lifecycle`, make the run folder with `Run=/c/FMWLabs/results/hr-driven-identity-04-access-and-movers/lab1/$(date -u +%Y-%m-%dT%H%M%SZ); mkdir -p "$Run"`, and every step runs the same there except one command: print the review sheet in step 5 with `cat "$Run/ch04/residual/residual-review.csv"`. In a clone of the repository, use the `examples` folder of the same name.

<!-- lab-setup:end -->

1. List the reads and their permissions:

    ```powershell
    python python/graph_export.py --task access-read --list
    ```

    Expected output:

    ```text
    Task access-read: EntitlementManagement.Read.All, User.Read.All
      GET /identityGovernance/entitlementManagement/assignmentPolicies  [EntitlementManagement.Read.All]
      GET /identityGovernance/entitlementManagement/assignments  [EntitlementManagement.Read.All]
      GET /users/{userId}/transitiveMemberOf/microsoft.graph.group  [User.Read.All]
    ```

2. Lint the program's policies over the population:

    ```powershell
    python python/access_assignment.py lint config/access --population tests/fixtures/ch04/population.json
    ```

    Expected output:

    ```text
    Policies: 3 files
    Lint: 0 Finding, 0 Warn, 0 Info
    ```

3. Lint five broken policies:

    ```powershell
    python python/access_assignment.py lint tests/fixtures/ch04/bad-access --population tests/fixtures/ch04/population.json
    ```

    Expected output:

    ```text
    Policies: 5 files
    Lint: 5 Finding, 2 Warn, 0 Info
      AA-01 Finding: AUTO via group membership: rule uses memberOf; from November 3, 2026 the policy is quarantined and adds and removes nothing
      AA-02 Finding: auto-by-department.json, auto-second-policy.json: 2 users match more than one automatic policy on one package; they can lose access
      AA-05 Finding: AUTO infra admin eligibility: automatic policy doesn't both create and remove assignments
      AA-07 Finding: REQUEST with no fallback: request policy doesn't route to the manager with a fallback approver
      AA-09 Finding: AUTO infra admin eligibility: tier T1 access assigned by rule; privileged access is requested and activated through PIM
      AA-04 Warn: AUTO Program Ops by department name: rule reads no coded slot or worker type; write it on the codes HR owns
      AA-06 Warn: AUTO Program Ops by department name: grace period 30 days is over the workbook's recommended 14 days
    ```

    The exit code is 2 (type `$LASTEXITCODE` to see it). Find AA-01 (a rule on `memberOf`), AA-02 (two users match two automatic policies on one package) and AA-09 (tier T1 access assigned by rule).

4. Scan the tenant's policies for `memberOf`:

    ```powershell
    python python/access_assignment.py memberof-scan --policies tests/fixtures/ch04/assignment-policies.json
    ```

    Expected output:

    ```text
    Assignment policies read: 4; using memberOf: 1
      MS-01 Finding: Shared drives (legacy): AUTO via group membership
    ```

5. List a mover's residual:

    ```powershell
    python python/access_assignment.py residual --mover tests/fixtures/ch04/mover.json --assignments tests/fixtures/ch04/mover-assignments.json --memberships tests/fixtures/ch04/mover-memberships.json --policies config/access --as-of 2026-11-01T12:00:00Z --cloud gcc --out "$Run\ch04\residual"
    ```

    Expected output:

    ```text
    Mover jordan.diaz@contoso.example: 8 items held, 3 to the residual review
    Residual: 1 Finding, 3 Warn, 0 Info
    Written to C:/FMWLabs/results/hr-driven-identity-04-access-and-movers/lab1/<run>/ch04/residual (residual-review.csv goes to the manager of record)
    ```

    Print the review sheet:

    ```powershell
    Get-Content "$Run\ch04\residual\residual-review.csv"
    ```

    Expected output:

    ```text
    item,kind,via,class
    Grants reporting workspace,access package,REQUEST Grants reporting,requested: review
    APP-Legacy-Timekeeping-Approvers,group,direct or nested assignment,outside packages: review
    SHARE-ProgramOps-Finance,group,direct or nested assignment,outside packages: review
    ```

    It holds one requested package and two groups outside packages. The Finding is RV-02: the review is still open 13 days after the move, past the program's ten.

6. Run the tests:

    ```powershell
    python -m pytest -q -p no:cacheprovider tests
    ```

    Expected: the last line is `57 passed` and the time the run took.

    <!-- lab-setup:begin lab-1-close (generated by scripts/generate_labs.py from data/lab-setup.yml; not part of the reviewed page) -->

    Nothing to clean up: the kit's folder is as you unzipped it, and this run's results stay in `$Run`. List every run you've made of this lab:

    ```powershell
    Get-ChildItem C:\FMWLabs\results\hr-driven-identity-04-access-and-movers\lab1 -Name
    ```

    Expected output: one line per run, oldest first, the last one this run:

    ```text
    <run>
    ```

    <!-- lab-setup:end -->

## Exercise: Lab 2, your test tenant (5 minutes to read)

*Not run by the authors.* Follow the workbook's [Lab 2](../../project-plans/developer-workbooks/hr-driven-identity/04-access-from-attributes-and-the-mover-review.md#lab-2-test-tenant) in a worldwide or GCC test tenant with Microsoft Entra ID Governance trial or test licenses, never production, two test access packages and three test users with coded attributes.

<!-- labs:begin module-lab-2-commands (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-note #module-lab-2-commands collapse="false" title="The Lab 2 commands, against your test environment"}
Every command in [Lab 2](../../project-plans/developer-workbooks/hr-driven-identity/04-access-from-attributes-and-the-mover-review.md#lab-2-test-tenant), in order, against your test environment, never production.

Replace each `<placeholder>` with your test environment's value.

The chapter's steps say what each command does and what to look for.

In a POSIX shell (Git Bash on Windows):

```bash
# Step 1: Export
export HRLC_GRAPH_TOKEN='<graph-token>'
python python/graph_export.py --task access-read --cloud gcc --param userId=<test-user-id> --out exports/access
python python/access_assignment.py memberof-scan --policies exports/access/assignment-policies.json

# Step 2: Create one policy
mkdir -p my-access
python -c "import json; d=json.load(open('config/access/auto-program-operations.json')); d['accessPackage']['id'] = '<test-package-id>'; d['automaticRequestSettings']['gracePeriodBeforeAccessRemoval'] = 'PT1H'; json.dump(d, open('my-access/auto-program-operations.json', 'w'), indent=2)"
python python/access_assignment.py lint my-access --population tests/fixtures/ch04/population.json
python -c "import json; d=json.load(open('my-access/auto-program-operations.json')); d.pop('_program'); json.dump(d, open('my-access-body.json', 'w'), indent=2)"
```

In PowerShell 7:

```powershell
# Step 2: Create one policy
Connect-MgGraph -Environment Global -TenantId <tenant-id> -Scopes EntitlementManagement.ReadWrite.All
New-MgEntitlementManagementAssignmentPolicy -BodyParameter (Get-Content my-access-body.json -Raw | ConvertFrom-Json -AsHashtable)

# Step 3: Move a test user
../validation-kit/Invoke-ValidationKit.ps1 -OutputPath out/ch04-vk-before -CheckId VK-DG-05

# Step 3: Move a test user
../validation-kit/Invoke-ValidationKit.ps1 -OutputPath out/ch04-vk-after -CheckId VK-DG-05 -InputPath out/ch04-vk-before/<before-run-id>/Snapshot
```

In a POSIX shell (Git Bash on Windows):

```bash
# Step 4: Run the residual
python python/graph_export.py --task access-read --cloud gcc --param userId=<test-user-id> --out exports/access-after
python python/access_assignment.py residual --mover my-mover.json --assignments exports/access-after/mover-assignments.json \
    --memberships exports/access-after/mover-memberships.json --policies my-access --as-of <now> --cloud gcc --out out/ch04/residual-test

# Step 4: Run the residual
python -c "import json; p='my-mover.json'; d=json.load(open(p)); d['reviewCompletedDateTime'] = '<review-completed>'; json.dump(d, open(p, 'w'), indent=2)"
python python/access_assignment.py residual --mover my-mover.json --assignments exports/access-after/mover-assignments.json \
    --memberships exports/access-after/mover-memberships.json --policies my-access --as-of <later> --cloud gcc --out out/ch04/residual-test-2
```

In PowerShell 7:

```powershell
# Step 5: Back it out
Remove-MgEntitlementManagementAssignmentPolicy -AccessPackageAssignmentPolicyId <policy-id>
```

In a POSIX shell (Git Bash on Windows):

```bash
# Step 5: Back it out
rm -rf exports out/ch04 out/ch04-vk-before out/ch04-vk-after my-access my-access-body.json
```
:::

<!-- labs:end -->

- **What you do:** export the policies and run the scan beside Learn's read-only script, create one automatic policy, move a test user through the pipeline, and run the residual review.
- **Permissions:** a reader app with a certificate holding `EntitlementManagement.Read.All` and `User.Read.All`; the Identity Governance Administrator role to create the policy.
- **Back-out:** remove the test policy, choosing whether its assignments are removed; restore the test user's code through the pipeline; remove the reader app, its permissions and certificate; delete the export and output folders.

To run this read-only assessment for real, outside the lab, see [Assessments you can run against production](../../reference/permissions-by-run.md#production-assessments).

## Knowledge check (5 minutes)

1. From November 3, 2026, what happens to an automatic assignment policy whose rule uses `memberOf`?
    a. It's deleted
    b. It's quarantined: it stays, but adds and removes nothing until the operator is removed
    c. It's converted to a request policy
    d. Nothing changes; `memberOf` is still supported
2. Two automatic policies on one package each match the same two users. Which rule flags it, and why does it matter?
    a. AA-02; users who match two policies, or move between them, can lose access
    b. AA-03; the package goes over 15,000 identities
    c. AA-06; the grace period doubles
    d. AA-08; the rule is outside the evaluator's subset
3. A package grants tier T1 administrator eligibility to everyone whose organization code matches. What's wrong?
    a. Nothing, if the grace period is zero
    b. Privileged access is assigned by rule; HR attributes should decide who may request eligibility, and the role is activated through PIM
    c. The rule must use `memberOf` instead
    d. Only the manager can be in scope
4. In the residual review, which items go to the supervisor of record?
    a. Every assignment and group the mover holds
    b. Only dynamic groups
    c. Assignments from request policies and groups held outside packages
    d. Only packages removed by rule after the grace period

::: {.callout-tip collapse="true"}
## Check your answers
1. **b.** Quarantined, adding and removing nothing; Learn publishes a read-only script to find them. Taught in the guide's [Step 4](../../books/guides/hr-driven-identity-implementation.md#step-4-assign-access-from-attributes-and-review-what-a-move-leaves) and [The lint](../../project-plans/developer-workbooks/hr-driven-identity/04-access-from-attributes-and-the-mover-review.md#the-lint).
2. **a.** One automatic policy per package unless scopes never overlap. Taught in [The lint](../../project-plans/developer-workbooks/hr-driven-identity/04-access-from-attributes-and-the-mover-review.md#the-lint) and the guide's [Dangers](../../books/guides/hr-driven-identity-implementation.md#dangers).
3. **b.** AA-09; SCuBA MS.AAD.7.5v1 keeps highly privileged roles in a privileged access management system. Taught in the guide's [Step 4](../../books/guides/hr-driven-identity-implementation.md#step-4-assign-access-from-attributes-and-review-what-a-move-leaves) and [Book 03, where dynamic membership stops](../../books/b03-hr-identity/10-from-attributes-to-access.md#where-dynamic-membership-stops).
4. **c.** *Requested: review* and *outside packages: review* items. Taught in [The mover's residual review](../../project-plans/developer-workbooks/hr-driven-identity/04-access-from-attributes-and-the-mover-review.md#the-movers-residual-review).
:::

## Summary (2 minutes)

You linted three good and five broken assignment policies over a population, found a `memberOf` policy in a tenant export, and listed one mover's residual access with an overdue review.

**The evidence an ISSO keeps** for Gate 4: the reviewed policy files, the lint's clean run and the hash of each body sent; the `memberof-scan` output with zero rows; AA-09's clean run; each mover's residual sheet, the manager's decisions and the transfer-to-review interval; and the separation-of-duties settings in the package configuration. The full list is in the workbook's [Federal requirements and evidence](../../project-plans/developer-workbooks/hr-driven-identity/04-access-from-attributes-and-the-mover-review.md#federal-requirements-and-evidence).

**Next:** [Module 5: Check certificate-based authentication](05-certificate-based-authentication.md).
