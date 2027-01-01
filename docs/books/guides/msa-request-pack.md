---
title: "The Managed Service Account Standard"
subtitle: "How the workbook recommends every gMSA and dMSA be requested, approved, created, watched, attested and retired, with the forms, the CSV template and the checker an owner uses to ask for one, and the tags every account carries for its move to Microsoft Entra"
description: "The managed service account standard (who does what, its settings in one table of the workbook's recommended rules, how SailPoint and ServiceNow enforce it, the one-time setup, the steps S1 to S12 and a new gMSA for a new workload) and its request pack: seven Word forms (new account, migration, owner change, retirement, the SailPoint approver checklist, the ServiceNow change template and a change to an existing account), a CSV template with twelve fictional worked examples, Test-MsaRequest.ps1, which runs Chapter 12's request check before submission and writes each account's AD description tags and the Entra tags it will carry, and Get-MsaNameSuggestion.ps1, which builds every name the standard sets from a system's fields. Download it at work; nothing comes back."
doc-type: workbook-guide
audience: [Technical, Customer]
family: guides
status: draft
lifecycle: active
tiers_adopted: []
lifecycle_review: 2027-05-01
research-status: draft
research-type: implementation guide
research-book: "Books 02, 04, 13"
review-status: approved
reviewed-sha256: c684dc470e05e479236f88236b8719a55bc15eb6918f83131f41db9e7627ac75
last-reviewed: 2027-01-01
---
# The Managed Service Account Standard {.unnumbered}

*An owner shouldn't have to know the naming rule, the role list or the tag keys to ask for an account: the form builds the name, the checker finds what's missing, and the approver decides only what a person has to.*

::: {.callout-note}
## In this guide
First the workbook's recommended standard for every managed service account, from request to retirement: who does what, the settings as one table of the workbook's recommended rules, how SailPoint and ServiceNow enforce them, the one-time setup in a forest, the steps S1 to S12, and a new gMSA for a new workload. Then the request pack that puts it to work: what the pack holds and the one-way split between this public workbook and your agency. Which form to use when, how a request moves through SailPoint and ServiceNow, and who runs each kind of change. How to fill in and check the CSV. The tags every account carries, in AD now and in Entra later, and how its name lines up with Entra's. How the name suggester builds the names, and how SailPoint's form and workflow can call the same rules. Then how to use Copilot, and what couldn't be verified.
:::

