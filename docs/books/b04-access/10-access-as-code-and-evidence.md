---
title: "Chapter 10 — Access as Code, and the Evidence It Produces"
description: "How the program holds Conditional Access, PIM settings, groups, access packages and access reviews as versioned code, applies them through change control, detects drift, and maps the resulting records to NIST SP 800-53 AC-2, AC-3, AC-6, IA-2 and CA-7."
doc-type: workbook-chapter
audience: [Executive, Technical, Customer]
family: b04-access
book: B04
part: How
series-order: 10
status: baseline
lifecycle: active
tiers_adopted: []
lifecycle_review: 2027-04-01
---

# Chapter 10 — Access as Code, and the Evidence It Produces

*An access policy that exists only as portal clicks can't be diffed, reviewed, or replayed, so it can't be assessed; held as code, every access decision has a source, a history, and an approver.*

::: {.callout-note}
## In this chapter
Which access objects the workbook recommends keeping in a repository, and the tools that apply them (Microsoft Graph, the Terraform `azuread` provider, Microsoft365DSC, and Microsoft Entra Tenant Governance configuration management), with each tool's status as of October 2026. Then the change-control rules that make the repository the only normal path to production, how drift is detected and closed, and the evidence an assessor reads, mapped to NIST SP 800-53 AC-2, AC-3, AC-6, IA-2 and CA-7.
:::

