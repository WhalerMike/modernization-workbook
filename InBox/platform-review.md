# Platform review: which products each Browse resource covers

Reviewed 2026-11-30, page by page, for the Platform filter on Browse. The data is
[`data/newlook/platforms.yml`](../data/newlook/platforms.yml); nothing reads it yet.

**Decided 2026-11-30: option 1.** Browse's filter is named **Hands-on steps for**, and it uses the
platforms exactly as reviewed here, with no "main platform" judgment and no threshold. It goes into
Browse after PR #930, which it builds on, merges.

## The rule

A resource's platforms are the products it gives **steps, configuration, commands, code or a
product-specific design** for. A product that is only mentioned, compared, footnoted or linked doesn't
count. *Vendor-neutral* means no product-specific steps at all. Every platform listed has one
piece of evidence, a `path:line` and a quote, and all 167 were checked against the pages.

## What it shows

- 91 resources (71 books, guides and workbooks, and 20 learning paths).
- **Microsoft: 79**, of which 41 cover Microsoft only.
- **Other clouds:** AWS 16, Oracle 13 (OCI or Fusion HCM), Google Cloud 4. 17 resources have a section of their own for AWS, Google Cloud or OCI.
- **Other products:** ServiceNow 11, SailPoint 9, GitHub 7, Cisco 5, Infoblox 4, CyberArk 4, VMware 4, Red Hat Ansible 3.
- **Vendor-neutral: 8**, all briefs, forms and working aids: Building an internal Ticket-to-Machine task catalog, Charter Sign-Off Sheet, Effective Meetings — Purpose, Agenda, Roles, and Follow-Through, For the Authorizing Official: Evidence over Attestation, For the CHCO: HR 2.0 and the Contractor Source, For the CIO: The Clocks and the Cost, For the CISO: Leavers and Account Findings, The One-Page Ask.
- **No book is vendor-neutral** under the rule. Even Book 00 has one Active Directory script, and
  Books 11 and 14, whose subject is cross-cloud, have Microsoft-specific steps (ScubaGear, Microsoft's
  Zero Trust Assessment, an AD forest recovery appendix).

## The decision (option 1 chosen)

The rule is accurate about steps, but a filter built on it would put Book 00, Book 11 and Book 14
under *Microsoft* next to the Intune guide. The three ways considered:

1. **Label the filter for what it is: "Hands-on steps for".** Keep the rule as is. Book 00 appears
   under Microsoft because it has a Microsoft script, and the filter's name says so. Simple and
   honest; the vendor-neutral list stays short.
2. **Add a "main platform" judgment.** Each resource also gets the platform most of its pages are
   about, or *Any platform* for principles and requirements. Closer to what a reader expects, but
   it's a second, subjective call on all 91 resources.
3. **Drop token coverage.** Keep the rule but leave out a platform whose only evidence is a single
   script or one optional step (the low-confidence rows below marked as such). Fewer, firmer tags;
   needs a threshold.

**Chosen: option 1.** It needs no new judgment calls, the filter name sets the right
expectation, and the cross-cloud material it surfaces (the 17 resources with AWS, Google Cloud or
OCI sections) is real. Options 2 and 3 can be added later without changing the data.

## Low-confidence calls to confirm

