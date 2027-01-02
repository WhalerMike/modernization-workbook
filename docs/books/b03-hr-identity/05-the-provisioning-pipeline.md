---
title: "Chapter 05 — Provisioning Services"
description: "Provisioning services end to end, with API-driven inbound provisioning as the Microsoft implementation: the Oracle HCM source surfaces, the five middleware duties, the bulkUpload contract and its limits, the two landing zones (Active Directory through the provisioning agent, Entra ID directly), native connectors, and one-way writeback."
doc-type: workbook-chapter
audience: [Executive, Technical, Customer]
family: b03-hr-identity
book: B03
part: What
series-order: 5
status: baseline
lifecycle: active
tiers_adopted: []
lifecycle_review: 2027-04-01
---

# Chapter 05 — Provisioning Services

*One door into the directory, so there is exactly one door to instrument.*

::: {.callout-note}
## In this chapter
The logical architecture and its Microsoft realization: where provisioning sits between the governed identity model and the directories, and why API-driven inbound provisioning is the Microsoft implementation. The Oracle HCM source surfaces. What the middleware must do for every event, including reconciliation. The `bulkUpload` contract and its limits. The two landing zones and what each one does with structure. Provisioning to on-premises applications when Microsoft Identity Manager retires. Native connectors and writeback.
:::

