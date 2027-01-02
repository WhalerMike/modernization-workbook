---
title: "Chapter 08 — PIM Self-Request with Approval"
description: "The operating model for approval-gated, just-in-time activation of Microsoft Entra administrative roles: eligibility, activation requirements, durations, approvers, notifications, alerts, access reviews, audit retention, assessment evidence and the FedRAMP Moderate control mapping."
doc-type: workbook-chapter
audience: [Executive, Technical, Customer]
family: b04-access
book: B04
part: How
series-order: 8
status: baseline
lifecycle: active
tiers_adopted: []
lifecycle_review: 2027-04-01
---

# Chapter 08 — PIM Self-Request with Approval

*An eligible role is only as safe as the moment it turns active, so that moment needs fresh proof, a reason, a second person and a record that outlives the audit window.*

::: {.callout-note}
## In this chapter
How to build and run one Privileged Identity Management (PIM) configuration: administrative roles held as eligible only, activated by the holder's own request, and released only after an approver from outside the holder's tier approves. The prerequisites, the activation and assignment controls, the build in order (emergency accounts first), the Microsoft Graph equivalents, notifications, alerts, access reviews and log export, the day-to-day requester and approver paths, and the evidence, tests and control mapping an assessor will ask for.
:::

![The chapter on one page.](../../images/diagrams/b04-access/art/ch08-opening.png){#fig-ch08-opening fig-alt="Chapter overview. PIM Self-Request with Approval: You may ask to be an admin. Someone else says yes. Part 1, You ask: From a clean PC. Say why; Prove it is you (PIV or passkey). Part 2, Someone approves: Not from your team. Yes, or no; Always more than one approver (If one is out). Part 3, You get it: For a short time. Then it turns off; It is all written down. Build it in this order: Emergency accounts first; Then the approvers; Then the settings; Then test it. How to lock yourself out: No one is an active admin; And no one is set to approve; And no emergency account. Build the way back in before you lock the door."}

[Chapter 04](04-privileged-roles-and-tiers.md) placed every administrative role in a privilege tier and put each role on a role-assignable group. This chapter builds the gate a member passes to use that role. [Appendix B](appendix-b-pim-role-settings.md) gives each role's settings; [Book 02, Chapter 09](../b02-identity/09-building-the-entra-target.md#privileged-access) covers PIM basics and the AD-to-Entra role mapping.

"Self-request" has two layers, and an agency can run either or both. **Self-request for eligibility** is a person asking to become eligible for a role, decided in entitlement management through an access package for the role-assignable group ([Chapter 09](09-access-governance.md)); it answers *may this person ever hold this role?* **Self-request for activation** is an already-eligible person asking to turn the role on for a bounded window, decided in PIM; it answers *may this person use this role right now?* This chapter builds the second layer. It's the one that produces a per-use, time-bounded, individually justified record of privileged use, which is what AC-6(9) and AC-17(4) are tested against. Eligibility without an activation gate is standing privilege through a nicer front door; if an agency runs only one layer, it should run this one.

![One approval-gated activation: the administrator requests the role, satisfies a fresh authentication context, waits for an approver outside their tier, and holds the role only until the requested end time; a denial or 24 hours without a decision leaves the role eligible.](../../images/diagrams/b04-access/art/ch08-activation-sequence.png){#fig-ch08-activation-sequence fig-alt="A sequence diagram with four participants: an eligible administrator on a standard account and a PAW, Privileged Identity Management with the role's settings, Conditional Access with the authentication context policy, and an approver group outside the requester's tier. Step 1, the administrator asks PIM to activate the role, with a duration within the maximum, a justification and a ticket number. Step 2, PIM tells Conditional Access an authentication context is required. Step 3, Conditional Access requires a fresh phishing-resistant sign-in with sign-in frequency every time. Step 4, the administrator resubmits the request with the new claim. PIM marks the request pending approval. Step 5, PIM sends the approval request by email and in Approve requests. A green frame, approved within 24 hours: step 6, the approver approves with their own justification; step 7, the role is active until the requested end time; at expiry it returns to eligible with no action needed. An orange frame, denied or no decision in 24 hours: step 6, the approver denies with justification or the request expires; step 7, the role stays eligible and a new request is needed. A purple note across the bottom says every step lands in the Microsoft Entra audit log, which keeps 30 days, and diagnostic settings export it to the log workspace for the retention AU-11 requires."}

## Prerequisites

| Requirement | Detail |
|---|---|
| License | Microsoft Entra ID P2 or Microsoft Entra ID Governance. Licenses are needed for eligible and time-bound assignees, for approvers, and for reviewers and the users they review.[^c08-licensing] |
| Role to configure PIM | Privileged Role Administrator is the least-privileged role for assigning Microsoft Entra roles in PIM and configuring their role settings.[^c08-settings][^c08-by-task] |
| Role to read PIM alerts and audit | Alerts: Global Administrator, Privileged Role Administrator, Global Reader, Security Administrator or Security Reader.[^c08-alerts] Viewing PIM audit activity: at least Security Reader.[^c08-by-task] |
| Microsoft Graph permissions | `RoleManagementPolicy.ReadWrite.Directory` to update role settings (rules).[^c08-update-rules] `RoleEligibilitySchedule.ReadWrite.Directory` is the least-privileged permission to create eligibility requests; `RoleManagement.ReadWrite.Directory` also works but grants more. Delegated writes also need the signed-in user to hold Privileged Role Administrator.[^c08-elig-request] |
| Phishing-resistant MFA | Registered for every eligible administrator. PIM's activation requirement isn't a substitute for the tenant-wide authentication policies in [Chapter 07](07-the-conditional-access-policy-library.md). |
| Log destination | A Log Analytics workspace, and a storage account where required, inside the authorization boundary, for retention beyond 30 days ([Step 9](#step-9-export-audit-records-for-retention)). |
| GCC | Microsoft Entra ID Governance, which carries PIM, is available in GCC.[^c08-feature-availability] Confirm any specific capability on that page for GCC before designing against it. |

::: {.callout-important}
## License continuity is a control dependency
When a P2, Governance or trial license expires, permanent role assignments are unaffected, but PIM stops serving activation and privileged-access management in the admin center, Graph and PowerShell; **eligible Microsoft Entra role assignments are removed**; ongoing access reviews of Entra roles end; PIM configuration settings are removed; and PIM stops sending email about assignment changes.[^c08-licensing] Microsoft's licensing FAQ adds a consequence that runs the other way: **active time-bound assignments become active permanent and no longer expire**, and the FAQ applies these effects to PIM for Microsoft Entra roles, PIM for Azure resources and PIM for Groups alike.[^c08-licensing-faq] A lapse therefore removes the just-in-time path and turns every expiring grant into standing access. The approval gate is only as durable as the subscription behind it. Treat a license expiry as a configuration-management event with control impact, and keep the role inventory exported ([Chapter 10](10-access-as-code-and-evidence.md)) so the eligible assignments can be restored.
:::

![What a lapsed license does to PIM: eligible assignments go, and time-bound active ones become permanent.](../../images/diagrams/b04-access/art/ch08-license-lapse.png){#fig-ch08-license-lapse fig-alt="When a P2, Governance or trial license expires: eligible assignments are removed, so no just-in-time path is left; time-bound active assignments become permanent and no longer expire; and PIM settings are removed, access reviews of roles end and PIM email stops."}

## The target design

### Eligible, not active

PIM gives every role assignment one of two states. An **active** assignment is effective now; anyone who captures the holder's session captures the privilege. An **eligible** assignment isn't effective until the holder activates it, meeting whatever the role's settings require, for a time-limited window; at expiry it reverts to eligible.[^c08-pim-overview] The program holds every human administrative assignment as eligible. Active assignments are reserved for the emergency access accounts of [Step 0](#step-0-establish-emergency-access-accounts-first) and for service principals that can't perform an activation.

### The activation controls

Microsoft calls a role's PIM settings *role settings*; Microsoft Graph calls them *rules* of a role management policy; both are sometimes called *PIM policies*. They're defined **per role**: each role's settings are independent of every other role's, and every assignment of a role follows that role's settings.[^c08-settings]

| Control | What it does | What matters for a federal build |
|---|---|---|
| Activation maximum duration | Caps how long an activation lasts | One to 24 hours.[^c08-settings] This is the exposure window; set it to the shortest window the work needs |
| On activation, require multifactor authentication | Requires MFA before activation | Users might not be prompted if they authenticated with strong credentials or provided MFA earlier in the session.[^c08-settings] It doesn't prove anything *at* activation time |
| On activation, require Microsoft Entra Conditional Access authentication context | Sends the activation through a Conditional Access policy that targets the context | The way to force a fresh, method-specific, device-conditioned proof ([Step 2](#step-2-build-the-authentication-context-and-its-policy)) |
| Require justification on activation | Free-text business reason | Recorded in the request and the audit log; it's what makes an activation reviewable |
| Require ticket information on activation | A support ticket number and system | Information only; Entra doesn't check it against any ticketing system.[^c08-settings] Enforced correlation belongs in the SIEM or ITSM |
| Require approval to activate | Holds the activation until an approver approves | Approvers are users or groups; at least one is required and Microsoft recommends at least two[^c08-settings] |

Microsoft's recommendation, when the goal is authentication *during* activation, is the authentication context combined with an authentication strength.[^c08-settings] The program selects the authentication context for every role ([Appendix B](appendix-b-pim-role-settings.md)), which keeps Book 02's rule that every activation requires the phishing-resistant context ([Book 02, Chapter 09](../b02-identity/09-building-the-entra-target.md#pim-configuration-standards)).

### The assignment controls

Six further settings govern how assignments are made rather than how they're activated: allow permanent eligible assignment, expire eligible assignment after, allow permanent active assignment, expire active assignment after, require multifactor authentication on active assignment, and require justification on active assignment.[^c08-settings] They stop a well-built activation gate from being bypassed by simply granting someone a permanent active assignment.

| Setting | Program posture |
|---|---|
| Permanent eligible assignment | Not allowed. Eligibility expires after the tier's window (90, 180 or 365 days; [Appendix B](appendix-b-pim-role-settings.md)), forcing re-authorization in addition to reviews. Book 02's ceiling of 12 months holds |
| Permanent active assignment | Not allowed, except Global Administrator for the emergency access accounts. Active assignments for service principals are documented in the system security plan with a rationale |
| MFA and justification on active assignment | Both required. PIM can't apply an activation requirement to someone who is already active, so the enforcement point for active assignments is the moment they're made |

### Settings by tier

The tiers in [Chapter 04](04-privileged-roles-and-tiers.md#the-programs-privilege-tiers) decide the values. In summary:

| Tier | Max activation | On activation | Justification | Ticket | Approval | Eligibility expiry |
|---|---|---|---|---|---|---|
| T0, control plane | 4 hours | Authentication context `c1` | Required | Required | Required: `PIM-Approvers-T0` | 90 days |
| T1, management plane | 8 hours | Authentication context `c1` | Required | Required | Required: `PIM-Approvers-T1` | 180 days |
| T2, scoped operations | 8 hours | Authentication context `c1` | Required | Required | Optional, with a documented risk acceptance per role | 180 days |
| Read-only | 8 hours | Authentication context `c1` | Required | Optional | Not required | 365 days |

[Appendix B](appendix-b-pim-role-settings.md) lists each role's values, approvers and notification recipients, and records where they tighten the table in [Book 02, Chapter 09](../b02-identity/09-building-the-entra-target.md#pim-configuration-standards).

## Build

Work the steps in order. Step 0 isn't optional and can't be moved: configuring approval before emergency access accounts exist is the one sequence that can lock an agency out of its own tenant.

![The ten build steps in order, from the emergency access accounts to the audit export.](../../images/diagrams/b04-access/art/ch08-build-order.png){#fig-ch08-build-order fig-alt="Ten steps in order. Step 0, emergency access accounts. Step 1, approver groups. Step 2, the authentication context and its Conditional Access policy. Step 3, role settings in the admin center. Step 4, role settings with Microsoft Graph. Step 5, convert standing assignments to eligible. Step 6, protected actions. Step 7, notifications and alerts. Step 8, access reviews of eligibility. Step 9, export audit records."}

### Step 0 — Establish emergency access accounts first {#step-0-establish-emergency-access-accounts-first}

::: {.callout-warning}
## The documented lockout
Microsoft documents a tenant lockout this build can cause. It occurs when **all** of these are true: every Privileged Role Administrator and Global Administrator assignment is eligible and none is active; approval is required for activation; and no approvers are configured, so the default approvers (active Privileged Role and Global Administrators) don't exist.[^c08-settings] Avoid it with **both** halves of the fix: emergency access accounts with permanent active Global Administrator, and explicitly named approvers on every role that requires approval.
:::

Create and test the emergency access accounts to the standard in [Chapter 04](04-privileged-roles-and-tiers.md#emergency-access-accounts) before touching any role setting: two cloud-only accounts on `*.onmicrosoft.com`, permanent active Global Administrator, phishing-resistant authentication, excluded from Conditional Access policies that block or restrict sign-in, alerted on every use, and validated at least every 90 days.[^c08-emergency] Validate them again after any change to Conditional Access, authentication methods policy or the PIM settings built below.

![The three conditions that lock a tenant out, and the two halves of the fix.](../../images/diagrams/b04-access/art/ch08-lockout.png){#fig-ch08-lockout fig-alt="Three conditions that together lock a tenant: no active administrator, because every Global Administrator and Privileged Role Administrator is only eligible; approval is required for activation; and no approver is named, so the default approvers, who are active administrators, do not exist. The result is a lockout in which no one can activate the role that would fix it. Do both halves of the fix: emergency access accounts with permanent active Global Administrator, tested first, and named approvers on every role that requires approval."}

### Step 1 — Build the approver groups {#step-1-build-the-approver-groups}

Approvers can be users or groups.[^c08-settings] Use groups: people leave, and a policy that names a departed employee has a broken approval path. Create one approver group per tier that requires approval, `PIM-Approvers-T0` and `PIM-Approvers-T1` (and `PIM-Approvers-T2` where a Tier 2 role requires approval), and populate them by the separation rules in [Approver design and separation of duties](#approver-design-and-separation-of-duties).

Three properties of the approval engine shape the design:

- **Approvers don't need to hold any role.** The authority to approve is independent of the approver's own privilege.[^c08-settings] That's what makes a non-administrative oversight function, such as the security office, possible as the Tier 0 approver.
- **Approvers can't approve their own activation requests, and service principals can't approve at all.**[^c08-approval] Self-approval is blocked by the platform, not by procedure, which is worth stating in the system security plan.
- **Approvers need a license.** Users who approve or reject activation requests need P2 or Governance.[^c08-licensing]

### Step 2 — Build the authentication context and its policy {#step-2-build-the-authentication-context-and-its-policy}

For privileged roles "require MFA on activation" isn't enough, because an earlier sign-in can satisfy it.[^c08-settings] The program's objective is a fresh, phishing-resistant proof from a managed device at the moment of elevation, so it uses an authentication context. The order matters: Microsoft requires the Conditional Access policy to exist and be enabled before the context is selected in PIM.[^c08-settings]

![The authentication context connects the PIM role setting to a Conditional Access policy that must be on.](../../images/diagrams/b04-access/art/ch08-authentication-context.png){#fig-ch08-authentication-context fig-alt="The PIM role setting requires authentication context c1, which sends activation to Conditional Access. The policy PIM-Activation-c1 targets c1 and all users and excludes the emergency group. At that moment it demands a fresh proof: a phishing-resistant method from a compliant device, at every activation. The trap: if the policy is off or in report-only mode, the context asks for nothing and PIM's MFA fallback doesn't step in, so turn the policy on before selecting c1."}

1. Create authentication context **`c1`**, display name `FMP-PIM-Activation`. Authentication contexts are labels `c1` to `c99` ([Chapter 03](03-the-conditional-access-model.md)).
2. Create the Conditional Access policy for it, `PIM-Activation-c1`, named for its context rather than numbered, because authentication-context policies sit outside the [Chapter 07](07-the-conditional-access-policy-library.md#conventions-used-in-every-policy) library's numbering. Target the authentication context and **all users** (or the eligible population), and exclude the emergency access group. Grant: authentication strength `FMP-Privileged-SeparateDevice` ([Appendix A](appendix-a-conditional-access-templates.md)) **and** compliant device. Session: **sign-in frequency, Every time**, which forces reauthentication on every activation.[^c08-settings] Turn it **On**; report-only doesn't count.
3. Only then select `c1` in each role's settings (Steps 3 and 4).

Constraints to design around:[^c08-settings]

- **Don't scope the policy to both the authentication context and a directory role.** At activation time the user doesn't hold the role yet, so a role-scoped policy wouldn't apply.
- **The fallback isn't a safety net.** If no Conditional Access policy targets the context selected in PIM, activation falls back to requiring MFA. The fallback doesn't trigger if the policy is off, in report-only mode, or excludes the eligible user. It exists to catch a build-order mistake.
- **A 10-minute window follows reauthentication.** Another eligible activation inside it doesn't prompt again; the window spans Microsoft Entra roles, Azure resource roles and PIM for Groups.
- **The context governs activation, not use.** A user could activate from a compliant device and use the role from another. The program closes that with the persona policies in [Chapter 07](07-the-conditional-access-policy-library.md#wave-2-administrators) (CA003, CA004 and CA025, the PAW block), which apply to every privileged sign-in; Microsoft's alternative is a second policy targeting directory roles.

::: {.callout-warning}
## The authentication context creates a privilege dependency
Once PIM points at `c1`, whoever can edit Conditional Access, the Conditional Access Administrator and Security Administrator roles, can weaken the requirement, remove it, or block eligible users from activating. Microsoft says to treat those roles as highly privileged.[^c08-settings] The program puts them in Tier 0 ([Chapter 04](04-privileged-roles-and-tiers.md#the-programs-privilege-tiers)) behind this same gate, and closes the loop with protected actions ([Step 6](#step-6-close-the-loop-with-protected-actions)).
:::

### Step 3 — Configure role settings in the admin center {#step-3-configure-role-settings-in-the-admin-center}

For each role in [Appendix B](appendix-b-pim-role-settings.md):

1. Sign in to the Microsoft Entra admin center as at least a Privileged Role Administrator.
2. Browse to **ID Governance** > **Privileged Identity Management** > **Microsoft Entra roles** > **Roles**, select the role, then **Role settings** > **Edit**.[^c08-settings]
3. On **Activation**: set the maximum duration; under **On activation, require**, select the Conditional Access authentication context `c1`; turn on justification and ticket information; turn on **Require approval to activate** and select the tier's approver group.
4. On **Assignment**: turn off permanent eligible and permanent active assignment, set the expiry, and require MFA and justification on active assignment.
5. On **Notifications**: set recipients ([Step 7](#step-7-notifications-and-pim-alerts)).
6. Select **Update**.

::: {.callout-caution}
## Never leave the approver list empty
If approval is required and no approvers are selected, active Privileged Role Administrators and Global Administrators become the default approvers.[^c08-settings] That is exactly the population this design keeps eligible, which is how the Step 0 lockout arises. Name the approver group explicitly every time.
:::

### Step 4 — Configure role settings with Microsoft Graph {#step-4-configure-role-settings-with-microsoft-graph}

The admin center works for one role and not for thirty. In Graph, each directory role at tenant scope is assigned one role management policy, and its settings are that policy's rules. Each policy has 17 rules.[^c08-rules] [Chapter 10](10-access-as-code-and-evidence.md) keeps them as code.

::: {.callout-warning}
## Illustrative code
The requests and script in this chapter are reference implementations written against current Microsoft Graph and Microsoft Graph PowerShell. They haven't been run against a production tenant. Review them, dry-run them with `-WhatIf` in a test tenant, and adapt the values marked `CONFIGURE` before running them anywhere that matters.
:::

#### Find the policy for a role

Resolve the `policyId` from the role's immutable template ID ([Appendix B](appendix-b-pim-role-settings.md#role-template-ids) lists them):[^c08-update-rules]

```http
GET https://graph.microsoft.com/v1.0/policies/roleManagementPolicyAssignments?$filter=scopeId eq '/' and scopeType eq 'DirectoryRole' and roleDefinitionId eq '9b895d92-2cd3-44c7-9d02-a6ac2d5ea5c3'
```

The response carries the assignment `id` and the `policyId`; use the `policyId` from here on.

#### The rules this build touches

| Rule ID | Tab | What it sets |
|---|---|---|
| `Expiration_EndUser_Assignment` | Activation | Activation maximum duration |
| `Enablement_EndUser_Assignment` | Activation | Justification, MFA and ticket on activation |
| `AuthenticationContext_EndUser_Assignment` | Activation | The authentication context required on activation |
| `Approval_EndUser_Assignment` | Activation | The approval requirement and approvers |
| `Expiration_Admin_Eligibility` | Assignment | Expiry of eligible assignments |
| `Expiration_Admin_Assignment` | Assignment | Expiry of active assignments |
| `Enablement_Admin_Assignment` | Assignment | MFA and justification when an administrator makes an active assignment |
| `Notification_{Admin,Requestor,Approver}_{Admin_Eligibility,Admin_Assignment,EndUser_Assignment}` | Notifications | The nine notification rules |

Rule IDs and shapes are from Microsoft's rules mapping guide.[^c08-rules] Every `PATCH` must include the `@odata.type` of the derived rule type, and a successful update returns `204 No Content`.[^c08-update-rules]

#### Require approval from a named group

```http
PATCH https://graph.microsoft.com/v1.0/policies/roleManagementPolicies/{policyId}/rules/Approval_EndUser_Assignment
Content-Type: application/json

{
  "@odata.type": "#microsoft.graph.unifiedRoleManagementPolicyApprovalRule",
  "id": "Approval_EndUser_Assignment",
  "target": {
    "@odata.type": "microsoft.graph.unifiedRoleManagementPolicyRuleTarget",
    "caller": "EndUser",
    "operations": [ "All" ],
    "level": "Assignment",
    "inheritableSettings": [],
    "enforcedSettings": []
  },
  "setting": {
    "@odata.type": "microsoft.graph.approvalSettings",
    "isApprovalRequired": true,
    "isApprovalRequiredForExtension": false,
    "isRequestorJustificationRequired": true,
    "approvalMode": "SingleStage",
    "approvalStages": [
      {
        "approvalStageTimeOutInDays": 1,
        "isApproverJustificationRequired": true,
        "escalationTimeInMinutes": 0,
        "primaryApprovers": [
          {
            "@odata.type": "#microsoft.graph.groupMembers",
            "groupId": "<PIM-Approvers-T0 object ID>"
          }
        ],
        "isEscalationEnabled": false,
        "escalationApprovers": []
      }
    ]
  }
}
```

`isApproverJustificationRequired: true` puts the approver's reasoning in the record, not only the requester's; keep it on, so the approval is evidence of a decision rather than of a click. `approvalMode` stays `SingleStage`: multi-step approval isn't supported for Microsoft Entra roles.[^c08-approval]

#### Require the authentication context, justification and ticket

```http
PATCH https://graph.microsoft.com/v1.0/policies/roleManagementPolicies/{policyId}/rules/AuthenticationContext_EndUser_Assignment
Content-Type: application/json

{
  "@odata.type": "#microsoft.graph.unifiedRoleManagementPolicyAuthenticationContextRule",
  "id": "AuthenticationContext_EndUser_Assignment",
  "isEnabled": true,
  "claimValue": "c1",
  "target": {
    "@odata.type": "microsoft.graph.unifiedRoleManagementPolicyRuleTarget",
    "caller": "EndUser",
    "operations": [ "All" ],
    "level": "Assignment",
    "inheritableSettings": [],
    "enforcedSettings": []
  }
}
```

```http
PATCH https://graph.microsoft.com/v1.0/policies/roleManagementPolicies/{policyId}/rules/Enablement_EndUser_Assignment
Content-Type: application/json

{
  "@odata.type": "#microsoft.graph.unifiedRoleManagementPolicyEnablementRule",
  "id": "Enablement_EndUser_Assignment",
  "enabledRules": [ "Justification", "Ticketing" ],
  "target": {
    "@odata.type": "microsoft.graph.unifiedRoleManagementPolicyRuleTarget",
    "caller": "EndUser",
    "operations": [ "All" ],
    "level": "Assignment",
    "inheritableSettings": [],
    "enforcedSettings": []
  }
}
```

The authentication context rule takes `isEnabled` and `claimValue`.[^c08-authctx-rule] The program leaves `MultiFactorAuthentication` out of `enabledRules` because the context's policy already demands a stronger, fresh proof; a role configured without a context would list `"Justification", "MultiFactorAuthentication", "Ticketing"`.

#### Cap the activation window and bound eligibility

```http
PATCH https://graph.microsoft.com/v1.0/policies/roleManagementPolicies/{policyId}/rules/Expiration_EndUser_Assignment
Content-Type: application/json

{
  "@odata.type": "#microsoft.graph.unifiedRoleManagementPolicyExpirationRule",
  "id": "Expiration_EndUser_Assignment",
  "isExpirationRequired": true,
  "maximumDuration": "PT4H",
  "target": {
    "@odata.type": "microsoft.graph.unifiedRoleManagementPolicyRuleTarget",
    "caller": "EndUser",
    "operations": [ "All" ],
    "level": "Assignment",
    "inheritableSettings": [],
    "enforcedSettings": []
  }
}
```

```http
PATCH https://graph.microsoft.com/v1.0/policies/roleManagementPolicies/{policyId}/rules/Expiration_Admin_Eligibility
Content-Type: application/json

{
  "@odata.type": "#microsoft.graph.unifiedRoleManagementPolicyExpirationRule",
  "id": "Expiration_Admin_Eligibility",
  "isExpirationRequired": true,
  "maximumDuration": "P90D",
  "target": {
    "@odata.type": "microsoft.graph.unifiedRoleManagementPolicyRuleTarget",
    "caller": "Admin",
    "operations": [ "All" ],
    "level": "Eligibility",
    "inheritableSettings": [],
    "enforcedSettings": []
  }
}
```

#### Applying a tier's settings across roles

The requests above set one rule on one role. To apply a whole tier's gate at once, [Appendix B](appendix-b-pim-role-settings.md#applying-a-tiers-settings-with-powershell) has a PowerShell script, `Set-FMPPimTierPolicy.ps1`, that resolves each role's policy from its template ID and updates the five rules above: approval by the tier's group, the authentication context, justification and ticket, the activation window, and the eligibility expiry. It honors `-WhatIf`. A Tier 0 run looks like this:

```powershell
.\Set-FMPPimTierPolicy.ps1 -RoleTemplateId $tier0TemplateIds -ApproverGroupId $t0ApproversId `
    -MaxActivationDuration 'PT4H' -MaxEligibilityDuration 'P90D' -WhatIf
```

### Step 5 — Convert standing assignments to eligible {#step-5-convert-standing-assignments-to-eligible}

An approval gate does nothing for an administrator who never has to activate. Inventory the tenant's active directory role assignments, and convert every human one to an eligible assignment of the role-assignable group that should hold it ([Chapter 04](04-privileged-roles-and-tiers.md#how-a-role-reaches-a-person)). Create the eligible assignment first, confirm the person can activate through it, and only then remove the active assignment, so no administrator is stranded mid-conversion. (Some older scripts in the compliance series remove first and create second; don't copy that order.)

![Converting a standing assignment: create the eligible one, prove it, and only then remove the active one, ring by ring.](../../images/diagrams/b04-access/art/ch08-convert-order.png){#fig-ch08-convert-order fig-alt="Three steps in order: create the eligible assignment through the role-assignable group; prove it, by having the person activate the role once; and only then remove the active assignment. Repeat ring by ring: ring 0, read-only roles and the identity team's own Tier 2 assignments; ring 1, other Tier 2 roles; ring 2, Tier 1 roles; ring 3, Tier 0 roles with Global Administrator last."}

Start the inventory in PIM's **Discovery and insights (preview)** page, which replaced the Security Wizard: at **ID Governance** > **Privileged Identity Management** > **Microsoft Entra roles** > **Discovery and insights (preview)**, a Privileged Role Administrator sees each privileged role and how many users hold it, and its **Reduce Global Administrators**, **Eliminate standing access** and **Review service principals** actions show the permanent assignments to work through; for service principals it can only remove an assignment.[^c08-discovery] Microsoft's governance deployment guide puts this discovery step first for the same reason, to turn permanent assignments into just-in-time ones.[^c08-gov-deploy] The workbook recommends using the page as the inventory and doing the conversion yourself, because its **Make eligible** action makes the existing user or group eligible rather than moving the person to the role-assignable group, and the page also recommends keeping the two emergency access accounts permanently assigned, which matches the exclusions below.[^c08-discovery]

```http
POST https://graph.microsoft.com/v1.0/roleManagement/directory/roleEligibilityScheduleRequests
Content-Type: application/json

{
  "action": "adminAssign",
  "justification": "Convert standing assignment to PIM eligible per the FMP privileged access standard",
  "roleDefinitionId": "9b895d92-2cd3-44c7-9d02-a6ac2d5ea5c3",
  "directoryScopeId": "/",
  "principalId": "<PRV-T1-AppAdmin group object ID>",
  "scheduleInfo": {
    "startDateTime": "2026-11-02T00:00:00Z",
    "expiration": { "type": "afterDuration", "duration": "P180D" }
  }
}
```

The least-privileged permission for this request is `RoleEligibilitySchedule.ReadWrite.Directory`, and a delegated caller must hold Privileged Role Administrator.[^c08-elig-request] In PowerShell the same request is `New-MgRoleManagementDirectoryRoleEligibilityScheduleRequest -BodyParameter`, in the `Microsoft.Graph.Identity.Governance` module.[^c08-elig-request]

Plan around three platform behaviors:[^c08-assign]

- An assignment can't be created for less than five minutes, and can't be removed within five minutes of creation. Batch conversions accordingly.
- A time-bound active Global Administrator assignment isn't removed at expiry if it's the last active one, and a time-bound eligible Global Administrator assignment isn't removed if it's the last Global Administrator assignment of any kind. Don't read the survivor as a failed conversion, and don't rely on expiry to remove the final one.
- PIM prevents removing the last active Global Administrator assignment. Microsoft's PIM overview also lists protection for the last active Privileged Role Administrator assignment.[^c08-pim-overview]

The exclusions from conversion are exactly two, and both go in the system security plan with a rationale: the emergency access accounts, and service principals that can't perform an activation.

Steps 3 to 5 are the build's enforcement: once approval is on and the standing assignment is gone, an administrator who can't activate can't administer. PIM has no report-only mode, so the safe path is the order of the rings, with the [validation test plan](#validation-test-plan) as the exit test for each. The conventions are [Book 00, Appendix D](../b00-orientation/appendix-d-control-states-and-evidence.md#change-safety)'s.

**Change safety**

| Ring | Scope | Exit criteria |
|---|---|---|
| 0 | Read-only roles and the identity team's own Tier 2 assignments | Tests 1 to 7 pass; each person activates through the group before the active assignment is removed |
| 1 | Remaining Tier 2 roles | One week of activations with no stranded administrator and approvers responding inside the 24-hour window |
| 2 | Tier 1 roles | As ring 1, and the help desk's escalation path for an expired request exercised once |
| 3 | Tier 0 roles, Privileged Role Administrator and Global Administrator last | Tests 8 to 14 pass, and an emergency access sign-in succeeds after the last conversion |

- **Emergency access:** the two emergency accounts keep permanent active Global Administrator ([Step 0](#step-0-establish-emergency-access-accounts-first)) and are excluded from `PIM-Activation-c1`; their sign-in is tested before ring 3 and after it
- **Change window:** business hours, so the tier's approver group is staffed; approved through the change process, with an identity engineer holding an active Privileged Role Administrator path on hand
- **Backout triggers:** an administrator who can't activate a role they need for an open incident, an approver group that leaves a request to expire twice in a week, or test 9 failing
- **Post-change validation:** the tests named for the ring, and the comparison in [the permanent-assignment register](#role-setting-export-and-exception-register) showing no unexplained active assignment

Backout for a role is to add a time-bound active assignment for the affected person through PIM, with a ticket, while the cause is fixed; never turn off approval tenant-wide. Assignments can't be removed within five minutes of creation, so allow for that in the timing.[^c08-assign]

### Step 6 — Close the loop with protected actions {#step-6-close-the-loop-with-protected-actions}

PIM protects *becoming* a Conditional Access Administrator. Nothing in PIM protects *editing a Conditional Access policy* once someone holds that permission by any route. Protected actions close the gap: they attach a Conditional Access authentication context to specific Microsoft Entra permissions, enforced when the user attempts the action, regardless of which role granted the permission.[^c08-protected-actions] [Book 02, Chapter 09](../b02-identity/09-building-the-entra-target.md#protected-actions) introduces them; this step applies them to the permissions that could dismantle this build.

| Permission | Why it's protected |
|---|---|
| `microsoft.directory/conditionalAccessPolicies/basic/update` | Weakening `PIM-Activation-c1` silently relaxes the elevation gate |
| `microsoft.directory/conditionalAccessPolicies/create` | A new policy can shadow or contradict the elevation policy |
| `microsoft.directory/conditionalAccessPolicies/delete` | Deleting the policy removes the requirement outright |
| `microsoft.directory/resourceNamespaces/resourceActions/authenticationContext/update` | Changing the protected-action assignments changes what the gate demands |
| `microsoft.directory/deletedItems/delete` | Hard deletion is unrecoverable, where soft-deleted objects stay restorable for 30 days |

Cross-tenant access settings and named-location permissions can also be protected, and the program protects them where its policy set depends on them ([Chapter 07](07-the-conditional-access-policy-library.md)).[^c08-protected-actions]

The build order runs the same way as Step 2:[^c08-protected-actions-add]

1. Confirm you hold Conditional Access Administrator or Security Administrator.
2. Create a second authentication context, **`c2`** (`FMP-ProtectedActions`), and its Conditional Access policy, `ProtectedActions-c2`: the privileged authentication strength and compliant device, **excluding the emergency access group** (`CA-Exclude-EmergencyAccess`), as every enforced policy does.
3. Confirm the policy is **On**. A policy that's off or in report-only mode doesn't satisfy a protected action.
4. Assign `c2` to the permissions above under **Entra ID** > **Roles & admins** > **Protected actions**.
5. Test by performing each action and confirming the step-up prompt appears.

A separate context keeps a change to the activation policy from changing what protected actions demand, and the reverse.

::: {.callout-warning}
## Automation and recovery
Step-up for protected actions works in the Microsoft Entra admin center, Microsoft Graph PowerShell and Graph Explorer. **Azure PowerShell fails** when it attempts a protected action, and creating new terms of use or custom controls is blocked while Conditional Access create, update and delete are protected.[^c08-protected-actions] Inventory automation that touches these permissions before enabling them. If a protected action's policy ends up off or in report-only, editing that policy requires a step-up that can never be satisfied; Microsoft's recovery entry point is `aka.ms/MSALProtectedActions`, which belongs in the break-glass runbook next to the Step 0 accounts.[^c08-protected-actions-add] Protected actions need Microsoft Entra ID P1. The overview page carries no preview label, but Microsoft's privileged roles page still describes the feature as preview; confirm its status before citing it as a compliance control.[^c08-protected-actions][^c08-privileged-roles]
:::

One rule from Microsoft is easy to get backwards: don't use protected actions to block access based on identity or group membership.[^c08-protected-actions] They impose a requirement on performing an action; who may hold the permission is a role-assignment decision, which is what the rest of this chapter governs.

### Step 7 — Notifications and PIM alerts {#step-7-notifications-and-pim-alerts}

**Notifications** are set on each role's **Notifications** tab, per event and per recipient type. For each, PIM can turn the email off, send it only to named addresses, send it to the default recipients plus added ones, or send critical emails only, which suppresses informational mail while keeping mail that needs action.[^c08-settings] By default, a pending approval notifies Privileged Role Administrators only when no explicit approvers are set, and a completed activation notifies active Privileged Role Administrators, Security Administrators and Global Administrators.[^c08-email] Approvers receive two emails per request, typically 3 to 10 minutes after the request and occasionally up to 15. One event can notify at most 1,000 recipients.[^c08-email] PIM mail comes from `MSSecurity-noreply@microsoft.com` with subjects starting "PIM:", which mail rules and allowlists should expect.[^c08-email]

The program routes approval requests to the tier's approver group and every activation alert to the security operations mailbox, as [Appendix B](appendix-b-pim-role-settings.md) records per role. Approver groups stay small, which the separation rules want anyway.

**PIM security alerts** are the second signal, under **Microsoft Entra roles** > **Alerts**:[^c08-alerts]

| Alert | Severity | Configurable threshold | Why it matters here |
|---|---|---|---|
| Roles are being assigned outside of Privileged Identity Management | High | None | The bypass signal. An assignment made outside PIM never met the gate; treat each one as an incident until shown otherwise |
| Potential stale accounts in a privileged role | Medium | 1 to 365 days without sign-in | Usually shared or service accounts that need review and credential rotation |
| Roles don't require multifactor authentication for activation | Low | None | Detects a role whose settings drifted off the baseline |
| There are too many Global Administrators | Low | Count (2 to 100) and percentage (0 to 100); both must be met | Set to the agency's own posture; Microsoft's guidance is fewer than five |
| Roles are being activated too frequently | Low | Activations (2 to 100) within a time window | Separates real just-in-time use from standing privilege in disguise |
| Administrators aren't using their privileged roles | Low | 0 to 100 days | Feeds access reviews: eligibility never activated is eligibility to remove |
| The organization doesn't have Microsoft Entra ID P2 or Microsoft Entra ID Governance | Low | None | The license dependency in the prerequisites |

The "assigned outside" alert, and its email to Privileged Role Administrators, Security Administrators and Global Administrators, can be toggled; the workbook recommends keeping both on and also forwarding the underlying audit event to the SIEM. The Graph API for PIM alerts is beta only, so alert state is read in the admin center or through the audit log rather than through a v1.0 contract.[^c08-apis]

### Step 8 — Access reviews of eligibility {#step-8-access-reviews-of-eligibility}

The approval gate controls *use* of privilege; access reviews control *possession* of eligibility. Without reviews, the eligible population only grows. Create recurring PIM access reviews over Microsoft Entra roles, one per role (selecting several roles creates one review per role). Creating one needs at least Privileged Role Administrator.[^c08-review]

| Setting | Program value |
|---|---|
| Scope | Eligible assignments of each role; T0 roles reviewed **monthly**, all other tiers **quarterly** |
| Reviewers | Selected users: for T0 the `PIM-Approvers-T0` group; for T1 the role owner and `PIM-Approvers-T1`; for T2 the role owner and the security office; for read-only roles the security office |
| Upon completion | **Auto apply results to resource**: enabled |
| If reviewers don't respond | **Remove access** |
| Justification | Required for approvals |

One exception to "Remove access": a review whose scope covers the emergency access accounts' permanent Global Administrator assignment uses **No change** when reviewers don't respond, and each unreviewed item is followed up as a finding. Removing access on silence there could remove the accounts kept for the day everything else fails ([Step 0](#step-0-establish-emergency-access-accounts-first)). Every other privileged review removes access. The developer workbook's [Chapter 07](../../project-plans/developer-workbooks/privileged-access/07-access-reviews-of-privileged-roles.md) holds the rule as code.

Reviewers are never the assignees themselves. Microsoft offers a self-review option, but when it's chosen, role-assignable groups are left out of the review entirely.[^c08-review] Because the program assigns every role to a group, a self-review would review nothing. The cadences are the same as in [Book 02, Chapter 05](../b02-identity/05-delegation-without-ous.md#delegation-principles) and [Book 02, Chapter 10](../b02-identity/10-migrating-and-governing.md#access-reviews): monthly for Tier 0, quarterly for every other privileged role. They are the program's design choice: AC-6(7) requires the review but leaves its frequency to the organization.[^c08-nist][^c08-fedramp-ac]

::: {.callout-note}
## Groups assigned to roles
When a role-assignable group holds the role, the review shows the group by name, not its members, and a denial removes the group's assignment.[^c08-review][^c08-gov-deploy] Pair each role review with an access review of the group's membership ([Chapter 09](09-access-governance.md)); otherwise membership drift is invisible to the role review. Review the approver groups the same way: they hold no role, but they're privileged objects.
:::

### Step 9 — Export audit records for retention {#step-9-export-audit-records-for-retention}

This is the step most often missed, and missing it is a control failure.

| Record | Retained in the service |
|---|---|
| PIM resource audit (a subset of the Microsoft Entra audit log) | 30 days[^c08-audit] |
| Microsoft Entra audit logs | 7 days (Free); 30 days (P1, P2)[^c08-retention] |
| Microsoft Entra sign-in logs | 7 days (Free); 30 days (P1, P2)[^c08-retention] |

Thirty days doesn't meet an AU-11 retention parameter under any federal baseline an agency uses. Route the audit and sign-in logs through Azure Monitor diagnostic settings to the program's Log Analytics workspace (and a storage account where the agency requires one), inside the authorization boundary, at the program's 365-day retention in [Book 02, Chapter 10](../b02-identity/10-migrating-and-governing.md#monitoring-audit-and-compliance) or the agency's authorized AU-11 value if longer.[^c08-retention]

- **Retention changes aren't retroactive.** Data that has aged out can't be recovered unless it was already exported.[^c08-retention] Configure the export before go-live.
- **Correlate an activation by request, not by session.** Use the role assignment request ID to join request, approval, activation and deactivation events.[^c08-audit]
- **The Microsoft 365 unified audit log is a different pipeline**, with retention managed in Microsoft Purview Audit. If the system security plan names it as the record store, its retention setting is the one to evidence.

## Operating the workflow

### The requester's path

1. Browse to **ID Governance** > **Privileged Identity Management** > **My roles** > **Microsoft Entra roles** (short link `aka.ms/pim`), and select **Activate** on the eligible role.[^c08-activate]
2. Enter the justification, the ticket number, and a duration within the role's maximum.
3. Satisfy the authentication context. The request page shows the banner "A Conditional Access policy is enabled and may require additional verification. Click to continue." and redirects to reauthenticate.[^c08-settings]
4. Track the request under **My requests** until it's approved.
5. On approval the role is active until the requested end time and deactivates on its own. No action is needed to release it; deactivating early when the task is done is good practice.

### The approver's path

1. An email arrives; pending requests are listed under **ID Governance** > **Privileged Identity Management** > **Approve requests**.[^c08-approval]
2. Read the justification and ticket, check the ticket in the ITSM, enter the decision's own justification, and approve or deny. The first approver to respond resolves the request.[^c08-approval]

Programmatically, pending requests for the signed-in approver are listed on v1.0:[^c08-approval]

```http
GET https://graph.microsoft.com/v1.0/roleManagement/directory/roleAssignmentScheduleRequests/filterByCurrentUser(on='approver')?$filter=status eq 'PendingApproval'
```

Approving or denying through Graph uses the `roleAssignmentApprovals` API, which is available only on `/beta`.[^c08-apis] Read the approval to get its step ID, then update the step:

```http
GET https://graph.microsoft.com/beta/roleManagement/directory/roleAssignmentApprovals/{approvalId}

PATCH https://graph.microsoft.com/beta/roleManagement/directory/roleAssignmentApprovals/{approvalId}/steps/{stepId}
Content-Type: application/json

{ "reviewResult": "Approve", "justification": "Change CHG0012345 verified against the maintenance window" }
```

`{approvalId}` is the request's approval ID.[^c08-approval] Because the API is beta, the workbook recommends it only in tooling that can tolerate change, with human approval in the admin center kept as the system of record.

::: {.callout-important}
## Microsoft retires the legacy PIM API on October 28, 2026
Microsoft retires the older `/beta/privilegedAccess` PIM API (iteration 2) on October 28, 2026: from that date it returns no data, and calls to it fail.[^c08-apis][^c08-apis-retire] Any script, runbook or integration that still calls it, including older ones in the compliance series and vendor connectors, has to move to the `roleManagement` APIs used in this chapter; after the date, such automation is broken rather than at risk.
:::

### The 24-hour window

Approvers have **24 hours** to act. A request not approved in that time expires and the user must submit a new one, and the 24-hour window isn't configurable.[^c08-approval] A Tier 0 approval path staffed by two people in one time zone will strand out-of-hours requests, so size each approver group for the agency's real operating hours, and make the Step 0 emergency procedure, not an unapproved workaround, the documented answer to "the approvers are unavailable and production is down."

### Extending and renewing

Only Global Administrators and Privileged Role Administrators can extend or renew Microsoft Entra role assignments, and a user's own request to extend or renew is approved by them, not by the approver group configured on the role. Approval of extend and renew requests isn't supported through Graph.[^c08-renew][^c08-approval] Users can request an extension within 14 days of an assignment's expiry.[^c08-renew] The workbook recommends that renewal of eligibility go through the access package and review in [Chapter 09](09-access-governance.md), not through ad hoc extensions, because an extension is approved by the administrators who hold the role rather than by its approver group; the system security plan then describes this second approval path.

### Approver design and separation of duties {#approver-design-and-separation-of-duties}

| Rule | Why |
|---|---|
| A tier's approvers aren't members of that tier's eligible population | Otherwise the approver group and the requesters are the same set, and approval degrades to mutual sign-off. The platform blocks self-approval; group design blocks collusion |
| At least two approvers per tier | Microsoft's recommendation, and the minimum that survives one absence[^c08-settings] |
| Approvers are groups whose membership is governed | Named individuals break when people leave |
| Approver justification required | The record must hold the decision, not only the outcome |
| Approver group membership is reviewed | The group holds no role but is a privileged object |
| Tier 0 approvers sit outside the Tier 0 role population, for example in the security office | Separation of duties where it matters most |

[Book 02, Chapter 06](../b02-identity/06-who-owns-the-migration.md) assigns the decision on privileged role mapping and PIM settings to the CISO; the approver for a Tier 0 activation is a security function, not a peer administrator.

## Assessment evidence

What an assessor will ask for, and where it comes from:

| Evidence | Source | Cadence |
|---|---|---|
| Role settings per role: approval, approvers, authentication context, justification, ticket, durations | `GET /policies/roleManagementPolicies/{id}?$expand=rules`, or **Role settings**; kept as code ([Chapter 10](10-access-as-code-and-evidence.md)) | On change; snapshot at assessment |
| Eligible and active assignment inventory | `GET /roleManagement/directory/roleEligibilitySchedules` and `/roleAssignmentSchedules` | Monthly |
| Activation requests with requester justification, approver, approver justification, decision and timestamps | Microsoft Entra audit log, exported to the workspace | Continuous |
| Approver group membership and its review history | Group object; access review results | Each review cycle |
| Role access reviews, outcomes and removals | PIM access review history | Each review cycle |
| PIM alert state, especially assignments outside PIM | **Microsoft Entra roles** > **Alerts**; SIEM incidents | Continuous |
| Emergency access inventory, exclusions, credential custody, test and use records | Tenant configuration; alert rule; test and post-use records | Each 90-day test |
| `PIM-Activation-c1` and `ProtectedActions-c2`, with state **On** | Conditional Access export | On change |
| Audit export configuration and retention | Azure Monitor diagnostic settings; workspace retention | On change |

::: {.callout-note}
## Keep tenant artifacts out of the workbook
The rows describe where evidence comes from, not content to publish. Real exports, request records and review results belong in the agency's evidence store under its own handling rules.
:::

### The role-setting export and the permanent-assignment exception register {#role-setting-export-and-exception-register}

A Zero Trust assessment reports standing privilege as a finding when it sees active assignments to privileged roles. The build above removes them; this section produces the two artifacts that show it did, and that the ones left are governed: an export of every role's settings, and a register of every permanent active assignment with its approval. The conventions are [Book 00, Appendix D](../b00-orientation/appendix-d-control-states-and-evidence.md)'s.

**Authority:** Microsoft-recommended for eligible assignments, approval with named approvers, and an authentication context on activation (Learn, "Configure Microsoft Entra role settings in Privileged Identity Management," read Nov 11, 2026);[^c08-settings] risk-based recommended for the tier values and the register, which are the program's.
**Applies:** License-dependent: Microsoft Entra ID P2 or Entra ID Governance ([Prerequisites](#prerequisites)). Environment-dependent: the Graph APIs the export reads are available in the global service, which GCC uses.[^c08-assignment-schedules]

The role-setting pattern the assessment looks for is already set by this chapter. The table shows where each element lives, so the export can be read against it.

| Element | Where it is set | Rule the export reads |
|---|---|---|
| Eligible, not active | [Eligible, not active](#eligible-not-active); [Step 5](#step-5-convert-standing-assignments-to-eligible) | Assignment schedules (below) |
| Approval for the highest roles | [Settings by tier](#settings-by-tier): T0 and T1 require approval from a named group | `Approval_EndUser_Assignment` |
| Justification and ticket | [The activation controls](#the-activation-controls) | `Enablement_EndUser_Assignment` |
| Authentication strength at activation | The `c1` authentication context, whose policy requires the program's phishing-resistant strength ([Step 2](#step-2-build-the-authentication-context-and-its-policy)) | `AuthenticationContext_EndUser_Assignment` |
| Activation duration | 4 or 8 hours by tier | `Expiration_EndUser_Assignment` |
| Eligibility expiry | 90, 180 or 365 days by tier | `Expiration_Admin_Eligibility` |
| Notifications | [Step 7](#step-7-notifications-and-pim-alerts) | The nine `Notification_*` rules |
| Recurring access reviews | [Step 8](#step-8-access-reviews-of-eligibility); cadence by tier in [Appendix B](appendix-b-pim-role-settings.md#review-cadence-by-tier) | Not a rule: the access review definitions and their history |

**The export.** The script reads every directory role's PIM policy and its rules, saves the rules as JSON, flattens the values the table names into one CSV, and lists the active assignments that never expire. It changes nothing. It is illustrative and hasn't been run against a production tenant; run it in a test tenant first. Rule IDs and shapes are from Microsoft's mapping guide.[^c08-rules]

```powershell
#Requires -Modules Microsoft.Graph.Identity.SignIns, Microsoft.Graph.Identity.Governance
# READ-ONLY. Export PIM role settings for every Microsoft Entra role, and list permanent active assignments.
Connect-MgGraph -Scopes 'RoleManagementPolicy.Read.Directory', 'RoleManagement.Read.Directory' -NoWelcome

$OutDir = '.\evidence\pim'          # CONFIGURE: this period's evidence folder
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null

$Roles = Get-MgRoleManagementDirectoryRoleDefinition -All | Select-Object DisplayName, TemplateId
$PolicyAssignments = Get-MgPolicyRoleManagementPolicyAssignment -Filter "scopeId eq '/' and scopeType eq 'DirectoryRole'" -All

$Rows = foreach ($pa in $PolicyAssignments) {
    $Rules = Get-MgPolicyRoleManagementPolicyRule -UnifiedRoleManagementPolicyId $pa.PolicyId -All
    $Rules | ConvertTo-Json -Depth 10 | Set-Content -Path (Join-Path $OutDir "$($pa.RoleDefinitionId).rules.json")
    $r = @{}
    foreach ($rule in $Rules) { $r[$rule.Id] = $rule.AdditionalProperties }
    [pscustomobject]@{
        Role                   = ($Roles | Where-Object TemplateId -eq $pa.RoleDefinitionId).DisplayName
        RoleTemplateId         = $pa.RoleDefinitionId
        ApprovalRequired       = $r['Approval_EndUser_Assignment'].setting.isApprovalRequired
        ActivationRequirements = ($r['Enablement_EndUser_Assignment'].enabledRules -join ';')
        AuthContextRequired    = $r['AuthenticationContext_EndUser_Assignment'].isEnabled
        AuthContext            = $r['AuthenticationContext_EndUser_Assignment'].claimValue
        MaxActivation          = $r['Expiration_EndUser_Assignment'].maximumDuration
        EligibilityExpires     = $r['Expiration_Admin_Eligibility'].isExpirationRequired
        MaxEligibility         = $r['Expiration_Admin_Eligibility'].maximumDuration
        ActiveExpires          = $r['Expiration_Admin_Assignment'].isExpirationRequired
    }
}
$Rows | Export-Csv -Path (Join-Path $OutDir 'role-settings.csv') -NoTypeInformation

# Active assignments that never expire: each must have a register entry.
Get-MgRoleManagementDirectoryRoleAssignmentSchedule -All |
    Where-Object { $_.ScheduleInfo.Expiration.Type -eq 'noExpiration' } |
    Select-Object PrincipalId, RoleDefinitionId, DirectoryScopeId, MemberType |
    Export-Csv -Path (Join-Path $OutDir 'permanent-active.csv') -NoTypeInformation
```

Listing active assignment schedules needs at least Global Reader, Security Reader or Privileged Role Administrator for a delegated caller.[^c08-assignment-schedules] Read `role-settings.csv` against [Appendix B](appendix-b-pim-role-settings.md): a privileged role with `ApprovalRequired` false where its tier requires approval, an empty `AuthContext`, or `EligibilityExpires` false is a finding.

**The register.** Compare the tenant with the register. Every line marked `=>` is a permanent active assignment with no approved entry, which is a finding; every line marked `<=` is an entry for an assignment that no longer exists, which is closed.

```powershell
# READ-ONLY. CONFIGURE the path to the register kept in the evidence store.
$Register = Import-Csv -Path '.\permanent-assignment-register.csv'
$Tenant   = Import-Csv -Path '.\evidence\pim\permanent-active.csv'
Compare-Object -ReferenceObject $Register -DifferenceObject $Tenant -Property PrincipalId, RoleDefinitionId
```

| Field | What it holds |
|---|---|
| `EntryId` | The register's own identifier |
| `PrincipalId`, `PrincipalType` | The object ID, and whether it is a user, a group or a service principal |
| `RoleDefinitionId`, `DirectoryScopeId` | The role's template ID and the scope (`/` for tenant-wide) |
| `Category` | `EmergencyAccess`, `ServicePrincipalCannotActivate`, or `Other`; `Other` needs the CISO's approval and the AO's risk acceptance ([Chapter 06](06-who-decides-access.md#exceptions)) |
| `Reason`, `CompensatingControls` | Why the assignment can't be eligible, and what watches it instead |
| `Approver`, `Approved`, `NextReview` | Who approved it, when, and when it is reviewed again: at each 90-day drill for emergency accounts, on the application's risk-tier cadence for service principals, and within six months for `Other` |
| `Ticket` | The change that made the assignment |

Only the first two categories are expected; [Step 5](#step-5-convert-standing-assignments-to-eligible) names them as the two exclusions from conversion.

**Evidence checklist**

- [ ] **Configuration:** `role-settings.csv` and the per-role rules JSON, taken on change and at each assessment, matched to [Appendix B](appendix-b-pim-role-settings.md)
- [ ] **Operational:** the activation, approval and denial records in the workspace ([Step 9](#step-9-export-audit-records-for-retention)), and the PIM alert history
- [ ] **Test:** the [validation test plan](#validation-test-plan), tests 1 to 8 and 12, with expected and observed results
- [ ] **Exception:** the permanent-assignment register, the comparison output with no `=>` lines, and each entry's approval
- [ ] **Assessor-ready artifact:** the period's evidence package entry pointing to the four above

**Control states.** <!-- Book 00, Appendix D: Designed, Configured, Enforced, Evidenced, Operated -->

| State | This page | Evidence |
|---|---|---|
| Designed | [The target design](#the-target-design) and [Appendix B](appendix-b-pim-role-settings.md) | The tier table, approved by the IGO and CISO |
| Configured | Steps 1 to 4 | `role-settings.csv` and the rules JSON |
| Enforced | Step 5 | Assignment schedules with no permanent active assignment outside the register |
| Evidenced | The validation test plan | Test records and the audit events they produced |
| Operated | Steps 7 to 9 and [Operating the workflow](#operating-the-workflow) | Review history, alert history, register reviews |

A finding this page addresses is ready for closure when every applicable state has evidence; the authorizing official or assessor decides.

::: {.callout-note appearance="simple"}
## Assessment mapping
- **Microsoft Zero Trust pillar:** Identity
- **CISA ZTMM pillar:** Identity
- **Depends on:** Identity (phishing-resistant methods behind the `c1` strength, [Appendix D](appendix-d-phishing-resistant-authentication-runbooks.md)); Devices (the compliant device or PAW in `PIM-Activation-c1`, [Chapter 04](04-privileged-roles-and-tiers.md#privileged-access-workstations)); SecOps (the audit export, [Book 12](../b12-security-operations/index.md))
- **Attack chain interrupted:** Privilege Escalation and Persistence: a stolen administrator session carries no privilege until an approved, freshly authenticated activation, and a standing assignment added outside PIM shows up as a register mismatch
:::

## Validation test plan

Run these after the build, and after any change to role settings, Conditional Access, protected actions or approver group membership.

| # | Test | Expected result |
|---|---|---|
| 1 | Eligible user requests a Tier 0 role | Prompted for justification and ticket; challenged for `c1`; request enters **PendingApproval** and the role isn't active |
| 2 | Approver approves | Role active for the requested duration; both justifications in the audit log |
| 3 | Approver denies | Role stays eligible; denial and justification recorded |
| 4 | Requester tries to approve their own request | Blocked by the platform |
| 5 | Request left for 24 hours | Request expires; user must resubmit |
| 6 | Activation window ends | Role deactivates with no user action; deactivation in the audit log |
| 7 | User outside the eligible population opens My roles | No eligible assignment shown |
| 8 | Tier 0 role assigned directly, outside PIM | "Roles are being assigned outside of Privileged Identity Management" alert fires; SIEM incident opens |
| 9 | Emergency access account signs in and uses Global Administrator | Succeeds with no activation; alert reaches the post-use review team |
| 10 | Activation queried in the workspace after 31 days | Event present in Log Analytics, not only in the 30-day PIM view |
| 11 | `PIM-Activation-c1` set to report-only in a test tenant | Activation doesn't fall back to MFA (the fallback doesn't trigger for report-only); confirm the requirement isn't silently relaxed, then restore **On** |
| 12 | Eligible assignment reaches expiry | Assignment removed, except a last-remaining Global Administrator assignment, which Entra keeps by design |
| 13 | Conditional Access policy edited without step-up | Protected action prompts for `c2`; edit blocked until satisfied |
| 14 | Activation attempted from a non-PAW device | Blocked by CA025 or by the compliant-device grant in `PIM-Activation-c1` |

## Control mapping: FedRAMP Moderate {#control-mapping-fedramp-moderate}

::: {.callout-important}
## How to read this mapping
FedRAMP Rev. 5 baselines derive from NIST SP 800-53 Revision 5 with FedRAMP-specific additions and parameter values. Every control below is in the NIST SP 800-53B Moderate baseline (release 5.2.0), which FedRAMP Moderate builds on.[^c08-nist-moderate] Before using the table in a system security plan, confirm control selection and parameter values, especially the AU-11 retention period and the AC-6(7) review frequency, against the agency's current authorized FedRAMP baseline. This is a design-intent mapping: it says which build steps bear on which controls. It isn't an implementation statement or an assessment result.

The `AU-` rows are NIST's Audit and Accountability control family.[^c08-nist] They have nothing to do with Microsoft Entra administrative units, which this book also abbreviates AU.
:::

| Control | Title | How this build bears on it |
|---|---|---|
| AC-2 | Account Management | Approval before activation is an enforced approval step; PIM audit and alerts monitor privileged use; role access reviews (Step 8) are the periodic review[^c08-nist] |
| AC-2(1) | Automated System Account Management | PIM automates activation, expiry and deactivation; there's no manual deprovisioning step at the end of an elevation |
| AC-2(13) | Disable Accounts for High-risk Individuals | Removing a person from the `PRV-*` group removes every role they could elevate into without touching the account; stale-account alerts surface review candidates |
| AC-3 | Access Enforcement | Entra enforces approval, authentication context and justification before issuing the active role |
| AC-5 | Separation of Duties | Approvers come from outside the requesting tier (Step 1); the platform blocks self-approval and approval by service principals |
| AC-6 | Least Privilege | Between activations an administrator holds no administrative scope |
| AC-6(1) | Authorize Access to Security Functions | The eligible-assignment inventory is the enumerable authorization list; the tier sets each role's gate |
| AC-6(2) | Non-privileged Access for Nonsecurity Functions | Administrators hold roles on a separate cloud-only administrator account that is unprivileged between activations, and elevate only for the task |
| AC-6(5) | Privileged Accounts | Privileged roles are restricted to the eligible population; active assignments are limited to the documented exceptions |
| AC-6(7) | Review of User Privileges | Monthly (T0) and quarterly reviews of eligibility with automatic removal on denial or no response |
| AC-6(9) | Log Use of Privileged Functions | PIM logs request, approval, activation and deactivation; the audit log carries them (Step 9) |
| AC-6(10) | Prohibit Non-privileged Users from Executing Privileged Functions | A user with no active role is non-privileged; the function is unreachable until the gate is passed |
| AC-17(4) | Remote Access: Privileged Commands and Access | Remote elevation produces requester justification, approver identity and justification, timestamps and duration |
| AU-2 | Event Logging | Request, approval, denial, activation, deactivation and settings changes are the selected PIM event types |
| AU-6 | Audit Record Review, Analysis, and Reporting | Exported records are reviewed in the SIEM; PIM alerts (Step 7) are automated review triggers |
| AU-11 | Audit Record Retention | Native 30-day retention is insufficient; met only by the Step 9 export |
| AU-12 | Audit Record Generation | Entra generates the records for every PIM event without extra instrumentation |
| CM-5 | Access Restrictions for Change | Roles that can change the system are eligible-only and released through approval; protected actions (Step 6) extend the restriction to the permissions that can alter the gate |
| IA-2(1) | Multi-factor Authentication to Privileged Accounts | Authentication context `c1` with a phishing-resistant strength and sign-in frequency *Every time* forces a fresh proof at elevation |
| PS-4, PS-5 | Personnel Termination; Personnel Transfer | Group removal is a single revocation point for every role a person could elevate into; access reviews catch what offboarding misses ([Book 03](../b03-hr-identity/index.md)) |

The NIST text behind the AC rows is short: AC-6 requires allowing only the accesses necessary for assigned tasks; AC-6(9) requires logging the execution of privileged functions; AC-6(10) requires preventing non-privileged users from executing them; and AC-6(7) requires reviewing privileges at a defined frequency and reassigning or removing them as necessary.[^c08-nist]

### Where this build alone isn't sufficient

- **AU-11 isn't met by PIM configuration at all**, only by the Step 9 export. A build that skips it has a control failure, not a documentation gap.
- **Ticket information isn't enforced.** If an implementation statement claims ticket correlation, the enforcing control is in the ITSM or SIEM.
- **AC-5 depends on group design.** The platform blocks self-approval; it doesn't stop an agency from making the approver group and the eligible population the same people. The system security plan must describe the separation, and the assessor will test it.
- **The gate protects activation, not assignment.** A direct assignment outside PIM bypasses it. The compensating control is the "assigned outside" alert, which detects rather than prevents; limiting who holds Privileged Role Administrator, itself Tier 0, is the prevention.
- **Conditional Access administrators can weaken the gate** once the authentication context is in play. Two controls are needed together: Tier 0 placement of those roles (who holds them) and protected actions on the policy permissions (what they must prove to use them).

## Known constraints

| Constraint | Impact |
|---|---|
| Approval window is 24 hours and not configurable[^c08-approval] | Out-of-hours requests expire; staff approver groups for real hours |
| Multi-step approval isn't supported[^c08-approval] | A two-level chain can't be expressed in one policy; put the second level in the ITSM before the request |
| Approving through Graph is beta only; approval of extend and renew isn't supported through Graph[^c08-apis][^c08-approval] | Automate listing and evidence; keep human approval in the admin center |
| Extend and renew are approved by Global or Privileged Role Administrators, not the role's approvers[^c08-renew] | A second approval path the system security plan must describe |
| Microsoft retires `/beta/privilegedAccess` on October 28, 2026; from that date it returns no data[^c08-apis] | Move legacy automation to the `roleManagement` APIs; anything still calling it after the date fails |
| Activation maximum is 1 to 24 hours[^c08-settings] | Longer work needs repeated activations, each recorded |
| Assignments can't be shorter than five minutes or removed within five minutes[^c08-assign] | Affects bulk conversion and rollback timing |
| The last Global Administrator assignment survives expiry and can't be removed[^c08-assign] | Expected behavior, not a failure |
| MFA at activation may not prompt within a session[^c08-settings] | Use the authentication context |
| 10-minute reauthentication window across Entra roles, Azure roles and PIM for Groups[^c08-settings] | A second activation inside it reuses the first proof |
| PIM audit history and Entra logs keep 30 days[^c08-audit][^c08-retention] | Export is mandatory |
| At most 1,000 notification recipients per event[^c08-email] | Keep approver and notification groups small |
| License lapse removes eligible assignments and PIM settings[^c08-licensing] | Subscription continuity is a control dependency |
| Azure PowerShell can't perform protected actions[^c08-protected-actions] | Use Microsoft Graph PowerShell; audit automation first |
| A protected action whose policy is off or report-only can't be satisfied[^c08-protected-actions-add] | Recover through `aka.ms/MSALProtectedActions` |

## Key takeaways

1. An eligible role is safe only if activating it takes fresh proof, a reason and a second person.
2. Set up emergency access before you turn on approval. The other order can lock the agency out of its tenant.
3. Never leave the approver list empty, because the default approvers are the people this design limits.
4. Whoever can edit Conditional Access can weaken the activation check, so protect that right too.
5. License continuity is part of the control. If the license lapses, activation stops.

::: {.callout-tip}
## Continue the book
[← Previous: Chapter 07 — The Conditional Access Policy Library](07-the-conditional-access-policy-library.md) · [Book index](index.md) · [Next: Chapter 09 — Access Governance: Packages, Reviews and Lifecycle →](09-access-governance.md)
:::

[^c08-licensing]: Microsoft Learn, "Microsoft Entra ID Governance licensing fundamentals," section "Privileged Identity Management," <https://learn.microsoft.com/entra/id-governance/licensing-fundamentals> (accessed Oct 21, 2026).
[^c08-licensing-faq]: Microsoft Learn, "Microsoft Entra ID Governance licensing fundamentals," section "Licensing FAQs: What happens to PIM when a license expires?," <https://learn.microsoft.com/entra/id-governance/licensing-fundamentals#licensing-faqs> (accessed Oct 21, 2026).
[^c08-settings]: Microsoft Learn, "Configure Microsoft Entra role settings in Privileged Identity Management," <https://learn.microsoft.com/entra/id-governance/privileged-identity-management/pim-how-to-change-default-settings> (accessed Oct 20, 2026).
[^c08-by-task]: Microsoft Learn, "Least privileged roles by task in Microsoft Entra ID," section "Privileged Identity Management least privileged roles," <https://learn.microsoft.com/entra/identity/role-based-access-control/delegate-by-task> (accessed Oct 20, 2026).
[^c08-alerts]: Microsoft Learn, "Configure security alerts for Microsoft Entra roles in Privileged Identity Management," <https://learn.microsoft.com/entra/id-governance/privileged-identity-management/pim-how-to-configure-security-alerts> (accessed Oct 20, 2026).
[^c08-update-rules]: Microsoft Learn, "Update rules in PIM by using Microsoft Graph," <https://learn.microsoft.com/graph/how-to-pim-update-rules> (accessed Oct 20, 2026).
[^c08-elig-request]: Microsoft Learn, "Create roleEligibilityScheduleRequest," <https://learn.microsoft.com/graph/api/rbacapplication-post-roleeligibilityschedulerequests?view=graph-rest-1.0> (accessed Oct 20, 2026).
[^c08-feature-availability]: Microsoft Learn, "Microsoft Entra feature availability," <https://learn.microsoft.com/entra/identity/authentication/feature-availability> (accessed Oct 20, 2026).
[^c08-pim-overview]: Microsoft Learn, "What is Microsoft Entra Privileged Identity Management?," <https://learn.microsoft.com/entra/id-governance/privileged-identity-management/pim-configure> (accessed Oct 20, 2026).
[^c08-emergency]: Microsoft Learn, "Manage emergency access accounts in Microsoft Entra ID," <https://learn.microsoft.com/entra/identity/role-based-access-control/security-emergency-access> (accessed Oct 20, 2026).
[^c08-approval]: Microsoft Learn, "Approve or deny requests for Microsoft Entra roles in Privileged Identity Management," <https://learn.microsoft.com/entra/id-governance/privileged-identity-management/pim-approval-workflow> (accessed Oct 20, 2026).
[^c08-rules]: Microsoft Learn, "Rules in PIM - mapping guide," <https://learn.microsoft.com/graph/identity-governance-pim-rules-overview> (accessed Oct 20, 2026).
[^c08-authctx-rule]: Microsoft Learn, "unifiedRoleManagementPolicyAuthenticationContextRule resource type," <https://learn.microsoft.com/graph/api/resources/unifiedrolemanagementpolicyauthenticationcontextrule> (accessed Oct 20, 2026).
[^c08-assign]: Microsoft Learn, "Assign Microsoft Entra roles in Privileged Identity Management," <https://learn.microsoft.com/entra/id-governance/privileged-identity-management/pim-how-to-add-role-to-user> (accessed Oct 20, 2026).
[^c08-protected-actions]: Microsoft Learn, "What are protected actions in Microsoft Entra ID?," <https://learn.microsoft.com/entra/identity/role-based-access-control/protected-actions-overview> (accessed Oct 20, 2026).
[^c08-protected-actions-add]: Microsoft Learn, "Add, test, or remove protected actions in Microsoft Entra ID," <https://learn.microsoft.com/entra/identity/role-based-access-control/protected-actions-add> (accessed Oct 20, 2026).
[^c08-privileged-roles]: Microsoft Learn, "Privileged roles and permissions in Microsoft Entra ID (preview)," <https://learn.microsoft.com/entra/identity/role-based-access-control/privileged-roles-permissions> (accessed Oct 20, 2026).
[^c08-email]: Microsoft Learn, "Email notifications in PIM," <https://learn.microsoft.com/entra/id-governance/privileged-identity-management/pim-email-notifications> (accessed Oct 20, 2026).
[^c08-apis]: Microsoft Learn, "Privileged Identity Management APIs," <https://learn.microsoft.com/entra/id-governance/privileged-identity-management/pim-apis> (accessed Oct 21, 2026).
[^c08-apis-retire]: Microsoft Learn, "Archive for Microsoft Entra releases and announcements," October 2025, "Deprecation - Iteration 2 beta APIs for Microsoft Entra PIM will be retired," <https://learn.microsoft.com/entra/fundamentals/whats-new-archive#october-2025> (accessed Oct 21, 2026).
[^c08-review]: Microsoft Learn, "Create an access review of Azure resource and Microsoft Entra roles in PIM," <https://learn.microsoft.com/entra/id-governance/privileged-identity-management/pim-create-roles-and-resource-roles-review> (accessed Oct 20, 2026).
[^c08-audit]: Microsoft Learn, "View audit history for Microsoft Entra roles in Privileged Identity Management," <https://learn.microsoft.com/entra/id-governance/privileged-identity-management/pim-how-to-use-audit-log> (accessed Oct 20, 2026).
[^c08-retention]: Microsoft Learn, "Microsoft Entra data retention," <https://learn.microsoft.com/entra/identity/monitoring-health/reference-reports-data-retention> (accessed Oct 20, 2026).
[^c08-activate]: Microsoft Learn, "Activate a Microsoft Entra role in PIM," <https://learn.microsoft.com/entra/id-governance/privileged-identity-management/pim-how-to-activate-role> (accessed Oct 20, 2026).
[^c08-renew]: Microsoft Learn, "Extend or renew Microsoft Entra role assignments in Privileged Identity Management," <https://learn.microsoft.com/entra/id-governance/privileged-identity-management/pim-how-to-renew-extend> (accessed Oct 20, 2026).
[^c08-nist]: National Institute of Standards and Technology, SP 800-53 Rev. 5, *Security and Privacy Controls for Information Systems and Organizations*, September 2020 (updated December 10, 2020; current release 5.2.0), <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> (accessed Oct 21, 2026).
[^c08-fedramp-ac]: FedRAMP, "Access Control" (NIST SP 800-53 Rev. 5 controls, catalog release 5.2.0), AC-6(7), <https://fedramp.gov/2026/reference/controls/access-control/> (accessed Oct 21, 2026).
[^c08-nist-moderate]: National Institute of Standards and Technology, SP 800-53B Moderate baseline, OSCAL profile, release 5.2.0, <https://github.com/usnistgov/oscal-content/blob/main/nist.gov/SP800-53/rev5/json/NIST_SP-800-53_rev5_MODERATE-baseline_profile.json> (accessed Oct 20, 2026).
[^c08-discovery]: Microsoft Learn, "Discovery and insights (preview) for Microsoft Entra roles (formerly Security Wizard)," <https://learn.microsoft.com/entra/id-governance/privileged-identity-management/pim-security-wizard> (accessed Nov 9, 2026).
[^c08-gov-deploy]: Microsoft Learn, "Microsoft Entra ID Governance deployment guide to govern privileged identities," <https://learn.microsoft.com/entra/architecture/governance-deployment-privileged-identities> (accessed Nov 9, 2026).
[^c08-assignment-schedules]: Microsoft Learn, "List roleAssignmentSchedules" (Microsoft Graph v1.0; national cloud table: global service supported; least-privileged roles for read: Global Reader, Security Operator, Security Reader, Security Administrator or Privileged Role Administrator; PowerShell `Get-MgRoleManagementDirectoryRoleAssignmentSchedule`; `scheduleInfo.expiration.type` of `noExpiration` for an assignment that never ends), <https://learn.microsoft.com/graph/api/rbacapplication-list-roleassignmentschedules?view=graph-rest-1.0> (accessed Nov 11, 2026).