| Resource | Type | Platforms | Why it's a judgment call |
|---|---|---|---|
| Book 00 — Orientation & Program | Book | Microsoft | Mostly program and governance content; one AD/GPO-link PowerShell script. |
| Book 04 — Access & Privilege | Book | Microsoft, AWS, VMware | AWS and vSphere sections are short tier-design paragraphs. |
| Book 10 — Cloud Boundary & Landing Zone | Book | Microsoft, AWS, ServiceNow | ServiceNow section is integration design without steps. |
| Book 12 — Security Operations & Telemetry | Book | Microsoft, AWS | AWS section is an emission-contract design. |
| Book 14 — Federal Compliance & Authorization | Book | Microsoft, AWS | Mostly NIST control content; AWS is one Route 53 evidence script. |
| Book 16 — People: Training & Education | Book | Microsoft | Curriculum book; Microsoft content is end-user procedures only. |
| Book 17 — AI Identity Governance | Book | Microsoft | other_clouds only because an 'AWS and Google, briefly' heading exists; examples only. |
| Azure Security Engineering | Implementation guide | Microsoft | The other-clouds heading (line 153) holds a comparison table only, with no steps for AWS, Google Cloud or OCI. |
| Building an internal Ticket-to-Machine task catalog | Implementation guide | Vendor-neutral | Generic spreadsheet catalog. |
| Building Book 09's SD-WAN Design on Cisco Catalyst SD-WAN | Implementation guide | Microsoft, Cisco | Microsoft covers Global Secure Access design and Sentinel ingestion. |
| Certificate Lifecycle on CyberArk Certificate Manager | Implementation guide | CyberArk | Short summary page for a deck. |
| Implementing Book 08 on Infoblox NIOS | Implementation guide | Infoblox | Summary page for a deck. |
| Non-Person Identity: Zero Trust, SASE and Other Clouds | Implementation guide | Microsoft, AWS, Oracle | Analysis page; AWS and OCI are table rows and recommendations, no steps. |
| The Managed Service Account Standard | Implementation guide | Microsoft, ServiceNow, SailPoint, CyberArk | The CyberArk hand-offs section is short. |
| Building HR-Driven Identity | Developer workbook | Microsoft, Oracle | Oracle Fusion HCM test pod setup appears only in the Ch08 runbook. |
| Building Non-Person Identity | Developer workbook | Microsoft, AWS, Oracle, SailPoint, GitHub | SailPoint is weaker: Ch12 reads SailPoint exports. |
| Building Privileged Access | Developer workbook | Microsoft, GitHub | GitHub is a sample Actions workflow with no setup steps. |
| Ansible for Configuration Automation | Companion guide | Microsoft, Cisco, Infoblox, Red Hat Ansible, VMware | AWS and Google only in a shared Cloud VMs paragraph. |
| Attribute-Driven Migration from Active Directory to Microsoft Entra ID | Companion guide | Microsoft, Oracle | Oracle is a design paragraph only. |
| Learning path: PKI and Certificates | Learning path | Microsoft | CyberArk Certificate Manager named as renewal engine, no steps. |
| Learning path: The Zero Trust Assessment as Evidence | Learning path | Microsoft, AWS | AWS is one optional lab step. |

## Corrected by hand

| Resource | Change | Why |
|---|---|---|
| Book 17 — AI Identity Governance | Microsoft; other clouds: no | The 'AWS and Google, briefly' heading names them as examples only; a heading without coverage doesn't count. |
| Non-Person Identity: Zero Trust, SASE and Other Clouds | Microsoft, AWS, Oracle; other clouds: yes | Reviewed by hand: the workloads table and the extend-Entra section give AWS GovCloud and OCI their own target designs and a decision (WD-171), which the rule counts as a design specific to the product. |

## Every resource

