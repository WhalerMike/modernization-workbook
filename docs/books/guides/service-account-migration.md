---
title: "Service Accounts: From User Accounts to gMSAs to Microsoft Entra Workload Identities"
description: "A comparison and migration guide for every kind of service identity, on premises and in the cloud: a user account used as a service, a standalone MSA, a group managed service account (gMSA), a Windows Server 2025 delegated managed service account (dMSA), virtual and computer accounts, a Microsoft Entra app registration with a certificate, system- and user-assigned managed identities (including an Azure Arc-enabled server's), workload identity federation and agent identities. One comparison table, a decision path that lines up with the Non-Person Identity track's dispositions, and three migrations with Microsoft Learn's own commands: a user service account to a gMSA, a user service account to a dMSA, and an on-premises account to a Microsoft Entra workload identity when the workload moves or gains a cloud path. Each step carries its federal requirements and KSIs, the evidence the ISSO keeps, its dangers and its rollback; the scripted versions are the Non-Person Identity kit's."
doc-type: workbook-guide
audience: [Technical, Customer]
family: guides
status: draft
lifecycle: active
tiers_adopted: []
lifecycle_review: 2027-05-01
research-status: draft
research-type: implementation guide
research-book: "Book 02"
review-status: approved
reviewed-sha256: 396cde1da48a759041a8ec825a5267f9ec7251b3a4d0cba09341b4b3ba5df93f
last-reviewed: 2026-11-29
---
# Service Accounts: From User Accounts to gMSAs to Microsoft Entra Workload Identities

*Part of the Non-Person Identity track: the detail under the [implementation guide](non-person-identity-implementation.md)'s [Step 2](non-person-identity-implementation.md#step-2-decide-each-identitys-target) and [Step 5](non-person-identity-implementation.md#step-5-convert-with-a-parallel-run).*

*A service account's password is the one nobody changes, because changing it breaks something; every step in this guide replaces a password someone has to keep with a credential Windows or Microsoft Entra ID keeps instead.*

::: {.callout-tip}
## Which guide?
The Non-Person Identity track has four guides. [*Non-Person Identity: An Implementation Guide*](non-person-identity-implementation.md) runs the whole track as gates G1 to G6, for every non-person identity: AD service accounts, app registrations, managed identities, AI agents, and the workload identities in AWS GovCloud (US) and OCI, with the tenant's credential and privilege rules. [*Service Accounts: From User Accounts to gMSAs to Microsoft Entra Workload Identities*](service-account-migration.md) is part of the same track: the detail under the implementation guide's Steps 2 and 5, one account at a time, with the kinds compared, SPNs, the decision path, the managed service account standard, CyberArk's part and each migration by hand. Run the track and its gates from the first guide; migrate or standardize one account with the second. The gate checklist is the implementation guide's; the service accounts guide's checklist is the per-account one. The third, [*Non-Person Identity: Zero Trust, SASE and Other Clouds*](non-person-identity-zero-trust-sase.md), is the *why*: what keeping a service account costs in Zero Trust and SASE terms, workload by workload and cloud by cloud, and which certificates each move adds or removes. The fourth, [*Requesting a Managed Service Account*](msa-request-pack.md), is the request pack: the forms, a checker that runs the standard's request check before submission, and the tags every account carries to Entra.
:::

::: {.callout-note}
## In this guide
How to compare every kind of service identity the program will meet, choose a target for each workload, and move it there. First, how to read the guide and where its facts come from. Then a comparison of twelve kinds of service identity, on premises and in Microsoft Entra ID, and a decision path that lines up with the Non-Person Identity track's dispositions. Then the managed service account standard: how every gMSA and dMSA is requested in the agency's system access management tool, approved in SailPoint, created by a pipeline, watched with Defender for Identity, attested and retired, with machines running every step they can. Then three migrations, each step with Microsoft Learn's own commands: a user account used as a service to a group managed service account (gMSA), the same account to a Windows Server 2025 delegated managed service account (dMSA), and an on-premises account to a Microsoft Entra workload identity once the workload moves or gains a cloud path. Then how a workload that runs as a gMSA sends mail, on premises and to Exchange Online. Then the special cases Learn documents (containers, Microsoft Entra Domain Services, the sync agents, SQL Server, AD FS), the federal requirements and evidence for each step, dangers, rollback, a checklist and what couldn't be verified. The scripted, reviewed versions of the same work are the Non-Person Identity kit's; this guide points to them rather than repeating them.
:::

::: {.callout-tip}
## Watch, present or train
**Narrated deck (about 27 minutes, captions)**: the problem, the kinds compared, the decision path, the managed service account standard, the three migrations, what can't move, the requirements and the dangers, as a Why / What / Who / How deck, on the [Presentations](../../presentations/index.md#guide-service-account-migration) page, or [▶ watch it in the browser](../../presentations/watch.html?v=Guide_Service_Account_Migration_Narrated). **Training:** [Module 12: Migrate a service account](../../training/non-person-identity/12-service-account-migration.md) of the Non-Person Identity learning path teaches this guide with a lab on the kit's fixtures and a knowledge check. [Module 15: Your first gMSA](../../training/non-person-identity/15-your-first-gmsa.md) teaches the standard's one-time setup and a new gMSA for a new workload. **Background video:** [Windows 2012 Active Directory Domain Services Videos (2)](https://learn.microsoft.com/en-us/archive/blogs/nepapfe/windows-2012-active-directory-domain-services-videos-2), Part 3 of a Microsoft premier field engineer's video series on Active Directory in Windows Server 2012, covers group managed service accounts. It's an archived 2014 post on Microsoft Learn, recorded on Windows Server 2012, so its screens and versions are older than the program's Windows Server 2019 minimum; where it differs from this guide, the guide's current Learn pages win.
:::

## How to read this guide