![The standard on one page.](../../images/diagrams/guides/art/msa-standard-opening.png){#fig-msa-standard-opening fig-alt="Chapter overview. The Managed Service Account Standard: Every account is asked for, made, watched and retired the same way. Part 1, Ask: The owner. Fill in one form; Two owners and a sponsor; A script checks it. Part 2, Approve: People. SailPoint says yes; ServiceNow keeps the record (It never approves). Part 3, Make it: A machine. It builds just what was approved; It reads it back, to be sure. Part 4, Watch it: Until it is gone. Did anything change?; Owners check it again (On a schedule); Retire it when it is done. Why let a machine do it? It leaves a full record; It cannot skip a step; People still decide. Machines run the steps. People make the decisions."}

::: {.callout-important}
## A recommended design, with fictional examples
The rules are the [managed service account standard](#msa-standard) below, the workbook's recommended standard, with the reasons and options for each rule in [WD-159 to WD-189](../../about/decision-register.md#wd-159). Moving one existing account to a gMSA or dMSA is the [service accounts guide](service-account-migration.md)'s job; this page is every account after that. They are the workbook's recommendations, not federal requirements: an agency adopts them, or changes them, as its own, and the [decision papers](#decision-paper) put the main ones to its working group. Every example in the pack is invented and set at contoso.example.

Each section below starts with its status. **Workbook recommendation**: what the workbook recommends to an agency, under the decision named, which gives the reasons and options; the agency decides. **For the agency to decide**: material for the agency's own approval. **Example only**: invented, to show the shape. **On hold**, **not yet tested** and **open**: what the workbook can't yet confirm.

*Managed service account* here means a group managed service account (gMSA) or a Windows Server 2025 delegated managed service account (dMSA), never Microsoft's older standalone managed service account, which this workbook calls an *sMSA*.
:::

## The managed service account standard {#msa-standard}

**Status: workbook recommendation** ([WD-159 to WD-189](../../about/decision-register.md#wd-159)). The commands use the service accounts guide's placeholders, such as `<service-account-ou>` and `<tier0-service-account-ou>`: [replace them once, everywhere](service-account-migration.md#placeholders).

The migrations below move one account. This section is the standard every managed service account follows from request to retirement, so that each one is asked for, approved, created, watched, attested and retired the same way, with the same evidence. It's the workbook's recommended standard *(design guidance)*, with the reasons and options for each rule in [WD-159 to WD-189](../../about/decision-register.md#wd-159). An agency adopts it, or changes it, as its own; the request pack's [decision papers](#decision-paper) put its main settings to the agency's working group. The products' facts are footnoted. The scripted version is the Non-Person Identity developer workbook's [Chapter 12](../../project-plans/developer-workbooks/non-person-identity/12-the-managed-service-account-standard.md), with [Chapter 06](../../project-plans/developer-workbooks/non-person-identity/06-gmsa-dmsa-and-the-kerberos-island.md)'s write path. *Managed service account* here means a group managed service account (gMSA) or a Windows Server 2025 delegated managed service account (dMSA). Microsoft also writes "MSA" for the older standalone managed service account; this workbook calls that an *sMSA*, and the [decision path](service-account-migration.md#decision-path) replaces one with a gMSA.

::: {.callout-important}
## Machines run the steps; people decide
Every step a machine or a script can run, it runs: the request's checks, the plan, the Active Directory writes, the re-read that closes the ticket, the monitoring, the certification campaigns and the evidence. People decide, approve in SailPoint, accept risk, and run the few steps that need Domain Admins or that delete something ([recommendation WD-170](../../about/decision-register.md#wd-170)). This lines up with the federal requirements better than the same work done by hand in a console or portal:

- NIST SP 800-53 has enhancements written for it: AC-2(1) *Automated System Account Management*, AC-2(3) *Disable Accounts* and AC-2(4) *Automated Audit Actions*, all in the Moderate baseline.[^sam-80053]
- FedRAMP's indicators name it: KSI-IAM-AAM *Automating Account Management* and KSI-SVC-ASM *Automating Secret Management*, which a gMSA's machine-managed password and the pipeline both serve.[^sam-ksi]
- CISA's Zero Trust Maturity Model makes automation and orchestration a cross-cutting capability, and its Identity pillar's optimal stage automates orchestration of all identities.[^sam-ztmm]
- A script leaves a record a person can't: the approved plan's SHA-256, the exact call, the re-read and a hashed evidence file, for every account, every time.

Automation has limits, and the standard keeps them: account approvals still come from the people AC-2 names, separation of duties (AC-5) keeps the approver, the pipeline's owner and the person who deletes apart, the authorizing official accepts the pipeline as an autonomous class, and the pipeline's own identity is a governed non-person identity with the narrowest rights. A requirement is supported, not met, by automation; the assessor decides.
:::

### Who does what {#msa-standard-roles}

| System | Its job in the standard | Never |
|---|---|---|
| The agency's system access management tool | The request front end, where an owner asks for, changes or retires a managed service account; it hands the request to SailPoint | Approves or writes anything itself |
| SailPoint | Approves every request, whatever its risk tier ([recommendation WD-162](../../about/decision-register.md#wd-162)); aggregates gMSAs from the Active Directory source and service principals from the Entra ID source; correlates each account to its owners; runs the certification campaigns | Writes a gMSA in Active Directory ([recommendation WD-163](../../about/decision-register.md#wd-163)) |
| ServiceNow | Holds the change record for each write, the typed findings (drift, a revoke, an orphan) and the decommission ticket; closes a task only on a re-read ([Ticket-to-Machine guide](ttm-servicenow-sailpoint.md)) | Approves the account |
| The pipeline, as `gmsa-msapipe` | Runs the approved Chapter 06 plan: creates the gMSA, sets its retriever group, and disables and moves a superseded account; for a gMSA's change request (S12), sets the hosts in its retriever group, its SPNs and its tags ([recommendation WD-185](../../about/decision-register.md#wd-185)) | Runs a dMSA step, including a dMSA's change, an uninstall or a delete; writes its own account, the assessment account or their groups ([recommendation WD-187](../../about/decision-register.md#wd-187)) |
| Active Directory PowerShell, Group Policy, Defender for Identity, Microsoft Entra | The Microsoft tools that create, restrict, watch and, for a workload that moves, replace the account | — |
| CyberArk Privileged Access Manager | Vaults and rotates the traditional account until it is deleted, and any account kept on Kerberos until its end date ([CyberArk across the migration](service-account-migration.md#cyberark); design guidance) | Vaults, rotates or onboards a gMSA or dMSA |
| A person | Approves in SailPoint; runs the dMSA steps (Domain Admins), `Uninstall-ADServiceAccount` on the hosts, and every delete; sends a dMSA's change request writes from its approved plan; accepts risk | Clicks through a portal to do what the pipeline does |

: Who does what in the standard (design guidance) {.striped .hover}

![Who does what, and what each one never does.](../../images/diagrams/guides/art/msa-who-does-what.png){#fig-msa-who-does-what fig-alt="Who Does What? Each one has a job, and one thing it must never do. Columns: who; what it does; what it never does. SailPoint: Approves each request. Never: makes the account. ServiceNow: Keeps the record. Never: approves. The pipeline: Makes the account. Never: acts without a yes. CyberArk: Holds the old password. Never: holds a gMSA. A person: Decides, and deletes. Never: clicks through what a script does."}

The pipeline's identity, `gmsa-msapipe`, is itself a gMSA, but it doesn't live in the service-account OU. It and its `DL-gMSA-msapipe-Hosts` group sit in `<tier0-service-account-ou>`, with the assessment gMSA `gmsa-fmpassess` and its `DL-gMSA-fmpassess-Hosts` group and the help desk request pipeline's gMSA `gmsa-fmphelpdsk` and its `DL-gMSA-fmphelpdsk-Hosts` group, and the pipeline has no permission entry there ([WD-187](../../about/decision-register.md#wd-187), [WD-188](../../about/decision-register.md#wd-188)). The help desk gMSA is there because it signs in as an app that can reset passwords; if the pipeline could add a computer to its group, a stolen pipeline credential could reach an identity that changes users in Entra ID. If its host group sat in `<retriever-group-ou>`, its member right could add any computer to that group, and the computer could then retrieve the pipeline's own password; its SPN and description rights would reach its own account the same way. Microsoft's enterprise access model keeps a lower plane from controlling a higher one.[^sam-eam] A Tier 0 administrator changes these six objects by hand, and Chapter 06's plan refuses any write to them. It holds only the rights the plan's calls need: membership of `DL-gMSA-Creators`, write of `msDS-GroupMSAMembership` on the accounts it creates, the right to disable accounts and move them into the holding OU, and three change rights ([recommendation WD-185](../../about/decision-register.md#wd-185)): write of `member` on the groups in `<retriever-group-ou>`, and write of `servicePrincipalName` and of `description` on the gMSAs in `<service-account-ou>`. Each is scoped to objects that hold only application managed service accounts or their retriever groups. It has two named owners and a sponsor like every other non-person identity, and its own certification.

### CyberArk hand-offs {#msa-standard-cyberark}

A gMSA or dMSA is never onboarded in CyberArk; [CyberArk across the migration](service-account-migration.md#cyberark) gives the strategy for every kind of identity. Where the account being replaced is vaulted, the standard hands it off in three places (design guidance; CyberArk's pages don't mention managed accounts):

- **At the switch.** For a gMSA (A5), take each moved service, task or application pool off the vaulted account's usages in the same change, so the CPM doesn't try to write a password into a service that no longer has one.[^sam-cyberark-winsvc] Keep the account itself vaulted: A5's rollback uses its password from the vault. For a dMSA, stop the CPM's password changes on the original account once B3 completes the migration; until then, an undo puts the workload back on it.
- **At the delete (90 days after the disable).** The decommission ticket that deletes the account also deletes or archives its vault entry. An account a dMSA superseded is never deleted; its entry stays, with no password changes.
- **At a `KeepKerberos` end date.** The account stays vaulted and rotated until it's retired at its end date, and its entry goes with it.

### The standard's settings {#msa-standard-settings}

This is the one table of the workbook's recommended rules as they stand now, with every amendment folded in: where a later decision changed an earlier one, the row gives the current recommendation and cites both. They are recommendations to an agency, which adopts or changes each one as its own. The [decision register](../../about/decision-register.md#wd-159) keeps each decision's history, options and reasons.

| Setting | The standard | Source |
|---|---|---|
| Name | `gmsa-<app>` or `dmsa-<app>`, with `-<role>` added only where one system needs more than one account. Lowercase letters, digits and hyphens only. `<app>` is the short name on the system's record, the same one the system uses in Entra and Azure ([names that line up with Entra](#names)): it starts with a letter and has no hyphen. `<role>` comes from [the role list](#msa-standard-roles-list). 15 characters or fewer before the `$`, so `<app>` and `-<role>` share 10. Unique in the forest. The DNS host name is `<name>.<domain-fqdn>` | Forest-unique: Learn.[^sam-gmsa-manage] 15 characters: Learn's cmdlet reference recommends a `sAMAccountName` of 15 characters or less for older operating systems.[^sam-new-adsa] Letters, digits and hyphens: Learn's rule for DNS host names, which the name becomes part of.[^sam-naming] The rest: [WD-159](../../about/decision-register.md#wd-159), [WD-173](../../about/decision-register.md#wd-173) |
| Where it lives | `<service-account-ou>`, a dedicated OU, created with `New-ADServiceAccount -Path` | [WD-161](../../about/decision-register.md#wd-161). Learn's Entra page says gMSAs must be in the Managed Service Accounts container;[^sam-entra-gmsa] the cmdlet reference takes any OU in `-Path` and uses that container only as the default.[^sam-new-adsa] The workbook recommends the OU so that the create right, Group Policy and SailPoint's aggregation scope cover service accounts and nothing else |
| Who may create it | `DL-gMSA-Creators`, delegated the right to create `msDS-GroupManagedServiceAccount` objects on that OU; `gmsa-msapipe` is its only member | Learn names the right;[^sam-gmsa-manage] [WD-154](../../about/decision-register.md#wd-154), [WD-159](../../about/decision-register.md#wd-159) |
| Who may retrieve its password | Always one domain local group, `DL-gMSA-<app>-Hosts`, of the hosts that run the workload | Learn recommends a group of the hosts;[^sam-gmsa-manage] [WD-160](../../about/decision-register.md#wd-160) |
| Encryption | AES256 only | Learn: always configure AES[^sam-gmsa-overview] |
| Password interval | 30 days, stated at creation | Learn: default 30, set only at creation[^sam-gmsa-manage] |
| No SPN | Outbound-only (`-RestrictToOutboundAuthenticationOnly`) unless a recorded reason | [WD-154](../../about/decision-register.md#wd-154) |
| SPNs | Only the SPNs the workload needs, named on the request, in Learn's form `<service-class>/<host>` with `:<port>` where the service listens on one;[^sam-spn-compose] registered with `setspn -S`, which checks for a duplicate first, and only after approval ([SPNs](service-account-migration.md#spns)). An SPN added or removed later is a change request (S12): `setspn -S` or `setspn -D`[^sam-setspn] | [WD-173](../../about/decision-register.md#wd-173) |
| Tags | The seven tags every non-person identity carries, `SystemId`, `Owner1`, `Owner2`, `Sponsor`, `Environment`, `Tier` and `EntraTarget`, as `key=value` pairs in the description with the request and change numbers: `SystemId=<system-id>; Owner1=<upn>; Owner2=<upn>; Sponsor=<upn>; Environment=prod; Tier=R2; EntraTarget=<target>; Request=<request-id>; Change=<change-record>`. Set at creation and rewritten only by an approved request. SailPoint stays the source for owners; Chapter 12 flags a tag that disagrees with the register (NPI-STD-30). The same keys go to the Entra identity the workload moves to: the service principal's `tags` and `notes`, or a managed identity's Azure resource tags, until a tenant check confirms custom security attributes in GCC, which then carry them ([WD-176](../../about/decision-register.md#wd-176); [the tags](#tags)) | `-Description`: Learn;[^sam-new-adsa] the tags: [WD-175](../../about/decision-register.md#wd-175), which replaces WD-173's description format and puts the owners in AD. Chapter 06's plan writes them when it creates the account, and won't create one without them |
| Owners | Two named technical owners and a federal-employee sponsor | [WD-164](../../about/decision-register.md#wd-164) |
| Privileged groups | None | Learn[^sam-onprem]; NPI-KRB-08 |
| Logon rights on the hosts | *Log on as a service* for an account that runs a service or an IIS application pool, *Log on as a batch job* for one that runs a scheduled task, and nothing else; *Deny log on through Remote Desktop Services* and *Deny log on locally* for every managed service account. All set by Group Policy on the hosts' OU, never by hand on one host; test them in the test domain first | Learn: keep *Log on as a service* to the accounts that need it;[^sam-logon-service] Task Scheduler grants the batch right itself when a task is scheduled;[^sam-batch] assign the Remote Desktop deny right to all service accounts.[^sam-deny-rdp] *Deny log on locally* covers sign-in at the console only;[^sam-deny-local] the workbook recommends adding it *(design guidance)*, [WD-173](../../about/decision-register.md#wd-173) |
| Who may create a dMSA | Domain Admins only, with no delegated right; create-child rights on every OU reviewed, because a generic create right also creates a dMSA ([Who may create a dMSA](service-account-migration.md#sam-dmsa-create-right)) | Learn's minimum is Domain Admins, Enterprise Admins or equivalent rights;[^sam-dmsa-setup] [WD-154](../../about/decision-register.md#wd-154), [WD-163](../../about/decision-register.md#wd-163) |
| dMSA retrievers | The hosts named on the request. Each one adds itself during the migration (Event 308); a host added after it needs a new request, and its name is added by hand, which Learn says an account used on several devices needs | Learn;[^sam-dmsa-setup] [WD-173](../../about/decision-register.md#wd-173) |
| dMSA sign-in on the hosts | `DelegatedMSAEnabled` set to `1` under `HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System\Kerberos\Parameters`, by a Group Policy registry item on the hosts' OU, never by hand on one host | The value: Learn's dMSA set-up;[^sam-dmsa-setup] Group Policy: [WD-173](../../about/decision-register.md#wd-173) |
| Attestation | SailPoint certification by the two owners: quarterly for R1, twice a year for R2, annually for R3 | [WD-166](../../about/decision-register.md#wd-166); the cadence is [Access and Privilege, Chapter 06](../b04-access/06-who-decides-access.md#risk-tiers-set-the-approval-chain)'s |
| End date, if kept | Accepted by the authorizing official and recorded by program D08, the decision that sets the program's legacy-authentication end dates; never later than program G5 (AD retired), or the Kerberos island's end of life where D11 keeps one. D08 is when the date is recorded; G5 or the island's end of life is the ceiling | [WD-165](../../about/decision-register.md#wd-165). Chapters 03 and 06 check this bound for every account that stays (NPI-MAT-05, NPI-KRB-06) |
| Disabled before delete | 90 days, with no sign-in seen, for an account replaced by a gMSA or retired with no replacement; an account superseded by a dMSA stays disabled and isn't deleted (Learn[^sam-dmsa-setup]) | [WD-167](../../about/decision-register.md#wd-167); Defender for Identity's stale service account assessment uses 90 days too[^sam-mdi-posture] |
| Who approves | SailPoint approves every request, whatever its risk tier. ServiceNow records the change and the findings and never approves | [WD-162](../../about/decision-register.md#wd-162) |
| Who writes Active Directory | The pipeline, as `gmsa-msapipe`, from Chapter 06's approved plan, for every gMSA create, retriever-group write, disable and move. A person runs every dMSA step, `Uninstall-ADServiceAccount` and every delete. No production write runs without an approved request and a change record | [WD-163](../../about/decision-register.md#wd-163), [WD-168](../../about/decision-register.md#wd-168) |
| The pipeline's change rights | For a gMSA's change request (S12) only: write of `member` on the groups in `<retriever-group-ou>`, and write of `servicePrincipalName` and of `description` on the gMSAs in `<service-account-ou>`. Nothing for a dMSA | [WD-185](../../about/decision-register.md#wd-185) |
| The program's own gMSAs | `gmsa-msapipe`, `gmsa-fmpassess` and `gmsa-fmphelpdsk`, each with its `DL-gMSA-<name>-Hosts` group, live in `<tier0-service-account-ou>`; the pipeline has no permission entry there, and a Tier 0 administrator changes them by hand. The help desk gMSA was renamed from `gmsa-fmphelpdesk` (16 characters) to fit the 15-character rule | [WD-187](../../about/decision-register.md#wd-187), [WD-188](../../about/decision-register.md#wd-188), [WD-189](../../about/decision-register.md#wd-189), amending [WD-182](../../about/decision-register.md#wd-182), [WD-184](../../about/decision-register.md#wd-184) |
| Where the rules are enforced | The request form, a pre-approval workflow, the approvers, the ServiceNow change record, a catalog item where one is the front end, the pipeline, a daily saved search and Chapter 12's drift check ([how](#msa-standard-enforcement)) | [WD-174](../../about/decision-register.md#wd-174) |
| How much machines run | Every step a machine or script can run; people decide, approve, accept risk, and run the steps that need Domain Admins or delete something | [WD-170](../../about/decision-register.md#wd-170) |

: The standard's settings {.striped .hover}


#### The role list {#msa-standard-roles-list}

A role suffix is added only where one system needs more than one managed service account, and comes only from this list *(design guidance, [WD-173](../../about/decision-register.md#wd-173))*. Chapter 12 refuses any other suffix (NPI-STD-03).

| Suffix | The account runs | Example |
|---|---|---|
| `-sql` | The SQL Server Database Engine | `gmsa-hrdb-sql` |
| `-agt` | SQL Server Agent | `gmsa-hrdb-agt` |
| `-rs` | SQL Server Reporting Services | `gmsa-payroll-rs` |
| `-is` | SQL Server Integration Services | `gmsa-hrdb-is` |
| `-web` | An IIS application pool | `gmsa-portal-web` |
| `-svc` | Another Windows service | `gmsa-portal-svc` |
| `-task` | A scheduled task | `gmsa-portal-task` |

: Role suffixes {.striped .hover}

![How to read a managed service account's name.](../../images/diagrams/guides/art/msa-read-the-name.png){#fig-msa-read-the-name fig-alt="How to Read the Name: gmsa-hrdb-sql (an example). gmsa: What kind? A gMSA. Or dmsa for a dMSA. hrdb: Which system? Its short name, the same one everywhere. sql: Which job? Only if the system has more than one. 15 characters at most: Too long? Shorten the middle part. Lowercase letters, digits and hyphens only."}

A name that doesn't fit is shortened at `<app>`, never at the prefix or the suffix: `gmsa-payroll-rs` is 15 characters, so a system called `payrollreports` needs a shorter short name on its record, not a longer account name.

### How SailPoint and ServiceNow enforce it {#msa-standard-enforcement}

The standard isn't left to an approver's memory. Each rule is checked where the request is made, again before anyone approves it, on the change record, and after the account exists, and Chapter 12's code is the backstop at every step *(design guidance, [WD-174](../../about/decision-register.md#wd-174))*. SailPoint enforces: it refuses a request that breaks a rule. ServiceNow requires a complete record: a change that's missing a field can't move on. That isn't approval, which stays with SailPoint ([recommendation WD-162](../../about/decision-register.md#wd-162)).

| Where | What it enforces | How | Status |
|---|---|---|---|
| 1. The request form, in SailPoint or the agency's system access management tool in front of it; the [request pack](#download)'s forms and checker before that | System ID, app short name, type, workload, hosts, whether SPNs are needed and which, Owner 1, Owner 2, sponsor and risk tier all required. The app short name matches `^[a-z][a-z0-9]*$`; the role is picked from the list, not typed; the name is built from them and is 15 characters or fewer. The SPN fields appear only when SPNs are needed | A SailPoint form: fields marked required, a maximum length, a regular expression with its own error message, and conditions that show or hide fields.[^sam-sp-forms] Forms attach to access requests and to machine account creation requests.[^sam-sp-mar] An agency tool in front of SailPoint copies the same rules | To configure |
| 2. Before an approver sees it | The same checks as Chapter 12's request check, except the change record, which ServiceNow opens only after approval (NPI-STD-03 to -09), on the submitted request: a request that fails is denied with the findings as the comment, and the owner fixes it and resubmits | An *Access Request Submitted* workflow. SailPoint's trigger is request-response: the workflow returns a preliminary approval or denial, and the request goes on only when the answer is an approval, in time.[^sam-sp-trigger] SailPoint's developer forum, not its documentation, says the trigger fires only for items whose approval type is set to the workflow | To build: a service that runs Chapter 12's request check for the workflow |
| 3. The approvers | The purpose and the risk, nothing a rule can check | SailPoint approval ([recommendation WD-162](../../about/decision-register.md#wd-162)) | In place |
| 4. The ServiceNow change record | A change for a managed service account can't move to Implement without the SailPoint request ID, the approval date, the account name and the system ID | The change model's transition requires those fields;[^sam-snow-model] a data policy makes them mandatory for writes through import sets and web services too, so neither the integration nor the pipeline can skip them[^sam-snow-dp] | To configure |
| 5. A ServiceNow catalog item, only where the agency's front end is one | The same as row 1 | A regular expression on the variable, with a validation message,[^sam-snow-regex] and catalog UI policies that make the variables mandatory[^sam-snow-uipolicy] | Only where used |
| 6. The pipeline | No write without an approved request and a change record; every approved request re-checked against the standard | Chapter 12's request check, then Chapter 06's plan, which refuses a write with neither ([recommendation WD-168](../../about/decision-register.md#wd-168)) | In place |
| 7. After the account exists | An account in the service-account OU whose name breaks the pattern, or that has no owner, is listed every day; the owners certify it on the risk tier's cadence | SailPoint's Active Directory source aggregates the gMSAs;[^sam-sp-ad] a saved search with a daily subscription lists the accounts that break a rule;[^sam-sp-search] Machine Identity Security assigns owners and runs the certifications[^sam-sp-mis] | To configure; the search's syntax for a name pattern isn't verified |
| 8. Drift | Every account in AD that SailPoint, the register or a request doesn't explain, and every setting off the standard | Chapter 12's reconciliation (NPI-STD-10 to -19), posted as ServiceNow findings | In place |

: Where each rule is enforced (design guidance) {.striped .hover}

![Where each rule is checked.](../../images/diagrams/guides/art/msa-checked-again-and-again.png){#fig-msa-checked-again-and-again fig-alt="Who Checks the Rules? Everyone. If one check misses it, another one may catch it. The form: It will not let you leave a blank. A script: It says no before a person looks. The approver: Is there a good reason? What is the risk? The change record: No approval number? It stops. The pipeline: It checks it all again. A daily search: Does any account break the rules? A drift check: Did anyone change it by hand?"}

A change to an account that already exists (S12) goes through the same rows: the request pack's change request with its change type picked from a list, the same workflow and approval, the same change record, and Chapter 06's plan. The request pack's [name suggester](#names-suggester) builds every name these rows check from the system's fields, so the form, the workflow and an owner's own check apply one rule set.

**What this can't enforce yet.**

- SailPoint's Active Directory connector page names managed service accounts and gMSAs, not dMSAs,[^sam-sp-ad] so rows 7 and 8 reach a dMSA through Chapter 12's read of AD, not through SailPoint's aggregation.
- If the agency's tool files a request as a machine account creation request rather than an access request, the trigger page doesn't say whether *Access Request Submitted* fires for it. The form's rules (row 1) and Chapter 12's check (row 6) still apply.
- SailPoint's connector can also create gMSAs.[^sam-sp-ad] The workbook recommends against it: the pipeline creates them from a reviewed, hashed plan, which leaves a complete record of every write ([recommendation WD-163](../../about/decision-register.md#wd-163)).

### Set it up once {#msa-standard-setup}

Each setting below is the workbook's recommendation, with its reason in the decision it links. An agency that hasn't made them its own decides them first with the request pack's [forest readiness decision paper](#decision-paper): eight decisions for the forest, read-only checks, and a record to fill in.

1. **The KDS root key.** One per forest, at least 10 hours old ([A2](service-account-migration.md#migration-a)).
2. **The OUs.** `<service-account-ou>` for managed service accounts, `<holding-ou>` for disabled ones, `<retriever-group-ou>` for the applications' `DL-gMSA-<app>-Hosts` retriever groups and nothing else ([recommendation WD-185](../../about/decision-register.md#wd-185)), and `<tier0-service-account-ou>` for the pipeline's, the assessment account's and the help desk request pipeline's own gMSAs and groups, managed like the rest of Tier 0 ([WD-187](../../about/decision-register.md#wd-187), [WD-188](../../about/decision-register.md#wd-188)). `<tier0-service-account-ou>` is its own OU, never inside or above the other three.
3. **The creator group and its right.** A Domain Admin creates the group and delegates the create right on the OU. Learn names the right but gives no delegation command, so this uses `dsacls`, whose `CC;<object type>` grants create-child for one object class:[^sam-dsacls] *(design guidance: run it in the test domain first, then confirm with the check below)*

    ```powershell
    New-ADGroup -Name "DL-gMSA-Creators" -SamAccountName "DL-gMSA-Creators" -GroupScope DomainLocal -Path "<groups-ou>"
    dsacls "<service-account-ou>" /G "<DOMAIN>\DL-gMSA-Creators:CC;msDS-GroupManagedServiceAccount"
    dsacls "<service-account-ou>" | Select-String "DL-gMSA-Creators"
    ```

    **Expected:** the last command shows `Allow <DOMAIN>\DL-gMSA-Creators` with `CREATE CHILD` for `msDS-GroupManagedServiceAccount`.
4. **The pipeline's gMSA.** Created by hand once by a Tier 0 administrator, by the standard (A3) but with `-Path "<tier0-service-account-ou>"`, as `gmsa-msapipe` with its own `DL-gMSA-msapipe-Hosts` group of the pipeline's runner hosts, also in `<tier0-service-account-ou>`, then added to `DL-gMSA-Creators`. The assessment gMSA `gmsa-fmpassess` and the help desk request pipeline's gMSA `gmsa-fmphelpdsk`, each with its `DL-gMSA-<name>-Hosts` group, go in the same OU, also by hand ([WD-187](../../about/decision-register.md#wd-187), [WD-188](../../about/decision-register.md#wd-188)). Its change rights are step 5; its other rights (retriever write, disable and move into `<holding-ou>`) are in [Chapter 06](../../project-plans/developer-workbooks/non-person-identity/06-gmsa-dmsa-and-the-kerberos-island.md)'s call list.
5. **The pipeline's change rights.** [WD-185](../../about/decision-register.md#wd-185) gives `gmsa-msapipe` three writes for a gMSA's change request, and nothing for a dMSA, whose changes stay with a person ([recommendation WD-163](../../about/decision-register.md#wd-163)). First a Domain Admin moves the applications' existing retriever groups into `<retriever-group-ou>`, so the member right reaches only them. The pipeline's, the assessment account's and the help desk request pipeline's own groups stay in `<tier0-service-account-ou>` ([WD-187](../../about/decision-register.md#wd-187), [WD-188](../../about/decision-register.md#wd-188)):

    ```powershell
    Get-ADGroup -Filter "Name -like 'DL-gMSA-*-Hosts'" -SearchBase "<groups-ou>" | Where-Object Name -notin 'DL-gMSA-msapipe-Hosts', 'DL-gMSA-fmpassess-Hosts', 'DL-gMSA-fmphelpdsk-Hosts' | Move-ADObject -TargetPath "<retriever-group-ou>"
    Get-ADObject -SearchBase "<retriever-group-ou>" -SearchScope OneLevel -Filter * | Select-Object Name, ObjectClass
    ```

    **Expected:** only `DL-gMSA-<app>-Hosts` groups, each with `ObjectClass` `group`, and none of `DL-gMSA-msapipe-Hosts`, `DL-gMSA-fmpassess-Hosts` and `DL-gMSA-fmphelpdsk-Hosts`. Then three access control entries, each a write of one attribute, inherited only by one object class. Learn's schema reference gives the GUIDs: `member` `bf9679c0-0de6-11d0-a285-00aa003049e2`, `servicePrincipalName` `f3a64788-5306-11d1-a9c5-0000f80367c1` and `description` `bf967950-0de6-11d0-a285-00aa003049e2`; the class `group` `bf967a9c-0de6-11d0-a285-00aa003049e2` and the class `msDS-GroupManagedServiceAccount` `7b8b558a-93a5-4af7-adca-c017e67f1057`.[^sam-schema-guids] `ActiveDirectoryAccessRule` takes the attribute as the object type and the class as the inherited object type, and `Descendents` applies the entry to the OU's children, never the OU itself.[^sam-ad-ace] The SPN right is the property write: Learn's *Validated write to service principal name* covers only SPNs that match the account's DNS host name,[^sam-validated-spn] which a service's SPN doesn't. In Windows PowerShell 5.1 with the ActiveDirectory module, as a Domain Admin *(design guidance: run it in the test domain first, then confirm with the check below)*:

    ```powershell
    Import-Module ActiveDirectory
    $sid = (Get-ADServiceAccount -Identity gmsa-msapipe).SID
    $write = [System.DirectoryServices.ActiveDirectoryRights]::WriteProperty
    $allow = [System.Security.AccessControl.AccessControlType]::Allow
    $children = [System.DirectoryServices.ActiveDirectorySecurityInheritance]::Descendents
    $acl = Get-Acl -Path "AD:\<retriever-group-ou>"
    $acl.AddAccessRule((New-Object System.DirectoryServices.ActiveDirectoryAccessRule $sid, $write, $allow, ([guid]'bf9679c0-0de6-11d0-a285-00aa003049e2'), $children, ([guid]'bf967a9c-0de6-11d0-a285-00aa003049e2')))
    Set-Acl -Path "AD:\<retriever-group-ou>" -AclObject $acl
    $acl = Get-Acl -Path "AD:\<service-account-ou>"
    $acl.AddAccessRule((New-Object System.DirectoryServices.ActiveDirectoryAccessRule $sid, $write, $allow, ([guid]'f3a64788-5306-11d1-a9c5-0000f80367c1'), $children, ([guid]'7b8b558a-93a5-4af7-adca-c017e67f1057')))
    $acl.AddAccessRule((New-Object System.DirectoryServices.ActiveDirectoryAccessRule $sid, $write, $allow, ([guid]'bf967950-0de6-11d0-a285-00aa003049e2'), $children, ([guid]'7b8b558a-93a5-4af7-adca-c017e67f1057')))
    Set-Acl -Path "AD:\<service-account-ou>" -AclObject $acl
    ```

    Read the entries back:

    ```powershell
    foreach ($ou in "<retriever-group-ou>", "<service-account-ou>") { (Get-Acl -Path "AD:\$ou").Access | Where-Object { "$($_.IdentityReference)" -like '*\gmsa-msapipe$' } | Format-Table @{ n = 'OU'; e = { $ou } }, ActiveDirectoryRights, ObjectType, InheritedObjectType, InheritanceType -AutoSize }
    ```

    **Expected:** three rows for `<DOMAIN>\gmsa-msapipe$`, each `WriteProperty` with `InheritanceType` `Descendents`: on `<retriever-group-ou>`, `ObjectType` `bf9679c0-…` (`member`) with `InheritedObjectType` `bf967a9c-…` (`group`); on `<service-account-ou>`, `f3a64788-…` (`servicePrincipalName`) and `bf967950-…` (`description`), each with `7b8b558a-…` (`msDS-GroupManagedServiceAccount`).

    Then check that the pipeline reaches nothing in `<tier0-service-account-ou>`: no entry on the OU or on any object in it, and the six Tier 0 objects all inside it ([WD-187](../../about/decision-register.md#wd-187), [WD-188](../../about/decision-register.md#wd-188)):

    ```powershell
    $t0 = "<tier0-service-account-ou>"
    @(Get-ADObject -Identity $t0) + @(Get-ADObject -SearchBase $t0 -Filter *) | ForEach-Object { (Get-Acl -Path "AD:\$($_.DistinguishedName)").Access | Where-Object { "$($_.IdentityReference)" -like '*\gmsa-msapipe$' } } | Measure-Object | Select-Object Count
    Get-ADObject -SearchBase $t0 -Filter "Name -eq 'gmsa-msapipe' -or Name -eq 'gmsa-fmpassess' -or Name -eq 'gmsa-fmphelpdsk' -or Name -eq 'DL-gMSA-msapipe-Hosts' -or Name -eq 'DL-gMSA-fmpassess-Hosts' -or Name -eq 'DL-gMSA-fmphelpdsk-Hosts'" | Sort-Object Name | Select-Object Name, ObjectClass
    ```

    **Expected:** `Count` `0`; then six rows: `DL-gMSA-fmpassess-Hosts`, `DL-gMSA-fmphelpdsk-Hosts` and `DL-gMSA-msapipe-Hosts`, each `group`, and `gmsa-fmpassess`, `gmsa-fmphelpdsk` and `gmsa-msapipe`, each `msDS-GroupManagedServiceAccount`. A count above 0, or a missing row, stops the setup: a Tier 0 administrator removes the entry or moves the object before the pipeline runs.
6. **SailPoint's sources.** The Active Directory source aggregates gMSAs and MSAs: SailPoint's connector lists "Active Directory Service Accounts (Managed Service Accounts / Group Managed Service Accounts)" as supported, and reading `msDS-GroupMSAMembership` needs IQService with the Active Directory PowerShell module.[^sam-sp-ad] Scope it to `<service-account-ou>`. SailPoint's Machine Identity Security assigns an owner to a machine account by attribute mapping and assigns none when several identities match, so the correlation attribute must name one owner.[^sam-sp-mis] Whether Machine Identity Security is a separate license isn't stated on the page read: *not yet specified*.
7. **Defender for Identity.** Its Service Accounts page discovers gMSAs, sMSAs and user accounts with an SPN and a password that never expires, by type.[^sam-mdi-sa] Its posture assessments include *Identify service accounts in privileged groups*, *Remove Stale Service Accounts* and *Unsecure account attributes*.[^sam-mdi-posture] Chapter 12 reads both.

### The steps {#msa-standard-steps}

Each step names who runs it, what it supports and the evidence it leaves. KSIs come from [Book 13, Appendix A](../b13-governance/appendix-a-requirements-mapping.md#controls-behind-service-accounts-and-other-non-person-identities), the workbook's one control-to-indicator table ([recommendation WD-169](../../about/decision-register.md#wd-169)). For IA-5 the rows give KSI-IAM-SNU first: FedRAMP's exact indicator for IA-5 is KSI-IAM-APM, and the program pairs non-user authenticators with KSI-IAM-SNU, which cites IA-5(2) ([Book 02, Chapter 10](../b02-identity/10-migrating-and-governing.md)).

![The managed service account standard from request to retirement, S1 to S11: people decide and approve, the pipeline and scheduled runs do the rest (design guidance).](../../images/diagrams/guides/art/msa-standard-lifecycle.png){#fig-msa-standard-lifecycle fig-alt="One Account, From Start to End: Orange: a person. Blue: a machine. S1. Ask: The owner (a person). S2. Decide: The app owner (a person). S3. Approve: In SailPoint (a person). S4. Make it: The pipeline (a machine). S5. Install it: Each server (a machine). S6. Record it: Then close the ticket (a machine). S7. Watch it: On a schedule (a machine). S8. Check it again: The two owners (a person). S9. New owner? Hand it over (a person). S10. Retire it: A person deletes it (a machine). S11. Move it to Entra: When the app can (a person). Need to change it later? One change at a time, and it goes through S3 to S6 again. A person deletes the account at the end of S10; a script turns it off and moves it first."}

| Step | What happens | Runs it | Supports | KSIs | Evidence |
|---|---|---|---|---|---|
| S1 Request | The owner asks in the agency's system access management tool: system ID, app short name, workload and hosts, SPNs needed, two owners and a federal sponsor, risk tier, end date if kept. The form and a workflow refuse a request that breaks a rule before an approver sees it ([how it's enforced](#msa-standard-enforcement)). SailPoint approves it (S3); ServiceNow holds the change record and never approves. Chapter 12 checks every field of the approved request against the standard before Chapter 06's plan creates anything | Owner; Chapter 12's check | AC-2; IA-4; CM-8 | KSI-IAM-SNU; KSI-IAM-ELP, IAM-JIT; KSI-PIY-GIV | The request and Chapter 12's `findings.json` |
| S2 Decide | The [decision path](service-account-migration.md#decision-path) gives the target; Chapter 03 records it | Application owner; Chapter 03 | AC-2; IA-5 | KSI-IAM-SNU; KSI-IAM-SNU, IAM-APM | `decisions.json` |
| S3 Approve | SailPoint approves; ServiceNow opens the change record, which records the approval and never gives it | Approvers in SailPoint | AC-2; CM-3; AC-5 | KSI-IAM-SNU; KSI-CMT-LMC; KSI-IAM-JIT | The approval and the change record, both on the plan |
| S4 Create | The approved plan runs: the gMSA in `<service-account-ou>`, AES256, 30 days, outbound-only when it has no SPN, its retriever group | The pipeline | AC-6; IA-5; CM-3; AC-2(1) | KSI-IAM-ELP, IAM-JIT; KSI-IAM-SNU, IAM-APM; KSI-CMT-LMC | The plan's SHA-256, the apply manifest and the re-read |
| S5 Install and restrict | On each host, `Install-ADServiceAccount` and `Test-ADServiceAccount` ([A4](service-account-migration.md#migration-a)); Group Policy keeps *Log on as a service* to the accounts that need it;[^sam-logon-service] no privileged group | Host configuration; Group Policy | AC-6; AC-6(5); CM-6 | KSI-IAM-ELP; KSI-IAM-JIT, IAM-SNU; KSI-CMT-LMC | `Test-ADServiceAccount` `True` per host; the Group Policy report; NPI-KRB-08 clear |
| S6 Register and close | SailPoint aggregates the account and correlates its owners; the ServiceNow task closes only on Chapter 12's re-read of AD and SailPoint | SailPoint; Chapter 12 | CM-8; AC-2 | KSI-PIY-GIV; KSI-IAM-SNU | The re-read's hashed JSON on the task |
| S7 Watch | Defender for Identity's service accounts and posture assessments; the Validation Kit's VK-NPI-06; Chapter 06's checks; a gMSA nobody asked for is a drift finding ([Book 13, Chapter 04](../b13-governance/04-change-control-and-provenance.md)) | Scheduled runs | CA-7; SI-4; AU-6; AC-2(4) | KSI-MLA-EVC; KSI-IAM-SUS, MLA-RVL; KSI-MLA-RVL; KSI-MLA-LET | Chapter 12's reads; ServiceNow findings |
| S8 Attest | SailPoint certification by the two owners on the risk tier's cadence; a revoke opens a ServiceNow task | SailPoint; owners | AC-2; AC-6(7) | KSI-IAM-SNU; KSI-IAM-AAM, IAM-JIT | The campaign's decisions export |
| S9 Owner change and orphans | The departing owner's HR event starts a transfer; an orphan is disabled first, then given 30 days to be claimed ([Non-Person Identity guide, Step 6](non-person-identity-implementation.md#step-6-run-the-lifecycle)) | HR-driven workflow; SailPoint | AC-2; AC-2(3) | KSI-IAM-SNU; KSI-IAM-AAM | The transfer or claim record |
| S10 Retire | A decommission request. An account replaced by a gMSA, or retired with no replacement: after the 30-day parallel run the pipeline disables it and moves it to `<holding-ou>`; 90 days with no sign-in; a person uninstalls it from the hosts where it's installed and deletes it; SailPoint's next aggregation confirms it's gone. An account superseded by a dMSA: `Complete-ADServiceAccountMigration` disabled it (B3), and it stays disabled, never deleted, because Learn warns that deleting it causes issues if you need to revert;[^sam-dmsa-setup] it's retired only with its dMSA | Pipeline, then a person | AC-2; AC-2(3); CM-8 | KSI-IAM-SNU; KSI-IAM-AAM, IAM-JIT, IAM-SUS; KSI-PIY-GIV | The decommission ticket; the disable manifest; Chapter 12's delete list; the aggregation after |
| S11 Move to Entra | When the workload moves: [Migration C](service-account-migration.md#migration-c) | Chapter 05 | IA-9 (tailored in); IA-5; AC-6 | None for IA-9; KSI-IAM-SNU, IAM-APM; KSI-IAM-ELP | Chapter 05's manifests |
| S12 Change | Any time after S6, one change to the account through the [request pack](#which-form-and-where-it-goes)'s change request (`RequestKind` `Change`): add or remove a host, add or remove an SPN, the risk tier or the end date. An owner or sponsor change is S9, a retirement S10. SailPoint approves it; Chapter 12 checks it; [Chapter 06](../../project-plans/developer-workbooks/non-person-identity/06-gmsa-dmsa-and-the-kerberos-island.md#a-change-to-an-existing-account)'s change plan, approved by its SHA-256, makes a host change a change to `DL-gMSA-<app>-Hosts` (a dMSA's retrievers are its hosts), an SPN change `setspn -S` or `setspn -D`, and a tier or end date change a rewrite of the tags. A person installs the account on an added host, or uninstalls it from a removed one | Owner; approvers in SailPoint; the pipeline sends a gMSA's writes ([recommendation WD-185](../../about/decision-register.md#wd-185)), a person a dMSA's | AC-2; AC-6; CM-3; CM-8 | KSI-IAM-SNU; KSI-IAM-ELP; KSI-CMT-LMC; KSI-PIY-GIV | The change plan's SHA-256, the apply manifest with each write's re-read, and the change record |

: The managed service account standard, step by step (design guidance) {.striped .hover}

S12 isn't drawn in the figure: it runs S3 to S6 again for an account that already exists, one change at a time.

**What isn't verified yet.** ServiceNow's Microsoft Active Directory spoke and a CMDB class for service accounts couldn't be confirmed in ServiceNow's documentation on November 20, 2026, so the standard doesn't use them: ServiceNow records and tracks, and the Chapter 06 plan writes. SailPoint's export field names for access requests and certification decisions aren't specified on the pages read, so Chapter 12 reads its own import format and says so.

### A new gMSA for a new workload {#msa-standard-new-gmsa}

Most of this guide moves an account that already exists. A new application, service, IIS site or scheduled task has no old account: it gets a gMSA from the start, by the same standard, with no SPN move, no parallel run and no account to disable. The [one-time setup](#msa-standard-setup) comes first; after that, each new workload is these steps:

1. **Request, decide, approve (S1 to S3).** The owner asks in the agency's system access management tool, with no account to supersede. SailPoint approves; ServiceNow records the change. Chapter 12 checks every field of the approved request (the name, two owners, the sponsor, the hosts, the SPNs it needs) before anything is created, and writes the request's row for Chapter 06, whose old-account column is the new gMSA itself ([Chapter 12](../../project-plans/developer-workbooks/non-person-identity/12-the-managed-service-account-standard.md)).
2. **Create (S4).** The pipeline runs Chapter 06's one-account plan for a gMSA that replaces no account: the hosts' group `DL-gMSA-<app>-Hosts`, then [A3](service-account-migration.md#migration-a)'s command with the standard's settings, `gmsa-<app>` in `<service-account-ou>`, AES256, 30 days, and outbound-only when the workload needs no SPN.[^sam-gmsa-manage][^sam-gmsa-overview] The plan's precheck refuses to create it while the forest has no KDS root key old enough.[^sam-kds] By hand in the test domain, it's A3's outbound-only command:

    ```powershell
    New-ADGroup -Name "DL-gMSA-<app>-Hosts" -SamAccountName "DL-gMSA-<app>-Hosts" -GroupScope DomainLocal -Path "<retriever-group-ou>"
    Add-ADGroupMember -Identity "DL-gMSA-<app>-Hosts" -Members "<host>$"
    New-ADServiceAccount -Name gmsa-<app> -DNSHostName gmsa-<app>.<domain-fqdn> -Path "<service-account-ou>" -RestrictToOutboundAuthenticationOnly -ManagedPasswordIntervalInDays 30 -PrincipalsAllowedToRetrieveManagedPassword "DL-gMSA-<app>-Hosts" -KerberosEncryptionType AES256
    ```

3. **Install and test (S5).** After each host restarts to pick up its group membership, [A4](service-account-migration.md#migration-a)'s `Install-ADServiceAccount` and `Test-ADServiceAccount` on each host; `True` on every host that will run the workload.[^sam-gmsa-manage][^sam-containers]
4. **Configure the workload.** [A5](service-account-migration.md#migration-a)'s commands for a Windows service, a scheduled task or an IIS application pool, with the blank password Windows fills in.[^sam-sc-config][^sam-task][^sam-iis][^sam-entra-gmsa] There's no old account, so no delegation to carry and no SPN to move. Grant the gMSA only the rights the workload needs.[^sam-entra-gmsa]
5. **An SPN only if the new workload needs one.** A workload that something authenticates to by Kerberos needs its SPN on the gMSA. Create that gMSA without `-RestrictToOutboundAuthenticationOnly`, record why in the request, and register the SPN once nothing else holds it; `setspn -S` checks for a duplicate before it adds one:[^sam-setspn]

    ```powershell
    setspn -S <service-class>/<host-fqdn> <DOMAIN>\gmsa-<app>$
    setspn -L <DOMAIN>\gmsa-<app>$
    ```

    **Expected:** `setspn -L` lists the SPN on the gMSA.[^sam-sql-spn]
6. **Register and close (S6), then run it like any other.** SailPoint aggregates the gMSA, Chapter 12's re-read closes the ServiceNow task, and S7 to S10 apply from then on. There's no parallel run and nothing to disable: those steps exist to retire an old account, and a new workload has none.

The learning path's [Module 15](../../training/non-person-identity/15-your-first-gmsa.md) runs steps 1 and 2 on the kit's fixtures, and the setup and steps 3 to 5 in a test domain.

[^sam-80053]: National Institute of Standards and Technology, SP 800-53 Rev. 5, release 5.2.0, AC-2(1), AC-2(3), AC-2(4) and AC-5, and the SP 800-53B Moderate baseline profile, <https://csrc.nist.gov/projects/cprt/catalog#/cprt/framework/version/SP_800_53_5_2_0/home>, <https://github.com/usnistgov/oscal-content/tree/main/nist.gov/SP800-53/rev5/json> (accessed Nov 20, 2026).
[^sam-ad-ace]: Microsoft Learn, "ActiveDirectoryAccessRule constructors" (the overload with object type, inheritance type and inherited object type: the schema GUID of the object the rule applies to, and of the child object type that can inherit it), <https://learn.microsoft.com/dotnet/api/system.directoryservices.activedirectoryaccessrule.-ctor>; "ActiveDirectorySecurityInheritance" (`Descendents`: the object's immediate children and their descendants, not the object itself), <https://learn.microsoft.com/dotnet/api/system.directoryservices.activedirectorysecurityinheritance>; "Set-Acl," <https://learn.microsoft.com/powershell/module/microsoft.powershell.security/set-acl> (accessed Nov 29, 2026).
[^sam-batch]: Microsoft Learn, "Log on as a batch job" (the right lets an account sign in through a batch-queue tool such as Task Scheduler, which grants it when a task is scheduled), <https://learn.microsoft.com/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/log-on-as-a-batch-job> (archived page; accessed Nov 25, 2026).
[^sam-containers]: Microsoft Learn, "Create gMSAs for Windows containers," prerequisites (delegated create right); one KDS root key per forest; production and single-DC keys; separate gMSAs per environment; non-domain-joined hosts; credential spec, <https://learn.microsoft.com/virtualization/windowscontainers/manage-containers/manage-serviceaccounts> (accessed Nov 9, 2026).
[^sam-cyberark-winsvc]: CyberArk, Privileged Access Manager - Self-Hosted, plugins, "Windows Services" (supported platforms, Kerberos, the RestartService parameter, service dependencies), <https://docs.cyberark.com/plugins-pam-sh/latest/en/pam-sh/pasimp/windowsservicesaccounts/> (accessed Nov 24, 2026).
[^sam-deny-local]: Microsoft Learn, "Deny log on locally" (prevents sign-in at the device's console; its countermeasure names the local Guest account), <https://learn.microsoft.com/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/deny-log-on-locally> (archived page; accessed Nov 25, 2026).
[^sam-deny-rdp]: Microsoft Learn, "Deny log on through Remote Desktop Services" (countermeasure: assign the right to the built-in local guest account and all service accounts), <https://learn.microsoft.com/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/deny-log-on-through-remote-desktop-services> (archived page; accessed Nov 25, 2026).
[^sam-dmsa-setup]: Microsoft Learn, "Setting up delegated Managed Service Accounts," prerequisites; create; migrate; complete; undo and reset; event logs, <https://learn.microsoft.com/windows-server/identity/ad-ds/manage/delegated-managed-service-accounts/delegated-managed-service-accounts-set-up-dmsa> (accessed Nov 9, 2026).
[^sam-dsacls]: Microsoft Learn, "dsacls," `/G` with `CC` (create child) for an object type, <https://learn.microsoft.com/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/cc771151(v=ws.11)> (accessed Nov 20, 2026).
[^sam-eam]: Microsoft Learn, "Enterprise access model," section "Mitigate unauthorized privilege escalation": enforce the hierarchy "to prevent control of higher planes from lower planes"; section "Tier 0 scope expansion": Tier 0 becomes the control plane, <https://learn.microsoft.com/security/privileged-access-workstations/privileged-access-access-model> (accessed Nov 29, 2026).
[^sam-entra-gmsa]: Microsoft Learn, "Secure group managed service accounts," benefits; using gMSAs; assess gMSA security posture; move to a gMSA, <https://learn.microsoft.com/entra/architecture/service-accounts-group-managed> (accessed Nov 9, 2026).
[^sam-gmsa-manage]: Microsoft Learn, "Manage group Managed Service Accounts," principals table; prerequisites (Event ID 4004); create a gMSA (forest-unique names, outbound-only, interval only at creation, `Test-ADServiceAccount`, delegated create right); the same APIs as an sMSA; install; uninstall, <https://learn.microsoft.com/windows-server/identity/ad-ds/manage/group-managed-service-accounts/group-managed-service-accounts/manage-group-managed-service-accounts> (accessed Nov 9 and Nov 22, 2026).
[^sam-gmsa-overview]: Microsoft Learn, "Group Managed Service Accounts overview," software requirements (always configure AES), <https://learn.microsoft.com/windows-server/identity/ad-ds/manage/group-managed-service-accounts/group-managed-service-accounts/group-managed-service-accounts-overview> (accessed Nov 9, 2026).
[^sam-iis]: Microsoft Learn, "PowerShell snap-in: making simple configuration changes to web sites and application pools," changing application pool settings (`processModel.userName`, `password`, `identityType = 3`), <https://learn.microsoft.com/iis/manage/powershell/powershell-snap-in-making-simple-configuration-changes-to-web-sites-and-application-pools> (accessed Nov 9, 2026).
[^sam-kds]: Microsoft Learn, "Create a Key Distribution Service (KDS) root key," the 10-hour wait and replication schedules; re-created keys and the KDC restart; the 64-bit requirement; Windows Server 2012 or later domain controllers; `-EffectiveImmediately` on the target domain controller; `msKds-DomainID`; the test-environment backdated key, <https://learn.microsoft.com/windows-server/identity/ad-ds/manage/group-managed-service-accounts/group-managed-service-accounts/create-the-key-distribution-services-kds-root-key> (accessed Nov 9, 2026; re-read Nov 25, 2026).
[^sam-ksi]: FedRAMP, "Key Security Indicators," *FedRAMP Consolidated Rules for 2026*, KSI-IAM-AAM and KSI-SVC-ASM and their related controls, <https://www.fedramp.gov/2026/reference/key-security-indicators/> (accessed Nov 20, 2026).
[^sam-logon-service]: Microsoft Learn, "Log on as a service" (security policy setting; minimize the accounts granted this right; *Deny log on as a service* takes precedence), <https://learn.microsoft.com/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/log-on-as-a-service> (archived page; accessed Nov 20, 2026), and "Directory Service Accounts for Microsoft Defender for Identity" (a gMSA must be in *Log on as a service* where that policy is configured), <https://learn.microsoft.com/defender-for-identity/deploy/directory-service-accounts> (accessed Nov 20, 2026).
[^sam-mdi-posture]: Microsoft Learn, "Security posture assessments for accounts" (Microsoft Defender for Identity): *Identify service accounts in privileged groups*, *Remove Stale Service Accounts* (90 days), *Unsecure account attributes*, <https://learn.microsoft.com/defender-for-identity/security-posture-assessments/accounts> (accessed Nov 20, 2026).
[^sam-mdi-sa]: Microsoft Learn, "Investigate and protect service accounts" (Microsoft Defender for Identity service account discovery: gMSA, sMSA and user accounts with an SPN and a password that never expires; type; tags; classification rules), <https://learn.microsoft.com/defender-for-identity/service-account-discovery> (accessed Nov 20, 2026).
[^sam-naming]: Microsoft Learn, "Naming conventions in Active Directory for computers, domains, sites, and OUs" (NetBIOS computer names: 15 characters; DNS host names: letters, digits and hyphens), <https://learn.microsoft.com/troubleshoot/windows-server/active-directory/naming-conventions-for-computer-domain-site-ou> (accessed Nov 25, 2026).
[^sam-new-adsa]: Microsoft Learn, "New-ADServiceAccount," `-Path` (the default is the Managed Service Accounts container), `-ManagedPasswordIntervalInDays` (read-only after creation), `-RestrictToOutboundAuthenticationOnly`, `-KerberosEncryptionType`, `-Description`, and `-SamAccountName` (15 characters or less for compatibility with older operating systems; a `$` is appended if missing), <https://learn.microsoft.com/powershell/module/activedirectory/new-adserviceaccount> (accessed Nov 20 and Nov 25, 2026).
[^sam-onprem]: Microsoft Learn, "Securing on-premises service accounts," types; choose the right type; privileged groups, <https://learn.microsoft.com/entra/architecture/service-accounts-on-premises> (accessed Nov 9, 2026).
[^sam-sc-config]: Microsoft Learn, "sc.exe config," `obj=` and `password=`, <https://learn.microsoft.com/windows-server/administration/windows-commands/sc-config>, and "ChangeServiceConfigA function," `lpPassword` for a managed service account, <https://learn.microsoft.com/windows/win32/api/winsvc/nf-winsvc-changeserviceconfiga> (accessed Nov 9, 2026).
[^sam-schema-guids]: Microsoft Learn, Active Directory Schema reference: "Member attribute" (System-Id-Guid `bf9679c0-0de6-11d0-a285-00aa003049e2`), <https://learn.microsoft.com/windows/win32/adschema/a-member>; "Service-Principal-Name attribute" (`f3a64788-5306-11d1-a9c5-0000f80367c1`), <https://learn.microsoft.com/windows/win32/adschema/a-serviceprincipalname>; "Description attribute" (`bf967950-0de6-11d0-a285-00aa003049e2`), <https://learn.microsoft.com/windows/win32/adschema/a-description>; "Group class" (Schema-Id-Guid `bf967a9c-0de6-11d0-a285-00aa003049e2`), <https://learn.microsoft.com/windows/win32/adschema/c-group>; "ms-DS-Group-Managed-Service-Account class" (`7b8b558a-93a5-4af7-adca-c017e67f1057`), <https://learn.microsoft.com/windows/win32/adschema/c-msds-groupmanagedserviceaccount> (accessed Nov 29, 2026).
[^sam-setspn]: Microsoft Learn, "Setspn" (`-L`, `-Q`, `-S` after verifying that no duplicates exist, `-D` to delete an SPN, `-X`; the right to modify the property can be delegated as *Validated write to service principal name*), <https://learn.microsoft.com/windows-server/administration/windows-commands/setspn> (accessed Nov 24, 2026).
[^sam-snow-dp]: ServiceNow, data policies (a policy can also apply to import sets and to SOAP web service imports), <https://www.servicenow.com/docs/r/SbrhqYG7UKQCk7uYwvgVBA/~DPk6DH4_90PrEM9VSXSqQ> (accessed Nov 25, 2026).
[^sam-snow-model]: ServiceNow, "Configure change model states" (a transition can require mandatory fields, a condition or a script before the state changes), <https://www.servicenow.com/docs/r/it-service-management/change-management/configure-change-model-states.html> (accessed Nov 25, 2026).
[^sam-snow-regex]: ServiceNow, "Define a regex for variables" (Service Catalog > Catalog Variables > Variable Validation Regex; a validation message shown when validation fails), <https://www.servicenow.com/docs/bundle/yokohama-servicenow-platform/page/product/service-catalog-management/task/define-regex-vrble.html> (accessed Nov 25, 2026).
[^sam-snow-uipolicy]: ServiceNow, catalog UI policy actions (Mandatory set to True), <https://www.servicenow.com/docs/r/q4dSP2Icgr1SFv5wanVXvQ/g6evJT7o7ueyzSZ3nOISGg> (accessed Nov 25, 2026).
[^sam-sp-ad]: SailPoint, "Active Directory Connector: Introduction," supported features (Active Directory Service Accounts: Managed Service Accounts / Group Managed Service Accounts; IQService with the Active Directory PowerShell module for `msDS-GroupMSAMembership`), <https://documentation.sailpoint.com/connectors/active_directory/help/integrating_active_directory/intro.html> (accessed Nov 20, 2026).
[^sam-sp-forms]: SailPoint, Identity Security Cloud, "Forms" (fields marked as required; minimum and maximum length; a regular expression with its own error message; conditions that show, hide or set fields; forms on requestable roles, access profiles and entitlements), <https://documentation.sailpoint.com/saas/help/forms/index.html> (accessed Nov 25, 2026).
[^sam-sp-mar]: SailPoint, Identity Security Cloud, "Machine account requests" (a form, attribute mappings and approvals per subtype; the source owner approves by default), <https://documentation.sailpoint.com/saas/help/machine/account_requests.html>, and the API's create machine account request (`formId`), <https://developer.sailpoint.com/docs/api/create-machine-account-request-v-1> (accessed Nov 25, 2026).
[^sam-sp-mis]: SailPoint, "Machine Identity Security" and "Configuring Accounts" (Identity Security Cloud; owner by attribute mapping; no owner when several identities match; account owners review in certifications), <https://documentation.sailpoint.com/saas/help/machine/index.html>, <https://documentation.sailpoint.com/saas/help/machine/account_configuration.html> (accessed Nov 20, 2026).
[^sam-sp-search]: SailPoint, Identity Security Cloud, "Saved Searches" (subscriptions sent daily, weekly or monthly), <https://documentation.sailpoint.com/saas/help/search/saved-searches.html> (accessed Nov 25, 2026).
[^sam-sp-trigger]: SailPoint Developer Community, event triggers, "Access Request Submitted" (a request-response trigger for a preliminary approval or denial before the next approver; the request goes on only if the service approves in time), <https://developer.sailpoint.com/docs/extensibility/event-triggers/triggers/access-request-submitted>; the approval-type condition is from a forum thread, <https://developer.sailpoint.com/discuss/t/access-request-submitted-trigger-in-isc-workflows/210754> (accessed Nov 25, 2026).
[^sam-spn-compose]: Microsoft Learn, "How Clients Compose a Service's SPN" (the SPN form; the service class and host required), <https://learn.microsoft.com/windows/win32/ad/how-clients-compose-a-serviceampaposs-spn> (accessed Nov 24, 2026).
[^sam-sql-spn]: Microsoft Learn, "Troubleshoot SQL Server Kerberos and authentication failures with gMSAs," `setspn -L` on the gMSA, <https://learn.microsoft.com/troubleshoot/sql/database-engine/startup-shutdown/gmsa-kerberos-authentication-failures> (accessed Nov 9, 2026).
[^sam-task]: Microsoft Learn, "Modify and remove assessment tasks," modify existing assessment tasks (`New-ScheduledTaskPrincipal -LogonType Password` with a gMSA), <https://learn.microsoft.com/services-hub/microsoft-engage-center/health/modify-and-remove-assessment-tasks> (accessed Nov 9, 2026).
[^sam-validated-spn]: Microsoft Learn, "Validated-SPN validated writes," <https://learn.microsoft.com/windows/win32/adschema/r-validated-spn> (accessed Nov 29, 2026).
[^sam-ztmm]: Cybersecurity and Infrastructure Security Agency, *Zero Trust Maturity Model*, Version 2.0, April 2023, cross-cutting capabilities and Table 2 (Identity, Automation and Orchestration), <https://www.cisa.gov/sites/default/files/2023-04/zero_trust_maturity_model_v2_508.pdf> (accessed Nov 20, 2026).

## Download

**[msa-request-pack.zip](../../../downloads/msa-request-pack.zip)**: seven Word forms in `forms/`, `request_template.csv`, twelve worked examples in `examples.csv`, the checker `Test-MsaRequest.ps1` with its `standard.json`, the name suggester `Get-MsaNameSuggestion.ps1`, the Copilot prompt sheet `copilot-prompts.md`, and the tests. It also carries the Non-Person Identity kit's Chapter 12 module, because the checker runs that chapter's request check, and the [production proposal](#production-proposal) in `proposal/`. The same files are in the repository's [`examples/msa-request-pack`](https://github.com/WhalerMike/modernization-workbook/tree/main/examples/msa-request-pack) folder.

## Two sides, one direction

| This public workbook | Your agency |
|---|---|
| The forms, the template, the checker and fictional examples | Your filled requests, your systems, servers and people |
| Updated through reviewed pull requests | Kept where your access management tool and ServiceNow keep requests |
| Nothing from your agency | Nothing goes back: no issues, pull requests or pasted rows |

## Which form, and where it goes

**Status: workbook recommendation** ([WD-162](../../about/decision-register.md#wd-162), [WD-163](../../about/decision-register.md#wd-163)).

| You want to | Form | Then |
|---|---|---|
| A new account for a new workload | `01-new-account-request.docx`, and a row in the CSV with `RequestKind` `New` | The request goes to SailPoint, through the agency's system access management tool; its form and pre-approval workflow apply the same checks as the checker ([how it's enforced](#msa-standard-enforcement)) |
| Replace an existing service account with a gMSA or dMSA | `02-migration-request.docx`, and a CSV row with `RequestKind` `Migrate` and `Supersedes` | The same; the [decision path](service-account-migration.md#decision-path) decides gMSA or dMSA |
| Change an existing account: a host, an SPN, the risk tier or the end date | `07-change-request.docx`, and a CSV row with `RequestKind` `Change`, its `ChangeType` and its `ChangeItems` | SailPoint approves; Chapter 06 plans the change, and a reviewer approves the plan by its hash ([who runs each change](#changes)) |
| Change an owner or the sponsor | `03-owner-change-request.docx` | SailPoint approves; the pipeline rewrites a gMSA's tags ([recommendation WD-185](../../about/decision-register.md#wd-185)), and a person a dMSA's; Chapter 12 flags any tag that still disagrees |
| Retire an account | `04-retirement-request.docx` | The standard's [S10](#msa-standard-steps): disabled, then deleted after 90 days, never an account a dMSA superseded |
| Approve a request | `05-approver-checklist.docx` | Purpose, risk, hosts, people and any end date: nothing a rule can check |
| Record the change | `06-servicenow-change-template.docx` | The fields ServiceNow's change model requires before Implement. Requiring them makes the record complete; ServiceNow never approves ([recommendation WD-162](../../about/decision-register.md#wd-162)) |

: The forms {.striped .hover}

![Which form to use.](../../images/diagrams/guides/art/msa-which-form.png){#fig-msa-which-form fig-alt="Which Form Do I Need? What do you want to do? Get a new account: Form 01. Replace an old one: Form 02. Hand it to a new owner: Form 03. Retire it: Form 04. Add a server, a name or a new end date: Form 07. Forms 05 and 06 are for other people: 05 is for the approver. 06 is for the ServiceNow change."}

### Changes, and who runs each {#changes}

**Status: workbook recommendation** ([recommendation WD-185](../../about/decision-register.md#wd-185)).

A change request changes one thing on an account that already exists. Its CSV row is the account as it will be after the change: `Hosts` and `Spns` are the full lists after it, and `ChangeItems` names what's added or removed. Chapter 12 checks it, and [Chapter 06](../../project-plans/developer-workbooks/non-person-identity/06-gmsa-dmsa-and-the-kerberos-island.md#a-change-to-an-existing-account)'s `New-NpiKrbChangePlan` reads the account in AD, refuses a request that doesn't match it, and plans the change under the same rule as every other write: a reviewer approves the plan's SHA-256, and the write carries the SailPoint request and the ServiceNow change *(design guidance)*.

| `ChangeType` | `ChangeItems` | Chapter 06 plans | Who sends the write | Then |
|---|---|---|---|---|
| `AddHost` | The hosts added | A gMSA: `Set-ADGroup -Replace @{ member = ... }` on its one `DL-gMSA-<app>-Hosts` group, with every host after the change ([recommendation WD-160](../../about/decision-register.md#wd-160)). A dMSA: `Set-ADServiceAccount -PrincipalsAllowedToRetrieveManagedPassword`, because a dMSA's retrievers are its hosts ([recommendation WD-173](../../about/decision-register.md#wd-173)) | The pipeline for a gMSA ([recommendation WD-185](../../about/decision-register.md#wd-185)). A dMSA's is always a person's ([recommendation WD-163](../../about/decision-register.md#wd-163)) | On each added host, a person restarts it, then runs `Install-ADServiceAccount` and `Test-ADServiceAccount`[^mrp-gmsa] |
| `RemoveHost` | The hosts removed | The same write, without them. A change never removes the last host: that's a retirement (form 04) | The same | A person runs `Uninstall-ADServiceAccount` on each removed host (WD-163) |
| `AddSpn` | The SPNs added | `setspn -S <spn> <account>`, which adds the SPN after checking that no duplicate exists[^mrp-setspn] | The pipeline for a gMSA; a person for a dMSA | Nothing more |
| `RemoveSpn` | The SPNs removed | `setspn -D <spn> <account>`[^mrp-setspn] | The same | An account left with no SPN should be outbound-only (NPI-STD-15) |
| `Tier` | Blank: the new tier is `RiskTier` | The seven tags rewritten as the description, naming this request and change: `Set-ADServiceAccount -Description` | The pipeline for a gMSA; a person for a dMSA | The certification cadence follows the new tier ([recommendation WD-166](../../about/decision-register.md#wd-166)) |
| `EndDate` | Blank: the new date is `EndDate` | The same rewrite, for an account whose `EntraTarget` is `KeepKerberos`; the date may be no later than program G5, or the island's end of life ([recommendation WD-165](../../about/decision-register.md#wd-165)) | The same | Chapter 03's decisions record the date in a reviewed pull request |

: Change requests (design guidance) {.striped .hover}

For a gMSA, the pipeline's own gMSA, `gmsa-msapipe`, sends these writes from the approved plan (`-RunAs Pipeline`). [WD-185](../../about/decision-register.md#wd-185) gives it three rights, each scoped to objects that hold only application managed service accounts or their retriever groups, never its own account or group, which sit in the Tier 0 OU ([recommendation WD-187](../../about/decision-register.md#wd-187)): write of `member` on the groups in a retriever-group OU that holds only `DL-gMSA-<app>-Hosts` groups, and write of `servicePrincipalName` and of `description` on the gMSAs in the service-account OU. The SPN right is the property write, because Learn's *Validated write to service principal name* covers only SPNs that match the account's DNS host name,[^mrp-validated-spn] which a service's SPN doesn't. The service accounts guide's [Set it up once](#msa-standard-setup), step 5, delegates them. A dMSA's changes stay with a person, signed in with each right (`-RunAs Person`, [WD-163](../../about/decision-register.md#wd-163)).

## Fill in and check a request

**Status: workbook recommendation** ([recommendation WD-173](../../about/decision-register.md#wd-173)); the example rows are **example only**.

1. Copy `request_template.csv` and add one row per request. The column list and the rules are in `copilot-prompts.md`; the twelve rows in `examples.csv` show a new IIS application pool, a payroll service with an SPN, a SQL Server engine and Agent pair with role suffixes, a dMSA migration, and one change of each type to those accounts.
2. Copy `standard.json` and put your domain and OUs in it.
3. From the `msa-request-pack` folder, in PowerShell 7.1 or later, run the checker on your copy:

    ```powershell
    ./Test-MsaRequest.ps1 -Path my-requests.csv -OutputPath out/check -StandardPath my-standard.json
    ```

    On the examples it prints:

    ```text
    RequestId     Account        Ready Rules
    ---------     -------        ----- -----
    REQ-2026-0401 gmsa-visitor$   True
    REQ-2026-0402 gmsa-payroll$   True
    REQ-2026-0403 gmsa-hrdb-sql$  True
    REQ-2026-0404 gmsa-hrdb-agt$  True
    REQ-2026-0405 dmsa-billing$   True
    REQ-2026-0406 gmsa-payroll$   True
    REQ-2026-0407 gmsa-payroll$   True
    REQ-2026-0408 gmsa-payroll$   True
    REQ-2026-0409 gmsa-payroll$   True
    REQ-2026-0410 gmsa-payroll$   True
    REQ-2026-0411 gmsa-hrdb-sql$  True
    REQ-2026-0412 dmsa-billing$   True
    ```

4. Fix every row that isn't `Ready`, then fill in the form and submit the request.

The checker runs [Chapter 12](../../project-plans/developer-workbooks/non-person-identity/12-the-managed-service-account-standard.md)'s request check, NPI-STD-03 to -09, the same check SailPoint's pre-approval workflow runs. The approval and the change record (NPI-STD-01 and -02) don't exist before submission, so it skips them. Its own checks are MSA-REQ-01 to -08: `Migrate` without `Supersedes`, a role that doesn't fit the workload, the same person as both owners, `KeepKerberos` with no end date, a new dMSA, a tag that can't be written, a `Change` row with no known `ChangeType` (or a change type on another row), and change items that don't fit the row (an added host missing from `Hosts`, a removed SPN still in `Spns`, an SPN not in Learn's form, items on a tier change, an end date on an account that isn't kept on Kerberos). When a name breaks the standard (NPI-STD-03), the finding ends with the name the [suggester](#names-suggester) builds from the same fields, for example `expected name gmsa-payroll$`. It writes nothing to any system.

## Tags: one set, from AD to Entra {#tags}

**Status: workbook recommendation** ([recommendation WD-175](../../about/decision-register.md#wd-175)); the Entra side is **on hold** until custom security attributes are confirmed in GCC ([recommendation WD-176](../../about/decision-register.md#wd-176)).

Every account carries the same seven tags, from the day it's created to the day it moves to Entra ([recommendation WD-175](../../about/decision-register.md#wd-175)):

| Tag | Value | From |
|---|---|---|
| `SystemId` | The system's ID in the system inventory | The request |
| `Owner1`, `Owner2` | The two technical owners, by user principal name | SailPoint, the source for owners ([recommendation WD-164](../../about/decision-register.md#wd-164)) |
| `Sponsor` | The federal sponsor | SailPoint |
| `Environment` | `prod`, `test` or `dev` | The request |
| `Tier` | `R1`, `R2` or `R3`, the risk tier that sets the certification cadence ([recommendation WD-166](../../about/decision-register.md#wd-166)) | The request |
| `EntraTarget` | Where the workload goes when it moves: `ManagedIdentity`, `AppRegistrationFederated`, `AppRegistrationCertificate`, `GmsaPlusAppRegistration`, `KeepKerberos`, `Retire` or `Undecided` | [Chapter 03](../../project-plans/developer-workbooks/non-person-identity/03-the-migration-path-matrix-as-code.md)'s targets |

: The tags (WD-175) {.striped .hover}

| Where | How the tags are held | Written by |
|---|---|---|
| The AD account | `key=value` pairs in its description, with the request and change numbers: `SystemId=SYS-0233; Owner1=…; Owner2=…; Sponsor=…; Environment=prod; Tier=R1; EntraTarget=KeepKerberos; Request=REQ-2026-0403; Change=CHG…` | The pipeline, from the approved request: Chapter 06's plan passes them as `-Description` when it creates the account, and won't create one without them |
| The Entra identity it moves to, until a tenant check confirms custom security attributes in GCC ([recommendation WD-176](../../about/decision-register.md#wd-176)) | A service principal's `tags`, one `npi:<Key>=<Value>` string per key, which Microsoft Graph can filter, and its `notes`, the whole tag string with the request and change (at most 1,024 characters).[^mrp-sp-props] A managed identity's service principal can't be modified directly, so a managed identity carries them as Azure resource tags (next two rows) | Migration C's step that creates the identity ([service accounts guide](service-account-migration.md#migration-c)); the checker writes them as `entra-tags.json` |
| The Entra identity it moves to, once the tenant check confirms them | Custom security attributes in the `NonPersonIdentity` attribute set, on the service principal or managed identity. They're free in every edition of Entra ID, can be assigned to service principals, and Attribute Assignment Administrator can set them on managed identities; a value is at most 64 characters[^mrp-csa] [^mrp-csa-role] | The same step, copying the values from the fallback; the checker writes the body as `entra-custom-security-attributes.json` |
| A user-assigned managed identity's Azure resource | Azure resource tags with the same keys, which aren't inherited from the resource group[^mrp-azure-tags] | The same step |
| A system-assigned managed identity | Azure resource tags on the resource it belongs to: the identity type takes no tags of its own[^mrp-az-support] | The same step |
| AWS GovCloud (US) and OCI identities | The tags WD-172 set, with `Environment`, `Tier` and `EntraTarget` added | Their owners, checked by VK-NPI-10 *(the two new keys are not yet in the check)* |

: Where the tags live {.striped .hover}

Entra Connect's default rules don't sync gMSAs,[^mrp-sync] so the AD tags don't flow to Entra by themselves: the step that creates the Entra identity copies them, which is why they're kept in the same keys. The AD description is readable by any authenticated user in the domain, so it holds only names already in the directory. The checker writes each request's Entra tags in both forms. `entra-tags.json` is the fallback, the service principal's `tags` and `notes` as `Update-MgServicePrincipal -Tags -Notes` takes them, and the Azure resource tags:

```json
{
  "servicePrincipal": {
    "tags": ["npi:SystemId=SYS-0233", "npi:Owner1=hrdb.dba@contoso.example", "npi:Owner2=hrdb.backup@contoso.example", "npi:Sponsor=hr.sponsor@contoso.example", "npi:Environment=prod", "npi:Tier=R1", "npi:EntraTarget=KeepKerberos"],
    "notes": "SystemId=SYS-0233; Owner1=hrdb.dba@contoso.example; Owner2=hrdb.backup@contoso.example; Sponsor=hr.sponsor@contoso.example; Environment=prod; Tier=R1; EntraTarget=KeepKerberos; Request=REQ-2026-0403; Change=PENDING"
  },
  "azureResourceTags": { "SystemId": "SYS-0233", "Owner1": "hrdb.dba@contoso.example", "Owner2": "hrdb.backup@contoso.example", "Sponsor": "hr.sponsor@contoso.example", "Environment": "prod", "Tier": "R1", "EntraTarget": "KeepKerberos" }
}
```

`entra-custom-security-attributes.json` is the target, in Microsoft Graph's shape for a custom security attribute,[^mrp-graph] which `Update-MgServicePrincipal -CustomSecurityAttributes` takes as a hashtable:

```json
{
  "customSecurityAttributes": {
    "NonPersonIdentity": {
      "@odata.type": "#Microsoft.DirectoryServices.CustomSecurityAttributeValue",
      "SystemId": "SYS-0233",
      "Owner1": "hrdb.dba@contoso.example",
      "Owner2": "hrdb.backup@contoso.example",
      "Sponsor": "hr.sponsor@contoso.example",
      "Environment": "prod",
      "Tier": "R1",
      "EntraTarget": "KeepKerberos"
    }
  }
}
```

The [Non-Person Identity guide's Step 1f](non-person-identity-implementation.md#step-1f-owner) puts the same tags on every service principal and managed identity, not only the ones that move from AD, in the same two forms.

## Names that line up with Entra {#names}

**Status: workbook recommendation** ([WD-159](../../about/decision-register.md#wd-159), [WD-173](../../about/decision-register.md#wd-173), [WD-175](../../about/decision-register.md#wd-175)).

Entra has no naming policy for app registrations, service principals or managed identities: its naming policy covers Microsoft 365 groups ([Book 04, Chapter 09](../b04-access/09-access-governance.md#microsoft-365-group-naming-policy)). Learn's governance page for Entra service accounts says to create a naming convention so they can be searched, sorted and filtered.[^mrp-govern] Azure's Cloud Adoption Framework names a user-assigned managed identity `id-<app>-<environment>-<region>-<###>`, and says to put only what stays constant in a name and the rest in tags.[^mrp-caf]

So the workbook recommends one short name for a system everywhere *(design guidance, [WD-175](../../about/decision-register.md#wd-175))*:

| The system `payroll` | Name |
|---|---|
| Its gMSA today | `gmsa-payroll` ([WD-159](../../about/decision-register.md#wd-159), [WD-173](../../about/decision-register.md#wd-173)) |
| The managed identity it moves to | `id-payroll-prod-<region>-001`, the Cloud Adoption Framework's form |
| Its app registration, if the target is one | The same short name; the workbook sets no prefix for app registrations, and the Cloud Adoption Framework gives none |

: One short name (design guidance) {.striped .hover}

![One short name for a system, everywhere.](../../images/diagrams/guides/art/msa-one-short-name.png){#fig-msa-one-short-name fig-alt="One Short Name, Everywhere: So you can find it again after it moves. The system: payroll (an example). In AD today: gmsa-payroll: Its gMSA. In Azure later: id-payroll-prod-... Its managed identity. If it needs an app: payroll: Its app registration. The tags go with it, too: Same owners, same system number."}

The AD name doesn't carry the environment or the region: 15 characters leave no room, and the forest already says which environment an account is in. The tags carry them.

## Suggest the names {#names-suggester}

**Status: workbook recommendation**: the suggester applies [WD-159](../../about/decision-register.md#wd-159), [WD-173](../../about/decision-register.md#wd-173).

`Get-MsaNameSuggestion.ps1` builds every name the standard sets for an account from a system's fields, so an owner doesn't have to know the rules to get them right: the account ([WD-159](../../about/decision-register.md#wd-159), [WD-173](../../about/decision-register.md#wd-173)), its DNS host name, its retriever group ([recommendation WD-160](../../about/decision-register.md#wd-160)), the SPNs for its hosts and service classes, the Entra managed identity it will move to and its seven tags ([recommendation WD-175](../../about/decision-register.md#wd-175)). It runs in Windows PowerShell 5.1 and PowerShell 7 and prints the same text in both. It reads nothing but its parameters and `standard.json`, unless you add `-CheckForest`.

From the `msa-request-pack` folder:

```powershell
./Get-MsaNameSuggestion.ps1 -SystemId SYS-0233 -AppShortName hrdb -Role sql -AccountType gMSA -Environment prod -Hosts HRSQL01 -ServiceClass MSSQLSvc -Port 1433 -Region eastus -Owner1 hrdb.dba@contoso.example -Owner2 hrdb.backup@contoso.example -Sponsor hr.sponsor@contoso.example -Tier R1 -EntraTarget KeepKerberos
```

It prints:

```text
AccountName      gmsa-hrdb-sql$
AccountType      gMSA
DnsHostName      gmsa-hrdb-sql.corp.contoso.example
RetrieverGroup   DL-gMSA-hrdb-Hosts
Hosts            HRSQL01
Spns             MSSQLSvc/hrsql01.corp.contoso.example:1433
ManagedIdentity  id-hrdb-prod-eastus-001
Tags             SystemId=SYS-0233; Owner1=hrdb.dba@contoso.example; Owner2=hrdb.backup@contoso.example; Sponsor=hr.sponsor@contoso.example; Environment=prod; Tier=R1; EntraTarget=KeepKerberos
Ready            True
```

A value that breaks a rule is fixed where a rule fixes it, and said so: a capital is lowercased, and a hyphen or another character the short name can't hold is dropped. A name over 15 characters is shortened at `<app>`, never at the prefix or the role, and reported as a finding, because the short name on the system's record has to change first, so the account, its group and its Entra identity share it:

```powershell
./Get-MsaNameSuggestion.ps1 -SystemId SYS-0601 -AppShortName payrollreports -Role rs -Environment prod -Hosts RPT01
```

```text
AccountName      gmsa-payroll-rs$
AccountType      gMSA
DnsHostName      gmsa-payroll-rs.corp.contoso.example
RetrieverGroup   DL-gMSA-payroll-Hosts
Hosts            RPT01
Spns             (none)
ManagedIdentity  id-payroll-prod-<region>-001
Tags             SystemId=SYS-0601; Owner1=<owner1-upn>; Owner2=<owner2-upn>; Sponsor=<sponsor-upn>; Environment=prod; Tier=<R1|R2|R3>; EntraTarget=Undecided
Ready            False
  NAME-LENGTH     Finding gmsa-payrollreports-rs is 22 characters; the standard allows 15 before the $, shortened at <app>, so the short name can have 7 characters here. 'payroll' is only the first 7: choose the short name on the system's record, check it isn't another system's (-CheckForest), and ask again (WD-173, WD-175)
```

The cut-off name here is another system's short name, which is why the suggester doesn't choose it for you. `-CheckForest` looks up, read only, whether the account name, its retriever group and each SPN already exist, with `Get-ADObject` from the ActiveDirectory module; give `-Server` a global catalog (`<dc>:3268`) to search the whole forest, because Learn requires a gMSA's name to be unique in the forest.[^mrp-gmsa] It reports a clash as a finding and never renames. The standard never adds a number: when its name for a new account is taken, by another system's account or a leftover, the system's short name on its record changes, and you ask again ([recommendation WD-185](../../about/decision-register.md#wd-185)). The pack's fixture shows what it reports:

```powershell
./Get-MsaNameSuggestion.ps1 -SystemId SYS-0412 -AppShortName payroll -Environment prod -Hosts PAY01 -ServiceClass HTTP -SpnHost reports -CheckForest -ForestFixturePath tests/fixtures/forest.json
```

```text
AccountName      gmsa-payroll$
AccountType      gMSA
DnsHostName      gmsa-payroll.corp.contoso.example
RetrieverGroup   DL-gMSA-payroll-Hosts
Hosts            PAY01
Spns             HTTP/reports.corp.contoso.example
ManagedIdentity  id-payroll-prod-<region>-001
Tags             SystemId=SYS-0412; Owner1=<owner1-upn>; Owner2=<owner2-upn>; Sponsor=<sponsor-upn>; Environment=prod; Tier=<R1|R2|R3>; EntraTarget=Undecided
Ready            False
Forest           2 clash(es)
  FOREST-NAME     Finding gmsa-payroll$ already exists (msDS-GroupManagedServiceAccount CN=gmsa-payroll,OU=Service Accounts,DC=corp,DC=contoso,DC=example). The standard never adds a number: if it's this system's account, ask for a change, not a new account; if it's another system's or a leftover, this system's short name on its record changes, then ask again (WD-185)
  FOREST-GROUP    Info    DL-gMSA-payroll-Hosts already exists: a second account for the same system uses the same group (WD-159); if the group isn't this system's, its short name is taken
  FOREST-SPN      Finding HTTP/reports.corp.contoso.example is already registered on svc-reports: setspn -S would refuse it. Move it in the switch window (Migration A, step A5) or name a different SPN
```

`-SpnHost` names the host clients connect to when it isn't the server, such as a load-balanced site's name; without it, the SPNs use `-Hosts`. Add `-AsObject` to get the result as an object for a script, which is how the checker calls it. At work, against your forest, from a machine with the ActiveDirectory module:

```powershell
./Get-MsaNameSuggestion.ps1 -SystemId <system-id> -AppShortName <app> -Environment prod -Hosts <host1>,<host2> -ServiceClass HTTP -SpnHost <site-name> -StandardPath my-standard.json -CheckForest -Server <dc>:3268
```

### SailPoint calling the same rules {#sailpoint-rules}

**Status: workbook recommendation** ([recommendation WD-174](../../about/decision-register.md#wd-174)); **not yet tested** in a SailPoint tenant.

SailPoint can't run the suggester itself, but it can apply the same rules at the two points [WD-174](../../about/decision-register.md#wd-174) sets, so the form, the workflow and the owner's own check agree *(design guidance)*:

1. **The request form.** SailPoint's forms mark fields required, set a maximum length, check a regular expression with its own error message, and show or hide fields by condition.[^mrp-sp-forms] Give the app short name `^[a-z][a-z0-9]*$` and a maximum of 10 characters (15 less `gmsa-`). Make the role, the account type, the environment, the tier, the Entra target and the change type lists to pick from, with the values in `pack_schema.py`, and show the host and SPN item fields only for the change types that use them. The form can't check a short name and a role together against the 15 characters, or a clash in the forest; the workflow does.
2. **The workflow before approval.** An *Access Request Submitted* trigger is request-response: its workflow returns a preliminary approval or denial before an approver sees the request.[^mrp-sp-trigger] The workflow's *HTTP Request* action calls an external system with GET, POST, PATCH, PUT or DELETE, by basic authentication, a custom authorization or OAuth 2.0 client credentials, and expects a JSON response.[^mrp-sp-actions] Point it at an agency-hosted service that runs `Test-MsaRequest.ps1` on the request's fields (which runs the suggester) and the suggester's `-CheckForest` with a read-only account, and returns the findings as JSON; the workflow denies a request with a `Finding` and puts the findings, the expected name among them, in the comment.

The service isn't built yet (WD-174), so it has no interface to document here, and the pages read don't say which field names the trigger passes for a form's values: *not yet specified*. Build the service so it calls the pack's scripts rather than copying their rules, and the rules stay in one place. The screens for the form, the approvals and the trigger subscription, and what SailPoint's pages do and don't confirm about the trigger and the HTTP Request action's credentials in a FedRAMP tenant, are in [Part D of the vendor setup guide](snow-sailpoint-vendor-setup.md#part-d).

## Proposing it for production {#production-proposal}

**Status: for the agency to decide.**

The pack's `proposal/` folder is a neutral proposal to take the recommended standard into production, for the authorizing official and the change advisory board, with a technical appendix for engineers. It restates nothing new: each part summarizes and links the page that holds it.

| File | What it holds |
|---|---|
| `msa-production-proposal.docx` | The problem; the proposed design as one table of decisions ([WD-123 to WD-176](../../about/decision-register.md#wd-159), and [WD-185](../../about/decision-register.md#wd-185)); the flow from the agency's system access management tool through SailPoint, ServiceNow and the pipeline to certification; the lifecycle; the naming standard and its [five enforcement layers](#msa-standard-enforcement); rollout by the guide's [change-safety rings](service-account-migration.md#sam-control-states) with a 30-day parallel run; the controls the evidence supports, from [the standard's steps](#msa-standard-steps); the [dangers](service-account-migration.md#dangers) and their guards; the prerequisites; open items; the decisions requested; and one table of placeholders |
| `msa-production-proposal.pptx` | The same story in 12 slides, with speaker notes |
| `day2-test-script.md`, `Invoke-MsaDay2ReadOnly.ps1` | Day 2 at work: read-only production checks (the KDS root key's age, never its value; domain controller versions and functional levels; user accounts used as services and their SPNs; existing managed accounts; who can create in the service-account OU), each saving an evidence file that fills a placeholder; then one gMSA in a test domain, [Module 15](../../training/non-person-identity/15-your-first-gmsa.md)'s steps, installed, tested and backed out |
| `proposal-prompts.md` | Copilot prompts: fill the placeholders from the evidence, review the proposal for gaps, draft the board's summary |

: The production proposal {.striped .hover}

It proposes gMSAs now and dMSAs once the domain controllers reach Windows Server 2025: a dMSA needs at least one Windows Server 2025 domain controller that the hosts can discover, and every host that uses it on Windows Server 2025.[^mrp-dmsa-faq] The workbook assumes its recommended [server standard](../b00-orientation/01-why-modernize-now.md#the-workbooks-server-standard), Windows Server 2019 at minimum, so the Day 2 read of the domain controllers confirms or corrects that. A test OU inside the production domain is still production: every production write goes through the approved Chapter 06 plan ([recommendation WD-168](../../about/decision-register.md#wd-168)), so the script's one write runs only in a test domain. It describes the [Change request](#changes) and the [name suggester](#names-suggester) as part of the solution, with the change rights [WD-185](../../about/decision-register.md#wd-185) gives the pipeline.

### A decision paper for the agency's working group {#decision-paper}

**Status: for the agency to decide.**

The proposal presents the design as the agency's, ready for approval. The workbook's design is a recommendation, so before the proposal the agency's working group decides it for itself. The pack's `decision-paper/` folder is a stand-alone paper for that meeting: it assumes the reader hasn't read the workbook, cites only Microsoft Learn and Akamai's BadSuccessor research, and uses its own example names. It puts six questions to the group, each with options, a recommendation and a record to fill in: whether the automation makes account changes itself, with three narrow rights; where the automation's own account and other Tier 0 accounts live, so its rights can't reach them; one host group per gMSA; who changes a dMSA; who deletes an account; and what name a new account gets when the standard name is taken. It ends with a decision tree, the steps to put it in place, a record of decisions and a glossary. It suggests no waiting period before a delete: the agency fills that in (the workbook recommends 90 days, the same as Defender for Identity's stale service account assessment, [WD-167](../../about/decision-register.md#wd-167)).

**[MSA_Change_Decision_Paper.docx](files/MSA_Change_Decision_Paper.docx)** is the same Word file on its own. Fill it in at work; nothing comes back.

A second paper in the same folder comes first: **[Forest_Readiness_Decision_Paper.docx](files/Forest_Readiness_Decision_Paper.docx)**, *Before the first gMSA*. The service accounts guide's [Set it up once](#msa-standard-setup) and [Module 15](../../training/non-person-identity/15-your-first-gmsa.md) present the forest's settings as the workbook recommends them; this paper puts them to the agency as eight decisions, each with options, a recommendation and a record: who creates the KDS root key and when; the OU names and where they sit; who may create a gMSA; the password interval, which is set only at creation; the encryption types; gMSAs now and dMSAs when the domain controllers allow; where the Tier 0 accounts live; and the naming standard. It ends with five read-only checks to run in production first (KDS root keys, domain controller versions, functional levels, existing managed accounts, and who may create in the chosen OU) and the setup in order. Like the first paper, it stands alone and cites only Microsoft Learn and Akamai.

## Using Copilot at work

**Status: example only.**

`copilot-prompts.md` has six prompts: draft a row from what you know, find the SPNs a workload needs, check a row against the rules, explain a finding, draft a change row, and turn the suggester's output into a request. `proposal/proposal-prompts.md` has four for the [production proposal](#production-proposal). Use Microsoft 365 Copilot Chat signed in with your work account, follow your agency's AI-use policy on what you may paste, and run the checker on every row Copilot drafts: a suggestion isn't an approval, and it isn't evidence.

## What couldn't be verified {#what-couldnt-be-verified}

**Status: open.**

- Whether custom security attributes are available in Microsoft 365 GCC tenants: Learn's Graph pages list their APIs for the worldwide service, which GCC tenants use, but the feature-availability page for US Government has no row for them and no page confirms them for GCC. The workbook recommends treating them as unavailable until a tenant check confirms them ([recommendation WD-176](../../about/decision-register.md#wd-176)).
- Whether a managed identity's service principal takes `tags` or `notes`: Learn says it can't be modified directly ([Book 04, Chapter 05](../b04-access/05-applications-and-workload-identities.md#two-objects-for-one-application)), so the workbook recommends Azure resource tags, and custom security attributes once confirmed.
- Whether AD's cloud extension attributes can be set on a gMSA: Learn's class pages don't list them, so the workbook recommends the description.
- Which field names SailPoint's *Access Request Submitted* trigger passes for a form's values, for the *HTTP Request* action to send to the checking service: the trigger's page read doesn't list a form's fields.

## Questions for the program owner

1. Who in the agency holds Attribute Definition Administrator for the `NonPersonIdentity` set, and who holds Attribute Assignment Administrator for the pipeline?

<!-- revisions:start: generated by scripts/generate_revisions.py from data/editions.yml; edit those, not this section -->

## Version and revision history {#version-history}

**Version 1.4**, in [edition 2026.12.4](../../about/archive.md#edition-2026-12-4) (December 10, 2026). Every edition is kept on the [Archive](../../about/archive.md) page; every change between editions is in the [commit history](https://github.com/WhalerMike/modernization-workbook/commits/main/docs/books/guides/msa-request-pack.md).

| Version | Edition | Date | Changes |
|---|---|---|---|
| 1.4 | [2026.12.4](../../about/archive.md#edition-2026-12-4) | 2026-12-10 | Record edition 2026.12.3: ZTA and Book 11 decks re-recorded, zta-results -Detail ([#1004](https://github.com/WhalerMike/modernization-workbook/pull/1004)) |
| 1.3 | [2026.12.3](../../about/archive.md#edition-2026-12-3) | 2026-12-10 | Record edition 2026.12.2: the 8 re-recorded decks ([#988](https://github.com/WhalerMike/modernization-workbook/pull/988)) |
| 1.2 | [2026.12.2](../../about/archive.md#edition-2026-12-2) | 2026-12-06 | Record edition 2026.12.1: every deck with a video, and the narration audio on a companion Release ([#986](https://github.com/WhalerMike/modernization-workbook/pull/986)) |
| 1.1 | [2026.12.1](../../about/archive.md#edition-2026-12-1) | 2026-12-06 | Record edition 2026.12: 42 re-recorded decks, every published deck and the Word editions ([#983](https://github.com/WhalerMike/modernization-workbook/pull/983)) |
| 1.0 | [2026.12](../../about/archive.md#edition-2026-12) | 2026-12-05 | Managed service account request pack, and one tag set from AD to Entra (WD-175) ([#772](https://github.com/WhalerMike/modernization-workbook/pull/772)); Approve the 27 pages #772 and #782 changed (Mike, Nov 25) ([#790](https://github.com/WhalerMike/modernization-workbook/pull/790)); WD-176: custom security attributes are treated as unavailable in GCC until a tenant check confirms them ([#809](https://github.com/WhalerMike/modernization-workbook/pull/809)); Chapter 06 writes the WD-175 tags on each new gMSA and dMSA ([#808](https://github.com/WhalerMike/modernization-workbook/pull/808)); Managed service account production proposal: Word proposal, deck, Day 2 test script and Copilot prompts ([#879](https://github.com/WhalerMike/modernization-workbook/pull/879)); Managed service account standard: change requests and a name suggester (WD-185 drafted, not decided) ([#881](https://github.com/WhalerMike/modernization-workbook/pull/881)); ServiceNow and SailPoint, click by click: the vendor setup guide ([#884](https://github.com/WhalerMike/modernization-workbook/pull/884)); Approve: 131 waiting pages, WD-184, WD-185 (option 2) and WD-186 ([#887](https://github.com/WhalerMike/modernization-workbook/pull/887)); and 10 more ([all changes](https://github.com/WhalerMike/modernization-workbook/compare/edition-2026.11.5...edition-2026.12)) |

: Versions of this guide, newest first {.striped .hover}

<!-- revisions:end -->

[^mrp-gmsa]: Microsoft Learn, "Manage group Managed Service Accounts" (the name is unique in the forest; `Install-ADServiceAccount` and `Test-ADServiceAccount` on each host, and `Uninstall-ADServiceAccount`), <https://learn.microsoft.com/windows-server/identity/ad-ds/manage/group-managed-service-accounts/group-managed-service-accounts/manage-group-managed-service-accounts> (accessed Nov 28, 2026).
[^mrp-setspn]: Microsoft Learn, "Setspn" (`-S` adds the specified SPN after verifying that no duplicates exist; `-D` deletes the specified SPN), <https://learn.microsoft.com/windows-server/administration/windows-commands/setspn> (accessed Nov 28, 2026).
[^mrp-validated-spn]: Microsoft Learn, "Validated-SPN validated writes" (validated write to the SPN attribute that is compliant with the computer's DNS host name; applies to the Computer and ms-DS-Managed-Service-Account classes), <https://learn.microsoft.com/windows/win32/adschema/r-validated-spn> (accessed Nov 28, 2026).
[^mrp-sp-forms]: SailPoint, Identity Security Cloud, "Forms" (required fields, lengths, regular expressions with an error message, and conditions), <https://documentation.sailpoint.com/saas/help/forms/index.html> (accessed Nov 25, 2026).
[^mrp-sp-trigger]: SailPoint Developer Community, "Access Request Submitted" event trigger (request-response: a preliminary approval or denial), <https://developer.sailpoint.com/docs/extensibility/event-triggers/triggers/access-request-submitted> (accessed Nov 25, 2026).
[^mrp-sp-actions]: SailPoint, "Workflow Actions," HTTP Request (makes an HTTP request to an external system; DELETE, GET, PATCH, POST or PUT; basic authentication, custom authorization, OAuth 2.0 client credentials or none; a response must be JSON), <https://documentation.sailpoint.com/saas/help/workflows/workflow-actions.html> (accessed Nov 28, 2026).
[^mrp-dmsa-faq]: Microsoft Learn, "Delegated Managed Service Accounts FAQ" (at least one Windows Server 2025 domain controller, discoverable by the client or member server; every client and server on a dMSA-supported operating system), <https://learn.microsoft.com/windows-server/identity/ad-ds/manage/delegated-managed-service-accounts/delegated-managed-service-accounts-faq>, and "Setting up delegated Managed Service Accounts (dMSA) in Windows Server 2025," <https://learn.microsoft.com/windows-server/identity/ad-ds/manage/delegated-managed-service-accounts/delegated-managed-service-accounts-set-up-dmsa> (accessed Nov 28, 2026).
[^mrp-csa]: Microsoft Learn, "What are custom security attributes in Microsoft Entra ID?" (users and service principals; free in all editions; limits: 64-character values, 50 values per object, 100 predefined values), <https://learn.microsoft.com/entra/fundamentals/custom-security-attributes-overview> (accessed Nov 25, 2026).
[^mrp-csa-role]: Microsoft Learn, "Microsoft Entra built-in roles," Attribute Assignment Administrator (`microsoft.directory/azureManagedIdentities/customSecurityAttributes/update`), <https://learn.microsoft.com/entra/identity/role-based-access-control/permissions-reference> (accessed Nov 25, 2026).
[^mrp-azure-tags]: Microsoft Learn, "Use tags to organize your Azure resources and management hierarchy" (50 tag pairs per resource; tags aren't inherited from a resource group or subscription), <https://learn.microsoft.com/azure/azure-resource-manager/management/tag-resources> (accessed Nov 25, 2026).
[^mrp-sync]: Microsoft Learn, "Understanding the default configuration" of Microsoft Entra Connect Sync (the object types the default rules synchronize), <https://learn.microsoft.com/entra/identity/hybrid/connect/concept-azure-ad-connect-sync-default-configuration> (accessed Nov 25, 2026).
[^mrp-graph]: Microsoft Learn, "Assign, update, list, or remove custom security attributes using the Microsoft Graph API" (the `customSecurityAttributes` body with `#Microsoft.DirectoryServices.CustomSecurityAttributeValue`), <https://learn.microsoft.com/graph/custom-security-attributes-examples>, and "Manage custom security attributes for an application" (`Update-MgServicePrincipal -CustomSecurityAttributes`), <https://learn.microsoft.com/entra/identity/enterprise-apps/custom-security-attributes-apps> (accessed Nov 25, 2026).
[^mrp-sp-props]: Microsoft Learn, "servicePrincipal resource type" (Microsoft Graph v1.0: `tags`, custom strings to categorize and identify the service principal, filterable; `notes`, free text for operational purposes, at most 1,024 characters) and "Update servicePrincipal" (available in the global service, which Microsoft 365 GCC tenants use), <https://learn.microsoft.com/graph/api/resources/serviceprincipal>; "Microsoft Graph national cloud deployments," <https://learn.microsoft.com/graph/deployments>, both accessed November 25, 2026.
[^mrp-az-support]: Microsoft Learn, "Tag support for Azure resources," Microsoft.ManagedIdentity (`userAssignedIdentities` supports tags; `Identities` doesn't), <https://learn.microsoft.com/azure/azure-resource-manager/management/tag-support>, accessed November 25, 2026.
[^mrp-govern]: Microsoft Learn, "Governing Microsoft Entra service accounts" (create a naming convention for service accounts to search, sort and filter them), <https://learn.microsoft.com/entra/architecture/govern-service-accounts> (accessed Nov 25, 2026).
[^mrp-caf]: Microsoft Learn, Cloud Adoption Framework, "Define your naming convention" (resource type, workload, environment, region, instance; only constant information in the name, tags for the rest) and "Abbreviation recommendations for Azure resources" (`id` for a user-assigned managed identity), <https://learn.microsoft.com/azure/cloud-adoption-framework/ready/azure-best-practices/resource-naming>, <https://learn.microsoft.com/azure/cloud-adoption-framework/ready/azure-best-practices/resource-abbreviations> (accessed Nov 25, 2026).