![The chapter on one page.](../../images/diagrams/b03-hr-identity/art/ch05-opening.png){#fig-ch05-opening fig-alt="Chapter overview. The Provisioning Pipeline: How a line in HR becomes an account. Part 1, HR sends: A file, or a feed. Everyone, the first time; Then only what changed. Part 2, The middle step: Your code. Check it; Put it in order; Put it in one shape; Write it down. Part 3, Entra takes it in: One front door. Microsoft's service (/bulkUpload); Did it work? (Read the log). Part 4, It lands: In one of two places. Active Directory (While you still need it); Entra ID (After the move). Be careful: Out of order is wrong (A leaver can come back); Send the whole record (Not half); Never change HR's facts (HR owns them). You can change the HR system. The middle stays the same."}

## Logical architecture and Microsoft realization

**The logical architecture is stable:**

> **Authoritative workforce source → boundary transformation → governed workforce identity model → provisioning service → target services**

The governed workforce identity model (Chapter 06) is the stable center: everything to its left is source-specific, everything to its right is delivery.

**The Microsoft realization is replaceable:**

> **Oracle Core HCM → integration middleware (Azure Functions or Logic Apps) → Microsoft Graph `/bulkUpload` → Entra provisioning service → Entra ID or on-premises Active Directory**

![Provisioning services: Core HCM through a replaceable boundary transformation and a middleware with five duties per event, into Graph /bulkUpload, landing in Active Directory or Entra ID, with provenance in an evidence store.](../../images/diagrams/b03-hr-identity/art/ch05-provisioning-services.png){fig-alt="A left-to-right pipeline. Core HCM sends data by extracts, Atom feeds, REST and SCIM. A boundary transformation, specific to the source and replaceable, converts it. The middleware performs five duties on every event: validate and fail closed, sequence, normalize to SCIM, write provenance, and reconcile results. It calls Microsoft Graph /bulkUpload, where the Entra provisioning service writes hybrid users to Active Directory through the provisioning agent and cloud-managed users to Entra ID. Provenance and provisioning logs go to an evidence store."}

The API client reads identity data from the authoritative source and posts it to the provisioning app's `/bulkUpload` endpoint as a SCIM bulk request. It doesn't compare source and target values to decide whether to create, update, enable or disable; the provisioning service does that, applies the attribute mappings the administrator configured, and writes the user to on-premises AD (hybrid users) or to Entra ID (cloud-only users). The endpoint answers `202 Accepted` and processes asynchronously; the client reads the provisioning logs API for the per-record result and applies bounded, idempotent retry for transient failures.[^c05-api-quickstarts] Permanent failures become reconciled exceptions with an owner and alternate completion path.[^c05-api-concepts]

## Why API-driven inbound provisioning

- **Oracle Fusion Cloud HCM has no native Entra connector.** Entra's prebuilt HR connectors are for Workday and SAP SuccessFactors.[^c05-plan-hr] Microsoft's own Oracle HCM integration guidance *is* the API-driven pattern: CSV extracts for the initial load, ATOM feeds or HCM Extracts for deltas (or Oracle Integration Cloud where the agency subscribes to it), and optional writeback through Oracle's SCIM APIs.[^c05-oracle-tutorial]
- **The governed identity model is source-independent; each deployed source has an explicit contract and transformation.** The middleware normalizes any HR export into the same SCIM payload, so the `/bulkUpload` call is identical whatever the source.[^c05-sync-scim] If the source changes, the source contract and boundary transformation change; the governed identity model and downstream lifecycle policy remain stable.
- **One entry point gives one provenance stream.** All inbound identity writes pass through a single provisioning surface, which is what makes lineage and drift detection tractable (Chapter 11).
- **The procurement points the same way.** As Chapter 03 records from the solicitation, the Core HCM requirements checklist asks for SCIM 2.0 near-real-time provisioning, the protocol this pattern uses.

If Microsoft later ships a native Oracle HCM connector, it becomes an optimization inside this architecture, not a replacement for it.

## The source: Oracle Fusion Cloud HCM

| Sync | Mechanism | Notes |
|---|---|---|
| Initial / full | HCM Extracts (or BI Publisher) to CSV[^c05-hcm-extracts] | Full worker population, scoped by the filter rules of Chapter 12, Phase 1 |
| Delta | ATOM feeds: `newhire`, `empassignment`, `empupdate`, `termination`, `cancelworkrelship`, `workrelshipupdate`[^c05-atom] | Turn on immediately after the initial sync; a gap loses changes[^c05-oracle-tutorial] |
| Delta (alternative) | Periodic HCM Extract deltas | Simpler; latency equals the extract cadence |
| Enrichment | `workers` REST resource | When a feed event doesn't carry an attribute the payload needs. Microsoft's guide also names the `employees` (`emps`) resource, but Oracle marks it for future deprecation and advises the `workers` resource for new integrations.[^c05-oracle-emps] Enrichment only: Oracle advises against REST for detecting changes (use Atom feeds) or for bulk retrieval (use HCM Extracts), and against using REST to sync data from HCM, so cap and cache these calls[^c05-ora-rest][^c05-ora-ems] |

: Oracle HCM source surfaces {.striped .hover}

**Source correlation key:** Oracle `PersonNumber` to `employeeId` in Entra ID and AD, subject to the enterprise identifier decision in Chapter 04. Key on `PersonNumber`, never `PersonId`: Oracle notes that the person ID can vary across environments.[^c05-ora-ems] The employee ID must be populated on existing accounts **before** the first full sync; matching is what prevents duplicate identities at go-live.[^c05-employeeid-match]

### What the feeds do that the middleware has to handle

- **Future-dated events don't appear early by default.** Oracle sets a future-dated event's `updated` date to its effective start date, and by default a feed returns no entry whose `updated` date is past the current date; an entry shows up early only when the consumer reads by published date (`published-min`, `published-max`).[^c05-ora-dated][^c05-ora-read] Oracle leaves the choice to the consumer: process future-dated events when they take effect, or immediately.[^c05-ora-poll] A middleware that reads by `updated` date delivers a hire on the start date, and a scheduled Lifecycle Workflow reaches back at most a few days past a trigger date (three in older workflows; in new ones, only the range the trigger sets),[^c05-lcw-exec] so pre-hire and pre-separation workflows set further ahead never run (Chapter 08). This book's recommendation, as design guidance: read `newhire`, `termination` and `cancelworkrelship` by `published-min`; send `employeeHireDate` and `employeeLeaveDateTime` as soon as the entry arrives; have the middleware hold the effective date and change `active` at the effective time from its own schedule; reconcile daily with a changes-only extract.
- **Feed entries don't last.** Oracle's default settings archive feed entries at 60 days and purge them at 90; archived entries are read with `archive=yes`, purged ones are gone.[^c05-ora-purge][^c05-ora-read] After any feed gap longer than the polling interval, reconcile with a full extract rather than relying on replay, and never rely on replay past 60 days.
- **The integration identity is a named user with a signing key.** For the Fusion Applications REST paths, Oracle's OAuth supports the authorization code flow (with or without PKCE) and JWT user assertion; client credentials is only for Spectra services, and Oracle recommends client assertion over a client secret.[^c05-ora-oauth] The middleware therefore asserts a dedicated integration user with a private key held in the agency's vault, not a shared client secret.
- **An OPM-hosted gateway may sit in front.** The Core HCM solicitation requires the contractor to integrate all persistent system connections with an OPM-hosted API management gateway enforcing OAuth 2.0, rate limiting and IP filtering, with exceptions approved in writing by the contracting officer and COR.[^c05-pws-appb] Whether an agency's identity middleware reads the feeds and extracts directly or through that gateway couldn't be verified; confirm it with the HR 2.0 program office, because it decides the middleware's source authentication, its allow-listed egress addresses and its rate limits.

![Read the feed by effective date and a new hire arrives on day one, too late for the pre-hire steps.](../../images/diagrams/b03-hr-identity/art/ch05-read-by-published-date.png){#fig-ch05-read-by-published-date fig-alt="Two timelines for one hire, entered two weeks before the start date. Read by effective date, which is the default, the feed shows the hire only on the start date, so pre-hire steps set further ahead never run. Read by published date, the hire arrives when HR enters it, and the account, licenses and pass are ready for day one."}

## The middleware: five duties per event

Azure Functions or Logic Apps, inside the agency's authorization boundary, doing five things for every event:

1. **Validate.** Required attributes present; unknown worker types refused. Fail closed.
2. **Sequence and retry.** Apply feed events in order and handle failures explicitly. An out-of-order mover/leaver pair is a correctness bug and a dropped event is a silent drift source. A failed transform retries and is recorded, never skipped.
3. **Normalize to SCIM.** Build the bulk request (`urn:ietf:params:scim:api:messages:2.0:BulkRequest`) with the core and enterprise user schemas, plus a schema extension for any attribute the core schemas don't carry.[^c05-api-concepts][^c05-scim-rfc] The canonical payload is defined in Chapter 06.
4. **Write provenance.** One record per event (source event ID, payload hash, derivation inputs, outcome) to the agency's evidence store, before the Graph call returns. No record, no verifiable outcome.
5. **Reconcile.** Read the provisioning logs for each submitted record and match the result to the source event. Transient failures retry with bounded, idempotent backoff; permanent failures become exceptions with an owner and an alternate completion path, and stay open until the directory reflects the source. A scheduled comparison of the HR population with the directories catches anything the per-event check missed (Chapter 11).

The middleware never writes back to the HR system's HR-mastered facts. Send the complete user record in every request, for full and delta syncs alike: if clearing attribute values (a preview feature) is enabled, an omitted or null mapped attribute can clear the target value.[^c05-api-concepts][^c05-clear-attrs]

## The `/bulkUpload` contract

| Property | Value |
|---|---|
| Endpoint | Microsoft Graph, worldwide endpoint `graph.microsoft.com` (Microsoft 365 GCC tenants use the worldwide endpoints)[^c05-graph-deployments] |
| Payload | SCIM bulk request; up to 50 operations per call |
| Throttling | 40 calls in any 5-second window, HTTP 429 beyond it, per the Entra concepts page; the Graph API reference states 40 requests per second.[^c05-bulkupload-api] The two Microsoft pages disagree, so pace the client to the stricter figure and handle 429 responses |
| Tenant daily cap | 2,000 calls per 24 hours with Entra ID P1/P2; 6,000 with Entra ID Governance |
| Graph permissions for the client | `SynchronizationData-User.Upload` (Microsoft's standard setup) or the least-privileged `SynchronizationData-User.Upload.OwnedBy`, which limits uploads to provisioning apps the client's identity owns;[^c05-bulkupload-api][^c05-grant-access] `ProvisioningLog.Read.All` for the component that reads per-record results, per the Entra pages.[^c05-grant-access] The Graph v1.0 reference for listing provisioning logs gives `AuditLog.Read.All` and `Directory.Read.All` as the least-privileged application permissions instead.[^c05-provlist] Test `ProvisioningLog.Read.All` first; if the broader pair is needed, the log reader is a separate identity from the uploader |
| Licensing floor | Entra ID P1; Entra ID Governance for Lifecycle Workflows |

: The `/bulkUpload` envelope[^c05-api-concepts] {.striped .hover}

Each endpoint belongs to one provisioning app, and an agency with several sources (HR for employees, a contractor system, a badging system that only updates attributes) creates one app per source.[^c05-api-concepts][^c05-api-faqs]

![At 50 records a call, 2,000 calls a day is 100,000 records.](../../images/diagrams/b03-hr-identity/art/ch05-call-budget.png){#fig-ch05-call-budget fig-alt="Microsoft's limits on the bulk upload endpoint. Each call carries up to 50 operations. With Entra ID P1 or P2 a tenant may make 2,000 calls in 24 hours, which is up to 100,000 records. With Entra ID Governance it is 6,000 calls, up to 300,000 records. Sending one person per call cuts that to 2,000 or 6,000 records."}

## Two landing zones

![Two landing patterns across the Entra ID migration: while AD holds the object SOA, HR lands users in AD and they sync to Entra ID; once a population's object SOA moves to the cloud, HR lands users in Entra ID and any AD account an application still needs is provisioned from Entra ID.](../../images/diagrams/b03-hr-identity/art/ch05-two-patterns.png){fig-alt="Two framed rows. While Active Directory holds the object source of authority: HR, in Core HCM, sends to Active Directory, where the provisioning agent writes the user, and Entra ID is synced from AD. After the object source of authority moves to the cloud: HR sends to Entra ID, which manages the user, and Active Directory gets the account only where applications still need it, provisioned from Entra ID."}

The same HR feed can land in two places, separately or at the same time — and which one a population uses changes as the agency moves from Active Directory to Entra ID:

- **API-driven inbound provisioning to Microsoft Entra ID** creates cloud-only users directly.
- **API-driven inbound provisioning to on-premises Active Directory** delivers the same payloads through the Microsoft Entra provisioning agent, which writes to AD DS from inside the agency network; Entra Connect Sync or Cloud Sync then projects the user to the cloud.[^c05-api-concepts][^c05-oracle-tutorial][^c05-automate-intro]

### Landing in Active Directory

- **The OU is computed, not hand-picked.** An expression mapping on `parentDistinguishedName` derives the destination domain and OU from HR attributes.[^c05-plan-hr][^c05-expressions]
- **The reporting line becomes a reference.** The provisioning service writes AD's `manager` attribute as a DN reference to the already-provisioned supervisor;[^c05-hr-manager] for managers in another domain, Microsoft's topologies either enable referral chasing on the provisioning agent (one app for the forest) or add a separate app that updates only `manager` (one app per domain).[^c05-plan-hr]
- **High availability.** Deploy at least two provisioning agents, on servers with line of sight to the domain controllers;[^c05-plan-hr] Microsoft's Cloud Sync prerequisites now recommend three active agents, on servers hardened as Tier 0 (control plane) assets.[^c05-agent-prereq] The agent service runs as a group managed service account (gMSA); Domain or Enterprise Administrator credentials are needed once, to create it, not to run the agent.[^c05-agent-prereq] The installer creates `provAgentgMSA$` in the host's domain, or uses a custom gMSA you create with the permissions Learn lists; the forest's schema must be Windows Server 2012 or later.[^c05-agent-prereq] [^c05-cloudsync-gmsa] Delegate the gMSA rights to the target OUs only, and harden the account's own permissions with `Set-AADCloudSyncRestrictedPermissions`, which disables inheritance and leaves full control to SYSTEM, Administrators, Domain Admins and Enterprise Admins.[^c05-cloudsync-cmdlets]
- **Termination reaches the domain controller.** The SCIM `active` value maps to AD's `accountDisabled`, so an HR termination disables the AD account, and the sync client carries that state to the cloud.[^c05-oracle-tutorial][^c05-plan-hr]

The caveat: **AD stores structure as place.** An OU is a container, and Group Policy that reads OU position inherits every reorganization. HR-driven provisioning keeps AD *correct*; it can't make AD attribute-native.

### Landing in Entra ID

Entra ID has no OUs. The worker record lands as attributes, and structure becomes data: `manager` (a directory relationship that drives the org chart in Teams and Outlook[^c05-org-explorer] and approval routing), `department`, `jobTitle`, `employeeId`, `employeeType`, `employeeHireDate`, `employeeLeaveDateTime`, and `employeeOrgData` (`division`, `costCenter`).[^c05-graph-user] Chapter 06 fixes which of these the agency uses and for what; Chapter 10 shows how they become access.

| Dimension | Active Directory | Entra ID |
|---|---|---|
| Structural container | OU tree: structure as place, which GPO reads | None: structure as attributes, which policy reads through groups |
| Reporting line | `manager` DN reference | `manager` relationship |
| Org placement | OU computed at provisioning (`parentDistinguishedName`) | `department`, `employeeOrgData`, stamped |
| Membership | Static groups, manual or scripted | Rules for dynamic membership, evaluated by the service |
| Delegated admin | OU ACL delegation | Administrative units (flat; they can't be nested)[^c05-admin-units] |
| Reorganization cost | OU restructure and GPO re-link: a project | Attribute re-stamp and rule re-evaluation: a data change |

: How each directory absorbs organizational structure {.striped .hover}

During coexistence, provision both zones, read structure from attributes, and retire OU-bound policy deliberately (Chapter 12, Phase 5).

![A reorganization is a project in Active Directory and a data change in Entra ID.](../../images/diagrams/b03-hr-identity/art/ch05-reorg-cost.png){#fig-ch05-reorg-cost fig-alt="The same reorganization in two directories. In Active Directory structure is a place, so the OU tree is restructured, Group Policy is relinked and objects are moved: a project. In Entra ID structure is data, so the organization code is stamped again and the rules re-evaluate by themselves: a data change."}

### Over the Entra ID migration

Microsoft's path to the cloud moves users' **object SOA** (Microsoft's *Source of Authority*: which directory masters the account; see [Chapter 04](04-attribute-authority.md#system-of-record-versus-identity-provider)) from Active Directory to Entra ID, after which the user lifecycle is governed in the cloud with Entra ID Governance; for users who still need on-premises access, provisioning from Entra ID to Active Directory maintains the AD account while Entra ID keeps the object SOA.[^c05-soa] Microsoft's migration guidance makes the same split for HR: new employees who use only Entra-integrated applications can be provisioned as cloud-only accounts, and hybrid accounts are provisioned only where applications still depend on AD.[^c05-road] HR-driven provisioning and the directory migration therefore converge on one design, population by population: HR is the source of authority for the person, Entra ID holds the object SOA for the account and is the identity platform HR drives, and Active Directory becomes a downstream target that shrinks as applications move.

This is the move CISA's Hybrid Identity Solutions Guidance recommends from the authentication side: shift the primary source of identity from on-premises to cloud identity services, ending in cloud primary authentication with modern, passwordless authenticators such as PIV or FIDO2.[^c05-hisg] The guidance expects agencies to keep onboarding new identities through their existing on-premises services and synchronizing them to the cloud for some time, which is the Active Directory landing zone above. It also names the cost: while the on-premises directory is the source of identity, under federation, pass-through authentication or password synchronization, a compromise there can reach the cloud.[^c05-hisg] Landing a population in Entra ID as cloud-only users, with any AD account it still needs provisioned downstream from Entra ID, takes the on-premises directory out of that population's cloud sign-in. [Book 02, Chapter 09](../b02-identity/09-building-the-entra-target.md#choosing-the-sign-in-method) covers the sign-in side.

## Provisioning to on-premises applications: retiring MIM

Some agencies run Microsoft Identity Manager (MIM) to carry the worker record further than Active Directory: into an application's own SQL user table, an LDAP directory that isn't AD, or an application with a web service or a PowerShell-driven account process. MIM 2016's support ends January 9, 2029, the same date as Windows Server 2019,[^c05-mim-support] so those connections need a new engine before then. Entra ID's provisioning service can take them over, with the user lifecycle driven from Entra ID, which is where this chapter's pipeline lands the person.[^c05-what-is-provisioning]

**How it works.** Three components: the **Microsoft Entra provisioning service** in the cloud (the same engine that drives SaaS provisioning); the **Microsoft Entra provisioning agent** on a Windows server inside the network; and, for an application that doesn't speak SCIM, the **ECMA Connector Host**, a gateway on the same server that turns the service's requests into calls to the application through an ECMA2 connector, the connector type MIM uses. The connections are outbound only: no inbound ports and nothing in a DMZ. An application that already has a SCIM endpoint needs only the agent.[^c05-onprem-arch][^c05-onprem-scim]

**Connectors.** Microsoft's guides cover:[^c05-ecma-sql][^c05-ecma-ldap][^c05-ecma-ps][^c05-ecma-ws]

| Target | Connector | Notes |
|---|---|---|
| SQL user table | Generic SQL | SQL Server and Azure SQL, IBM DB2, Oracle, MySQL and PostgreSQL, through the database's ODBC driver |
| LDAP directory | Generic LDAP | AD LDS, OpenLDAP, Oracle Directory Server and others; **not** Active Directory Domain Services, which HR provisioning and the sync engine own; group membership isn't provisioned |
| Application with a PowerShell account process | PowerShell | The application's scripts behind an ECMA2 interface; samples from Microsoft |
| SOAP or REST application | Web services | Templates include Oracle E-Business Suite; SAP ECC uses the same connector but is out of scope for this program |
| Application with a SCIM endpoint on premises | None (agent only) | The "On-premises SCIM app" gallery application |
| Any other application with an ECMA2 connector built for MIM | The exported MIM connector | See below |

**Limits that shape the design.** On-premises application provisioning handles users only: groups, reference attributes (so not `manager`) and multivalued attributes aren't supported, and passwords aren't synced, though a one-time initial password is.[^c05-prov-known-issues] An application whose access is group-driven therefore needs its role or group logic re-expressed, usually as an attribute the application reads, or as an app role assignment fed by an access package ([Chapter 10](10-from-attributes-to-access.md)). The provisioning cycle runs every 40 minutes after the initial cycle, and the interval isn't configurable.[^c05-prov-interval][^c05-prov-known-issues] The agent isn't updated automatically for this scenario, so updating it is a scheduled task with an owner, and Microsoft supports the latest version and the one before.[^c05-onprem-arch][^c05-prov-known-issues] **The agent that provisions on-premises applications can't be the same agent that does Cloud Sync or HR-driven provisioning to AD**, so plan separate servers from the provisioning agents in [Landing in Active Directory](#landing-in-active-directory).[^c05-prov-known-issues][^c05-ecma-ldap]

![The agent that provisions applications can't be the one that feeds Active Directory.](../../images/diagrams/b03-hr-identity/art/ch05-separate-agents.png){#fig-ch05-separate-agents fig-alt="Two separate provisioning agents on separate servers. Agent A does HR-driven provisioning and Cloud Sync to Active Directory. Agent B provisions on-premises applications such as SQL tables, LDAP directories and web services, through the ECMA Connector Host. One agent doing both jobs is not supported, so plan separate servers."}

**Servers.** Each ECMA host server needs Windows Server 2016 or later (the workbook's recommended [server standard](../b00-orientation/01-why-modernize-now.md#the-workbooks-server-standard) is 2019 or later), at least 3 GB of RAM and .NET Framework 4.7.2, plus the target's client software (the ODBC driver, for SQL).[^c05-ecma-sql] The host listens locally on HTTPS port 8585; its self-signed certificate is for testing only and expires in two years, so use a certificate from the program's CA in production, with a subject that matches the host name ([Book 07](../b07-pki/index.md) issues it).[^c05-onprem-arch] For high availability, Microsoft's pattern is one active and one passive agent per data center, with a manual failover.[^c05-onprem-arch]

**Licensing and roles.** Provisioning to on-premises applications is included in Entra ID P1 and above.[^c05-ecma-sql][^c05-gov-licensing] A Hybrid Identity Administrator installs and registers the agent; an Application Administrator or Cloud Application Administrator configures the application's provisioning.[^c05-ecma-sql]

**Government clouds.** GCC tenants use the commercial service.

### Moving a MIM connector

A connector that runs in MIM Sync today moves without rebuilding it.[^c05-automate-solutions] Export it from MIM, then import it into the ECMA Connector Host:[^c05-mim-export]

1. In the MIM Synchronization Service Manager, open **Management Agents**, select the connector, and choose **Export Management Agent**. Save the XML file.
2. Copy the XML file, the connector's DLL and any DLLs it depends on to the ECMA host server. After this, MIM Sync isn't needed for this connector.
3. Signed in as the account the ECMA host runs as, copy the DLLs into the host's connector folder:

```powershell
# On the ECMA host server, from the folder holding the exported files
Copy-Item -Path .\*.dll -Destination 'C:\Program Files\Microsoft ECMA2Host\Service\ECMA'
```

4. Run the configuration wizard, choose a new connector, and point it at the exported XML file:

```powershell
& 'C:\Program Files\Microsoft ECMA2Host\Wizard\Microsoft.ECMA2Host.ConfigWizard.exe'
```

5. In the Entra admin center, add the **On-premises ECMA app** gallery application, set provisioning to automatic, assign the agent, and set the tenant URL to `https://localhost:8585/ecma2host_<connector name>/scim` (the name is case-sensitive); then map attributes and assign users.[^c05-ecma-sql]
6. Test before the first cycle. Both the "Microsoft Entra Connect Provisioning Agent" and "Microsoft ECMA2Host" services must be running, and an agent can take 10 to 20 minutes to be ready after assignment:[^c05-ecma-troubleshoot]

```powershell
# On the ECMA host server: confirm the services, then test the host's connection to the target
Get-Service -DisplayName 'Microsoft*Provisioning Agent', 'Microsoft ECMA2Host' | Select-Object DisplayName, Status
& 'C:\Program Files\Microsoft ECMA2Host\Troubleshooting\TestECMA2HostConnection.ps1'
```

Microsoft's custom-connector guidance lists what the host doesn't use from a MIM connector: one object type and one partition only, no hierarchies, no full export and no concurrent operations.[^c05-ecma-custom] Check each exported connector against that list before retiring its MIM management agent, and run MIM and the host in parallel against a test copy of the target until the exports match.

## Native connectors

Where an HR source has a native connector (Workday, SAP SuccessFactors), it's an acceptable accelerator.[^c05-workday-scenarios] The API-driven pattern stays the reference implementation because it works for any source and because its middleware is where validation, provenance and reconciliation happen before the identity platform sees the record. A native connector bypasses that middleware, so those duties have to be supplied another way.

## Writeback: optional and one-way per attribute

Once inbound provisioning is proven, an optional outbound job can write identity-platform-mastered attributes the HR system wants to display (username, work email, work phone) back to Oracle HCM through its SCIM APIs.[^c05-oracle-tutorial][^c05-oracle-scim] Microsoft's guide builds that job on the Oracle Fusion ERP gallery connector, limited to the Update action, with every attribute the agency doesn't intend to write back removed from the mapping.[^c05-oracle-tutorial] Two rules keep it safe: no attribute is writable in both directions (Chapter 04), and nothing in the plan depends on writeback.


## Key takeaways

1. One provisioning path into the directory means one path to instrument.
2. Oracle Fusion Cloud HCM has no native Entra connector, so API-driven inbound provisioning is the pattern.
3. The middleware validates, sequences and reconciles every event, and it fails closed on a worker type it doesn't know.
4. The same feed can create cloud accounts in Entra ID or accounts in on-premises Active Directory, and which one a population uses changes as it moves.
5. Writeback is optional, comes last and goes one way for each attribute.

::: {.callout-tip}
## Continue the book
[← Previous: Chapter 04 — Attribute Authority](04-attribute-authority.md) · [Book index](index.md) · [Next: Chapter 06 — The Canonical Workforce Identity Model →](06-canonical-attribute-schema.md)
:::

[^c05-soa]: Microsoft Learn, "Transfer user Source of Authority (SOA) to Microsoft Entra ID," <https://learn.microsoft.com/en-us/entra/identity/hybrid/user-source-of-authority-overview> (accessed Oct 21, 2026).
[^c05-road]: Microsoft Learn, "Transition to the cloud" (Move to cloud HR provisioning), <https://learn.microsoft.com/en-us/entra/architecture/road-to-the-cloud-migrate> (accessed Oct 20, 2026).
[^c05-hisg]: Cybersecurity and Infrastructure Security Agency, *Hybrid Identity Solutions Guidance*, §1.4 (primary recommendation), §3.1.1–3.1.3 (security considerations: on-premises source of identity), §3.1.4 (cloud primary authentication; identity sync from existing on-premises onboarding), §3.1.5 (shift the primary source of identity to the cloud), <https://www.cisa.gov/resources-tools/services/hybrid-identity-solutions-guidance-hisg> (accessed Oct 31, 2026).
[^c05-api-concepts]: Microsoft Learn, "API-driven inbound provisioning concepts," <https://learn.microsoft.com/en-us/entra/identity/app-provisioning/inbound-provisioning-api-concepts> (accessed Oct 20, 2026).
[^c05-bulkupload-api]: Microsoft Learn, "Perform bulkUpload" (Microsoft Graph v1.0 API reference: rate limit and permissions), <https://learn.microsoft.com/en-us/graph/api/synchronization-synchronizationjob-post-bulkupload> (accessed Oct 20, 2026).
[^c05-grant-access]: Microsoft Learn, "Grant access to the inbound provisioning API," <https://learn.microsoft.com/en-us/entra/identity/app-provisioning/inbound-provisioning-api-grant-access> (accessed Oct 20, 2026).
[^c05-oracle-tutorial]: Microsoft Learn, "Configure Oracle Human Capital Management (HCM) for automatic user provisioning," <https://learn.microsoft.com/en-us/entra/identity/saas-apps/oracle-hcm-provisioning-tutorial> (accessed Oct 20, 2026).
[^c05-graph-deployments]: Microsoft Learn, "National cloud deployments" (Microsoft Graph): "If you're working in a Microsoft 365 GCC environment, continue using the worldwide endpoints," <https://learn.microsoft.com/en-us/graph/deployments> (accessed Oct 20, 2026).
[^c05-api-faqs]: Microsoft Learn, "Frequently asked questions about API-driven inbound provisioning," <https://learn.microsoft.com/en-us/entra/identity/app-provisioning/inbound-provisioning-api-faqs> (accessed Oct 20, 2026).
[^c05-cloudsync-gmsa]: Microsoft Learn, "Group Managed Service Accounts" (Microsoft Entra Cloud Sync), prerequisites for gMSA; using a custom gMSA account, <https://learn.microsoft.com/entra/identity/hybrid/cloud-sync/gmsa-cloud-sync> (accessed Nov 9, 2026).
[^c05-cloudsync-cmdlets]: Microsoft Learn, "Microsoft Entra provisioning agent gMSA PowerShell cmdlets," using Set-AADCloudSyncRestrictedPermissions, <https://learn.microsoft.com/entra/identity/hybrid/cloud-sync/how-to-gmsa-cmdlets> (accessed Nov 9, 2026).
[^c05-agent-prereq]: Microsoft Learn, "Prerequisites for Microsoft Entra Cloud Sync" (gMSA requirements; three active agents recommended; Tier 0 hardening), <https://learn.microsoft.com/en-us/entra/identity/hybrid/cloud-sync/how-to-prerequisites> (accessed Oct 20, 2026).
[^c05-plan-hr]: Microsoft Learn, "Plan cloud HR application to Microsoft Entra user provisioning," <https://learn.microsoft.com/en-us/entra/identity/app-provisioning/plan-cloud-hr-provision> (accessed Oct 20, 2026).
[^c05-hcm-extracts]: Oracle, *Oracle Fusion Cloud HCM: HCM Extracts*, "Introduction to HCM Extracts" (the main way to retrieve data in bulk; CSV among the output formats), <https://docs.oracle.com/en/cloud/saas/human-resources/fahex/introduction-to-hcm-extracts.html> (accessed Oct 20, 2026).
[^c05-atom]: Oracle, *REST API for Oracle Fusion Cloud HCM*, "Employee Feeds," <https://docs.oracle.com/en/cloud/saas/human-resources/farws/Employee_Atom_Feeds.html> (accessed Oct 20, 2026).
[^c05-oracle-emps]: Oracle, *REST API for Oracle Fusion Cloud HCM*, "Employees REST Endpoints" (deprecation notice) and "Workers REST Endpoints" (employee, contingent worker and pending worker types), <https://docs.oracle.com/en/cloud/saas/human-resources/farws/api-employees.html> and <https://docs.oracle.com/en/cloud/saas/human-resources/farws/api-workers.html> (accessed Oct 20, 2026).
[^c05-scim-rfc]: Internet Engineering Task Force, RFC 7644, *System for Cross-domain Identity Management: Protocol*, September 2015, §3.7 (bulk operations), <https://www.rfc-editor.org/rfc/rfc7644>; and RFC 7643, *SCIM: Core Schema*, September 2015, §4.3 (enterprise user extension), <https://www.rfc-editor.org/rfc/rfc7643> (accessed Oct 20, 2026).
[^c05-org-explorer]: Microsoft Learn, "Introducing Org Explorer" (available in Teams and Outlook; org information comes from Microsoft Entra ID and needs the manager relationship), <https://learn.microsoft.com/en-us/viva/people-in-viva/introducing-org-explorer> (accessed Oct 20, 2026).
[^c05-graph-user]: Microsoft Learn, "user resource type" (Microsoft Graph v1.0: `employeeType`, `employeeHireDate`, `employeeLeaveDateTime`, `employeeOrgData`), <https://learn.microsoft.com/en-us/graph/api/resources/user> (accessed Oct 20, 2026).
[^c05-admin-units]: Microsoft Learn, "Administrative units in Microsoft Entra ID," <https://learn.microsoft.com/en-us/entra/identity/role-based-access-control/administrative-units> (accessed Oct 20, 2026).
[^c05-oracle-scim]: Oracle, *REST API for Common Features in Oracle Fusion Cloud Applications*, "Get all users" (`/hcmRestApi/scim/Users`), <https://docs.oracle.com/en/cloud/saas/applications-common/25d/farca/op-hcmrestapi-scim-users-get.html> (accessed Oct 20, 2026).
[^c05-ora-ems]: Oracle, *Oracle Fusion Cloud HCM Integration with External Entitlement Management Systems* ("PersonID can vary across environments, so you must use PersonNumber"; "Do not use REST API to sync data from HCM"), <https://docs.oracle.com/en/applications/fusion-apps/fusion-human-capital-management/hcmintegration/index.html> (accessed Oct 25, 2026).
[^c05-ora-rest]: Oracle, *REST API for Oracle Fusion Cloud HCM*, "Workers REST Endpoints" (don't use REST APIs to detect data changes, use Atom feeds; HCM Data Loader and HCM Extracts for bulk), <https://docs.oracle.com/en/cloud/saas/human-resources/farws/api-workers.html> (accessed Oct 25, 2026).
[^c05-ora-dated]: Oracle, *REST API for Oracle Fusion Cloud HCM*, "Manage Date Effective Entries" ("future-dated events have the `updated` date attribute set to the effective start date"; "By default, no entries with updated date past the current date are returned"), <https://docs.oracle.com/en/cloud/saas/human-resources/farws/Handling_Date_Effective_Entry.html> (accessed Oct 25, 2026).
[^c05-ora-read]: Oracle, *REST API for Oracle Fusion Cloud HCM*, "Read a Feed" (`updated-min`, `updated-max`, `published-min`, `published-max`; `archive=yes`), <https://docs.oracle.com/en/cloud/saas/human-resources/farws/Reading_a_Feed.html> (accessed Oct 25, 2026).
[^c05-ora-poll]: Oracle, *REST API for Oracle Fusion Cloud HCM*, "Poll a Feed" (process future-dated events when effective, using the `updated` date, or immediately, using the `published` date), <https://docs.oracle.com/en/cloud/saas/human-resources/farws/Polling_a_Feed.html> (accessed Oct 25, 2026).
[^c05-ora-purge]: Oracle, *REST API for Oracle Fusion Cloud HCM*, "Manage Archive and Purge Settings" (defaults of 60 days for archive and 90 days for purge), <https://docs.oracle.com/en/cloud/saas/human-resources/farws/Manage_Archive_and_Purge_Settings.html> (accessed Oct 25, 2026).
[^c05-ora-oauth]: Oracle, *REST API for Oracle Fusion Cloud HCM*, "Configure OAuth" (authorization code, authorization code with PKCE and JWT user assertion for Fusion Applications paths; client credentials only for Spectra services; client assertion recommended over client secret), <https://docs.oracle.com/en/cloud/saas/human-resources/farws/configure_oauth.html> (accessed Oct 25, 2026).
[^c05-lcw-exec]: Microsoft Learn, "Lifecycle workflow execution conditions and scheduling" (no automatic three-day catch-up window in new time-based workflows; existing ones keep it), <https://learn.microsoft.com/en-us/entra/id-governance/lifecycle-workflow-execution-conditions> (accessed Jan 2, 2027).
[^c05-pws-appb]: Office of Personnel Management, Solicitation 24322626R0007, *Federal HRIT Modernization*, Amendment 4 (December 11, 2025), Performance Work Statement Appendix B, *Required Data Migration and System Integrations* (pp. 82–83: persistent system connections integrated with the OPM-hosted API Management solution, enforcing OAuth 2.0, rate limiting and IP filtering; exceptions approved in writing by the CO and COR), SAM.gov, <https://sam.gov/workspace/contract/opp/8cfe1844758c4fb2b10f5ef192b62f89/view> (accessed Oct 25, 2026).
[^c05-provlist]: Microsoft Learn, "List provisioningObjectSummary," Microsoft Graph v1.0 (`GET /auditLogs/provisioning`; least-privileged application permissions `AuditLog.Read.All` and `Directory.Read.All`), <https://learn.microsoft.com/en-us/graph/api/provisioningobjectsummary-list?view=graph-rest-1.0> (accessed Oct 25, 2026).
[^c05-mim-support]: Microsoft Learn, "Microsoft Identity Manager 2016 news and updates" (end of support moved from January 13, 2026 to January 9, 2029), <https://learn.microsoft.com/microsoft-identity-manager/microsoft-identity-manager-2016> (accessed Nov 9, 2026).
[^c05-onprem-arch]: Microsoft Learn, "Microsoft Entra on-premises application identity provisioning architecture" (components, outbound-only connections, the host's HTTPS endpoint and certificate, high availability, agent updates), <https://learn.microsoft.com/entra/identity/app-provisioning/on-premises-application-provisioning-architecture> (accessed Nov 9, 2026).
[^c05-onprem-scim]: Microsoft Learn, "Microsoft Entra on-premises application provisioning to SCIM-enabled apps," <https://learn.microsoft.com/entra/identity/app-provisioning/on-premises-scim-provisioning> (accessed Nov 9, 2026).
[^c05-ecma-sql]: Microsoft Learn, "Provisioning users into SQL based applications" (prerequisites, supported databases, licensing, roles, gallery application and tenant URL), <https://learn.microsoft.com/entra/identity/app-provisioning/on-premises-sql-connector-configure> (accessed Nov 9, 2026).
[^c05-ecma-ldap]: Microsoft Learn, "Configuring Microsoft Entra ID to provision users into LDAP directories" (supported directories; AD DS not supported; groups not provisioned; separate agents for cloud sync), <https://learn.microsoft.com/entra/identity/app-provisioning/on-premises-ldap-connector-configure> (accessed Nov 9, 2026).
[^c05-ecma-ps]: Microsoft Learn, "Provisioning users into applications using PowerShell," <https://learn.microsoft.com/entra/identity/app-provisioning/on-premises-powershell-connector> (accessed Nov 9, 2026).
[^c05-ecma-ws]: Microsoft Learn, "Provisioning with the web services connector," <https://learn.microsoft.com/entra/identity/app-provisioning/on-premises-web-services-connector> (accessed Nov 9, 2026).
[^c05-prov-known-issues]: Microsoft Learn, "Known issues for provisioning in Microsoft Entra ID" (on-premises application provisioning: unsupported attributes and objects, fixed interval, agent updates, agent sharing), <https://learn.microsoft.com/entra/identity/app-provisioning/known-issues> (accessed Nov 9, 2026).
[^c05-prov-interval]: Microsoft Learn, "Configure automatic user provisioning to an application" (later cycles every 40 minutes), <https://learn.microsoft.com/entra/identity/app-provisioning/configure-automatic-user-provisioning-portal> (accessed Nov 9, 2026).
[^c05-gov-licensing]: Microsoft Learn, "Microsoft Entra ID Governance licensing fundamentals" ("Automated provisioning to on-prem apps" included from P1), <https://learn.microsoft.com/entra/id-governance/licensing-fundamentals> (accessed Nov 9, 2026).
[^c05-mim-export]: Microsoft Learn, "Export a Microsoft Identity Manager connector for use with the Microsoft Entra ECMA Connector Host," <https://learn.microsoft.com/entra/identity/app-provisioning/on-premises-migrate-microsoft-identity-manager> (accessed Nov 9, 2026).
[^c05-ecma-troubleshoot]: Microsoft Learn, "Troubleshoot on-premises application provisioning," <https://learn.microsoft.com/entra/identity/app-provisioning/on-premises-ecma-troubleshoot> (accessed Nov 9, 2026).
[^c05-ecma-custom]: Microsoft Learn, "Provisioning with the custom connectors" (capabilities that differ between MIM and the provisioning agent), <https://learn.microsoft.com/entra/identity/app-provisioning/on-premises-custom-connector> (accessed Nov 9, 2026).
[^c05-api-quickstarts]: Microsoft Learn, "Quickstart for API-driven inbound provisioning with cURL" (`202 Accepted`; results in the provisioning logs), <https://learn.microsoft.com/entra/identity/app-provisioning/inbound-provisioning-api-curl-tutorial>, and "Quickstart API-driven inbound provisioning with Graph Explorer" (verify processing through the provisioning logs API), <https://learn.microsoft.com/entra/identity/app-provisioning/inbound-provisioning-api-graph-explorer> (accessed Nov 9, 2026).
[^c05-sync-scim]: Microsoft Learn, "SCIM synchronization with Microsoft Entra ID" (SCIM from an HCM system to Entra ID and AD, with a predefined schema for common attributes), <https://learn.microsoft.com/entra/architecture/sync-scim> (accessed Nov 9, 2026).
[^c05-employeeid-match]: Microsoft Learn, "Index the employeeId attribute in Active Directory to improve provisioning performance" (`employeeId` is the default matching property for inbound provisioning to AD), <https://learn.microsoft.com/entra/identity/app-provisioning/index-employeeid-attribute-entra-id-to-active-directory>, and "Microsoft Entra HR provisioning timeouts" (matching searches AD for an existing account), <https://learn.microsoft.com/entra/identity/app-provisioning/hr-intermittent-timeouts-slow-performance> (accessed Nov 9, 2026).
[^c05-clear-attrs]: Microsoft Learn, "Clear attribute values" (preview; an omitted attribute with null flow enabled is cleared; send the complete record in every request), <https://learn.microsoft.com/entra/identity/app-provisioning/clear-attribute-values> (accessed Nov 9, 2026).
[^c05-automate-intro]: Microsoft Learn, "Automate identity provisioning to applications introduction" (hybrid topology: the provisioning service creates the account in AD DS, then Cloud Sync provisions it to Entra ID), <https://learn.microsoft.com/entra/architecture/automate-provisioning-to-applications-introduction> (accessed Nov 9, 2026).
[^c05-expressions]: Microsoft Learn, "Reference for writing expressions for attribute mappings in Microsoft Entra Application Provisioning" (`Switch`), <https://learn.microsoft.com/entra/identity/app-provisioning/functions-for-customizing-application-data>, and "Workday Expression Mapping Functions for Microsoft Entra ID Provisioning" (OU assignment on `parentDistinguishedName`), <https://learn.microsoft.com/entra/identity/app-provisioning/workday-expression-mapping-functions-guide> (accessed Nov 9, 2026).
[^c05-hr-manager]: Microsoft Learn, "Troubleshoot manager update issues with HR provisioning" (AD `manager` holds the manager's DN; the manager record is processed first), <https://learn.microsoft.com/entra/identity/app-provisioning/hr-manager-update-issues> (accessed Nov 9, 2026).
[^c05-what-is-provisioning]: Microsoft Learn, "What is provisioning with Microsoft Entra ID?" (app provisioning to on-premises applications over SCIM, LDAP, SQL and SOAP or REST, without opening firewalls), <https://learn.microsoft.com/entra/id-governance/what-is-provisioning> (accessed Nov 9, 2026).
[^c05-automate-solutions]: Microsoft Learn, "Solutions to automate identity provisioning to applications" (the provisioning service reuses connectors built for MIM without a MIM Sync deployment), <https://learn.microsoft.com/entra/architecture/automate-provisioning-to-applications-solutions> (accessed Nov 9, 2026).
[^c05-workday-scenarios]: Microsoft Learn, "Govern on-premises Active Directory users that are provisioned from and managed in Workday," <https://learn.microsoft.com/entra/id-governance/scenarios/provision-workday-to-active-directory>, and "Govern cloud users that are provisioned from and managed in Workday," <https://learn.microsoft.com/entra/id-governance/scenarios/provision-workday-to-entra> (accessed Nov 9, 2026).