**Where this guide sits.** The [Non-Person Identity implementation guide](non-person-identity-implementation.md) runs the whole track as gates, and its developer workbook does the work as reviewed code: [Chapter 03](../../project-plans/developer-workbooks/non-person-identity/03-the-migration-path-matrix-as-code.md) records each account's disposition, [Chapter 05](../../project-plans/developer-workbooks/non-person-identity/05-workload-identity-federation-and-managed-identities.md) moves workloads to managed identities and federated credentials, and [Chapter 06](../../project-plans/developer-workbooks/non-person-identity/06-gmsa-dmsa-and-the-kerberos-island.md) moves Kerberos accounts to gMSAs and dMSAs. [Book 02, Chapter 08](../b02-identity/08-assessing-the-forest.md#service-accounts) inventories the forest's service accounts and [Chapter 09](../b02-identity/09-building-the-entra-target.md#the-migration-path-matrix) gives the migration path matrix. This guide is the one page that compares the kinds side by side and walks one account through each migration by hand, with Learn's commands, so an engineer can see what the code does before running it. Where the kit does a step, the step says so and links to it.

**Where the facts come from.** Every fact and command was read on Microsoft Learn on November 9, 2026, through the Microsoft Learn documentation service and, for the Windows Server pages, from their source in MicrosoftDocs/windowsserverdocs at commit `2205ce8` (October 30, 2026). The pages and their dates are in the [verification log](https://github.com/WhalerMike/modernization-workbook/blob/main/docs/books/guides/_verification/service-account-migration.md). Facts the books already verified are cited by link to the chapter that holds them. Where Learn's pages differ from each other, the guide says so and follows the stricter reading. Rules that are the program's, not Microsoft's, are marked *(design guidance)*.

**The program's assumptions.** The workbook plans on Windows Server 2016 being gone from production by its January 12, 2027 end of support, with Windows Server 2019 as the minimum; a 2016 server that remains is an exception ([Book 00, Chapter 01](../b00-orientation/01-why-modernize-now.md#the-workbooks-server-standard)). That is the program's assumption, not a fact about any estate: check it against the inventory before relying on it. A dMSA needs Windows Server 2025 on every host that uses it and on at least one domain controller, so the dMSA path is available only where that holds.

**The placeholders.** The commands are exact; replace these values once, everywhere:

| Placeholder | What it is |
|---|---|
| `<DOMAIN>`, `<domain-fqdn>` | The domain's NetBIOS name and DNS name |
| `<old-account>`, `<old-account-dn>` | The user account used as a service: its `sAMAccountName` and its distinguished name |
| `<gmsa-name>` | The new gMSA's name, without the trailing `$`; unique in the forest |
| `<hosts-group>` | The domain local security group whose members may retrieve the gMSA's password; by the standard, `DL-gMSA-<app>-Hosts` |
| `<app>` | The system's short name, used in the standard's account and group names |
| `<service-account-ou>`, `<holding-ou>`, `<groups-ou>`, `<retriever-group-ou>`, `<tier0-service-account-ou>` | The distinguished names of the OU for managed service accounts, the OU disabled service accounts are moved to, the OU for the standard's other groups, the OU that holds only the applications' `DL-gMSA-<app>-Hosts` retriever groups ([WD-185](../../about/decision-register.md#wd-185)), and the Tier 0 OU that holds the pipeline's, the assessment account's and the help desk request pipeline's own gMSAs and groups ([WD-187](../../about/decision-register.md#wd-187), [WD-188](../../about/decision-register.md#wd-188)) |
| `<host>` | A host's computer name, without the trailing `$` |
| `<delegated-spn>` | One SPN in the old account's `msDS-AllowedToDelegateTo` list, if it has one |
| `<resource-computer>`, `<gmsa-dn>` | A back-end computer whose resource-based delegation trusts the old account, and the gMSA's distinguished name |
| `<service>` | The Windows service's name, as `sc.exe` knows it |
| `<task-path>`, `<task-name>` | The scheduled task's folder and name |
| `<app-pool>` | The IIS application pool's name |
| `<spn>` | One service principal name the old account holds, such as `HTTP/app01.contoso.example` |
| `<dmsa-name>` | The new dMSA's name, without the trailing `$` |
| `<tenant-id>`, `<subscription-id>`, `<resource-group>`, `<location>` | The Entra tenant, Azure subscription, resource group and region |
| `<identity-name>`, `<principal-id>` | A user-assigned managed identity's name, and the object ID of a managed identity's service principal |
| `<role>`, `<scope>` | An Azure built-in role and the narrowest resource ID that serves the workload |
| `<graph-permission>` | One Microsoft Graph application permission, such as `User.Read.All` |
| `<arc-server>` | The Azure Arc-enabled server's resource name (its managed identity has the same name) |
| `<app-name>`, `<app-id>`, `<cert-file>` | An app registration's display name, its application (client) ID, and the public certificate file (`.pem`, `.cer` or `.crt`) |
| `<sp-object-id>`, `<thumbprint>` | The object ID of the app's service principal (Enterprise applications, not App registrations), and the thumbprint of its certificate in the host's store |
| `<shared-mailbox>`, `<other-mailbox>` | The shared mailbox the workload sends as, and any mailbox it must not send as (for the negative test) |
| `<connector-name>`, `<exchange-server-ip>`, `<host-ips>` | A dedicated Exchange Server receive connector's name, the Exchange server address it binds to, and the IP addresses of the workload's hosts |
| `<scope-group>`, `<scope-group-dn>`, `<scope-name>` | The mail-enabled security group that holds only `<shared-mailbox>`, its distinguished name from `Get-Group`, and the Exchange Online management scope's name |
| `<subject>`, `<body>`, `<recipient>` | A test message's subject, text and recipient address |

: Placeholders used in this guide {.striped .hover}

![From a user account used as a service, through the decision path, to a gMSA, a dMSA or a Microsoft Entra workload identity.](../../images/diagrams/guides/svg/service-account-journey.svg){#fig-sam-journey fig-alt="Left to right. A red start card, a user account used as a service, whose password is set and rotated by hand and whose SPNs carry high Kerberoasting exposure, leads to a violet card for steps A1 and S2, inventory and then the decision path: questions 1 to 8 in order, the first yes is the target, a hybrid workload at question 4 takes Entra and Kerberos as two dispositions, two owners and a sponsor, and the disposition recorded in Chapter 03. From it, five lanes in question order. Question 1, slate: retire, for an account disabled, unused or with no owner, through the decommission process. Questions 2 to 4, blue, Replatform through Migration C to a Microsoft Entra workload identity: C1 a user-assigned managed identity on Azure, C2 an Arc-enabled server's own identity, C3 an app registration with a certificate where there's no Arc agent, C4 federation for CI/CD and other clouds, C5 retire the on-premises account; never a client secret, and a hybrid workload also goes on to questions 5 to 8 for Kerberos. Questions 5 and 6, amber, the time-limited exception: question 5, already a gMSA or dMSA, Keep; question 6, no managed account possible or unconstrained delegation, KeepKerberos with the authorizing official's acceptance; an SPN owner and an end date recorded by D08 and never after G5 or the island's end of life. Question 7, green, Replatform through Migration B to a dMSA on Windows Server 2025: a 2025 domain controller and every host on 2025; B0 the old account has AES keys, B1 create the dMSA, B2 start the migration, B3 wait 30 days (Learn: at least 14, 28 recommended), then complete; the original account stays disabled and is never deleted. Question 8, green, Replatform through Migration A to a gMSA: A1 inventory the account, SPNs and hosts, A2 a KDS root key at least 10 hours old, A3 create the gMSA, A4 install and test on each host, A5 switch the workload and move the SPNs, A6 verify with a 30-day parallel run, A7 disable and delete after 90 days; an sMSA is replaced by a gMSA the same way. The Migration C lane leads to a blue end-state card, a Microsoft Entra workload identity using OAuth to Entra-protected resources. The exception, dMSA and gMSA lanes lead to a slate card for question 9, the Kerberos island: accounts stay in AD while Kerberos is needed, on a dated island list, until the resource is retired or replatformed. A dashed blue arrow from the island to the end state is labeled S11, Migration C: when the workload moves. Along the bottom, a violet band, the managed service account standard, machines run the steps and people decide, runs left to right: S1 request in the access management tool; S3 SailPoint approves and ServiceNow records the change, never approves; S4 the pipeline creates the gMSA, and people run the dMSA steps and deletes; S5 to S10 install, watch, attest and retire, with evidence kept."}

## The kinds of service identity compared {#comparison}

Learn's Entra architecture guidance names four kinds of on-premises service account: gMSAs, standalone managed service accounts (sMSAs), computer accounts and user accounts used as service accounts.[^sam-govern] Windows Server adds the dMSA and the virtual account.[^sam-understand] Microsoft Entra ID adds the workload identities: applications, service principals and managed identities,[^sam-mi-overview] with federated credentials as one way to sign them in, and agent identities for AI agents.[^sam-agent]

| Kind | Where it lives | Who manages the credential | Where it can run | What it authenticates to | Rotation | Kerberoasting exposure | License | Gov Clouds | Learn source |
|---|---|---|---|---|---|---|---|---|---|
| User account used as a service | AD user object | An administrator sets and rotates the password by hand, under the domain's password policy | Any domain-joined server | Kerberos and NTLM | Manual; none unless someone does it | High when it holds an SPN ([Book 02, Chapter 08](../b02-identity/08-assessing-the-forest.md#service-accounts)); Learn's dMSA overview names Kerberoasting as the common issue with traditional service accounts | None beyond Windows Server | n/a (AD) | [^sam-understand] [^sam-user] |
| Standalone MSA (sMSA) | AD `msDS-ManagedServiceAccount` | Windows; 240-byte random password | One server; can't be shared or used across domains | Kerberos and NTLM | Every 30 days by default (machine account password policy) | Lower: Learn says the 240-byte random password minimizes brute-force and dictionary attacks | None | n/a (AD) | [^sam-smsa] [^sam-understand] |
| Group MSA (gMSA) | AD `msDS-GroupManagedServiceAccount` | The domain controllers compute it from the KDS root key; authorized hosts retrieve it | Any domain-joined Windows Server host allowed to retrieve it; services, IIS application pools, scheduled tasks; not failover clusters themselves | Kerberos and NTLM | Every 30 days by default; the interval is set only at creation | Lower: the same 240-byte random password; but Learn notes the password isn't bound to a machine and can be stolen | None | n/a (AD) | [^sam-gmsa-manage] [^sam-entra-gmsa] [^sam-dmsa-overview] |
| Delegated MSA (dMSA) | AD, Windows Server 2025 | Windows; a randomized secret derived from the machine account and held only by the domain controller | Only the machines mapped to it; Windows Server 2025 | Kerberos | Periodically, like a gMSA | Designed against it: Learn says a dMSA helps prevent credential harvesting (Kerberoasting) | None | n/a (AD) | [^sam-dmsa-overview] [^sam-understand] |
| Virtual account (`NT SERVICE\<name>`) | Local to one machine | Windows | One server; on the network it acts as the computer account | As the computer account | No password to manage | n/a: no password of its own | None | n/a | [^sam-understand] |
| Computer account (LocalSystem, NetworkService) | AD computer object | Windows | The one computer | Kerberos and NTLM, as `<DOMAIN>\<computer>$` | Windows rotates the machine password | n/a; but you can't tell which service on the computer used it, so you can't audit it | None | n/a | [^sam-onprem] |
| App registration and service principal, certificate credential | Microsoft Entra ID | You: a certificate from a trusted CA, kept in a vault such as Azure Key Vault and renewed | Anywhere that can reach Entra ID | OAuth 2.0 and OpenID Connect to Entra-protected APIs; not Kerberos | At the certificate's renewal; Learn says don't use client secrets | None: no Kerberos | Free; Workload ID Premium for Conditional Access and ID Protection on it | [Book 04, Chapter 05](../b04-access/05-applications-and-workload-identities.md#credentials) | [^sam-app-cred] |
| System-assigned managed identity | Entra ID, tied to one Azure resource | Azure; credentials aren't accessible to you | That one Azure resource; deleted with it | OAuth to any resource that supports Entra authentication | Automatic | None | No extra cost | [Book 04, Chapter 05](../b04-access/05-applications-and-workload-identities.md#managed-identities) | [^sam-mi-overview] |
| User-assigned managed identity | Entra ID, a standalone Azure resource | Azure | Any Azure resource it's assigned to; outlives them and must be deleted explicitly | OAuth to Entra-protected resources | Automatic | None | No extra cost | Same | [^sam-mi-overview] |
| Arc-enabled server's system-assigned managed identity | Entra ID, tied to the Arc server resource | The Connected Machine agent; a 90-day certificate it renews at 45 days | The on-premises or other-cloud server; apps in the local *Hybrid agent extension applications* group can request tokens | OAuth to Azure and to Graph | Automatic while the agent stays connected | None | No extra cost for the identity | [Arc track guide](arc-track-implementation.md) | [^sam-arc-identity] |
| App registration or user-assigned managed identity with a federated credential | Entra ID | The external issuer (GitHub Actions, Kubernetes, another cloud) signs a token Entra ID trusts | Wherever that issuer runs | OAuth through token exchange | No secret to rotate | None | Free | [Chapter 05](../../project-plans/developer-workbooks/non-person-identity/05-workload-identity-federation-and-managed-identities.md#verified-facts)) | [^sam-wif] |
| Agent identity (Microsoft Entra Agent ID) | Entra ID, a special service principal created from an agent identity blueprint | The blueprint holds the credentials; the agent identity has none of its own | Where the agent runs | OAuth | The blueprint's credential | None | See [Book 17, Chapter 04](../b17-ai-identity/04-kinds-of-ai-identity.md#release-stage-licensing-and-government-clouds) | Same | [^sam-agent] |

: Every kind of service identity, compared {.striped .hover}

Three things the table makes plain:

- **Nothing in Entra ID speaks Kerberos for a service.** A workload that must authenticate with Kerberos or NTLM to an on-premises resource keeps an AD identity until that resource changes. That is why Chapter 06 ends in a dated island list, not in "converted".
- **A gMSA is a better password, not a different protocol.** Its password is long, random and rotated, but it still exists, any host allowed to retrieve it holds it, and it works only while AD does.[^sam-dmsa-overview] A dMSA binds the secret to the machine.
- **Managed identities are the end state only for workloads on Azure or on an Arc-enabled server.** A managed identity can be assigned only to an Azure resource, or used through an Arc-enabled server's agent ([Book 02, Chapter 08](../b02-identity/08-assessing-the-forest.md#service-accounts)).

## SPNs and service accounts {#spns}

A service principal name (SPN) is how Kerberos finds the account behind a service. Most of this guide's steps touch one, so this section explains what it is, what goes wrong, and who answers for it.

**What it is.** Learn defines an SPN as "a unique identifier of a service instance", which Kerberos uses to associate the service with the account it signs in as.[^sam-spn] Its form is `<service class>/<host>:<port>/<service name>`; the service class and host are required, the port and service name optional.[^sam-spn-compose] `MSSQLSvc/sql01.contoso.example:1433` and `HTTP/app01.contoso.example` are typical. An SPN is a name written on an account object in Active Directory. It isn't a password or a certificate ([Passwords, certificates or neither](#credentials)).

**How a client uses it.** The client composes the SPN from what it knows, such as the server's name and port,[^sam-spn-compose] and asks the domain for a service ticket for that service.[^sam-kerberos-overview] The domain issues the ticket for whichever account holds the SPN. The client never needs to know that account's name.[^sam-spn]

**One SPN, one account.** "A given SPN can be registered on only one account", and it has to be the account the service runs as.[^sam-spn] For SQL Server, Learn's table gives the two failures: an SPN on the wrong account makes authentication fail, and an SPN that isn't found sends connections to NTLM, silently.[^sam-sql-spn-register] That's why A5 moves each SPN from the old account to the gMSA in the same change window as the switch, and why `setspn -S`, which "verifies that there are no duplicate SPNs" before adding one, and `setspn -X`, which searches for duplicates, are the checks to run.[^sam-setspn]

**Why an SPN makes a user account a target.** Defender for Identity's alert for Kerberoasting describes the attack: attackers "enumerate service accounts and their respective SPNs", request service tickets, extract their hashes and keep them "for later use in an offline brute force attack".[^sam-mdi-spn] A password a person chose years ago is what that attack is after. Defender for Identity's advice is long and complex passwords for accounts with SPNs,[^sam-mdi-spn] and a gMSA's or dMSA's password is long, generated and rotated by Active Directory; Learn's dMSA overview names Kerberoasting as "a common issue with traditional service accounts" that a dMSA helps prevent.[^sam-dmsa-overview] This is why Book 02 ranks a user account with SPNs as the highest priority to replace ([Book 02, Chapter 08](../b02-identity/08-assessing-the-forest.md#service-accounts)).

**No SPN, no inbound Kerberos.** An account with no SPN can't be the target of a service ticket, so nothing authenticates to it; it only signs in outward. The standard creates such a gMSA outbound-only ([The standard's settings](#msa-standard-settings); [WD-154](../../about/decision-register.md#wd-154)).

**Who registers it.** The account the SQL Server service runs as can register its own SPN at startup if it has the right to, which Learn's steps grant as "Validated write to service principal name"; otherwise a domain administrator registers it by hand.[^sam-sql-spn-register] This guide's steps move SPNs explicitly instead (A5), so the change is in the reviewed plan.

**Two meanings of "owner".** The account an SPN is written on *holds* it, and only one account may. The program's **SPN owner** is a person: a named, enabled member who answers for an account's SPNs. Chapter 03 requires one for every account kept on Kerberos and every kept account with an SPN (NPI-MAT-06), and Chapter 06 checks it (NPI-KRB-05). The SPN owner confirms which services and clients use each SPN, approves moving it, is the person called when Kerberos to that service breaks, and makes sure it's removed when the account retires. The island list carries each kept account's SPNs and SPN owner to the program's SPN retirement (P4.6), which removes the SPNs that still depend on AD before AD is retired (design guidance for the duties; the requirement is Chapter 03's).

**Common service classes, and where each matters here.**

| Service class | What uses it | Which account holds it | Where it matters in this guide |
|---|---|---|---|
| `MSSQLSvc` | SQL Server's Database Engine, `MSSQLSvc/<host>:<port>` | The account the engine runs as: a gMSA after A5 | A5 moves it; a wrong mapping fails, a missing one falls back to NTLM[^sam-sql-spn-register] |
| `HTTP` | IIS sites and other web services | The application pool's account when the pool runs as a domain account or gMSA; otherwise the computer | A5's IIS step. IIS does Windows authentication in kernel mode by default, and Learn says not to turn that off when a custom pool identity uses Kerberos.[^sam-iis-winauth] Which account decrypts the ticket, and the `useAppPoolCredentials` setting, are in Microsoft's archived IIS guidance only ([what couldn't be verified](#what-couldnt-be-verified)) |
| `HOST`, and the classes mapped to it | The computer's own services | The computer account. A service running as LocalSystem or NetworkService "acts as the computer on the network",[^sam-localsystem] so it needs no SPN of its own; Active Directory can map other classes, such as `ldap`, to `host`[^sam-spnmappings] | Not moved: the computer keeps them. Don't copy a `HOST` SPN to a gMSA |
| `ldap` | Directory services; on a domain controller, LDAP itself | The domain controller's computer account | LDAP-bind applications are an A7 and P4.6 dependency, not an SPN to move |
| A custom class | An application that composes its own SPN | The account its installer or administrator registered it on[^sam-spn] | A1 finds it with `setspn -L`; A5 moves it like any other |

: Common SPN service classes (design guidance for the last column) {.striped .hover}

**Delegation names SPNs too.** Constrained delegation lists, on the account that delegates, the SPNs it may get tickets to: the `msDS-AllowedToDelegateTo` attribute "contains a list of Service Principal Names".[^sam-a2d2] Resource-based constrained delegation is set the other way round, on the back-end resource's account, naming the front-end accounts allowed to delegate to it (`PrincipalsAllowedToDelegateToAccount`).[^sam-kcd-overview] So a move can break delegation in two ways: the old account delegated to something and the gMSA doesn't, or a back-end resource trusted the old account and doesn't trust the gMSA. A5's delegation check carries both across. An account with unconstrained delegation isn't moved this way at all: it's `KeepKerberos` (question 6).

**The commands.** `setspn -L <account>` lists an account's SPNs; `setspn -Q <spn>` finds the account that holds one; `setspn -X` searches for duplicates.[^sam-setspn] The PowerShell equivalents for a move are A5's `Set-ADUser` and `Set-ADServiceAccount` with `-ServicePrincipalNames`.

## The decision path {#decision-path}

Answer questions 1 to 8 in order; the first "yes" is the target, with one exception: a workload that calls Microsoft Graph or Azure APIs and also needs Kerberos (question 4) takes both. Then answer question 9 for every target that keeps an AD account. Each target lines up with a disposition in [Chapter 03](../../project-plans/developer-workbooks/non-person-identity/03-the-migration-path-matrix-as-code.md), the D-NP3 decision the application owner records, and with a row of [Book 02's matrix](../b02-identity/09-building-the-entra-target.md#the-migration-path-matrix).

| # | Question | Target | Chapter 03 disposition |
|---|---|---|---|
| 1 | Is the account disabled, unused, or without an owner after inventory? | Retire it through the decommission process | `Retire` |
| 2 | Does the workload run on an Azure resource, or is it moving to one? | A managed identity, user-assigned preferred | `Replatform` (target managed identity; moved in Chapter 05) |
| 3 | Does it run in CI/CD or on a platform with its own OIDC issuer (GitHub Actions, Kubernetes, another cloud)? | An app registration, or a user-assigned managed identity, with a federated credential | `Replatform` (federated credential; Chapter 05) |
| 4 | Does it stay on premises but call Microsoft Graph or Azure APIs? | The Arc-enabled server's system-assigned managed identity if the host is Arc-enabled; otherwise an app registration with a certificate. If it also needs Kerberos to an on-premises resource, it takes the Entra identity for the cloud calls and keeps going at question 5 for the Kerberos part: two dispositions, one for each | `Replatform` (managed identity or app registration; Chapter 05), and a second disposition from questions 5 to 8 when it also needs Kerberos |
| 5 | Is it already a gMSA or dMSA and staying on premises? | Keep it, with an SPN owner where it has SPNs and an end date no later than program G5 | `Keep` |
| 6 | Must it stay a traditional account (the service supports no managed account, or it relies on unconstrained delegation)? | Keep it on Kerberos with the authorizing official's acceptance, an SPN owner and an end date by [the standard's end-date rule](#msa-standard-settings) | `KeepKerberos` |
| 7 | Is it a traditional account that stays on premises and needs Kerberos, on a domain with a Windows Server 2025 domain controller, with every host that uses the account on Windows Server 2025? | A dMSA, migrated from the old account (Migration B) | `Replatform` (dMSA; Chapter 06) |
| 8 | Does it stay on premises and need Kerberos, in any case not above, including an sMSA? | A gMSA (Migration A); an sMSA is replaced by a gMSA, because an MSA or gMSA can't be migrated to a dMSA | `Replatform` (gMSA; Chapter 06) |
| 9 | For any target from questions 5 to 8: does it need Kerberos to a resource with no Entra equivalent? | It also goes on the Kerberos island list, with its end date, until that resource is retired or replatformed | The same `Keep`, `KeepKerberos` or `Replatform` disposition, on the island list |

: Which target for which workload {.striped .hover}

Where the program's matrix and Learn's guidance line up: Learn says to use gMSAs for on-premises services unless a service, such as failover clustering, doesn't support them, then an sMSA, then a user account,[^sam-entra-gmsa] and to consider moving services to Azure and their accounts to Entra ID.[^sam-user] A hybrid workload, one that calls Graph or Azure and also needs Kerberos, is question 4's exception: it keeps (or gets) a gMSA or dMSA for Kerberos and gets a cloud identity for the cloud calls, recorded as two dispositions; on an Arc-enabled host the gMSA can request the Arc identity's tokens (step C2). The unconstrained-delegation case comes before the dMSA and gMSA questions because unconstrained delegation stops working once a dMSA migration completes[^sam-dmsa-overview] and the program allows only constrained delegation on a gMSA ([special cases](#special-cases)). An sMSA has no row of its own in the matrix: Learn says a gMSA can be used on one server too,[^sam-onprem] and an MSA can't be migrated to a dMSA,[^sam-dmsa-overview] so the program replaces sMSAs with gMSAs (question 8, and [the sMSA step in Migration A](#sam-smsa)) *(design guidance, from Book 02's matrix)*.

## The program's rules for every migration {#rules}

These are the track's rules, the workbook's recommendations, set by the [implementation guide](non-person-identity-implementation.md)'s steps and carried here, one line each, so a hand migration follows them too:

- **Two named owners and a sponsor.** Every identity has two named technical owners and a sponsor who is a federal employee mastered in HR; a contractor can build or run a workload but can't be its only sponsor ([Non-Person Identity guide, Step 1f](non-person-identity-implementation.md#step-1-inventory-every-non-person-identity)).
- **A reviewed disposition first.** No account moves without its Chapter 03 disposition.
- **A 30-day parallel run, then disable; never delete during the migration.** The old account is disabled no sooner than 30 days after the switch ([Non-Person Identity guide, Step 5](non-person-identity-implementation.md#step-5-convert-with-a-parallel-run)). An account replaced by a gMSA is deleted only later, 90 days after the disable with no sign-in seen, through the decommission process ([Step 6](non-person-identity-implementation.md#step-6-run-the-lifecycle), [WD-167](../../about/decision-register.md#wd-167)). An account superseded by a dMSA is never deleted: it stays disabled for as long as its dMSA exists. Learn's Entra page ends its move to a gMSA by deleting the old account,[^sam-entra-gmsa] and its dMSA page says never to delete the original;[^sam-dmsa-setup] the program never deletes during the migration, deletes later only an account a gMSA replaced, and keeps the dMSA page's rule for the account a dMSA superseded.
- **No NTLM after April 1, 2027.** The program's NTLM backstop ([WD-027](../../about/decision-register.md#wd-027)) applies to service accounts: after that date an account kept in AD authenticates with Kerberos only, and its end date still follows [the standard's end-date rule](#msa-standard-settings). A missing or misplaced SPN is how a service drifts to NTLM ([SPNs and service accounts](#spns)); [Zero Trust, SASE and other clouds](non-person-identity-zero-trust-sase.md#ntlm) says why it matters.
- **No client secrets.** A cloud identity is a managed identity, a federated credential or a certificate, in that order ([Book 04, Chapter 05](../b04-access/05-applications-and-workload-identities.md#credentials)); Learn says don't use password credentials.[^sam-app-cred]
- **No privileged groups.** Learn says service accounts shouldn't be members of privileged groups, and each service should have its own account.[^sam-onprem] A gMSA in a privileged group is a finding (Chapter 06's NPI-KRB-08).
- **Changes are reviewed.** In production, the AD writes go through Chapter 06's write path and the Entra and Azure writes through Chapter 05's, each a plan approved by its SHA-256. The commands below are what those plans send; run them by hand only in a test domain, or in production for a request SailPoint approved, under its ServiceNow change record. SailPoint approves; ServiceNow records the change and never approves it ([the standard](#msa-standard-roles)).

## Passwords, certificates or neither {#credentials}

Each identity in this guide authenticates with a password, a certificate, or nothing a person or a vault can hold. The table sorts them, because it decides what CyberArk, the certificate platform and Key Vault each have to do.

| Thing | Password | Certificate | Who manages it |
|---|---|---|---|
| A user account used as a service | Yes, set by a person | No | A person, or CyberArk's vault ([below](#cyberark)) |
| An sMSA, a gMSA or a dMSA | Yes, but Active Directory generates and rotates it and no person knows it | No | Active Directory |
| An SPN on any of those accounts | No: an SPN is a name, not a credential | No | The account's owner registers it on the one account the service runs as |
| A SQL Server's or IIS site's TLS certificate | No | Yes, a server certificate for the host's names | CyberArk Certificate Manager installs and renews it; the service account, a gMSA included, gets read access to its private key ([Book 06, Chapter 22](../b06-data-platform/22-where-sql-server-touches-adcs.md#certificates-and-the-clm-platform)) |
| A managed identity (C1, C2) | No | None the program holds | Azure, or the Arc agent |
| A federated credential (C4) | No | No | Entra ID trusts the other platform's token |
| An app registration (C3) | No | Yes, at most 180 days | Its owner, or Key Vault's renewal; the private key on the host or in Key Vault ([Book 13, Chapter 14](../b13-governance/14-application-secret-and-configuration-governance.md#secrets-governance)) |
| An app registration with an excepted client secret | Yes, a secret | No | Key Vault, under Book 13's exception criteria and rotation windows |
| A SQL Server 2022 instance's Entra identity | No | Yes, an app-registration certificate in Key Vault | Key Vault and the Arc extension, when service-managed; SQL Server 2025 uses the Arc managed identity instead, with no certificate ([Certificates, Tokens and Keys Across the Hybrid Estate](../explainers/hybrid-credentials.md)) |
| An AWS IAM role (instance profile, ECS task role, Lambda execution role, EKS Pod Identity or IRSA) | No | None the program holds | AWS issues temporary credentials ([implementation guide, 1g](non-person-identity-implementation.md#step-1g-aws)) |
| AWS IAM Roles Anywhere | No | Yes, an X.509 certificate from the program's PKI | The certificate platform, like any server certificate; GovCloud needs CRLs imported |
| An AWS IAM user's access key | Yes, a secret access key that doesn't expire | No | An exception under Book 13, Chapter 14, in Key Vault ([below](#cyberark)) |
| An OCI instance principal, resource principal or OKE workload identity | No | None the program holds; OCI rotates the instance's certificates | OCI ([implementation guide, 1h](non-person-identity-implementation.md#step-1h-oci)) |
| An OCI user's API signing key | No, but a long-lived private key | Yes, a key pair | An exception, rotated every 90 days or less (Oracle) |
| An OCI auth token or customer secret key | Yes, and it never expires | No | An exception under Book 13, Chapter 14, with a replacement date |

: Passwords, certificates or neither, for each identity in this guide; the AWS GovCloud (US) and OCI rows follow [WD-171](../../about/decision-register.md#wd-171) {.striped .hover}

**An SPN needs no certificate.** Learn defines an SPN as "a unique identifier of a service instance", which Kerberos uses to associate the service with the account it signs in as; it can be registered on only one account.[^sam-spn] A SQL Server that runs as a gMSA and uses Kerberos needs its SPNs on the gMSA (A5's `setspn -L`), and nothing else for Kerberos. When an SPN maps to the wrong account, authentication fails; when it isn't found, connections fall back to NTLM.[^sam-sql-spn-register] The TLS certificate is a separate thing: it encrypts the connection and proves the server's name, it belongs to the host rather than the account, and the gMSA needs only read access to its key. Once a server takes Entra logins, that certificate is required.

**None of these certificates is in CyberArk's vault.** The certificate platform installs a server certificate into the host's Windows certificate store, and its driver documents generating the key on the device or in an HSM ([Book 06, Chapter 22](../b06-data-platform/22-where-sql-server-touches-adcs.md#certificates-and-the-clm-platform)); an app registration's private key stays on the host or in Key Vault. The privileged access manager's vault holds passwords that a person could otherwise know.

## CyberArk across the migration {#cyberark}

The program vaults the standing accounts that just-in-time access can't remove, service accounts among them, in CyberArk's privileged access manager ([Privileged Access Management book](https://github.com/WhalerMike/modernization-workbook/blob/main/docs/compliance/Vol_III_Book_01_Privileged_Access_Management.md)). This migration changes what there is to vault. Every target it moves an account to takes the password away from people: Active Directory manages a gMSA's or dMSA's password, a managed identity and a federated credential have no secret at all, and a certificate is a key pair, not a password. So CyberArk's part shrinks with each wave, and it ends when the last account that still has a password a person could know is retired. The table gives its part for each kind of identity in this guide; the rows that go beyond CyberArk's documentation are design guidance.

| Identity | What it has | CyberArk's part | Until |
|---|---|---|---|
| A user account used as a service | A password someone set | Vaulted. The Central Policy Manager (CPM) changes the password and writes it into each service, task, IIS application pool, IIS anonymous access setting and COM+ application that uses it, and can restart a service[^sam-cyberark-winsvc][^sam-cyberark-lifecycle] | The account is deleted, 90 days after it's disabled ([WD-167](../../about/decision-register.md#wd-167)); each moved workload comes off its usages at the switch ([hand-offs](#msa-standard-cyberark)) |
| The same account, kept on Kerberos (`KeepKerberos`) | A password, until its end date | Vaulted and rotated | Its end date (WD-165), when it's retired |
| An sMSA or a gMSA | A password Active Directory generates and rotates; the hosts retrieve it | None: never onboarded | — |
| A dMSA (Migration B) | A machine-bound password Active Directory manages; the account it superseded is disabled and never deleted (Learn[^sam-dmsa-setup]) | None for the dMSA. The superseded account's vault entry stays as a record, with no password changes, because the account is disabled for good | — |
| A managed identity (C1, C2) | No credential anyone holds; Azure issues its tokens | None | — |
| A federated credential (C4) | No secret; the other platform's token is trusted | None | — |
| An app registration with a certificate (C3) | A key pair; the private key on the host or in Azure Key Vault | Not the privileged access manager. CyberArk Certificate Manager can place the certificate in Key Vault, and documents no driver that uploads it to the app registration ([Book 04, Chapter 05](../b04-access/05-applications-and-workload-identities.md#certificates-and-the-clm-platform)) | The certificate's renewal, 30 days before expiry ([Book 13, Chapter 14](../b13-governance/14-application-secret-and-configuration-governance.md#secrets-governance)) |
| An app registration with an excepted client secret | A secret, only under Book 13's four exception criteria | None for now: the secret lives in Azure Key Vault ([Book 13, Chapter 14](../b13-governance/14-application-secret-and-configuration-governance.md#secrets-governance)). CyberArk's Microsoft Azure Application Keys plugin can rotate an Entra client secret through Microsoft Graph,[^sam-cyberark-appkeys] but it doesn't fit the program's rules as they stand ([below](#cyberark-client-secrets)) | The secret's replacement date, at most a year out |
| CyberArk's own servers | Their service and database accounts | The certificate platform can connect to its database as a gMSA ([below](#cyberark-own-servers)) | — |
| An AWS IAM role, or an OCI instance, resource or workload principal | Temporary credentials the platform issues | None | — |
| An AWS IAM user's access key | A secret access key, only by exception | None for now: CyberArk's AWS access keys plugin can verify and change a key and works with government cloud environments, its Region list naming `us-gov-west-1`,[^sam-cyberark-awskeys] but an excepted key follows the same rules as an excepted client secret: in Key Vault, renewed only with its owner's approval ([below](#cyberark-client-secrets)) | The key's replacement date |
| An OCI API signing key, auth token or customer secret key | A key or secret, only by exception | None: no CyberArk plugin for OCI keys was found in the plugin index read for this guide | The exception's replacement date |

: CyberArk's part for each kind of service identity (design guidance where CyberArk's documentation is silent) {.striped .hover}

**Discovery.** The CPM's service account scan looks for the accounts that services, tasks and application pools run as,[^sam-cyberark-lifecycle] so it may list a gMSA or dMSA a workload now runs as. Don't onboard one: there's no password to manage. SailPoint, not CyberArk, is the inventory of managed service accounts ([Who does what](#msa-standard-roles)), and of the service principals in Entra ID.

[**Client secrets and the Azure Application Keys plugin.**]{#cyberark-client-secrets} The plugin creates a new client secret on the target app registration with Graph's `addPassword`, removes the old one with `removePassword`, and stores the new value in the vault. It signs in as an app registration of its own, with that app's client secret, and needs the Graph application permission `Application.ReadWrite.OwnedBy` and ownership of every target, or `Application.ReadWrite.All`. CyberArk's page warns that an application that owns a privileged application can add credentials to it and sign in as it.[^sam-cyberark-appkeys] Three of the program's rules stand against it. Its own logon app would hold a new client secret, which the default prohibition forbids. It would own the apps it rotates, and an owner can act as the app ([Book 04, Chapter 05](../b04-access/05-applications-and-workload-identities.md#ownership)). And it renews the secret on its own schedule, where Book 13 says an excepted secret is never renewed on the app registration without its owner's approval. So the program keeps excepted secrets in Key Vault under Book 13's rotation windows, and doesn't use the plugin unless it changes those rules ([questions](#questions)).

[**CyberArk's own servers.**]{#cyberark-own-servers} The program's certificate lifecycle platform ([Certificate Lifecycle on CyberArk Certificate Manager](cyberark-certificate-lifecycle.md)) can connect to its SQL Server database as a gMSA, for both the database owner account and the operational database account. CyberArk's page calls the product Trust Protection Foundation - Self-Hosted. Enter the account as `<domain>\<account>$`, and the password field is disabled. The gMSA must exist and have replicated first; CyberArk allows a full business day for that.[^sam-cyberark-gmsa] Under the [managed service account standard](#msa-standard) that account is requested and approved like any other: `gmsa-<app>`, with the platform's servers as its retriever group. CyberArk's privileged access manager pages read for this guide don't say whether its own components can run as gMSAs ([what couldn't be verified](#what-couldnt-be-verified)).

## The managed service account standard {#msa-standard}

The migrations below move one account. This section is the standard every managed service account follows from request to retirement, so that each one is asked for, approved, created, watched, attested and retired the same way, with the same evidence. It's the workbook's recommended standard *(design guidance)*, with the reasons and options for each rule in [WD-159 to WD-170](../../about/decision-register.md#wd-159). An agency adopts it, or changes it, as its own; the request pack's [decision papers](msa-request-pack.md#decision-paper) put its main settings to the agency's working group. The products' facts are footnoted. The scripted version is the Non-Person Identity developer workbook's [Chapter 12](../../project-plans/developer-workbooks/non-person-identity/12-the-managed-service-account-standard.md), with [Chapter 06](../../project-plans/developer-workbooks/non-person-identity/06-gmsa-dmsa-and-the-kerberos-island.md)'s write path. *Managed service account* here means a group managed service account (gMSA) or a Windows Server 2025 delegated managed service account (dMSA). Microsoft also writes "MSA" for the older standalone managed service account; this workbook calls that an *sMSA*, and the [decision path](#decision-path) replaces one with a gMSA.

::: {.callout-important}
## Machines run the steps; people decide
Every step a machine or a script can run, it runs: the request's checks, the plan, the Active Directory writes, the re-read that closes the ticket, the monitoring, the certification campaigns and the evidence. People decide, approve in SailPoint, accept risk, and run the few steps that need Domain Admins or that delete something ([WD-170](../../about/decision-register.md#wd-170)). This lines up with the federal requirements better than the same work done by hand in a console or portal:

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
| SailPoint | Approves every request, whatever its risk tier ([WD-162](../../about/decision-register.md#wd-162)); aggregates gMSAs from the Active Directory source and service principals from the Entra ID source; correlates each account to its owners; runs the certification campaigns | Writes a gMSA in Active Directory ([WD-163](../../about/decision-register.md#wd-163)) |
| ServiceNow | Holds the change record for each write, the typed findings (drift, a revoke, an orphan) and the decommission ticket; closes a task only on a re-read ([Ticket-to-Machine guide](ttm-servicenow-sailpoint.md)) | Approves the account |
| The pipeline, as `gmsa-msapipe` | Runs the approved Chapter 06 plan: creates the gMSA, sets its retriever group, and disables and moves a superseded account; for a gMSA's change request (S12), sets the hosts in its retriever group, its SPNs and its tags ([WD-185](../../about/decision-register.md#wd-185)) | Runs a dMSA step, including a dMSA's change, an uninstall or a delete; writes its own account, the assessment account or their groups ([WD-187](../../about/decision-register.md#wd-187)) |
| Active Directory PowerShell, Group Policy, Defender for Identity, Microsoft Entra | The Microsoft tools that create, restrict, watch and, for a workload that moves, replace the account | — |
| CyberArk Privileged Access Manager | Vaults and rotates the traditional account until it is deleted, and any account kept on Kerberos until its end date ([CyberArk across the migration](#cyberark); design guidance) | Vaults, rotates or onboards a gMSA or dMSA |
| A person | Approves in SailPoint; runs the dMSA steps (Domain Admins), `Uninstall-ADServiceAccount` on the hosts, and every delete; sends a dMSA's change request writes from its approved plan; accepts risk | Clicks through a portal to do what the pipeline does |

: Who does what in the standard (design guidance) {.striped .hover}

The pipeline's identity, `gmsa-msapipe`, is itself a gMSA, but it doesn't live in the service-account OU. It and its `DL-gMSA-msapipe-Hosts` group sit in `<tier0-service-account-ou>`, with the assessment gMSA `gmsa-fmpassess` and its `DL-gMSA-fmpassess-Hosts` group and the help desk request pipeline's gMSA `gmsa-fmphelpdsk` and its `DL-gMSA-fmphelpdsk-Hosts` group, and the pipeline has no permission entry there ([WD-187](../../about/decision-register.md#wd-187), [WD-188](../../about/decision-register.md#wd-188)). The help desk gMSA is there because it signs in as an app that can reset passwords; if the pipeline could add a computer to its group, a stolen pipeline credential could reach an identity that changes users in Entra ID. If its host group sat in `<retriever-group-ou>`, its member right could add any computer to that group, and the computer could then retrieve the pipeline's own password; its SPN and description rights would reach its own account the same way. Microsoft's enterprise access model keeps a lower plane from controlling a higher one.[^sam-eam] A Tier 0 administrator changes these six objects by hand, and Chapter 06's plan refuses any write to them. It holds only the rights the plan's calls need: membership of `DL-gMSA-Creators`, write of `msDS-GroupMSAMembership` on the accounts it creates, the right to disable accounts and move them into the holding OU, and three change rights ([WD-185](../../about/decision-register.md#wd-185)): write of `member` on the groups in `<retriever-group-ou>`, and write of `servicePrincipalName` and of `description` on the gMSAs in `<service-account-ou>`. Each is scoped to objects that hold only application managed service accounts or their retriever groups. It has two named owners and a sponsor like every other non-person identity, and its own certification.

### CyberArk hand-offs {#msa-standard-cyberark}

A gMSA or dMSA is never onboarded in CyberArk; [CyberArk across the migration](#cyberark) gives the strategy for every kind of identity. Where the account being replaced is vaulted, the standard hands it off in three places (design guidance; CyberArk's pages don't mention managed accounts):

- **At the switch.** For a gMSA (A5), take each moved service, task or application pool off the vaulted account's usages in the same change, so the CPM doesn't try to write a password into a service that no longer has one.[^sam-cyberark-winsvc] Keep the account itself vaulted: A5's rollback uses its password from the vault. For a dMSA, stop the CPM's password changes on the original account once B3 completes the migration; until then, an undo puts the workload back on it.
- **At the delete (90 days after the disable).** The decommission ticket that deletes the account also deletes or archives its vault entry. An account a dMSA superseded is never deleted; its entry stays, with no password changes.
- **At a `KeepKerberos` end date.** The account stays vaulted and rotated until it's retired at its end date, and its entry goes with it.

### The standard's settings {#msa-standard-settings}

| Setting | The standard | Source |
|---|---|---|
| Name | `gmsa-<app>` or `dmsa-<app>`, with `-<role>` added only where one system needs more than one account. Lowercase letters, digits and hyphens only. `<app>` is the short name on the system's record, the same one the system uses in Entra and Azure ([names that line up with Entra](msa-request-pack.md#names)): it starts with a letter and has no hyphen. `<role>` comes from [the role list](#msa-standard-roles-list). 15 characters or fewer before the `$`, so `<app>` and `-<role>` share 10. Unique in the forest. The DNS host name is `<name>.<domain-fqdn>` | Forest-unique: Learn.[^sam-gmsa-manage] 15 characters: Learn's cmdlet reference recommends a `sAMAccountName` of 15 characters or less for older operating systems.[^sam-new-adsa] Letters, digits and hyphens: Learn's rule for DNS host names, which the name becomes part of.[^sam-naming] The rest: [WD-159](../../about/decision-register.md#wd-159), [WD-173](../../about/decision-register.md#wd-173) |
| Where it lives | `<service-account-ou>`, a dedicated OU, created with `New-ADServiceAccount -Path` | [WD-161](../../about/decision-register.md#wd-161). Learn's Entra page says gMSAs must be in the Managed Service Accounts container;[^sam-entra-gmsa] the cmdlet reference takes any OU in `-Path` and uses that container only as the default.[^sam-new-adsa] The workbook recommends the OU so that the create right, Group Policy and SailPoint's aggregation scope cover service accounts and nothing else |
| Who may create it | `DL-gMSA-Creators`, delegated the right to create `msDS-GroupManagedServiceAccount` objects on that OU; `gmsa-msapipe` is its only member | Learn names the right;[^sam-gmsa-manage] [WD-154](../../about/decision-register.md#wd-154), [WD-159](../../about/decision-register.md#wd-159) |
| Who may retrieve its password | Always one domain local group, `DL-gMSA-<app>-Hosts`, of the hosts that run the workload | Learn recommends a group of the hosts;[^sam-gmsa-manage] [WD-160](../../about/decision-register.md#wd-160) |
| Encryption | AES256 only | Learn: always configure AES[^sam-gmsa-overview] |
| Password interval | 30 days, stated at creation | Learn: default 30, set only at creation[^sam-gmsa-manage] |
| No SPN | Outbound-only (`-RestrictToOutboundAuthenticationOnly`) unless a recorded reason | [WD-154](../../about/decision-register.md#wd-154) |
| SPNs | Only the SPNs the workload needs, named on the request, in Learn's form `<service-class>/<host>` with `:<port>` where the service listens on one;[^sam-spn-compose] registered with `setspn -S`, which checks for a duplicate first, and only after approval ([SPNs](#spns)). An SPN added or removed later is a change request (S12): `setspn -S` or `setspn -D`[^sam-setspn] | [WD-173](../../about/decision-register.md#wd-173) |
| Tags | The seven tags every non-person identity carries, `SystemId`, `Owner1`, `Owner2`, `Sponsor`, `Environment`, `Tier` and `EntraTarget`, as `key=value` pairs in the description with the request and change numbers: `SystemId=<system-id>; Owner1=<upn>; Owner2=<upn>; Sponsor=<upn>; Environment=prod; Tier=R2; EntraTarget=<target>; Request=<request-id>; Change=<change-record>`. Set at creation and rewritten only by an approved request. SailPoint stays the source for owners; Chapter 12 flags a tag that disagrees with the register (NPI-STD-30). The same keys go to the Entra identity the workload moves to: the service principal's `tags` and `notes`, or a managed identity's Azure resource tags, until a tenant check confirms custom security attributes in GCC, which then carry them ([WD-176](../../about/decision-register.md#wd-176); [the tags](msa-request-pack.md#tags)) | `-Description`: Learn;[^sam-new-adsa] the tags: [WD-175](../../about/decision-register.md#wd-175), which replaces WD-173's description format and puts the owners in AD. Chapter 06's plan writes them when it creates the account, and won't create one without them |
| Owners | Two named technical owners and a federal-employee sponsor | [WD-164](../../about/decision-register.md#wd-164) |
| Privileged groups | None | Learn[^sam-onprem]; NPI-KRB-08 |
| Logon rights on the hosts | *Log on as a service* for an account that runs a service or an IIS application pool, *Log on as a batch job* for one that runs a scheduled task, and nothing else; *Deny log on through Remote Desktop Services* and *Deny log on locally* for every managed service account. All set by Group Policy on the hosts' OU, never by hand on one host; test them in the test domain first | Learn: keep *Log on as a service* to the accounts that need it;[^sam-logon-service] Task Scheduler grants the batch right itself when a task is scheduled;[^sam-batch] assign the Remote Desktop deny right to all service accounts.[^sam-deny-rdp] *Deny log on locally* covers sign-in at the console only;[^sam-deny-local] the workbook recommends adding it *(design guidance)*, [WD-173](../../about/decision-register.md#wd-173) |
| Who may create a dMSA | Domain Admins only, with no delegated right; create-child rights on every OU reviewed, because a generic create right also creates a dMSA ([Who may create a dMSA](#sam-dmsa-create-right)) | Learn's minimum is Domain Admins, Enterprise Admins or equivalent rights;[^sam-dmsa-setup] [WD-154](../../about/decision-register.md#wd-154), [WD-163](../../about/decision-register.md#wd-163) |
| dMSA retrievers | The hosts named on the request. Each one adds itself during the migration (Event 308); a host added after it needs a new request, and its name is added by hand, which Learn says an account used on several devices needs | Learn;[^sam-dmsa-setup] [WD-173](../../about/decision-register.md#wd-173) |
| dMSA sign-in on the hosts | `DelegatedMSAEnabled` set to `1` under `HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System\Kerberos\Parameters`, by a Group Policy registry item on the hosts' OU, never by hand on one host | The value: Learn's dMSA set-up;[^sam-dmsa-setup] Group Policy: [WD-173](../../about/decision-register.md#wd-173) |
| Attestation | SailPoint certification by the two owners: quarterly for R1, twice a year for R2, annually for R3 | [WD-166](../../about/decision-register.md#wd-166); the cadence is [Access and Privilege, Chapter 06](../b04-access/06-who-decides-access.md#risk-tiers-set-the-approval-chain)'s |
| End date, if kept | Accepted by the authorizing official and recorded by program D08, the decision that sets the program's legacy-authentication end dates; never later than program G5 (AD retired), or the Kerberos island's end of life where D11 keeps one. D08 is when the date is recorded; G5 or the island's end of life is the ceiling | [WD-165](../../about/decision-register.md#wd-165). Chapters 03 and 06 check this bound for every account that stays (NPI-MAT-05, NPI-KRB-06) |
| Disabled before delete | 90 days, with no sign-in seen, for an account replaced by a gMSA or retired with no replacement; an account superseded by a dMSA stays disabled and isn't deleted (Learn[^sam-dmsa-setup]) | [WD-167](../../about/decision-register.md#wd-167); Defender for Identity's stale service account assessment uses 90 days too[^sam-mdi-posture] |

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

A name that doesn't fit is shortened at `<app>`, never at the prefix or the suffix: `gmsa-payroll-rs` is 15 characters, so a system called `payrollreports` needs a shorter short name on its record, not a longer account name.

### How SailPoint and ServiceNow enforce it {#msa-standard-enforcement}

The standard isn't left to an approver's memory. Each rule is checked where the request is made, again before anyone approves it, on the change record, and after the account exists, and Chapter 12's code is the backstop at every step *(design guidance, [WD-174](../../about/decision-register.md#wd-174))*. SailPoint enforces: it refuses a request that breaks a rule. ServiceNow requires a complete record: a change that's missing a field can't move on. That isn't approval, which stays with SailPoint ([WD-162](../../about/decision-register.md#wd-162)).

| Where | What it enforces | How | Status |
|---|---|---|---|
| 1. The request form, in SailPoint or the agency's system access management tool in front of it; the [request pack](msa-request-pack.md)'s forms and checker before that | System ID, app short name, type, workload, hosts, whether SPNs are needed and which, Owner 1, Owner 2, sponsor and risk tier all required. The app short name matches `^[a-z][a-z0-9]*$`; the role is picked from the list, not typed; the name is built from them and is 15 characters or fewer. The SPN fields appear only when SPNs are needed | A SailPoint form: fields marked required, a maximum length, a regular expression with its own error message, and conditions that show or hide fields.[^sam-sp-forms] Forms attach to access requests and to machine account creation requests.[^sam-sp-mar] An agency tool in front of SailPoint copies the same rules | To configure |
| 2. Before an approver sees it | The same checks as Chapter 12's request check, except the change record, which ServiceNow opens only after approval (NPI-STD-03 to -09), on the submitted request: a request that fails is denied with the findings as the comment, and the owner fixes it and resubmits | An *Access Request Submitted* workflow. SailPoint's trigger is request-response: the workflow returns a preliminary approval or denial, and the request goes on only when the answer is an approval, in time.[^sam-sp-trigger] SailPoint's developer forum, not its documentation, says the trigger fires only for items whose approval type is set to the workflow | To build: a service that runs Chapter 12's request check for the workflow |
| 3. The approvers | The purpose and the risk, nothing a rule can check | SailPoint approval ([WD-162](../../about/decision-register.md#wd-162)) | In place |
| 4. The ServiceNow change record | A change for a managed service account can't move to Implement without the SailPoint request ID, the approval date, the account name and the system ID | The change model's transition requires those fields;[^sam-snow-model] a data policy makes them mandatory for writes through import sets and web services too, so neither the integration nor the pipeline can skip them[^sam-snow-dp] | To configure |
| 5. A ServiceNow catalog item, only where the agency's front end is one | The same as row 1 | A regular expression on the variable, with a validation message,[^sam-snow-regex] and catalog UI policies that make the variables mandatory[^sam-snow-uipolicy] | Only where used |
| 6. The pipeline | No write without an approved request and a change record; every approved request re-checked against the standard | Chapter 12's request check, then Chapter 06's plan, which refuses a write with neither ([WD-168](../../about/decision-register.md#wd-168)) | In place |
| 7. After the account exists | An account in the service-account OU whose name breaks the pattern, or that has no owner, is listed every day; the owners certify it on the risk tier's cadence | SailPoint's Active Directory source aggregates the gMSAs;[^sam-sp-ad] a saved search with a daily subscription lists the accounts that break a rule;[^sam-sp-search] Machine Identity Security assigns owners and runs the certifications[^sam-sp-mis] | To configure; the search's syntax for a name pattern isn't verified |
| 8. Drift | Every account in AD that SailPoint, the register or a request doesn't explain, and every setting off the standard | Chapter 12's reconciliation (NPI-STD-10 to -19), posted as ServiceNow findings | In place |

: Where each rule is enforced (design guidance) {.striped .hover}

A change to an account that already exists (S12) goes through the same rows: the request pack's change request with its change type picked from a list, the same workflow and approval, the same change record, and Chapter 06's plan. The request pack's [name suggester](msa-request-pack.md#names-suggester) builds every name these rows check from the system's fields, so the form, the workflow and an owner's own check apply one rule set.

**What this can't enforce yet.**

- SailPoint's Active Directory connector page names managed service accounts and gMSAs, not dMSAs,[^sam-sp-ad] so rows 7 and 8 reach a dMSA through Chapter 12's read of AD, not through SailPoint's aggregation.
- If the agency's tool files a request as a machine account creation request rather than an access request, the trigger page doesn't say whether *Access Request Submitted* fires for it. The form's rules (row 1) and Chapter 12's check (row 6) still apply.
- SailPoint's connector can also create gMSAs.[^sam-sp-ad] The workbook recommends against it: the pipeline creates them from a reviewed, hashed plan, which leaves a complete record of every write ([WD-163](../../about/decision-register.md#wd-163)).

### Set it up once {#msa-standard-setup}

Each setting below is the workbook's recommendation, with its reason in the decision it links. An agency that hasn't made them its own decides them first with the request pack's [forest readiness decision paper](msa-request-pack.md#decision-paper): eight decisions for the forest, read-only checks, and a record to fill in.

1. **The KDS root key.** One per forest, at least 10 hours old ([A2](#migration-a)).
2. **The OUs.** `<service-account-ou>` for managed service accounts, `<holding-ou>` for disabled ones, `<retriever-group-ou>` for the applications' `DL-gMSA-<app>-Hosts` retriever groups and nothing else ([WD-185](../../about/decision-register.md#wd-185)), and `<tier0-service-account-ou>` for the pipeline's, the assessment account's and the help desk request pipeline's own gMSAs and groups, managed like the rest of Tier 0 ([WD-187](../../about/decision-register.md#wd-187), [WD-188](../../about/decision-register.md#wd-188)). `<tier0-service-account-ou>` is its own OU, never inside or above the other three.
3. **The creator group and its right.** A Domain Admin creates the group and delegates the create right on the OU. Learn names the right but gives no delegation command, so this uses `dsacls`, whose `CC;<object type>` grants create-child for one object class:[^sam-dsacls] *(design guidance: run it in the test domain first, then confirm with the check below)*

    ```powershell
    New-ADGroup -Name "DL-gMSA-Creators" -SamAccountName "DL-gMSA-Creators" -GroupScope DomainLocal -Path "<groups-ou>"
    dsacls "<service-account-ou>" /G "<DOMAIN>\DL-gMSA-Creators:CC;msDS-GroupManagedServiceAccount"
    dsacls "<service-account-ou>" | Select-String "DL-gMSA-Creators"
    ```

    **Expected:** the last command shows `Allow <DOMAIN>\DL-gMSA-Creators` with `CREATE CHILD` for `msDS-GroupManagedServiceAccount`.
4. **The pipeline's gMSA.** Created by hand once by a Tier 0 administrator, by the standard (A3) but with `-Path "<tier0-service-account-ou>"`, as `gmsa-msapipe` with its own `DL-gMSA-msapipe-Hosts` group of the pipeline's runner hosts, also in `<tier0-service-account-ou>`, then added to `DL-gMSA-Creators`. The assessment gMSA `gmsa-fmpassess` and the help desk request pipeline's gMSA `gmsa-fmphelpdsk`, each with its `DL-gMSA-<name>-Hosts` group, go in the same OU, also by hand ([WD-187](../../about/decision-register.md#wd-187), [WD-188](../../about/decision-register.md#wd-188)). Its change rights are step 5; its other rights (retriever write, disable and move into `<holding-ou>`) are in [Chapter 06](../../project-plans/developer-workbooks/non-person-identity/06-gmsa-dmsa-and-the-kerberos-island.md)'s call list.
5. **The pipeline's change rights.** [WD-185](../../about/decision-register.md#wd-185) gives `gmsa-msapipe` three writes for a gMSA's change request, and nothing for a dMSA, whose changes stay with a person ([WD-163](../../about/decision-register.md#wd-163)). First a Domain Admin moves the applications' existing retriever groups into `<retriever-group-ou>`, so the member right reaches only them. The pipeline's, the assessment account's and the help desk request pipeline's own groups stay in `<tier0-service-account-ou>` ([WD-187](../../about/decision-register.md#wd-187), [WD-188](../../about/decision-register.md#wd-188)):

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

Each step names who runs it, what it supports and the evidence it leaves. KSIs come from [Book 13, Appendix A](../b13-governance/appendix-a-requirements-mapping.md#controls-behind-service-accounts-and-other-non-person-identities), the workbook's one control-to-indicator table ([WD-169](../../about/decision-register.md#wd-169)). For IA-5 the rows give KSI-IAM-SNU first: FedRAMP's exact indicator for IA-5 is KSI-IAM-APM, and the program pairs non-user authenticators with KSI-IAM-SNU, which cites IA-5(2) ([Book 02, Chapter 10](../b02-identity/10-migrating-and-governing.md)).

![The managed service account standard from request to retirement, S1 to S11: people decide and approve, the pipeline and scheduled runs do the rest (design guidance).](../../images/diagrams/guides/svg/msa-standard-lifecycle.svg){#fig-msa-standard-lifecycle fig-alt="Eleven step cards in four rows of three, read left to right, colored by who acts: amber where a person decides or acts, blue where a machine or script runs the step. Row 1: S1 Request, amber, the owner asks in the access management tool and Chapter 12 checks every field; S2 Decide, amber, the application owner, where the decision path gives the target and Chapter 03 records it; S3 Approve, amber, approvers in SailPoint, while ServiceNow records the change and never approves. Row 2: S4 Create, blue, the pipeline, where gmsa-msapipe runs the approved plan: the gMSA, AES256, 30 days and its retriever group; S5 Install and restrict, blue, hosts and Group Policy, with Test-ADServiceAccount on each host and no privileged group; S6 Register and close, blue, SailPoint and Chapter 12, where the task closes only on the re-read of AD and SailPoint. Row 3: S7 Watch, blue, scheduled runs of Defender for Identity, VK-NPI-06 and Chapter 06, where an unrequested gMSA is drift; S8 Attest, amber, the two owners, through SailPoint certification by risk tier, where a revoke opens a task; S9 Owner change and orphans, blue, the HR-driven workflow, a transfer on the owner's HR event, and an orphan disabled first, then 30 days to claim. Row 4: S10 Retire, amber, the pipeline then a person: disable and move, after 90 days a person uninstalls and deletes, and a dMSA's old account is never deleted; S11 Move to Entra, blue, Chapter 05, Migration C, reached by a dashed arrow from S7 labeled workload moves. A note says blue means a machine or script runs the step and amber means a person decides or acts."}

| Step | What happens | Runs it | Supports | KSIs | Evidence |
|---|---|---|---|---|---|
| S1 Request | The owner asks in the agency's system access management tool: system ID, app short name, workload and hosts, SPNs needed, two owners and a federal sponsor, risk tier, end date if kept. The form and a workflow refuse a request that breaks a rule before an approver sees it ([how it's enforced](#msa-standard-enforcement)). SailPoint approves it (S3); ServiceNow holds the change record and never approves. Chapter 12 checks every field of the approved request against the standard before Chapter 06's plan creates anything | Owner; Chapter 12's check | AC-2; IA-4; CM-8 | KSI-IAM-SNU; KSI-IAM-ELP, IAM-JIT; KSI-PIY-GIV | The request and Chapter 12's `findings.json` |
| S2 Decide | The [decision path](#decision-path) gives the target; Chapter 03 records it | Application owner; Chapter 03 | AC-2; IA-5 | KSI-IAM-SNU; KSI-IAM-SNU, IAM-APM | `decisions.json` |
| S3 Approve | SailPoint approves; ServiceNow opens the change record, which records the approval and never gives it | Approvers in SailPoint | AC-2; CM-3; AC-5 | KSI-IAM-SNU; KSI-CMT-LMC; KSI-IAM-JIT | The approval and the change record, both on the plan |
| S4 Create | The approved plan runs: the gMSA in `<service-account-ou>`, AES256, 30 days, outbound-only when it has no SPN, its retriever group | The pipeline | AC-6; IA-5; CM-3; AC-2(1) | KSI-IAM-ELP, IAM-JIT; KSI-IAM-SNU, IAM-APM; KSI-CMT-LMC | The plan's SHA-256, the apply manifest and the re-read |
| S5 Install and restrict | On each host, `Install-ADServiceAccount` and `Test-ADServiceAccount` ([A4](#migration-a)); Group Policy keeps *Log on as a service* to the accounts that need it;[^sam-logon-service] no privileged group | Host configuration; Group Policy | AC-6; AC-6(5); CM-6 | KSI-IAM-ELP; KSI-IAM-JIT, IAM-SNU; KSI-CMT-LMC | `Test-ADServiceAccount` `True` per host; the Group Policy report; NPI-KRB-08 clear |
| S6 Register and close | SailPoint aggregates the account and correlates its owners; the ServiceNow task closes only on Chapter 12's re-read of AD and SailPoint | SailPoint; Chapter 12 | CM-8; AC-2 | KSI-PIY-GIV; KSI-IAM-SNU | The re-read's hashed JSON on the task |
| S7 Watch | Defender for Identity's service accounts and posture assessments; the Validation Kit's VK-NPI-06; Chapter 06's checks; a gMSA nobody asked for is a drift finding ([Book 13, Chapter 04](../b13-governance/04-change-control-and-provenance.md)) | Scheduled runs | CA-7; SI-4; AU-6; AC-2(4) | KSI-MLA-EVC; KSI-IAM-SUS, MLA-RVL; KSI-MLA-RVL; KSI-MLA-LET | Chapter 12's reads; ServiceNow findings |
| S8 Attest | SailPoint certification by the two owners on the risk tier's cadence; a revoke opens a ServiceNow task | SailPoint; owners | AC-2; AC-6(7) | KSI-IAM-SNU; KSI-IAM-AAM, IAM-JIT | The campaign's decisions export |
| S9 Owner change and orphans | The departing owner's HR event starts a transfer; an orphan is disabled first, then given 30 days to be claimed ([Non-Person Identity guide, Step 6](non-person-identity-implementation.md#step-6-run-the-lifecycle)) | HR-driven workflow; SailPoint | AC-2; AC-2(3) | KSI-IAM-SNU; KSI-IAM-AAM | The transfer or claim record |
| S10 Retire | A decommission request. An account replaced by a gMSA, or retired with no replacement: after the 30-day parallel run the pipeline disables it and moves it to `<holding-ou>`; 90 days with no sign-in; a person uninstalls it from the hosts where it's installed and deletes it; SailPoint's next aggregation confirms it's gone. An account superseded by a dMSA: `Complete-ADServiceAccountMigration` disabled it (B3), and it stays disabled, never deleted, because Learn warns that deleting it causes issues if you need to revert;[^sam-dmsa-setup] it's retired only with its dMSA | Pipeline, then a person | AC-2; AC-2(3); CM-8 | KSI-IAM-SNU; KSI-IAM-AAM, IAM-JIT, IAM-SUS; KSI-PIY-GIV | The decommission ticket; the disable manifest; Chapter 12's delete list; the aggregation after |
| S11 Move to Entra | When the workload moves: [Migration C](#migration-c) | Chapter 05 | IA-9 (tailored in); IA-5; AC-6 | None for IA-9; KSI-IAM-SNU, IAM-APM; KSI-IAM-ELP | Chapter 05's manifests |
| S12 Change | Any time after S6, one change to the account through the [request pack](msa-request-pack.md#which-form-and-where-it-goes)'s change request (`RequestKind` `Change`): add or remove a host, add or remove an SPN, the risk tier or the end date. An owner or sponsor change is S9, a retirement S10. SailPoint approves it; Chapter 12 checks it; [Chapter 06](../../project-plans/developer-workbooks/non-person-identity/06-gmsa-dmsa-and-the-kerberos-island.md#a-change-to-an-existing-account)'s change plan, approved by its SHA-256, makes a host change a change to `DL-gMSA-<app>-Hosts` (a dMSA's retrievers are its hosts), an SPN change `setspn -S` or `setspn -D`, and a tier or end date change a rewrite of the tags. A person installs the account on an added host, or uninstalls it from a removed one | Owner; approvers in SailPoint; the pipeline sends a gMSA's writes ([WD-185](../../about/decision-register.md#wd-185)), a person a dMSA's | AC-2; AC-6; CM-3; CM-8 | KSI-IAM-SNU; KSI-IAM-ELP; KSI-CMT-LMC; KSI-PIY-GIV | The change plan's SHA-256, the apply manifest with each write's re-read, and the change record |

: The managed service account standard, step by step (design guidance) {.striped .hover}

S12 isn't drawn in the figure: it runs S3 to S6 again for an account that already exists, one change at a time.

**What isn't verified yet.** ServiceNow's Microsoft Active Directory spoke and a CMDB class for service accounts couldn't be confirmed in ServiceNow's documentation on November 20, 2026, so the standard doesn't use them: ServiceNow records and tracks, and the Chapter 06 plan writes. SailPoint's export field names for access requests and certification decisions aren't specified on the pages read, so Chapter 12 reads its own import format and says so.

### A new gMSA for a new workload {#msa-standard-new-gmsa}

Most of this guide moves an account that already exists. A new application, service, IIS site or scheduled task has no old account: it gets a gMSA from the start, by the same standard, with no SPN move, no parallel run and no account to disable. The [one-time setup](#msa-standard-setup) comes first; after that, each new workload is these steps:

1. **Request, decide, approve (S1 to S3).** The owner asks in the agency's system access management tool, with no account to supersede. SailPoint approves; ServiceNow records the change. Chapter 12 checks every field of the approved request (the name, two owners, the sponsor, the hosts, the SPNs it needs) before anything is created, and writes the request's row for Chapter 06, whose old-account column is the new gMSA itself ([Chapter 12](../../project-plans/developer-workbooks/non-person-identity/12-the-managed-service-account-standard.md)).
2. **Create (S4).** The pipeline runs Chapter 06's one-account plan for a gMSA that replaces no account: the hosts' group `DL-gMSA-<app>-Hosts`, then [A3](#migration-a)'s command with the standard's settings, `gmsa-<app>` in `<service-account-ou>`, AES256, 30 days, and outbound-only when the workload needs no SPN.[^sam-gmsa-manage][^sam-gmsa-overview] The plan's precheck refuses to create it while the forest has no KDS root key old enough.[^sam-kds] By hand in the test domain, it's A3's outbound-only command:

    ```powershell
    New-ADGroup -Name "DL-gMSA-<app>-Hosts" -SamAccountName "DL-gMSA-<app>-Hosts" -GroupScope DomainLocal -Path "<retriever-group-ou>"
    Add-ADGroupMember -Identity "DL-gMSA-<app>-Hosts" -Members "<host>$"
    New-ADServiceAccount -Name gmsa-<app> -DNSHostName gmsa-<app>.<domain-fqdn> -Path "<service-account-ou>" -RestrictToOutboundAuthenticationOnly -ManagedPasswordIntervalInDays 30 -PrincipalsAllowedToRetrieveManagedPassword "DL-gMSA-<app>-Hosts" -KerberosEncryptionType AES256
    ```

3. **Install and test (S5).** After each host restarts to pick up its group membership, [A4](#migration-a)'s `Install-ADServiceAccount` and `Test-ADServiceAccount` on each host; `True` on every host that will run the workload.[^sam-gmsa-manage][^sam-containers]
4. **Configure the workload.** [A5](#migration-a)'s commands for a Windows service, a scheduled task or an IIS application pool, with the blank password Windows fills in.[^sam-sc-config][^sam-task][^sam-iis][^sam-entra-gmsa] There's no old account, so no delegation to carry and no SPN to move. Grant the gMSA only the rights the workload needs.[^sam-entra-gmsa]
5. **An SPN only if the new workload needs one.** A workload that something authenticates to by Kerberos needs its SPN on the gMSA. Create that gMSA without `-RestrictToOutboundAuthenticationOnly`, record why in the request, and register the SPN once nothing else holds it; `setspn -S` checks for a duplicate before it adds one:[^sam-setspn]

    ```powershell
    setspn -S <service-class>/<host-fqdn> <DOMAIN>\gmsa-<app>$
    setspn -L <DOMAIN>\gmsa-<app>$
    ```

    **Expected:** `setspn -L` lists the SPN on the gMSA.[^sam-sql-spn]
6. **Register and close (S6), then run it like any other.** SailPoint aggregates the gMSA, Chapter 12's re-read closes the ServiceNow task, and S7 to S10 apply from then on. There's no parallel run and nothing to disable: those steps exist to retire an old account, and a new workload has none.

The learning path's [Module 15](../../training/non-person-identity/15-your-first-gmsa.md) runs steps 1 and 2 on the kit's fixtures, and the setup and steps 3 to 5 in a test domain.

## Migration A: a user account to a gMSA {#migration-a}

The scripted version is [Chapter 06](../../project-plans/developer-workbooks/non-person-identity/06-gmsa-dmsa-and-the-kerberos-island.md): it plans `CreateGmsa`, waits for the host change and the 30 days, then plans `DisableSuperseded`. Learn's own order for the move is: KDS root key, create the gMSA, install it on the hosts, change the service identity, specify a blank password, validate, retire the old identity.[^sam-entra-gmsa]

### A1. Inventory the account, its SPNs and where it runs

Learn's criteria for finding user accounts used as services are an SPN, delegation and a password that never expires.[^sam-user] In the program, Book 02's `Get-FMPServiceAccountInventory` and Chapter 01's register do this for the whole forest; for the one account in hand, read it with Learn's commands:

```powershell
Get-ADUser -Identity <old-account> -Properties ServicePrincipalName, PasswordNeverExpires, PasswordLastSet, MemberOf, msDS-AllowedToDelegateTo, TrustedForDelegation, TrustedToAuthForDelegation
```

On each host where the account runs a service, read the service's logon account:

```powershell
sc.exe qc <service>
```

**Expected:** `SERVICE_START_NAME` is `<DOMAIN>\<old-account>`.[^sam-sql-gmsa] Record every host, every service, application pool and task that uses the account, every SPN, and every group it's a member of. A membership in a privileged group is fixed by granting the gMSA only the rights the service needs, never by copying the membership.[^sam-entra-gmsa]

### A2. Make sure there is a KDS root key, and that it's old enough

A gMSA needs one KDS root key in the forest. The domain controllers wait up to 10 hours from its creation before they allow a gMSA to be created, so that the key replicates first.[^sam-kds] Check for one:

```powershell
Get-KdsRootKey
```

`Get-KdsRootKey` returns each root key's value as well as its identifier ([Chapter 06](../../project-plans/developer-workbooks/non-person-identity/06-gmsa-dmsa-and-the-kerberos-island.md#what-it-leaves-to-you)); run it only as the Domain Admin or Enterprise Admin who would create the key anyway. Chapter 06's check reads the key's start time only, with a delegated read.

If none exists, a Domain Admin or Enterprise Admin creates one, once per forest, then waits 10 hours before creating any gMSA. Learn's procedure runs on a domain controller running Windows Server 2012 or later, in 64-bit Windows PowerShell with the Active Directory module: the gMSA cmdlets need a 64-bit architecture.[^sam-kds] This guide assumes a Windows Server 2016 baseline with Windows Server 2019 as the minimum, so every domain controller meets the version; a 32-bit PowerShell session on a 64-bit server still doesn't.

```powershell
Add-KdsRootKey -EffectiveImmediately
```

`-EffectiveImmediately` makes the key usable at once on the domain controller it ran on only; the other domain controllers can't use it until it has replicated to them. A domain controller on a limited replication schedule, or one with a replication problem, can still fail a host's password retrieval.[^sam-kds]

Check that the key can generate derived keys. `Test-KdsRootKey` takes each key's identifier from `Get-KdsRootKey`:[^sam-test-kds]

```powershell
Get-KdsRootKey | Test-KdsRootKey
```

**Expected:** `True` for each key.

Confirm the key with the KDS service's Event ID 4004:[^sam-gmsa-manage]

```powershell
Get-WinEvent -LogName 'Microsoft-Windows-KdsSvc/Operational' | Where-Object Id -eq 4004 | Select-Object -First 1 TimeCreated, Id, Message
```

Learn's KDS page offers a key backdated 10 hours (`Add-KdsRootKey -EffectiveTime ((get-date).addhours(-10))`) for test environments with only one domain controller;[^sam-kds] the containers page says not to use it in production.[^sam-containers] Never use it in production. Create only one root key per forest: Learn's containers page says more than one makes gMSAs start failing after a password rotation,[^sam-containers] and its KDS page says a deleted and re-created key can stay cached, so the KDC has to be restarted on every domain controller.[^sam-kds] Chapter 06's code never creates a key. The one time a forest gets a new key is forest recovery after the old one may have been exposed, when [Book 14, Appendix H](../b14-compliance/appendix-h-ad-forest-recovery.md) has the gMSAs re-created after it; that's a recovery step, not a second key alongside the first.

Each key's `msKds-DomainID` attribute links to the computer account of the domain controller that created it. Once that domain controller is demoted and removed, the value points to its tombstone; Learn says to ignore the broken value, which only helps track a newly created key, or to point it at another domain controller in the forest.[^sam-kds]

### A3. Create the gMSA

Before you create it:

- **The name is unique in the forest,** not just the domain; a duplicate fails even in another domain.[^sam-gmsa-manage]
- **The password interval is set only now.** It defaults to 30 days and can't be changed later; to change it, create a new gMSA.[^sam-gmsa-manage] [^sam-understand]
- **Who creates it.** Domain Admins, or an account delegated the right to create `msDS-GroupManagedServiceAccount` objects; Account Operators can't by default.[^sam-gmsa-manage] [^sam-containers] The workbook recommends the delegated right, so day-to-day work stays out of Domain Admins ([WD-154](../../about/decision-register.md#wd-154): its options and reasons; [below](#questions)). The right is delegated on `<service-account-ou>` to `DL-gMSA-Creators`, whose only member is the pipeline's `gmsa-msapipe` ([the standard](#msa-standard-setup), [WD-163](../../about/decision-register.md#wd-163)); a hand run in the test domain uses an account in the same group.
- **Retrievers are a group.** Learn recommends a security group of the hosts; the hosts in it are the gMSA's blast radius.[^sam-gmsa-manage] The workbook recommends always one domain local group per gMSA, `DL-gMSA-<app>-Hosts`, so a host added for one account can't use another ([WD-160](../../about/decision-register.md#wd-160): its options and reasons).
- **The name and the OU.** `gmsa-<app>`, 15 characters or fewer, in `<service-account-ou>` ([the standard's settings](#msa-standard-settings)).

Create the hosts' group in `<retriever-group-ou>`, where the standard keeps the applications' retriever groups ([Set it up once](#msa-standard-setup), step 2), and add the hosts, as Learn's containers page does:[^sam-containers]

```powershell
New-ADGroup -Name "<hosts-group>" -SamAccountName "<hosts-group>" -GroupScope DomainLocal -Path "<retriever-group-ou>"
Add-ADGroupMember -Identity "<hosts-group>" -Members "<host>$"
```

For a workload that holds an SPN, create the gMSA with AES only, which the overview says to always configure for managed service accounts:[^sam-gmsa-overview]

```powershell
New-ADServiceAccount -Name <gmsa-name> -DNSHostName <gmsa-name>.<domain-fqdn> -PrincipalsAllowedToRetrieveManagedPassword <hosts-group> -KerberosEncryptionType AES256
```

For a workload that holds no SPN, the workbook recommends Learn's outbound-only variant as the default, which restricts the gMSA to outbound authentication (here with the default 30 days, stated); record the choice in `kerberos-replatform.csv`. The workbook recommends it because it removes inbound authentication a no-SPN service doesn't need ([WD-154](../../about/decision-register.md#wd-154)); a no-SPN gMSA created without the restriction needs a recorded reason, such as a service that something authenticates to without an SPN of its own:[^sam-gmsa-manage]

```powershell
New-ADServiceAccount -Name <gmsa-name> -DNSHostName <gmsa-name>.<domain-fqdn> -RestrictToOutboundAuthenticationOnly -ManagedPasswordIntervalInDays 30 -PrincipalsAllowedToRetrieveManagedPassword <hosts-group> -KerberosEncryptionType AES256
```

Read it back:[^sam-gmsa-manage]

```powershell
Get-ADServiceAccount -Identity "<gmsa-name>" -Properties PrincipalsAllowedToRetrieveManagedPassword, KerberosEncryptionType, msDS-ManagedPasswordInterval | Select-Object Name, ObjectClass, PrincipalsAllowedToRetrieveManagedPassword, KerberosEncryptionType, msDS-ManagedPasswordInterval
```

**Expected:** `ObjectClass` `msDS-GroupManagedServiceAccount`, the hosts' group as the retriever, `AES256`, and `30`.

### A4. Install and test it on each host

A host picks up its new group membership after a restart.[^sam-containers] Then, on each host, in an elevated PowerShell session, install the gMSA and test that the host can retrieve its password:[^sam-gmsa-manage] [^sam-sql-gmsa]

```powershell
Install-ADServiceAccount -Identity <gmsa-name>
Test-ADServiceAccount -Identity <gmsa-name>
```

**Expected:** `True` on every host that will run the service. `False` means the host isn't an allowed retriever, its group membership isn't current, or it doesn't support the account's Kerberos encryption types;[^sam-gmsa-manage] fix that before going on.

### A5. Switch the workload, and move the SPNs

Before moving the SPNs, check the old account's delegation and carry it to the gMSA in the same change ([SPNs and service accounts](#spns)):[^sam-a2d2][^sam-kcd-overview][^sam-set-adsa][^sam-set-adac]

```powershell
# What the old account may delegate to (constrained delegation), and whether it uses protocol transition
Get-ADUser -Identity <old-account> -Properties msDS-AllowedToDelegateTo, TrustedToAuthForDelegation, TrustedForDelegation |
    Select-Object SamAccountName, TrustedForDelegation, TrustedToAuthForDelegation, msDS-AllowedToDelegateTo

# Back-end resources that trust the old account (resource-based constrained delegation)
Get-ADComputer -Filter * -Properties PrincipalsAllowedToDelegateToAccount |
    Where-Object { $_.PrincipalsAllowedToDelegateToAccount -contains '<old-account-dn>' } |
    Select-Object Name, PrincipalsAllowedToDelegateToAccount
```

**Expected:** `TrustedForDelegation` is `False`; if it's `True`, stop: the account is `KeepKerberos` (question 6). If `msDS-AllowedToDelegateTo` lists SPNs, give the gMSA the same list, and protocol transition if the old account had it; for each back-end resource listed, add the gMSA to its trusted accounts, keeping the old account until A7:

```powershell
Set-ADServiceAccount -Identity <gmsa-name> -Add @{'msDS-AllowedToDelegateTo' = @('<delegated-spn>')}
Set-ADAccountControl -Identity '<gmsa-name>$' -TrustedToAuthForDelegation $true   # only if the old account had it
Set-ADComputer -Identity <resource-computer> -PrincipalsAllowedToDelegateToAccount @('<old-account-dn>', '<gmsa-dn>')
```

Each is a write Chapter 06's plan doesn't make yet, so in production it's a person's step under the change record, reviewed like the plan (design guidance).

Do this in one change window, because an SPN left on the old account while the service runs as the gMSA breaks Kerberos to the service: each SPN must be on exactly one account, the one the service runs as ([SPNs and service accounts](#spns); [Book 02, Chapter 11](../b02-identity/11-reference-deployment.md)).

Move each SPN from the old account to the gMSA, removing it first:[^sam-set-adsa] [^sam-set-aduser]

```powershell
Set-ADUser -Identity <old-account> -ServicePrincipalNames @{Remove='<spn>'}
Set-ADServiceAccount -Identity <gmsa-name> -ServicePrincipalNames @{Add='<spn>'}
setspn -L <DOMAIN>\<gmsa-name>$
```

**Expected:** `setspn -L` lists `<spn>` on the gMSA.[^sam-sql-spn]

Then change the workload's identity. A gMSA logs on with a blank password, which Windows fills in.[^sam-entra-gmsa]

A Windows service, through the Service Control Manager:[^sam-sc-config]

```powershell
sc.exe config <service> obj= "<DOMAIN>\<gmsa-name>$" password= ""
sc.exe qmanagedaccount <service>
Restart-Service -Name <service>
```

**Expected:** `qmanagedaccount` reports `TRUE`, and the service starts.[^sam-sql-gmsa]

A scheduled task, as Learn's assessment pages change one:[^sam-task]

```powershell
$Principal = New-ScheduledTaskPrincipal -UserId <DOMAIN>\<gmsa-name>$ -LogonType Password
Set-ScheduledTask -TaskPath <task-path> -TaskName <task-name> -Principal $Principal
```

An IIS application pool, with Learn's IIS PowerShell sample and the blank password:[^sam-iis] [^sam-entra-gmsa]

```powershell
Import-Module WebAdministration
$pool = Get-Item IIS:\AppPools\<app-pool>
$pool.processModel.userName = "<DOMAIN>\<gmsa-name>$"
$pool.processModel.password = ""
$pool.processModel.identityType = 3
$pool | Set-Item
```

Grant the gMSA the rights the old account had on files, databases and shares, and nothing more; Learn says to grant the gMSA the rights its service requires, and to review sensitive access.[^sam-entra-gmsa]

If the old account is vaulted in CyberArk, take each service, task or application pool you just switched off its usages in the same change, and keep the account vaulted for the rollback ([CyberArk hand-offs](#msa-standard-cyberark)).

### A6. Verify, and run in parallel for 30 days

Test the application end to end. Learn says to validate that the service works under the gMSA before retiring the old identity, and to test with gMSAs before production.[^sam-entra-gmsa] For 30 days, keep the old account enabled and watch both: the old account's logons on the domain controllers should stop; the gMSA's should carry the work. Record the date the hosts changed (`HostChangedOn` in Chapter 06's `kerberos-replatform.csv`).

### A7. Disable the old account, and retire it later

After a clean 30 days, disable the old account and move it to the holding OU; don't delete it now:

```powershell
Disable-ADAccount -Identity <old-account>
Move-ADObject -Identity <old-account-dn> -TargetPath "<holding-ou>"
```

Chapter 06 plans them as two actions, `DisableSuperseded` and `MoveSuperseded`, and the pipeline runs both ([WD-168](../../about/decision-register.md#wd-168)).[^sam-move-adobject] Deletion comes after 90 days disabled with no sign-in seen ([WD-167](../../about/decision-register.md#wd-167)), with its SPN and LDAP-bind dependencies checked first ([Non-Person Identity guide, Step 6](non-person-identity-implementation.md#step-6-run-the-lifecycle)). Learn's own deprovisioning order is the same shape: remove permissions, check related sign-ins, prevent sign-in, wait under a business policy for how long accounts stay disabled, then delete.[^sam-govern] The program's wait is its decommission rule. The ticket that deletes the account also deletes or archives its CyberArk entry, if it has one ([CyberArk hand-offs](#msa-standard-cyberark)).

### An sMSA to a gMSA {#sam-smsa}

A standalone MSA runs on one server and can't be shared across servers or domains; Learn's answer to each of those limits is a gMSA,[^sam-smsa] and its gMSA page says a gMSA uses the same APIs as an sMSA, so a product that supports an sMSA supports a gMSA.[^sam-gmsa-manage] Learn has no cmdlet that converts one into the other, and an sMSA can't be migrated to a dMSA,[^sam-dmsa-overview] so the program replaces it: a new gMSA, and the sMSA retired *(design guidance)*. Run A1 to A7 with the sMSA as `<old-account>`, with three differences:

- **A1.** Find the domain's sMSAs with Learn's command,[^sam-smsa] then read the one in hand:

    ```powershell
    Get-ADServiceAccount -Filter * | Where-Object { $_.ObjectClass -eq "msDS-ManagedServiceAccount" }
    Get-ADServiceAccount -Identity <old-account> -Properties ServicePrincipalName, MemberOf
    ```

- **A5.** Move each SPN with `Set-ADServiceAccount` on both accounts, because the sMSA is a service account object, not a user:[^sam-set-adsa]

    ```powershell
    Set-ADServiceAccount -Identity <old-account> -ServicePrincipalNames @{Remove='<spn>'}
    Set-ADServiceAccount -Identity <gmsa-name> -ServicePrincipalNames @{Add='<spn>'}
    ```

- **A7.** After the clean 30 days, a person removes the sMSA from its one host before the pipeline disables and moves it, with the cmdlet Learn lists for managing sMSAs:[^sam-smsa]

    ```powershell
    Uninstall-ADServiceAccount -Identity <old-account>
    ```

    Then A7 as written: disabled, moved to `<holding-ou>`, and deleted after 90 days with no sign-in seen.

**Rollback (A).** Before A7: switch the workload back to the old account with the old password from the vault, move the SPNs back with the same two commands reversed, and leave the gMSA in place. After A7: `Enable-ADAccount -Identity <old-account>`, then the same.

## Migration B: a user account to a dMSA (Windows Server 2025) {#migration-b}

A dMSA supersedes the old account: once the migration completes, the old account's password can't be used, its SPNs, delegation and authentication policy move to the dMSA, and the old account is disabled.[^sam-dmsa-overview] The scripted version is Chapter 06's `CreateDmsa`, `StartDmsaMigration` and `CompleteDmsaMigration`, with its checks of every limit below (NPI-KRB-04).

**Before you start, check Learn's limits:**[^sam-dmsa-overview] [^sam-dmsa-setup]

- At least one Windows Server 2025 domain controller that the host can discover, a read-write domain controller for the migration, and every machine that uses the account updated to support dMSA; a machine that doesn't fails authentication once the old account is disabled. Extending the schema alone isn't enough.[^sam-dmsa-faq] Learn names no functional level for dMSA, so the domain and forest can stay at Windows Server 2016 while older domain controllers remain ([Book 02, Chapter 08](../b02-identity/08-assessing-the-forest.md#running-old-and-new-domain-controllers-side-by-side)).
- You can't migrate an MSA or a gMSA to a dMSA: those go to a gMSA (Migration A) or stay. Each dMSA supersedes one account.
- Unconstrained delegation stops working once the migration completes, and on a host where Credential Guard protects the dMSA.
- A KDS root key (A2).
- Domain Admins or Enterprise Admins, or equivalent rights, to create or migrate to a dMSA: that is Learn's minimum; the workbook recommends a stricter rule, Domain Admins only (below).
- Every Windows Server 2025 domain controller has the August 2025 update or later (see [Who may create a dMSA](#sam-dmsa-create-right)).
- The old account has AES keys (B0).

### Who may create a dMSA {#sam-dmsa-create-right}

In May 2025, researchers published an attack they called BadSuccessor. Anyone who could create a dMSA, or write its attributes, could point it at any account, Domain Admins included, and the KDC would treat the dMSA as that account's successor without a real migration. Any domain with one Windows Server 2025 domain controller was exposed, whether or not it used dMSAs.[^sam-badsuccessor] Microsoft fixed it as CVE-2025-53779 in the August 12, 2025 updates (KB5063878, and the hotpatch KB5064010), for Windows Server 2025 only. Its FAQ says the attacker needs write access to two dMSA attributes, `msDS-groupMSAMembership` and `msDS-ManagedAccountPrecededByLink`, and that success "could gain domain administrator privileges."[^sam-cve-53779]

Learn gives no guidance on delegating the right to create dMSAs beyond its create step's "Domain Admins or Enterprise Admins, or equivalent AD permissions."[^sam-dmsa-setup] The program treats that right as Tier 0 *(design guidance)*:

- Install the August 2025 update or later on every Windows Server 2025 domain controller before the first one is promoted into production.
- dMSAs are created and migrated by Domain Admins only, as the workbook recommends for dMSA steps ([WD-154](../../about/decision-register.md#wd-154)); the delegated create right for gMSAs doesn't extend to dMSAs.
- Review who holds create-child rights on each OU, including generic "create all child objects," because that right also creates a dMSA.[^sam-badsuccessor] The researchers publish a script for this; it isn't Microsoft's, so run it in the test domain first.
- Audit writes to `msDS-ManagedAccountPrecededByLink` and the creation of `msDS-DelegatedManagedServiceAccount` objects with directory service change auditing (events 5136 and 5137). That pairing comes from the researchers, not from Learn.[^sam-badsuccessor]

### B0. Check that the old account has AES keys

Since the April 14, 2026 updates, domain controllers assume AES only for an account with no `msDS-SupportedEncryptionTypes` value, and since the July 2026 updates the rollback setting is gone ([Book 02, Chapter 03](../b02-identity/03-ad-and-entra-side-by-side.md#where-the-old-protocols-stand-in-2026)).[^sam-kb5073381] The accounts a dMSA replaces are the ones most likely to have a password older than their domain's AES keys. Learn doesn't say whether a dMSA migration repairs an account with no AES keys, and it says not to reset the password during the migration.[^sam-dmsa-faq] So check before B1, on each domain controller:

```powershell
Get-WinEvent -FilterHashtable @{ LogName = 'System'; Id = 202, 204, 207, 209 } -MaxEvents 500 |
    Where-Object { $_.ProviderName -match 'Kdc|Key-Distribution' -and $_.Message -match '<old-account>' } |
    Select-Object TimeCreated, Id, Message
```

**Expected:** no events. An event 202 or 207 (warning) or 204 or 209 (error) naming the account means it has no AES keys.[^sam-kb5073381] Microsoft's `List-AccountKeys.ps1` lists the keys each account has.[^sam-rc4-detect] If the account has none, change its password through the service's own change process, which creates the AES keys,[^sam-rc4-detect] then confirm the service gets AES tickets (event 4769 with ticket encryption type 0x12 or 0x11, not 0x17) before you start the migration. Leave the password alone from B2 until the migration completes.

### B1. Create the dMSA

Learn's create step, with AES256:[^sam-dmsa-setup]

```powershell
New-ADServiceAccount -Name <dmsa-name> -DNSHostName <dmsa-name>.<domain-fqdn> -CreateDelegatedServiceAccount -KerberosEncryptionType AES256
```

Learn's standalone set-up then sets `msDS-DelegatedMSAState` to 3 with `Set-ADServiceAccount -Properties`, a parameter the cmdlet doesn't have; for a migration, `Start-ADServiceAccountMigration` sets the state itself, so skip that step ([Chapter 06](../../project-plans/developer-workbooks/non-person-identity/06-gmsa-dmsa-and-the-kerberos-island.md#what-it-leaves-to-you)).

### B2. Start the migration

```powershell
Start-ADServiceAccountMigration -Identity <dmsa-name> -SupersededAccount "<old-account-dn>"
```

On each host that runs the service, in an elevated session, Learn's registry value, then a restart of the service only (Learn's step restarts every running service on the host; the program restarts only the one that uses the account):[^sam-dmsa-setup]

```powershell
New-ItemProperty -Path "HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System\Kerberos\Parameters" -Name "DelegatedMSAEnabled" -Value "1" -PropertyType "DWORD" -Force
Restart-Service -Name <service>
```

Read the state:

```powershell
Get-ADServiceAccount -Identity <dmsa-name> -Properties msDS-DelegatedMSAState | Select-Object Name, msDS-DelegatedMSAState
```

**Expected:** `1`, migration started.[^sam-dmsa-overview] Enable the *Microsoft\Windows\Security-Kerberos\Operational* log (disabled by default) and watch events 307 (migration), 308 (a machine adding itself to the retrievers) and 309 (key fetch).[^sam-dmsa-setup]

### B3. Wait, then complete

Learn's overview says to wait at least two ticket lifetimes ("equivalent to 14 days") after the security descriptor changes before completing the migration, and recommends keeping the service in the start state for four ticket lifetimes (28 days); to delay the migration if domain controllers are partitioned or replication is broken; and to watch sites where replication takes longer than the default ticket renewal time of 10 hours, because the dMSA's `msDS-groupMSAMembership` is checked and updated at every ticket renewal.[^sam-dmsa-overview] The workbook recommends waiting 30 days from the start of the migration, its parallel run for every conversion; that covers the 28 days Learn recommends with margin *(design guidance, [WD-124](../../about/decision-register.md#wd-124))*. Then:

```powershell
Complete-ADServiceAccountMigration -Identity <dmsa-name> -SupersededAccount "<old-account-dn>"
Get-ADUser -Identity <old-account> -Properties ServicePrincipalName | Select-Object SamAccountName, Enabled, ServicePrincipalName
Get-ADServiceAccount -Identity <dmsa-name> -Properties ServicePrincipalName, msDS-DelegatedMSAState | Select-Object Name, ServicePrincipalName, msDS-DelegatedMSAState
```

**Expected:** the old account `Enabled` `False` with no SPNs; the dMSA holding the SPNs, state `2`.[^sam-dmsa-overview] Never delete the original account: Learn warns that deleting it causes issues if you need to revert.[^sam-dmsa-setup] If the dMSA serves more than one device, update its `PrincipalsAllowedToRetrieveManagedPassword` by hand after the migration ends.[^sam-dmsa-setup]

**Rollback (B).** Before completing, or for the wrong account, Learn's undo; to return the account to an unlinked state, its reset:[^sam-dmsa-setup]

```powershell
Undo-ADServiceAccountMigration -Identity <dmsa-name> -SupersededAccount "<old-account-dn>"
```

```powershell
Reset-ADServiceAccountMigration -Identity <dmsa-name> -SupersededAccount "<old-account-dn>"
```

After an undo, `Enable-ADAccount -Identity <old-account>` if the account was disabled. Chapter 06's code never runs undo or reset; a back-out is a person's step under the change record.

## Migration C: from AD to a Microsoft Entra workload identity {#migration-c}

This step starts when the workload moves to Azure, or gains a call to Graph or an Azure API, and only for what it reaches with OAuth. What it still reaches with Kerberos keeps its gMSA or dMSA until that resource changes. The scripted version is [Chapter 05](../../project-plans/developer-workbooks/non-person-identity/05-workload-identity-federation-and-managed-identities.md) for the identity and its credential, and [Chapter 07](../../project-plans/developer-workbooks/non-person-identity/07-least-privilege-for-service-principals.md) for its permissions.

Learn's order of preference for an app's credential: a managed identity whenever possible; an identity from a platform that manages its own credentials (federation) where the app doesn't run on Azure; otherwise a certificate from a trusted CA, kept in a vault; never a password credential (secret).[^sam-app-cred]

**Carry the tags and the name.** The Entra identity that replaces the account gets the account's tags, read from the AD description. Until a tenant check confirms custom security attributes in GCC ([WD-176](../../about/decision-register.md#wd-176)), they go in the service principal's `tags` (one `npi:<Key>=<Value>` string per key) and `notes` (the whole string); a managed identity's service principal can't be modified directly, so a user-assigned managed identity gets them as Azure resource tags, which aren't inherited from its resource group, and a system-assigned one as tags on the resource it belongs to. Once confirmed, they become custom security attributes in the `NonPersonIdentity` set. Name a user-assigned managed identity `id-<app>-<environment>-<region>-<###>`, the Cloud Adoption Framework's form, with the gMSA's `<app>` ([WD-175](../../about/decision-register.md#wd-175); [the tags and names](msa-request-pack.md#tags)). The request pack's checker writes both forms for each account when it's requested.

### C1. The workload moves to Azure: a user-assigned managed identity

Create the identity and read its service principal's object ID:[^sam-mi-cli]

```bash
az identity create --resource-group <resource-group> --name <identity-name> --location <location>
az identity show --resource-group <resource-group> --name <identity-name> --query principalId --output tsv
```

Grant it the narrowest Azure role at the narrowest scope:[^sam-mi-cli]

```bash
az role assignment create --assignee-object-id <principal-id> --assignee-principal-type ServicePrincipal --role "<role>" --scope <scope>
```

Assign the identity to the Azure resource that runs the workload, then change the application to acquire tokens with the Azure Identity library or MSAL, which needs no secret.[^sam-mi-overview] A user-assigned identity outlives its resources and must be deleted explicitly, so it needs an owner like any other identity ([Book 04, Chapter 05](../b04-access/05-applications-and-workload-identities.md#managed-identities)).

<!-- pair:begin fig-learn-create-user-assigned-managed-identity-portal (generated by scripts/portal_script_pairs.py from data/portal-script-pairs.yml) -->

::: {.panel-tabset group="portal-script"}

#### Portal

![The portal form behind az identity create: subscription, resource group, region and name. Image: Microsoft Learn, [Manage user-assigned managed identities using the Azure portal](https://learn.microsoft.com/entra/identity/managed-identities-azure-resources/how-manage-user-assigned-managed-identities), CC BY 4.0.](../../images/learn/identity-managed-identities-azure-resources-how-manage-user-assigned-managed-identities/create-user-assigned-managed-identity-portal.png){#fig-learn-create-user-assigned-managed-identity-portal fig-alt="Screenshot that shows the Create User Assigned Managed Identity pane in the Azure portal, signed in as admin@contoso.com. Tabs Basics, Tags, Review + create, with Basics selected. Project details: Subscription Visual Studio Enterprise Subscription; Resource group empty, with a Create new link. Instance details: Region Central US; Name empty. Buttons at the bottom: Review + create, Previous (disabled), Next : Tags."}

#### PowerShell 7

```powershell
./Invoke-NpiFederation.ps1 -Cloud gcc -PlanPath out/federation/plan.json -ApprovedSha256 $sha -FixturePath tests/fixtures/ch05/tenant.json -OutputPath out/federation-apply -Apply
./Invoke-NpiFederation.ps1 -Cloud gcc -PlanPath out/federation/plan.json -ApprovedSha256 ('0' * 64) -FixturePath tests/fixtures/ch05/tenant.json -OutputPath out/federation-x
```

![What it prints, run on the kit's fixtures](../../project-plans/developer-workbooks/non-person-identity/captures/05-8.png){.lightbox fig-alt="Terminal window showing ./Invoke-NpiFederation.ps1 -Cloud gcc -PlanPath out/federation/plan.json -App… and what it printed"}

From Lab 1 of [Chapter 05 — Workload Identity Federation and Managed Identities](../../project-plans/developer-workbooks/non-person-identity/05-workload-identity-federation-and-managed-identities.md), run on the kit's fixtures ([the same output as text](https://github.com/WhalerMike/modernization-workbook/blob/main/data/kit-captures/npi/05-8.txt)); the lab's earlier steps come first.

**Evidence this step supports:** NIST SP 800-53 Rev. 5 IA-5, IA-9, AC-2(3); FedRAMP 20x KSIs KSI-IAM-SNU (step `S1.3` in [requirements-ch11.json](https://github.com/WhalerMike/modernization-workbook/blob/main/examples/non-person-identity/config/requirements-ch11.json)).

:::

<!-- pair:end -->

### C2. The workload stays on an Arc-enabled server: its system-assigned identity {#sam-c2}

Every Arc-enabled server has a system-assigned managed identity with the server's name.[^sam-arc-identity] Only local Administrators and members of the *Hybrid agent extension applications* group can request its tokens; to let a service that runs as a gMSA use it, add the gMSA to that group on the host (as [Book 10, Appendix B](../b10-cloud-boundary/appendix-b-platform-host-interfaces.md) does):[^sam-arc-identity]

```powershell
Add-LocalGroupMember -Group 'Hybrid agent extension applications' -Member '<DOMAIN>\<gmsa-name>$'
```

Grant a Microsoft Graph application permission to the Arc identity, as Learn's SQL Server enabled by Azure Arc page does (a Privileged Role Administrator signs in):[^sam-arc-graph]

```powershell
Connect-MgGraph -TenantId <tenant-id> -Scopes 'AppRoleAssignment.ReadWrite.All','Application.Read.All'
$graphSP = Get-MgServicePrincipal -Filter "appId eq '00000003-0000-0000-c000-000000000000'"
$mi = Get-MgServicePrincipal -Filter "displayName eq '<arc-server>'"
$appRole = $graphSP.AppRoles | Where-Object { $_.Value -eq '<graph-permission>' -and $_.AllowedMemberTypes -contains 'Application' }
New-MgServicePrincipalAppRoleAssignment -ServicePrincipalId $mi.Id -PrincipalId $mi.Id -ResourceId $graphSP.Id -AppRoleId $appRole.Id
```

For an Azure role, use C1's `az role assignment create` with `$mi.Id` as `<principal-id>`. If the identity's credential is suspected compromised, disconnect and reconnect the agent, which removes the Arc resource and its identity and creates new ones.[^sam-arc-identity]

### C3. The workload stays on a host with no Arc agent: an app registration with a certificate {#sam-c3}

Create the app and its service principal, then add the certificate's public key; the private key stays on the host or in Azure Key Vault:[^sam-az-ad] [^sam-app-cert]

```bash
az ad app create --display-name "<app-name>" --sign-in-audience AzureADMyOrg --query appId --output tsv
az ad sp create --id <app-id>
az ad app credential reset --id <app-id> --cert @<cert-file> --append
```

Give it two named owners and record its sponsor and `serviceManagementReference` ([Non-Person Identity guide, Step 1f](non-person-identity-implementation.md#step-1-inventory-every-non-person-identity)); an owner can add a credential and act as the app ([Book 04, Chapter 05](../b04-access/05-applications-and-workload-identities.md#ownership)). Grant Graph application permissions with C2's `New-MgServicePrincipalAppRoleAssignment`, using the app's service principal, and only what the workload calls ([Chapter 07](../../project-plans/developer-workbooks/non-person-identity/07-least-privilege-for-service-principals.md)). In production, Learn says to use a certificate from a well-known certificate authority and to manage it in Azure Key Vault.[^sam-app-cert]

<!-- pair:begin fig-learn-add-client-certificate (generated by scripts/portal_script_pairs.py from data/portal-script-pairs.yml) -->

::: {.panel-tabset group="portal-script"}

#### Portal

![Where the certificate's public key lands on the app registration: Certificates & secrets, Certificates tab. Image: Microsoft Learn, [Add and manage app credentials in Microsoft Entra ID](https://learn.microsoft.com/entra/identity-platform/how-to-add-credentials), CC BY 4.0.](../../images/learn/entra-identity-platform-how-to-add-credentials/add-client-certificate.png){#fig-learn-add-client-certificate fig-alt="Screenshot of the Microsoft Entra admin center, showing the Certificates tab in the Certificates and secrets pane in an app registration. Left navigation: Identity, Applications, App registrations (outlined in red). Breadcrumb Home, App registrations, Contoso-app; page title Contoso-app | Certificates & secrets, with Certificates & secrets outlined in the app's Manage menu. Text recommends a certificate instead of a client secret for higher assurance. Tabs: Certificates (0), outlined, Client secrets (0), Federated credentials (0). Upload certificate button outlined; empty table with Thumbprint, Description, Start date, Expires and Certificate ID columns and the note No certificates have been added for this application. Right pane Upload certificate: a file picker for a .cer, .pem or .crt public key, a Description box, and Add (outlined) and Cancel buttons."}

#### PowerShell 7

*Related script.* The script attaches a new certificate to the app registration during a rotation, from Key Vault, once the plan is approved by its hash; the screen shows a first upload.

```powershell
$sha = (Get-FileHash out/rotation/rotation-plan.json -Algorithm SHA256).Hash.ToLower()
./Invoke-NpiCredentialAction.ps1 -Cloud gcc -PlanPath out/rotation/rotation-plan.json -ApprovedSha256 $sha -FixturePath tests/fixtures/ch04/tenant.json -OutputPath out/rotation-dryrun
./Invoke-NpiCredentialAction.ps1 -Cloud gcc -PlanPath out/rotation/rotation-plan.json -ApprovedSha256 $sha -FixturePath tests/fixtures/ch04/tenant.json -OutputPath out/rotation-apply -Apply
```

![What it prints, run on the kit's fixtures](../../project-plans/developer-workbooks/non-person-identity/captures/04-9.png){.lightbox fig-alt="Terminal window showing $sha = (Get-FileHash out/rotation/rotation-plan.json -Algorithm SHA256).Hash.… and what it printed"}

From Lab 1 of [Chapter 04 — App Management Policies and Certificate Rotation](../../project-plans/developer-workbooks/non-person-identity/04-app-management-policies-and-certificate-rotation.md), run on the kit's fixtures ([the same output as text](https://github.com/WhalerMike/modernization-workbook/blob/main/data/kit-captures/npi/04-9.txt)); the lab's earlier steps come first.

:::

<!-- pair:end -->

### C4. CI/CD and other clouds: workload identity federation

Create a federated credential on the app registration, or on a user-assigned identity, that trusts the platform's issuer for one subject, with Learn's CLI:[^sam-wif-create]

![How workload identity federation works: the workload trades its platform's token for an Entra token, with no secret stored. Image: Microsoft Learn, [Workload Identity Federation](https://learn.microsoft.com/entra/workload-id/workload-identity-federation), CC BY 4.0.](../../images/learn/entra-workload-id-workload-identity-federation/workflow.svg){#fig-learn-workflow fig-alt="Diagram showing an external token exchanged for an access token and accessing Azure. Five vertical lanes, left to right: External workload; External identity provider; Azure Active Directory app registration or user-assigned managed identity with federated credential; OIDC issuer URL on external IdP; Azure Active Directory protected resources. Numbered arrows: 1, the workload requests a token from the external identity provider; 2, the provider issues a token; 3, the workload sends the external token to the app registration or managed identity and requests an access token; 4, Entra checks the trust relationship against the OIDC issuer URL and validates the external token; 5, Entra issues an access token to the workload; 6, the workload accesses the protected resources. The diagram uses the product's former name, Azure Active Directory."}

```bash
az ad app federated-credential create --id <app-id> --parameters credential.json
```

`credential.json` holds the `name`, `issuer`, `subject`, `description` and `audiences` (`api://AzureADTokenExchange`). Issuer, subject and audience must match the platform's token exactly and case-sensitively, and a wrong subject is accepted when it's created and fails only at token exchange; Chapter 05 checks each one and tests a real exchange.

<!-- pair:begin fig-learn-add-credential (generated by scripts/portal_script_pairs.py from data/portal-script-pairs.yml) -->

::: {.panel-tabset group="portal-script"}

#### Portal

![The same federated credential in the admin center: the issuer and subject are the fields that must match the platform's token exactly. Image: Microsoft Learn, [Create a trust relationship between an app and an external identity provider](https://learn.microsoft.com/entra/workload-id/workload-identity-federation-create-trust), CC BY 4.0.](../../images/learn/entra-workload-id-workload-identity-federation-create-trust/add-credential.png){#fig-learn-add-credential fig-alt="Screenshot of the Add a credential window, showing sample values. Intro text says the credential lets other identities impersonate the application through a trust with an external OpenID Connect provider. Federated credential scenario: GitHub Actions deploying Azure resources. Under Connect your GitHub account: Issuer https://token.actions.githubusercontent.com (greyed, with Edit (optional)); Organization octo-org; Repository octo-repo; Entity type Environment; GitHub environment name Production; Subject identifier repo:octo-org/octo-repo:environment:Production, greyed, generated from the values above, with Edit (optional). Under Credential details: Name TestFederatedCredential; Description empty, limit of 600 characters. Add and Cancel buttons at the bottom. The scenario, the four GitHub values, the name and Add are outlined in red."}

#### PowerShell 7

```powershell
./Invoke-NpiFederation.ps1 -Cloud gcc -PlanPath out/federation/plan.json -ApprovedSha256 $sha -FixturePath tests/fixtures/ch05/tenant.json -OutputPath out/federation-apply -Apply
./Invoke-NpiFederation.ps1 -Cloud gcc -PlanPath out/federation/plan.json -ApprovedSha256 ('0' * 64) -FixturePath tests/fixtures/ch05/tenant.json -OutputPath out/federation-x
```

![What it prints, run on the kit's fixtures](../../project-plans/developer-workbooks/non-person-identity/captures/05-8.png){.lightbox fig-alt="Terminal window showing ./Invoke-NpiFederation.ps1 -Cloud gcc -PlanPath out/federation/plan.json -App… and what it printed"}

From Lab 1 of [Chapter 05 — Workload Identity Federation and Managed Identities](../../project-plans/developer-workbooks/non-person-identity/05-workload-identity-federation-and-managed-identities.md), run on the kit's fixtures ([the same output as text](https://github.com/WhalerMike/modernization-workbook/blob/main/data/kit-captures/npi/05-8.txt)); the lab's earlier steps come first.

**Evidence this step supports:** NIST SP 800-53 Rev. 5 IA-5, IA-9, AC-2(3); FedRAMP 20x KSIs KSI-IAM-SNU (step `S1.3` in [requirements-ch11.json](https://github.com/WhalerMike/modernization-workbook/blob/main/examples/non-person-identity/config/requirements-ch11.json)).

:::

<!-- pair:end -->

### C5. Retire the on-premises account

When the cloud identity has carried production traffic for the 30-day parallel run, retire whatever on-premises identity the cloud path replaced: disable it (A7), or, for a gMSA the workload no longer needs, record its retirement in Chapter 06's reconciliation (`MovesToWorkloadIdentity`) and a person removes it from its hosts with Learn's `Uninstall-ADServiceAccount -Identity <gmsa-name>` before the decommission process deletes it.[^sam-gmsa-manage] Chapter 06's code never uninstalls or deletes; those are the person-run steps of [the standard](#msa-standard-steps)'s S10. What still needs Kerberos stays, on the island list.

**What can't move.** Learn has no Entra identity that a service can use for Kerberos or NTLM to an on-premises resource; a workload that authenticates that way to a file share, a SQL Server login mapped to a Windows account, or a Kerberos-only application keeps its gMSA or dMSA until that resource changes ([Book 06, Chapter 09](../b06-data-platform/09-what-arc-provides-to-sql-server.md#the-managed-identity-and-the-service-account)). Those accounts carry an end date and, where they hold SPNs, an SPN owner on Chapter 06's island list.

**Rollback (C).** Switch the application's configuration back to the on-premises identity, which stays enabled through the parallel run; remove the new identity's role assignments and Graph grants from the export taken before the change.

## Sending mail from a gMSA workload {#mail-from-gmsa}

A gMSA has no mailbox, and no password an SMTP client could type, so a workload that sent mail as a user account needs another way to send once it runs as a gMSA *(inference: a gMSA is an `msDS-GroupManagedServiceAccount` object, not a mailbox user)*. Learn shows the pattern in its own products: when Microsoft Identity Manager's services run as managed accounts, its setup asks for a different account for Exchange, because the LogonUser function doesn't work for managed accounts.[^sam-mim-gmsa] Basic-authentication SMTP AUTH to Exchange Online isn't an option either: Learn says client SMTP submission with Basic authentication is scheduled for deprecation and isn't compatible with security defaults, and it recommends High Volume Email, Azure Communication Services Email or an on-premises relay instead.[^sam-mfd] The program's [no-secrets rule](#rules) rules out a stored mailbox password in any case.

Choose by where the mail server is:

| Where the mail goes | Path | What authenticates | Step |
|---|---|---|---|
| Exchange Server on premises | A receive connector that offers Integrated Windows authentication (Kerberos), with Send As on a shared mailbox | The gMSA itself | [M1](#sam-m1) |
| Exchange Server on premises, from a client that can't authenticate | IP-restricted anonymous internal relay | Nothing: the hosts' IP addresses | [M2](#sam-m2) |
| Exchange Online | Microsoft Graph `sendMail`, app-only, scoped to one mailbox with RBAC for Applications | An app registration with a certificate ([C3](#sam-c3)), or on an Arc-enabled host the Arc managed identity ([C2](#sam-c2)) | [M3](#sam-m3) |
| Learn's other options | High Volume Email (internal recipients only), Azure Communication Services Email, or hybrid relay through the on-premises servers | An HVE account, an ACS resource, or M1 or M2 | [M4](#sam-m4) |

: Sending mail from a gMSA workload {.striped .hover}

**GCC availability**, as Learn states it (read November 11, 2026):

| Option | Commercial | GCC |
|---|---|---|
| Graph `sendMail`[^sam-sendmail] | Yes (global service) | Yes (global service, `graph.microsoft.com`) |
| RBAC for Applications in Exchange Online[^sam-app-rbac] | Yes | Not yet specified |
| SMTP relay support in Exchange Online[^sam-exo-gov] | Yes | Yes |
| High Volume Email[^sam-hve] | Yes (Microsoft 365 Worldwide) | Not listed: Learn names Worldwide only; other clouds "under evaluation" |
| Azure Communication Services Email | Yes, SDK and SMTP (commercial Azure) | Yes, in commercial Azure |

: Mail options by cloud {.striped .hover}

RBAC for Applications is the mailbox-scoping step of M3; where the cloud's availability is unconfirmed, test `Test-ServicePrincipalAuthorization` in that tenant before relying on it, and don't fall back to an unscoped `Mail.Send` grant *(risk-based recommended: the workbook's recommendation, because an unscoped grant can send as any user)*.

### M1. On-premises Exchange: Kerberos and Send As {#sam-m1}

Exchange Server's receive connectors offer Integrated Windows authentication (`Integrated`, NTLM and Kerberos) as an authentication mechanism, and the Client usage type includes it.[^sam-rc] A dedicated connector bound to the workload's hosts keeps the change away from the default connectors. In the Exchange Management Shell, with Learn's custom-connector syntax:[^sam-rc-custom]

```powershell
New-ReceiveConnector -Name "<connector-name>" -TransportRole FrontendTransport -Custom -Bindings <exchange-server-ip>:587 -RemoteIPRanges <host-ips> -AuthMechanism Tls,Integrated -PermissionGroups ExchangeUsers
Get-ReceiveConnector -Identity "<connector-name>" | Format-List Enabled,TransportRole,Bindings,RemoteIPRanges,AuthMechanism,PermissionGroups
```

**Expected:** `AuthMechanism` `Tls, Integrated`, `PermissionGroups` `ExchangeUsers`, and only the workload's hosts in `RemoteIPRanges`.

Send from a shared mailbox, never a person's. Exchange needs Send As to send from another mailbox,[^sam-sendas-ts] granted with Learn's command and read back:[^sam-sendas]

```powershell
Add-ADPermission -Identity "<shared-mailbox>" -User "<DOMAIN>\<gmsa-name>$" -AccessRights ExtendedRight -ExtendedRights "Send As"
Get-ADPermission -Identity "<shared-mailbox>" | where {$_.ExtendedRights -like 'Send*'} | Format-Table -Auto User,Deny,ExtendedRights
```

**Expected:** `<DOMAIN>\<gmsa-name>$` listed with `Send-As`, `Deny` `False`. Point the application's SMTP settings at `<exchange-server-ip>`, port 587, with STARTTLS and the process's own Windows credentials, and `<shared-mailbox>`'s address as the sender. Whether the application's mail library can authenticate with the process's credentials is the application's; check it with its vendor before the switch ([What couldn't be verified](#what-couldnt-be-verified)).

**Rollback (M1).** `Remove-ADPermission -Identity "<shared-mailbox>" -User "<DOMAIN>\<gmsa-name>$" -ExtendedRights "Send As"` and `Remove-ReceiveConnector -Identity "<connector-name>"`, then the application's previous mail settings.

### M2. On-premises Exchange: anonymous internal relay {#sam-m2}

For a workload whose mail client can't authenticate, Learn's pattern is a dedicated Front End Transport connector that accepts anonymous relay only from listed IP addresses, never the default connectors and never open relay.[^sam-relay] Learn gives two ways to grant the permissions; this guide uses the anonymous one, which grants the minimum *(risk-based recommended: the externally secured method treats the hosts as fully trusted internal senders and bypasses antispam)*:[^sam-relay]

```powershell
New-ReceiveConnector -Name "<connector-name>" -TransportRole FrontendTransport -Custom -Bindings <exchange-server-ip>:25 -RemoteIpRanges <host-ips>
Set-ReceiveConnector "<connector-name>" -PermissionGroups AnonymousUsers
Get-ReceiveConnector "<connector-name>" | Add-ADPermission -User "NT AUTHORITY\ANONYMOUS LOGON" -ExtendedRights "Ms-Exch-SMTP-Accept-Any-Recipient"
Get-ADPermission "<connector-name>" -User "NT AUTHORITY\ANONYMOUS LOGON" | where {($_.Deny -eq $false) -and ($_.IsInherited -eq $false)} | Format-Table User,ExtendedRights
```

**Expected:** only the workload's hosts in `RemoteIpRanges`, and `ANONYMOUS LOGON` holding `Ms-Exch-SMTP-Accept-Any-Recipient`. The relay identifies nothing but an IP address, so it is the weakest path here; record each host's address in the identity's record and review the connector's range with the identity *(design guidance)*. Of the two relay methods, the workbook recommends this IP-restricted anonymous relay for a gMSA workload ([WD-150](../../about/decision-register.md#wd-150)).

**Rollback (M2).** `Remove-ReceiveConnector -Identity "<connector-name>"`.

### M3. Exchange Online: Graph sendMail scoped to one mailbox {#sam-m3}

A gMSA can't sign in to Exchange Online, so the workload sends as a Microsoft Entra workload identity: the app registration with a certificate from [C3](#sam-c3), or on an Arc-enabled host the Arc managed identity from [C2](#sam-c2). Graph `sendMail` sends a message from a mailbox and needs the `Mail.Send` application permission.[^sam-sendmail] RBAC for Applications in Exchange Online grants that permission with a resource scope, so the identity can send only as the mailboxes in scope; it replaces Application Access Policies.[^sam-app-rbac]

Don't consent `Mail.Send` to the identity in Microsoft Entra ID. Learn says the two grants are a union, so an unscoped Entra grant beside a scoped Exchange grant leaves no effective scoping.[^sam-app-rbac] Read the identity's service principal (as a Global Reader or Application Administrator in Microsoft Graph PowerShell):

```powershell
Connect-MgGraph -TenantId <tenant-id> -Scopes 'Application.Read.All'
$sp = Get-MgServicePrincipal -Filter "appId eq '<app-id>'"
$sp | Select-Object DisplayName, AppId, Id
Get-MgServicePrincipalAppRoleAssignment -ServicePrincipalId $sp.Id | Select-Object ResourceDisplayName, AppRoleId
```

**Expected:** no Microsoft Graph app role assignment for `Mail.Send`. For the Arc identity, use `-Filter "displayName eq '<arc-server>'"`; its `AppId` and `Id` go in the commands below.

Then, as a member of Organization Management in Exchange Online (Learn's requirement, with Exchange Administrator in Entra ID), scope the grant to a mail-enabled security group that holds only the sending shared mailbox; Learn's scope filter is `MemberOfGroup` with the group's distinguished name, and nested members are out of scope:[^sam-app-rbac]

```powershell
Connect-ExchangeOnline
New-DistributionGroup -Name "<scope-group>" -Type Security -Members "<shared-mailbox>"
Get-Group -Identity "<scope-group>" | Format-List Name,DistinguishedName
New-ServicePrincipal -AppId <app-id> -ObjectId <sp-object-id> -DisplayName "<app-name>"
New-ManagementScope -Name "<scope-name>" -RecipientRestrictionFilter "MemberOfGroup -eq '<scope-group-dn>'"
New-ManagementRoleAssignment -App <sp-object-id> -Role "Application Mail.Send" -CustomResourceScope "<scope-name>"
Test-ServicePrincipalAuthorization -Identity <sp-object-id> -Resource <shared-mailbox>
Test-ServicePrincipalAuthorization -Identity <sp-object-id> -Resource <other-mailbox>
```

GCC needs no `-ExchangeEnvironmentName` on `Connect-ExchangeOnline`.[^sam-exo-connect] `<sp-object-id>` is the `Id` from the read above; Learn warns not to take the IDs from the App registrations page.[^sam-app-rbac]

**Expected:** `Application Mail.Send` with `InScope` `True` for `<shared-mailbox>` and `False` for `<other-mailbox>`. A change can take 30 minutes to 2 hours to reach a running app, though the test cmdlet bypasses that cache.[^sam-app-rbac]

Send, on the host, as the app with its certificate in the machine's store (Learn's `Send-MgUserMail` sample, sending as the shared mailbox):[^sam-sendmail] [^sam-mg-connect]

```powershell
Connect-MgGraph -ClientId <app-id> -TenantId <tenant-id> -CertificateThumbprint <thumbprint>
$params = @{
  message = @{
    subject = "<subject>"
    body = @{ contentType = "Text"; content = "<body>" }
    toRecipients = @( @{ emailAddress = @{ address = "<recipient>" } } )
  }
  saveToSentItems = "false"
}
Send-MgUserMail -UserId <shared-mailbox> -BodyParameter $params
```

**Expected:** no error; Graph returns `202 Accepted`, which means accepted, not delivered, so confirm the message in the recipient's mailbox or in message trace.[^sam-sendmail] The same call with `-UserId <other-mailbox>` must fail.

On an Arc-enabled host, the workload gets its Graph token from the Arc agent's local endpoint as C2 describes (only local Administrators and the *Hybrid agent extension applications* group can request it) and calls `POST /users/<shared-mailbox>/sendMail` with the same body; no certificate is involved.[^sam-arc-identity]

**Rollback (M3).** `Remove-ManagementRoleAssignment` on the assignment `Get-ManagementRoleAssignment -RoleAssignee <sp-object-id>` lists, then `Remove-ManagementScope -Identity "<scope-name>"`; the app stays, with nothing to send as.

### M4. Learn's other options {#sam-m4}

- **High Volume Email** sends from dedicated HVE accounts to internal recipients only, at most 50 recipients a message, with OAuth recommended; Learn lists it for Microsoft 365 Worldwide only.[^sam-hve] It doesn't serve a GCC tenant today.
- **Azure Communication Services Email** sends to internal and external recipients from a verified domain.[^sam-mfd] It brings its own resource, connection and identity to govern, and it sends from outside Exchange Online, so its mail isn't in the tenant's message trace.
- **Hybrid relay.** A workload that keeps sending to the on-premises servers (M1 or M2) reaches Exchange Online mailboxes through the hybrid mail flow while the on-premises servers remain; when they retire, the workload moves to M3.

## Special cases Learn documents {#special-cases}

| Case | What Learn says | What it means here |
|---|---|---|
| Kerberos delegation on a gMSA | The *Delegation* tab doesn't appear for managed service accounts; set `userAccountControl` and `msDS-AllowedToDelegateTo` with `Set-ADAccountControl` and `Set-ADServiceAccount`, never both delegation flags together[^sam-kcd] | Constrained delegation only; unconstrained delegation is a finding, and it stops working on a dMSA |
| Windows containers | A container can't be domain-joined but can run as a gMSA through a credential spec (`New-CredentialSpec`); create separate gMSAs for development, test and production; the gMSA's name becomes the container's name on the network; containers register no SPNs, so add at least a host SPN; a non-domain-joined host retrieves the password through a `ccg.exe` plug-in and a standard user account kept in a secret store[^sam-containers] | The non-domain-joined pattern brings back a stored password, for the portable user account; the program allows gMSA containers only on domain-joined hosts ([WD-154](../../about/decision-register.md#wd-154), and the decision below) |
| Microsoft Entra Domain Services | Create gMSAs in a custom OU, not *AADDC Users* or *AADDC Computers*; the KDS root key is pre-created and you can't create or view one[^sam-aadds] | Skip A2; use `New-ADServiceAccount -Path` with the custom OU, from the managed domain's management VM |
| Microsoft Entra Cloud Sync agent | The agent runs as a gMSA, `provAgentgMSA$` by default, or a custom gMSA with listed permissions; Domain or Enterprise Admin credentials create it once; the forest schema must be Windows Server 2012 or later; `Set-AADCloudSyncRestrictedPermissions` hardens the account's own permissions[^sam-cloudsync] [^sam-cloudsync-cmdlets] | A gMSA the program keeps until AD retires; on Chapter 06's island list with the sync servers ([Book 03, Chapter 05](../b03-hr-identity/05-the-provisioning-pipeline.md)) |
| Microsoft Entra Connect Sync | The sync service runs as a virtual service account by default; a gMSA is recommended with a remote SQL Server; the account can be set only at first installation[^sam-connect] | Choose the gMSA at installation if SQL Server is remote; changing it later means reinstalling |
| SQL Server | gMSAs for standalone instances from SQL Server 2014, and for failover cluster instances and availability groups from SQL Server 2016; Learn's quick validation checklist reads `sc.exe qc`, `Get-ADServiceAccount`, `Test-ADServiceAccount` and `sc.exe qmanagedaccount`[^sam-sql-accounts] [^sam-sql-gmsa] | SQL Server accounts go to the Data Platform plan (Chapter 06's NPI-KRB-09); [Book 06](../b06-data-platform/09-what-arc-provides-to-sql-server.md) covers the engine's Entra identity |
| AD FS | A gMSA is supported for the farm; it must live in the default `CN=Managed Service Accounts` container; `HOST/<adfs_service_name>` must be registered on it[^sam-adfs] | AD FS retires with the program's federation exit; its gMSA is on the island list until then |
| Failover clusters | Don't support gMSAs, but services on the Cluster service can use a gMSA or sMSA if they're a Windows service, an app pool or a scheduled task[^sam-gmsa-manage] | Learn's one named exception to "use a gMSA" |

: Special cases {.striped .hover}

## Federal requirements and evidence {#evidence}

The mapping reuses the Non-Person Identity guide's [Evidence](non-person-identity-implementation.md#evidence) table and Chapter 06's verified rows; where those govern, they govern. The controls are in the NIST SP 800-53 Rev. 5 Moderate baseline except IA-9, which is in no baseline and is tailored in.

| Step | What the evidence shows | Requirement it supports | KSI it aligns to | Evidence the ISSO keeps |
|---|---|---|---|---|
| A1 Inventory | Each service account, its SPNs, delegation, groups and hosts, joined to a record with two owners and a sponsor | AC-2 Account Management; CM-8 System Component Inventory | KSI-IAM-SNU; KSI-PIY-GIV | Chapter 01's register and Chapter 02's ownership run, or the A1 output for a single account |
| Decision | Each account's reviewed disposition | AC-2; IA-5 Authenticator Management | KSI-IAM-SNU | Chapter 03's `decisions.json` and its manifest |
| A2 KDS root key | One key, usable for at least 10 hours before the first gMSA | IA-5 | KSI-IAM-SNU | Event 4004, `Test-KdsRootKey` `True`, and the key's start time (Chapter 06's NPI-KRB-01) |
| A3, B1 Create | The account was created on a plan approved in SailPoint and recorded in ServiceNow, by the pipeline for a gMSA and by a Domain Admin for a dMSA ([WD-163](../../about/decision-register.md#wd-163)), with AES, a forest-unique name and reviewed retrievers | AC-6 Least Privilege; IA-5; CM-3 Configuration Change Control | KSI-IAM-ELP; KSI-IAM-SNU; KSI-CMT-LMC | The approved plan and the apply run's manifest (Chapter 06); `Get-ADServiceAccount` output |
| A4 Install and test | Only the reviewed hosts can retrieve the password | AC-6 | KSI-IAM-ELP | `Test-ADServiceAccount` `True` per host; `password-retrievers.json` (NPI-KRB-03) |
| A5 Switch | The workload runs as the managed account; each SPN has one owner; no privileged group | IA-5; AC-6(5) Privileged Accounts | KSI-IAM-SNU; KSI-IAM-JIT | `sc.exe qc` and `qmanagedaccount`; `setspn -L`; NPI-KRB-08 clear |
| A6, B3 Parallel run and complete | 30 days, then the old account disabled; for a dMSA, its SPNs moved | AC-2(3) Disable Accounts; IA-5 | KSI-IAM-AAM; KSI-IAM-SNU | `HostChangedOn` or `MigrationStartedOn`; the disable or complete in the apply manifest; `Get-ADUser` after it |
| C1 to C4 Cloud identity | The workload authenticates as itself with no secret, with scoped permissions | IA-9 Service Identification and Authentication (tailored in); IA-5; AC-6 | None for IA-9 (no indicator lists it); KSI-IAM-SNU; KSI-IAM-ELP | Chapter 05's plan and apply manifests; Graph grants and role assignments; the service principal sign-in log |
| A7, C5 Retire | The old identity is disabled, then deleted only through the decommission process; an account superseded by a dMSA stays disabled and isn't deleted | AC-2; AC-2(3) | KSI-IAM-SNU; KSI-IAM-AAM | The decommission ticket; Chapter 06's `reconciliation.json` |
| Island | Every account that stays on Kerberos has an end date and, where it has SPNs, an owner | CM-8; AC-2 | KSI-PIY-GIV; KSI-IAM-SNU | Chapter 06's `island-list.csv` |
| M1 to M4 Mail | The workload sends as one shared mailbox, through a connector limited to its hosts or a grant scoped to that mailbox, with no stored password | AC-6; IA-5; IA-9 (tailored in) | KSI-IAM-ELP; KSI-IAM-SNU | `Get-ReceiveConnector` and `Get-ADPermission` output (M1, M2); `Get-ManagementRoleAssignment` and both `Test-ServicePrincipalAuthorization` results (M3); the test message's trace; the service principal sign-in log |

: Federal requirements and KSIs, by step {.striped .hover}

KSIs are FedRAMP 20x indicators for cloud service providers. The KSI column names the indicators whose related controls, as FedRAMP lists them, include the row's control or one of its enhancements; which evidence supports which indicator is the program's mapping (design guidance), as in the Non-Person Identity guide. The agency authorizes its own system and lines this evidence up with what its providers report against KSIs; it doesn't report KSIs itself ([Book 00, Appendix B](../b00-orientation/appendix-b-engagement-archetype.md)).

**Evidence checklist** <!-- Book 00, Appendix D -->

- [ ] **Configuration:** `Get-ADServiceAccount` output for each new gMSA or dMSA; Chapter 06's approved plans and apply manifests; Chapter 05's plans for cloud identities; for mail, the connector, Send As and RBAC for Applications reads (M1 to M3)
- [ ] **Operational:** the old account's logons stopping on the domain controllers during the 30 days (A6); Kerberos events 307 to 309 (B2); the service principal sign-in log (C, M3); message trace for the test message
- [ ] **Test:** `Test-ADServiceAccount` `True` per host (A4); `sc.exe qmanagedaccount` `TRUE` and the end-to-end application test (A5, A6); both `Test-ServicePrincipalAuthorization` results and the refused send as `<other-mailbox>` (M3); each with date and tester
- [ ] **Exception:** Chapter 06's island list with end dates and SPN owners; `KeepKerberos` dispositions with the authorizing official's acceptance; any anonymous relay range (M2) with its owner
- [ ] **Assessor-ready artifact:** the Non-Person Identity guide's [evidence](non-person-identity-implementation.md#evidence) package with this account's rows, and a closure-chain entry for any assessment finding ([Book 11, Chapter 10](../b11-zero-trust/10-evidence-not-verdicts.md#the-closure-chain))

## Control states, change safety and assessment mapping {#sam-control-states}

The workbook's implementation conventions ([Book 00, Appendix D](../b00-orientation/appendix-d-control-states-and-evidence.md)) applied to the migrations. Each row points to the step that already holds it.

**Control states.** <!-- Book 00, Appendix D: Designed, Configured, Enforced, Evidenced, Operated -->

| State | This page | Evidence |
|---|---|---|
| Designed | [The decision path](#decision-path) and the account's Chapter 03 disposition | `decisions.json` and its manifest; the owners and sponsor on the record |
| Configured | A3, B1, C1 to C4 and M1 to M3: the new identity exists with its retrievers, role or grant | `Get-ADServiceAccount` output; Chapter 05 and 06 apply manifests; the RBAC for Applications assignment |
| Enforced | A5 (the workload runs as the gMSA), B3 (migration completed), A7 and C5 (the old identity disabled) | `sc.exe qmanagedaccount` `TRUE`; `Get-ADUser` showing `Enabled` `False`; `msDS-DelegatedMSAState` `2` |
| Evidenced | A4, A6 and M3's tests | `Test-ADServiceAccount` per host; the end-to-end test; `Test-ServicePrincipalAuthorization`; the test message |
| Operated | The track's lifecycle ([Non-Person Identity guide, Step 6](non-person-identity-implementation.md#step-6-run-the-lifecycle)) and Chapter 06's reconciliation and island list | Owner reviews; reconciliation runs; island list end dates |

A finding this page addresses is ready for closure when every applicable state has evidence; the authorizing official or assessor decides.

**How-template coverage.** <!-- Book 00, Appendix D: How-section template -->

| Subsection | Where this guide covers it |
|---|---|
| Prerequisites | A2 (KDS root key), Migration B's limits, Migration C's order of preference, the [mail availability table](#mail-from-gmsa) |
| Pilot | The first account on each path runs in the test domain, then one low-risk production workload before a wave *(design guidance, from [the program's rules](#rules): hand runs only in a test domain, or for a request SailPoint approved, under its ServiceNow change record)* |
| Report-only or audit phase | The 30-day parallel run (A6) with the old account enabled; a dMSA in state `1` (B2); for mail, `Test-ServicePrincipalAuthorization` before any send (M3) |
| Enforcement | A5 in one change window; B3's completion; A7's disable |
| Rollback | Rollback (A), (B), (C) and (M1) to (M3) |
| Exclusions | `Keep` and `KeepKerberos` dispositions on the island list; emergency access: not applicable, because no step restricts interactive sign-in, and the cloud-only emergency accounts are never in a service-account wave |
| Telemetry | The old account's domain controller logons (A6); Kerberos events 307 to 309 (B2); Event 4004 (A2); the service principal sign-in log (C, M3); message trace (M) |
| Evidence | [Federal requirements and evidence](#evidence), ending in the evidence checklist |
| Day-two ownership | The two named owners and the sponsor ([the rules](#rules)); the lifecycle in the Non-Person Identity guide's Step 6; [Book 15](../b15-day2-operations/index.md) for the support path |

: Where each How subsection lives {.striped .hover}

**Change safety** <!-- Book 00, Appendix D -->

| Ring | Scope | Exit criteria |
|---|---|---|
| 0 | The test domain and test tenant | Each path's commands run clean; Chapter 06's Lab 2 |
| 1 | One low-risk production workload per path | A clean 30-day parallel run; the end-to-end test passes |
| 2 | Waves by application owner | Every workload in the wave switched and verified; no old-account logons for 30 days |
| 3 | The remainder, and the island list's end dates | Every account dispositioned; the island list reviewed |

- **Emergency access:** not applicable; no step blocks or restricts an interactive sign-in.
- **Change window:** A5's switch, B3's completion and M1 to M3's grants each run for a request SailPoint approved, under its ServiceNow change record ([the rules](#rules)), with the application owner on hand to run the end-to-end test.
- **Backout triggers:** set before the change *(the workbook's recommendation, [WD-150](../../about/decision-register.md#wd-150), so each change has a way back when something fails)*: the service fails to start or the application's test fails; Kerberos errors to the service after the SPN move; the old account still logging on from a host not on the record; a send refused for `<shared-mailbox>` or allowed for `<other-mailbox>`.
- **Post-change validation:** A4 and A6's tests on every host after each ring; M3's two authorization tests and the test message.

::: {.callout-note appearance="simple"}
## Assessment mapping
- **Microsoft Zero Trust pillar:** Identity (workload identities)
- **CISA ZTMM pillar:** Identity; Applications and Workloads
- **Depends on:** Infrastructure (the Arc agent for C2, [Arc track guide](arc-track-implementation.md)); the credential rules and least privilege of the [Non-Person Identity guide](non-person-identity-implementation.md#step-3-set-the-credential-rules); privileged groups kept out ([privileged access guide](privileged-access-implementation.md))
- **Attack chain interrupted:** Credential Access (Kerberoasting of service account passwords, passwords kept in configuration files), Persistence and Lateral Movement (a long-lived password usable from any host)
:::

## Dangers and how to avoid them {#dangers}

| Danger | What happens | The guard |
|---|---|---|
| A gMSA created before the KDS root key replicates, or a domain controller on a limited replication schedule or with a replication problem | Password retrieval fails on hosts that ask another domain controller | Wait 10 hours after `Add-KdsRootKey -EffectiveImmediately`; never the backdated key in production (A2) |
| A second KDS root key | gMSAs fail after their next password rotation | One key per forest; Chapter 06 never creates one |
| An SPN left on the old account | Kerberos to the service fails, or falls back to NTLM | Move SPNs in the switch window; `setspn -L` (A5) |
| A host that can't retrieve the password | The service fails to start after the switch | `Test-ADServiceAccount` `True` on every host first (A4) |
| A password interval you want to change | It can't be changed | Decide it at creation; a new gMSA otherwise (A3) |
| A gMSA in a privileged group | Every host that retrieves its password holds that privilege | Grant only the service's rights; NPI-KRB-08 |
| Retrievers widened by hand | Another host can act as the service | Retrievers are a reviewed group; Chapter 06's NPI-KRB-03 |
| A dMSA completed too early, or with a host not on Windows Server 2025 | The old account is disabled and the service fails on hosts the dMSA hasn't learned | 30 days; every host on 2025; Chapter 06's NPI-KRB-04 |
| The old account deleted during the migration | No way back | Disable only; delete through the decommission process |
| A dMSA migrated from an account with no AES keys | Since the 2026 RC4 change, the service's tickets fail before the migration completes | Check for events 202 to 209 and change the password first; never during the migration (B0) |
| Create-child rights on an OU in a domain with a Windows Server 2025 domain controller | Whoever holds them could create a dMSA and take over another account (BadSuccessor) | The August 2025 update on every Windows Server 2025 domain controller; dMSAs created by Domain Admins only; create-child rights reviewed ([Who may create a dMSA](#sam-dmsa-create-right)) |
| A client secret on the new app registration | A password in a configuration file again | Managed identity, then federation, then a certificate; the application management policy ([Non-Person Identity guide, Step 3](non-person-identity-implementation.md#step-3-set-the-credential-rules)) |
| A non-domain-joined container host's portable user account | A stored domain password reappears | Domain-joined hosts only, the workbook's recommendation ([WD-154](../../about/decision-register.md#wd-154)); a non-domain-joined host needs a reviewed exception |
| A gMSA left behind at program G5 | The workload loses its credential when the last domain controller is demoted | Chapter 06's reconciliation and island list |
| A mail workload given `Mail.Send` in Microsoft Entra ID | The identity can send as any mailbox in the tenant; a scope in Exchange doesn't narrow it, because the grants are a union | No Entra consent; RBAC for Applications only, with the negative `Test-ServicePrincipalAuthorization` (M3) |
| An anonymous relay connector with a wide IP range | Anything in the range can send as anyone in the organization | The workload's hosts only; reviewed with the identity (M2) |

: Dangers {.striped .hover}

## Checklist

The per-account checklist. The track's gate checklist is the [implementation guide](non-person-identity-implementation.md#checklist)'s.

- [ ] Every service account has a Chapter 03 disposition, two named owners and a federal-employee sponsor.
- [ ] The forest has exactly one KDS root key, usable for more than 10 hours, and Event 4004 was seen.
- [ ] Each new gMSA has a forest-unique name, AES256, the password interval decided at creation, and a reviewed domain local group of retrievers, follows the standard's name and OU, and was created by the approved plan (the pipeline for a gMSA, a Domain Admin for a dMSA).
- [ ] `Test-ADServiceAccount` returned `True` on every host before the switch.
- [ ] Every SPN moved in the switch window and has one owner.
- [ ] No gMSA or dMSA is in a privileged group.
- [ ] Every dMSA migration ran 30 days before it was completed, on hosts that all run Windows Server 2025.
- [ ] Every Windows Server 2025 domain controller has the August 2025 update or later, and no one but Domain Admins can create a dMSA.
- [ ] Every account migrated to a dMSA had AES keys before the migration started (no events 202 to 209 for it).
- [ ] Every old account was disabled, not deleted during the migration, and has a decommission record; every account superseded by a dMSA is still there, disabled.
- [ ] Every cloud identity uses a managed identity, a federated credential or a certificate, never a secret, with only the permissions its workload calls.
- [ ] Every account that stays on Kerberos is on Chapter 06's island list with an end date.
- [ ] Every gMSA workload that sends mail sends as one shared mailbox: through Kerberos and Send As or a host-limited relay on premises, or through Graph with an RBAC for Applications scope in Exchange Online, never a stored password or basic-auth SMTP AUTH.

## What couldn't be verified {#what-couldnt-be-verified}

- **The commands weren't run against a domain or a tenant for this guide.** Each is Learn's, or a Learn cmdlet with the parameters its reference lists; Chapter 06's harness runs Learn's gMSA, KDS and dMSA procedures against stand-ins, and its Lab 2 runs the write path in a test domain.
- **The IIS application pool step** combines Learn's IIS PowerShell sample, which sets a user and password, with the blank password of Learn's move-to-gMSA step; Learn has no page that shows a gMSA application pool end to end.
- **`sc.exe config` with `password= ""`.** The `sc.exe config` reference says a password is required for an account other than LocalSystem, while the Service Control Manager's API reference says the password must be NULL for a managed service account. The step verifies the outcome with `sc.exe qmanagedaccount`, which must report `TRUE`.
- **Outbound-only with a retriever group.** Learn's *Manage group Managed Service Accounts* creates an outbound-only gMSA with `-DNSHostName`, `-ManagedPasswordIntervalInDays` and `-PrincipalsAllowedToRetrieveManagedPassword`, as A3 does; the `New-ADServiceAccount` reference's outbound-only parameter set lists none of the three (read November 20, 2026).[^sam-gmsa-manage] [^sam-new-adsa] A3 and the kit follow the how-to page, the only one that gives a usable gMSA; create one in the test domain first (Chapter 06's Lab 2) and confirm it with the read-back.
- **CyberArk and managed service accounts.** CyberArk's privileged access manager pages read on November 24, 2026 (the Windows Services plugin and automatic life-cycle management) don't mention gMSAs or dMSAs, and don't say what the CPM does with a usage whose service now runs as a managed account. Nor do they say whether the scan lists a managed account. The guidance in [CyberArk and managed service accounts](#msa-standard-cyberark) avoids both questions: it removes the usage when the workload moves, and never onboards a managed account. Test both in the test domain. Only the certificate platform's page documents a gMSA; the pages read don't say whether CyberArk's own components can run as gMSAs.
- **Which account decrypts an IIS site's Kerberos ticket.** Learn's current IIS reference documents kernel-mode authentication but not `useAppPoolCredentials`. Microsoft's archived IIS guidance (2011) says that with kernel mode on, a domain application pool account needs `useAppPoolCredentials="true"` so IIS decrypts the ticket with that account's password.[^sam-iis-archive] Whether a gMSA pool needs it, with its blank password, isn't documented: test Kerberos to the site in the test domain after A5, with `klist` on a client.
- **The gMSA name length.** Learn's gMSA pages don't state a maximum name length; keep names short and test the create in the test domain.
- **A gMSA on an Integrated Windows authentication receive connector (M1).** Learn documents the connector's Kerberos mechanism and the Send As permission, but no page shows a gMSA submitting SMTP end to end, and whether a given application's mail library authenticates with its process's credentials is the application's. Test M1 in the test domain before the switch.
- **Graph tokens on an Arc-enabled host (M3).** The Arc page documents the local token endpoint; no page read shows `Connect-MgGraph -Identity` against an Arc agent, so the step calls the endpoint as C2 describes rather than giving a PowerShell connection.
- **RBAC for Applications and High Volume Email in GCC.** The RBAC for Applications page names no cloud; High Volume Email lists Microsoft 365 Worldwide only (read November 11, 2026). The [availability table](#mail-from-gmsa) says "not yet specified" or "not listed" where Learn does.
- **Government-cloud availability of managed identities** isn't stated on the managed identity pages read; Workload ID Premium licensing is in [Book 04, Chapter 05](../b04-access/05-applications-and-workload-identities.md#what-workload-id-premium-adds).

## Questions for the program owner {#questions}

These were design choices the guide left to the program owner. All three are now the workbook's recommendations, recorded on November 11, 2026 as [WD-154](../../about/decision-register.md#wd-154) with their reasons; WD-163 later changed who holds the create right (item 3). An agency decides each for itself, with the request pack's [decision papers](msa-request-pack.md#decision-paper):

1. **Non-domain-joined container hosts.** Learn's pattern for them keeps a standard user account's password in a secret store for `ccg.exe`. *Recommendation:* gMSA containers run only on domain-joined hosts; a non-domain-joined host needs a reviewed exception.
2. **Outbound-only gMSAs.** Learn offers `-RestrictToOutboundAuthenticationOnly` for services nothing authenticates to. *Recommendation:* it is the default for a gMSA whose workload holds no SPN, recorded in `kerberos-replatform.csv` (step A3 of [Migration A](#migration-a)).
3. **Who creates gMSAs.** Learn allows a delegated right to create `msDS-GroupManagedServiceAccount` objects instead of Domain Admins. *Recommendation:* that right is delegated on the service-account OU, and Domain Admins are kept only for the dMSA steps Learn says need it. WD-154 gave the right to the identity engineers who run Chapter 06's write path; since [WD-163](../../about/decision-register.md#wd-163) (November 20, 2026), the pipeline's own gMSA holds it and runs Chapter 06's approved plan once SailPoint approves the request. A person still runs the dMSA steps, `Uninstall-ADServiceAccount` on hosts, and every delete ([the standard](#msa-standard-roles)).

One question is still open:

4. **CyberArk and excepted client secrets.** CyberArk's Azure Application Keys plugin could rotate the few client secrets Book 13 allows, but it needs a client secret and an owner's rights of its own, and renews without the owner's approval ([CyberArk across the migration](#cyberark-client-secrets)). *Recommendation:* keep excepted secrets in Azure Key Vault under Book 13's rotation windows and don't use the plugin; revisit only if the number of excepted secrets grows enough that rotating them by hand fails.

## Back to the books

- [Book 02, Chapter 08: Service accounts](../b02-identity/08-assessing-the-forest.md#service-accounts) and [Chapter 09: The migration path matrix](../b02-identity/09-building-the-entra-target.md#the-migration-path-matrix)
- [Non-Person Identity: An Implementation Guide](non-person-identity-implementation.md)
- Developer workbook: [Chapter 03](../../project-plans/developer-workbooks/non-person-identity/03-the-migration-path-matrix-as-code.md), [Chapter 05](../../project-plans/developer-workbooks/non-person-identity/05-workload-identity-federation-and-managed-identities.md), [Chapter 06](../../project-plans/developer-workbooks/non-person-identity/06-gmsa-dmsa-and-the-kerberos-island.md)
- [Book 04, Chapter 05: Applications and workload identities](../b04-access/05-applications-and-workload-identities.md)

<!-- revisions:start: generated by scripts/generate_revisions.py from data/editions.yml; edit those, not this section -->

## Version and revision history {#version-history}

This guide has not been published in an edition yet. Each edition is kept, with its Word editions, decks and videos, on the [Archive](../../about/archive.md) page. Every change so far is in the [commit history](https://github.com/WhalerMike/modernization-workbook/commits/main/docs/books/guides/service-account-migration.md).

<!-- revisions:end -->


[^sam-move-adobject]: Microsoft Learn, "Move-ADObject," `-Identity`, `-TargetPath`, <https://learn.microsoft.com/powershell/module/activedirectory/move-adobject> (accessed Nov 20, 2026).
[^sam-new-adsa]: Microsoft Learn, "New-ADServiceAccount," `-Path` (the default is the Managed Service Accounts container), `-ManagedPasswordIntervalInDays` (read-only after creation), `-RestrictToOutboundAuthenticationOnly`, `-KerberosEncryptionType`, `-Description`, and `-SamAccountName` (15 characters or less for compatibility with older operating systems; a `$` is appended if missing), <https://learn.microsoft.com/powershell/module/activedirectory/new-adserviceaccount> (accessed Nov 20 and Nov 25, 2026).
[^sam-dsacls]: Microsoft Learn, "dsacls," `/G` with `CC` (create child) for an object type, <https://learn.microsoft.com/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/cc771151(v=ws.11)> (accessed Nov 20, 2026).
[^sam-schema-guids]: Microsoft Learn, Active Directory Schema reference: "Member attribute" (System-Id-Guid `bf9679c0-0de6-11d0-a285-00aa003049e2`), <https://learn.microsoft.com/windows/win32/adschema/a-member>; "Service-Principal-Name attribute" (`f3a64788-5306-11d1-a9c5-0000f80367c1`), <https://learn.microsoft.com/windows/win32/adschema/a-serviceprincipalname>; "Description attribute" (`bf967950-0de6-11d0-a285-00aa003049e2`), <https://learn.microsoft.com/windows/win32/adschema/a-description>; "Group class" (Schema-Id-Guid `bf967a9c-0de6-11d0-a285-00aa003049e2`), <https://learn.microsoft.com/windows/win32/adschema/c-group>; "ms-DS-Group-Managed-Service-Account class" (`7b8b558a-93a5-4af7-adca-c017e67f1057`), <https://learn.microsoft.com/windows/win32/adschema/c-msds-groupmanagedserviceaccount> (accessed Nov 29, 2026).
[^sam-ad-ace]: Microsoft Learn, "ActiveDirectoryAccessRule constructors" (the overload with object type, inheritance type and inherited object type: the schema GUID of the object the rule applies to, and of the child object type that can inherit it), <https://learn.microsoft.com/dotnet/api/system.directoryservices.activedirectoryaccessrule.-ctor>; "ActiveDirectorySecurityInheritance" (`Descendents`: the object's immediate children and their descendants, not the object itself), <https://learn.microsoft.com/dotnet/api/system.directoryservices.activedirectorysecurityinheritance>; "Set-Acl," <https://learn.microsoft.com/powershell/module/microsoft.powershell.security/set-acl> (accessed Nov 29, 2026).
[^sam-eam]: Microsoft Learn, "Enterprise access model," section "Mitigate unauthorized privilege escalation": enforce the hierarchy "to prevent control of higher planes from lower planes"; section "Tier 0 scope expansion": Tier 0 becomes the control plane, <https://learn.microsoft.com/security/privileged-access-workstations/privileged-access-access-model> (accessed Nov 29, 2026).
[^sam-validated-spn]: Microsoft Learn, "Validated-SPN validated writes," <https://learn.microsoft.com/windows/win32/adschema/r-validated-spn> (accessed Nov 29, 2026).
[^sam-mdi-sa]: Microsoft Learn, "Investigate and protect service accounts" (Microsoft Defender for Identity service account discovery: gMSA, sMSA and user accounts with an SPN and a password that never expires; type; tags; classification rules), <https://learn.microsoft.com/defender-for-identity/service-account-discovery> (accessed Nov 20, 2026).
[^sam-mdi-posture]: Microsoft Learn, "Security posture assessments for accounts" (Microsoft Defender for Identity): *Identify service accounts in privileged groups*, *Remove Stale Service Accounts* (90 days), *Unsecure account attributes*, <https://learn.microsoft.com/defender-for-identity/security-posture-assessments/accounts> (accessed Nov 20, 2026).
[^sam-logon-service]: Microsoft Learn, "Log on as a service" (security policy setting; minimize the accounts granted this right; *Deny log on as a service* takes precedence), <https://learn.microsoft.com/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/log-on-as-a-service> (archived page; accessed Nov 20, 2026), and "Directory Service Accounts for Microsoft Defender for Identity" (a gMSA must be in *Log on as a service* where that policy is configured), <https://learn.microsoft.com/defender-for-identity/deploy/directory-service-accounts> (accessed Nov 20, 2026).
[^sam-sp-ad]: SailPoint, "Active Directory Connector: Introduction," supported features (Active Directory Service Accounts: Managed Service Accounts / Group Managed Service Accounts; IQService with the Active Directory PowerShell module for `msDS-GroupMSAMembership`), <https://documentation.sailpoint.com/connectors/active_directory/help/integrating_active_directory/intro.html> (accessed Nov 20, 2026).
[^sam-sp-mis]: SailPoint, "Machine Identity Security" and "Configuring Accounts" (Identity Security Cloud; owner by attribute mapping; no owner when several identities match; account owners review in certifications), <https://documentation.sailpoint.com/saas/help/machine/index.html>, <https://documentation.sailpoint.com/saas/help/machine/account_configuration.html> (accessed Nov 20, 2026).
[^sam-naming]: Microsoft Learn, "Naming conventions in Active Directory for computers, domains, sites, and OUs" (NetBIOS computer names: 15 characters; DNS host names: letters, digits and hyphens), <https://learn.microsoft.com/troubleshoot/windows-server/active-directory/naming-conventions-for-computer-domain-site-ou> (accessed Nov 25, 2026).
[^sam-batch]: Microsoft Learn, "Log on as a batch job" (the right lets an account sign in through a batch-queue tool such as Task Scheduler, which grants it when a task is scheduled), <https://learn.microsoft.com/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/log-on-as-a-batch-job> (archived page; accessed Nov 25, 2026).
[^sam-deny-rdp]: Microsoft Learn, "Deny log on through Remote Desktop Services" (countermeasure: assign the right to the built-in local guest account and all service accounts), <https://learn.microsoft.com/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/deny-log-on-through-remote-desktop-services> (archived page; accessed Nov 25, 2026).
[^sam-deny-local]: Microsoft Learn, "Deny log on locally" (prevents sign-in at the device's console; its countermeasure names the local Guest account), <https://learn.microsoft.com/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/deny-log-on-locally> (archived page; accessed Nov 25, 2026).
[^sam-sp-forms]: SailPoint, Identity Security Cloud, "Forms" (fields marked as required; minimum and maximum length; a regular expression with its own error message; conditions that show, hide or set fields; forms on requestable roles, access profiles and entitlements), <https://documentation.sailpoint.com/saas/help/forms/index.html> (accessed Nov 25, 2026).
[^sam-sp-mar]: SailPoint, Identity Security Cloud, "Machine account requests" (a form, attribute mappings and approvals per subtype; the source owner approves by default), <https://documentation.sailpoint.com/saas/help/machine/account_requests.html>, and the API's create machine account request (`formId`), <https://developer.sailpoint.com/docs/api/create-machine-account-request-v-1> (accessed Nov 25, 2026).
[^sam-sp-trigger]: SailPoint Developer Community, event triggers, "Access Request Submitted" (a request-response trigger for a preliminary approval or denial before the next approver; the request goes on only if the service approves in time), <https://developer.sailpoint.com/docs/extensibility/event-triggers/triggers/access-request-submitted>; the approval-type condition is from a forum thread, <https://developer.sailpoint.com/discuss/t/access-request-submitted-trigger-in-isc-workflows/210754> (accessed Nov 25, 2026).
[^sam-sp-search]: SailPoint, Identity Security Cloud, "Saved Searches" (subscriptions sent daily, weekly or monthly), <https://documentation.sailpoint.com/saas/help/search/saved-searches.html> (accessed Nov 25, 2026).
[^sam-snow-regex]: ServiceNow, "Define a regex for variables" (Service Catalog > Catalog Variables > Variable Validation Regex; a validation message shown when validation fails), <https://www.servicenow.com/docs/bundle/yokohama-servicenow-platform/page/product/service-catalog-management/task/define-regex-vrble.html> (accessed Nov 25, 2026).
[^sam-snow-uipolicy]: ServiceNow, catalog UI policy actions (Mandatory set to True), <https://www.servicenow.com/docs/r/q4dSP2Icgr1SFv5wanVXvQ/g6evJT7o7ueyzSZ3nOISGg> (accessed Nov 25, 2026).
[^sam-snow-model]: ServiceNow, "Configure change model states" (a transition can require mandatory fields, a condition or a script before the state changes), <https://www.servicenow.com/docs/r/it-service-management/change-management/configure-change-model-states.html> (accessed Nov 25, 2026).
[^sam-snow-dp]: ServiceNow, data policies (a policy can also apply to import sets and to SOAP web service imports), <https://www.servicenow.com/docs/r/SbrhqYG7UKQCk7uYwvgVBA/~DPk6DH4_90PrEM9VSXSqQ> (accessed Nov 25, 2026).
[^sam-80053]: National Institute of Standards and Technology, SP 800-53 Rev. 5, release 5.2.0, AC-2(1), AC-2(3), AC-2(4) and AC-5, and the SP 800-53B Moderate baseline profile, <https://csrc.nist.gov/projects/cprt/catalog#/cprt/framework/version/SP_800_53_5_2_0/home>, <https://github.com/usnistgov/oscal-content/tree/main/nist.gov/SP800-53/rev5/json> (accessed Nov 20, 2026).
[^sam-ksi]: FedRAMP, "Key Security Indicators," *FedRAMP Consolidated Rules for 2026*, KSI-IAM-AAM and KSI-SVC-ASM and their related controls, <https://www.fedramp.gov/2026/reference/key-security-indicators/> (accessed Nov 20, 2026).
[^sam-ztmm]: Cybersecurity and Infrastructure Security Agency, *Zero Trust Maturity Model*, Version 2.0, April 2023, cross-cutting capabilities and Table 2 (Identity, Automation and Orchestration), <https://www.cisa.gov/sites/default/files/2023-04/zero_trust_maturity_model_v2_508.pdf> (accessed Nov 20, 2026).
[^sam-govern]: Microsoft Learn, "Govern on-premises service accounts," four types; new service account principles; deprovision, <https://learn.microsoft.com/entra/architecture/service-accounts-govern-on-premises> (accessed Nov 9, 2026).
[^sam-understand]: Microsoft Learn, "Service accounts" (Active Directory Domain Services), sMSA, gMSA, dMSA, virtual accounts; password policy for service accounts; choosing your service account, <https://learn.microsoft.com/windows-server/identity/ad-ds/manage/understand-service-accounts> (accessed Nov 9, 2026).
[^sam-onprem]: Microsoft Learn, "Securing on-premises service accounts," types; choose the right type; privileged groups, <https://learn.microsoft.com/entra/architecture/service-accounts-on-premises> (accessed Nov 9, 2026).
[^sam-user]: Microsoft Learn, "Secure user-based service accounts in Active Directory," find accounts trusted for delegation, with SPNs, with passwords that never expire; secure account types, <https://learn.microsoft.com/entra/architecture/service-accounts-user-on-premises> (accessed Nov 9, 2026).
[^sam-smsa]: Microsoft Learn, "Secure standalone managed service accounts," benefits; challenges (a gMSA to use the account across servers or domains); find sMSAs; manage sMSAs (`Uninstall-ADServiceAccount`), <https://learn.microsoft.com/entra/architecture/service-accounts-standalone-managed> (accessed Nov 9 and Nov 22, 2026).
[^sam-entra-gmsa]: Microsoft Learn, "Secure group managed service accounts," benefits; using gMSAs; assess gMSA security posture; move to a gMSA, <https://learn.microsoft.com/entra/architecture/service-accounts-group-managed> (accessed Nov 9, 2026).
[^sam-gmsa-manage]: Microsoft Learn, "Manage group Managed Service Accounts," principals table; prerequisites (Event ID 4004); create a gMSA (forest-unique names, outbound-only, interval only at creation, `Test-ADServiceAccount`, delegated create right); the same APIs as an sMSA; install; uninstall, <https://learn.microsoft.com/windows-server/identity/ad-ds/manage/group-managed-service-accounts/group-managed-service-accounts/manage-group-managed-service-accounts> (accessed Nov 9 and Nov 22, 2026).
[^sam-cyberark-gmsa]: CyberArk, Trust Protection Foundation - Self-Hosted 25.3, "Using Group Managed Service Accounts (gMSAs)," <https://docs.cyberark.com/mis-self-hosted/Docs/25.3/TopNav/Content/Install/c-gmsa-group-service-account.php> (accessed Nov 24, 2026).
[^sam-cyberark-winsvc]: CyberArk, Privileged Access Manager - Self-Hosted, plugins, "Windows Services" (supported platforms, Kerberos, the RestartService parameter, service dependencies), <https://docs.cyberark.com/plugins-pam-sh/latest/en/pam-sh/pasimp/windowsservicesaccounts/> (accessed Nov 24, 2026).
[^sam-cyberark-lifecycle]: CyberArk, Privileged Access Manager - Self-Hosted, "Automatically manage the full life-cycle of accounts" (the Windows service account scan: Windows services, COM+ applications, IIS anonymous user, scheduled tasks and IIS application pools), <https://docs.cyberark.com/pam-self-hosted/latest/en/content/pasimp/configureautomaticprovisioning.htm> (accessed Nov 24, 2026).
[^sam-cyberark-appkeys]: CyberArk, Privileged Access Manager - Self-Hosted, plugins, "Microsoft Azure Application Keys" (how the plugin works; required Microsoft Graph permissions), <https://docs.cyberark.com/plugins-pam-sh/latest/en/pam-sh/pasimp/microsoftazureapplicationkeys/> (accessed Nov 24, 2026).
[^sam-cyberark-awskeys]: CyberArk, Privileged Access Manager - Self-Hosted, plugins, "AWS access keys" (verify and change; "works with standard and government cloud environments"; Region codes include `us-gov-west-1`), <https://docs.cyberark.com/plugins-pam-sh/latest/en/pam-sh/pasimp/amazonwebservicesaccesskeys/> (accessed Nov 24, 2026).
[^sam-gmsa-overview]: Microsoft Learn, "Group Managed Service Accounts overview," software requirements (always configure AES), <https://learn.microsoft.com/windows-server/identity/ad-ds/manage/group-managed-service-accounts/group-managed-service-accounts/group-managed-service-accounts-overview> (accessed Nov 9, 2026).
[^sam-kds]: Microsoft Learn, "Create a Key Distribution Service (KDS) root key," the 10-hour wait and replication schedules; re-created keys and the KDC restart; the 64-bit requirement; Windows Server 2012 or later domain controllers; `-EffectiveImmediately` on the target domain controller; `msKds-DomainID`; the test-environment backdated key, <https://learn.microsoft.com/windows-server/identity/ad-ds/manage/group-managed-service-accounts/group-managed-service-accounts/create-the-key-distribution-services-kds-root-key> (accessed Nov 9, 2026; re-read Nov 25, 2026).
[^sam-test-kds]: Microsoft Learn, "Test-KdsRootKey," description (tests that a root key can generate derived keys; returns a Boolean) and the `-KeyId` parameter (accepts pipeline input by property name), <https://learn.microsoft.com/powershell/module/kds/test-kdsrootkey> (accessed Nov 25, 2026).
[^sam-kcd]: Microsoft Learn, "Configuring Kerberos delegation for group Managed Service Accounts," <https://learn.microsoft.com/windows-server/identity/ad-ds/manage/group-managed-service-accounts/group-managed-service-accounts/configure-kerberos-delegation-group-managed-service-accounts> (accessed Nov 9, 2026).
[^sam-dmsa-overview]: Microsoft Learn, "Delegated Managed Service Accounts overview," dMSA and gMSA comparison; migration flow (no MSA or gMSA to dMSA; two ticket lifetimes, equivalent to 14 days, four recommended, 28 days; the default ticket renewal time of 10 hours); account attributes, <https://learn.microsoft.com/windows-server/identity/ad-ds/manage/delegated-managed-service-accounts/delegated-managed-service-accounts-overview> (accessed Nov 9 and Nov 22, 2026).
[^sam-dmsa-setup]: Microsoft Learn, "Setting up delegated Managed Service Accounts," prerequisites; create; migrate; complete; undo and reset; event logs, <https://learn.microsoft.com/windows-server/identity/ad-ds/manage/delegated-managed-service-accounts/delegated-managed-service-accounts-set-up-dmsa> (accessed Nov 9, 2026).
[^sam-dmsa-faq]: Microsoft Learn, "Delegated Managed Service Accounts frequently asked questions" (at least one discoverable Windows Server 2025 domain controller; schema extension alone isn't enough; don't reset the password during migration), <https://learn.microsoft.com/windows-server/identity/ad-ds/manage/delegated-managed-service-accounts/delegated-managed-service-accounts-faq> (accessed Nov 13, 2026).
[^sam-cve-53779]: Microsoft Security Response Center, "CVE-2025-53779: Windows Kerberos Elevation of Privilege Vulnerability," released August 12, 2025, affected products, KB5063878 and KB5064010, and FAQ, <https://msrc.microsoft.com/update-guide/vulnerability/CVE-2025-53779> (accessed Nov 13, 2026).
[^sam-badsuccessor]: Akamai, "BadSuccessor: Abusing dMSA to Escalate Privileges in Active Directory," May 21, 2025, and "BadSuccessor Is Dead? Analyzing the BadSuccessor Patch," August 27, 2025, <https://www.akamai.com/blog/security-research/abusing-dmsa-for-privilege-escalation-in-active-directory> and <https://www.akamai.com/blog/security-research/2025/aug/badsuccessor-is-dead-analyzing-badsuccessor-patch> (accessed Nov 13, 2026). Not a Microsoft source; used because Learn gives no guidance on the create right.
[^sam-kb5073381]: Microsoft Support, "How to manage Kerberos KDC usage of RC4 for service account ticket issuance changes related to CVE-2026-20833" (KB5073381), timeline and events 201–209, <https://support.microsoft.com/kb/5073381> (accessed Nov 13, 2026).
[^sam-rc4-detect]: Microsoft Learn, "Detect and remediate RC4 usage in Kerberos" (accounts without AES keys; a password change generates them; `List-AccountKeys.ps1`; ticket encryption types), <https://learn.microsoft.com/windows-server/security/kerberos/detect-remediate-rc4-kerberos> (accessed Nov 13, 2026).
[^sam-set-adsa]: Microsoft Learn, "Set-ADServiceAccount," `-ServicePrincipalNames`, <https://learn.microsoft.com/powershell/module/activedirectory/set-adserviceaccount> (accessed Nov 9, 2026).
[^sam-set-aduser]: Microsoft Learn, "Set-ADUser," `-ServicePrincipalNames`, <https://learn.microsoft.com/powershell/module/activedirectory/set-aduser> (accessed Nov 9, 2026).
[^sam-sql-spn]: Microsoft Learn, "Troubleshoot SQL Server Kerberos and authentication failures with gMSAs," `setspn -L` on the gMSA, <https://learn.microsoft.com/troubleshoot/sql/database-engine/startup-shutdown/gmsa-kerberos-authentication-failures> (accessed Nov 9, 2026).
[^sam-spn]: Microsoft Learn, "Service principal names" (Win32 apps, Active Directory Domain Services), <https://learn.microsoft.com/windows/win32/ad/service-principal-names> (accessed Nov 24, 2026).
[^sam-sql-spn-register]: Microsoft Learn, "Register a Service Principal Name for Kerberos Connections," authentication defaults (an SPN mapped to an incorrect account: authentication fails; SPN lookup fails: NTLM); permissions to register an SPN, <https://learn.microsoft.com/sql/database-engine/configure-windows/register-a-service-principal-name-for-kerberos-connections> (accessed Nov 24, 2026).
[^sam-spn-compose]: Microsoft Learn, "How Clients Compose a Service's SPN" (the SPN form; the service class and host required), <https://learn.microsoft.com/windows/win32/ad/how-clients-compose-a-serviceampaposs-spn> (accessed Nov 24, 2026).
[^sam-kerberos-overview]: Microsoft Learn, "Kerberos authentication overview in Windows Server," <https://learn.microsoft.com/windows-server/security/kerberos/kerberos-authentication-overview> (accessed Nov 24, 2026).
[^sam-setspn]: Microsoft Learn, "Setspn" (`-L`, `-Q`, `-S` after verifying that no duplicates exist, `-D` to delete an SPN, `-X`; the right to modify the property can be delegated as *Validated write to service principal name*), <https://learn.microsoft.com/windows-server/administration/windows-commands/setspn> (accessed Nov 24, 2026).
[^sam-iis-winauth]: Microsoft Learn, IIS configuration reference, "Windows Authentication <windowsAuthentication>" (`useKernelMode`, default true; don't disable it with Kerberos and a custom application pool identity), <https://learn.microsoft.com/iis/configuration/system.webserver/security/authentication/windowsauthentication/> (accessed Nov 24, 2026).
[^sam-iis-archive]: Microsoft, archived blog on Learn, "Kernel-mode authentication" (May 5, 2011; `useAppPoolCredentials`), <https://learn.microsoft.com/archive/blogs/autz_auth_stuff/kernel-mode-authentication> (accessed Nov 24, 2026). Archived guidance, not a current product reference.
[^sam-localsystem]: Microsoft Learn, "LocalSystem Account" and "NetworkService Account" (each "acts as the computer on the network"), <https://learn.microsoft.com/windows/win32/services/localsystem-account>, <https://learn.microsoft.com/windows/win32/services/networkservice-account> (accessed Nov 24, 2026).
[^sam-spnmappings]: Microsoft Learn, "SPN-Mappings attribute" (`ldap/` SPNs mapped as equivalent to `host/`), <https://learn.microsoft.com/windows/win32/adschema/a-spnmappings> (accessed Nov 24, 2026).
[^sam-a2d2]: Microsoft Learn, "ms-DS-Allowed-To-Delegate-To attribute," <https://learn.microsoft.com/windows/win32/adschema/a-msds-allowedtodelegateto> (accessed Nov 24, 2026).
[^sam-kcd-overview]: Microsoft Learn, "Kerberos Constrained Delegation Overview in Windows Server" (resource-based delegation set on the back-end account; `PrincipalsAllowedToDelegateToAccount` on `Set-ADComputer`, `Set-ADServiceAccount` and `Set-ADUser`), <https://learn.microsoft.com/windows-server/security/kerberos/kerberos-constrained-delegation-overview> (accessed Nov 24, 2026).
[^sam-set-adac]: Microsoft Learn, "Set-ADAccountControl," `-TrustedToAuthForDelegation`, <https://learn.microsoft.com/powershell/module/activedirectory/set-adaccountcontrol> (accessed Nov 24, 2026).
[^sam-mdi-spn]: Microsoft Learn, "Microsoft Defender for Identity classic security alerts," Suspected Kerberos SPN exposure (external ID 2410), <https://learn.microsoft.com/defender-for-identity/alerts-mdi-classic> (accessed Nov 24, 2026).
[^sam-sql-gmsa]: Microsoft Learn, "Troubleshoot SQL Server setup, startup, and authentication failures with gMSAs," quick validation checklist (`sc.exe qc`, `Get-ADServiceAccount`, `Test-ADServiceAccount`, `sc.exe qmanagedaccount`), <https://learn.microsoft.com/troubleshoot/sql/database-engine/startup-shutdown/sql-server-setup-startup-authentication-issues-with-gmsas> (accessed Nov 9, 2026).
[^sam-sc-config]: Microsoft Learn, "sc.exe config," `obj=` and `password=`, <https://learn.microsoft.com/windows-server/administration/windows-commands/sc-config>, and "ChangeServiceConfigA function," `lpPassword` for a managed service account, <https://learn.microsoft.com/windows/win32/api/winsvc/nf-winsvc-changeserviceconfiga> (accessed Nov 9, 2026).
[^sam-task]: Microsoft Learn, "Modify and remove assessment tasks," modify existing assessment tasks (`New-ScheduledTaskPrincipal -LogonType Password` with a gMSA), <https://learn.microsoft.com/services-hub/microsoft-engage-center/health/modify-and-remove-assessment-tasks> (accessed Nov 9, 2026).
[^sam-iis]: Microsoft Learn, "PowerShell snap-in: making simple configuration changes to web sites and application pools," changing application pool settings (`processModel.userName`, `password`, `identityType = 3`), <https://learn.microsoft.com/iis/manage/powershell/powershell-snap-in-making-simple-configuration-changes-to-web-sites-and-application-pools> (accessed Nov 9, 2026).
[^sam-containers]: Microsoft Learn, "Create gMSAs for Windows containers," prerequisites (delegated create right); one KDS root key per forest; production and single-DC keys; separate gMSAs per environment; non-domain-joined hosts; credential spec, <https://learn.microsoft.com/virtualization/windowscontainers/manage-containers/manage-serviceaccounts> (accessed Nov 9, 2026).
[^sam-aadds]: Microsoft Learn, "Create a group managed service account (gMSA) in Microsoft Entra Domain Services," <https://learn.microsoft.com/entra/identity/domain-services/create-gmsa> (accessed Nov 9, 2026).
[^sam-cloudsync]: Microsoft Learn, "Prerequisites for Microsoft Entra Cloud Sync," group Managed Service Accounts; custom gMSA, <https://learn.microsoft.com/entra/identity/hybrid/cloud-sync/how-to-prerequisites>, and "Group Managed Service Accounts" (Cloud Sync), <https://learn.microsoft.com/entra/identity/hybrid/cloud-sync/gmsa-cloud-sync> (accessed Nov 9, 2026).
[^sam-cloudsync-cmdlets]: Microsoft Learn, "Microsoft Entra provisioning agent gMSA PowerShell cmdlets," `Set-AADCloudSyncRestrictedPermissions`, <https://learn.microsoft.com/entra/identity/hybrid/cloud-sync/how-to-gmsa-cmdlets> (accessed Nov 9, 2026).
[^sam-connect]: Microsoft Learn, "Microsoft Entra Connect: Accounts and permissions," ADSync service account, <https://learn.microsoft.com/entra/identity/hybrid/connect/reference-connect-accounts-permissions> (accessed Nov 9, 2026).
[^sam-sql-accounts]: Microsoft Learn, "Configure Windows service accounts and permissions" (SQL Server), managed service accounts, group-managed service accounts, and virtual accounts, <https://learn.microsoft.com/sql/database-engine/configure-windows/configure-windows-service-accounts-and-permissions> (accessed Nov 9, 2026).
[^sam-adfs]: Microsoft Learn, "AD FS requirements," service account requirements, <https://learn.microsoft.com/windows-server/identity/ad-fs/overview/ad-fs-requirements> (accessed Nov 9, 2026).
[^sam-mi-overview]: Microsoft Learn, "What are managed identities for Azure resources?," managed identity types; differences; use, <https://learn.microsoft.com/entra/identity/managed-identities-azure-resources/overview> (accessed Nov 9, 2026).
[^sam-mi-cli]: Microsoft Learn, "Create an Azure Functions app in Azure Container Apps," create supporting Azure resources (`az identity create`, `az role assignment create --assignee-object-id --assignee-principal-type ServicePrincipal`), <https://learn.microsoft.com/azure/container-apps/functions-container-apps> (accessed Nov 9, 2026).
[^sam-arc-identity]: Microsoft Learn, "Managed identity and access control" (Azure Arc-enabled servers), Microsoft Entra ID managed identity, <https://learn.microsoft.com/azure/azure-arc/servers/security-identity-authorization>, and "Access Azure resources by using managed identity on Azure Arc-enabled servers," prerequisites, <https://learn.microsoft.com/azure/azure-arc/servers/managed-identity-authentication> (accessed Nov 9, 2026).
[^sam-arc-graph]: Microsoft Learn, "Managed identity for SQL Server enabled by Azure Arc," grant application permissions to the identity, <https://learn.microsoft.com/sql/sql-server/azure-arc/managed-identity> (accessed Nov 9, 2026).
[^sam-app-cred]: Microsoft Learn, "Security best practices for application properties in Microsoft Entra ID," credentials (managed identity, then a platform identity, then certificates; don't use secrets), <https://learn.microsoft.com/entra/identity-platform/security-best-practices-for-app-registration> (accessed Nov 9, 2026).
[^sam-app-cert]: Microsoft Learn, "Add and manage application credentials in Microsoft Entra ID," certificates in production, <https://learn.microsoft.com/entra/identity-platform/how-to-add-credentials>, and "Use certificates with Microsoft.Identity.Web," register the certificate (`az ad app credential reset --cert --append`), <https://learn.microsoft.com/entra/msidweb/authentication/certificates> (accessed Nov 9, 2026).
[^sam-wif]: Microsoft Learn, "Workload identity federation," <https://learn.microsoft.com/entra/workload-id/workload-identity-federation> (accessed Nov 9, 2026).
[^sam-wif-create]: Microsoft Learn, "Configure an app to trust an external identity provider," Azure CLI, <https://learn.microsoft.com/entra/workload-id/workload-identity-federation-create-trust> (accessed Nov 9, 2026).
[^sam-az-ad]: Microsoft Learn, Azure CLI reference, "az ad app" (`create`, `--sign-in-audience`, `credential reset --cert --append`), <https://learn.microsoft.com/cli/azure/ad/app>, and "az ad sp" (`create --id`), <https://learn.microsoft.com/cli/azure/ad/sp> (accessed Nov 9, 2026).
[^sam-mim-gmsa]: Microsoft Learn, "Convert Microsoft Identity Manager-specific services to use group Managed Service Accounts," Microsoft Identity Manager Service (a different user for Exchange for managed accounts; the LogonUser function doesn't work for managed accounts), <https://learn.microsoft.com/microsoft-identity-manager/microsoft-identity-manager-2016-gmsa> (accessed Nov 11, 2026).
[^sam-mfd]: Microsoft Learn, "How to set up a multifunction device or application to send email using Microsoft 365 or Office 365," client SMTP submission (Basic authentication scheduled for deprecation; not compatible with security defaults; High Volume Email, Azure Communication Services Email, or an on-premises server with anonymous relay instead), <https://learn.microsoft.com/exchange/mail-flow-best-practices/how-to-set-up-a-multifunction-device-or-application-to-send-email-using-microsoft-365-or-office-365>, and "Deprecation of Basic authentication in Exchange Online," POP, IMAP, and SMTP AUTH (retirement of Basic authentication for SMTP AUTH announced; Graph as an alternative), <https://learn.microsoft.com/exchange/clients-and-mobile-in-exchange-online/deprecation-of-basic-authentication-exchange-online> (both accessed Nov 11, 2026).
[^sam-sendmail]: Microsoft Learn, "user: sendMail" (Graph v1.0; global service; `Mail.Send` application permission; `202 Accepted` doesn't mean delivered; PowerShell `Send-MgUserMail` sample), <https://learn.microsoft.com/graph/api/user-sendmail?view=graph-rest-1.0> (accessed Nov 11, 2026).
[^sam-app-rbac]: Microsoft Learn, "Role Based Access Control for Applications in Exchange Online" (replaces Application Access Policies; Organization Management and Exchange Administrator; `New-ServicePrincipal`, `New-ManagementScope`, `New-ManagementRoleAssignment -App -Role "Application Mail.Send" -CustomResourceScope`, `Test-ServicePrincipalAuthorization`; Entra and Exchange grants are a union; `MemberOfGroup` scopes, nested members out of scope; cache of 30 minutes to 2 hours; no cloud availability stated), <https://learn.microsoft.com/exchange/permissions-exo/application-rbac> (accessed Nov 11, 2026).
[^sam-exo-gov]: Microsoft Learn, "Exchange Online for US government environments," Exchange Online features (SMTP relay support: GCC), <https://learn.microsoft.com/office365/servicedescriptions/office-365-platform-service-description/office-365-us-government/exchange-online-for-us-government-environments> (accessed Nov 11, 2026).
[^sam-hve]: Microsoft Learn, "Manage High Volume Email for Microsoft 365" (internal recipients only; 50 recipients per message; OAuth recommended; supported in Microsoft 365 Worldwide, other cloud environments under evaluation), <https://learn.microsoft.com/exchange/mail-flow-best-practices/high-volume-mails-m365> (accessed Nov 11, 2026).
[^sam-rc]: Microsoft Learn, "Receive connectors in Exchange Server," usage types (Client includes `Integrated`), authentication mechanisms (`Integrated`: NTLM and Kerberos), permission groups (`ExchangeUsers`: authenticated users, with submit and relay), <https://learn.microsoft.com/exchange/mail-flow/connectors/receive-connectors> (accessed Nov 11, 2026).
[^sam-rc-custom]: Microsoft Learn, "Scenarios for custom Receive connectors in Exchange Server," scenario 3 (`New-ReceiveConnector -Custom -Bindings -RemoteIPRanges -AuthMechanism -PermissionGroups`), <https://learn.microsoft.com/exchange/mail-flow/connectors/custom-receive-connectors> (accessed Nov 11, 2026).
[^sam-sendas-ts]: Microsoft Learn, "Can't send an email message when Full Access permission is granted to a shared mailbox in Exchange Server" (Exchange requires Send As to send from a shared mailbox), <https://learn.microsoft.com/troubleshoot/exchange/mailflow/cannot-send-email-with-full-access> (accessed Nov 11, 2026).
[^sam-sendas]: Microsoft Learn, "Manage permissions for recipients," use the Exchange Management Shell to assign the Send As permission (`Add-ADPermission -ExtendedRights "Send As"`; verify with `Get-ADPermission`), <https://learn.microsoft.com/exchange/recipients/mailbox-permissions> (accessed Nov 11, 2026).
[^sam-relay]: Microsoft Learn, "Allow anonymous relay on Exchange servers" (Exchange Server 2016, 2019 and Subscription Edition; a dedicated Front End Transport connector limited to listed hosts; the anonymous and externally secured methods compared; commands and verification), <https://learn.microsoft.com/exchange/mail-flow/connectors/allow-anonymous-relay> (accessed Nov 11, 2026).
[^sam-exo-connect]: Microsoft Learn, "Connect to Exchange Online PowerShell," step 2 (no `-ExchangeEnvironmentName` needed for GCC), <https://learn.microsoft.com/powershell/exchange/connect-to-exchange-online-powershell> (accessed Nov 11, 2026).
[^sam-mg-connect]: Microsoft Learn, "Connect-MgGraph" (app-only with `-CertificateThumbprint`), <https://learn.microsoft.com/powershell/module/microsoft.graph.authentication/connect-mggraph>, and "Authentication module cmdlets in Microsoft Graph PowerShell," app-only access (certificate from the current user's or local machine's store), <https://learn.microsoft.com/powershell/microsoftgraph/authentication-commands> (both accessed Nov 11, 2026).
[^sam-agent]: Microsoft Learn, "Agent identities in Microsoft Entra Agent ID," <https://learn.microsoft.com/entra/agent-id/agent-identities>, and "Microsoft Entra Agent ID key concepts," <https://learn.microsoft.com/entra/agent-id/key-concepts> (accessed Nov 9, 2026).