![The chapter on one page.](../../images/diagrams/b04-access/art/ch10-opening.png){#fig-ch10-opening fig-alt="Chapter overview. Access as Code, and the Evidence: The rules live in files. People check every change. Part 1, Write it: In a file. Policies, roles, groups; All in one library. Part 2, Check it: Before it goes in. Someone else reads it; Tests run. Part 3, Apply it: A machine does it. Not by hand; The record is made for you. Part 4, Watch it: Every day. Does the tenant match the file?; If not, find out why. What an assessor reads: What it should be; What it is; Who said yes. If someone clicks it in by hand, you will see it."}

The earlier chapters decided what the access policies are: the Conditional Access library ([Chapter 07](07-the-conditional-access-policy-library.md)), PIM role settings ([Chapter 08](08-pim-self-request-with-approval.md) and [Appendix B](appendix-b-pim-role-settings.md)), and the governance machinery ([Chapter 09](09-access-governance.md)). This chapter is about how those decisions are held. A Conditional Access estate that nobody can diff is a control that no assessor can trace: IA-2 and AC-6 become assertions, and drift stays invisible until it becomes a finding.

The invariant this chapter enforces is that every access decision has a reviewable source of truth, that a pipeline applies that source, and that a monitor checks the tenant against it. Three consequences follow. A change is a pull request with an author and a reviewer, not an edit someone remembers making. The tenant can be compared with intent at any time. And the evidence (who approved what, when it was deployed, whether it is still true) is produced by doing the work, not reconstructed for the assessment.

![The access-as-code loop: changes go through a pull request and a two-person review, a pipeline applies them in report-only mode first, a monitor compares the tenant with the baseline, and drift opens an issue that is closed in the repository or by reverting the tenant.](../../images/diagrams/b04-access/art/ch10-access-as-code-loop.png){#fig-ch10-access-as-code-loop fig-alt="Left to right. A gray box, repository, holds Conditional Access, PIM settings, groups, access packages and reviews as files. It feeds an orange box, pull request, with author and a different reviewer and automated checks such as the emergency-access exclusion. That feeds a blue box, pipeline, which applies through Microsoft Graph with a federated workload identity, report-only first. That feeds a blue box, Entra ID tenant. A purple box, drift monitor, compares the tenant with the baseline every six hours. A dashed red arrow labeled drift goes from the monitor back to the repository as an issue. A gray box, evidence store, receives commits, pipeline runs, audit records and drift results."}

## What goes in the repository

Every access object the program governs has a file in the repository, one file per object, named for the object's display name. The safety rules travel with the files and are checked before merge.

| Object class | Held as | Safety rule checked before merge |
|---|---|---|
| Conditional Access policies, named locations, authentication strengths | One JSON or HCL file per object | Every blocking or grant policy that has a user scope excludes the emergency access group, except CA090, which excludes nobody by design; policies that target only workload identities (CA015, CA037) have no user scope to exclude from ([Chapter 07](07-the-conditional-access-policy-library.md)); new and changed policies deploy as report-only, except `PIM-Activation-c1` and `ProtectedActions-c2`, which must be On before their context is selected |
| PIM role settings for Entra roles and PIM for Groups | One file per role policy (the role's rules) | Activation requires the authentication context `c1` and justification for every role, and approval by the tier's approver group for Tier 0 and Tier 1 roles; a Tier 2 role without approval cites its documented risk acceptance; no rule permits a permanent active assignment except the documented emergency accounts ([Chapter 08](08-pim-self-request-with-approval.md)) |
| Eligible role assignments | One file per role, listing eligible groups | Eligibility goes to role-assignable groups, not individuals ([Chapter 04](04-privileged-roles-and-tiers.md)) |
| Groups used for access | One file per group | Names follow the `APP-` convention; no nested members; dynamic rules only where the risk tier allows ([Chapter 09](09-access-governance.md#naming-and-membership-type)) |
| Catalogs, access packages, assignment policies | One file per package with its policies | Expiry set (never "never"); approval chain matches the tier; incompatible packages listed both ways |
| Access review definitions | One file per review series | Fallback reviewer present whenever reviewers are managers or owners; auto-apply and no-response default match the schedule in [Chapter 09](09-access-governance.md#cadence) (auto-apply is off for Microsoft 365 group membership) |
| Lifecycle Workflows | One file per workflow | Leaver workflows include "remove all access package assignments" and "revoke all refresh tokens" |

Port authentication (802.1X) and certificate lifecycle automation are the other half of the identity-as-code work in the program's compliance series; they are network and PKI subjects and stay there ([Vol VI Book 02](https://github.com/WhalerMike/modernization-workbook/blob/main/docs/compliance/Vol_VI_Book_02_Identity_Access_as_Code.md), with [Vol I Book 02](https://github.com/WhalerMike/modernization-workbook/blob/main/docs/compliance/Vol_I_Book_02_Network_Access_Control_802_1X.md) and [Vol I Book 03](https://github.com/WhalerMike/modernization-workbook/blob/main/docs/compliance/Vol_I_Book_03_Certificates_Tokens_Cryptographic_Identity.md)).

## The tools, and where each one stands

Every tool below ends in Microsoft Graph, which is the only programmatic interface to these objects. The differences are in how much they cover, whether they hold state, and who maintains them.

### Microsoft Graph and Microsoft Graph PowerShell

Graph exposes every object class in the table: Conditional Access policies, authentication strength policies, PIM role management policies and their rules, access packages and assignment policies, access review schedule definitions, and Lifecycle Workflows. Creating a Conditional Access policy needs `Policy.Read.All` and `Policy.ReadWrite.ConditionalAccess`, and Microsoft notes a known issue where the call can require consent to additional permissions.[^c10-ca-create] PIM role settings are `unifiedRoleManagementPolicy` objects whose rules (approval, enablement, expiration, notification, and authentication context) are updated individually; managing the rules for Entra roles needs `RoleManagementPolicy.ReadWrite.Directory`, and Privileged Role Administrator is the least-privileged role for the task.[^c10-pim-rules] Access packages and policies need `EntitlementManagement.ReadWrite.All`, and access review definitions need `AccessReview.ReadWrite.All`.[^c10-ap-policy][^c10-create-review]

Graph is the right tool for objects nothing else covers well, and for the read side of every check. It holds no state of its own, so "desired state" has to live in the repository and comparison has to be written.

### The Terraform `azuread` provider

HashiCorp's `azuread` provider was at v3.10.0 (September 24, 2026) as of October 2026.[^c10-tf-release] Its documented resources cover Conditional Access policies, named locations, authentication strength policies, groups and group members, administrative units, app role assignments, directory role eligibility schedule requests, PIM for Groups eligibility and assignment schedules, PIM for Groups role management policies, and catalogs, access packages, assignment policies, and their resource associations.[^c10-tf-resources] The resource list has no access review definitions, no Lifecycle Workflows, and no role management policy for Entra directory roles (only for groups), so Entra role PIM settings, reviews, and workflows need another tool.[^c10-tf-resources] The Conditional Access resource needs `Policy.ReadWrite.ConditionalAccess` and `Policy.Read.All` for a service principal, or the Conditional Access Administrator role for a user.[^c10-tf-ca]

Terraform holds state, which is its strength for drift: `terraform plan -detailed-exitcode` returns 0 when nothing differs and 2 when the plan has changes, and `-refresh-only` updates the state to match objects changed outside Terraform without changing them.[^c10-tf-plan]

### Microsoft365DSC

Microsoft365DSC is an open-source PowerShell Desired State Configuration module for configuring, exporting, and monitoring Microsoft 365 tenants. As of October 2026 its repository lives in the `Microsoft365DSC` GitHub organization, is active, and released version 2.26.1015.1 on October 14, 2026.[^c10-m365dsc-repo][^c10-m365dsc-release] Its Entra resources include Conditional Access policies, authentication strength policies, role settings (PIM rules) for Entra roles and for PIM for Groups, role and group eligibility schedules, entitlement management catalogs, packages, assignment policies and connected organizations, access review definitions, and Lifecycle Workflows.[^c10-m365dsc-resources] That makes it the one tool here that covers every object class in the table. The 2.x module expects PowerShell 7.6 or later for everything except compiling and applying configurations from Windows PowerShell.[^c10-m365dsc-pwsh] Treat it as a community project: check its release notes before every upgrade, and pin the version in the pipeline.

### Microsoft Entra Tenant Governance configuration management

Configuration management in Microsoft Entra Tenant Governance is built on the Tenant Configuration Management APIs in Microsoft Graph, which are generally available.[^c10-tcm-concepts][^c10-tg-overview] You write a baseline (a JSON list of resources and their desired property values, up to 200 resource instances each), a monitor checks the tenant against it, and every detected difference is reported as a drift object that lists each property whose value differs.[^c10-tcm-concepts][^c10-tcm-deploy][^c10-tg-monitor] Its Entra resource types include Conditional Access policies, named locations, authentication strength and authentication method policies, groups, role definitions, role settings, role eligibility schedule requests, and entitlement management catalogs, packages, and assignment policies; access review definitions and Lifecycle Workflows aren't among them as of October 2026.[^c10-tcm-entra]

The limits shape how it is used:[^c10-tcm-api][^c10-tcm-licensing]

| Limit | Value |
|---|---|
| Monitors per tenant | 30 |
| Run interval | Every six hours, fixed |
| Resources monitored per day, per tenant | 800 with P1 or P2; Entra ID Governance adds 10 a day per license |
| Snapshot extraction | 20,000 resources a month (Governance adds 35 a month per license); 12 visible snapshot jobs |
| Snapshot retention | 7 days |
| Fixed drift retention | Deleted 30 days after it is resolved |
| Baseline update | Deletes that monitor's earlier results and drifts[^c10-tg-update] |

Two of those rows are evidence rules in disguise. Snapshots and resolved drifts expire, and editing a baseline erases its history, so the pipeline exports every monitoring result and drift to the evidence store before it changes a baseline. Monitors report drift; correcting it is done with whatever tool owns the object, and the next run marks the drift fixed.[^c10-tcm-faq][^c10-tg-results]

### Microsoft Entra Exporter

Microsoft's recoverability guidance recommends keeping known-good tenant states in a versioned repository, using the Tenant Configuration Management snapshot APIs for the resources they cover and Graph exports, for example with the open-source Microsoft Entra Exporter, for the rest. It also advises against merging extracts from different mechanisms, because a snapshot covers only the resources and properties its schema supports.[^c10-recoverability][^c10-recoverability-tenant][^c10-tg-snapshots] The Exporter's latest release was v3.0.1 (November 2025) as of October 2026.[^c10-exporter]

### Coverage, and the recommended choice {#coverage-and-the-programs-choice}

| Object class | Graph | Terraform `azuread` | Microsoft365DSC | Tenant configuration monitoring |
|---|---|---|---|---|
| Conditional Access policies, named locations, authentication strengths | Yes | Yes | Yes | Yes |
| PIM role settings, Entra roles | Yes | No | Yes | Yes |
| PIM role settings, PIM for Groups | Yes | Yes | Yes | Not listed |
| Role eligibility | Yes | Yes | Yes | Yes |
| Groups | Yes | Yes | Yes | Yes |
| Catalogs, access packages, assignment policies | Yes | Yes | Yes | Yes |
| Access review definitions | Yes | No | Yes | No |
| Lifecycle Workflows | Yes | No | Yes | No |

The table summarizes the tool references cited above. The program's reference choice is a design position, made to minimize the number of write paths while keeping drift detection native:

- **Write path:** Microsoft365DSC, because it is the only declarative tool that covers every object class, so each object has exactly one tool that writes it. A team already invested in Terraform can use the `azuread` provider for the classes it covers and Microsoft Graph PowerShell scripts for PIM role settings, access reviews, and Lifecycle Workflows; the rule that matters is one writer per object class, recorded in the repository.
- **Drift detection:** Tenant configuration monitoring for every class it covers, because it runs inside the service and needs no pipeline to stay healthy; a scheduled read-only comparison (Terraform plan or a Microsoft365DSC export compared with the repository) for access reviews and Lifecycle Workflows.
- **Backup export:** Entra Exporter weekly, stored separately from the baselines, as Microsoft advises.

![The recommended choice of tools: one writes, one watches, and one backs up.](../../images/diagrams/b04-access/art/ch10-write-watch-backup.png){#fig-ch10-write-watch-backup fig-alt="The recommended choice of tools. Write: Microsoft365DSC is the only tool that applies changes from the repository. Watch: the tenant configuration monitor compares the tenant with the baseline every six hours. Back up: Entra Exporter makes a weekly copy kept apart from the baselines. The monitor does not cover access reviews and Lifecycle Workflows, so a daily read-only comparison does."}

## Illustrative code

::: {.callout-warning}
The code in this chapter is illustrative. It hasn't been tested against a production tenant. Review it, replace every placeholder, and run it against a test tenant before you use it.
:::

### A Conditional Access policy as Graph JSON

The compliance series' illustrative policy needed three corrections. Graph identifies groups and authentication strengths by ID, not by name: the built-in phishing-resistant MFA strength is `00000000-0000-0000-0000-000000000004`, and the excluded emergency access group must be its object ID.[^c10-authstrength] And a new policy should first deploy as report-only (`enabledForReportingButNotEnforced`), not `enabled`. The example is the library's own end-state policy, CA022 ([Chapter 07](07-the-conditional-access-policy-library.md#wave-5-segments-and-the-end-state)), so it keeps CA022's name and Members scope: every guest and external user type is excluded through `excludeGuestsOrExternalUsers` with all external tenants, and the time-bound `CA-Exclude-PhishResistantNotReady` group is excluded alongside the emergency access group.[^c10-ca-guests][^c10-ca-alltenants]

```json
{
  "displayName": "CA022-Members-RequirePhishResistantMFA",
  "state": "enabledForReportingButNotEnforced",
  "conditions": {
    "users": {
      "includeUsers": ["All"],
      "excludeGroups": [
        "<emergency-access-group-object-id>",
        "<phish-resistant-not-ready-group-object-id>"
      ],
      "excludeGuestsOrExternalUsers": {
        "guestOrExternalUserTypes": "internalGuest,b2bCollaborationGuest,b2bCollaborationMember,b2bDirectConnectUser,otherExternalUser,serviceProvider",
        "externalTenants": {
          "@odata.type": "#microsoft.graph.conditionalAccessAllExternalTenants",
          "membershipKind": "all"
        }
      }
    },
    "applications": {
      "includeApplications": ["All"]
    },
    "clientAppTypes": ["all"]
  },
  "grantControls": {
    "operator": "OR",
    "authenticationStrength": {
      "id": "00000000-0000-0000-0000-000000000004"
    }
  }
}
```

Held as a file, the exclusion is visible in the pull request, where a reviewer (or the check below) can confirm it is present and points at the right group. A portal screenshot can't prove that over time. The production templates for the full policy library are in [Appendix A](appendix-a-conditional-access-templates.md).

### The same policy in Terraform

In the `azuread` provider, a hard-coded authentication strength ID takes the `/policies/authenticationStrengthPolicies/` prefix.[^c10-tf-ca] The Members scope is an `excluded_guests_or_external_users` block, which takes a list of guest or external user types and an `external_tenants` block with `membership_kind` set to `all`.[^c10-tf-guests]

```hcl
variable "emergency_access_group_id" {
  type        = string
  description = "Object ID of the emergency access (break-glass) group"
}

variable "phish_resistant_not_ready_group_id" {
  type        = string
  description = "Object ID of CA-Exclude-PhishResistantNotReady (time-bound members)"
}

resource "azuread_conditional_access_policy" "ca022" {
  display_name = "CA022-Members-RequirePhishResistantMFA"
  state        = "enabledForReportingButNotEnforced"

  conditions {
    client_app_types = ["all"]

    applications {
      included_applications = ["All"]
    }

    users {
      included_users  = ["All"]
      excluded_groups = [
        var.emergency_access_group_id,
        var.phish_resistant_not_ready_group_id,
      ]

      excluded_guests_or_external_users {
        guest_or_external_user_types = ["internalGuest", "b2bCollaborationGuest", "b2bCollaborationMember", "b2bDirectConnectUser", "otherExternalUser", "serviceProvider"]

        external_tenants {
          membership_kind = "all"
        }
      }
    }
  }

  grant_controls {
    operator                          = "OR"
    authentication_strength_policy_id = "/policies/authenticationStrengthPolicies/00000000-0000-0000-0000-000000000004"
  }
}
```

### A pre-merge check for the emergency access exclusion

This check runs in the pull request pipeline against the JSON files in the repository. It reads files only and changes nothing.

```powershell
#Requires -Version 7.0
# Federal Modernization Program: fail the build if any enabled or report-only
# Conditional Access policy in the repository doesn't exclude the emergency access group.
# CA090 (excludes nobody by design) and policies with no user scope (workload identities) are exempt.
param(
    [Parameter(Mandatory)] [string] $PolicyPath,
    [Parameter(Mandatory)] [string] $EmergencyGroupId
)

$failures = foreach ($file in Get-ChildItem -Path $PolicyPath -Filter '*.json') {
    $policy = Get-Content -Path $file.FullName -Raw | ConvertFrom-Json
    if ($policy.state -eq 'disabled') { continue }
    if ($policy.displayName -like 'CA090-*') { continue }
    if (-not $policy.conditions.users) { continue }

    $excluded = @($policy.conditions.users.excludeGroups)
    if ($excluded -notcontains $EmergencyGroupId) {
        [pscustomobject]@{
            File   = $file.Name
            Policy = $policy.displayName
            Reason = 'Emergency access group is not excluded'
        }
    }
}

if ($failures) {
    $failures | Format-Table -AutoSize
    throw "$(@($failures).Count) policy file(s) fail the emergency access exclusion check."
}
Write-Output 'All Conditional Access policy files exclude the emergency access group.'
```

### An access review definition in Microsoft Graph PowerShell

A quarterly review of an R1 (highest application risk tier) application access group, reviewed by the group's owners with a fallback reviewer, that removes denied members and, as the [Chapter 09](09-access-governance.md#cadence) schedule specifies for business applications, leaves unreviewed members unchanged. The shape follows Microsoft's examples for `New-MgIdentityGovernanceAccessReviewDefinition`, and the scope and reviewer queries follow Microsoft's security group tutorial and reviewer reference.[^c10-ar-cmdlet][^c10-ar-tutorial][^c10-ar-reviewers]

```powershell
#Requires -Modules Microsoft.Graph.Identity.Governance
Connect-MgGraph -Scopes 'AccessReview.ReadWrite.All'

$groupId    = '<application-access-group-object-id>'
$fallbackId = '<backup-application-owner-object-id>'

$params = @{
    displayName          = 'Quarterly review - APP-PAYROLL-USERS-R1'
    descriptionForAdmins = 'R1 application access; schedule in Book 04, Chapter 09'
    scope = @{
        '@odata.type' = '#microsoft.graph.accessReviewQueryScope'
        query         = "/groups/$groupId/transitiveMembers"
        queryType     = 'MicrosoftGraph'
    }
    reviewers = @(
        @{
            query     = "/groups/$groupId/owners"
            queryType = 'MicrosoftGraph'
        }
    )
    fallbackReviewers = @(
        @{
            query     = "/users/$fallbackId"
            queryType = 'MicrosoftGraph'
        }
    )
    settings = @{
        mailNotificationsEnabled        = $true
        reminderNotificationsEnabled    = $true
        justificationRequiredOnApproval = $true
        defaultDecisionEnabled          = $false
        instanceDurationInDays          = 14
        autoApplyDecisionsEnabled       = $true
        recommendationsEnabled          = $true
        recurrence = @{
            pattern = @{
                type       = 'absoluteMonthly'
                interval   = 3
                dayOfMonth = 1
            }
            range = @{
                type      = 'noEnd'
                startDate = '2027-01-01'
            }
        }
        applyActions = @(
            @{ '@odata.type' = '#microsoft.graph.removeAccessApplyAction' }
        )
    }
}

New-MgIdentityGovernanceAccessReviewDefinition -BodyParameter $params
```

With `defaultDecisionEnabled` set to `$false`, members nobody reviewed keep their access, and the escalation to the governance office is a follow-up on the review's "not reviewed" results. For privileged-role and guest reviews, set `defaultDecisionEnabled = $true` and `defaultDecision = 'Deny'`.

## Change control

The repository is the only normal path to production. The rules below are design positions; together they are how the program supports, and produces evidence for, CM-3 and CM-5 for the identity plane and the FedRAMP 20x change-management indicators, which ask that changes be logged and monitored, that machine-based resources be changed by redeploying version-controlled definitions rather than by editing in place where reasonable, and that testing and validation during deployment be automated.[^c10-ksi-cmt]

1. **Two people per change.** The author of a pull request can't approve it. Changes to Tier 0 objects (emergency access exclusions, PIM settings for Tier 0 roles, the pipeline's own permissions) need a second approver from the security team.
2. **Checks before merge.** Schema validation, the emergency access exclusion check, the safety rules in the object table, and a plan or dry run whose output is attached to the pull request.
3. **Report-only first.** New and changed Conditional Access policies deploy as report-only, run at least a week against the sign-in logs (the Conditional Access insights workbook in [Book 02, Chapter 10](../b02-identity/10-migrating-and-governing.md#workbooks)), and are switched to enabled in a second pull request that cites the impact review. The two authentication-context policies, `PIM-Activation-c1` and `ProtectedActions-c2`, are the exception: report-only doesn't count for them, so each is deployed On before its context is selected ([Chapter 08](08-pim-self-request-with-approval.md)).
4. **A pipeline identity with no secret.** The pipeline signs in as a service principal with workload identity federation ([Chapter 05](05-applications-and-workload-identities.md#workload-identity-federation)) and holds only the Graph permissions its object classes need.[^c10-idg-best-practices] That service principal can change every access policy in the tenant, so it is a Tier 0 asset: it has two owners, its permissions are reviewed monthly like every other Tier 0 asset, and a Conditional Access policy for workload identities restricts where it can sign in from.
5. **Emergency changes.** During an incident, an administrator may change a policy in the portal under a PIM activation with a ticket number as justification. The change is back-ported to the repository within one business day. Until then the drift monitor reports it, which is the point: an emergency change that never reaches the repository stays visible.
6. **Rollback is a revert.** Undoing a change means reverting its commit and redeploying, so the rollback has the same record as the change.

![The pipeline identity and the four guards around it.](../../images/diagrams/b04-access/art/ch10-pipeline-tier0.png){#fig-ch10-pipeline-tier0 fig-alt="The pipeline identity is a service principal that applies every approved change to the tenant, so it is a Tier 0 asset. Four guards: no secret, because it uses workload identity federation; few permissions, only what its objects need; two owners, with permissions reviewed monthly; and known places only, because Conditional Access limits where it signs in from."}

![An emergency change stays visible as drift until it reaches the repository.](../../images/diagrams/b04-access/art/ch10-emergency-change.png){#fig-ch10-emergency-change fig-alt="An emergency change in four steps. During an incident, an administrator changes a policy in the portal under PIM with a ticket number. Within hours the monitor reports it as drift, until someone closes it. Within one business day it goes back to the repository through a pull request reviewed by a second person. At the next run the drift closes because the tenant and the repository match again."}

## Drift detection and closure

Code governs the policy, but a Global Administrator can still change the tenant directly. Drift detection is the control that catches those changes, and the design rule is the program's own: close each finding at the source, never by editing the copy. [Book 03, Chapter 11](../b03-hr-identity/11-drift-metrics-and-evidence.md) closes findings the same way, at the right end.

| Object classes | Detector | Cadence | Output |
|---|---|---|---|
| Conditional Access, authentication strengths, named locations, role settings, role eligibility, groups, access packages and policies | Tenant configuration monitor against the repository's baseline | Every six hours (fixed) | Drift objects with the differing properties, exported to the evidence store |
| Access review definitions, Lifecycle Workflows | Scheduled read-only comparison (Microsoft365DSC export, or `terraform plan -detailed-exitcode` where Terraform owns the object) | Daily | Diff attached to an issue when anything differs |
| Directory objects outside both | Identity assessment baseline in Git ([Book 02, Chapter 10](../b02-identity/10-migrating-and-governing.md#git-based-drift-detection)) | Weekly | Drift report and an issue |
| Whole tenant, for recovery | Entra Exporter | Weekly | Export kept separately from baselines |

Every drift is one of two things, and the issue records which:

- **Unauthorized or accidental.** Redeploy the repository's version, which closes the drift on the next monitor run, and investigate who made the change from the audit log.[^c10-misconfig]
- **Intended but not yet in code.** Usually an emergency change. Back-port it through a pull request, which updates the baseline. Export the monitor's results first, because a baseline update deletes them.

![The two kinds of drift, and which side each one corrects.](../../images/diagrams/b04-access/art/ch10-two-drifts.png){#fig-ch10-two-drifts fig-alt="When the tenant and the repository differ, the drift is one of two things. Nobody approved it, so it is unauthorized or accidental: fix the tenant by redeploying the repository version, and find out who made the change. It was intended, usually an emergency change: fix the repository by exporting the monitor results first and then opening a pull request."}

A drift open for more than one business day is reported to the governance office. A drift on a Tier 0 object (an emergency access exclusion removed, a PIM approval rule relaxed) is a security incident.

### The pipeline as a control {#b04-10-pipeline-control-states}

Change control and drift detection are themselves a control, the one that keeps every other control in this book at its approved state. They carry the conventions of [Book 00, Appendix D](../b00-orientation/appendix-d-control-states-and-evidence.md) briefly here; the controls they deploy carry their own rollout in [Chapter 07](07-the-conditional-access-policy-library.md#rollout-from-report-only-to-enforcement), [Chapter 08](08-pim-self-request-with-approval.md#build) and [Chapter 09](09-access-governance.md#b04-ar-rollout).

**Authority:** Mandated for reviewing, approving and recording changes and restricting who can make them, where the agency's baseline selects CM-3 and CM-5;[^c10-p4-cm] risk-based recommended for the repository, the two-person rule, the pipeline identity and the drift cadences, which are the program's design.
**Applies:** all tenants. License-dependent: the tenant configuration monitor needs Microsoft Entra ID P1 or P2.[^c10-tcm-licensing] Environment-dependent: Learn's Tenant Governance pages and its government feature table don't state the monitor's availability in GCC, so it is not yet specified;[^c10-p4-gov] where it isn't available, the scheduled read-only comparison in [the drift table](#drift-detection-and-closure) covers its object classes.

| Template step | Here |
|---|---|
| Prerequisites, pilot | The repository and pipeline, first run read-only against the tenant to produce a baseline that matches it |
| Report-only or audit phase | The drift monitor alone, before any deployment from the pipeline: drift reported, nothing changed |
| Enforcement | Branch protection and the pipeline identity as the normal path to production (rules 1 to 4 above) |
| Rollback | A revert of the commit (rule 6); for the pipeline itself, its service principal disabled and changes made under PIM with a ticket (rule 5) until it's fixed |
| Exclusions | Emergency changes only, back-ported within one business day |
| Telemetry, evidence, day-two | The drift outputs above, [What the assessor reads](#what-the-assessor-reads), and the governance office as owner |

**Evidence checklist**

- [ ] **Configuration:** the repository at the period's end commit, branch protection settings, and the pipeline service principal's permissions
- [ ] **Operational:** merged pull requests with their approvals and plan output, and drift results for the period
- [ ] **Test:** a deliberate drift in a test tenant (an exclusion removed in the portal) that the monitor reported and the pipeline redeployed, with dates
- [ ] **Exception:** emergency changes and their back-port pull requests
- [ ] **Assessor-ready artifact:** the evidence package for the period ([below](#the-evidence-package-for-a-period))

**Control states.** <!-- Book 00, Appendix D: Designed, Configured, Enforced, Evidenced, Operated -->

| State | This page | Evidence |
|---|---|---|
| Designed | [What goes in the repository](#what-goes-in-the-repository) and the change-control rules | The approved repository layout and rules |
| Configured | The pipeline and its checks | Pipeline definition and branch protection settings |
| Enforced | The pipeline identity as the only normal writer | Audit log showing changes by the pipeline, and emergency changes back-ported |
| Evidenced | The deliberate-drift test | Test record and the drift object it produced |
| Operated | The drift cadences | Drift reports and governance office escalations |

A finding this page addresses is ready for closure when every applicable state has evidence; the authorizing official or assessor decides.

## What the assessor reads

Configuration evidence proves a setting existed. Operational evidence proves the setting did its job. An assessor needs both, and needs them for the whole assessment period, not just the day of the visit.

![Three kinds of record support the access controls: configuration files support enforcement controls, records of use support account-management and review controls, and drift and change records support continuous monitoring.](../../images/diagrams/b04-access/art/ch10-control-evidence-map.png){#fig-ch10-control-evidence-map fig-alt="Three boxes on the left feed three green boxes on the right. A gray box, configuration: policy and settings files for Conditional Access, PIM role settings, packages and review definitions, feeds AC-3, AC-6 and IA-2, policies enforced as approved, and by a dashed line AC-2, AC-5 and AC-6(7). A purple box, operation: request and approval audit, review history and applied results, Lifecycle Workflows runs, feeds AC-2, AC-5 and AC-6(7), accounts approved, reviewed and removed. A purple box, monitoring: monitor results and drifts, pull requests and pipeline runs, feeds CA-7, ongoing monitoring and response, and by a dashed line AC-3, AC-6 and IA-2."}

### Control mapping

The control statements are summarized from the NIST SP 800-53 Rev. 5 catalog (release 5.2.0) as FedRAMP publishes it.[^c10-sp80053][^c10-fedramp-ac][^c10-fedramp-ia][^c10-fedramp-ca] FedRAMP doesn't set the AC-2 account-review frequency or the AC-6(7) privilege-review frequency; both stay organization-defined, so the system security plan states the program's schedule from [Chapter 09](09-access-governance.md#cadence).[^c10-fedramp-ac] The mechanisms and evidence are the program's.

| Control | What it requires (summary) | How the program meets it | Evidence the assessor reads |
|---|---|---|---|
| AC-2 Account Management | Define account types, require approvals for account and group membership, create, modify, disable, and remove accounts per policy, monitor use, review accounts at a defined frequency, and align account management with personnel termination and transfer | HR-driven provisioning and Lifecycle Workflows ([Book 03](../b03-hr-identity/index.md)); access packages with approval and expiry; scheduled access reviews | Package policies in the repository; entitlement management audit records per request; review history reports; Lifecycle Workflows run history |
| AC-2(4) Automated Audit Actions | Automatically audit account creation, modification, enabling, disabling, and removal | Entra audit log streamed to the workspace with one-year retention | Workspace retention setting; sample audit queries for each action |
| AC-3 Access Enforcement | Enforce approved authorizations for logical access | Conditional Access policies and group-based application assignment | Policy files and their deployment history; tenant configuration monitor results showing no unresolved drift; sign-in logs showing policies applied |
| AC-5 Separation of Duties | Document duties and define access authorizations that support separating them | Three-party group model; incompatible access packages; two-person pull requests | Incompatibility settings in package files; pull request approvals showing author and approver differ |
| AC-6 Least Privilege | Allow only the access users need for assigned tasks | PIM eligibility instead of standing roles; tiered packages with expiry | PIM role settings files; eligible and active assignment reports; package expiry settings |
| AC-6(7) Review of User Privileges | Review privileges assigned to roles and classes of users at a defined frequency; reassign or remove as needed | PIM role reviews with auto-apply: monthly for Tier 0 roles, quarterly for the rest; the frequency is the workbook's recommendation; the control leaves it organization-defined, so the agency sets it[^c10-fedramp-ac] | PIM review results and applied removals for each review cycle |
| IA-2, IA-2(1), IA-2(2) Identification and Authentication | Uniquely identify and authenticate users; MFA for privileged and non-privileged accounts, which FedRAMP's guidance says must be phishing-resistant per current CISA guidance | Conditional Access with the phishing-resistant authentication strength ([Chapter 07](07-the-conditional-access-policy-library.md)) | Policy files; sign-in logs showing the authentication strength satisfied; the authentication methods registration report |
| CA-7 Continuous Monitoring | A system-level continuous monitoring strategy: defined metrics, monitoring and assessment frequencies, ongoing assessment and monitoring, correlation and analysis, response actions, and status reporting | Six-hourly configuration monitoring; daily comparisons for the rest; drift issues with resolution records; review completion metrics | Exported monitoring results and drift objects; issue history; the monthly governance metrics below |

### FedRAMP 20x indicators

Under FedRAMP 20x the same records support Key Security Indicators. The indicator IDs, titles, and statements are from FedRAMP's published pages; which records support which indicator is the program's mapping.[^c10-ksi-iam][^c10-ksi-cmt]

| Indicator | What it asks | Records from this book |
|---|---|---|
| `KSI-IAM-AAM` Automating Account Management | Account, role, and group lifecycles and privileges are managed through automation | Lifecycle Workflows runs; package assignment and expiry records; review auto-apply results |
| `KSI-IAM-ELP` Ensuring Least Privilege | Access is limited to what each user or device needs, and continuously reviewed | Tiered packages; review history; separation-of-duties settings |
| `KSI-IAM-JIT` Authorizing Just-in-Time | A least-privilege, just-in-time authorization model, continuously reviewed | PIM settings files; activation audit records; monthly (Tier 0) and quarterly PIM reviews |
| `KSI-IAM-APM` Adopting Passwordless Methods | Passwordless where feasible, otherwise phishing-resistant MFA | Conditional Access authentication strength policies and sign-in evidence |
| `KSI-CMT-LMC` Logging Changes | Changes to the offering are logged and monitored | Pull requests, pipeline runs, Entra audit records, drift monitoring |
| `KSI-CMT-RMV` Redeploying vs Modifying | Changes go through redeploying version-controlled resources where reasonable | The repository as the only normal path; emergency changes back-ported |
| `KSI-CMT-VTD` Validating Throughout Deployment | Testing and validation of changes during deployment is automated | Pre-merge checks; report-only stage; plan output attached to each pull request |

The compliance series takes these records further, into the evidence contract and the attestation loop ([Book 12, Chapter 02](../b12-security-operations/02-the-evidence-contract.md), [Book 15, Chapter 11](../b15-day2-operations/11-attestation-and-the-compliance-app.md)), and its governance book carries the program's control contract for lifecycle automation and certification campaigns ([Vol IX Book 06](https://github.com/WhalerMike/modernization-workbook/blob/main/docs/compliance/Vol_IX_Book_06_Identity_Access_Governance.md)).

### The evidence package for a period

For each month, the pipeline assembles the period's records in the evidence store, and the governance office signs off the monthly metrics:

| Item | Source |
|---|---|
| The repository's state at period end, and every merged pull request with its approvals | Git host |
| Pipeline runs, with plan or dry-run output | Pipeline logs |
| Monitoring results and drift objects, with each drift's resolution | Tenant configuration monitoring, exported |
| Review history reports and per-instance results for reviews that closed in the period | Access reviews, exported ([Chapter 09](09-access-governance.md#how-the-program-evidences-reviews)) |
| Entitlement management and PIM audit records | Log Analytics workspace |
| The exception register, with changes in the period | Governance office |
| Governance alert rules and the alerts they fired in the period | Azure Monitor alert rules on the Log Analytics workspace |
| Custom review and entitlement reports for the period (for example, denied access and its removal date, decisions with no justification) | Azure Data Explorer, from scheduled exports |
| Run history of the scheduled governance runbooks that produce those exports | Azure Automation |
| Metrics: reviews completed on time; denials applied within five business days; packages without expiry (target zero); drift open more than one business day; emergency changes back-ported within one business day | Computed from the records above |

### Governance operations evidence

Four Microsoft tools turn the governance records into something the governance office can watch and an assessor can query. They provide evidence for the CA-7 row above; they don't replace the records themselves.

- **The Identity Governance dashboard.** The dashboard in the Microsoft Entra admin center gives an at-a-glance view of the governance features configured in the tenant: counts of employees, guests, business applications, groups and privileged roles, which governance features cover them, and where coverage is missing (for example, packages in use but no recurring access reviews). It calls Microsoft Graph with the signed-in user's delegated permissions, and Microsoft recommends at least Global Reader to see it in full.[^c10-idg-dashboard] Licensing lists it under P1, P2 and Governance.[^c10-idg-licensing] The workbook recommends it as a quarterly coverage check, not as evidence of its own: a screenshot shows one moment, and the records in the table above show the period.
- **Custom alerts.** Every action the governance services take is written to the Entra audit log, so once the log streams to a Log Analytics workspace, Azure Monitor alert rules can fire on governance events. Microsoft's examples include an access review being deleted, a user added directly to a group without an access package, a new connected organization, a failed custom extension, an assignment policy created or updated without approval, a failed Lifecycle Workflows run, and a role granted outside PIM, each with its Kusto query.[^c10-idg-alerts] The direct-add example is the group-membership form of the first of the three governance alerts in [Chapter 09](09-access-governance.md#governance-alerts). The alert rules are held in the repository like any other object, and their firing history goes into the period's evidence.
- **Custom entitlement reports.** The built-in reports show current state. For history, Microsoft's tutorial exports Entra and Governance data (users, app role assignments, access review definitions, instances and decisions, access packages and assignments) with Microsoft Graph PowerShell into Azure Data Explorer and queries it with KQL. Its example queries answer assessor questions directly: which users were denied and when access was removed, which decisions were never made, which reviews had no reviewers, whether approvals carried a justification, and whether any denied access failed to be removed.[^c10-idg-adx] The extraction needs only `AccessReview.Read.All` and `EntitlementManagement.Read.All`.[^c10-idg-adx]
- **Azure Automation.** The tutorial's one-time export becomes a schedule by hosting the PowerShell in an Azure Automation runbook.[^c10-idg-adx] A runbook authenticates to Microsoft Graph with a certificate and application permissions, so it runs without a user. A runbook that only reads entitlement management needs `EntitlementManagement.Read.All`, and one that works in a single catalog can instead hold the catalog reader role there. Microsoft's guide also notes that a webhook-started runbook isn't authenticated by Azure Automation, so it must validate its own inputs, and that a self-signed certificate has to be renewed before it expires.[^c10-idg-automation] As a design position, the program's export runbook holds read-only permissions, starts on a schedule rather than a webhook, and is reviewed with the pipeline identity as a Tier 0 asset, because it reads every review decision in the tenant.

Microsoft Entra ID Governance for Government is available in GCC.[^c10-idg-licensing] The dashboard, custom alert, custom report and Azure Automation pages don't state GCC availability for these scenarios, so it is not yet specified; confirm each Azure service in the program's cloud before relying on it.

### Honest limits

- Code governs the definition, not the use. A correct policy file says nothing about whether reviewers read what they approved; the review history and the bulk-decision check in [Chapter 09](09-access-governance.md#upon-completion-auto-apply-and-the-no-response-default) carry that part.
- The emergency access exclusion is a deliberate hole in every policy. Its use is a critical detection ([Book 02, Chapter 10](../b02-identity/10-migrating-and-governing.md#detection-rules)), and its accounts are documented in the system security plan ([Chapter 02](02-why-standing-privilege-fails.md)).
- Tool coverage moves. Each tool's resource list changes with its releases; re-check the coverage table at every upgrade and whenever Microsoft adds an object class.
- Native retention is short. Everything in the evidence package that comes from Entra ID has to be exported before Microsoft's retention window closes, or it is gone.

## Key takeaways

1. A policy that exists only as portal clicks can't be compared, reviewed or replayed.
2. Keep each access object as a file in the repository, and make the repository the only normal path to production.
3. A Global Administrator can still change the tenant directly, so detect drift and close every finding.
4. An assessor needs proof that a setting existed and proof that it worked, for the whole assessment period.

## Where to go next

- **[Book 02 — Identity & Directory](../b02-identity/index.md)** builds the tenant this book governs: the Conditional Access framework and PIM baseline ([Chapter 09](../b02-identity/09-building-the-entra-target.md)), and monitoring, log retention, and Git-based drift detection ([Chapter 10](../b02-identity/10-migrating-and-governing.md)).
- **[Book 03 — HR-Driven Identity](../b03-hr-identity/index.md)** owns the attributes and the joiner, mover, and leaver lifecycle that access packages, automatic assignment, and Lifecycle Workflows depend on.

::: {.callout-tip}
## Continue the book
[← Previous: Chapter 09 — Access Governance: Packages, Reviews and Lifecycle](09-access-governance.md) · [Book index](index.md) · [Next: Appendix A — Conditional Access Policy Templates →](appendix-a-conditional-access-templates.md)
:::

[^c10-ca-guests]: Microsoft Learn, "conditionalAccessGuestsOrExternalUsers resource type" (Microsoft Graph v1.0), <https://learn.microsoft.com/graph/api/resources/conditionalaccessguestsorexternalusers?view=graph-rest-1.0> (accessed Oct 21, 2026).
[^c10-ca-alltenants]: Microsoft Learn, "conditionalAccessAllExternalTenants resource type" (Microsoft Graph v1.0), <https://learn.microsoft.com/graph/api/resources/conditionalaccessallexternaltenants?view=graph-rest-1.0> (accessed Oct 21, 2026).
[^c10-ca-create]: Microsoft Learn, "Create conditionalAccessPolicy," <https://learn.microsoft.com/graph/api/conditionalaccessroot-post-policies?view=graph-rest-1.0> (accessed Oct 20, 2026).
[^c10-pim-rules]: Microsoft Learn, "Update rules in PIM by using Microsoft Graph," <https://learn.microsoft.com/graph/how-to-pim-update-rules> (accessed Oct 20, 2026).
[^c10-ap-policy]: Microsoft Learn, "Change request settings for an access package in entitlement management," <https://learn.microsoft.com/entra/id-governance/entitlement-management-access-package-request-policy> (accessed Oct 20, 2026).
[^c10-create-review]: Microsoft Learn, "Create an access review of groups and applications in Microsoft Entra ID," <https://learn.microsoft.com/entra/id-governance/create-access-review> (accessed Oct 20, 2026).
[^c10-tf-release]: HashiCorp, terraform-provider-azuread releases (v3.10.0), <https://github.com/hashicorp/terraform-provider-azuread/releases> (accessed Oct 20, 2026).
[^c10-tf-resources]: HashiCorp, terraform-provider-azuread resource documentation index, <https://github.com/hashicorp/terraform-provider-azuread/tree/main/docs/resources> (accessed Oct 20, 2026).
[^c10-tf-ca]: HashiCorp, "azuread_conditional_access_policy" resource documentation, <https://github.com/hashicorp/terraform-provider-azuread/blob/main/docs/resources/conditional_access_policy.md> (accessed Oct 20, 2026).
[^c10-tf-guests]: HashiCorp, "azuread_conditional_access_policy" resource documentation, `guests_or_external_users` and `external_tenants` blocks, <https://github.com/hashicorp/terraform-provider-azuread/blob/main/docs/resources/conditional_access_policy.md> (accessed Oct 21, 2026).
[^c10-tf-plan]: HashiCorp, "terraform plan command reference," <https://developer.hashicorp.com/terraform/cli/commands/plan> (accessed Oct 20, 2026).
[^c10-m365dsc-repo]: Microsoft365DSC, repository README, <https://github.com/Microsoft365DSC/Microsoft365DSC> (accessed Oct 20, 2026).
[^c10-m365dsc-release]: Microsoft365DSC, release 2.26.1015.1, <https://github.com/Microsoft365DSC/Microsoft365DSC/releases> (accessed Oct 20, 2026).
[^c10-m365dsc-resources]: Microsoft365DSC, DSC resource modules, <https://github.com/Microsoft365DSC/Microsoft365DSC/tree/Dev/Modules/Microsoft365DSC/DscResources> (accessed Oct 21, 2026; the default branch was renamed from `dev` to `Dev`).
[^c10-m365dsc-pwsh]: Microsoft365DSC, `Show-PwshWarning.ps1` (PowerShell version requirement), <https://github.com/Microsoft365DSC/Microsoft365DSC/blob/Dev/Modules/Microsoft365DSC/Show-PwshWarning.ps1> (accessed Oct 21, 2026).
[^c10-tcm-concepts]: Microsoft Learn, "Configuration management" (Microsoft Entra Tenant Governance), <https://learn.microsoft.com/entra/id-governance/tenant-governance/configuration-management> (accessed Oct 20, 2026).
[^c10-tcm-deploy]: Microsoft Learn, "Deploy Microsoft Entra Tenant Governance end to end," <https://learn.microsoft.com/entra/id-governance/tenant-governance/deployment-guide> (accessed Oct 20, 2026).
[^c10-tcm-entra]: Microsoft Learn, "Supported Microsoft Entra resources for Tenant Configuration Management," <https://learn.microsoft.com/graph/utcm-entra-resources> (accessed Oct 20, 2026).
[^c10-tcm-api]: Microsoft Learn, "Use the Tenant Configuration Management APIs in Microsoft Graph," <https://learn.microsoft.com/graph/api/resources/unified-tenant-configuration-management-api-overview?view=graph-rest-1.0> (accessed Oct 20, 2026).
[^c10-tcm-licensing]: Microsoft Learn, "Licensing for Microsoft Entra Tenant Governance," <https://learn.microsoft.com/entra/id-governance/tenant-governance/licensing> (accessed Oct 20, 2026).
[^c10-tcm-faq]: Microsoft Learn, "Frequently asked questions for Microsoft Entra Tenant Governance," <https://learn.microsoft.com/entra/id-governance/tenant-governance/faq> (accessed Oct 20, 2026).
[^c10-recoverability]: Microsoft Learn, "Recoverability best practices," <https://learn.microsoft.com/entra/architecture/recoverability-overview> (accessed Oct 20, 2026).
[^c10-exporter]: Microsoft, Microsoft Entra Exporter repository and releases, <https://github.com/microsoft/EntraExporter> (accessed Oct 20, 2026).
[^c10-authstrength]: Microsoft Learn, "List authenticationStrengthPolicies," <https://learn.microsoft.com/graph/api/authenticationstrengthroot-list-policies?view=graph-rest-1.0> (accessed Oct 20, 2026).
[^c10-ar-cmdlet]: Microsoft Learn, "New-MgIdentityGovernanceAccessReviewDefinition," <https://learn.microsoft.com/powershell/module/microsoft.graph.identity.governance/new-mgidentitygovernanceaccessreviewdefinition?view=graph-powershell-1.0> (accessed Oct 20, 2026).
[^c10-ar-tutorial]: Microsoft Learn, "Review access to security groups using access reviews APIs," <https://learn.microsoft.com/graph/tutorial-accessreviews-securitygroup> (accessed Oct 20, 2026).
[^c10-ar-reviewers]: Microsoft Learn, "Configure access reviewers using access reviews APIs," <https://learn.microsoft.com/graph/accessreviews-reviewers-concept> (accessed Oct 20, 2026).
[^c10-ksi-cmt]: FedRAMP, "Change Management" (FedRAMP 20x Key Security Indicators, Consolidated Rules for 2026), <https://fedramp.gov/2026/providers/20x/key-security-indicators/change-management/> (accessed Oct 20, 2026).
[^c10-ksi-iam]: FedRAMP, "Identity and Access Management" (FedRAMP 20x Key Security Indicators, Consolidated Rules for 2026), <https://fedramp.gov/2026/providers/20x/key-security-indicators/identity-and-access-management/> (accessed Oct 20, 2026).
[^c10-sp80053]: National Institute of Standards and Technology, SP 800-53 Rev. 5, *Security and Privacy Controls for Information Systems and Organizations*, September 2020 (with release 5.2.0, August 27, 2025), <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> (accessed Oct 20, 2026).
[^c10-fedramp-ac]: FedRAMP, "Access Control" (NIST SP 800-53 Rev. 5 controls, catalog release 5.2.0), <https://fedramp.gov/2026/reference/controls/access-control/> (accessed Oct 21, 2026).
[^c10-fedramp-ia]: FedRAMP, "Identification and Authentication" (NIST SP 800-53 Rev. 5 controls, catalog release 5.2.0), <https://fedramp.gov/2026/reference/controls/identification-and-authentication/> (accessed Oct 20, 2026).
[^c10-fedramp-ca]: FedRAMP, "Assessment, Authorization, and Monitoring" (NIST SP 800-53 Rev. 5 controls, catalog release 5.2.0), <https://fedramp.gov/2026/reference/controls/assessment-authorization-and-monitoring/> (accessed Oct 20, 2026).
[^c10-tg-overview]: Microsoft Learn, "What is Microsoft Entra Tenant Governance?," <https://learn.microsoft.com/entra/id-governance/tenant-governance/overview>; and "Microsoft Entra tenant governance documentation," <https://learn.microsoft.com/entra/id-governance/tenant-governance> (accessed Nov 9, 2026).
[^c10-tg-monitor]: Microsoft Learn, "Create a configuration monitor," <https://learn.microsoft.com/entra/id-governance/tenant-governance/how-to-create-monitor> (accessed Nov 9, 2026).
[^c10-tg-update]: Microsoft Learn, "Update or delete a monitor," <https://learn.microsoft.com/entra/id-governance/tenant-governance/how-to-update-delete-monitor> (accessed Nov 9, 2026).
[^c10-tg-results]: Microsoft Learn, "View monitor results and manage monitors," section "Correct configuration drift," <https://learn.microsoft.com/entra/id-governance/tenant-governance/how-to-see-monitor-results> (accessed Nov 9, 2026).
[^c10-tg-snapshots]: Microsoft Learn, "Create configuration snapshots," <https://learn.microsoft.com/entra/id-governance/tenant-governance/how-to-create-snapshots> (accessed Nov 9, 2026).
[^c10-recoverability-tenant]: Microsoft Learn, "Plan for tenant recoverability," <https://learn.microsoft.com/entra/architecture/recoverability-tenant> (accessed Nov 9, 2026).
[^c10-idg-best-practices]: Microsoft Learn, "Best practices for securely deploying Microsoft Entra ID Governance," section "Least privilege," <https://learn.microsoft.com/entra/id-governance/best-practices-secure-id-governance> (accessed Nov 9, 2026).
[^c10-misconfig]: Microsoft Learn, "Recover from misconfigurations in Microsoft Entra ID," section "Monitor for configuration changes," <https://learn.microsoft.com/entra/architecture/recover-from-misconfigurations> (accessed Nov 9, 2026).
[^c10-idg-dashboard]: Microsoft Learn, "Identity Governance dashboard," <https://learn.microsoft.com/entra/id-governance/governance-dashboard> (accessed Nov 9, 2026).
[^c10-idg-licensing]: Microsoft Learn, "Microsoft Entra ID Governance licensing fundamentals," <https://learn.microsoft.com/entra/id-governance/licensing-fundamentals> (accessed Nov 9, 2026).
[^c10-idg-alerts]: Microsoft Learn, "Microsoft Entra ID Governance custom alerts," <https://learn.microsoft.com/entra/id-governance/governance-custom-alerts> (accessed Nov 9, 2026).
[^c10-idg-adx]: Microsoft Learn, "Tutorial: Create customized reports in Azure Data Explorer by using data from Microsoft Entra," <https://learn.microsoft.com/entra/id-governance/custom-entitlement-report-with-adx-and-entra-id> (accessed Nov 9, 2026).
[^c10-idg-automation]: Microsoft Learn, "Automate Microsoft Entra ID Governance tasks via Azure Automation and Microsoft Graph," <https://learn.microsoft.com/entra/id-governance/identity-governance-automation> (accessed Nov 9, 2026).
[^c10-p4-cm]: National Institute of Standards and Technology, SP 800-53 Rev. 5, controls CM-3 (Configuration Change Control) and CM-5 (Access Restrictions for Change), checked against the release 5.2.0 OSCAL catalog, <https://github.com/usnistgov/oscal-content/blob/main/nist.gov/SP800-53/rev5/json/NIST_SP-800-53_rev5_catalog.json> (accessed Nov 11, 2026); both are in the SP 800-53B Moderate baseline, which FedRAMP Moderate builds on ([Chapter 08](08-pim-self-request-with-approval.md#control-mapping-fedramp-moderate)).
[^c10-p4-gov]: Microsoft Learn, "What is Microsoft Entra Tenant Governance?" and "Licensing for Microsoft Entra Tenant Governance" (no government-cloud statement), <https://learn.microsoft.com/entra/id-governance/tenant-governance/overview>; "Microsoft Entra feature availability" (Tenant Governance not listed), <https://learn.microsoft.com/entra/identity/authentication/feature-availability> (both accessed Nov 11, 2026).
