---
title: "Appendix C — The Enterprise Entity Model"
description: "A reference for every kind of thing the program governs: people, devices, network objects, workloads, applications and services, data, non-person identities, trust objects, security controls, automation and AI, and suppliers. For each class, the authority that owns its facts and the book that covers it; the minimum attributes every governed entity carries; the identifiers that join the systems of record; one lifecycle mapped onto each class's own; the relationship vocabulary; and how a business service is composed of entities."
doc-type: workbook-chapter
audience: [Executive, Technical, Customer]
family: b13-governance
book: B13
part: Appendix
series-order: 92
status: draft
lifecycle: active
tiers_adopted: []
lifecycle_review: 2027-06-01
---

# Appendix C — The Enterprise Entity Model

*Everything that can be authenticated, authorized, addressed, encrypted, monitored or trusted has an identity. People are only one class of it.*

::: {.callout-note}
## In this appendix
The program governs far more than people. [Chapter 03](03-one-authoritative-record.md) set the rule that every fact has one authoritative origin, and named the authorities for workers, devices and declared infrastructure. This appendix extends that rule to every class of thing the program governs, as one reference the other books can point to. It doesn't repeat them: each class links to the book that covers it. It gives the terms, the entity classes and their authorities, the minimum attributes, the identifiers that join one system of record to another, one lifecycle mapped onto each class's own, the relationship vocabulary, and a worked example of a business service composed of entities. The model is the program's design *(design guidance)*; the federal sources behind each piece are cited where it is used.
:::

