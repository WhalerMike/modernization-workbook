---
title: "Glossary"
subtitle: "The workbook's terms that mean more than one thing, its kinds of page, and the short forms it uses"
description: "Research draft: the Federal Modernization Workbook's site-wide glossary. It says what \"the program\", FMP and FMW mean, separates the meanings of MSA, ZTA and baseline, names the kinds of page (book, guide, explainer, developer workbook, project plan, learning path, kit, pack), defines WD and recommendation, KSI, ATO and ISSO, and expands the short forms the first pages use. Each entry links Microsoft Learn or the primary source where one defines the term, and the workbook page that carries it."
research-status: draft
research-type: reference
research-book: "Books 00–20 and guides"
date-modified: 2026-11-30
last-reviewed: 2026-11-30
---

# Glossary {.unnumbered}

Some words in the workbook mean more than one thing, and a few short forms appear before any page spells them out. This page sets them side by side. Where Microsoft Learn or a federal source defines a term, the entry links it; the workbook's own terms link the page that carries them. Book 09 keeps its own network and transport glossary, [Book 09, Appendix C](../books/b09-network/appendix-c-glossary.md); this page doesn't repeat it.

## The program, FMP and FMW {#the-program}

The program
: The modernization program an agency runs when it adopts the workbook. The books illustrate it with a model, the Federal Modernization Program, chartered in [Book 00, Chapter 03](../books/b00-orientation/03-the-charter.md). The model is an illustration, not a real agency's program. Its prerequisites, phases, gates and standards are the workbook's recommendations, which an adopting agency follows or changes ([Book 00, Chapter 02](../books/b00-orientation/02-how-to-use-this-workbook.md#the-program)). Where a page says "the program's GCC tenant" or "the program's AWS estate", read it as the adopting agency's tenant or estate as the model describes it.

FMP
: Federal Modernization Program, the model program. The short form names its governed documents (`FMP_NNN_Short_Title_vMajor.Minor.md`, [Book 00, Chapter 07](../books/b00-orientation/07-who-runs-the-program.md)) and the example kits' commands, such as the Start Kit's `Get-FMPForestTopology` ([Book 00, Chapter 08](../books/b00-orientation/08-pre-flight-and-assessment.md)) and `fmp zta`.

FMW
: Federal Modernization Workbook, this site. The short form names the site's own tooling: its theme files, the `\FMW\` scheduled-task folder on the platform host and the `Fmw` PowerShell modules of the Microsoft automation kit.

## Managed service accounts, and the other MSAs {#managed-service-accounts}

"MSA" has three unrelated meanings. The workbook avoids the bare form and says which one it means.

Managed service account (Microsoft's term)
: Microsoft's family of Active Directory service accounts whose passwords the system manages. Learn's overview of on-premises service accounts compares them with user accounts used as services: [Secure on-premises service accounts](https://learn.microsoft.com/entra/architecture/service-accounts-on-premises).

sMSA (standalone managed service account)
: The original managed service account, bound to one computer. Microsoft's pages sometimes call it just "MSA". The workbook calls it an sMSA, and its decision path replaces one with a gMSA: [Secure standalone managed service accounts](https://learn.microsoft.com/entra/architecture/service-accounts-standalone-managed) on Learn; the [Service Accounts guide](../books/guides/service-account-migration.md).

gMSA (group managed service account)
: A managed service account that several servers can use, with a password Active Directory generates and rotates; the servers allowed to retrieve it are named on the account. Learn: [Group managed service accounts overview](https://learn.microsoft.com/windows-server/identity/ad-ds/manage/group-managed-service-accounts/group-managed-service-accounts/group-managed-service-accounts-overview).

dMSA (delegated managed service account)
: The Windows Server 2025 managed service account, which can also take over from an existing service account during a migration. Learn: [Delegated managed service accounts overview](https://learn.microsoft.com/windows-server/identity/ad-ds/manage/delegated-managed-service-accounts/delegated-managed-service-accounts-overview).

The managed service account standard
: The workbook's recommended standard for gMSAs and dMSAs: names, where they live in Active Directory, who may retrieve the password, who approves a request and who runs the writes. In this workbook "managed service account" means a gMSA or a dMSA. The standard is in [The Managed Service Account Standard](../books/guides/msa-request-pack.md#msa-standard), with its reasons and options in recommendations WD-159 to WD-189 of the [Decision Register](../about/decision-register.md#wd-159). The page's anchors (`#msa-standard`, `#msa-standard-setup` and the like) and the request pack's name keep the short form because published decks, Word files and kit output link them.

Microsoft account (a consumer account)
: A personal Microsoft account, such as an Outlook.com sign-in, which Microsoft's identity pages also abbreviate MSA. It isn't a service account. Learn: [Add Microsoft account as an identity provider](https://learn.microsoft.com/entra/external-id/microsoft-account). The workbook meets it as one of the identity providers B2B collaboration accepts for guests ([Book 02, Chapter 10](../books/b02-identity/10-migrating-and-governing.md)) and in the 2023 Exchange Online intrusion, where tokens signed with a consumer-account signing key reached enterprise mail ([Book 11, Chapter 02](../books/b11-zero-trust/02-governance-principles.md)).

## Zero Trust and "ZTA" {#zta}

Zero Trust architecture (NIST SP 800-207)
: NIST's definition: no implicit trust based on network location or asset ownership, with each access decided per request. Source: NIST, [SP 800-207, *Zero Trust Architecture*](https://doi.org/10.6028/NIST.SP.800-207). The workbook reads it, with CISA's Zero Trust Maturity Model and OMB M-22-09, in [Book 11, Chapter 03](../books/b11-zero-trust/03-what-the-mandates-require.md).

Zero Trust Assessment (Microsoft's tool)
: Microsoft's open-source PowerShell module, `ZeroTrustAssessment`, that tests a tenant against hundreds of configuration items aligned with the Zero Trust pillars and guides remediation. Learn: [Zero Trust Assessment overview](https://learn.microsoft.com/security/zero-trust/assessment/overview). The workbook compares it with CISA's ScubaGear in [Book 11, Chapter 05](../books/b11-zero-trust/05-two-assessment-tools.md#the-zero-trust-assessment).

The ZTA closure update
: The workbook's November 2026 update that adds guidance for the families of finding such assessments keep raising. It is tracked item by item in [Zero Trust Closure Coverage](zta-closure-coverage.md). It measures the workbook's guidance, not any tenant.

## Baseline {#baseline}

The baseline edition
: Release 2.0 (edition 2026.11.5), the edition the books were checked and approved at; a page labeled Baseline is complete, checked against every other book and approved by the workbook's editor ([Archive](../about/archive.md#edition-2026-11-5); [Sources and Verification](../about/sources-and-verification.md#status-labels)).

The server minimum
: The workbook's recommended server standard: Windows Server 2019 at minimum, with Windows Server 2016 out of production by its end of support ([Book 00, Chapter 01](../books/b00-orientation/01-why-modernize-now.md#the-workbooks-server-standard)). It is a recommendation, not a requirement.

Control baselines (NIST SP 800-53B) and the FedRAMP Moderate baseline
: NIST SP 800-53B sets low, moderate and high control baselines, and a system starts from the one for its impact level and tailors it. FedRAMP authorizes cloud services against its Moderate baseline, which under the 2026 Consolidated Rules sits in certification Class C. [Book 14, Chapter 03](../books/b14-compliance/03-the-baseline-and-the-crosswalk.md) explains why the two are separate facts.

Security baselines (Microsoft)
: Microsoft's preconfigured groups of recommended Windows and product settings, deployed through Intune or Azure Machine Configuration. Learn: [Use security baselines in Intune](https://learn.microsoft.com/intune/device-security/security-baselines/overview).

SCuBA baselines
: CISA's Secure Cloud Business Applications configuration baselines for Microsoft 365 and other cloud services, which BOD 25-01 makes mandatory for in-scope tenants and ScubaGear checks ([Book 11, Chapter 04](../books/b11-zero-trust/04-scuba-and-bod-25-01.md#what-scuba-is)).

## Kinds of page {#page-kinds}

Book
: One of the twenty topic books (Books 00 to 18 and 20), each framed Why / What / Who / How, with footnotes to primary sources, a Word edition and a deck ([All books](../books/index.md); [Book 00, Chapter 02](../books/b00-orientation/02-how-to-use-this-workbook.md)). Book 19 is a code-first developer workbook.

Guide
: A page under `docs/books/guides/` that isn't a book: an implementation guide that takes one track from start to finish (for example the [Non-Person Identity implementation guide](../books/guides/non-person-identity-implementation.md)), or a reference guide on one job, such as the [Service Accounts guide](../books/guides/service-account-migration.md). Guides carry a status label until approved.

Explainer
: A plain-language account of one concept, linked from the books that rely on it ([Explainers](../books/explainers/index.md)).

Developer workbook
: A code-first companion to a project: chapters that start from Microsoft Learn, build tested code in the repository's `examples` folder and run labs against fixtures and a test tenant ([Developer workbooks](../project-plans/developer-workbooks/index.md)). Most live under `docs/project-plans/developer-workbooks/`; Book 19 is the one kept with the books.

Project plan
: A sample plan for one of the model program's projects, with a work breakdown, critical path, decision points and gates, and downloads for Microsoft Project and Excel ([Project plans](../project-plans/index.md)).

Learning path
: A training course in numbered modules, with labs a learner runs on fixtures or a test tenant ([Training](../training/index.md)).

Kit
: Example code in the repository's `examples` folder, also offered as a zip download, that runs a guide's or a developer workbook's steps and writes their evidence. Kits are illustrative: tested against fixtures, not proven against a live estate unless a page says so.

Pack
: A set of forms, templates or prompts to use at an agency rather than code to run, such as the managed service account request pack ([The Managed Service Account Standard](../books/guides/msa-request-pack.md)) or the Copilot agent pack.

Topic hub
: One page per topic that gathers the books, guides, plans, training and videos on it in reading order ([Topics](../topics/index.md)).

## Entities, authority and endpoints {#entities}

Governed entity
: Anything the program names, owns and controls through its lifecycle: a person, a device, a DNS name, an application, a certificate, a service principal, a dataset, a supplier connection ([Book 13, Appendix C](../books/b13-governance/appendix-c-enterprise-entity-model.md); [WD-192](../about/decision-register.md#wd-192)).

Authority
: The one system allowed to establish a fact, also called its system of record. A copy elsewhere is derived ([Book 13, Chapter 03](../books/b13-governance/03-one-authoritative-record.md#who-is-authoritative-for-what)).

Federated identifier
: The identifier each system of record gives an entity, kept beside the others so one entity can be followed across systems without a master inventory ([Book 13, Appendix C](../books/b13-governance/appendix-c-enterprise-entity-model.md#federated-identifiers)).

Endpoint
: A device ([Book 05](../books/b05-devices/index.md)), or a private endpoint that gives a cloud service a private address ([Book 08, Chapter 07](../books/b08-ddi/07-cloud-private-endpoints-and-ipam.md)). The workbook doesn't use it for the broad idea; that is a governed entity ([WD-192](../about/decision-register.md#wd-192)).

## Recommendations and the federal terms {#federal-terms}

Recommendation and WD
: Each design choice the workbook makes is a recommendation for the agency that adopts it, with its reasons and options, not a decision made for that agency. Each one has an ID, WD-NNN, and an entry in the [Decision Register](../about/decision-register.md). Entries marked *Editorial* are choices about the site itself.

KSI
: Key Security Indicator: FedRAMP's 2026 outcome-based indicators, each a capability a cloud service shows with evidence (for example KSI-IAM-MFA). Source: FedRAMP, [Key Security Indicators](https://www.fedramp.gov/2026/reference/key-security-indicators/). The workbook pairs each scripted step with a NIST SP 800-53 control and the KSI it aligns to, and its evidence supports the control; it doesn't satisfy it on its own.

ATO
: Authorization to operate: the authorizing official's decision that a system's risk is acceptable ([Book 14, Chapter 11](../books/b14-compliance/11-the-authorization-package.md)).

ISSO
: Information system security officer: the person assigned to keep a system's operational security posture, and the reader of much of the evidence the kits produce ([Book 14](../books/b14-compliance/index.md)).

## Short forms used early {#short-forms}

These appear on the first pages a reader meets, Start Here and Book 00, before a later page spells them out.

| Short form | Meaning | Where to read more |
|---|---|---|
| CHCO | Chief human capital officer | [Brief for the CHCO](../books/guides/brief-chco.md) |
| CIO | Chief information officer | [Brief for the CIO](../books/guides/brief-cio.md) |
| CISO | Chief information security officer | [Brief for the CISO](../books/guides/brief-ciso.md) |
| CSWP | NIST Cybersecurity White Paper, the series that published the Cybersecurity Framework 2.0 (CSWP 29) | [Book 00, Chapter 02](../books/b00-orientation/02-how-to-use-this-workbook.md) |
| DDI | DNS, DHCP and IP address management | [Book 08](../books/b08-ddi/index.md) |
| ESU | Extended Security Updates, Microsoft's paid security updates after end of support: [Lifecycle FAQ, Extended Security Updates](https://learn.microsoft.com/lifecycle/faq/extended-security-updates) | [Book 00, Chapter 01](../books/b00-orientation/01-why-modernize-now.md#the-workbooks-server-standard) |
| GPO | Group Policy object: [Group Policy processing](https://learn.microsoft.com/windows-server/identity/ad-ds/manage/group-policy/group-policy-processing) | [Book 05](../books/b05-devices/index.md) |
| HCM | Human capital management, as in the Core HCM platform of Federal HR 2.0 | [Book 03](../books/b03-hr-identity/index.md) |
| MIM | Microsoft Identity Manager 2016: [Microsoft Identity Manager 2016](https://learn.microsoft.com/microsoft-identity-manager/microsoft-identity-manager-2016) | [Book 03](../books/b03-hr-identity/index.md) |
| OPM | Office of Personnel Management | [Book 03](../books/b03-hr-identity/index.md) |

: Short forms {.striped .hover}

## Status and review {#status}

A draft. It defines terms the pages already use; it adds no recommendation. Each Learn and federal link was taken from a page that already cites it. What would move it to In review: a read against the books for any term defined differently elsewhere.
