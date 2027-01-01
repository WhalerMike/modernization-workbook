---
title: "Non-Person Identity: An Implementation Guide"
description: "A step-by-step guide to governing service accounts and workload identities in the non-person identity track: inventory AD service accounts, MSAs and gMSAs, app registrations and service principals, managed identities, federated credentials and AI agent identities, each joined to an owner and sponsor in the system inventory or CMDB; decide each one's target (retire, gMSA, managed identity, certificate or federated credential); enforce credential rules with application management policies and a vault; cut privilege across Graph permissions, directory roles, Azure RBAC and Conditional Access for workload identities; run the lifecycle from owner change to disable-then-delete; and produce the evidence for AC-2, AC-6(5), IA-4, IA-5, IA-9, AU and the SCuBA application policies. Every gate names the validation kit check that proves it."
doc-type: workbook-guide
audience: [Technical, Customer]
family: guides
status: baseline
lifecycle: active
tiers_adopted: []
lifecycle_review: 2027-04-01
review-status: approved
reviewed-sha256: 546944da299ba3f0c2efc320a26b7ec75515f5e9d0b84381f6cb6c9ea088abec
last-reviewed: 2027-01-01
---
# Non-Person Identity: An Implementation Guide

*A person leaves and HR tells you; a service account's owner leaves and nothing tells you, so this track has to build the record that HR provides for everyone else.*

::: {.callout-tip}
## Which guide?
The Non-Person Identity track has four guides. [*Non-Person Identity: An Implementation Guide*](non-person-identity-implementation.md) runs the whole track as gates G1 to G6, for every non-person identity: AD service accounts, app registrations, managed identities, AI agents, and the workload identities in AWS GovCloud (US) and OCI, with the tenant's credential and privilege rules. [*Service Accounts: From User Accounts to gMSAs to Microsoft Entra Workload Identities*](service-account-migration.md) is part of the same track: the detail under the implementation guide's Steps 2 and 5, one account at a time, with the kinds compared, SPNs, the decision path, the managed service account standard, CyberArk's part and each migration by hand. Run the track and its gates from the first guide; migrate or standardize one account with the second. The gate checklist is the implementation guide's; the service accounts guide's checklist is the per-account one. The third, [*Non-Person Identity: Zero Trust, SASE and Other Clouds*](non-person-identity-zero-trust-sase.md), is the *why*: what keeping a service account costs in Zero Trust and SASE terms, workload by workload and cloud by cloud, and which certificates each move adds or removes. The fourth, [*Requesting a Managed Service Account*](msa-request-pack.md), is the request pack: the forms, a checker that runs the standard's request check before submission, and the tags every account carries to Entra.
:::