The model is a **federated graph**, not one database. Each authoritative system stays responsible for its own facts; relationships and evidence connect them. The governed record of [Chapter 03](03-one-authoritative-record.md#who-is-authoritative-for-what) holds which system is authoritative for what, and the drift engine of [Chapter 06](06-the-drift-engine.md) compares each copy with its authority.

![The enterprise entity model: each class of entity has its own authoritative system, the governed record holds the authority map and the relationship vocabulary, and evidence ties every entity and relationship back to its source.](../../images/diagrams/b13-governance/svg/appC-federated-entity-graph.svg){#fig-appC-federated-entity-graph fig-alt="Diagram, left to right. Seven authoritative systems are stacked on the left: the HR system of record for people, the naming and addressing plane for devices and network objects, the owner-declared service record for applications and services, the PKI and secrets platforms for trust objects, the identity platform and privileged access manager for access and non-person identities, infrastructure as code and the cloud inventories for cloud resources, and the supplier and contract record for external parties. Each points to the governed record in the middle, which holds which system owns each fact, the federated identifiers and the relationship vocabulary. On the right, the record feeds derived copies (the CMDB, the directory and dashboards, reconciled and never corrective) and the drift engine, which compares each copy with its authority; a mismatch is a finding with an owner. The drift engine produces evidence records keyed to identity plus time, which cite the source and version back to the governed record."}

## Terms {#terms}

Governed entity
: Anything the program names, owns and controls through its lifecycle: a person, a device, a DNS name, an application, a database, a certificate, a service principal, a dataset, a supplier connection. The workbook uses this term for the broad idea *(design guidance)*.

Authority
: The one system allowed to establish a fact about an entity, also called its system of record. A copy of the fact in another system is derived, however often it is read ([Chapter 03](03-one-authoritative-record.md#who-is-authoritative-for-what); [Book 03, Chapter 04](../b03-hr-identity/04-attribute-authority.md#authoritative-versus-derived-attributes)).

Projection
: A derived copy assembled for a purpose, such as the CMDB for workflow or a dashboard for reporting. It is reconciled against the authority and never corrects it ([Book 15, Chapter 07](../b15-day2-operations/07-the-cmdb-and-asset-identity.md#the-cmdb-is-a-projection-not-the-authority); [WD-191](../../about/decision-register.md#wd-191)).

Federated identifier
: The identifier each system of record gives an entity, recorded beside the others so that one entity can be followed across systems without making any one of them the master of all ([below](#federated-identifiers)).

Relationship
: A typed, directed, sourced and dated link between two entities, such as an application that reads a database ([below](#relationships)).

Endpoint
: Kept in its narrow sense: a device ([Book 05](../b05-devices/index.md)), or a private endpoint that gives a cloud service a private address ([Book 08, Chapter 07](../b08-ddi/07-cloud-private-endpoints-and-ipam.md)). The broad idea, anywhere identity, policy or trust terminates, is a governed entity.

## The entity classes {#entity-classes}

Each class has one authority for the facts that define it. The authority named here is the program's recommendation; where a book already sets it, the book is the source *(design guidance)*.

| Class | Examples | Authority for its defining facts | Where the workbook covers it |
|---|---|---|---|
| People | Employees, contractors, affiliates, administrators, approvers | The HR system of record; for workers outside it, one authority per fact under an accountable federal sponsor | [Book 03](../b03-hr-identity/index.md), Chapters 04 and 06 |
| Devices | Workstations, servers, virtual machines, mobile devices, printers, appliances | The asset-lifecycle registry for the device's existence and class; the naming and addressing plane for its name and address; device management enrolls and enforces | [Chapter 03](03-one-authoritative-record.md#who-is-authoritative-for-what); [Book 05](../b05-devices/index.md); [Book 15, Chapter 07](../b15-day2-operations/07-the-cmdb-and-asset-identity.md) |
| Network objects | DNS names and zones, IP addresses, DHCP scopes, subnets, segments, SASE edges | The naming and addressing plane (DNS, DHCP and IPAM) | [Book 08](../b08-ddi/index.md); [Book 09](../b09-network/index.md) |
| Cloud resources | Tenants, subscriptions, accounts, resource groups, virtual networks, key vaults, storage, clusters | Declared infrastructure in the infrastructure-as-code repository; each cloud's own inventory for what is running | [Book 10](../b10-cloud-boundary/index.md); [Chapter 03](03-one-authoritative-record.md#who-is-authoritative-for-what) |
| Applications and services | Custom, commercial and SaaS applications, APIs, integration endpoints, business services | The application or service record its accountable owner declares; the CMDB projects it ([WD-191](../../about/decision-register.md#wd-191)) | [Book 18](../b18-application-modernization/index.md); [Book 15, Chapter 07](../b15-day2-operations/07-the-cmdb-and-asset-identity.md) |
| Data | Databases, schemas, data stores, file shares, datasets, data exchanges | The data store's owner, through the application or service record; classification from the data protection program | [Book 06](../b06-data-platform/index.md); [Book 12, Chapter 09](../b12-security-operations/09-data-protection-and-classification.md) |
| Non-person identities | Service accounts, managed service accounts, managed identities, service principals, automation accounts | The identity platform for the identity; its accountable human owner for whether it should exist | [Non-Person Identity guide](../guides/non-person-identity-implementation.md); [Service Account Migration guide](../guides/service-account-migration.md); [Book 04, Chapter 05](../b04-access/05-applications-and-workload-identities.md) |
| Trust objects | Certification authorities, certificates, keys, secrets, trust stores | The issuing CA and the certificate lifecycle platform for certificates; each key or secret service for its keys and secrets | [Book 07](../b07-pki/index.md); [Book 13, Chapter 14](14-application-secret-and-configuration-governance.md) |
| Access and security controls | Roles, groups, policies, entitlements, privileged accounts, detection rules, exceptions | The governed record for the intended state (policy as code); the identity platform and privileged access manager for what is granted now | [Book 04](../b04-access/index.md); [Book 12](../b12-security-operations/index.md) |
| Automation and AI | Scripts, pipelines, runbooks, AI agents and their identities, tool connections | The automation's or agent's sponsor, through the record; the identity platform for its identity | [Book 17](../b17-ai-identity/index.md) |
| Suppliers and external parties | Vendors, cloud providers, partners, interagency connections, external APIs | The contract and supplier record; the provider's authorization for its inherited controls | [Book 14](../b14-compliance/index.md); [Book 03, Chapter 15](../b03-hr-identity/15-external-partner-identity.md) |

: The entity classes and their authorities {.striped .hover}

M-19-17 asks agencies to manage the lifecycle of devices, non-person entities, robotic process automation and AI, and to bind, update, revoke and destroy their credentials.[^apc-m1917] The workbook's coverage of that requirement is tracked in the [M-19-17 crosswalk](../../reference/m-19-17-ficam-crosswalk.md).

## Minimum attributes {#minimum-attributes}

Every governed entity carries the same minimum set, whatever its class. Each attribute has an authority of its own, which is not always the entity's authority: an application's owner is set by the portfolio, its certificate by the PKI *(design guidance)*.

| Attribute | Meaning | Usually set by |
|---|---|---|
| Identifier | The identifier the entity's authority gives it, plus the [federated identifiers](#federated-identifiers) from other systems | The entity's authority |
| Class | One of the classes above | The record |
| Owner | The accountable person, and the team that operates it | The record, from the sponsoring organization |
| Purpose | The mission, business or technical reason it exists | The owner |
| Lifecycle state | One of the [universal states](#lifecycle), with its class-specific state | The entity's authority |
| Location | Physical site, network zone, cloud tenant or region, or logical placement | The naming and addressing plane, the cloud inventory or the location record |
| Relationships | Typed links to the entities it depends on and that depend on it | The evidence map ([Book 18, Chapter 02](../b18-application-modernization/02-triaging-the-portfolio.md#recording-dependencies-as-an-evidence-map)) |
| Trust | The credentials, certificates and keys it presents or relies on | The identity platform and the PKI |
| Access policy | Who or what may use it, under what conditions | Policy as code in the record |
| Evidence | The records that prove its current state: approvals, configuration, reviews, telemetry | The evidence contract ([Book 12, Chapter 02](../b12-security-operations/02-the-evidence-contract.md)) |

: The minimum attributes of a governed entity {.striped .hover}

NIST's configuration management guide notes that some inventory elements, among them unique identifiers, system association and the component's owner, still have to be entered by people even when discovery tools populate the rest.[^apc-sp800128] Those human-decided attributes are the ones this table gives an owner; they are why discovery alone can't be the authority.

## Authority and reconciliation {#authority}

Four rules apply to every class *(design guidance)*:

1. **One authority per fact.** A fact has exactly one system allowed to establish it ([Chapter 03](03-one-authoritative-record.md#who-is-authoritative-for-what); [Book 00, Chapter 04](../b00-orientation/04-the-principles.md#principle-1)).
2. **Projections never correct their source.** Where a projection, such as the CMDB, disagrees with the authority, the projection is wrong by definition and the disagreement is a finding ([Book 15, Chapter 07](../b15-day2-operations/07-the-cmdb-and-asset-identity.md#the-cmdb-is-a-projection-not-the-authority); [WD-191](../../about/decision-register.md#wd-191)).
3. **Corrections flow upstream.** A wrong copy is fixed at the owning source or in the derivation rule, never by a hand edit of the copy ([Book 03, Chapter 04](../b03-hr-identity/04-attribute-authority.md#authoritative-versus-derived-attributes)).
4. **Disagreement is drift.** The drift engine compares each copy with its authority on a schedule, and every mismatch is a finding with an owner ([Chapter 06](06-the-drift-engine.md)).

## Federated identifiers {#federated-identifiers}

No single system holds every identifier, and the program doesn't build one that would. The record holds a crosswalk: for each entity, the identifier each system gives it *(design guidance)*.

| Class | Identifier from its authority | Identifiers in other systems the record cross-references |
|---|---|---|
| People | The HR system's worker identifier | The directory's employee ID attribute and object identifier; the PIV card's identifiers; the privileged access manager's account entries |
| Devices | The asset-lifecycle registry's asset identifier | The DNS name and IP address; the directory's device identifier; the device-management identifier; the certificate it holds |
| Network objects | The fully qualified DNS name; the IP address and its subnet | The CMDB configuration item; the cloud resource that owns a private endpoint |
| Cloud resources | The cloud's resource identifier (an Azure resource ID, an AWS ARN, an OCI OCID) | The infrastructure-as-code address; the CMDB configuration item |
| Applications and services | The portfolio or service record's identifier | The app registration's application ID; the CMDB service; the evidence map's entity ID |
| Non-person identities | The identity platform's object identifier | The account's name in the directory; the owning application's portfolio identifier |
| Trust objects | The certificate's issuer and serial number; the key's identifier in its vault | The certificate lifecycle platform's object; the host or application that presents it |

: Identifiers the record joins {.striped .hover}

The join key for evidence is the authoritative identity plus time: an evidence record names the entity by its authority's identifier and the moment it describes ([Book 12, Chapter 02](../b12-security-operations/02-the-evidence-contract.md#the-join-key-authoritative-asset-identity-plus-time); [Book 15, Chapter 07](../b15-day2-operations/07-the-cmdb-and-asset-identity.md#the-join-key-identity-plus-time)).

## One lifecycle, mapped onto each class's own {#lifecycle}

The program uses one set of lifecycle states for reporting across classes, and maps each class's own lifecycle onto it. The class-specific lifecycles stay authoritative: this table is a translation, not a replacement *(design guidance)*.

| Universal state | People ([Book 03, Ch 08](../b03-hr-identity/08-joiner-mover-leaver.md)) | Non-person identities ([NPI guide](../guides/non-person-identity-implementation.md)) | Certificates ([Book 07, Ch 08](../b07-pki/08-lifecycle-monitoring-and-decommissioning.md)) | Applications ([Book 18, Ch 02](../b18-application-modernization/02-triaging-the-portfolio.md)) |
|---|---|---|---|---|
| Requested | Pre-hire or sponsorship | Request with an owner | Request | Proposed |
| Approved | Personnel action approved | Request approved | Approved for issuance | Funded and approved |
| Active | Joiner complete | Created and in use | Issued and installed | In production |
| Changed | Mover | Rotated or re-scoped | Renewed or re-keyed | Modernized under a disposition |
| Suspended | Leave or suspension | Disabled pending review | — | Frozen |
| Retired | Leaver | Disabled after its end date | Revoked or expired | Retired |
| Disposed | Records kept per schedule | Deleted after the retention period | Removed from the inventory, evidence kept | Decommissioned, data retained or destroyed per schedule |

: The universal lifecycle and each class's own {.striped .hover}

Evidence outlives the entity. Disposal ends the entity, not its records: retention follows [Chapter 13](13-records-evidence-and-retention.md).

## The relationship vocabulary {#relationships}

Relationships use the evidence map's model from [Book 18, Chapter 02](../b18-application-modernization/02-triaging-the-portfolio.md#recording-dependencies-as-an-evidence-map): each one is typed, directed, sourced and dated, and records whether it was observed, documented, planned or historical. The schema behind it, [`data/schemas/evidence-map.schema.json`](https://github.com/WhalerMike/modernization-workbook/blob/main/data/schemas/evidence-map.schema.json), defines the seven kinds Book 18 started with and the six the entity model adds, and its check limits which entity types each kind may join *(design guidance)*:

| Kind | From → to | Status |
|---|---|---|
| reads, writes | Application → data store | In the schema |
| feeds | Data store or exchange → data store or exchange | In the schema |
| calls | Application → application or API | In the schema |
| governs | Governance document or rule → any entity | In the schema |
| replaces | New entity → the entity it supersedes | In the schema |
| contains | Data store → data element | In the schema |
| contains | Service → its parts | In the schema |
| runs_on | Workload or application → device or cloud resource | In the schema |
| resolves_to | DNS name → address or resource | In the schema |
| authenticates_with | Any entity → identity or trust object | In the schema |
| depends_on | Service → any entity it can't run without | In the schema |
| monitored_by | Any entity → telemetry source or detection rule | In the schema |
| evidenced_by | Any entity or relationship → evidence record | In the schema |

: Relationship kinds {.striped .hover}

Ownership isn't a relationship here: owner is an attribute of every entity, as it already is in the schema.

## A business service as composed entities {#service-composition}

A business service is a governed bundle: people, applications, data, devices, network paths, trust objects and suppliers, joined by relationships, each with its own authority. The example is illustrative, and the same service is a sample evidence map, [`examples/evidence-maps/sample-service.yml`](https://github.com/WhalerMike/modernization-workbook/blob/main/examples/evidence-maps/sample-service.yml) *(design guidance)*.

**A public-facing case service.** The service record names its owner and purpose. It **contains** a web application and a case-management application. The web application **runs_on** a cloud workload, **resolves_to** through a public DNS name, and **authenticates_with** a TLS certificate from the certificate lifecycle platform. The case-management application **reads** and **writes** a database on an Arc-enabled SQL Server, **authenticates_with** a managed identity, and **calls** a supplier's address-validation API. Caseworkers, from the HR system of record, reach it through Conditional Access; its administrators reach the database server through the privileged access manager. Every component is **monitored_by** a telemetry source, and the service's authorization package is **evidenced_by** the evidence records for each.

Asking the graph "what breaks if this certificate expires?" or "which services lose a dependency if this supplier's connection ends?" is then a query over relationships, not a search through documents. That is what the dependency criterion in [Book 18's triage](../b18-application-modernization/02-triaging-the-portfolio.md#recording-dependencies-as-an-evidence-map) and the impact analysis in [Chapter 04](04-change-control-and-provenance.md) need.

## What the model supports in federal requirements {#requirements}

The model supports these requirements; it doesn't by itself satisfy any of them. The agency sets each control's parameters, and the assessor decides. [Appendix A](appendix-a-requirements-mapping.md) maps the controls in full.

- **NIST SP 800-53 CM-8, system component inventory.** The entity classes, the minimum attributes and the owner attribute provide inventory evidence for it; SP 800-128 describes the inventory's elements.[^apc-sp800128]
- **AC-2, account management**, for people and non-person identities; **SC-17**, for certificates; **SA-9**, for external services ([Appendix A](appendix-a-requirements-mapping.md)).
- **OMB M-19-17**, for the lifecycle of devices, non-person entities, automation and AI.[^apc-m1917]
- **NIST SP 800-207**, whose tenets treat every data source and computing service as a resource and grant access per session.[^apc-sp800207] Each resource has to be known before access to it can be evaluated.

## What this appendix leaves out {#out-of-scope}

- **One master inventory.** The model doesn't replace the HR system, the naming plane, the CMDB, the PKI, the identity platform, the privileged access manager, the cloud inventories or the data catalog. It records how each contributes authoritative identity.
- **Communications services.** Telephony, SIP trunks, contact-center platforms, interactive voice response and call recording are entities like any other, but no book yet gives their patterns. They would need their own chapter or guide.

## Status and review

**Draft.** The model is the program's design. Facts carried from other chapters rely on those chapters' verification logs; the three federal sources cited here were read on the dates their notes give. The [verification log](https://github.com/WhalerMike/modernization-workbook/blob/main/docs/books/b13-governance/_verification/appendix-c-enterprise-entity-model.md) lists every claim.

## Continue the book

Back to [Chapter 03 — One Authoritative Record](03-one-authoritative-record.md) · [Appendix A — Requirements mapping](appendix-a-requirements-mapping.md) · [Book 13 index](index.md)

[^apc-m1917]: Office of Management and Budget, M-19-17, *Enabling Mission Delivery through Improved Identity, Credential, and Access Management*, May 21, 2019, §IV, "Architecture," <https://www.whitehouse.gov/wp-content/uploads/2019/05/M-19-17.pdf> (accessed Nov 2, 2026).
[^apc-sp800128]: National Institute of Standards and Technology, SP 800-128, *Guide for Security-Focused Configuration Management of Information Systems*, August 2011 (includes updates as of October 10, 2019), §2.3.4 (Component Inventory) and §3.1.2, <https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-128.pdf> (accessed Oct 21, 2026).
[^apc-sp800207]: National Institute of Standards and Technology, SP 800-207, *Zero Trust Architecture*, August 2020, section 2.1 (tenets), <https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-207.pdf> (accessed Oct 20, 2026).
