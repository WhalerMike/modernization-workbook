---
title: "Chapter 05 — Owners, Sponsors and the AI Identity Lifecycle"
description: "Who is accountable for an AI identity and how its lifecycle runs: the owner, sponsor and manager relationships in Microsoft Entra Agent ID, the joiner, mover and leaver events applied to AI systems and agents (creation, sponsor change, reorganization, retirement and orphaned agents), expiring access and recertification with Entra ID Governance, release stage and GCC availability, and the workbook's recommended design where the agent features aren't available."
doc-type: workbook-chapter
audience: [Executive, Technical, Customer]
family: b17-ai-identity
book: B17
part: What
series-order: 5
status: baseline
lifecycle: active
tiers_adopted: []
lifecycle_review: 2027-04-01
---

# Chapter 05 — Owners, Sponsors and the AI Identity Lifecycle

*An AI agent has no hire date and no separation date, so its lifecycle has to hang from a person who does, and every event in that person's record has to reach the agent.*

::: {.callout-note}
## In this chapter
Why an AI identity needs an accountable human before it needs anything else, and what Microsoft Entra Agent ID provides for that: owners, sponsors and managers, what each can do, and what creation sets automatically. Then the lifecycle event by event (creation, sponsor change, reorganization, change of purpose, recertification, retirement and the orphaned agent), the Entra ID Governance features that carry each event, their release stage and their availability in GCC, and the workbook's recommended design for agents that can't use those features. [Chapter 06](06-credentials-and-least-privilege.md) covers credentials and access policy; this chapter covers who answers for the identity and when it ends.
:::