::: {.callout-note}
## In this guide
The non-person identity track of the [Attribute-Driven Migration guide](attribute-driven-migration.md#non-person-identity-track), as steps you can run. Prerequisites: roles, licenses and the system inventory as the source of truth. Then six gated steps: inventory every service account and workload identity and give each an owner and a sponsor; decide each one's target; set the credential rules; cut privilege; convert with a parallel run; and run the lifecycle through owner changes, orphans, reviews and decommissioning. Then SQL Server's service and application principals, AI agents, the dangers and how to avoid them, the evidence an assessor reads, rollback and a checklist. Every gate ends with a **Validate** step that names the read-only validation kit check (`VK-NPI-nn`) that proves it.
:::

![The guide on one page.](../../images/diagrams/guides/art/npi-impl-opening.png){#fig-npi-impl-opening fig-alt="Chapter overview. Non-Person Identity, Step by Step: Service accounts, apps and AI agents. None of them is a person, and each needs someone who answers for it. Part 1, Find them: Gates 1 and 2. List each one; Name two owners and a sponsor; Decide where it goes. Part 2, Set the rules: Gates 3 and 4. No new passwords for apps; Short-lived certificates; Take away extra access. Part 3, Move them: Gate 5. Run old and new together (For 30 days); Then turn off the old one. Part 4, Keep it clean: Gate 6. An owner leaves? Name a new one; No owner? Turn it off; Check each week. At each gate: A check that only looks (It changes nothing); Proof goes in the file (For the assessor); A way back (Turn off first. Delete much later.). If nobody owns it, nobody will notice when it breaks, or when it is stolen."}

## Watch or download

A two-part narrated deck series follows this guide at the level of its gates: for each gate, what done means, the steps, the commands from the developer workbook's first lab with the kit's real output, the federal requirement and evidence, government-cloud availability and rollback. Each part has a deck for presenting live, a narrated self-running deck with captions, a video and its narration script.

| Part | Gates | Deck and video | Narration script |
|---|---|---|---|
| Part 1: inventory, decisions and credential rules (about 17 minutes) | G1–G3 | [Deck](https://github.com/WhalerMike/modernization-workbook/tree/main/presentations/non-person-identity-implementation-part-1) (the deck files come with the next edition) · [▶ Watch](../../presentations/watch.html?v=Non_Person_Identity_Implementation_Part_1_Narrated) (about 17 min, captions) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/Non_Person_Identity_Implementation_Part_1_Narrated.mp4) | [Script](https://github.com/WhalerMike/modernization-workbook/blob/main/presentations/non-person-identity-implementation-part-1/Non_Person_Identity_Implementation_Part_1_Narration_Script.md) · [Captions](https://github.com/WhalerMike/modernization-workbook/blob/main/presentations/non-person-identity-implementation-part-1/Non_Person_Identity_Implementation_Part_1_Narrated.vtt) |
| Part 2: privilege, conversion and lifecycle (about 17 minutes) | G4–G6 | [Deck](https://github.com/WhalerMike/modernization-workbook/tree/main/presentations/non-person-identity-implementation-part-2) (the deck files come with the next edition) · [▶ Watch](../../presentations/watch.html?v=Non_Person_Identity_Implementation_Part_2_Narrated) (about 17 min, captions) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/Non_Person_Identity_Implementation_Part_2_Narrated.mp4) | [Script](https://github.com/WhalerMike/modernization-workbook/blob/main/presentations/non-person-identity-implementation-part-2/Non_Person_Identity_Implementation_Part_2_Narration_Script.md) · [Captions](https://github.com/WhalerMike/modernization-workbook/blob/main/presentations/non-person-identity-implementation-part-2/Non_Person_Identity_Implementation_Part_2_Narrated.vtt) |

: The implementation deck series {.striped .hover}

The [Presentations](../../presentations/index.md#implementation-non-person-identity-part-1) page lists them with the other decks.

## How to read this guide

This guide is the working layer under [Book 02, Chapters 09](../b02-identity/09-building-the-entra-target.md#modernizing-service-accounts) and [10](../b02-identity/10-migrating-and-governing.md#phase-4-service-account-modernization) (service accounts), [Book 04, Chapters 05](../b04-access/05-applications-and-workload-identities.md) and [06](../b04-access/06-who-decides-access.md) (applications and workload identities), [Book 17](../b17-ai-identity/index.md) (AI) and [Book 06](../b06-data-platform/index.md) (SQL Server). The chapters hold the depth; this guide gives the order of work, the gates and the checks. To learn the gates in order, with a fixture lab and a knowledge check for each, use the [learning path](../../training/non-person-identity/index.md).

Facts come from the linked chapters, which rely on their own verification logs. Facts the chapters don't carry were checked against Microsoft Learn on October 29, 2026, and are footnoted; the [verification log](https://github.com/WhalerMike/modernization-workbook/blob/main/docs/books/guides/_verification/non-person-identity-implementation.md) lists them. Statements marked *(design guidance)* are the program's recommendations. Preview features carry their stage. The audience is a civilian agency at FedRAMP Moderate, usually in Microsoft 365 GCC, where Entra ID runs in Microsoft's commercial cloud ([Book 14, Chapter 03](../b14-compliance/03-the-baseline-and-the-crosswalk.md#two-facts-not-one)).

**The validation kit.** Each gate cites checks by ID. They're read-only: they read Microsoft Graph, Azure Resource Graph or an export, and report. None of them changes the tenant or the forest.

| ID | What it reports |
|---|---|
| VK-NPI-01 | Service principals and app registrations with no owner, or fewer than two |
| VK-NPI-02 | Secrets and certificates expiring within N days, and those valid longer than the policy maximum |
| VK-NPI-03 | Apps using client secrets where a certificate or federated credential is possible |
| VK-NPI-04 | Single-tenant service principals not covered by Conditional Access for workload identities |
| VK-NPI-05 | Service principals with high-privilege Graph app roles or directory roles |
| VK-NPI-06 | AD service accounts: password never expires, old passwords, SPNs, not a gMSA. Managed service accounts against the [standard's settings](msa-request-pack.md#msa-standard-settings): findings for a gMSA whose retrievers aren't exactly one `DL-gMSA-<app>-Hosts` group, for encryption types other than AES256 only, and for direct membership of a privileged group; warnings for a name that isn't `gmsa-<app>` or `dmsa-<app>` or is over 15 characters, a password interval other than 30 days, and an account outside the configured service-account OU (only when one is configured). Outbound-only isn't checked: Learn names no attribute that records it. From a fixture or an optional read-only AD query |
| VK-NPI-07 | Managed identities and their role assignments |
| VK-NPI-08 | AI agent identities, where the tenant exposes them, with a sponsor present |
| VK-NPI-09 | Service principals with no sign-in activity in N days (*optional, preview*: reads a beta API, off by default, runs only with `-IncludePreview`; see [Step 6](#step-6-run-the-lifecycle)) |
| VK-NPI-10 | AWS GovCloud (US) and OCI workload identities, from the [Step 1g](#step-1g-aws) and [1h](#step-1h-oci) exports: long-lived credentials with no current exception, identities missing the `SystemId`, `Owner1`, `Owner2` or `Sponsor` tag, OIDC trusts without a `sub` condition, and IAM Roles Anywhere trust anchors without an imported CRL. Reads files only, never AWS or OCI |

: Validation kit checks for this track {.striped .hover}

<!-- labs:begin labs (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-tip}
## Labs for this guide
Every gate's hands-on work is a lab in the developer workbook [*Building Non-Person Identity*](../../project-plans/developer-workbooks/non-person-identity/index.md): Lab 1 on a laptop with the kit's fixtures, Lab 2 in a non-production environment. [The Labs page](../../training/labs.md#npi) lists them chapter by chapter, with what each needs and a direct link; each gate below links its own labs.
:::

<!-- labs:end -->

## The track at a glance

**Source of truth.** The source of truth for this track is the owning system's record: the system inventory or CMDB entry, the app registration and, for AI, the AI use-case inventory. HR isn't. Book 03 deliberately leaves non-person identities out of the human-worker pattern ([Book 03, Chapter 01](../b03-hr-identity/01-overview-and-applicability.md#where-it-doesnt-apply-as-written)). Accountability means a named owner and a named sponsor. The lifecycle runs on the owning system's record and on credential expiry, not on hire and leave dates. HR contributes only one thing: the sponsor's own lifecycle. When a sponsor moves or leaves, every identity they sponsor has an event ([companion guide](attribute-driven-migration.md#four-tracks)).

**Done when** *(design guidance, from the companion guide's end state)*:

- every service account and service principal has two named owners and a sponsor ([recommendation WD-164](../../about/decision-register.md#wd-164)), a reason and a target;
- each one is retired, re-platformed to a managed identity, gMSA or dMSA, made a certificate or federated-credential workload identity, or kept on Kerberos (`Keep` or `KeepKerberos`, including the Kerberos island) with an end date the authorizing official accepts, no later than program G5 or the island's end of life ([recommendation WD-165](../../about/decision-register.md#wd-165));
- none holds a password that never expires, and none is orphaned.

[Book 02's Phase 4](../b02-identity/10-migrating-and-governing.md#phase-4-service-account-modernization) is the books' gate for service accounts.

## Prerequisites {#prerequisites}

### The record each identity joins to

The system inventory or CMDB is the master for this track *(design guidance)*. Before Step 1, agree the fields that every non-person identity's record carries:

| Field | Why |
|---|---|
| System or application ID | The join key. Entra applications point at it through `serviceManagementReference`, which Microsoft recommends for a team contact that survives one person leaving ([Book 04, Chapter 05](../b04-access/05-applications-and-workload-identities.md#ownership)) |
| Technical owner (two named people; an AI agent has the exception under [AI agents](#ai-agents)) | Manages configuration and credentials |
| Sponsor (a federal employee) | Answers for purpose and retirement; their HR lifecycle drives the identity's events ([Book 17, Chapter 05](../b17-ai-identity/05-owners-sponsors-and-lifecycle.md#the-programs-rule-two-named-humans-and-a-record)) |
| Identity type and object ID | sAMAccountName, application ID, service principal object ID, managed identity resource ID, or agent identity ID |
| Target and decision date | The Step 2 outcome |
| Credential type, expiry and vault location | Step 3 |
| Risk tier | Sets the approver and review cadence ([Book 04, Chapter 06](../b04-access/06-who-decides-access.md#risk-tiers-set-the-approval-chain)) |

: The non-person identity record (design guidance) {.striped .hover}

![The record every non-person identity needs.](../../images/diagrams/guides/art/npi-impl-the-record.png){#fig-npi-impl-the-record fig-alt="One Record for Each Identity: Seven things to write down before you start. Which system is it for? This ties everything together. Two technical owners: If one leaves, there is still one. A sponsor: A federal employee who says why it exists. What kind, and its ID number: A service account? An app? An agent? Where it is going, and by when: You decide this at Gate 2. What key it uses, and when that ends: And where the key is kept. How risky it is: This sets who approves it. HR does not own this record. The system inventory or CMDB does. An AI agent may have one named technical owner."}

### Roles

Collection needs reader roles only. The checks sign in as an app registration with a certificate or a managed identity, never a secret, and follow the house Graph pattern of paging, `Retry-After` and `$select` ([Microsoft Automation, Module 1](../../training/ms-automation-foundations.md#four-request-patterns)). The permission set is `Application.Read.All`, `Directory.Read.All`, `RoleManagement.Read.Directory`, `AuditLog.Read.All` and `Policy.Read.All`, plus Azure Reader on the subscriptions in scope for managed identities. Grant only what you run ([Module 2](../../training/ms-automation-entra.md#the-five-checks)).

The roles that change configuration come in later steps and are activated through PIM:

- application management policies need Security Administrator plus Cloud Application Administrator or Application Administrator;[^npi-amp]
- Conditional Access needs Conditional Access Administrator;
- custom security attributes need Attribute Definition Administrator and Attribute Assignment Administrator ([companion guide](attribute-driven-migration.md#what-microsoft-documents-for-targeting-service-principals-by-attribute-partly));
- deactivating an app registration needs Cloud Application Administrator or Application Administrator.[^npi-deactivate]

### Licenses

| Capability | License | Source |
|---|---|---|
| Managed identities, workload identity federation, application management policies, and sign-in and audit logs read in the Entra admin center | Free | [Book 04, Chapter 05](../b04-access/05-applications-and-workload-identities.md#what-workload-id-premium-adds) |
| Sign-in logs read through Microsoft Graph (the `signIns` API) | Entra ID P1 or P2[^npi-signin-lic] | Same |
| Conditional Access and ID Protection for workload identities; app health recommendations for unused identities | Workload ID Premium | Same |
| Access reviews of service principals in privileged roles, including managed identities (*stage: preview.* Learn's PIM review page doesn't label it, but *Securing service principals* still lists access reviews for service principals in privileged roles as in preview, so the program treats it as preview) | Workload ID Premium for the reviewed service principals, plus Entra ID P2 or ID Governance for reviewers | [^npi-wid-faq][^npi-pim-review][^npi-sp-secure] |
| Agent identities (Agent ID) | Available to all Entra customers | [Book 17, Chapter 04](../b17-ai-identity/04-kinds-of-ai-identity.md#release-stage-licensing-and-government-clouds) |
| Conditional Access, ID Protection and governance for agents | Microsoft 365 E7, or Agent 365 with Entra ID P1 or Microsoft 365 E3; agent risk also needs P2 | Same; [Book 17, Chapter 05](../b17-ai-identity/05-owners-sponsors-and-lifecycle.md#release-stage-and-government-cloud-availability) |

: What each step needs, by license {.striped .hover}

The program licenses Workload ID Premium[^npi-wid-faq] for Tier 1 single-tenant service principals ([Book 04, Chapter 05](../b04-access/05-applications-and-workload-identities.md#what-workload-id-premium-adds)).

## The path on one page

| Gate | Done when | Validate with |
|---|---|---|
| [G1 Inventory](#step-1-inventory-every-non-person-identity) | Every non-person identity is listed, typed and joined to a record with an owner and a sponsor | VK-NPI-01, 06, 07, 08, 10 |
| [G2 Decision](#step-2-decide-each-identitys-target) | Every identity has a target and a date; high-risk accounts are first | VK-NPI-03, 06 |
| [G3 Credential rules](#step-3-set-the-credential-rules) | The tenant blocks new secrets and caps lifetimes; existing credentials are on a rotation calendar in a vault | VK-NPI-02, 03, 10 |
| [G4 Least privilege](#step-4-cut-privilege) | High-privilege grants are justified or removed; Tier 1 single-tenant service principals have a workload identity policy | VK-NPI-04, 05, 07 |
| [G5 Conversion](#step-5-convert-with-a-parallel-run) | Converted identities authenticate without stored secrets; legacy accounts are disabled after a clean parallel run | VK-NPI-03, 06 |
| [G6 Lifecycle](#step-6-run-the-lifecycle) | Owner change, orphan, review and decommission paths run and leave records | VK-NPI-01, 02, 08, 09 |

: The six gates of the non-person identity track {.striped .hover}

The [non-person identity project plan](../../project-plans/non-person-identity.md) schedules this work with owners and decide-by dates. Its gates are numbered Gate 0 to Gate 7, in its own phases; the developer workbook's index has a [crosswalk from the plan's gates to G1 to G6](../../project-plans/developer-workbooks/non-person-identity/index.md#plan-gates-and-the-guides-gates). The [program master schedule](../../project-plans/program-master-schedule.md) times its AD side as P4.6: AD-bound service principal names migrated, retired or islanded, app by app.

## Step 1: Inventory every non-person identity {#step-1-inventory-every-non-person-identity}

Consent creates service principals and Microsoft services provision their own, so the inventory is always larger than the list of apps anyone asked for ([Book 04, Chapter 05](../b04-access/05-applications-and-workload-identities.md#two-objects-for-one-application)). Inventory first; decide later.

![The seven places to look.](../../images/diagrams/guides/art/npi-impl-seven-places.png){#fig-npi-impl-seven-places fig-alt="Look in Seven Places: There are always more than people remember. Active Directory: Service accounts, old and new. Apps in Entra ID: Even ones nobody asked for. Managed identities: Some outlive what they were for. Trust with other platforms: Who can sign in without a key? AI agents: And older ones that look like apps. AWS: Roles, and users with keys. Oracle Cloud: Principals, and users with keys. Then match each one to a system and a person: No match? It may be one to retire. AWS here is AWS GovCloud (US)."}

### 1a. AD service accounts, MSAs, gMSAs and dMSAs

1. Run the read-only discovery function `Get-FMPServiceAccountInventory` from [Book 02, Chapter 09](../b02-identity/09-building-the-entra-target.md#discovering-service-accounts), maintained in the [identity assessment module](../b02-identity/appendix-c-identity-assessment-module.md). It finds user objects with SPNs, `svc-` and similar prefixes, or "service account" descriptions. It records `PasswordNeverExpires`, the days since the password last changed, the SPN count, last logon and group count. It lists MSAs, gMSAs and dMSAs separately and gives each a risk level and a suggested target.
2. Add dMSAs if any domain has a Windows Server 2025 domain controller, since a dMSA can exist only there (no functional level is required). Using one also needs every host that uses it on Windows Server 2025 and no unconstrained delegation on the account it replaces ([service account guide, Migration B](service-account-migration.md#migration-b)). They supersede a traditional account, bind authentication to mapped machine identities and disable the original account's password ([Book 02, Chapter 09](../b02-identity/09-building-the-entra-target.md#service-accounts)).
3. Treat "stale" as a lead, not a verdict. Confirm it against domain controller and Entra sign-in logs before anything is retired (same section).
4. Record which hosts can retrieve each gMSA's password (`PrincipalsAllowedToRetrieveManagedPassword`). That list is the gMSA's real blast radius; the workbook recommends one domain local group of the hosts, `DL-gMSA-<app>-Hosts`, never a single computer account, so every retriever list is reviewed the same way ([recommendation WD-160](../../about/decision-register.md#wd-160)). Learn's criteria for finding user accounts used as services are an SPN, delegation and a password that never expires, and a managed service account in a privileged group is a security issue to fix.[^npi-user-svc] [^npi-gmsa-secure]

### 1b. App registrations and service principals

1. Run the read-only inventory script in [Book 04, Chapter 05](../b04-access/05-applications-and-workload-identities.md#a-read-only-inventory-to-start-from). It reads the tenant's consent settings, and for every app registration its owner count, its credentials, and the delegated and application permissions granted to its service principal.
2. Record each service principal's `servicePrincipalType`: `Application`, `ManagedIdentity`, `Legacy`, or `ServiceIdentity`, which Microsoft's schema uses for an agent identity.[^npi-sptype] A legacy service principal can hold credentials but has no app registration, so it never shows up in an app-registration-only review.
3. Mark multitenant and Microsoft first-party service principals: workload identity Conditional Access can't reach them ([Book 17, Chapter 04](../b17-ai-identity/04-kinds-of-ai-identity.md#policy-on-workload-identities)).
4. Record app instance property lock, which stops a holder of Application Administrator, or an owner of the service principal, from adding a credential and acting as the app ([Book 04, Chapter 05](../b04-access/05-applications-and-workload-identities.md#app-instance-property-lock)).

### 1c. Managed identities

1. List them: Microsoft documents `GET /v1.0/servicePrincipals?$filter=servicePrincipalType eq 'ManagedIdentity'`.[^npi-mi-find]
2. For each one, read its Azure role assignments from Azure Resource Graph and its Graph app role assignments from the service principal. Managed identities have no application object, so Graph permissions are granted directly to the service principal.[^npi-mi-faq]
3. Separate system-assigned identities from user-assigned ones. A user-assigned identity outlives the resources it's attached to and must be deleted explicitly ([Book 04, Chapter 05](../b04-access/05-applications-and-workload-identities.md#managed-identities)), so it's the type that orphans.

### 1d. Workload identity federation

For every app registration and user-assigned managed identity, export its federated identity credentials: issuer, subject and audience. Approving a federated credential is approving every workload that issuer will vouch for under that subject, so the program records the issuer and subject in the application registry ([Book 04, Chapter 05](../b04-access/05-applications-and-workload-identities.md#workload-identity-federation)). An incorrect subject is accepted when it's created and fails only at token exchange. An object holds at most 20 of these credentials ([Book 02, Chapter 09](../b02-identity/09-building-the-entra-target.md#workload-identity-federation)).

### 1e. AI agent identities

1. Where the tenant exposes Agent ID, list blueprints, blueprint principals, agent identities and agents' user accounts, with their sponsors and owners. The read-only listing in [Book 17, Chapter 05](../b17-ai-identity/05-owners-sponsors-and-lifecycle.md#a-read-only-check-to-start-from) is the starting point.
2. List agents that aren't agent identities too. Earlier Copilot Studio and Azure AI Foundry agents, and many custom agents, run as ordinary service principals and are governed as applications ([Book 17, Chapter 05](../b17-ai-identity/05-owners-sponsors-and-lifecycle.md#agents-that-arent-agent-identities)).
3. Join each one to the AI use-case inventory ([Book 17, Chapter 03](../b17-ai-identity/03-the-inventory-as-an-identity-source.md)).

### 1f. Join to the record and name the owner and sponsor {#step-1f-owner}

![Who answers for each identity.](../../images/diagrams/guides/art/npi-impl-owners-and-sponsor.png){#fig-npi-impl-owners-and-sponsor fig-alt="Who Answers for Each Identity? Different people, different jobs. Two owners: They run it. They look after the keys; They must be people; One leaves? One is left. One sponsor: Says why it exists. A federal employee; Not a contractor alone; Says when to end it. The business approver: Says yes to changes. Goes in the record; Not in the Owners list. Why not in the Owners list? Anyone on that list can add a key, and act as the app."}

1. Join every identity from 1a to 1e to a record in the system inventory. For an app registration, use `serviceManagementReference` where it's set. Otherwise search by name and owner, then interview.
2. Identify the application owner before the account is touched ([Book 02, Chapter 10](../b02-identity/10-migrating-and-governing.md#phase-4-service-account-modernization)). An account nobody will own is a retirement candidate ([companion guide](attribute-driven-migration.md#service-accounts-msas-gmsas-and-dmsas)).
3. Name two human technical owners for every non-person identity, AD service accounts, gMSAs and dMSAs included ([recommendation WD-164](../../about/decision-register.md#wd-164)). An owner is a person, never a service account ([Book 02, Chapter 09](../b02-identity/09-building-the-entra-target.md#governing-service-principals)). For an app registration or service principal, the Owners list holds only the people who configure the app. The business approver goes in the registry and in `serviceManagementReference`, because an owner can add a credential and act as the app ([Book 04, Chapter 05](../b04-access/05-applications-and-workload-identities.md#ownership)).
4. Record a sponsor who is a federal employee mastered in HR. A contractor can build or run a workload but can't be its only sponsor ([Book 17, Chapter 05](../b17-ai-identity/05-owners-sponsors-and-lifecycle.md#the-programs-rule-two-named-humans-and-a-record); the program applies the rule to all non-person identities, *design guidance*).
5. Tag every service principal and managed identity with the seven program tags: `SystemId`, `Owner1`, `Owner2`, `Sponsor`, `Environment` (`prod`, `test`, `dev`), `Tier` (`R1`, `R2`, `R3`) and `EntraTarget` ([recommendation WD-175](../../about/decision-register.md#wd-175)). They are the same keys every AD managed service account carries in its description and every AWS and OCI identity carries as tags, so an identity keeps its record and owners when it moves ([Requesting a managed service account](msa-request-pack.md#tags)). Where they live depends on whether custom security attributes are confirmed in the tenant ([recommendation WD-176](../../about/decision-register.md#wd-176)):
   - **Until the tenant check confirms them** (the workbook's recommendation, because no Learn page confirms custom security attributes for GCC): on a service principal, one `npi:<Key>=<Value>` string per key in its `tags` property, which Graph can filter, and the whole tag string, request and change included, in its `notes` (at most 1,024 characters);[^npi-sp-props] on a user-assigned managed identity, Azure resource tags; on a system-assigned managed identity, Azure resource tags on the resource it belongs to, because the identity takes no tags of its own and a managed identity's service principal can't be updated directly.[^npi-az-tags] SailPoint and the register stay the source of record.
   - **Once it does:** custom security attributes in the `NonPersonIdentity` attribute set on every service principal and managed identity, copied from the fallback. Microsoft suggests them for a filterable inventory and for ABAC decisions.[^npi-rbac-wid] The tenant check: an Attribute Definition Administrator creates the set with one attribute in the GCC tenant, and an Attribute Assignment Administrator assigns it to a test service principal and reads it back.

![The seven tags every identity carries.](../../images/diagrams/guides/art/npi-impl-seven-tags.png){#fig-npi-impl-seven-tags fig-alt="The Same Seven Tags, Everywhere: So it keeps its name and its people when it moves. SystemId: Which system? Owner1: Who runs it? Owner2: And who else? Sponsor: Who says why? Environment: prod, test or dev. Tier: How risky? R1, R2, R3. EntraTarget: Where is it going? In AD: In the description. In Entra ID: In its tags and notes. In AWS and Oracle: In their own tags. A managed identity in Azure uses Azure resource tags. Custom security attributes can take over once your own tenant test shows that they work in GCC."}

### 1g. AWS GovCloud (US) workload identities {#step-1g-aws}

The program's AWS estate is in AWS GovCloud (US), partition `aws-us-gov` ([recommendation WD-157](../../about/decision-register.md#wd-157)), and the track covers its workload identities ([recommendation WD-171](../../about/decision-register.md#wd-171)). GovCloud has one IAM control plane and no global STS endpoint, so every call names a GovCloud Region.[^npi-aws-gov-iam] Run these read-only commands in PowerShell 7, in each account, with a role that can read IAM and IAM Roles Anywhere, and keep the files with the run (`list-access-keys` with no user name lists only the caller's own keys, so it runs once per user; `list-users` and `list-roles` return no tags, so `list-user-tags` and `list-role-tags` run per user and role):[^npi-aws-cli][^npi-aws-tags]

```powershell
$r = 'us-gov-west-1'
aws iam generate-credential-report --region $r   # run again until State is COMPLETE
$csv = aws iam get-credential-report --region $r --query Content --output text
[Text.Encoding]::UTF8.GetString([Convert]::FromBase64String($csv)) | Set-Content credential-report.csv
$users = (aws iam list-users --region $r --output json | ConvertFrom-Json).Users
$users | ForEach-Object { (aws iam list-access-keys --user-name $_.UserName --region $r --output json | ConvertFrom-Json).AccessKeyMetadata } |
    ConvertTo-Json -Depth 4 | Set-Content access-keys.json
aws iam list-service-specific-credentials --all-users --region $r --output json > service-specific-credentials.json
aws iam list-roles --region $r --output json > roles.json
aws iam list-instance-profiles --region $r --output json > instance-profiles.json
aws iam list-open-id-connect-providers --region $r --output json > oidc-providers.json
aws rolesanywhere list-trust-anchors --region $r --output json > roles-anywhere-trust-anchors.json
aws rolesanywhere list-profiles --region $r --output json > roles-anywhere-profiles.json
aws rolesanywhere list-crls --region $r --output json > roles-anywhere-crls.json
$tags = @(
    foreach ($u in $users) { [pscustomobject]@{ Type = 'User'; Name = $u.UserName; Tags = @((aws iam list-user-tags --user-name $u.UserName --region $r --output json | ConvertFrom-Json).Tags) } }
    foreach ($ro in (Get-Content roles.json -Raw | ConvertFrom-Json).Roles) { [pscustomobject]@{ Type = 'Role'; Name = $ro.RoleName; Tags = @((aws iam list-role-tags --role-name $ro.RoleName --region $r --output json | ConvertFrom-Json).Tags) } }
)
ConvertTo-Json -InputObject $tags -Depth 5 | Set-Content iam-tags.json
```

1. **The credential report** lists every IAM user with its password, its first two access keys (active, last rotated, last used) and its signing certificates. It leaves out service-specific credentials and any access key beyond the first two, which is why `list-access-keys` and `list-service-specific-credentials` run too; AWS generates a new report at most every four hours.[^npi-aws-credreport] Every active access key is a long-lived secret ([Step 3](#step-3-set-the-credential-rules)).
2. **Roles.** `list-roles` returns each role's trust policy, whose principal says who can assume it: an AWS service such as EC2, ECS tasks, Lambda or EKS Pod Identity, an OIDC provider, or another account. It doesn't return when the role was last used; `aws iam get-role` does.[^npi-aws-cli] A role is a workload identity with no secret: the workload gets temporary credentials, through an instance profile on EC2, a task role on ECS, an execution role on Lambda, or EKS Pod Identity or IRSA on EKS.[^npi-aws-bp][^npi-aws-eks]
3. **IAM Roles Anywhere** lets a workload outside AWS get a role's temporary credentials by presenting an X.509 certificate from a CA registered as a trust anchor; a profile picks the roles.[^npi-aws-rolesanywhere] Record each trust anchor's CA and each profile's roles. In GovCloud, revocation through the certificate's CRL distribution points isn't available, so CRLs have to be imported;[^npi-aws-gov-iam] `list-crls` records which trust anchors have one.
4. **OIDC providers** are outside issuers the account trusts: an EKS cluster for IRSA, a CI/CD platform, or an Entra tenant. Each one is approved like a federated credential in 1d.
5. **The root user** of a GovCloud account has no console sign-in, and its access keys come only through AWS Support.[^npi-aws-gov-iam] Record whether any exist.
6. **Tags.** `iam-tags.json` holds each user's and role's tags, which join it to its record: `SystemId`, `Owner1`, `Owner2` and `Sponsor` ([recommendation WD-172](../../about/decision-register.md#wd-172)).

### 1h. OCI workload identities {#step-1h-oci}

The program's Oracle Cloud tenancy is in Oracle's US Government Cloud (realm OC2), and Oracle says to make every IAM call against the tenancy's home region.[^npi-oci-oc2] Run these read-only commands with a user or principal that can read IAM, in PowerShell 7:[^npi-oci-cli]

```powershell
$users = (oci iam user list --all | ConvertFrom-Json).data
$users | ConvertTo-Json -Depth 5 | Set-Content oci-users.json
$creds = foreach ($u in $users) {
    [pscustomobject]@{
        User               = $u.name
        ApiKeys            = (oci iam user api-key list --user-id $u.id | ConvertFrom-Json).data
        AuthTokens         = (oci iam auth-token list --user-id $u.id | ConvertFrom-Json).data
        CustomerSecretKeys = (oci iam customer-secret-key list --user-id $u.id | ConvertFrom-Json).data
    }
}
$creds | ConvertTo-Json -Depth 6 | Set-Content oci-user-credentials.json
oci iam dynamic-group list > oci-dynamic-groups.json
oci iam policy list --compartment-id <tenancy-ocid> > oci-policies.json
```

1. **User credentials.** A user can hold up to three API signing keys; auth tokens and customer secret keys don't expire, two of each per user.[^npi-oci-creds] Every one a workload uses is a long-lived secret ([Step 3](#step-3-set-the-credential-rules)). The list commands return each credential's identifier, never the secret.[^npi-oci-cli]
2. **Instance and resource principals.** A compute instance authenticates with certificates OCI creates and rotates "multiple times each day"; a function uses a resource principal token. Each is authorized through a dynamic group, whose matching rules decide which instances or resources are its members, and the policies that name that group.[^npi-oci-instance][^npi-oci-functions] Read every dynamic group's matching rules with the policies that use it: together they are the identity's permissions.
3. **OKE workload identity** gives a pod an identity made of its cluster, namespace and service account, named in policy with `request.principal.type = 'workload'`; it can't be used with dynamic groups, and needs an enhanced cluster.[^npi-oci-oke]
4. **What Oracle's OC2 page doesn't say.** It doesn't state whether instance principals, resource principals and OKE workload identity are available in OC2, and identity domains apply only to tenancies created after January 17, 2023.[^npi-oci-oc2] Confirm both for the program's tenancy.

Join every AWS and OCI identity to a record and name its owners and sponsor as in 1f, using four tags on the role, user or dynamic group: `SystemId` (the record), `Owner1` and `Owner2` (the two technical owners) and `Sponsor` ([recommendation WD-172](../../about/decision-register.md#wd-172)). Each owner has its own key, because AWS tag values allow only letters, numbers, spaces and `_ . : / = + - @`, so no comma or semicolon;[^npi-aws-tagrules] in OCI they're freeform or defined tags, which `oci iam user list` and `oci iam dynamic-group list` return with each object. SailPoint's AWS connector aggregates IAM users and roles; SailPoint's documentation lists no connector for OCI, so OCI identities are reviewed from these exports ([Privileged Access Management book](https://github.com/WhalerMike/modernization-workbook/blob/main/docs/compliance/Vol_III_Book_01_Privileged_Access_Management.md)).

::: {.callout-important}
## Validate (G1 Inventory)
- **VK-NPI-06** reports every AD account with password never expires, a password older than the program threshold (Book 02's script treats more than 365 days as high risk), an SPN, or a type other than gMSA or dMSA. For gMSAs and dMSAs it also reports where they depart from the [standard's settings](msa-request-pack.md#msa-standard-settings): retrievers, encryption types and direct privileged-group membership as findings; name, password interval and OU as warnings. Every row is joined to a record or listed as unowned.
- **VK-NPI-01** reports zero service principals and app registrations with no owner. Those with one owner each carry a dated finding.
- **VK-NPI-07** lists every managed identity with its role assignments, and every user-assigned identity is joined to a record.
- **VK-NPI-08** lists every agent identity with a sponsor, where the tenant exposes Agent ID. State the availability: Agent ID is generally available in commercial and, with documented gaps, in GCC ([Book 17, Chapter 04](../b17-ai-identity/04-kinds-of-ai-identity.md#release-stage-licensing-and-government-clouds)).
- Gate owner: the identity governance office, with the CMDB owner signing that the join is complete *(design guidance)*.
- Requirements: AC-2, IA-4 and CM-8; KSIs KSI-IAM-SNU (AC-2), KSI-IAM-ELP and KSI-IAM-JIT (IA-4), and KSI-PIY-GIV (CM-8) ([evidence](#evidence)).
- **AWS GovCloud (US) and OCI** ([1g](#step-1g-aws), [1h](#step-1h-oci)): every IAM user, access key, role, Roles Anywhere profile and OIDC provider, and every OCI user credential and dynamic group, is in the run's files and joined to a record with two owners and a sponsor. **VK-NPI-10** reads the same files and reports any role, workload IAM user, OCI user holding a credential or dynamic group missing a tag ([recommendation WD-172](../../about/decision-register.md#wd-172)). The developer workbook's [Chapter 13](../../project-plans/developer-workbooks/non-person-identity/13-workload-identity-across-aws-govcloud-and-oci.md) gives the full findings from them: long-lived credentials, owner tags, trusts and Roles Anywhere CRLs (findings NPI-AWS-01 to -16), and OCI credentials, dynamic groups and policies (NPI-OCI-01 to -10) ([recommendation WD-171](../../about/decision-register.md#wd-171)).
:::

<!-- labs:begin try-g1 (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-tip}
## Try it: G1 Inventory
- **On a laptop, no tenant:** [Chapter 01, Lab 1](../../project-plans/developer-workbooks/non-person-identity/01-non-person-identity-inventory-as-code.md#lab-1-fixtures-no-tenant) of *Non-Person Identity Inventory as Code*
- **In test tenant:** [Chapter 01, Lab 2](../../project-plans/developer-workbooks/non-person-identity/01-non-person-identity-inventory-as-code.md#lab-2-test-tenant)
- **As training:** [Module 1: Inventory every non-person identity](../../training/non-person-identity/01-inventory.md), with a knowledge check
- **On a laptop, no tenant:** [Chapter 02, Lab 1](../../project-plans/developer-workbooks/non-person-identity/02-ownership-and-the-orphan-rule.md#lab-1-fixtures-no-tenant) of *Ownership and the Orphan Rule*
- **In test tenant:** [Chapter 02, Lab 2](../../project-plans/developer-workbooks/non-person-identity/02-ownership-and-the-orphan-rule.md#lab-2-test-tenant)
- **As training:** [Module 2: Owners, sponsors and the orphan rule](../../training/non-person-identity/02-owners-and-the-orphan-rule.md), with a knowledge check
- **On a laptop, no tenant:** [Chapter 13, Lab 1](../../project-plans/developer-workbooks/non-person-identity/13-workload-identity-across-aws-govcloud-and-oci.md#lab-1-fixtures-no-account-or-tenancy) of *Workload Identity Across AWS GovCloud (US) and OCI*
- **In test account and tenancy:** [Chapter 13, Lab 2](../../project-plans/developer-workbooks/non-person-identity/13-workload-identity-across-aws-govcloud-and-oci.md#lab-2-test-account-and-tenancy)
- **As training:** [Module 14: Workload identity across AWS GovCloud (US) and OCI](../../training/non-person-identity/14-workload-identity-across-aws-govcloud-and-oci.md), with a knowledge check
:::

<!-- labs:end -->

## Step 2: Decide each identity's target {#step-2-decide-each-identitys-target}

Each identity ends in one of five places: retire it, convert it to a gMSA (or a dMSA where every host that uses the account runs Windows Server 2025, a Windows Server 2025 domain controller is reachable and the account relies on no unconstrained delegation; [service account guide, Migration B](service-account-migration.md#migration-b)), or move it to a managed identity, a federated credential or a certificate credential. When none of the five fits yet, the account takes a time-limited exception on the Kerberos island (`Keep` or `KeepKerberos`), with the authorizing official's acceptance and an end date ([service account guide, the decision path](service-account-migration.md#decision-path)). [Book 02's matrix](../b02-identity/09-building-the-entra-target.md#the-migration-path-matrix) decides by account type and by where the workload runs. Its rule: no stored secrets; managed identities for Azure-hosted workloads; federation where the workload already has a trusted issuer; certificates only where neither applies.

![The ordered decision for each service identity: the first "yes" is the target, five targets plus the time-limited Keep and KeepKerberos exception; it follows the service account guide's decision path.](../../images/diagrams/guides/art/service-identity-decision-path.png){#fig-service-identity-decision-path fig-alt="Where Should This Identity Go? Ask in order. Stop at the first yes. 1. Is it unused, or does nobody own it? Retire it. 2. Is it in Azure, or moving there? A managed identity. 3. Is it on a platform that can vouch for it? A federated credential (no key). 4. Is it on premises, but calls Microsoft cloud services? Azure Arc's identity, or an app with a certificate. 5. Is it a gMSA or dMSA that stays? Keep it, with an end date. 6. Can it only be an old-style account? Keep it, if the official agrees, with an end date. 7. Is every server on Windows Server 2025? A dMSA. 8. None of these? A gMSA. Does it also need Kerberos for something with no cloud version? Then it goes on the 'island' list too, with an end date. The eight questions follow the service account guide's decision path. A workload that calls the cloud and also needs Kerberos takes question 4's answer and then goes on from question 5 for its second identity. A dMSA also needs a Windows Server 2025 domain controller. An old-style single-server managed account (sMSA) is replaced by a gMSA. An account with unconstrained delegation is moved to constrained delegation first."}

| What you found | Where the workload runs | Target |
|---|---|---|
| Disabled, unused, or no owner after Step 1 | Anywhere | **Retire** ([Step 6](#step-6-run-the-lifecycle)) |
| Traditional account | Azure resource | **Managed identity**, user-assigned preferred |
| Traditional account calling Microsoft 365 or Entra-protected APIs | A host with an OIDC issuer (GitHub Actions, Kubernetes, Google Cloud, AWS, another OIDC platform) | **App registration with a federated credential** |
| Traditional account calling Entra-protected APIs | No issuer and not in Azure, such as an on-premises scheduler | The Arc-enabled server's **managed identity** if the host is Arc-enabled; otherwise an **app registration with a certificate** ([decision path](service-account-migration.md#decision-path), question 4) |
| Traditional account, Kerberos only | On premises | A **dMSA** where every host that uses the account runs Windows Server 2025, a Windows Server 2025 domain controller is reachable and the account relies on no unconstrained delegation; otherwise a **gMSA** ([decision path](service-account-migration.md#decision-path)) |
| MSA | On premises | **gMSA**: upgrade first, because an MSA or gMSA can't be migrated to a dMSA |
| gMSA or dMSA | Staying on premises | **Keep** |
| gMSA | Hybrid | **Keep the gMSA**; for the cloud calls, the Arc-enabled server's managed identity, otherwise an app registration with a certificate ([decision path](service-account-migration.md#decision-path), question 4) |
| gMSA | Moving to the cloud | **Managed identity** or **federated credential** |
| IIS application pool or scheduled task identity | On premises, moving later | **gMSA now**; a managed identity or an Azure Automation runbook with one once moved |
| App registration with a client secret | Any | Re-credential to a **managed identity**, then **federation**, then a **certificate** |
| A workload on EC2, ECS, Lambda or EKS | AWS GovCloud (US) | An **IAM role**: instance profile, task role, execution role, or on EKS **Pod Identity**, which AWS recommends over IRSA[^npi-aws-eks] |
| A workload outside AWS that calls AWS | On premises or another cloud | **IAM Roles Anywhere** with a certificate from the program's PKI; from Entra, an **OIDC token into an IAM role** once tested in the program's accounts ([recommendation WD-171](../../about/decision-register.md#wd-171)) |
| A workload in AWS that calls Microsoft Graph or Azure | AWS GovCloud (US) | An app registration or user-assigned managed identity with a **federated credential** trusting the account's outbound issuer, tokens signed RS256, once tested; until then, an **app registration with a certificate**[^npi-aws-outbound][^npi-wif-considerations] |
| An IAM user with an access key | AWS GovCloud (US) | **Replace it with a role**; keep the key only as an exception |
| A workload on OCI Compute, OCI Functions or OKE | OCI (OC2) | An **instance principal**, a **resource principal**, or **OKE workload identity** ([1h](#step-1h-oci)) |
| An OCI user's API signing key, auth token or customer secret key used by a workload | OCI (OC2) | **Replace it with a principal**; keep it only as an exception |

: The decision for each identity, condensed from Book 02, Chapter 09; for an identity that starts as an AD account, the service accounts guide's decision path sets the order {.striped .hover}

Microsoft suggests a managed identity instead of an app registration when the service runs in Azure, doesn't sign users in, isn't a web API and doesn't work across tenants ([Book 04, Chapter 05](../b04-access/05-applications-and-workload-identities.md#managed-identities)). An Arc-enabled server has one too ([Book 04, Chapter 05](../b04-access/05-applications-and-workload-identities.md#credentials)).

**Order of work.** High-risk accounts go first: password never expires, or over-privileged ([Book 02, Chapter 10](../b02-identity/10-migrating-and-governing.md#phase-4-service-account-modernization)).

**Prerequisites for a gMSA.** A gMSA needs a KDS root key, created once for the forest: Learn's Entra page calls it a one-time operation in the forest,[^npi-gmsa-secure] and its containers page says more than one makes gMSAs fail after a password rotation.[^npi-containers] Domain controllers wait up to 10 hours after it's created before they allow a gMSA to be created.[^npi-kds] A gMSA's name must be unique in the forest, its password interval can be set only when it's created, and it can be created by Domain Admins or by an account delegated the right to create `msDS-GroupManagedServiceAccount` objects; each host confirms with `Test-ADServiceAccount` that it can retrieve the password.[^npi-gmsa-manage] In Microsoft Entra Domain Services the root key is pre-created and gMSAs go in a custom OU.[^npi-aadds] Microsoft recommends gMSAs as the account type for on-premises services unless a service doesn't support them, and tells you to test the service with a gMSA before production.[^npi-gmsa-secure] The workbook recommends the delegated right, so day-to-day work stays out of Domain Admins: it's delegated on the service-account OU to `DL-gMSA-Creators`, whose only member is the pipeline's gMSA, `gmsa-msapipe`, which runs the approved Chapter 06 plan; Domain Admins are kept for the dMSA steps ([WD-154](../../about/decision-register.md#wd-154), [WD-163](../../about/decision-register.md#wd-163)). The workbook recommends that every gMSA and dMSA follow its [managed service account standard](msa-request-pack.md#msa-standard): its name, OU, retriever group, AES256, outbound-only when it holds no SPN, owners, certification and retirement. The kinds of service identity compared side by side, and each migration by hand with Learn's commands, are in [*Service Accounts: From User Accounts to gMSAs to Microsoft Entra Workload Identities*](service-account-migration.md).

::: {.callout-important}
## Validate (G2 Decision)
- Every row in the Step 1 record has a target and a decide-by date.
- **VK-NPI-06**: every high-risk AD account (password never expires, or password older than the threshold) is scheduled in the first conversion wave or retired.
- **VK-NPI-03** lists apps that hold secrets. Each one has a credential target, or an exception record naming why it can't move.
- Gate owner: the application owner, with the identity governance office.
- Requirements: AC-2 and IA-5; KSIs KSI-IAM-SNU (AC-2) and KSI-IAM-APM (IA-5) ([evidence](#evidence)).
:::

<!-- labs:begin try-g2 (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-tip}
## Try it: G2 Decision
- **On a laptop, no tenant:** [Chapter 03, Lab 1](../../project-plans/developer-workbooks/non-person-identity/03-the-migration-path-matrix-as-code.md#lab-1-fixtures-no-tenant) of *The Migration Path Matrix as Code*
- **In test tenant:** [Chapter 03, Lab 2](../../project-plans/developer-workbooks/non-person-identity/03-the-migration-path-matrix-as-code.md#lab-2-test-tenant)
- **As training:** [Module 3: Decide each identity's target](../../training/non-person-identity/03-decide-the-target.md), with a knowledge check
:::

<!-- labs:end -->

## Step 3: Set the credential rules {#step-3-set-the-credential-rules}

The workbook's recommended rules *(design guidance, from the books)*:

- no long-lived secrets;
- managed identities first, then federated credentials, then certificates, with client secrets only by documented exception;
- every certificate in a vault and on a rotation calendar.

**In AWS GovCloud (US) and OCI** ([recommendation WD-171](../../about/decision-register.md#wd-171)), the same order applies: AWS says to require workloads to use temporary credentials with IAM roles and, where possible, not to create access keys,[^npi-aws-bp] and Oracle recommends instance principals for software, with IAM passwords and API keys rotated every 90 days or less.[^npi-oci-creds-rules] An IAM user access key, an OCI API signing key, an auth token or a customer secret key that a workload still needs is a client-secret exception under [Book 13, Chapter 14](../b13-governance/14-application-secret-and-configuration-governance.md#secrets-governance), with a replacement date; OCI auth tokens and customer secret keys never expire, so the exception's date is the only limit. A service control policy can deny creating access keys outside a break-glass path (design guidance; [Book 10, Chapter 05](../b10-cloud-boundary/05-the-landing-zone.md) covers SCPs). A Roles Anywhere certificate goes on the certificate calendar like any other.

Which identity holds a password, a certificate or neither, and CyberArk's part for each, are in the service accounts guide: [Passwords, certificates or neither](service-account-migration.md#credentials) and [CyberArk across the migration](service-account-migration.md#cyberark).

[Book 04, Chapter 05](../b04-access/05-applications-and-workload-identities.md#credentials) gives Microsoft's order and its reasons.

![The order to choose credentials in.](../../images/diagrams/guides/art/npi-impl-key-order.png){#fig-npi-impl-key-order fig-alt="Which Key Should It Use? Start at the top. Go down only if you must. No key at all: A managed identity. The platform takes care of it. A promise from another platform: A federated credential. Still no key to store. A certificate: In a vault, 180 days at most, with a date to renew it. A password (client secret): Only with a yes from two offices. Six months at most. In AWS and Oracle Cloud, it is the same idea: Use the platform's own ID. Saved keys are the exception. The two offices are the identity governance office and the CISO. 180 days is the workbook's recommended cap for new certificates."}

### Steps

1. **Turn on the application management policy.** Create a tenant-wide default policy that blocks new password secrets and symmetric keys, and caps new certificates at 180 days. These are Microsoft's recommended settings, and the workbook recommends them too ([Book 04, Chapter 05](../b04-access/05-applications-and-workload-identities.md#enforcing-the-order-with-app-management-policies)). Each restriction can apply only to apps created after a chosen date. Set that date to the policy's effective date, so the rule binds new registrations while the old ones are fixed in Step 5. The policy covers agent identity blueprints too, which are application objects ([Book 17, Chapter 06](../b17-ai-identity/06-credentials-and-least-privilege.md#enforcing-the-order)).
2. **Reconcile the two rotation numbers.** Book 02 allows annual rotation for certificates on accounts being migrated, and Book 04 caps new certificates at 180 days. They fit together: an existing workload moves onto a certificate and is rotated at least yearly while it's being fixed, and every new registration starts under the 180-day cap (Book 04, same section).
3. **Map the policy to SCuBA.** ScubaGear 2.0.0 checks three SHOULD policies: application password addition blocked (MS.AAD.5.5v1), password lifetime at most 180 days (MS.AAD.5.6v1), and certificate lifetime at most 365 days (MS.AAD.5.7v1). None is a BOD 25-01 required configuration. The 180-day certificate cap addresses MS.AAD.5.7v1 ([Book 17, Chapter 06](../b17-ai-identity/06-credentials-and-least-privilege.md#enforcing-the-order)).
4. **Put certificates in a vault.** Keep private keys in Azure Key Vault or an HSM, never on a file share. Key Vault renews certificates automatically only when they're self-signed or come from a CA partnered with Key Vault (DigiCert and GlobalSign). Certificates from other CAs, including an agency PKI, aren't renewed automatically; their lifetime action can still send email alerts before expiry.[^npi-kv-rotate] Which CA signs workload certificates is the cryptographic architecture's decision ([Book 07](../b07-pki/index.md)).
5. **Close the loop between vault and directory.** A renewed certificate in Key Vault doesn't by itself change the credential on the app registration. Microsoft's own procedure for SQL Server on Arc uploads the new certificate to the app registration as a separate step and removes the old one after 24 hours.[^npi-sql-rotate] Automate that upload in the pipeline, or treat it as a named owner's task with a date.
6. **Secrets by exception only.** A client secret instead of a certificate needs the identity governance office and the CISO to approve it, lasts at most six months and is never renewed automatically ([Book 04, Chapter 06](../b04-access/06-who-decides-access.md#exceptions)). While it exists, keep it in Key Vault with the shortest lifetime the app tolerates and automated rotation.
7. **AD-side credentials.** A gMSA's password is 240 bytes, randomly generated, and changed by Windows every 30 days by default. The interval can be set only when the account is created.[^npi-gmsa-secure][^npi-svc-pw] A traditional account that has to stay for now gets a long random password in the vault, a rotation owner and a date. Password never expires is removed or carries a dated exception *(design guidance)*.
8. **Federated credentials.** A new federated credential is a credential change. It needs the owner's and the governance office's approval, and its issuer and subject are recorded ([Book 04, Chapter 05](../b04-access/05-applications-and-workload-identities.md#workload-identity-federation)). Use `api://AzureADTokenExchange` as the audience ([Book 02, Chapter 09](../b02-identity/09-building-the-entra-target.md#workload-identity-federation)).

![A renewed certificate in the vault still has to reach the app.](../../images/diagrams/guides/art/npi-impl-vault-and-app.png){#fig-npi-impl-vault-and-app fig-alt="The Vault Has a New Certificate. Does the App? Not by itself. Someone has to tell Entra ID. Step 1, The vault renews it: On time, by itself. Step 2, The gap: Entra ID still knows the old one. Step 3, Add the new one: To the app, by script or by a person. Step 4, Remove the old one: After the new one works. Is it from your own agency CA? Then the vault cannot renew it. It can only send a reminder. Key Vault renews certificates only when they are self-signed or come from a partner CA."}

<!-- pair:begin fig-learn-restrict-certificate-lifetime (generated by scripts/portal_script_pairs.py from data/portal-script-pairs.yml) -->

::: {.panel-tabset group="portal-script"}

#### Portal

![The tenant-wide certificate cap at 180 days, with the optional date for apps created after it. Image: Microsoft Learn, [Configure restrictions on how applications can be configured](https://learn.microsoft.com/entra/identity/enterprise-apps/configure-app-management-policies), CC BY 4.0.](../../images/learn/identity-enterprise-apps-configure-app-management-policies/restrict-certificate-lifetime.png){#fig-learn-restrict-certificate-lifetime fig-alt="Screenshot of the 'restrict max certificate lifetime' restriction. Breadcrumb Home, Application Policies; page title Restrict certificate lifetime. Status toggle On. Policy name Restrict maximum certificate lifetime. Policy description: restricts the maximum lifetime of new certificates (asymmetric keys) added to application registrations and enterprise applications in the tenant. Maximum lifetime (in days): 180. Applies to: All applications with exclusions selected (other options All applications, Select applications). Apps created after date: Select a date. Tabs Excluded apps and Excluded callers, with Excluded callers selected, an Add excluded callers button, and one row, Test User 2, type User. Save and close and Cancel buttons."}

#### PowerShell 7

```powershell
Get-Content out/policy/policy-diff.json -Raw | ConvertFrom-Json | Format-Table Scope, RestrictionType, Change, Desired
```

![What it prints, run on the kit's fixtures](../../project-plans/developer-workbooks/non-person-identity/captures/04-5.png){.lightbox fig-alt="Terminal window showing Get-Content out/policy/policy-diff.json -Raw | ConvertFrom-Json | Format-Tabl… and what it printed"}

From Lab 1 of [Chapter 04 — App Management Policies and Certificate Rotation](../../project-plans/developer-workbooks/non-person-identity/04-app-management-policies-and-certificate-rotation.md), run on the kit's fixtures ([the same output as text](https://github.com/WhalerMike/modernization-workbook/blob/main/data/kit-captures/npi/04-5.txt)); the lab's earlier steps come first.

**Evidence this step supports:** NIST SP 800-53 Rev. 5 IA-5, CM-6, CM-3; FedRAMP 20x KSIs KSI-IAM-SNU, KSI-CMT-LMC; SCuBA MS.AAD.5.5v1 to 5.7v1 (SHOULD) (step `S1.2` in [requirements-ch11.json](https://github.com/WhalerMike/modernization-workbook/blob/main/examples/non-person-identity/config/requirements-ch11.json)).

:::

<!-- pair:end -->

<!-- pair:begin fig-learn-enable-password-addition-restriction (generated by scripts/portal_script_pairs.py from data/portal-script-pairs.yml) -->

::: {.panel-tabset group="portal-script"}

#### Portal

![Blocking new client secrets tenant-wide: the password addition restriction. Image: Microsoft Learn, [Configure restrictions on how applications can be configured](https://learn.microsoft.com/entra/identity/enterprise-apps/configure-app-management-policies), CC BY 4.0.](../../images/learn/identity-enterprise-apps-configure-app-management-policies/enable-password-addition-restriction.png){#fig-learn-enable-password-addition-restriction fig-alt="Screenshot of the 'password addition' restriction. Breadcrumb Home, Application Policies; page title Password addition restriction. Status toggle On. Policy name Block password addition. Policy description: restricts the addition of new password credentials on application registrations and service principals in the tenant. Applies to: All applications selected (other options All applications with exclusions, Select applications). Apps created after date: Select a date. Save and close and Cancel buttons."}

#### PowerShell 7

```powershell
Get-Content out/policy/policy-diff.json -Raw | ConvertFrom-Json | Format-Table Scope, RestrictionType, Change, Desired
```

![What it prints, run on the kit's fixtures](../../project-plans/developer-workbooks/non-person-identity/captures/04-5.png){.lightbox fig-alt="Terminal window showing Get-Content out/policy/policy-diff.json -Raw | ConvertFrom-Json | Format-Tabl… and what it printed"}

From Lab 1 of [Chapter 04 — App Management Policies and Certificate Rotation](../../project-plans/developer-workbooks/non-person-identity/04-app-management-policies-and-certificate-rotation.md), run on the kit's fixtures ([the same output as text](https://github.com/WhalerMike/modernization-workbook/blob/main/data/kit-captures/npi/04-5.txt)); the lab's earlier steps come first.

**Evidence this step supports:** NIST SP 800-53 Rev. 5 IA-5, CM-6, CM-3; FedRAMP 20x KSIs KSI-IAM-SNU, KSI-CMT-LMC; SCuBA MS.AAD.5.5v1 to 5.7v1 (SHOULD) (step `S1.2` in [requirements-ch11.json](https://github.com/WhalerMike/modernization-workbook/blob/main/examples/non-person-identity/config/requirements-ch11.json)).

:::

<!-- pair:end -->

::: {.callout-important}
## Validate (G3 Credential rules)
- **VK-NPI-02** reports, for every app registration and service principal, each secret and certificate with its lifetime and days to expiry. Pass: no credential issued after the policy's effective date runs longer than the cap (180 days for certificates; no new secrets). Every credential that expires within N days (the workbook recommends 60, *design guidance*) has an owner and a renewal date.
- **VK-NPI-03** reports apps that still use secrets. Each one is either in a Step 5 wave or has an exception with an end date.
- **VK-NPI-10** reports every active AWS access key or service-specific credential and every OCI API signing key, auth token or customer secret key. Pass: each one has an exception with a replace-by date that hasn't passed, no OCI API key is older than 90 days, and every enabled IAM Roles Anywhere trust anchor has an imported CRL ([Step 3](#step-3-set-the-credential-rules)).
- The ScubaGear result for MS.AAD.5.5v1 to 5.7v1 is filed with the gate ([evidence](#evidence)).
- Requirements: IA-5(2), SC-12, SC-17 and SCuBA MS.AAD.5.5v1 to 5.7v1; KSIs KSI-SVC-ASM and KSI-IAM-SNU ([evidence](#evidence)).
:::

<!-- labs:begin try-g3 (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-tip}
## Try it: G3 Credential rules
- **On a laptop, no tenant:** [Chapter 04, Lab 1](../../project-plans/developer-workbooks/non-person-identity/04-app-management-policies-and-certificate-rotation.md#lab-1-fixtures-no-tenant) of *App Management Policies and Certificate Rotation*
- **In test tenant:** [Chapter 04, Lab 2](../../project-plans/developer-workbooks/non-person-identity/04-app-management-policies-and-certificate-rotation.md#lab-2-test-tenant)
- **As training:** [Module 4: Set the credential rules](../../training/non-person-identity/04-credential-rules.md), with a knowledge check
- **On a laptop, no tenant:** [Chapter 13, Lab 1](../../project-plans/developer-workbooks/non-person-identity/13-workload-identity-across-aws-govcloud-and-oci.md#lab-1-fixtures-no-account-or-tenancy) of *Workload Identity Across AWS GovCloud (US) and OCI*
- **In test account and tenancy:** [Chapter 13, Lab 2](../../project-plans/developer-workbooks/non-person-identity/13-workload-identity-across-aws-govcloud-and-oci.md#lab-2-test-account-and-tenancy)
- **As training:** [Module 14: Workload identity across AWS GovCloud (US) and OCI](../../training/non-person-identity/14-workload-identity-across-aws-govcloud-and-oci.md), with a knowledge check
:::

<!-- labs:end -->

## Step 4: Cut privilege {#step-4-cut-privilege}

NIST's least privilege applies to processes acting on behalf of users, not only to users ([Book 04, Chapter 05](../b04-access/05-applications-and-workload-identities.md#governing-app-registrations)). A workload can use its access faster and more widely than any person.

### 4a. Graph: application versus delegated permissions

1. For each service principal, list its application permissions (app role assignments) and its delegated grants (`oauth2PermissionGrants`), the reads in [Module 2](../../training/ms-automation-entra.md#applications-and-their-credentials).
2. Prefer delegated permissions where a user is present. A delegated grant gives the app the intersection of the user's rights and the scope. An application permission gives everything the scope allows, across the tenant ([Book 04, Chapter 05](../b04-access/05-applications-and-workload-identities.md#permissions-what-an-application-can-be-granted)).
3. Classify each grant against the program's risk table, and judge it by type, not by name. `Mail.ReadWrite` and `Mail.Send` are critical application permissions with the same names as their delegated versions. Any mail application permission the program approves needs an Exchange application access policy that narrows it to named mailboxes (same section).
4. Remove grants that aren't used. Removing a permission from the app registration doesn't revoke an existing grant: revoke it on the enterprise application too. Tokens already issued stay valid for their lifetime ([Book 04, Chapter 05](../b04-access/05-applications-and-workload-identities.md#admin-consent)).
5. Route new grants through the tiered approval. Microsoft Graph application permissions are granted by Privileged Role Administrator, activated through PIM against an approved ticket ([Book 04, Chapter 06](../b04-access/06-who-decides-access.md#who-approves-admin-consent)). Microsoft's least-privileged-roles page adds a caution: in practice, consenting to Graph application permissions typically requires Global Administrator, and Privileged Role Administrator may not be enough, depending on consent policies and permission scopes.[^npi-delegate-task] Test the path in the pilot before writing it into the runbook.

![The same permission name has two very different reaches.](../../images/diagrams/guides/art/npi-impl-same-name-two-powers.png){#fig-npi-impl-same-name-two-powers fig-alt="Same Name, Very Different Power: 'Mail.Send' can mean two things. With a person: Delegated permission. You are signed in; It can do only what you can do; It sends mail as you. By itself: Application permission. Nobody is signed in; It can reach the whole agency; It can send mail as anyone. Look at the type, not the name: And limit mail apps to the mailboxes they need. An Exchange application access policy limits a mail app to named mailboxes."}

### 4b. Directory roles {#directory-roles}

1. List every directory role held by a service principal. Microsoft labels privileged roles and permissions (`isPrivileged` in the beta Graph API, a feature Microsoft marks as preview). It also says service principals and applications that hold highly privileged roles are control-plane (Tier 0) assets, to be administered only from systems equally trusted.[^npi-privileged]
2. No standing privileged role for a non-person identity unless the record justifies it. Where one is needed, prefer a time-bound active assignment approved through the ticket, never a permanent one. PIM can assign roles to service principals and managed identities ([Book 17, Chapter 06](../b17-ai-identity/06-credentials-and-least-privilege.md#privileged-roles-for-ai-none-standing); the program extends the rule beyond AI, *design guidance*).
3. Review service principals in privileged Entra and Azure resource roles with PIM access reviews. Creating a review of Entra roles takes at least Privileged Role Administrator, and reviewing service principals needs Workload ID Premium.[^npi-pim-review] These reviews cover managed identities too.[^npi-wid-faq]

### 4c. Azure RBAC

Scope each managed identity's and service principal's Azure role to the resource it uses, such as Key Vault Reader on one vault, never Owner or Contributor at a subscription or management group ([Book 17, Chapter 06](../b17-ai-identity/06-credentials-and-least-privilege.md#azure-resources-and-other-apis)). Azure ABAC conditions can read a custom security attribute on the principal, but only on role assignments with blob or queue storage data actions ([companion guide](attribute-driven-migration.md#what-microsoft-documents-for-targeting-service-principals-by-attribute-partly)). The Arc onboarding role belongs only to the onboarding service principal ([Ansible guide](ansible-configuration-automation.md#arc-onboarding-at-scale)).

### 4d. Custom security attributes and Conditional Access app filters

*Until the tenant check confirms custom security attributes in GCC, this step waits ([recommendation WD-176](../../about/decision-register.md#wd-176)): a Conditional Access policy names its target applications, and a workload identity policy its service principals, one by one, as the kit's policies already do; the `tags` from [Step 1f](#step-1f-owner) find them with a Graph filter, but a policy can't select by them.* Once confirmed:

Define an attribute set for applications, such as `Environment` and `DataClass`, and assign the values to service principals. A Conditional Access policy can then select target applications by attribute. Only string attributes work, and they're evaluated at token issuance. Global Administrator can't read or assign them by default ([companion guide](attribute-driven-migration.md#what-microsoft-documents-for-targeting-service-principals-by-attribute-partly); [Book 04, Chapter 03](../b04-access/03-the-conditional-access-model.md#target-resources)). Service principals can't be dynamic group members, so attributes are how this track targets by fact ([companion guide](attribute-driven-migration.md#dynamic-group-dangers)).

### 4e. Conditional Access for workload identities, and its limits

A policy can block a service principal from outside known IP ranges, when ID Protection flags it as risky, or with authentication contexts. Start it in report-only mode; results appear in the service principal sign-in logs ([Book 04, Chapter 05](../b04-access/05-applications-and-workload-identities.md#conditional-access-for-workload-identities)). The limits, as the books state them:

- **Block is the only grant control.**
- **Single-tenant service principals only**, registered in your tenant. Microsoft and third-party SaaS apps, multitenant apps and managed identities aren't covered.
- **Assign directly.** A policy assigned to a group that contains a service principal isn't enforced for it.
- **Workload ID Premium** is needed to create or change these policies. Without it, existing policies keep working but can't be edited.

![What Conditional Access can and can't do for an app.](../../images/diagrams/guides/art/npi-impl-conditional-access-limits.png){#fig-npi-impl-conditional-access-limits fig-alt="What Conditional Access Can Do for an App: Less than it can do for a person. It can: Block it from unknown places (By IP address); Block it when it looks risky (Entra ID watches for that); Just watch first (Report-only). It cannot: Ask it for a second factor (It is not a person); Cover managed identities (Or apps from other companies); Work through a group (Pick each app by itself). You need Workload ID Premium: We start with the riskiest apps. It covers single-tenant service principals that are registered in your own tenant."}

Steps: for each Tier 1 single-tenant service principal, assign it directly to a location block that allows only the networks it runs from, plus a high-risk block, both report-only first ([Book 04, Chapter 07](../b04-access/07-the-conditional-access-policy-library.md)). Govern managed identities through role assignments and access reviews instead.

### 4f. AWS GovCloud (US) and OCI {#step-4f-aws-oci}

- **AWS.** IAM's last accessed information shows the roles, users, permissions and credentials that are no longer used.[^npi-aws-bp] IAM Access Analyzer's unused-access findings report unused roles, unused access keys and passwords, and unused permissions, and AWS charges for them per role and user analyzed.[^npi-aws-aa] Its policy generation isn't available in GovCloud.[^npi-aws-gov-iam] Whether unused-access findings run there isn't stated on the pages read: check in the program's accounts. Roles can't delegate between a GovCloud account and a commercial AWS account.[^npi-aws-gov-iam]
- **OCI.** Write each dynamic group's matching rules as narrowly as possible, and grant it only the policy statements its workload needs; Oracle warns that anyone who can sign in to an instance acts with its instance principal's rights.[^npi-oci-instance]

::: {.callout-important}
## Validate (G4 Least privilege)
- **VK-NPI-05** lists every service principal holding a critical or high Graph application permission, or a privileged directory role. Each row is justified in its record with an approver and a review date, or removed. Read the permission type, not the suffix.
- **VK-NPI-04** lists single-tenant service principals not assigned directly to a workload identity policy. Pass: no Tier 1 service principal is on the list, and the report-only results have been reviewed before switching to On.
- **VK-NPI-07**: no managed identity holds Owner, Contributor or User Access Administrator above resource-group scope without a recorded reason.
- Requirements: AC-6, AC-6(5) and IA-9; KSIs KSI-IAM-ELP and KSI-IAM-JIT (AC-6), KSI-IAM-JIT and KSI-IAM-SNU (AC-6(5)), and none for IA-9 ([evidence](#evidence)).
:::

<!-- labs:begin try-g4 (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-tip}
## Try it: G4 Least privilege
- **On a laptop, no tenant:** [Chapter 07, Lab 1](../../project-plans/developer-workbooks/non-person-identity/07-least-privilege-for-service-principals.md#lab-1-fixtures-no-tenant) of *Least Privilege for Service Principals*
- **In test tenant:** [Chapter 07, Lab 2](../../project-plans/developer-workbooks/non-person-identity/07-least-privilege-for-service-principals.md#lab-2-test-tenant)
- **As training:** [Module 5: Cut the privilege of service principals](../../training/non-person-identity/05-least-privilege.md), with a knowledge check
- **On a laptop, no tenant:** [Chapter 08, Lab 1](../../project-plans/developer-workbooks/non-person-identity/08-conditional-access-for-workload-identities.md#lab-1-fixtures-no-tenant) of *Conditional Access for Workload Identities*
- **In test tenant:** [Chapter 08, Lab 2](../../project-plans/developer-workbooks/non-person-identity/08-conditional-access-for-workload-identities.md#lab-2-test-tenant)
- **As training:** [Module 6: Conditional Access for workload identities](../../training/non-person-identity/06-conditional-access.md), with a knowledge check
- **On a laptop, no tenant:** [Chapter 13, Lab 1](../../project-plans/developer-workbooks/non-person-identity/13-workload-identity-across-aws-govcloud-and-oci.md#lab-1-fixtures-no-account-or-tenancy) of *Workload Identity Across AWS GovCloud (US) and OCI*
- **In test account and tenancy:** [Chapter 13, Lab 2](../../project-plans/developer-workbooks/non-person-identity/13-workload-identity-across-aws-govcloud-and-oci.md#lab-2-test-account-and-tenancy)
- **As training:** [Module 14: Workload identity across AWS GovCloud (US) and OCI](../../training/non-person-identity/14-workload-identity-across-aws-govcloud-and-oci.md), with a knowledge check
:::

<!-- labs:end -->

## Step 5: Convert with a parallel run {#step-5-convert-with-a-parallel-run}

This is [Book 02's Phase 4](../b02-identity/10-migrating-and-governing.md#phase-4-service-account-modernization). It needs Phase 3 to be complete and the inventory classified, and it takes six to eight weeks.

![The parallel run.](../../images/diagrams/guides/art/npi-impl-run-both.png){#fig-npi-impl-run-both fig-alt="Run Both for 30 Days: Do not turn off the old one on day one. Step 1, Build the new one: And test it. Step 2, Run both: 30 days. Watch them both. Step 3, Turn off the old one: Do not delete it. Step 4, Write it down: What, when, and the old ID. Something broke? Turn the old one back on. That is why you kept it. Who goes first? The risky ones: a password that never ends, or too much access."}

1. **Build the target:**
   - a managed identity, with its role assignments;
   - a federated credential on the app registration, tested by an actual token exchange;
   - a certificate credential from the vault;
   - a gMSA created to the [managed service account standard](msa-request-pack.md#msa-standard) (its hosts' domain local group as the only retriever, AES256, outbound-only when it holds no SPN) and installed on those hosts;
   - or a dMSA where every host that uses the account runs Windows Server 2025, a Windows Server 2025 domain controller is reachable and the account relies on no unconstrained delegation ([service account guide, Migration B](service-account-migration.md#migration-b)), migrated from the traditional account it replaces. Completing the migration disables the old account and moves its service principal names to the dMSA.[^npi-dmsa]
2. **Give it two human owners and a rotation schedule.**
3. **Run old and new in parallel for 30 days.** The application uses the new identity, and the legacy account stays enabled. Watch both: the new identity's sign-ins in the Entra service principal sign-in logs, and the legacy account's logons on domain controllers. For a dMSA, the 30 days run between starting and completing the migration. Microsoft Learn says to wait at least two ticket lifetimes ("equivalent to 14 days") before completing, recommends four (28 days), and gives a default ticket renewal time of 10 hours;[^npi-dmsa] the program's 30 days is its own choice, longer than the 28 days Learn recommends ([recommendation WD-124](../../about/decision-register.md#wd-124)).
4. **Disable the legacy account.** Don't delete it. For an AD account, disable it and move it to a holding OU. For an app registration losing a secret, remove the secret only after the new credential has carried production traffic.
5. **Record the result** in the record: the target achieved, the date, and the disabled object's ID.

::: {.callout-important}
## Validate (G5 Conversion)
- Every high-risk account is converted or retired: **VK-NPI-06** shows none still enabled with password never expires, outside a dated exception, and no finding against the standard's settings for the gMSAs and dMSAs the wave created.
- **VK-NPI-03** shows the converted apps no longer hold secrets.
- New identities authenticate without stored secrets where possible, there was no service disruption during the parallel run, and workload identity policies are enforced. These are Book 02's validation criteria.
- Rollback: re-enable the legacy account and revert the application's configuration (Book 02, same phase). Rollback stays possible until Step 6 deletes the account.
- Requirements: IA-5, IA-9 and AU-2; KSIs KSI-IAM-APM (IA-5, with KSI-IAM-SNU for certificates through IA-5(2)), none for IA-9, and KSI-MLA-LET (AU-2) ([evidence](#evidence)).
:::

<!-- labs:begin try-g5 (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-tip}
## Try it: G5 Conversion
- **On a laptop, no tenant:** [Chapter 05, Lab 1](../../project-plans/developer-workbooks/non-person-identity/05-workload-identity-federation-and-managed-identities.md#lab-1-fixtures-no-tenant) of *Workload Identity Federation and Managed Identities*
- **In test tenant:** [Chapter 05, Lab 2](../../project-plans/developer-workbooks/non-person-identity/05-workload-identity-federation-and-managed-identities.md#lab-2-test-tenant)
- **As training:** [Module 7: Convert to managed identities and federation](../../training/non-person-identity/07-federation-and-managed-identities.md), with a knowledge check
- **On a laptop, no tenant:** [Chapter 06, Lab 1](../../project-plans/developer-workbooks/non-person-identity/06-gmsa-dmsa-and-the-kerberos-island.md#lab-1-fixtures-no-tenant) of *gMSAs, dMSAs and the Kerberos Island*
- **In test domain:** [Chapter 06, Lab 2](../../project-plans/developer-workbooks/non-person-identity/06-gmsa-dmsa-and-the-kerberos-island.md#lab-2-test-domain)
- **As training:** [Module 8: Convert Kerberos accounts to gMSAs and dMSAs](../../training/non-person-identity/08-gmsa-dmsa-and-the-kerberos-island.md), with a knowledge check
- **On a laptop, no tenant:** [Chapter 06, Lab 1](../../project-plans/developer-workbooks/non-person-identity/06-gmsa-dmsa-and-the-kerberos-island.md#lab-1-fixtures-no-tenant) of *gMSAs, dMSAs and the Kerberos Island*
- **In test domain:** [Chapter 06, Lab 2](../../project-plans/developer-workbooks/non-person-identity/06-gmsa-dmsa-and-the-kerberos-island.md#lab-2-test-domain)
- **On a laptop, no tenant:** [Chapter 12, Lab 1](../../project-plans/developer-workbooks/non-person-identity/12-the-managed-service-account-standard.md#lab-1-fixtures-no-domain) of *The Managed Service Account Standard*
- **In test domain and exports:** [Chapter 12, Lab 2](../../project-plans/developer-workbooks/non-person-identity/12-the-managed-service-account-standard.md#lab-2-test-domain-and-exports)
- **As training:** [Module 15: Your first gMSA: set up the forest, then create a new gMSA](../../training/non-person-identity/15-your-first-gmsa.md), with a knowledge check
:::

<!-- labs:end -->

## Step 6: Run the lifecycle {#step-6-run-the-lifecycle}

A non-person identity's events come from its owning system and from credential expiry, not from HR. The one exception is the sponsor's own mover and leaver events.

### Owner change

An owner who leaves or changes roles starts a transfer at least ten business days ahead; the business approver nominates a successor and the identity governance office approves ([Book 04, Chapter 06](../b04-access/06-who-decides-access.md#ownership-changes-and-orphaned-apps)). Add the step to the departing person's HR-driven mover and leaver workflows, so the trigger is HR's and nobody has to remember it ([Book 17, Chapter 05](../b17-ai-identity/05-owners-sponsors-and-lifecycle.md#when-the-sponsor-moves-or-leaves)). Lifecycle Workflows supports custom task extensions for that under Entra ID Governance (same chapter, [where the agent features aren't available](../b17-ai-identity/05-owners-sponsors-and-lifecycle.md#where-the-agent-features-arent-available)).

### Orphans

An application is orphaned when it has no named owner in the registry or the Owners list. The program's orphan rule is the project plan's decision D-NP2 ([the plan's decision points](../../project-plans/non-person-identity.md#decision-points)): disable first, then a 30-day claim window. For an orphaned application:

1. it's reclassified as Tier 1;
2. the identity governance office takes interim ownership and a ticket opens;
3. once the identity governance officer confirms the finding, a person disables it, preferably by deactivating the app; nothing is deleted;
4. there are then 30 days to assign an owner or start decommissioning; an identity nobody claims is retired through the [decommissioning](#decommissioning-disable-first-then-delete) path.

*Access & Privilege*, Chapter 06's policy runs the other way round: 30 days to assign an owner, then access suspended on day 31 ([Access & Privilege, Chapter 06](../b04-access/06-who-decides-access.md#ownership-changes-and-orphaned-apps)). The program takes the stricter order, which *AI Identity Governance* already uses for agents because an agent can act ([AI Identity Governance, Chapter 05](../b17-ai-identity/05-owners-sponsors-and-lifecycle.md#the-orphaned-agent)). For AD service accounts, an account with no owner after Step 1 is a retirement candidate, disabled under the same rule.

![What happens to an identity nobody owns.](../../images/diagrams/guides/art/npi-impl-no-owner.png){#fig-npi-impl-no-owner fig-alt="Nobody Owns It. Now What? Turn it off first. Then ask. Step 1, Call it high risk: Tier 1. Step 2, One office takes it: For now. Open a ticket. Step 3, Turn it off: Do not delete it. Step 4, Wait 30 days: Does anyone claim it? Yes: Name two owners. Turn it back on. No: Retire it. Not used for 90 days? That is a clue, too. Look into it. The office is the identity governance office. 90 days is the workbook's recommendation."}

**AWS and OCI identities follow the same rule.** An IAM role or user, or an OCI user or dynamic group, with no owner tag or record is an orphan. Disable before deleting where the platform allows it: an AWS access key can be set to inactive with `aws iam update-access-key --status Inactive`, and the key's last-used date from the credential report shows when it was last needed.[^npi-aws-credreport][^npi-aws-cli]

**Inactivity is a second orphan signal.** Microsoft's service principal sign-in activity report gives the last time each service principal was used, as client or resource, app-only or delegated. The report is in preview and its Graph API is in beta. The API page lists it for the global service, so in a GCC tenant, which uses the commercial service, it's available.[^npi-sp-activity] Workload ID Premium adds app health recommendations for unused and inactive workload identities ([Book 04, Chapter 05](../b04-access/05-applications-and-workload-identities.md#what-workload-id-premium-adds)).

<!-- pair:begin fig-learn-service-principal-sign-ins (generated by scripts/portal_script_pairs.py from data/portal-script-pairs.yml) -->

::: {.panel-tabset group="portal-script"}

#### Portal

![The report that gives each service principal's last sign-in, the inactivity signal for orphans. Image: Microsoft Learn, [Usage and insights report](https://learn.microsoft.com/entra/identity/monitoring-health/concept-usage-insights-report), CC BY 4.0.](../../images/learn/identity-monitoring-health-concept-usage-insights-report/service-principal-sign-ins.png){#fig-learn-service-principal-sign-ins fig-alt="Screenshot of the service principal sign-in activity report in the Microsoft Entra admin center. Breadcrumb Home, Usage & insights; title Usage & insights | Service principal sign-in activity (Preview), tenant Contoso. Left menu: Azure AD application activity (Preview), AD FS application activity, Authentication methods activity, Service principal sign-in activity (Preview) selected, Application credential activity (Preview). Toolbar Refresh, Manage view, Got feedback; search box by application name or app ID; filter Date range: Last 7 days; Reset filters. Table columns Name, Last Sign-in date, Application (client) ID, Details. Rows include Azure Key Vault, Microsoft Graph, Azure AD Domain Services Sync, Azure Storage and Bing, each last signed in 5/7/2023 4:59 PM with a View more details link; the Microsoft Graph row's link is outlined in red."}

#### PowerShell 7

*Related script.* The drift run reads the same service principal sign-in activity report and flags principals with no recent sign-in.

```powershell
$lab = @{ Cloud = 'gcc'; TenantId = 'c0ffee00-0000-4000-8000-000000000001'; OutputPath = 'out/runs'; InputPath = 'tests/fixtures/inputs'
    AuditFixturePath = 'tests/fixtures/ch10/audit.json'; SignInFixturePath = 'tests/fixtures/ch10/signin-activity.json'
    ContractPath = 'tests/fixtures/ch10/contract'; PipelineIdentitiesPath = 'tests/fixtures/ch10/inputs/pipeline-identities.csv' }
./Invoke-NpiDriftRun.ps1 @lab -FixturePath tests/fixtures/ch10/estate-day1.json -AsOf 2026-10-29T06:00:00Z
```

![What it prints, run on the kit's fixtures](../../project-plans/developer-workbooks/non-person-identity/captures/10-3.png){.lightbox fig-alt="Terminal window showing $lab = @{ Cloud = 'gcc'; TenantId = 'c0ffee00-0000-4000-8000-000000000001'; O… and what it printed"}

From Lab 1 of [Chapter 10 — Drift and Evidence for the ISSO](../../project-plans/developer-workbooks/non-person-identity/10-drift-and-evidence.md), run on the kit's fixtures ([the same output as text](https://github.com/WhalerMike/modernization-workbook/blob/main/data/kit-captures/npi/10-3.txt)); the lab's earlier steps come first.

**Evidence this step supports:** NIST SP 800-53 Rev. 5 CA-7, CM-3, AU-6; FedRAMP 20x KSIs KSI-MLA-EVC, KSI-CMT-LMC (step `S2.5` in [requirements-ch11.json](https://github.com/WhalerMike/modernization-workbook/blob/main/examples/non-person-identity/config/requirements-ch11.json)).

:::

<!-- pair:end -->

### Access reviews of owners

- App owners review their delegated and application permissions on a recurring cadence; the workbook recommends quarterly ([Book 02, Chapter 09](../b02-identity/09-building-the-entra-target.md#governing-service-principals)).
- Microsoft recommends reviewing owners every few months, and monitoring so that every app has at least two owners where possible ([Book 04, Chapter 05](../b04-access/05-applications-and-workload-identities.md#ownership)).
- Each attestation covers four things: the owners are still valid, the permissions are still needed, unused credentials are removed, and the record matches ([Book 04, Chapter 05](../b04-access/05-applications-and-workload-identities.md#governing-app-registrations)).
- Service principals in privileged roles also get the PIM access reviews from [Step 4b](#directory-roles).
- AD service accounts, gMSAs and dMSAs are certified by their two owners in a SailPoint certification campaign on the risk tier's cadence: quarterly for R1, twice a year for R2 and annually for R3. The owners confirm that the account is still needed, its owners and sponsor, its retriever group's members and its SPNs, and that it's in no privileged group; a revoke opens a ServiceNow task ([WD-166](../../about/decision-register.md#wd-166); the standard's [step S8](msa-request-pack.md#msa-standard-steps)).

### Decommissioning: disable first, then delete

The books' rule is to deactivate first so that nothing breaks silently, then revoke grants, remove credentials and delete ([Book 04, Chapter 05](../b04-access/05-applications-and-workload-identities.md#governing-app-registrations)). The mechanics, per type:

![Deactivate is on the app registration's command bar; the State field shows the result. Image: Microsoft Learn, [Deactivate an app registration](https://learn.microsoft.com/entra/identity/enterprise-apps/deactivate-app-registration), CC BY 4.0.](../../images/learn/identity-enterprise-apps-deactivate-app-registration/deactivate-app-registration.png){#fig-learn-deactivate-app-registration fig-alt="Screenshot of Deactivate app registration pane in Microsoft Entra admin center. Breadcrumb Home, App registrations; app title Test app 1. Command bar: Deactivate (outlined in red), Delete, Endpoints, Preview features. Left menu: Overview selected, Quickstart, Integration assistant, Diagnose and solve problems, then Manage with Branding & properties, Authentication (Preview), Certificates & secrets. Essentials: Display name Test app 1, Application (client) ID, Object ID, Directory (tenant) ID, Supported account types My organization only; Client credentials Add a certificate or secret, Redirect URIs, Application ID URI, Managed application in local directory Test app 1, and State Activated with a green check (outlined in red)."}

| Identity | Disable | Then delete |
|---|---|---|
| AD account or gMSA | Disable and move it to the holding OU; log the decision. SPNs depend on why it's going: a migration moves them to the replacement at the switch, because an SPN has one owner ([service account guide, A5](service-account-migration.md#migration-a)); a retirement with no replacement leaves them on the disabled account until the 90-day window ends | Delete 90 days after it's disabled, with no sign-in seen in that time, through the decommission ticket ([recommendation WD-167](../../about/decision-register.md#wd-167)). An account a dMSA superseded is the exception: it stays disabled and is never deleted ([service account guide, Migration B](service-account-migration.md#migration-b)). Check for SPN dependencies first ([Book 06, R02](../b06-data-platform/r02-estate-discovery-and-consolidation-gate.md)) and for LDAP-bind dependencies ([Book 06, R08](../b06-data-platform/r08-application-chain-and-connection-strings.md)) |
| App registration (all tenants) | **Deactivate.** New tokens stop at once; existing tokens stay valid until they expire; configuration is kept. Remove other owners first, so only an administrator can reactivate it[^npi-deactivate] | Delete: soft-deleted and restorable for 30 days.[^npi-restore-app] Multitenant app objects aren't hard-deleted automatically after 30 days and must be removed by hand[^npi-recover] |
| Service principal (this tenant) | Set **Enabled for users to sign-in?** to No (`accountEnabled=false`), which blocks tokens in this tenant only[^npi-deactivate] | Delete. A restore brings the configuration back except its policies, such as Conditional Access[^npi-restore-sp] |
| User-assigned managed identity | Remove its role assignments | Delete the Azure resource. Soft-deleted managed identity service principals can't be recovered by customers[^npi-restore-sp] |
| Agent identity or blueprint | Disable (a sponsor can, but can't re-enable) | Delete: a blueprint deletion cascades to its agent identities asynchronously, restorable for 30 days ([Book 17, Chapter 05](../b17-ai-identity/05-owners-sponsors-and-lifecycle.md#retirement)) |

: Disable first, then delete {.striped .hover}

![Turn off first, delete later.](../../images/diagrams/guides/art/npi-impl-off-then-delete.png){#fig-npi-impl-off-then-delete fig-alt="Turn Off First. Delete Later. How long can you still get it back? An AD account: Turn it off. Keep it 90 days. Then delete it. An app: Turn it off. No new tokens. Deleted by mistake? 30 days to restore. A managed identity: Take away its access first. Once deleted, you cannot get it back. An AI agent: A sponsor can turn it off, but not on. Deleted by mistake? 30 days to restore. Tokens it already has still work for a while: Turning it off stops only the new ones. An account that a dMSA replaced is different: it stays off and is never deleted."}

In the Entra audit log, a deactivation or reactivation appears as **Update application** with the `isDisabled` property's old and new values.[^npi-deactivate] File that entry with the decision record.

![The audit entry to file with the decision: IsDisabled with its old and new values (here a reactivation). Image: Microsoft Learn, [Deactivate an app registration](https://learn.microsoft.com/entra/identity/enterprise-apps/deactivate-app-registration), CC BY 4.0.](../../images/learn/identity-enterprise-apps-deactivate-app-registration/audit-log-details.png){#fig-learn-audit-log-details fig-alt="Screenshot showing audit log details for application deactivation with isDisabled property changes. Audit Log Details pane with tabs Activity, Target(s) and Modified Properties, the last selected. Table columns Target, Property Name, Old Value, New Value. Row 1: Test app 1, IsDisabled, old value [true], new value [false]. Row 2: Test app 1, Included Updated Properties (truncated), no old value, new value 'IsDisabled'."}

::: {.callout-important}
## Validate (G6 Lifecycle)
- **VK-NPI-01** runs weekly. A new zero-owner or single-owner app opens a ticket the same week ([Book 04, Chapter 06](../b04-access/06-who-decides-access.md#ownership-changes-and-orphaned-apps)).
- **VK-NPI-02** runs weekly. No production credential expires unplanned.
- **VK-NPI-08**: no agent identity without a confirmed sponsor beyond the ten-business-day grace period ([Book 17, Chapter 05](../b17-ai-identity/05-owners-sponsors-and-lifecycle.md#when-the-sponsor-moves-or-leaves)).
- **VK-NPI-09** (*optional, preview*; off by default, run it with `-IncludePreview`): every service principal with no sign-in in N days (the workbook recommends 90, *design guidance*) is in an orphan or decommission ticket. The check is preview because its API is.
- One test owner change and one test decommission have run end to end and left their records.
- Requirements: AC-2(3), AC-6(7), AU-6 and CA-7; KSIs KSI-IAM-AAM, IAM-JIT and IAM-SUS (AC-2(3)), KSI-IAM-AAM and IAM-JIT (AC-6(7)), KSI-MLA-RVL (AU-6) and KSI-MLA-EVC (CA-7) ([evidence](#evidence)).
:::

<!-- labs:begin try-g6 (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-tip}
## Try it: G6 Lifecycle
- **On a laptop, no tenant:** [Chapter 02, Lab 1](../../project-plans/developer-workbooks/non-person-identity/02-ownership-and-the-orphan-rule.md#lab-1-fixtures-no-tenant) of *Ownership and the Orphan Rule*
- **In test tenant:** [Chapter 02, Lab 2](../../project-plans/developer-workbooks/non-person-identity/02-ownership-and-the-orphan-rule.md#lab-2-test-tenant)
- **As training:** [Module 2: Owners, sponsors and the orphan rule](../../training/non-person-identity/02-owners-and-the-orphan-rule.md), with a knowledge check
- **On a laptop, no tenant:** [Chapter 10, Lab 1](../../project-plans/developer-workbooks/non-person-identity/10-drift-and-evidence.md#lab-1-fixtures-no-tenant) of *Drift and Evidence for the ISSO*
- **In test tenant:** [Chapter 10, Lab 2](../../project-plans/developer-workbooks/non-person-identity/10-drift-and-evidence.md#lab-2-test-tenant)
- **As training:** [Module 10: Find drift and file the evidence](../../training/non-person-identity/10-drift-and-evidence.md), with a knowledge check
- **On a laptop, no tenant:** [Chapter 13, Lab 1](../../project-plans/developer-workbooks/non-person-identity/13-workload-identity-across-aws-govcloud-and-oci.md#lab-1-fixtures-no-account-or-tenancy) of *Workload Identity Across AWS GovCloud (US) and OCI*
- **In test account and tenancy:** [Chapter 13, Lab 2](../../project-plans/developer-workbooks/non-person-identity/13-workload-identity-across-aws-govcloud-and-oci.md#lab-2-test-account-and-tenancy)
- **As training:** [Module 14: Workload identity across AWS GovCloud (US) and OCI](../../training/non-person-identity/14-workload-identity-across-aws-govcloud-and-oci.md), with a knowledge check
:::

<!-- labs:end -->

## SQL Server service and application principals {#sql-server}

SQL Server follows the same logic, and [Book 06](../b06-data-platform/index.md) carries it:

- **The engine's service account.** A gMSA or domain service account works only while AD is authoritative ([Book 06, Chapter 02](../b06-data-platform/02-why-the-inheritance-must-end.md#driver-three-the-service-account-credential-problem)). Arc doesn't replace the Windows account the service runs as. It changes the identity Entra ID and Azure see ([Book 06, Chapter 09](../b06-data-platform/09-what-arc-provides-to-sql-server.md#the-managed-identity-and-the-service-account)).
- **The instance's Entra identity.** On SQL Server 2025 it's the Arc server's system-assigned managed identity, with no credential to manage. On SQL Server 2022 it's an app registration whose Key Vault certificate rotates automatically only when both the certificate and the app registration are service-managed, and otherwise needs a named renewal owner (same section). [Runbook R04](../b06-data-platform/r04-arc-deployment-and-managed-identity.md) deploys it.
- **Application principals.** ETL, reporting and API back ends replace SQL Authentication logins with `FROM EXTERNAL PROVIDER` logins for Entra applications: a managed identity first, a certificate in Key Vault where a credential is unavoidable, and a client secret only as a documented exception ([Book 06, Chapter 11](../b06-data-platform/11-three-principal-types.md#type-3-entra-service-principal-login)).
- **The same parallel run, for SQL logins and database principals.** Create the new login, validate it, disable the old SQL login, observe for 30 days with audit evidence, then drop it ([Book 06, Chapter 11](../b06-data-platform/11-three-principal-types.md#the-parallel-run-migration-pattern)). It's the database side of Step 5's 30-day parallel run: the old login is dropped after its 30 days, while an AD service account the change replaces is disabled after its own 30-day run and deleted only after 90 days disabled ([recommendation WD-167](../../about/decision-register.md#wd-167)). [Chapter 19](../b06-data-platform/19-connection-string-migration.md) covers connection strings.

Join every SQL application principal to its record in Step 1, and run VK-NPI-02 and VK-NPI-05 over them like any other service principal.

## AI agents {#ai-agents}

AI agents are non-person identities and follow this guide, with these additions from [Book 17](../b17-ai-identity/index.md):

- **Sponsors and blueprints.** A sponsor is required when an agent identity or blueprint is created. The blueprint holds the credentials and is the credential boundary: one disable, grant revocation or Conditional Access policy on it reaches every agent created from it ([Book 17, Chapter 04](../b17-ai-identity/04-kinds-of-ai-identity.md#the-object-model)). The workbook's recommended rule: an HR-mastered federal sponsor, a small dynamic sponsoring group, a technical owner who isn't the sponsor, and an inventory record that names the same sponsor ([Book 17, Chapter 05](../b17-ai-identity/05-owners-sponsors-and-lifecycle.md#the-programs-rule-two-named-humans-and-a-record)).
- **The technical owner is the one exception to the two-people field.** For an AI agent, Book 17 allows one named person or the deployment service's identity, never the sponsor, in place of the two named people the record asks for elsewhere ([Book 17, Chapter 05](../b17-ai-identity/05-owners-sponsors-and-lifecycle.md#the-programs-rule-two-named-humans-and-a-record)).
- **Creation is gated.** Set **Users can create agent blueprints** to No, the agent analog of MS.AAD.5.1v1. Run a production handshake before any agent goes live ([Book 17, Chapter 05](../b17-ai-identity/05-owners-sponsors-and-lifecycle.md#creation)).
- **Credentials.** Blueprint credentials in the Step 3 order, with no secret on a production blueprint ([Book 17, Chapter 06](../b17-ai-identity/06-credentials-and-least-privilege.md#no-stored-secrets)). An agent that calls a tool with an API key bypasses Entra ID entirely. Record each key as an exception, with an owner, a vault and a rotation date ([Book 17, Chapter 06](../b17-ai-identity/06-credentials-and-least-privilege.md#when-the-agent-reaches-something-entra-doesnt-protect)).
- **Recertification by expiry.** Access through access packages with end dates, so a sponsor who does nothing removes access ([Book 17, Chapter 05](../b17-ai-identity/05-owners-sponsors-and-lifecycle.md#recertification-expiry-is-the-review)).
- **Availability, as Book 17 states it** ([Chapter 04](../b17-ai-identity/04-kinds-of-ai-identity.md#release-stage-licensing-and-government-clouds); [Chapter 05](../b17-ai-identity/05-owners-sponsors-and-lifecycle.md#release-stage-and-government-cloud-availability)):

  | Capability | Stage | GCC |
  |---|---|---|
  | Agent ID platform: blueprints, agent identities, sponsors | Generally available since April 2026 | A documented partial subset |
  | Sponsor lifecycle workflows | Generally available since May 2026 | Available |
  | Agent targeting in Conditional Access; the agent risk condition | Preview | Available for agents with delegated access |
  | Agent's user account | Preview, Frontier program tenants only | — |
  | Agent 365 FedRAMP High authorization | Pending as of October 1, 2026 | — |

  Where an agent feature isn't available, run this guide's lifecycle on the service principals the agents run as.

## Control states, change safety and assessment mapping {#npi-control-states}

The blocks below follow [Book 00, Appendix D](../b00-orientation/appendix-d-control-states-and-evidence.md) and point back to the gates that already do the work.

**Control states.** <!-- Book 00, Appendix D: Designed, Configured, Enforced, Evidenced, Operated -->

| State | This page | Evidence |
|---|---|---|
| Designed | [Prerequisites](#prerequisites) (the record and its fields); [G2 Decision](#step-2-decide-each-identitys-target) | The agreed record fields; each identity's target and date, approved by its owner |
| Configured | [G3 Credential rules](#step-3-set-the-credential-rules); [G4](#step-4-cut-privilege) workload identity policies in report-only | The application management policy export; the policy files and their report-only results |
| Enforced | G3's policy on from its effective date; G4's workload identity policies switched to On; [G5](#step-5-convert-with-a-parallel-run) legacy accounts disabled after the parallel run | The enforcing state in the exports; the exception register; the disabled objects' IDs in the record |
| Evidenced | Each gate's **Validate** (VK-NPI-01 to 10) | Each check's output with its date, tenant and check version; ScubaGear MS.AAD.5.x results |
| Operated | [G6 Lifecycle](#step-6-run-the-lifecycle) | Weekly VK-NPI-01 and 02 runs; owner-change, orphan and decommission tickets; access review results |

A finding this page addresses is ready for closure when every applicable state has evidence; the authorizing official or assessor decides.

**How-template coverage.**

| Subsection | Where this guide covers it |
|---|---|
| Prerequisites | [Prerequisites](#prerequisites): record, roles, licenses; Workload ID Premium |
| Pilot | G4's workload identity policies start with Tier 1 single-tenant service principals; G5 converts high-risk accounts in the first wave |
| Report-only or audit phase | G4's workload identity policies report-only first, results read in the service principal sign-in logs; G1 and G2 change nothing |
| Enforcement | G3's policy effective date; G4's switch to On; G5's disable after 30 days |
| Rollback | [Rollback](#rollback) |
| Exclusions | G3's secret exceptions (approved, at most six months); G4's justified high-privilege grants; managed identities and multitenant apps, which workload identity policies can't cover. Emergency access accounts are human accounts and aren't in this track's policies |
| Telemetry | Service principal sign-in logs, audit entries for credential adds and `isDisabled` changes, routed to the SIEM ([Evidence](#evidence)) |
| Evidence | [Evidence](#evidence) and its checklist |
| Day-two ownership | G6: two named owners and a sponsor per identity; the identity governance office for orphans; weekly checks |

: Where each How-template subsection is covered {.striped .hover}

**Change safety**

| Ring | Scope | Exit criteria |
|---|---|---|
| 0 | The track's own automation identities (the check and write apps) | Checks run on certificates, no secrets; the write path's plan and apply manifests recorded |
| 1 | Tier 1 single-tenant service principals, report-only (G4) and the first G5 wave of high-risk accounts | Report-only results reviewed with no legitimate sign-in that would be blocked; 30-day parallel run clean |
| 2 | Remaining service principals and service accounts, wave by wave | Each wave's parallel run clean; VK-NPI-03 and 06 show the wave converted |
| 3 | The tenant-wide default policy for every new registration (G3) | VK-NPI-02 shows no new credential past the cap |

- **Emergency access:** not applicable to workload identity policies, which target service principals only; the emergency accounts' exclusion is the [privileged access guide's G2](privileged-access-implementation.md#step-2-build-and-test-emergency-access-first).
- **Change window:** each write is a reviewed plan approved by its SHA-256 and applied by a person under a change record ([Evidence](#evidence), CM-3) *(design guidance)*.
- **Backout triggers:** a workload's sign-in or token-exchange failure during the parallel run, or a production credential expiring unplanned, set in the wave's change record before it starts *(the workbook's recommendation, [WD-150](../../about/decision-register.md#wd-150), so each change has a way back when something fails)*.
- **Post-change validation:** the gate's **Validate** checks after each wave, and the new identity's sign-ins in the service principal sign-in log.

::: {.callout-note appearance="simple"}
## Assessment mapping {#npi-assessment-mapping}
- **Microsoft Zero Trust pillar:** Identity (workload identities); Apps
- **CISA ZTMM pillar:** Identity; Applications and Workloads
- **Depends on:** the privileged access track for PIM and reviews of privileged service principals ([privileged access guide](privileged-access-implementation.md)); the cryptographic architecture for workload certificates ([Book 07](../b07-pki/index.md)); SecOps for the sign-in and audit logs ([Book 12, Chapter 03](../b12-security-operations/03-identity-telemetry.md))
- **Attack chain interrupted:** Credential Access (no stored secrets to steal, Kerberoastable passwords replaced), Persistence (orphaned identities and credentials added by an owner found and removed), Privilege Escalation (standing high-privilege grants cut)
:::

## Dangers and how to avoid them {#dangers}

| Danger | What goes wrong | Mitigation |
|---|---|---|
| **The owner is a credential holder** | Every name in Owners can add a credential and act as the app ([Book 04, Chapter 05](../b04-access/05-applications-and-workload-identities.md#ownership)) | Owners hold only the two people who configure the app; business approvers go in the registry; lock sensitive properties |
| **"Disabled" isn't revoked** | Tokens already issued stay valid after deactivation or grant removal[^npi-deactivate] ([Book 04, Chapter 05](../b04-access/05-applications-and-workload-identities.md#admin-consent)) | For an incident, deactivate and also rotate or remove credentials; plan for the token lifetime |
| **Deleting too soon** | A deleted service principal's restore doesn't bring back its Conditional Access policies; managed identity service principals can't be restored by customers[^npi-restore-sp] | Disable first; delete after the observation period with the decision recorded (90 days for an AD service account, [WD-167](../../about/decision-register.md#wd-167)) |
| **A renewed certificate nobody uploaded** | The vault renews; the app registration keeps the old certificate and fails at expiry[^npi-sql-rotate] | Automate the upload; VK-NPI-02 at 60 days |
| **Federation trusts too much** | A broad subject lets every workload on that issuer in; a wrong subject fails only at runtime ([Book 02, Chapter 09](../b02-identity/09-building-the-entra-target.md#workload-identity-federation)) | Exact subjects per branch or environment; approve each credential as a change; test the exchange |
| **One managed identity, many processes** | On an Arc server every permitted process presents the same principal ([Book 06, Chapter 11](../b06-data-platform/11-three-principal-types.md#type-3-entra-service-principal-login)) | Treat one login per server as the unit of attribution; keep the local group small |
| **Workload Conditional Access assumed to cover everything** | Group-assigned, multitenant and managed identity principals are silently out of scope ([Book 04, Chapter 05](../b04-access/05-applications-and-workload-identities.md#conditional-access-for-workload-identities)) | Assign directly; VK-NPI-04; govern the rest through permissions and reviews |
| **Privileged service principals treated as ordinary apps** | A service principal with a highly privileged role is a control-plane asset[^npi-privileged] | VK-NPI-05; time-bound assignments; administer from Tier 0 systems only |
| **The agent built by whoever was there** | By default the creator becomes sponsor and blueprint owner ([Book 17, Chapter 05](../b17-ai-identity/05-owners-sponsors-and-lifecycle.md#what-creation-sets-automatically)) | Blueprint creation set to No; production handshake sets the sponsor and owner explicitly |

: Dangers in the non-person identity track {.striped .hover}

## Evidence {#evidence}

The mapping is the program's, from the books cited. Where a book maps a control, that book governs. The Gate column names the validation that produces each row's evidence; the workbook's chapters map each kit output to its row.

| Requirement | Gate | What this track does | Evidence to file | KSI it aligns to | Book |
|---|---|---|---|---|---|
| AC-2 Account Management; AC-2(3) Disable Accounts | G1, G6 | Non-person identities are a defined account type with an owner and a sponsor; orphaned and retired identities are disabled | The Step 1 record; owner-change and decommission tickets; VK-NPI-01 and VK-NPI-08 runs | KSI-IAM-SNU, KSI-IAM-JIT (AC-2); KSI-IAM-AAM, IAM-JIT, IAM-SUS (AC-2(3)) | [Book 17, App. A](../b17-ai-identity/appendix-a-requirements-mapping.md#account-management-and-access-ac); [Book 02, Ch. 10](../b02-identity/10-migrating-and-governing.md#compliance-manager-and-the-fedramp-20x-indicators) |
| AC-6 Least Privilege; AC-6(5) Privileged Accounts; AC-6(7) Review | G4, G6 | Scoped grants; no standing privileged roles; reviews of privileged service principals | VK-NPI-05 and VK-NPI-07 runs with justifications; PIM access review results | KSI-IAM-ELP, KSI-IAM-JIT (AC-6); KSI-IAM-JIT, IAM-SNU (AC-6(5)); KSI-IAM-AAM, IAM-JIT (AC-6(7)) | [Book 17, App. A](../b17-ai-identity/appendix-a-requirements-mapping.md#account-management-and-access-ac); [Book 02, App. A](../b02-identity/appendix-a-federal-requirements-crosswalk.md#nist-sp-800-53-rev.-5-control-mapping) |
| IA-4 Identifier Management | G1 | Each identity has its own identifier, joined to its record and never reused | The record, keyed by object ID and system ID | KSI-IAM-ELP, KSI-IAM-JIT | [Book 17, App. A](../b17-ai-identity/appendix-a-requirements-mapping.md#identification-and-authentication-ia) |
| CM-8 System Component Inventory | G1 | Every non-person identity is in one register, joined to the system inventory or CMDB | The Step 1 record; VK-NPI-06 and VK-NPI-07 runs | KSI-PIY-GIV | [Book 13, App. A](../b13-governance/appendix-a-requirements-mapping.md) |
| IA-5 Authenticator Management; IA-5(2) | G2, G3, G5 | Managed identities and federation first; certificates in a vault and rotated; no new secrets | The application management policy export; VK-NPI-02 and VK-NPI-03 runs, and VK-NPI-10 runs for AWS GovCloud (US) and OCI; the rotation calendar | KSI-IAM-APM (IA-5); KSI-IAM-SNU, KSI-SVC-ASM (IA-5(2)) | Same; [Book 04, Ch. 05](../b04-access/05-applications-and-workload-identities.md#governing-app-registrations) |
| SC-12 Cryptographic Key Establishment and Management; SC-17 Public Key Infrastructure Certificates | G3 | Workload certificates come from the vault and are renewed with an owner's approval | The rotation plan and its applied changes; VK-NPI-02 runs | KSI-SVC-ASM | [Book 13, App. A](../b13-governance/appendix-a-requirements-mapping.md); [Book 07](../b07-pki/index.md) |
| IA-9 Service Identification and Authentication (in no baseline, so tailored in) | G4, G5 | Services and workloads authenticate as themselves to Entra ID | Graph permission grants per workload identity; the service principal sign-in log | None: no indicator lists IA-9 | [Book 17, App. A](../b17-ai-identity/appendix-a-requirements-mapping.md#identification-and-authentication-ia); [companion guide](attribute-driven-migration.md#federal-requirements) |
| CM-3 Configuration Change Control | G3 to G6 | Every write is a reviewed plan, approved by its SHA-256, sent by a person and recorded | The approved plan; the apply run's manifest | KSI-CMT-LMC, KSI-CMT-RVP | [Book 13, App. A](../b13-governance/appendix-a-requirements-mapping.md) |
| AU-2, AU-6, AU-12 | G5, G6 | Service principal sign-ins, credential changes and deactivations are logged and reviewed | Logs routed out of Entra ID to the SIEM; audit entries for credential adds and `isDisabled` changes | KSI-MLA-LET (AU-2, AU-12); KSI-MLA-RVL (AU-2, AU-6); KSI-MLA-OSM (AU-2) | [Book 17, App. A](../b17-ai-identity/appendix-a-requirements-mapping.md#audit-monitoring-and-assessment-au-ca-si); [Book 12, Ch. 03](../b12-security-operations/03-identity-telemetry.md) |
| CA-7 Continuous Monitoring | G6 | The checks run on the continuous monitoring cadence and their drift is reviewed | Each run's output with its date, tenant and check version | KSI-MLA-EVC | [Book 13, App. A](../b13-governance/appendix-a-requirements-mapping.md) |
| CISA SCuBA MS.AAD.5.1v1 to 5.3v1 (BOD 25-01 required): app registration limited to administrators, user consent restricted, admin consent workflow configured | Prerequisites; G1 | Users can't register apps or consent beyond low-classified permissions; the workflow is the intake | ScubaGear report | KSI-IAM-ELP, through AC-6, to which Book 02 maps MS.AAD.5.1v1 (design guidance) | [Book 02, App. A](../b02-identity/appendix-a-federal-requirements-crosswalk.md#the-crosswalk-identity-controls); [Book 04, Ch. 05](../b04-access/05-applications-and-workload-identities.md#consent) |
| CISA SCuBA MS.AAD.5.5v1 to 5.7v1 (SHOULD, ScubaGear 2.0.0): no app passwords, password and certificate lifetimes capped | G3 | The application management policy | ScubaGear report; VK-NPI-02 | KSI-SVC-ACM, through CM-6 (design guidance) | [Book 17, Ch. 06](../b17-ai-identity/06-credentials-and-least-privilege.md#enforcing-the-order) |
| CISA SCuBA MS.AAD.9.1v1, risky AI agents blocked: a BOD 25-01 required configuration since CISA's December 11, 2026 update | [AI agents](#ai-agents) | Enforced where the agent risk condition (preview) and its licenses are available; otherwise reported as an explained deviation with the authorizing official's risk acceptance | ScubaGear result | KSI-IAM-ELP, through AC-3 (design guidance) | [Book 17, Ch. 06](../b17-ai-identity/06-credentials-and-least-privilege.md#enforcing-the-order) |

: Evidence for the non-person identity track {.striped .hover}

The indicators for IA-4, IA-5, IA-9, AC-2(3), AC-6(5), AC-6(7) and AU-6 are the ones in [Book 13, Appendix A](../b13-governance/appendix-a-requirements-mapping.md#controls-behind-service-accounts-and-other-non-person-identities), the workbook's one control-to-indicator table, re-read from FedRAMP on November 20, 2026 ([recommendation WD-169](../../about/decision-register.md#wd-169)); where a row here differs, that table governs.

KSIs are FedRAMP 20x indicators for cloud service providers. The KSI column names the indicators whose related controls, as FedRAMP lists them, include the row's control or one of its enhancements; which evidence supports which indicator is the program's mapping (design guidance).[^npi-ksi] The agency authorizes its own system and lines this evidence up with what its providers report against KSIs; it doesn't report KSIs itself ([Book 00, Appendix B](../b00-orientation/appendix-b-engagement-archetype.md)).

Run the checks on the continuous monitoring cadence and file their output with the date, the tenant and the check version. The scheduled drift comparison in [Book 02, Chapter 10](../b02-identity/10-migrating-and-governing.md#git-based-drift-detection) is where a regression shows up as an issue.

**Evidence checklist**

- [ ] **Configuration:** the application management policy export, the workload identity policy files, and the Step 1 record, in the evidence store
- [ ] **Operational:** VK-NPI runs on the continuous monitoring cadence; service principal sign-in and audit logs in the SIEM, with their retention
- [ ] **Test:** each gate's **Validate** result, and the test owner change and test decommission from G6, with expected and observed outcome, date and tester
- [ ] **Exception:** secret exceptions, justified high-privilege grants and dated password-never-expires exceptions, each with its approver and expiry
- [ ] **Assessor-ready artifact:** the ScubaGear report and the period's filed check outputs, traceable to the four above

## Rollback

| Step | Rollback |
|---|---|
| 1 Inventory | Nothing to roll back: read-only |
| 2 Decision | Re-decide; the record keeps the history |
| 3 Credential rules | Per-application policy exception with an end date, in the exception register |
| 4 Least privilege | Workload identity policy back to report-only; a removed grant restored through approval from the Step 1 export |
| 5 Conversion | Re-enable the legacy account and revert the application's configuration (Book 02 Phase 4) |
| 6 Decommission | Reactivate the app registration or re-enable the service principal; restore a deleted object within 30 days, then re-create its Conditional Access assignments |

: Rollback by step {.striped .hover}

## Checklist

- [ ] CMDB named as this track's source of truth; record fields agreed
- [ ] Every non-person identity inventoried and joined to a record with two owners and a federal sponsor (VK-NPI-01, 06, 07, 08, 10)
- [ ] A target and date for each; high-risk accounts in the first wave
- [ ] Application management policy on: no new secrets, certificates capped at 180 days; certificates in a vault with renewal uploaded (VK-NPI-02, 03); every AWS and OCI long-lived credential under a dated exception (VK-NPI-10)
- [ ] High-privilege grants justified or removed; Tier 1 single-tenant service principals assigned directly to workload identity policies (VK-NPI-04, 05)
- [ ] Parallel run complete; legacy accounts disabled, not deleted
- [ ] Owner change in the HR mover and leaver workflows; orphan check weekly; disable before delete
- [ ] ScubaGear MS.AAD.5.x results filed with the evidence

## Back to the books

[Attribute-Driven Migration guide](attribute-driven-migration.md#non-person-identity-track) · [Book 02, Chapter 09](../b02-identity/09-building-the-entra-target.md#modernizing-service-accounts) · [Book 02, Chapter 10](../b02-identity/10-migrating-and-governing.md#phase-4-service-account-modernization) · [Book 04, Chapter 05](../b04-access/05-applications-and-workload-identities.md) · [Book 04, Chapter 06](../b04-access/06-who-decides-access.md) · [Book 06](../b06-data-platform/index.md) · [Book 17](../b17-ai-identity/index.md) · [Ansible guide: the controller as a non-person identity](ansible-configuration-automation.md#credentials-and-the-controllers-identity)

<!-- revisions:start: generated by scripts/generate_revisions.py from data/editions.yml; edit those, not this section -->

## Version and revision history {#version-history}

**Version 2.5**, in [edition 2026.12.4](../../about/archive.md#edition-2026-12-4) (December 10, 2026). Every edition is kept on the [Archive](../../about/archive.md) page; every change between editions is in the [commit history](https://github.com/WhalerMike/modernization-workbook/commits/main/docs/books/guides/non-person-identity-implementation.md).

| Version | Edition | Date | Changes |
|---|---|---|---|
| 2.5 | [2026.12.4](../../about/archive.md#edition-2026-12-4) | 2026-12-10 | Record edition 2026.12.3: ZTA and Book 11 decks re-recorded, zta-results -Detail ([#1004](https://github.com/WhalerMike/modernization-workbook/pull/1004)) |
| 2.4 | [2026.12.3](../../about/archive.md#edition-2026-12-3) | 2026-12-10 | Record edition 2026.12.2: the 8 re-recorded decks ([#988](https://github.com/WhalerMike/modernization-workbook/pull/988)) |
| 2.3 | [2026.12.2](../../about/archive.md#edition-2026-12-2) | 2026-12-06 | Record edition 2026.12.1: every deck with a video, and the narration audio on a companion Release ([#986](https://github.com/WhalerMike/modernization-workbook/pull/986)) |
| 2.2 | [2026.12.1](../../about/archive.md#edition-2026-12-1) | 2026-12-06 | Record edition 2026.12: 42 re-recorded decks, every published deck and the Word editions ([#983](https://github.com/WhalerMike/modernization-workbook/pull/983)) |
| 2.1 | [2026.12](../../about/archive.md#edition-2026-12) | 2026-12-05 | Record Release 2.0 (edition 2026.11.5, the baseline) ([#494](https://github.com/WhalerMike/modernization-workbook/pull/494)); Held items, plans and reference: plan ID prefixes, external owners, pilot link, 2016 exception, crosswalk links and claims log ([#498](https://github.com/WhalerMike/modernization-workbook/pull/498)); Approve 43 gated pages (Nov 9, after the held items and Source watch) ([#514](https://github.com/WhalerMike/modernization-workbook/pull/514)); Provider notices: AWS plan wording in the kit; labs box wording in the guides ([#538](https://github.com/WhalerMike/modernization-workbook/pull/538)); gMSA coverage from Microsoft Learn, and a service account migration guide ([#533](https://github.com/WhalerMike/modernization-workbook/pull/533)); ZTA closure, Phase 4: implementation guides carry control states, change safety and evidence ([#571](https://github.com/WhalerMike/modernization-workbook/pull/571)); Decisions of November 11, 2026: record and apply ([#584](https://github.com/WhalerMike/modernization-workbook/pull/584)); Windows Server 2025 retirements: one status table, dMSA requirements, coexistence ([#618](https://github.com/WhalerMike/modernization-workbook/pull/618)); and 35 more ([all changes](https://github.com/WhalerMike/modernization-workbook/compare/edition-2026.11.5...edition-2026.12)) |
| 2.0 | [2026.11.5](../../about/archive.md#edition-2026-11-5) | 2026-11-08 | Release 2.0, the baseline: checked against every other book; Draft becomes Baseline; Edition 2026.11.4: record the edition and point deck links at it ([#362](https://github.com/WhalerMike/modernization-workbook/pull/362)); Fix confirmed crosswalk errors in guides and explainers ([#406](https://github.com/WhalerMike/modernization-workbook/pull/406)); Guides and explainers: fix inconsistency findings (Oracle platform, Wave 2 count, emergency class, name change, contractor source) ([#442](https://github.com/WhalerMike/modernization-workbook/pull/442)); Decisions pass: guides, reference and training ([#455](https://github.com/WhalerMike/modernization-workbook/pull/455)); Approve 116 gated pages (Nov 7); fix RMF map stale-review test ([#457](https://github.com/WhalerMike/modernization-workbook/pull/457)); Nov 8 fixes: Start Here about 7 minutes; BOD 25-01 reporting methods per CISA; EO 14144 4(c) in Book 08; SP access review stage ([#466](https://github.com/WhalerMike/modernization-workbook/pull/466)); Approve four gated pages (Nov 8) ([#478](https://github.com/WhalerMike/modernization-workbook/pull/478)); and 3 more ([all changes](https://github.com/WhalerMike/modernization-workbook/compare/edition-2026.11.4...edition-2026.11.5)) |
| 1.5 | [2026.11.4](../../about/archive.md#edition-2026-11-4) | 2026-11-05 | Deck and audio links point at edition 2026.11.4 |
| 1.4 | [2026.11.3](../../about/archive.md#edition-2026-11-3) | 2026-11-05 | NPI: apply the November 3 decisions on the discrepancies ([#338](https://github.com/WhalerMike/modernization-workbook/pull/338)); Review gate: Mike's approval of the 15 implementation guides gated on November 3 ([#348](https://github.com/WhalerMike/modernization-workbook/pull/348)) |
| 1.3 | [2026.11.2](../../about/archive.md#edition-2026-11-2) | 2026-11-02 | Labs: one page that lists every lab, and "Try it" links in the guides ([#290](https://github.com/WhalerMike/modernization-workbook/pull/290)); Non-Person Identity: federal requirements and KSIs for every scripted step ([#313](https://github.com/WhalerMike/modernization-workbook/pull/313)); Non-Person Identity implementation guide: a two-part narrated deck series with videos ([#321](https://github.com/WhalerMike/modernization-workbook/pull/321)); Non-Person Identity learning path: ten modules ([#324](https://github.com/WhalerMike/modernization-workbook/pull/324)) |
| 1.2 | [2026.11.1](../../about/archive.md#edition-2026-11-1) | 2026-11-01 | Edition 2026.11: record the edition, and publish the four gate-level decks and videos ([#282](https://github.com/WhalerMike/modernization-workbook/pull/282)) |
| 1.1 | [2026.11](../../about/archive.md#edition-2026-11) | 2026-11-01 | Move the decks and narration audio out of git, onto edition 2026.10 ([#260](https://github.com/WhalerMike/modernization-workbook/pull/260)); Retire Research: move each page to a home by type (guides, training, reference, evaluations, explainers) ([#269](https://github.com/WhalerMike/modernization-workbook/pull/269)) |
| 1.0 | [2026.10](../../about/archive.md#edition-2026-10) | 2026-10-31 | First edition (2 merged changes since the guide began) |

: Versions of this guide, newest first {.striped .hover}

<!-- revisions:end -->

[^npi-amp]: Microsoft Learn, "Configure restrictions on how applications can be configured" (application management policies; Security Administrator plus Cloud Application Administrator or Application Administrator), <https://learn.microsoft.com/entra/identity/enterprise-apps/configure-app-management-policies> (accessed Oct 29, 2026, as verified for the [companion guide](https://github.com/WhalerMike/modernization-workbook/blob/main/docs/books/guides/_verification/attribute-driven-migration.md)).
[^npi-wid-faq]: Microsoft Learn, "Frequently asked questions about Microsoft Entra Workload ID," sections "What are Workload ID Premium features, and which are free?," "How many licenses do I need?" and "Can I get a free trial of Workload ID Premium?," <https://learn.microsoft.com/entra/workload-id/workload-identities-faqs> (accessed Oct 29, 2026).
[^npi-signin-lic]: Microsoft Learn, "signIn resource type" (a Microsoft Entra ID P1 or P2 license is required to download sign-in logs by using the Microsoft Graph API) and "Microsoft Entra licensing," "Microsoft Entra monitoring and health" (sign-in and audit logs available in the portal with Free), <https://learn.microsoft.com/graph/api/resources/signin> and <https://learn.microsoft.com/entra/fundamentals/licensing> (accessed Nov 7, 2026).
[^npi-pim-review]: Microsoft Learn, "Create an access review of Azure resource and Microsoft Entra roles in PIM," Prerequisites (Privileged Role Administrator to create reviews of Entra roles; service principal reviews need Workload ID Premium plus Entra ID P2 or ID Governance), <https://learn.microsoft.com/entra/id-governance/privileged-identity-management/pim-create-roles-and-resource-roles-review> (accessed Oct 29, 2026).
[^npi-sp-secure]: Microsoft Learn, "Securing service principals in Microsoft Entra ID," "Challenges and mitigations" ("Access reviews for service principals assigned to privileged roles: This functionality is in preview"), <https://learn.microsoft.com/entra/architecture/service-accounts-principal> (accessed Nov 8, 2026).
[^npi-sptype]: Microsoft Learn, Microsoft Graph `servicePrincipal` properties, `servicePrincipalType` (Application, ManagedIdentity, Legacy, ServiceIdentity for an agent identity, SocialIdp), <https://learn.microsoft.com/graph/templates/bicep/reference/serviceprincipals?view=graph-bicep-1.0> (accessed Oct 29, 2026).
[^npi-mi-find]: Microsoft Learn, "Securing managed identities in Microsoft Entra ID," "Find managed identity service principals in Microsoft Entra ID," <https://learn.microsoft.com/entra/architecture/service-accounts-managed-identities> (accessed Oct 29, 2026).
[^npi-mi-faq]: Microsoft Learn, "Managed identities for Azure resources frequently asked questions," "Do managed identities have a backing app object?," <https://learn.microsoft.com/entra/identity/managed-identities-azure-resources/managed-identities-faq> (accessed Oct 29, 2026).
[^npi-rbac-wid]: Microsoft Learn, "Overview of role-based access control in Microsoft Entra ID," "Govern access for workload identities" (custom security attributes for a filterable inventory and ABAC; PIM access reviews of service principals; app instance property lock), <https://learn.microsoft.com/entra/identity/role-based-access-control/custom-overview> (accessed Oct 29, 2026).
[^npi-sp-props]: Microsoft Learn, "servicePrincipal resource type" (Microsoft Graph v1.0: `tags`, custom strings to categorize and identify the service principal, filterable, joined with the application's tags; `notes`, free text for operational purposes, at most 1,024 characters) and "Update servicePrincipal" (available in the global service, which Microsoft 365 GCC tenants use, and in the US Government clouds), <https://learn.microsoft.com/graph/api/resources/serviceprincipal>; "Microsoft Graph national cloud deployments" ("If you're working in a Microsoft 365 GCC environment, continue using the worldwide endpoints"), <https://learn.microsoft.com/graph/deployments>, both accessed November 25, 2026.
[^npi-az-tags]: Microsoft Learn, "Tag support for Azure resources," Microsoft.ManagedIdentity (`userAssignedIdentities` supports tags; `Identities` doesn't), <https://learn.microsoft.com/azure/azure-resource-manager/management/tag-support>, accessed November 25, 2026. That a managed identity's service principal can't be modified directly: [Book 04, Chapter 05](../b04-access/05-applications-and-workload-identities.md#two-objects-for-one-application), from Learn's "Application and service principal objects in Microsoft Entra ID."
[^npi-kds]: Microsoft Learn, "Create a Key Distribution Service (KDS) root key" (domain controllers wait up to 10 hours before allowing gMSA creation), <https://learn.microsoft.com/windows-server/identity/ad-ds/manage/group-managed-service-accounts/group-managed-service-accounts/create-the-key-distribution-services-kds-root-key> (accessed Oct 29, 2026).
[^npi-dmsa]: Microsoft Learn, "Delegated Managed Service Accounts overview," migration flow for dMSA (Windows Server 2025; wait at least two ticket lifetimes, equivalent to 14 days, before completing the migration; four, 28 days, recommended; the default ticket renewal time of 10 hours), <https://learn.microsoft.com/windows-server/identity/ad-ds/manage/delegated-managed-service-accounts/delegated-managed-service-accounts-overview> (accessed Oct 30, 2026).
[^npi-gmsa-manage]: Microsoft Learn, "Manage group Managed Service Accounts," create a gMSA (forest-unique names; interval only at creation; `Test-ADServiceAccount`; delegated create right), <https://learn.microsoft.com/windows-server/identity/ad-ds/manage/group-managed-service-accounts/group-managed-service-accounts/manage-group-managed-service-accounts> (accessed Nov 9, 2026).
[^npi-containers]: Microsoft Learn, "Create gMSAs for Windows containers," one-time preparation of Active Directory (one KDS root key per forest), <https://learn.microsoft.com/virtualization/windowscontainers/manage-containers/manage-serviceaccounts> (accessed Nov 9, 2026).
[^npi-aadds]: Microsoft Learn, "Create a group managed service account (gMSA) in Microsoft Entra Domain Services," <https://learn.microsoft.com/entra/identity/domain-services/create-gmsa> (accessed Nov 9, 2026).
[^npi-user-svc]: Microsoft Learn, "Secure user-based service accounts in Active Directory," find on-premises user accounts used as service accounts, <https://learn.microsoft.com/entra/architecture/service-accounts-user-on-premises> (accessed Nov 9, 2026).
[^npi-gmsa-secure]: Microsoft Learn, "Secure group managed service accounts" (240-byte random passwords changed every 30 days; use gMSAs for on-premises services unless unsupported; test before production), <https://learn.microsoft.com/entra/architecture/service-accounts-group-managed> (accessed Oct 29, 2026).
[^npi-svc-pw]: Microsoft Learn, "Service accounts," "Password policy for service accounts" (default 30-day interval, settable only at creation through `ManagedPasswordIntervalInDays`; dMSA secret derived from the machine account), <https://learn.microsoft.com/windows-server/identity/ad-ds/manage/understand-service-accounts> (accessed Oct 29, 2026).
[^npi-kv-rotate]: Microsoft Learn, "Tutorial: Configure certificate autorotation in Key Vault," "Update certificate lifecycle attributes" (autorotation through partnered CAs DigiCert and GlobalSign; doesn't apply to non-partnered CAs; email-only lifetime action; default 12-month validity, renewal at 80 percent), <https://learn.microsoft.com/azure/key-vault/certificates/tutorial-rotate-certificates> (accessed Oct 29, 2026).
[^npi-sql-rotate]: Microsoft Learn, "Rotate certificates" (SQL Server enabled by Azure Arc: upload the new certificate to the app registration; delete the old one after 24 hours), <https://learn.microsoft.com/sql/sql-server/azure-arc/rotate-certificates?view=sql-server-ver17> (accessed Oct 29, 2026).
[^npi-delegate-task]: Microsoft Learn, "Least privileged roles by task in Microsoft Entra ID," "Enterprise applications least privileged roles," note on consenting to Microsoft Graph application permissions, <https://learn.microsoft.com/entra/identity/role-based-access-control/delegate-by-task> (accessed Oct 29, 2026).
[^npi-privileged]: Microsoft Learn, "Privileged roles and permissions in Microsoft Entra ID (preview)," "Which roles and permissions are privileged?" and "Isolate privileged intermediaries as control plane assets," <https://learn.microsoft.com/entra/identity/role-based-access-control/privileged-roles-permissions> (accessed Oct 29, 2026).
[^npi-sp-activity]: Microsoft Learn, "What is the Usage and insights report in Microsoft Entra ID?," "Service principal sign-in activity (preview)," <https://learn.microsoft.com/entra/identity/monitoring-health/concept-usage-insights-report>; and "List servicePrincipalSignInActivities" (beta; national cloud table; `AuditLog.Read.All`), <https://learn.microsoft.com/graph/api/reportroot-list-serviceprincipalsigninactivities?view=graph-rest-beta> (both accessed Oct 29, 2026).
[^npi-deactivate]: Microsoft Learn, "Deactivate an app registration" (prerequisites; immediate effects; existing tokens remain valid; remove owners to prevent reactivation; comparison with disable sign-in and delete; audit entry), <https://learn.microsoft.com/entra/identity/enterprise-apps/deactivate-app-registration> (accessed Oct 29, 2026).
[^npi-restore-app]: Microsoft Learn, "Restore or remove a recently deleted application with the Microsoft identity platform," <https://learn.microsoft.com/entra/identity-platform/howto-restore-app> (accessed Oct 29, 2026).
[^npi-recover]: Microsoft Learn, "Recover from deletions," "Hard deletions" (multitenant application objects not hard-deleted automatically after 30 days), <https://learn.microsoft.com/entra/architecture/recover-from-deletions> (accessed Oct 29, 2026).
[^npi-restore-sp]: Microsoft Learn, "Restore a soft deleted enterprise application" (30-day window; previous policies such as Conditional Access not restored; soft-deleted managed identity service principals can't be recovered by customers), <https://learn.microsoft.com/entra/identity/enterprise-apps/restore-application> (accessed Oct 29, 2026).
[^npi-ksi]: FedRAMP, "Key Security Indicators," *FedRAMP Consolidated Rules for 2026*, indicator statements and "Related SP 800-53 Controls" (no indicator lists IA-9), <https://www.fedramp.gov/2026/reference/key-security-indicators/> (read November 2, 2026).
[^npi-aws-bp]: AWS, IAM User Guide, "Security best practices in IAM" (require workloads to use temporary credentials with IAM roles; last accessed information), <https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html> (accessed Nov 24, 2026).
[^npi-aws-gov-iam]: AWS, AWS GovCloud (US) User Guide, "AWS Identity and Access Management in AWS GovCloud (US)" (no global STS endpoint; no role between a GovCloud and a standard account; Roles Anywhere without CRL distribution points; no Access Analyzer policy generation; root user), <https://docs.aws.amazon.com/govcloud-us/latest/UserGuide/govcloud-iam.html> (accessed Nov 24, 2026).
[^npi-aws-cli]: AWS CLI Command Reference: `iam generate-credential-report`, `get-credential-report`, `list-users`, `list-access-keys` (the caller's own keys when no user is named), `list-service-specific-credentials`, `list-roles` (no `RoleLastUsed`; use `get-role`), `list-instance-profiles`, `list-open-id-connect-providers`, `update-access-key`; `rolesanywhere list-trust-anchors`, `list-profiles`, <https://docs.aws.amazon.com/cli/latest/reference/iam/> and <https://docs.aws.amazon.com/cli/latest/reference/rolesanywhere/> (accessed Nov 24, 2026).
[^npi-aws-credreport]: AWS, IAM User Guide, "Generate credential reports" (all users; not service-specific credentials or keys beyond the first two; at most every four hours), <https://docs.aws.amazon.com/IAM/latest/UserGuide/id_credentials_getting-report.html> (accessed Nov 24, 2026).
[^npi-aws-tags]: AWS, IAM API Reference, "ListRoles" and "ListUsers" (tags aren't returned) and "ListRoleTags" and "ListUserTags", <https://docs.aws.amazon.com/IAM/latest/APIReference/API_ListRoles.html>, <https://docs.aws.amazon.com/IAM/latest/APIReference/API_ListUserTags.html> (accessed Nov 24, 2026); IAM Roles Anywhere API Reference, "ListCrls," <https://docs.aws.amazon.com/rolesanywhere/latest/APIReference/API_ListCrls.html> (accessed Nov 24, 2026).
[^npi-aws-tagrules]: AWS, IAM User Guide, "Tags for AWS Identity and Access Management resources" (tag keys and values: letters, numbers, spaces and `_ . : / = + - @`), <https://docs.aws.amazon.com/IAM/latest/UserGuide/id_tags.html> (accessed Nov 24, 2026).
[^npi-aws-rolesanywhere]: AWS, IAM Roles Anywhere User Guide, "What is AWS Identity and Access Management Roles Anywhere?" (trust anchors, profiles), <https://docs.aws.amazon.com/rolesanywhere/latest/userguide/introduction.html> (accessed Nov 24, 2026).
[^npi-aws-eks]: AWS, Amazon EKS User Guide, "Grant Kubernetes workloads access to AWS using Kubernetes Service Accounts" (IRSA and EKS Pod Identity; AWS recommends Pod Identity where possible), <https://docs.aws.amazon.com/eks/latest/userguide/service-accounts.html> (accessed Nov 24, 2026).
[^npi-aws-outbound]: AWS, IAM User Guide, "Federating AWS identities to external services" (IAM outbound identity federation; `GetWebIdentityToken`), <https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_providers_outbound.html>, and AWS CLI, `sts get-web-identity-token` (`--signing-algorithm` RS256 or ES384), <https://docs.aws.amazon.com/cli/latest/reference/sts/get-web-identity-token.html> (accessed Nov 24, 2026).
[^npi-wif-considerations]: Microsoft Learn, "Workload identity federation" (workloads running in AWS) and "Workload identity federation for app considerations" (only RS256-signed issuer tokens supported; at most 20 federated credentials per app), <https://learn.microsoft.com/entra/workload-id/workload-identity-federation> and <https://learn.microsoft.com/entra/workload-id/workload-identity-federation-considerations> (accessed Nov 24, 2026).
[^npi-aws-aa]: AWS, IAM User Guide, "IAM Access Analyzer findings" (unused access findings; pricing), <https://docs.aws.amazon.com/IAM/latest/UserGuide/access-analyzer-findings.html> (accessed Nov 24, 2026).
[^npi-oci-oc2]: Oracle, OCI documentation, "Oracle US Government Cloud" (realm OC2; home-region IAM calls; identity domains for tenancies created after January 17, 2023), <https://docs.oracle.com/en-us/iaas/Content/gov-cloud/govfedramp.htm> (accessed Nov 24, 2026).
[^npi-oci-cli]: Oracle, OCI CLI Command Reference: `iam user list`, `iam user api-key list`, `iam auth-token list`, `iam customer-secret-key list` (each returns the credential's OCID, not the secret), `iam dynamic-group list`, `iam policy list`, <https://docs.oracle.com/en-us/iaas/tools/oci-cli/latest/oci_cli_docs/cmdref/iam.html> (accessed Nov 24, 2026).
[^npi-oci-creds]: Oracle, OCI documentation, "Working with API Keys" (three per user), "Working with Auth Tokens" and "Working with Customer Secret Keys" (don't expire; two per user), <https://docs.oracle.com/en-us/iaas/Content/Identity/access/working-with-console-passwords-and-API-keys.htm>, <https://docs.oracle.com/en-us/iaas/Content/Identity/access/working-with-auth-tokens.htm>, <https://docs.oracle.com/en-us/iaas/Content/Identity/access/working-with-customer-secret-keys.htm> (accessed Nov 24, 2026).
[^npi-oci-creds-rules]: Oracle, OCI documentation, Securing IAM, "IAM Credentials" (use instance principals; rotate IAM passwords and API keys every 90 days or less), <https://docs.oracle.com/en-us/iaas/Content/Security/Reference/iam_security_topic-IAM_Credentials.htm> (accessed Nov 24, 2026).
[^npi-oci-instance]: Oracle, OCI documentation, "Calling Services from an Instance" (instance principals; certificates rotated multiple times each day; dynamic groups; anyone with access to the instance inherits its privileges), <https://docs.oracle.com/en-us/iaas/Content/Identity/Tasks/callingservicesfrominstances.htm> (accessed Nov 24, 2026).
[^npi-oci-functions]: Oracle, OCI documentation, "Accessing Other Oracle Cloud Infrastructure Resources from Running Functions" (resource principals), <https://docs.oracle.com/en-us/iaas/Content/Functions/Tasks/functionsaccessingociresources.htm> (accessed Nov 24, 2026).
[^npi-oci-oke]: Oracle, OCI documentation, "Granting Workloads Access to OCI Resources" (OKE workload identity; not with dynamic groups; enhanced clusters), <https://docs.oracle.com/en-us/iaas/Content/ContEng/Tasks/contenggrantingworkloadaccesstoresources.htm> (accessed Nov 24, 2026).