| Resource | Type | Platforms | Other clouds | Confidence |
|---|---|---|---|---|
| Book 00 — Orientation & Program | Book | Microsoft |  | low |
| Book 01 — The Transformation Arc | Book | Microsoft |  | high |
| Book 02 — Identity & Directory | Book | Microsoft |  | high |
| Book 03 — HR-Driven Identity | Book | Microsoft, Oracle |  | high |
| Book 04 — Access & Privilege | Book | Microsoft, AWS, VMware | yes | low |
| Book 05 — Devices & Endpoints | Book | Microsoft |  | high |
| Book 06 — Data Platform: SQL Server Identity | Book | Microsoft |  | high |
| Book 07 — PKI & Certificates | Book | Microsoft, CyberArk |  | high |
| Book 08 — DNS, DHCP & IPAM | Book | Microsoft, AWS, Google Cloud, Oracle, Cisco, Infoblox, VMware | yes | high |
| Book 09 — Network & Transport | Book | Microsoft, Cisco |  | high |
| Book 10 — Cloud Boundary & Landing Zone | Book | Microsoft, AWS, ServiceNow | yes | low |
| Book 11 — Zero Trust & Assessment | Book | Microsoft |  | high |
| Book 12 — Security Operations & Telemetry | Book | Microsoft, AWS | yes | low |
| Book 13 — Governance, Drift & Evidence | Book | Microsoft, GitHub |  | high |
| Book 14 — Federal Compliance & Authorization | Book | Microsoft, AWS | yes | low |
| Book 15 — Compliance Automation & Day-2 Operations | Book | Microsoft, AWS, ServiceNow, VMware | yes | high |
| Book 16 — People: Training & Education | Book | Microsoft |  | low |
| Book 17 — AI Identity Governance | Book | Microsoft |  | low |
| Book 18 — Application Modernization | Book | Microsoft |  | high |
| Book 20 — Information Protection & Microsoft Purview | Book | Microsoft |  | high |
| Attribute-Driven Migration: An Implementation Guide | Implementation guide | Microsoft |  | high |
| Azure Arc Track: Implementation Guide | Implementation guide | Microsoft |  | high |
| Azure Security Engineering | Implementation guide | Microsoft | yes | low |
| Building an internal Ticket-to-Machine task catalog | Implementation guide | Vendor-neutral |  | low |
| Building Book 03's HR Pipeline: Oracle Fusion Cloud HCM to Microsoft Entra ID | Implementation guide | Microsoft, Oracle |  | high |
| Building Book 09's SD-WAN Design on Cisco Catalyst SD-WAN | Implementation guide | Microsoft, Cisco |  | low |
| Certificate Lifecycle on CyberArk Certificate Manager | Implementation guide | CyberArk |  | low |
| Defender XDR Engineering & Operations: An Implementation Guide | Implementation guide | Microsoft |  | high |
| Distribution Point Consolidation: An Implementation Guide | Implementation guide | Microsoft |  | high |
| GitHub Enterprise Server on Hyper-V: An Implementation Guide | Implementation guide | Microsoft, GitHub |  | high |
| Global Secure Access & Zero Trust Network Engineering: An Implementation Guide | Implementation guide | Microsoft |  | high |
| HR-Driven Identity: An Implementation Guide | Implementation guide | Microsoft |  | high |
| Implementing Book 08 on Infoblox NIOS | Implementation guide | Infoblox |  | low |
| Information Protection with Microsoft Purview: An Implementation Guide | Implementation guide | Microsoft |  | high |
| Integrating ServiceNow and SailPoint: An Implementation Example (Pass 1) | Implementation guide | Microsoft, ServiceNow, SailPoint |  | high |
| Intune Track Implementation: Attribute-Driven Management of End-User Devices | Implementation guide | Microsoft |  | high |
| Non-Person Identity: An Implementation Guide | Implementation guide | Microsoft, AWS, Oracle | yes | high |
| Non-Person Identity: Zero Trust, SASE and Other Clouds | Implementation guide | Microsoft, AWS, Oracle | yes | low |
| Privileged Access: An Implementation Guide | Implementation guide | Microsoft |  | high |
| Provider Notices: An Implementation Guide | Implementation guide | Microsoft, AWS, Google Cloud, Oracle | yes | high |
| Service Accounts: From User Accounts to gMSAs to Microsoft Entra Workload Identities | Implementation guide | Microsoft, CyberArk |  | high |
| ServiceNow and SailPoint, Click by Click: The Vendor Setup | Implementation guide | Microsoft, ServiceNow, SailPoint |  | high |
| The Daily Checks on One Dashboard: An Implementation Guide | Implementation guide | Microsoft |  | high |
| The Managed Service Account Standard | Implementation guide | Microsoft, ServiceNow, SailPoint, CyberArk |  | low |
| The Platform Host: An Implementation Guide | Implementation guide | Microsoft |  | high |
| Ticket-to-Machine on ServiceNow and SailPoint: An Example Implementation Guide | Implementation guide | Microsoft, ServiceNow, SailPoint |  | high |
| Zero Trust Assessment: An Implementation Guide | Implementation guide | Microsoft, AWS | yes | high |
| Book 19 — Building the Attribute-Driven Migration | Developer workbook | Microsoft, GitHub, Red Hat Ansible |  | high |
| Building Application Modernization | Developer workbook | Microsoft |  | high |
| Building Azure Security | Developer workbook | Microsoft |  | high |
| Building Defender XDR | Developer workbook | Microsoft |  | high |
| Building Global Secure Access | Developer workbook | Microsoft |  | high |
| Building Help Desk Automation | Developer workbook | Microsoft, ServiceNow, SailPoint |  | high |
| Building HR-Driven Identity | Developer workbook | Microsoft, Oracle |  | low |
| Building Information Protection | Developer workbook | Microsoft |  | high |
| Building Non-Person Identity | Developer workbook | Microsoft, AWS, Oracle, SailPoint, GitHub | yes | low |
| Building Privileged Access | Developer workbook | Microsoft, GitHub |  | low |
| Building Provider Notices | Developer workbook | Microsoft, AWS, Google Cloud, Oracle, ServiceNow | yes | high |
| Building SQL Server Identity | Developer workbook | Microsoft |  | high |
| Building the Daily Checks Workbook | Developer workbook | Microsoft |  | high |
| Building Ticket-to-Machine | Developer workbook | Microsoft, ServiceNow, SailPoint |  | high |
| Ansible for Configuration Automation | Companion guide | Microsoft, Cisco, Infoblox, Red Hat Ansible, VMware |  | low |
| Attribute-Driven Migration from Active Directory to Microsoft Entra ID | Companion guide | Microsoft, Oracle |  | low |
| Charter Sign-Off Sheet | Companion guide | Vendor-neutral |  | high |
| Distribution Point Consolidation: A Decision Guide Before You Fund a Refresh | Companion guide | Microsoft |  | high |
| Effective Meetings — Purpose, Agenda, Roles, and Follow-Through | Companion guide | Vendor-neutral |  | high |
| For the Authorizing Official: Evidence over Attestation | Companion guide | Vendor-neutral |  | high |
| For the CHCO: HR 2.0 and the Contractor Source | Companion guide | Vendor-neutral |  | high |
| For the CIO: The Clocks and the Cost | Companion guide | Vendor-neutral |  | high |
| For the CISO: Leavers and Account Findings | Companion guide | Vendor-neutral |  | high |
| The One-Page Ask | Companion guide | Vendor-neutral |  | high |
| Infoblox Training and Learning Paths | Learning path | Infoblox |  | high |
| Learning path: Application Modernization | Learning path | Microsoft |  | high |
| Learning path: Azure Security Engineering | Learning path | Microsoft |  | high |
| Learning path: Building the Attribute-Driven Migration | Learning path | Microsoft, GitHub, Red Hat Ansible |  | high |
| Learning path: Data Platform and SQL Server Identity | Learning path | Microsoft |  | high |
| Learning path: Defender XDR Engineering and Operations | Learning path | Microsoft |  | high |
| Learning path: DNS, DHCP and IPAM | Learning path | Microsoft, AWS, Oracle | yes | high |
| Learning path: Global Secure Access as the Identity-Aware Network | Learning path | Microsoft |  | high |
| Learning path: Help Desk Automation | Learning path | Microsoft, ServiceNow, SailPoint |  | high |
| Learning path: HR-Driven Identity in Microsoft Entra ID | Learning path | Microsoft |  | high |
| Learning path: Information Protection with Microsoft Purview | Learning path | Microsoft |  | high |
| Learning path: Microsoft Automation | Learning path | Microsoft |  | high |
| Learning path: Non-Person Identity in Microsoft Entra ID | Learning path | Microsoft, AWS, Oracle, GitHub | yes | high |
| Learning path: PKI and Certificates | Learning path | Microsoft |  | low |
| Learning path: Privileged Access in Microsoft Entra ID and Azure | Learning path | Microsoft |  | high |
| Learning path: Provider Notices | Learning path | Microsoft, AWS, Google Cloud, Oracle | yes | high |
| Learning path: The Daily Checks on One Dashboard | Learning path | Microsoft |  | high |
| Learning path: The SD-WAN Governor and Its Evidence | Learning path | Cisco |  | high |
| Learning path: The Zero Trust Assessment as Evidence | Learning path | Microsoft, AWS | yes | low |
| Learning path: Ticket-to-Machine on ServiceNow and SailPoint | Learning path | Microsoft, ServiceNow, SailPoint |  | high |