![The chapter on one page.](../../images/diagrams/b17-ai-identity/art/ch05-opening.png){#fig-ch05-opening fig-alt="Chapter overview. Owners, Sponsors and Lifecycle: People come from HR. Agents come from anywhere. So give each one a person. Part 1, Two people: Never the same one. A sponsor (Why it exists); An owner (How it works). Part 2, A start: With a record. Write down what it is for; Give it access that ends. Part 3, Changes: They will come. The sponsor moves; The office changes; Ask: still needed? Part 4, An end: For real. Turn it off; Keep the record; Then delete it. Lost agents: No sponsor; No owner; Nobody uses it. When its person leaves, someone must take over, or it goes too."}

A person's identity in the program begins with a record nobody in IT creates. Human resources hires someone, the hire is an effective-dated event, and provisioning turns it into an account; a transfer or a separation later does the same in reverse ([Book 03, Chapter 08](../b03-hr-identity/08-joiner-mover-leaver.md)). Nobody has to remember to disable a leaver, because the separation record causes the disablement.

AI identities have no such record. An agent is created when someone builds it, often in a tool designed to make that fast. When a user creates an agent in Copilot Studio, the agent gets an agent identity in the tenant and the creator is recorded as its sponsor.[^c05-what-agents] When the first agent in a Microsoft Foundry project is created, Foundry provisions a default agent identity blueprint and agent identity for the project, and agents in that project share the project's identity until one is published, at which point it gets its own.[^c05-gov-overview] Microsoft describes agents as being created dynamically through automation, user actions and orchestration, sometimes existing for minutes, sometimes created and destroyed thousands of times a day.[^c05-what-agents] None of those creation paths starts from an authoritative record of who needs the agent, for what, and until when.

That is the gap this chapter closes. The workbook's recommended position is that an AI identity's lifecycle is anchored in two things the identity program already governs: an accountable human whose own lifecycle is HR-driven, and an identity record that joins the identity to the inventory entry stating the system's purpose ([Chapter 03](03-the-inventory-as-an-identity-source.md)). Every lifecycle event for the agent is either a change to one of those two anchors or a scheduled check that they still hold.

![An AI identity's lifecycle runs from creation with a named sponsor through operation on expiring access, sponsor and organization changes, and recertification to retirement; an agent whose anchors fail becomes orphaned and is suspended.](../../images/diagrams/b17-ai-identity/art/ch05-agent-lifecycle.png){#fig-ch05-agent-lifecycle fig-alt="The Life of an AI Agent: It starts, it changes, and it ends. Step 1, Start: Name it, and name its sponsor. Step 2, Work: Access has an end date. Step 3, The sponsor leaves: Find a new one fast. Step 4, Ask again: Do we still need it? Step 5, End: Turn it off, then delete it. No sponsor? No owner? Not used? Turn it off now. Decide later. Deleted by mistake? You have 30 days to bring it back."}

## Three accountable relationships

Microsoft Entra Agent ID separates technical administration of an agent from business accountability for it, and records both on the agent's own directory objects.[^c05-key-concepts] It defines three relationships, which apply to agent identity blueprints, blueprint principals, agent identities and agents' user accounts, and which are separate from the administrative rights that directory roles such as Agent ID Administrator grant.[^c05-relationships] [Chapter 04](04-kinds-of-ai-identity.md) describes those objects; this chapter is about who is attached to them.

| | Owner | Sponsor | Manager |
|---|---|---|---|
| What it means | Technical administrator: setup, configuration, credentials | Business accountability: purpose, lifecycle decisions, access reviews, retention | The person the agent reports to in the organization's hierarchy |
| Required | Optional on every agent object | At least one on each agent identity and blueprint, set at creation; blueprint principals exempt at creation | Optional |
| Who can hold it | Users, including guests, and service principals; not groups | Users, including guests; dynamic membership groups and Microsoft 365 groups with assigned membership; not role-assignable groups or assigned security groups | Individual users |
| Limits | | Up to 100 sponsors, no more than 5 of them groups | |
| What it can do | Edit settings and authentication properties, manage credentials, add owners and sponsors, disable, re-enable, restore and hard-delete | Disable, soft-delete and change sponsors; request access packages for the agent; can't change application settings, re-enable or restore | Request access packages for the agent's user account; can't modify or delete the agent |

: Owner, sponsor and manager in Microsoft Entra Agent ID. Source: Microsoft Learn, administrative relationships.[^c05-relationships] {.striped .hover}

Two of those rows carry most of the governance weight. The sponsor is the accountable official, and Microsoft deliberately gives the role nondestructive power only: a sponsor can switch an agent off but can't switch it back on, so a sponsor who disables an agent by mistake has to ask an owner or administrator to recover it.[^c05-relationships][^c05-my-account] The owner holds the technical keys, including the credentials, which is why ownership is the more dangerous relationship to leave stale, exactly as it is for an ordinary application ([Book 04, Chapter 05](../b04-access/05-applications-and-workload-identities.md#ownership)).

An agent's user account, the optional user object an agent gets when it needs a mailbox or a user-only API, has its own, weaker sponsor relationship. Sponsors of an agent's user account can't modify it, are limited to five, and aren't required. Microsoft recommends keeping the agent identity's sponsor as the primary accountable party and, where a sponsor is set on the user account too, using the same user or group on both objects.[^c05-relationships]

### What creation sets automatically

Creation fills in accountability according to how the agent was created, and the defaults are worth knowing because they decide who the tenant believes is accountable when nobody chose.[^c05-relationships]

- **Delegated creation.** When a user creates an agent identity or blueprint through an application, that user becomes the sponsor unless other sponsors are named. If other sponsors are named, the creator isn't added.
- **Administrators aren't defaulted.** Users holding Agent ID administrator roles aren't made sponsors automatically, so that administrators don't accumulate accountability for individual agents.
- **App-only creation.** A service that creates agents without a user must name at least one user or supported group as sponsor.
- **Blueprint creators become owners.** The creator of a blueprint is automatically the owner of both the blueprint and its blueprint principal, and owners can create agent identities from their blueprint without any Agent ID role.[^c05-create-blueprint][^c05-creation-channels]

The consequence for a federal tenant is plain. Left to its defaults, the sponsor of most agents will be whoever happened to build them, which may be a developer, a contractor or a pilot user, and the owner of the blueprint will be the same person. Neither is necessarily the official who can answer for the system in the inventory.

![The person who builds an agent isn't always the one who answers for it.](../../images/diagrams/b17-ai-identity/art/ch05-the-builder-is-not-the-boss.png){#fig-ch05-the-builder-is-not-the-boss fig-alt="The Builder Is Not Always the Boss: Who does the system think is in charge? Step 1, Pat builds an agent: It takes ten minutes. Step 2, Now Pat is the sponsor: The system did that by itself. Step 3, Pat leaves: Now who answers for it? Choose the sponsor yourself, on day one: Add a small group too, so there is always someone. Pat and the ten minutes are made up."}

### The recommended rule: two named humans and a record {#the-programs-rule-two-named-humans-and-a-record}

The workbook's recommended design sets accountability explicitly at creation, the way [Book 03, Chapter 06](../b03-hr-identity/06-canonical-attribute-schema.md) sets a sponsor for a contractor.

1. **The sponsor is a federal employee mastered in HR**, normally the official named as accountable for the use case in the AI system's identity record or impact assessment. A contractor can build an agent, but can't be its only sponsor, for the same reason a contractor can't sponsor another contractor.
2. **A second sponsor is a dynamic group** built from the sponsoring office's organization attribute, so accountability survives one person's departure. Microsoft allows dynamic membership groups as sponsors and gives every member sponsor rights,[^c05-relationships][^c05-owners-sponsors-howto] so the group is kept small: the office's designated agent stewards, not the whole office.
3. **The technical owner is two named people**, as the [non-person identity guide](../guides/non-person-identity-implementation.md) requires for every non-person identity, and never the sponsor, so that the person who decides whether the agent should exist isn't also the person holding its credentials. The deployment service's identity may be listed as an additional owner for automated management, since Microsoft supports service principals as owners, but it doesn't replace the two people.[^c05-relationships]
4. **The identity record carries the agent identity's object ID, its blueprint, its sponsor and the inventory ID it joins to**, and the blueprint's `serviceManagementReference` points at that record.[^c05-blueprint-graph] The join runs from the directory toward the inventory, and sponsor names stay out of the published inventory file ([Chapter 03](03-the-inventory-as-an-identity-source.md)). An agent identity with no identity record, or a record whose sponsor differs from the directory's, is drift ([Chapter 07](07-monitoring-drift-and-shadow-ai.md)).
5. **Administrators sponsor nothing.** The Agent ID Administrator and AI Administrator roles manage agents; they don't answer for them.

![The agent identity carries three relationships: the owner holds the technical keys, the sponsor answers for the agent's purpose and lifecycle, and the manager places it in the organization; the identity record names the same sponsor.](../../images/diagrams/b17-ai-identity/art/ch05-who-answers.png){#fig-ch05-who-answers fig-alt="Who Answers for the Agent? Two different people, with two different jobs. The sponsor: Why does it exist?. Works for the government; Decides: keep it, or end it; Can turn it off, but not back on. The owner: How does it work?. Fixes it, and keeps its keys; Can be a contractor; Can turn it back on. Never the same person: One decides. The other holds the keys. The rule that the sponsor is a federal employee and not the owner is this workbook's recommendation."}

### Agents that aren't agent identities

Not every AI system will arrive as an agent identity. Earlier versions of Copilot Studio and Azure AI Foundry used standard application service principals for their agents, and those appear beside agent identities in the admin center without any agent-specific behavior.[^c05-agent-sps][^c05-migrate-cs] Microsoft now offers a self-service migration for some older Copilot Studio agents; check it before you rebuild an agent by hand.[^c05-migrate-cs] Many custom agents are still built on app registrations.[^c05-migrate-custom] Microsoft's own planning guidance tells developers not to register an app for an agent, because an identity created that way has no sponsor, no agent-specific audit entries and no blueprint-managed lifecycle, and Microsoft publishes migration guidance for custom app registrations and Copilot Studio agents.[^c05-plan-arch][^c05-whats-new]

Until those agents migrate, the program governs them as applications, with the ownership rules in [Book 04, Chapter 05](../b04-access/05-applications-and-workload-identities.md#ownership) and the orphan policy in [Book 04, Chapter 06](../b04-access/06-who-decides-access.md#ownership-changes-and-orphaned-apps): two named owners, `serviceManagementReference` pointing at the inventory record, and the sponsor recorded in that record because the directory has nowhere to put one. The sponsor's lifecycle then has to reach the agent through the program's own workflow, described under the mover event below.

## The lifecycle, event by event

The table maps the human lifecycle events onto an AI identity. The events and their triggers are the workbook's recommended design; the platform behavior in the right-hand column is Microsoft's.

| Event | What causes it | What happens to the AI identity | Platform support |
|---|---|---|---|
| **Creation** (joiner) | An approved inventory entry and a production handshake | Identity created from a governed blueprint with the program's sponsors and owner; access requested through access packages | Sponsor required at creation; access packages for agents[^c05-relationships][^c05-access-packages] |
| **Sponsor moves or leaves** (mover, leaver of the human) | The sponsor's HR transfer or separation record | Sponsorship transferred or reassigned; new sponsor confirms within a grace period | Lifecycle Workflows sponsor tasks and templates[^c05-sponsor-tasks][^c05-lcw-templates] |
| **Reorganization** | Organization attribute changes for the sponsoring office | Group sponsor membership re-derives; identity record re-placed | Dynamic membership groups as sponsors[^c05-relationships] |
| **Change of purpose** | A new or widened use case | Treated as a new request: new inventory entry, new approval, new access | Recommended design |
| **Recertification** | An access package assignment nearing its end date | Sponsor extends, which can trigger a new approval, or lets access expire | Expiry notifications to the sponsor[^c05-access-packages] |
| **Retirement** (leaver) | The use case ends, or recertification fails | Disable, then delete; restore only within the soft-delete window | Disable, soft delete, cascade cleanup[^c05-deletion] |
| **Orphaned** | No confirmed sponsor, no owner, no activity, or a deleted blueprint | Suspended (disabled) while the sponsoring office decides | Detected by the program's review; disable is native[^c05-best-practices] |

: The AI identity lifecycle. Events and triggers are recommended design; platform support from Microsoft Learn. {.striped .hover}

Run alongside every other non-person identity, with a read-only check at its gate, this lifecycle is [Step 6 of the non-person identity implementation guide](../guides/non-person-identity-implementation.md#step-6-run-the-lifecycle).

### Creation

Creation is the joiner event, and the workbook's recommended rule is that nothing is created in production that the inventory hasn't approved. Microsoft's own best practices point the same way: plan blueprints before deploying agents rather than creating ad hoc service principals, provision a unique identity for each agent instance so that one can be disabled without affecting others, assign a sponsor and an owner at creation, fill in description and tags, and use a production handshake in which an identity administrator confirms the blueprint, sponsor, consented permissions, Conditional Access coverage and group placement before an agent goes live.[^c05-best-practices]

Two creation defaults need a decision. The tenant setting **Users can create agent blueprints**, when set to Yes, lets any user create a blueprint and its principal; otherwise only the Agent ID Developer and Agent ID Administrator roles can.[^c05-create-blueprint] The workbook recommends No, the same choice it recommends for app registrations under CISA's MS.AAD.5.1v1 ([Chapter 06](06-credentials-and-least-privilege.md#admin-consent-and-the-scuba-consent-baseline)). And the shared Foundry project identity means that, until an agent is published, several agents can act under one identity;[^c05-gov-overview] the program treats an unpublished project as a development environment and doesn't connect its shared identity to production data.

Access at creation comes through access packages, not direct grants. An access package policy can be opened to agent identities (**For users, service principals, and agent identities in your directory**, then **All agents**), and the package can carry security group memberships, delegated and application API permissions for Microsoft Graph and other applications, and Microsoft Entra roles.[^c05-gov-overview] The agent identity can request a package itself, the sponsor or owner can request one on its behalf through the My Access portal, or an administrator can assign it directly; the request then goes to the package's approvers.[^c05-access-packages]

### When the sponsor moves or leaves

This is the event the AI identity program exists to catch. An agent doesn't leave; its sponsor does, and without a link between the two the agent keeps running with nobody accountable for it.

Microsoft describes the link directly: if a sponsor leaves the organization, sponsorship of their agent identities transfers to the sponsor's manager, so that a human remains accountable.[^c05-gov-overview] Lifecycle Workflows carries the event with three tasks, **Send email to manager about sponsorship changes**, **Send email to cosponsors about sponsor changes** and **Transfer agent identity sponsorships to manager**, all classed as mover and leaver tasks and available only in mover and leaver workflows.[^c05-sponsor-tasks] Two templates package them: **Transition agent sponsorships when a sponsor leaves** and **Transition agent sponsorships when a sponsor changes roles**.[^c05-lcw-templates] Microsoft announced sponsorship lifecycle management with Lifecycle Workflows as generally available in May 2026.[^c05-entra-whatsnew]

The workbook recommends those templates and adds two rules of its own.

- **The trigger is HR's, not IT's.** The sponsor's mover and leaver workflows are the same HR-driven workflows that run for every person ([Book 03, Chapter 08](../b03-hr-identity/08-joiner-mover-leaver.md)); the sponsorship tasks are added to them, not run as a separate process someone has to start.
- **A transfer is provisional until confirmed.** A manager who inherits sponsorship has a short grace period, set by the program at ten business days, to confirm the agent is still needed, nominate a successor or retire it. An unconfirmed transfer makes the agent orphaned. A manager who inherits a dozen agents from a departing developer is accountable in the directory but not yet in fact.

A mover is subtler than a leaver. A sponsor who changes roles still works for the agency and may still be the right sponsor, or may now sit in an office that has nothing to do with the agent. The role-change template notifies the manager and cosponsors;[^c05-lcw-templates] the workbook recommends requiring the sponsor's new manager or the sponsoring office to confirm or reassign within the same grace period.

### Reorganization

When offices merge or split, the human side re-derives from attributes ([Book 03](../b03-hr-identity/index.md)). Agents follow only if their accountability is attached to something that re-derives. That is why the program's second sponsor is a dynamic group built from the organization attribute: when the attribute changes, the stewards change with it. The identity record's organizational placement is re-checked in the same pass, and an agent whose sponsoring office no longer exists is treated as a sponsor leaver.

### Change of purpose

An agent that starts summarizing public guidance and is later connected to case records hasn't changed identity, but it has become a different use case. The program treats a widened purpose as a new request: a new or amended inventory entry ([Chapter 03](03-the-inventory-as-an-identity-source.md)), a new approval, and new access through a separate access package, never by widening an existing grant. The old package expires on its own schedule.

### Recertification: expiry is the review

For people, access reviews ask a reviewer to confirm what someone holds ([Book 04, Chapter 09](../b04-access/09-access-governance.md#access-reviews)). For agents, Microsoft's governance model puts the review into the assignment itself. When an agent identity holds an access package assignment with an end date and has a sponsor, the sponsor is notified as the date approaches and can either request an extension, if the policy allows one, or let the assignment expire. An extension request can trigger a new approval cycle. If the sponsor does nothing, the assignment expires on its end date and the agent loses the access.[^c05-access-packages]

That design inverts the default that makes human access reviews weak. A reviewer who ignores a human review often leaves access in place; a sponsor who ignores an agent's expiry removes it. The workbook's design relies on that. It recommends a maximum assignment duration by risk tier, so that an agent with write access to sensitive records comes up for decision more often than one that reads public data, and it never creates agent access packages without an end date. Microsoft separately recommends periodic access reviews that include agent identities, with sponsors attesting every six to twelve months that each agent is still needed and properly configured, and a quarterly review for agents with missing sponsors, outdated metadata or no recent activity.[^c05-best-practices] The workbook recommends the expiry cycle for access and the quarterly review for accountability.

One caution from Microsoft's planning guidance applies to agents given user accounts. It notes that governance processes built for people, such as joiner, mover and leaver workflows, access packages and access reviews, aren't designed for agent lifecycle patterns and can wrongly remove an agent's access when the agent runs as an ordinary user.[^c05-plan-arch] Agents' user accounts are their own object type for that reason, and the program scopes its human workflows so they don't select them.

### Retirement

Retirement is the leaver event, and Microsoft gives it two steps that the workbook recommends keeping separate. **Disable** stops the blueprint principal or agent identities from authenticating but leaves every object in place; it is the right action to stop activity, investigate, or decommission gradually. **Delete** removes the object and, for a blueprint or blueprint principal, triggers a cascade that soft-deletes every child agent identity and agent's user account.[^c05-deletion]

The details matter for a records-conscious agency:[^c05-deletion][^c05-delete-howto]

- **Soft-deleted objects are restorable for 30 days**, then permanently deleted. Restoring a blueprint principal before the background cleanup runs leaves its children untouched; after the cleanup, each child has to be restored individually.
- **The cascade isn't immediate.** It runs asynchronously, possibly hours or days after the blueprint is deleted, and each child deletion appears as its own audit entry with the actor shown as an application named **Delete Agent Identities Task**.
- **Deleted objects still count.** Soft-deleted and orphaned objects count toward directory quota until permanently deleted, including the limit of 250 agent identities per blueprint when using app-only permissions.

The program's retirement sequence is therefore: disable, record the decision and the sponsor's attestation in the identity record, let the expiring access packages lapse or remove them, wait the agreed observation period, then delete. Audit and sign-in records, not the directory object, carry the evidence afterward, just as they do for a deleted person's account ([Book 03, Chapter 08](../b03-hr-identity/08-joiner-mover-leaver.md#deletion)).

### The orphaned agent

An orphaned agent is one whose anchors have failed. The program classifies an agent identity as orphaned when any of these is true:

- no sponsor has confirmed it within the grace period after a transfer;
- it has no owner and no owning service;
- it has shown no sign-in activity over the program's inactivity window;
- its inventory record has been closed or never existed;
- its blueprint has been deleted, which leaves children that can't authenticate but remain in the directory until they're permanently deleted.[^c05-deletion]

The response mirrors the orphaned-application policy in [Book 04, Chapter 06](../b04-access/06-who-decides-access.md#ownership-changes-and-orphaned-apps), shortened because an agent can act: once the identity governance officer confirms the finding, a person disables the agent rather than waiting 30 days (disabling is never automatic, [Chapter 07](07-monitoring-drift-and-shadow-ai.md)), the sponsoring office has 30 days to name a sponsor or retire it, and the finding stays open until one or the other happens. Disabling is the safe suspension because it stops tokens while keeping configuration, and the admin center can disable many agent identities at once from the **All agent identities** page.[^c05-manage-admin] Detection of orphans is a monitoring task covered in [Chapter 07](07-monitoring-drift-and-shadow-ai.md).

### Putting the lifecycle in place {#b17-05-putting-the-lifecycle-in-place}

Turning the lifecycle on changes what happens to agents already running: blueprint creation closes to ordinary users, access moves to expiring packages, and orphaned agents are disabled. Those steps follow the workbook's implementation conventions ([Book 00, Appendix D](../b00-orientation/appendix-d-control-states-and-evidence.md)). The control states, evidence checklist and assessment mapping for the lifecycle are carried once, per agent, in [Chapter 06](06-credentials-and-least-privilege.md#agent-credential-controls) (its **Lifecycle** row); this section adds the rollout.

**Authority:** Microsoft-recommended for a sponsor and owner at creation, the production handshake, expiring access and periodic sponsor attestation (the best-practices page cited above, read Oct 22, 2026). Risk-based recommended, the workbook's position: the two-human rule, the ten-day grace period and disabling a confirmed orphan without waiting.
**Applies:** License-dependent: the agent rows of the governance features need Microsoft Agent 365 or Microsoft 365 E7 ([below](#release-stage-and-government-cloud-availability)). Environment-dependent: the agent features are partly available in GCC; where one isn't, [the fallback below](#where-the-agent-features-arent-available) applies.

| How-template step | Where this chapter covers it, or what it adds |
|---|---|
| Prerequisites | The licenses and cloud status in [the table below](#release-stage-and-government-cloud-availability); HR-driven mover and leaver workflows for people ([Book 03, Chapter 08](../b03-hr-identity/08-joiner-mover-leaver.md)); an identity record per agent |
| Pilot | One sponsoring office's agents, with its stewards' dynamic group as second sponsor |
| Report-only or audit phase | [The read-only check below](#a-read-only-check-to-start-from) lists agents with no owner, and the sponsor check lists those with no sponsor; the sponsorship workflow tasks run on demand for a test sponsor before they're scheduled. Nothing is disabled in this phase |
| Enforcement | **Users can create agent blueprints** set to No; access through expiring packages only; confirmed orphans disabled. Rings below |
| Rollback | Set the blueprint-creation setting back to Yes for a stated period; re-enable a disabled agent with the same call that disabled it (an owner or Agent ID Administrator, not the sponsor), in minutes ([Chapter 06's kill switch](06-credentials-and-least-privilege.md#the-kill-switch)) |
| Exclusions | Agents' user accounts are kept out of the human workflows' scope ([Recertification](#recertification-expiry-is-the-review)); an agent that must keep running without a confirmed sponsor is an exception the authorizing official accepts, with an expiry. Emergency access accounts aren't affected |
| Telemetry | Audit entries for sponsor changes, access package assignments, disables and the cascade deletes ([Retirement](#retirement)); Lifecycle Workflows run history |
| Evidence | Chapter 06's checklist, with the sponsor attestations and the orphan findings and their closures added |
| Day-two ownership | The identity governance office runs the sponsor workflows and the quarterly accountability review ([What the program asks of each party](#what-the-program-asks-of-each-party)); drift is an agent with no confirmed sponsor, an access package with no end date, or a record that disagrees with the directory |

**Change safety**

| Ring | Scope | Exit criteria |
|---|---|---|
| 0 | Development agents and a test sponsor | The sponsorship tasks transfer and notify as designed; a disable and re-enable complete |
| 1 | One sponsoring office's production agents | Every agent has a confirmed sponsor, an identity record and expiring access |
| 2 | The remaining offices, a few at a time | The same, office by office |
| 3 | Blueprint creation closed to ordinary users; orphan disables run on confirmation | No new blueprint created outside the two roles; every orphan finding either disabled or accepted |

- **Emergency access:** not affected; no human sign-in control changes.
- **Change window:** before each disable, the sponsoring office is told and the agent's owner is on hand, because Microsoft warns that disabling can make running agents fail ([Chapter 06](06-credentials-and-least-privilege.md#the-kill-switch)).
- **Backout triggers:** a business process that stops because an agent was disabled or its access expired before its sponsor confirmed it.
- **Post-change validation:** the read-only check and the sponsor check rerun after each ring, with the counts recorded.

## A read-only check to start from

::: {.callout-warning}
## Illustrative and read-only
The script below is illustrative and hasn't been tested against a production tenant. It changes nothing. It lists agent identities with their enabled state, creation date, blueprint and owners, and flags those with no owner. Review it before running. It calls the Microsoft Graph v1.0 list operation for agent identities, whose least-privileged permission is `AgentIdentity.Read.All`; a nonowner running it delegated needs the Agent ID Administrator role.[^c05-list-api] Listing an agent identity's sponsors currently requires the application permission `AgentIdentity.ReadWrite.All` and isn't supported delegated,[^c05-list-sponsors] so the program runs the sponsor check from its governance service identity, not from a person's session.
:::

```powershell
# Federal Modernization Program: read-only list of agent identities and owners.
# Requires the Microsoft Graph PowerShell SDK. Changes nothing.
Connect-MgGraph -Scopes 'AgentIdentity.Read.All' -NoWelcome

$uri = 'https://graph.microsoft.com/v1.0/servicePrincipals/microsoft.graph.agentIdentity' +
       '?$select=id,displayName,accountEnabled,createdDateTime,agentIdentityBlueprintId' +
       '&$expand=owners($select=id)'

$agents = @()
while ($uri) {
    $page   = Invoke-MgGraphRequest -Method GET -Uri $uri
    $agents += $page.value
    $uri    = $page.'@odata.nextLink'
}

$agents | ForEach-Object {
    [pscustomobject]@{
        DisplayName = $_.displayName
        Enabled     = $_.accountEnabled
        Created     = $_.createdDateTime
        BlueprintId = $_.agentIdentityBlueprintId
        OwnerCount  = @($_.owners).Count
        NoOwner     = (@($_.owners).Count -eq 0)
    }
} | Sort-Object NoOwner, DisplayName -Descending | Format-Table -AutoSize
```

## Release stage and GCC availability {#release-stage-and-government-cloud-availability}

[Chapter 04](04-kinds-of-ai-identity.md#release-stage-licensing-and-government-clouds) sets out the general picture for Microsoft Entra Agent ID: the platform generally available since April 2026, a documented partial subset in GCC, and Agent 365's FedRAMP High authorization still pending. The table below covers only the lifecycle features this chapter relies on, as published on October 22, 2026.

| Capability | Release stage | License | GCC |
|---|---|---|---|
| Access packages for agents, including sponsor and owner requests on the agent's behalf | Documented without a preview label | Microsoft 365 E7, or Agent 365 with Entra ID P1 or Microsoft 365 E3[^c05-gov-overview][^c05-licensing] | Available[^c05-a365-sd] |
| Sponsor lifecycle workflow tasks and templates | Generally available (May 2026)[^c05-entra-whatsnew] | Microsoft 365 E7, or Agent 365 with Entra ID P1 or Microsoft 365 E3[^c05-sponsor-tasks] | Available[^c05-a365-sd] |
| Manage agents in My Account for sponsors and owners[^c05-my-account] | Announced as preview in November 2025; no general-availability announcement found[^c05-entra-archive] | Not stated separately | Not published |
| Entra ID Governance for people (Lifecycle Workflows, access reviews, entitlement management) | Generally available | Entra ID Governance | Available[^c05-licensing] |

: Lifecycle features for AI identities by release stage and GCC availability. "Not published" means Microsoft's documentation states no availability. {.striped .hover}

One point is specific to the lifecycle. **Governance of people doesn't license governance of agents.** Entra ID Governance for Government is available in GCC,[^c05-licensing] but the agent-specific rows in Microsoft's governance licensing table (agents in access packages, owners and sponsors requesting for agents, agent sponsors as approvers, Lifecycle Workflows agent sponsorship tasks) are marked for Microsoft Agent 365 and Microsoft 365 E7, not for Entra ID Governance.[^c05-licensing] A tenant fully licensed for governance of people has no governance of agents until it also licenses Agent 365.

### Where the agent features aren't available

Where an agent feature isn't available in GCC, and for agents built on ordinary service principals anywhere, the program runs the same lifecycle with the tools it already has. Each agent is an application with two named owners and a `serviceManagementReference` pointing at the identity record, which also names the sponsor ([Book 04, Chapter 05](../b04-access/05-applications-and-workload-identities.md#ownership)). Access is granted through access packages whose policies admit service principals; Microsoft notes that agents not using agent identities need a policy option of **All Service principals**,[^c05-gov-overview] and lists agents and service principals in access packages under the Agent 365 and E7 columns,[^c05-licensing] so this path also depends on licensing the agency must confirm. Where it isn't available, the program grants access directly with an end date recorded in the inventory and a scheduled removal. The sponsor's HR leaver and mover workflows include a custom task extension that opens a ticket for each agent the departing person sponsors, which is the program's substitute for the native sponsorship tasks; Lifecycle Workflows supports custom extensions under Entra ID Governance.[^c05-licensing] The orphan rules above apply unchanged.

## What the program asks of each party

| Party | Responsibility in the AI identity lifecycle |
|---|---|
| Sponsor | Answers for purpose and retention; confirms or declines every extension; retires the agent when the use case ends; confirms within the grace period after inheriting sponsorship |
| Technical owner | Manages configuration and credentials ([Chapter 06](06-credentials-and-least-privilege.md)); restores on the sponsor's request; never sponsors the same agent |
| Identity governance office | Runs the production handshake, the sponsor workflows and the quarterly accountability review; holds interim ownership of orphans |
| HR | Owns the sponsor's own joiner, mover and leaver events, which drive the agent's |
| Authorizing official | Accepts the residual risk of agents running where native lifecycle features aren't available |

: Lifecycle duties for an AI identity. Recommended design. Decision rights in general are set in [Chapter 08](08-who-owns-ai-identity.md). {.striped .hover}

## Honest limits

1. **The features are young.** The Agent ID platform reached general availability in April 2026 and the sponsor workflows in May 2026;[^c05-entra-whatsnew] behavior and licensing are still changing, and the table above should be re-checked before each phase gate.
2. **Transfer to a manager isn't accountability.** The platform guarantees a human is named; only the confirmation step makes that human accountable in fact.
3. **Expiry needs an end date.** The recertification model works only for access granted through packages with end dates. Direct grants, inherited blueprint permissions and consents made outside the packages don't expire, and [Chapter 06](06-credentials-and-least-privilege.md) treats them as exceptions.
4. **Ephemeral agents strain the record.** An agent that exists for minutes can't have a meaningful inventory entry of its own. The program records the blueprint and its sponsor as the governed unit for such agents and requires the blueprint, not each instance, to carry the use case.
5. **GCC lags commercial.** Until Microsoft publishes GCC availability for an agent feature, agencies run that part of the lifecycle on application objects and a ticket, which is weaker and should be stated as such in the authorization package.

## Key takeaways

1. An AI agent has no hire or separation date, so its lifecycle has to hang from a person who does.
2. Separate the technical owner from the sponsor who answers for the agent's purpose.
3. When a sponsor moves or leaves, that event has to reach the agent.
4. The platform features are new and still changing, so check them before relying on them.

::: {.callout-tip}
## Continue the book
[← Previous: Chapter 04 — Kinds of AI Identity: Workloads, Agents and Delegated Access](04-kinds-of-ai-identity.md) · [Book index](index.md) · [Next: Chapter 06 — Credentials, Least Privilege and Access Policy for AI →](06-credentials-and-least-privilege.md)
:::

[^c05-what-agents]: Microsoft Learn, "What are agent identities," Agent identities versus application identities and Agent identities in practice, <https://learn.microsoft.com/entra/agent-id/what-are-agent-identities> (accessed Oct 22, 2026).
[^c05-key-concepts]: Microsoft Learn, "Microsoft Entra Agent ID key concepts," section "Agent owners, sponsors, and managers," <https://learn.microsoft.com/entra/agent-id/key-concepts> (accessed Nov 9, 2026).
[^c05-gov-overview]: Microsoft Learn, "Governing agent identities," sections Agent identities in other Microsoft products and portals, Assigning access to agent identities and Agent identities sponsor administration, <https://learn.microsoft.com/entra/id-governance/agent-id-governance-overview> (accessed Oct 22, 2026).
[^c05-relationships]: Microsoft Learn, "Administrative relationships in Microsoft Entra Agent ID (Owners, sponsors, and managers)," <https://learn.microsoft.com/entra/agent-id/agent-owners-sponsors-managers> (accessed Oct 22, 2026).
[^c05-owners-sponsors-howto]: Microsoft Learn, "Add and manage owners and sponsors for agent identities and blueprints," including the note on dynamic membership groups as sponsors, <https://learn.microsoft.com/entra/agent-id/manage-owners-sponsors-agents> (accessed Nov 9, 2026).
[^c05-my-account]: Microsoft Learn, "Manage Agents in end user experience," sections "Manage agents as an agent identity owner or sponsor" and "Enable or disable an agent" (sponsors can't re-enable agents), <https://learn.microsoft.com/entra/agent-id/manage-agent-identities-end-user> (accessed Nov 9, 2026).
[^c05-creation-channels]: Microsoft Learn, "How are agent identities created?," section "Microsoft Entra admin center, Microsoft Graph, and CLI tools" (blueprint owners create agent identities with no Agent ID role), <https://learn.microsoft.com/entra/agent-id/agent-id-creation-channels> (accessed Nov 9, 2026).
[^c05-create-blueprint]: Microsoft Learn, "Create an agent identity blueprint," Prerequisites and admin center steps, <https://learn.microsoft.com/entra/agent-id/create-blueprint> (accessed Oct 22, 2026).
[^c05-blueprint-graph]: Microsoft Learn, "agentIdentityBlueprint resource type" (Microsoft Graph v1.0), property `serviceManagementReference`, <https://learn.microsoft.com/graph/api/resources/agentidentityblueprint?view=graph-rest-1.0> (accessed Oct 22, 2026).
[^c05-agent-sps]: Microsoft Learn, "Agent identities, service principals, and applications," Agents built using application service principals, <https://learn.microsoft.com/entra/agent-id/agent-service-principals> (accessed Oct 22, 2026).
[^c05-migrate-cs]: Microsoft Learn, "Recreate Copilot Studio agents in Microsoft Entra Agent ID," introduction (legacy Copilot Studio service principals treated as standard applications; review the platform's migration options before manual recreation), <https://learn.microsoft.com/entra/agent-id/migrate-copilot-studio-agents-to-agent-id> (accessed Jan 2, 2027).
[^c05-migrate-custom]: Microsoft Learn, "Migrate custom app registrations to Agent ID," introduction, <https://learn.microsoft.com/entra/agent-id/migrate-custom-app-registrations-to-agent-id> (accessed Nov 9, 2026).
[^c05-plan-arch]: Microsoft Learn, "Plan your agent identity architecture," Step 1: Choose an identity type, <https://learn.microsoft.com/entra/agent-id/how-to-plan-agent-identity-architecture> (accessed Oct 22, 2026).
[^c05-whats-new]: Microsoft Learn, "What's new in Microsoft Entra Agent ID," <https://learn.microsoft.com/entra/agent-id/whats-new-agent-id> (accessed Oct 22, 2026).
[^c05-access-packages]: Microsoft Learn, "Access packages for agent identities," Access request and approval process and Access assignment lifecycle, <https://learn.microsoft.com/entra/agent-id/agent-access-packages> (accessed Oct 22, 2026).
[^c05-sponsor-tasks]: Microsoft Learn, "Agent identity sponsor tasks in Lifecycle Workflows," <https://learn.microsoft.com/entra/id-governance/agent-sponsor-tasks> (accessed Oct 22, 2026).
[^c05-lcw-templates]: Microsoft Learn, "Lifecycle Workflows templates and categories," <https://learn.microsoft.com/entra/id-governance/lifecycle-workflow-templates> (accessed Oct 22, 2026).
[^c05-deletion]: Microsoft Learn, "Agent identity deletion," <https://learn.microsoft.com/entra/agent-id/concept-agent-identity-deletion> (accessed Oct 22, 2026).
[^c05-delete-howto]: Microsoft Learn, "How to delete and restore agent identity objects," sections "Delete a blueprint," "Restore child agent identities" and "Permanently delete agent identity objects," <https://learn.microsoft.com/entra/agent-id/howto-delete-agent-identity> (accessed Nov 9, 2026).
[^c05-best-practices]: Microsoft Learn, "Best practices for Microsoft Entra Agent ID," sections Design agent identity blueprints, Govern the agent lifecycle and Coordinate development and IT workflows, <https://learn.microsoft.com/entra/agent-id/best-practices-agent-id> (accessed Oct 22, 2026).
[^c05-entra-whatsnew]: Microsoft Learn, "Microsoft Entra releases and announcements," April 2026 (General Availability, Microsoft Entra Agent ID platform) and May 2026 (General Availability, Manage Agent ID sponsorship lifecycle with Lifecycle Workflows), <https://learn.microsoft.com/entra/fundamentals/whats-new> (accessed Oct 22, 2026).
[^c05-entra-archive]: Microsoft Learn, "Archive for Microsoft Entra releases and announcements," November 2025, Public Preview: End user experience for managing agent identities, <https://learn.microsoft.com/entra/fundamentals/whats-new-archive> (accessed Oct 22, 2026).
[^c05-manage-admin]: Microsoft Learn, "Manage agent identities in your organization," Automate agent management at scale, <https://learn.microsoft.com/entra/agent-id/manage-agent-identities-admin> (accessed Oct 22, 2026).
[^c05-list-api]: Microsoft Learn, "List agentIdentity objects" (Microsoft Graph v1.0), Permissions and HTTP request, <https://learn.microsoft.com/graph/api/agentidentity-list?view=graph-rest-1.0> (accessed Oct 22, 2026).
[^c05-list-sponsors]: Microsoft Learn, "List agentIdentity sponsors" (Microsoft Graph v1.0), Permissions, <https://learn.microsoft.com/graph/api/agentidentity-list-sponsors?view=graph-rest-1.0> (accessed Oct 22, 2026).
[^c05-a365-sd]: Microsoft Learn, "Microsoft Agent 365" service description, Feature availability (including the GCC Availability column and the FedRAMP High note), <https://learn.microsoft.com/office365/servicedescriptions/microsoft-agent-365/microsoft-agent-365> (accessed Oct 22, 2026).
[^c05-licensing]: Microsoft Learn, "Microsoft Entra ID Governance licensing fundamentals," Types of licenses and the feature-by-license table, <https://learn.microsoft.com/entra/id-governance/licensing-fundamentals> (accessed Oct 22, 2026).
