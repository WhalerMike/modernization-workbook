---
title: "Chapter 05 — Delegation Without OUs"
description: "How administrative delegation works once the OU tree is gone: the three-tier model, administrative units including dynamic and restricted management units, the role assignment matrix, delegation principles, and drift detection."
doc-type: workbook-chapter
audience: [Executive, Technical, Customer]
family: b02-identity
book: B02
part: What
series-order: 5
status: baseline
lifecycle: active
tiers_adopted: []
lifecycle_review: 2027-04-01
---

# Chapter 05 — Delegation Without OUs

*In Active Directory the OU tree was the delegation model; in Entra ID the scope has to be declared on purpose, from governed attributes.*

::: {.callout-note}
## In this chapter
Why removing OUs removes the delegation model, and the two bad choices organizations fall into. What administrative units are, what they don't do, and what dynamic and restricted management units cost and constrain. The program's three-tier model and role assignment matrix, corrected against current Microsoft behavior, followed by the delegation principles and the drift checks that keep the matrix true.
:::

![The chapter on one page.](../../images/diagrams/b02-identity/art/ch05-opening.png){#fig-ch05-opening fig-alt="Chapter overview. Delegation Without OUs: No folders. So how do you say who manages whom? Part 1, Two bad choices: Both are easy. Give everyone too much; Or send it all to one small team. Part 2, Use units: Administrative units. A list of accounts; A helper gets one list; It can fill itself. Part 3, Three levels: Each gets less. Top: look, do not touch; Middle: one division; Local: simple tasks. What units cannot do: Sit inside each other; Carry settings; Hide people from view. Write down who may do what. Then check it is still true."}

In Active Directory, delegation was implicit. Place a user in an OU, grant an administrators' group rights on that OU, and delegation was done.[^c05-ad-delegation] Every branch of the tree defined a scope of management authority, and the tree was usually drawn to match the organization.

Microsoft Entra ID has no OUs. Its directory is flat: every user sits at the same level. Without a replacement for OU-based scope, organizations make one of two bad choices:

1. **Over-delegate.** Give administrators tenant-wide roles such as User Administrator, or worse Global Administrator, because nothing narrower exists. This breaks least privilege and produces audit findings.[^c05-admin-practices]
2. **Under-delegate.** Keep all administration with a small central team, so every password reset, group change, and profile update becomes a ticket and a queue.

Administrative units (AUs) take over the OU's delegation job, and only that job: they create scope boundaries inside the flat directory, but they don't link policy or place objects the way an OU does. Policy targeting moves to groups ([Book 05](../b05-devices/index.md) for devices).[^c05-isolation] The program's Delegation Matrix (`FMP_154`) names the canonical AUs and the role assignments they carry. This chapter presents that matrix with the corrections that current Microsoft behavior requires.

![The three-tier delegation model: tenant-scoped readers above department and division administrative units.](../../images/diagrams/b02-identity/art/ch05-three-tier-delegation.png){#fig-ch05-three-tier-delegation fig-alt="Three separate rows with four rules beside them. Tier 1, enterprise, tenant scope and read-only: Global Reader, Security Reader and Reports Reader, assigned at tenant scope because these roles can't be scoped to an administrative unit. Tier 2, department, full user lifecycle in one unit: AU-Department-IT and AU-Department-HR with User Administrator, and AU-Department-Finance with User Administrator and Groups Administrator. Tier 3, sub-team, password resets and basic support: AU-IT-CyberOps with Helpdesk Administrator and Password Administrator, AU-IT-InfraOps with Authentication Administrator, and AU-Legal-GRC, created on demand. The rules: administrative units can't nest; unit membership can follow an attribute rule; groups that hold roles are assigned, never dynamic; members are eligible through PIM, not always active."}

## What administrative units are

An administrative unit is a Microsoft Entra resource that contains users, groups, or devices, and nothing else. Assigning a role at the scope of an AU limits that role's permissions to the AU's members. A user can belong to several AUs, for example one for geography and one for division.[^c05-au-overview] The constraints matter more than the definition:

- **AUs can't be nested.**[^c05-au-overview] There's no tree. A department AU and its division AUs are siblings; "division inside department" is a naming convention and a design intent, not containment.
- **A group in an AU brings the group, not its members.** An administrator scoped to the AU can rename the group and change its membership, but can't manage the users in it or reset their passwords unless those users are themselves members of the AU.[^c05-au-overview][^c05-au-members-add]
- **AUs scope management, not visibility.** They don't stop administrators or users from browsing users and groups outside the AU with their default permissions in the Entra admin center or PowerShell. Only the Microsoft 365 admin center filters out users outside a scoped administrator's AUs.[^c05-au-overview] Treat AUs as a write boundary, not a confidentiality boundary.
- **Only some roles can be scoped to an AU.** The list includes User Administrator, Groups Administrator, Helpdesk Administrator, Password Administrator, Authentication Administrator, Privileged Authentication Administrator, License Administrator, Cloud Device Administrator, and a few others, plus custom roles with permissions over users, groups, or devices.[^c05-custom-perms] AU-scoped Helpdesk and Password Administrators can reset passwords only for users who don't hold administrator roles.[^c05-assign-roles]
- **Licensing.** Each administrator assigned a role over an AU needs Microsoft Entra ID P1; members need only Entra ID Free.[^c05-au-overview][^c05-au-manage]

### Dynamic administrative units

An AU's membership can be maintained by a rule, using the same attributes as dynamic membership groups. That's what lets the program derive scope from HR-sourced attributes instead of hand-maintained lists. A dynamic AU has limits of its own:[^c05-au-dynamic]

- One object type per AU: users or devices, not both. Dynamic rules for groups aren't supported.
- Every unique user who is a member of one or more dynamic AUs must be covered by an Entra ID P1 license count; devices need no license.
- Dynamic AUs are available in the global Azure cloud, where a GCC tenant's Entra ID runs.
- Dynamic groups and dynamic AUs together can't exceed 15,000 per tenant, and a rule can't exceed 3,072 characters.[^c05-au-faq]
- Membership can't be edited by hand; to add a single exception, extend the rule with an `-or` clause.[^c05-au-faq]

### Restricted management administrative units

A restricted management AU protects its members from tenant-level administrators. Only administrators with a role assigned at the scope of that AU (or of another restricted management AU the object belongs to) can change the Entra properties of its users, groups, and devices.[^c05-rmau] Tenant-scoped Global Administrators and Privileged Role Administrators can't modify the objects, but they **can** manage the AU itself: create or delete it, add and remove members, and assign roles over it, including to themselves. Those actions are written to the audit log.[^c05-rmau]

Restricted management has limits that shape any design that uses it:[^c05-rmau]

- The setting is chosen when the AU is created and can't be changed afterward.
- A tenant can have at most 100 restricted management AUs.
- Users and groups in a restricted management AU can't be managed by Microsoft Entra ID Governance features: Privileged Identity Management, entitlement management, lifecycle workflows, and access reviews.
- Role-assignable groups added to one can't have their membership modified, except by Global Administrators and Privileged Role Administrators.
- Operations whose role can't be AU-scoped become impossible inside it. For example, nobody can reset the password of a Global Administrator who sits in a restricted management AU until that user is removed from it.
- Only users, devices, and security groups can be members; Microsoft 365, mail-enabled, and distribution groups can't.
- Applications can't modify members through Microsoft Graph application permissions; they need an Entra role assigned at the AU's scope.

### What the limits mean for the design

Each limit above shapes the design in a specific way. The responses are the program's *(design guidance)*:

| Limit | Implication | Response |
|---|---|---|
| AUs can't be nested | There's no department-over-division tree, and no role assignment that cascades down one | Keep AUs flat. Where a role must cover several AUs, give it one assignment per AU, generated from one list: the [registry](#administrative-unit-registry) |
| AUs scope writes, not reads | A scoped administrator can still browse users outside the AU in the Entra admin center and PowerShell | Don't use AUs for confidentiality. Protect sensitive values with custom security attributes and access controls in the application.[^c05-csa] In the program's GCC tenant, custom security attributes wait for a tenant check ([recommendation WD-176](../../about/decision-register.md#wd-176)); until then, keep sensitive values out of Entra |
| Only some roles can be AU-scoped | Some matrix roles, such as the Tier 1 readers, can't be confined to an AU | Check every role in the [matrix](#role-assignment-matrix) against Microsoft's list. Roles that can't be scoped stay central or sit behind PIM approval |
| Dynamic AUs need the global Azure cloud | A GCC tenant, the program's target, pairs with Entra ID in global Azure and can use them[^c05-gov-pairing] | In GCC, use dynamic rules |
| At most 100 restricted management AUs, and their members are outside ID Governance | Restricting a population takes it out of Lifecycle Workflows, access packages, access reviews and PIM | Restrict only by explicit decision, with a default of no ([Restricted management: a per-AU decision](#restricted-management-a-per-au-decision)). Never restrict a large HR population, or the joiner, mover and leaver automation stops for it |

AUs hold users, groups or devices, so they serve the HR track (users and groups) and the Intune track (devices). Arc-enabled servers are delegated with Azure RBAC, not AUs ([Book 05, Chapter 09](../b05-devices/09-servers-under-azure-arc.md)).[^c05-azure-rbac] Accountability for non-person identities is a named owner and sponsor, not an AU ([companion guide](../guides/attribute-driven-migration.md#non-person-identity-track)).

## The three-tier model

| Tier | Scope | Who | What they can do |
|---|---|---|---|
| Tier 1 | Enterprise | Security, compliance, executives | Read-only visibility across all governed principals |
| Tier 2 | Department | Department administrators | Full user lifecycle management within their AU |
| Tier 3 | Sub-team (department, division, and role tier) | Help desk and per-team administrators | Password resets and basic user support within a narrow AU |

The program's matrix mapped each tier to an AU: `AU-Enterprise` for Tier 1, department AUs such as `AU-Department-IT` for Tier 2, and division AUs such as `AU-IT-CyberOps` for Tier 3. Tier 1 needs a correction. Its roles (Global Reader, Security Reader, Reports Reader) aren't on the list of roles that can be assigned at AU scope,[^c05-assign-roles] so they're assigned at tenant scope. Because AUs don't restrict reading anyway, a tenant-scoped reader role delivers exactly the "read-only visibility across everything" that Tier 1 calls for.

`AU-Enterprise` keeps a narrower job: it defines the governed population. Its rule treats a populated Department attribute as the "this principal has been HR-provisioned" predicate, `(user.department -ne null)`. That population is useful for reporting and for scoping services that accept AUs, such as Microsoft Purview,[^c05-purview] but it isn't the scope of the Tier 1 role assignments.

## Administrative unit registry

### Enterprise AU (Tier 1 population)

| AU | Membership | Restricted management |
|---|---|---|
| `AU-Enterprise` | Dynamic: `(user.department -ne null)` | No (see below) |

### Department AUs (Tier 2)

| AU | Department | Membership |
|---|---|---|
| `AU-Department-IT` | IT | Dynamic: `(user.extensionAttribute10 -in ["IT-CIO","IT-OPS","IT-DEV"])` |
| `AU-Department-HR` | HR | Dynamic: `(user.extensionAttribute10 -in ["HR-OPS","HR-BEN"])` |
| `AU-Department-Finance` | Finance | Dynamic: `(user.extensionAttribute10 -in ["FIN-LED","FIN-AP"])` |
| `AU-Department-Legal` | Legal | Dynamic: `(user.extensionAttribute10 -in ["LGL-GC","LGL-CMP"])` |
| `AU-Department-Engineering` | Engineering | Dynamic: `(user.extensionAttribute10 -in ["ENG-SYS","ENG-NET"])` |
| `AU-Department-Operations` | Operations | Dynamic: `(user.extensionAttribute10 -in ["OPS-FAC","OPS-LOG"])` |
| `AU-Department-Sales` | Sales | Dynamic: `(user.extensionAttribute10 -eq "SLS-ACCT")` |
| `AU-Department-Executive` | Executive | Dynamic: `(user.extensionAttribute10 -eq "EXE-OFC")` |

Department AUs read the organization code in `extensionAttribute10`, not the `department` display name, because a rule on a display string breaks the next time someone retypes it; the slot is fixed in the [program attribute map](../b03-hr-identity/06-canonical-attribute-schema.md#program-attribute-map). A department AU lists every organization code in the department, the roll-up form of the node query in [Book 01, Chapter 04](../b01-transformation-arc/04-identity-transformation.md#the-two-query-patterns), and its rule changes together with the matching group's rule when HR adds a code. The codes are placeholders for the agency's own code list.

### Division AUs (Tier 3, created on demand)

| AU | Scope | Membership |
|---|---|---|
| `AU-IT-CyberOps` | IT / CyberOps | Dynamic: `(user.extensionAttribute6 -eq "IT-CYBEROPS")` |
| `AU-IT-InfraOps` | IT / Infrastructure | Dynamic: `(user.extensionAttribute6 -eq "IT-INFRAOPS")` |
| `AU-IT-AppDev` | IT / AppDev | Dynamic: `(user.extensionAttribute6 -eq "IT-APPDEV")` |
| `AU-Legal-GRC` | Legal / GRC | Dynamic: `(user.extensionAttribute6 -eq "LGL-GRC")` |

Division AUs read the division code the HR feed supplies. The program carries it in `extensionAttribute6`, a copy of `employeeOrgData.division` that rules can read; the slot is fixed in the [program attribute map](../b03-hr-identity/06-canonical-attribute-schema.md#program-attribute-map) in Book 03, HR-Driven Identity. The placeholder division codes carry their department's prefix, so each is unique across the agency; where an agency's division codes repeat across departments, add the department's organization codes to the rule with `-and`.

## Role assignment matrix

| Role | Assigned to | Scope | Tier |
|---|---|---|---|
| Global Reader | `IT-CyberOps-Users` | Tenant | 1 |
| Security Reader | `Legal-GRC-Users` | Tenant | 1 |
| Reports Reader | `Department-Executive-Users` | Tenant | 1 |
| User Administrator | `Finance-Admins` | `AU-Department-Finance` | 2 |
| Groups Administrator | `Finance-Admins` | `AU-Department-Finance` | 2 |
| User Administrator | `HR-Admins` | `AU-Department-HR` | 2 |
| User Administrator | `IT-Admins` | `AU-Department-IT` | 2 |
| Helpdesk Administrator | `IT-CyberOps-Admins` | `AU-IT-CyberOps` | 3 |
| Password Administrator | `IT-CyberOps-Admins` | `AU-IT-CyberOps` | 3 |
| Authentication Administrator | `IT-InfraOps-Admins` | `AU-IT-InfraOps` | 3 |

The `*-Admins` names are the descriptive form used in this chapter. [Book 04](../b04-access/04-privileged-roles-and-tiers.md) names the same role-holding groups with the program's privileged-group pattern, for example `PRV-T2-UserAdmin-<AU>` for the User Administrator rows, so the privilege tier shows in every review and alert. Book 04's names govern in the tenant, and Book 04 holds one group per role: where this table gives one group two roles, as with `Finance-Admins`, the tenant has one group for each, such as `PRV-T2-UserAdmin-Finance` and `PRV-T2-GroupsAdmin-Finance`.

Two corrections to the principals in this table:

- **The groups that hold roles must be role-assignable, and role-assignable groups can't be dynamic.** The earlier design derived the `*-Admins` groups from the `*-Users` groups by a dynamic rule. Entra ID doesn't allow that: a role-assignable group's membership type must be Assigned, the `isAssignableToRole` property can only be set at creation, nested groups aren't allowed, and a tenant can have at most 500 role-assignable groups.[^c05-role-groups] The workbook therefore recommends keeping the `*-Admins` groups assigned, populating them through an approval workflow, and making members eligible rather than permanently active through Privileged Identity Management, which supports eligible assignments scoped to an AU.[^c05-pim-scope]
- **Tier 1 assignees need the same treatment.** The `*-Users` groups in the Tier 1 rows are department populations. If they're dynamic, they can't hold a role. Assign Tier 1 roles to a separate assigned, role-assignable group for each reader population.

![How one scoped delegation is built from an HR attribute, an administrative unit, a role-assignable group, and a scoped role assignment.](../../images/diagrams/b02-identity/art/ch05-au-assignment.png){#fig-ch05-au-assignment fig-alt="A left-to-right flow. An orange card, the HR-sourced organization code in extensionAttribute10 on the user object, feeds a blue administrative unit card through an arrow labeled membership rule; the unit has a dynamic rule over users that matches Finance's organization codes in extensionAttribute10, and is restricted only if the population is sensitive. Separately, a blue role-assignable group card, Finance-Admins, with assigned membership that can't be dynamic and members eligible through PIM, points to a purple scoped role assignment card: User Administrator at scope slash administrativeUnits slash id. An arrow labeled scope runs from the role assignment to the administrative unit."}

::: {.callout-warning}
## Illustrative code
The PowerShell in this chapter is illustrative and hasn't been tested against a production tenant. Review it and run it first in a test tenant. The scope string `/administrativeUnits/<id>` grants management of the AU's members, not of the AU itself.[^c05-assign-roles]
:::

```powershell
# Illustrative: assign User Administrator to Finance-Admins over AU-Department-Finance
Connect-MgGraph -Scopes 'RoleManagement.ReadWrite.Directory', 'AdministrativeUnit.Read.All', 'Group.Read.All'

$au    = Get-MgDirectoryAdministrativeUnit -Filter "displayName eq 'AU-Department-Finance'"
$group = Get-MgGroup -Filter "displayName eq 'Finance-Admins'"
$role  = Get-MgRoleManagementDirectoryRoleDefinition -Filter "displayName eq 'User Administrator'"

New-MgRoleManagementDirectoryRoleAssignment `
    -DirectoryScopeId ('/administrativeUnits/' + $au.Id) `
    -PrincipalId $group.Id `
    -RoleDefinitionId $role.Id
```

## Restricted management: a per-AU decision

The program's matrix marked every AU as restricted management and called that non-negotiable, on the reasoning that restriction prevents privilege escalation because even a Global Administrator can't bypass AU-scoped delegation. The documented behavior is narrower. A Global Administrator can't edit a protected object directly, but can add or remove the AU's members and assign themselves a role over it; restriction makes that bypass deliberate and audited, not impossible.[^c05-rmau]

Applied to every AU, restriction also collides with the rest of this book. HR-driven provisioning relies on lifecycle workflows, access packages, access reviews, and PIM, and none of those can manage users or groups inside a restricted management AU.[^c05-rmau] An `AU-Enterprise` that is both restricted and dynamic over every HR-provisioned user would take the whole governed workforce out of Entra ID Governance and out of reach of every tenant-scoped administrator.

So this chapter treats restriction as a per-AU decision with a default of **no**:

| Use restricted management for | Don't use it for |
|---|---|
| Executive accounts and their devices | Broad department populations under HR-driven lifecycle |
| Break-glass and other high-value accounts that must not be reset by the help desk | `AU-Enterprise` |
| Security groups that gate sensitive applications | Groups governed by access packages, access reviews, or PIM for Groups |
| Populations with a legal or regional rule on who may administer them | Anything that needs Microsoft 365 or distribution groups as members |

Because the setting can't be changed after creation, decide it before the AU exists, and record the decision in the registry entry. The workbook recommends unrestricted as the default; restriction is chosen per AU where the table above calls for it.

## Delegation principles

Delegation defines who may perform which actions on which objects. In a modernized environment the scope comes from governed attributes, not from OUs. Five principles govern every row of the matrix:

| Principle | Implication |
|---|---|
| Least privilege | Each role is limited to the minimum actions required |
| Scoped by attribute | Scope is an attribute value or combination, not a manually maintained group |
| Time-bound where possible | Standing access is the exception; eligible assignments are the default |
| Recorded | Every delegation has an owner, a scope, and a review date |
| Separated | Requestor and approver are different people for high-privilege actions |

These map to the access control family of NIST SP 800-53 Revision 5, which federal systems are assessed against.[^c05-nist-80053] Review cadence follows the risk of the scope:

| Scope | Typical roles | Review cadence |
|---|---|---|
| Single department | Help desk, local administration | Quarterly |
| Division or region | Delegation Tier 3 operations | Quarterly |
| Privilege Tier 0 (T0) roles | Global, Privileged Role, Privileged Authentication, Security and Conditional Access Administrator | Monthly |
| Other privileged roles | Service administrators, such as Exchange, SharePoint, Intune and Application Administrator | Quarterly |
| Break-glass | Emergency only | Continuous monitoring |

These cadences are the program's design choice, not a Microsoft or NIST requirement. SP 800-53 leaves the frequency to the organization: AC-2(j) requires reviewing accounts "[Assignment: organization-defined frequency]", and AC-6(7) requires reviewing the privileges assigned to defined roles and classes of users at an organization-defined frequency and removing those no longer needed.[^c05-nist-80053][^c05-fedramp-ac] The program picks monthly for Tier 0 because those roles can grant every other role. The tiers and the per-tier reviewers are set in [Book 04, Appendix B](../b04-access/appendix-b-pim-role-settings.md#review-cadence-by-tier). Assignees never review only themselves ([Chapter 10](10-migrating-and-governing.md#access-reviews)).

Delegation stays auditable when the scope is a governed attribute and the assignment is recorded. Manual group membership as the only scope mechanism loses that.

## Drift detection

The registry and matrix are the desired state; the tenant is the actual state. Drift detection compares them on a schedule and classifies every difference.

| Drift type | Severity | Auto-fix ("Yes" means up to the class's ladder ceiling, [Book 13, Chapter 06](../b13-governance/06-the-drift-engine.md)) |
|---|---|---|
| AU membership drift: rule in the tenant differs from the registry | High | Yes: reapply the registry rule |
| AU rule processing paused | High | Yes: set processing back to `On` |
| Role assignment drift: an assignment not in the matrix | Critical | No: investigate |
| Restriction mismatch: the AU's restricted setting differs from its registry decision | Critical | No: the setting is immutable; create a correctly configured AU, move role assignments and members, then delete the old one |
| Orphaned AU: no role assignments | Low | No: flag |
| Missing AU: registry entry with no tenant AU | High | Yes: create it with the registry's restriction setting |
| Dynamic group used as a role principal | Critical | Not possible in Entra ID; flag any registry entry that assumes it |

![The delegation drift loop: the registry and matrix are compared with the tenant, and every difference is classified, corrected through governed change, and recorded.](../../images/diagrams/b02-identity/art/ch05-delegation-drift-loop.png){#fig-ch05-delegation-drift-loop fig-alt="Eight numbered steps in a loop. 1, the desired delegation model, set by a governed source. 2, observe the current state. 3, compare. 4, classify drift: a role assignment not in the matrix, an administrative unit rule that differs from the registry, paused rule processing, a restriction setting mismatch, or a unit that is missing or has no roles. 5, alert, with severity from critical to low. 6, remediate through governed change. 7, verify. 8, evidence, which updates the desired model."}

Two of these rows differ from the source design. "Unrestricted AU" was marked auto-fixable; it can't be, because the restricted setting can only be set at creation.[^c05-rmau] "Rule processing paused" is new: an AU's dynamic rule can be paused, and a paused rule leaves membership frozen while every other check passes.[^c05-update-au] Restricted management changes are recorded in the Entra audit log (adding a restricted AU, adding or removing members, and adding or removing role members scoped over it), which gives the drift engine an event stream to watch between scheduled comparisons.[^c05-rmau]

The scheduled comparison starts from a read of the tenant's actual state:

```powershell
# Illustrative, read-only: export AU state and AU-scoped role assignments for comparison
Connect-MgGraph -Scopes 'AdministrativeUnit.Read.All', 'RoleManagement.Read.Directory'

$aus = Get-MgDirectoryAdministrativeUnit -All -Property Id, DisplayName, IsMemberManagementRestricted, MembershipType, MembershipRule, MembershipRuleProcessingState

$state = foreach ($au in $aus) {
    $scoped = Get-MgDirectoryAdministrativeUnitScopedRoleMember -AdministrativeUnitId $au.Id -All
    [pscustomobject]@{
        DisplayName     = $au.DisplayName
        Restricted      = [bool]$au.IsMemberManagementRestricted
        MembershipType  = $au.MembershipType
        MembershipRule  = $au.MembershipRule
        RuleProcessing  = $au.MembershipRuleProcessingState
        RoleAssignments = $scoped.Count
    }
}

$state | Export-Csv -Path .\au-actual-state.csv -NoTypeInformation
```

[Chapter 10](10-migrating-and-governing.md) covers how drift findings feed remediation and evidence.

## Key takeaways

1. In Active Directory the OU tree was the delegation model. In Entra ID, scope has to be declared from governed attributes.
2. Administrative units can't nest, they limit management and not visibility, and only some roles can be scoped to one.
3. Groups that hold roles must be role-assignable, and a role-assignable group can't be dynamic.
4. Restricted management is a decision for each unit. It makes a Global Administrator's bypass deliberate and audited, not impossible.
5. Compare the registry and role matrix with the tenant on a schedule, and classify every difference.

::: {.callout-tip}
## Continue the book
[← Previous: Chapter 04 — The Hidden Migration Surface](04-the-hidden-migration-surface.md) · [Book index](index.md) · [Next: Chapter 06 — Who Owns the Migration →](06-who-owns-the-migration.md)

See the companion guide: [Attribute-Driven Migration from Active Directory to Microsoft Entra ID](../guides/attribute-driven-migration.md), one end-to-end path through this material.
:::

[^c05-au-overview]: Microsoft Learn, "Administrative units in Microsoft Entra ID," <https://learn.microsoft.com/entra/identity/role-based-access-control/administrative-units> (accessed Oct 20, 2026).
[^c05-assign-roles]: Microsoft Learn, "Assign Microsoft Entra roles," section "Assign roles with administrative unit scope," <https://learn.microsoft.com/entra/identity/role-based-access-control/admin-units-assign-roles> (accessed Oct 20, 2026).
[^c05-au-dynamic]: Microsoft Learn, "Manage users or devices for an administrative unit with rules for dynamic membership groups," <https://learn.microsoft.com/entra/identity/role-based-access-control/admin-units-members-dynamic> (accessed Oct 20, 2026).
[^c05-au-faq]: Microsoft Learn, "Microsoft Entra administrative units: Troubleshooting and FAQ," <https://learn.microsoft.com/entra/identity/role-based-access-control/admin-units-faq-troubleshoot> (accessed Oct 20, 2026).
[^c05-rmau]: Microsoft Learn, "Restricted management administrative units in Microsoft Entra ID," <https://learn.microsoft.com/entra/identity/role-based-access-control/admin-units-restricted-management> (accessed Oct 20, 2026).
[^c05-role-groups]: Microsoft Learn, "Use Microsoft Entra groups to manage role assignments," <https://learn.microsoft.com/entra/identity/role-based-access-control/groups-concept> (accessed Oct 20, 2026).
[^c05-pim-scope]: Microsoft Learn, "Assign Microsoft Entra roles in Privileged Identity Management," section "Assign a role with restricted scope," <https://learn.microsoft.com/entra/id-governance/privileged-identity-management/pim-how-to-add-role-to-user> (accessed Oct 20, 2026).
[^c05-nist-80053]: National Institute of Standards and Technology, SP 800-53 Rev. 5, *Security and Privacy Controls for Information Systems and Organizations*, September 2020 (updated December 10, 2020), <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> (accessed Oct 21, 2026).
[^c05-fedramp-ac]: FedRAMP, "Access Control" (NIST SP 800-53 Rev. 5 controls, catalog release 5.2.0), AC-2(j) and AC-6(7), <https://fedramp.gov/2026/reference/controls/access-control/> (accessed Oct 21, 2026).
[^c05-purview]: Microsoft Learn, "Administrative units in Microsoft Purview," <https://learn.microsoft.com/purview/purview-admin-units> (accessed Oct 20, 2026).
[^c05-update-au]: Microsoft Learn, "Update-MgDirectoryAdministrativeUnit," <https://learn.microsoft.com/powershell/module/microsoft.graph.identity.directorymanagement/update-mgdirectoryadministrativeunit?view=graph-powershell-1.0> (accessed Oct 20, 2026).
[^c05-gov-pairing]: Microsoft Learn, "Cloud feature availability for US Government customers," section "Microsoft 365 integration" ("Office 365 and Office 365 GCC are paired with Microsoft Entra ID in Azure"), <https://learn.microsoft.com/azure/security/fundamentals/feature-availability#microsoft-365-integration> (accessed Oct 29, 2026); Microsoft Learn, "Manage users or devices for an administrative unit with rules for dynamic membership groups," Prerequisites ("Global Azure cloud"), <https://learn.microsoft.com/entra/identity/role-based-access-control/admin-units-members-dynamic> (accessed Oct 29, 2026).
[^c05-ad-delegation]: Microsoft Learn, "Delegation of control in Active Directory Domain Services," <https://learn.microsoft.com/windows-server/identity/ad-ds/manage/delegation-control-wizard> (accessed Nov 9, 2026); Microsoft Learn, "Delegating Administration of Account OUs and Resource OUs," <https://learn.microsoft.com/windows-server/identity/ad-ds/plan/delegating-administration-of-account-ous-and-resource-ous> (accessed Nov 9, 2026); Microsoft Learn, "Delegating Administration of Default Containers and OUs," <https://learn.microsoft.com/windows-server/identity/ad-ds/plan/delegating-administration-of-default-containers-and-ous> (accessed Nov 9, 2026).
[^c05-admin-practices]: Microsoft Learn, "Securing privileged access for hybrid and cloud deployments in Microsoft Entra ID," Stage 2 ("Remove administrator access for those individuals and services that don't need it") and Stage 3, <https://learn.microsoft.com/entra/identity/role-based-access-control/security-planning> (accessed Nov 9, 2026).
[^c05-isolation]: Microsoft Learn, "Introduction to delegated administration and isolated environments," section "Administrative units for role management," <https://learn.microsoft.com/entra/architecture/secure-introduction> (accessed Nov 9, 2026); Microsoft Learn, "Secure resource isolation in a single tenant in Microsoft Entra ID," <https://learn.microsoft.com/entra/architecture/secure-single-tenant> (accessed Nov 9, 2026).
[^c05-au-members-add]: Microsoft Learn, "Add users, groups, or devices to an administrative unit," <https://learn.microsoft.com/entra/identity/role-based-access-control/admin-units-members-add> (accessed Nov 9, 2026).
[^c05-custom-perms]: Microsoft Learn, "User management permissions for Microsoft Entra custom roles," <https://learn.microsoft.com/entra/identity/role-based-access-control/custom-user-permissions> (accessed Nov 9, 2026); Microsoft Learn, "Group management permissions for Microsoft Entra custom roles," <https://learn.microsoft.com/entra/identity/role-based-access-control/custom-group-permissions> (accessed Nov 9, 2026); Microsoft Learn, "Device management permissions for Microsoft Entra custom roles," <https://learn.microsoft.com/entra/identity/role-based-access-control/custom-device-permissions> (accessed Nov 9, 2026).
[^c05-au-manage]: Microsoft Learn, "Create or delete administrative units," Prerequisites, <https://learn.microsoft.com/entra/identity/role-based-access-control/admin-units-manage> (accessed Nov 9, 2026).
[^c05-csa]: Microsoft Learn, "Add or deactivate custom security attribute definitions in Microsoft Entra ID" ("By default, Global Administrator and other administrator roles do not have permissions to read, define, or assign custom security attributes"), <https://learn.microsoft.com/entra/fundamentals/custom-security-attributes-add> (accessed Nov 9, 2026).
[^c05-azure-rbac]: Microsoft Learn, "Understand roles in Microsoft Entra ID" (Azure's role-based access control system for Azure resources is not the same as Microsoft Entra roles), <https://learn.microsoft.com/entra/identity/role-based-access-control/concept-understand-roles> (accessed Nov 9, 2026); Microsoft Learn, "Secure resource isolation in a single tenant in Microsoft Entra ID," section "Common usage" (Azure RBAC assignments for scoped administration of Azure resources), <https://learn.microsoft.com/entra/architecture/secure-single-tenant> (accessed Nov 9, 2026).
