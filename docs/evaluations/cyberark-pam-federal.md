---
title: "CyberArk Privileged Access Manager for Federal Agencies"
subtitle: "What each component does, self-hosted or Privilege Cloud, where it fits CISA's Continuous Diagnostics and Mitigation program, and the federal requirements it supports"
description: "Research draft: CyberArk's privileged access manager (the Digital Vault, PVWA, CPM, PSM, PSM for SSH, the HTML5 Gateway and connection components) judged against Book 04's privileged access design for a moderate civilian system, with its FedRAMP listings, its place in CDM's Identity and Access Management capabilities and Approved Products List, and the OMB, CISA and NIST requirements it supports."
research-status: draft
research-type: evaluation
research-book: "Book 04"
date-modified: 2026-12-02
last-reviewed: 2026-12-02
---

# CyberArk Privileged Access Manager for Federal Agencies {.unnumbered}

[Book 04 — Access](../books/b04-access/index.md) removes standing privilege with Privileged Identity Management (PIM): every human privileged assignment in Microsoft Entra ID and Azure becomes eligible, approved and time-bound. PIM can't reach every privileged account. Active Directory Tier 0 accounts, server local administrators, network device and appliance administrators, service accounts still on passwords, and the custody record of the emergency access accounts all stay standing. The program vaults those in CyberArk's privileged access manager ([Privileged Access Management, §"Privileged Access Beyond Entra"](https://github.com/WhalerMike/modernization-workbook/blob/main/docs/compliance/Vol_III_Book_01_Privileged_Access_Management.md)). This evaluation asks what each CyberArk component does for that design, which deployment model fits a moderate civilian system, and how the product fits CISA's Continuous Diagnostics and Mitigation (CDM) program.

::: {.callout-note}
## Sources and labels
Every product, program and policy fact was checked against primary sources on December 2, 2026, and is footnoted: CyberArk's documentation, the FedRAMP Marketplace data, CISA's CDM pages and Approved Products List, OMB memoranda, CISA directives and guidance, and NIST. Statements marked *(design guidance)* are the program's recommendations; statements marked *(inference)* are conclusions the sources support but don't state. The [verification log](https://github.com/WhalerMike/modernization-workbook/blob/main/docs/evaluations/_verification/cyberark-pam-federal.md) lists every claim.
:::

## What it covers

| Part | Content |
|---|---|
| 1. Where the vault sits next to PIM | The accounts PIM can't make eligible, by tier |
| 2. The components | Digital Vault, PVWA, CPM, PSM, PSM for SSH, the HTML5 Gateway, connection components and Privilege Threat Analytics, with the ports between them |
| 3. Self-hosted or Privilege Cloud | Which parts run where, the FedRAMP listings, and the criteria for choosing |
| 4. CDM | The Identity and Access Management capabilities, the Approved Products List entries, the data model change, and what reaches the dashboard |
| 5. Federal requirements | OMB, CISA and NIST requirements the product supports, and the evidence it produces |
| 6. Risks and decisions | What to watch, and the decisions the agency owns |
| Close | What couldn't be verified, and status |

![Where PIM stops and a vault starts.](../images/diagrams/site/art/st-cyberark-opening.png){#fig-st-cyberark-opening fig-alt="One Keeps the Keys. One Lends Them. Do I need CyberArk if I have PIM? PIM: For roles in the cloud. You ask; You get it for a few hours; Then it goes away. A vault, such as CyberArk: For the accounts that stay. Old domain administrators; Servers and network boxes; The password is locked away. You may need both: But never use both for the same account. You run it, or they run it? The rules you must follow are not the same. Ask this early. PIM is Microsoft Entra Privileged Identity Management."}

## What the research found

- **The product has a new name.** Palo Alto Networks completed its acquisition of CyberArk on February 11, 2026, as [Book 07, Chapter 04](../books/b07-pki/04-the-target-pki.md) records. From release 15.2, CyberArk's documentation calls the self-hosted product **Idira Privileged Access Manager - Self-Hosted**, "the first Idira rebranding".[^cpam-rn152] The FedRAMP Marketplace lists both CyberArk packages under Palo Alto Networks.[^cpam-mkt] This page keeps the name CyberArk, as the rest of the workbook does.
- **Self-hosted needs no FedRAMP authorization; the SaaS has one at High.** Software that an agency installs and runs on its own systems is "entirely outside the scope of FedRAMP".[^cpam-frscope] It is assessed in the agency's own system authorization. The SaaS privileged access manager is part of the Idira Identity Security Government Services Platform (FR2001619337), FedRAMP Authorized at High through an agency authorization since March 14, 2024.[^cpam-mkt]
- **CyberArk is on the CDM Approved Products List, mostly as a credential tool.** The April 2025 list has 352 CyberArk rows. Most are tagged CRED, and 15 carry PRIV, among them the core privileged account security user, PSM target and PTA target licenses. The list accepts no new submissions, so the Idira-named products aren't on it.[^cpam-apl]
- **CDM is retiring its per-user privilege model.** CDM Data Model 6.0 deprecates the Master User Record and the PRIV, CRED, TRUST and BEHAVE modeling. Counts of privileged users per system stay, as inventory metadata.[^cpam-cdmdm] Detailed vault and session records belong in the agency's log platform and its authorization package, not on the CDM dashboard *(inference)*.
- **M-21-31 no longer applies.** OMB M-26-14 rescinded it on May 22, 2026.[^cpam-m2614] The privileged activity requirement now comes from M-26-14 and CISA's Logging Reference Architecture, whose §6.2.4 asks for the actor, the privileged action, the target, the time and the outcome.[^cpam-lra]
- **The current release is 15.2, a long-term support release supported to July 2029.** Release 14.4's support ends in December 2026.[^cpam-eol]

## Part 1: Where the vault sits next to PIM {#where-the-vault-sits}

[Book 04, Chapter 04](../books/b04-access/04-privileged-roles-and-tiers.md) sets the program's tiers and makes every human Entra and Azure privileged assignment eligible. The vault takes what PIM doesn't govern *(design guidance)*:

| Tier ([Book 04, Ch 04](../books/b04-access/04-privileged-roles-and-tiers.md)) | Governed by PIM | Standing, so vaulted in CyberArk |
|---|---|---|
| Tier 0, control plane | Entra directory roles, Azure root and management-group roles, the PRV groups | Active Directory Tier 0 accounts while AD remains, such as members of Domain Admins and Enterprise Admins; the emergency access accounts' custody record, if the agency keeps it in the vault rather than on paper |
| Tier 1, management plane | Azure subscription Owner, Contributor and User Access Administrator | Server local administrators not yet covered by Windows LAPS; hypervisor, storage, network device and appliance administrators; root on Linux hosts |
| Service identities | — | User accounts used as services until they migrate; the [Service Account Migration guide](../books/guides/service-account-migration.md#cyberark) gives CyberArk's part for each kind |

Three rules keep the two from overlapping *(design guidance)*:

1. **Don't vault what PIM can make eligible.** An Entra role checked out of a vault is still a standing assignment. SCuBA's MS.AAD.7.4 and 7.5, required by BOD 25-01, ask for no permanent active assignment to highly privileged roles and provisioning only through a privileged access management system.[^cpam-scuba] The workbook's PIM build addresses those for Entra ([Privileged Access guide, Step 4](../books/guides/privileged-access-implementation.md#step-4-pim-for-microsoft-entra-roles)). The SCuBA baseline also allows "third-party products and services with equivalent PAM capabilities".[^cpam-scuba]
2. **Sessions to vaulted accounts start from a privileged access workstation** ([Book 02, Chapter 10](../books/b02-identity/10-migrating-and-governing.md#privileged-access-workstations)). PSM is the isolation layer between the workstation and the target, not a replacement for the workstation.
3. **The vault never holds an MFA substitute.** OMB M-22-09 says privileged access tools that issue "ephemeral single-factor credentials" shouldn't stand in for multifactor authentication, though they remain "an important tool" for high-privilege systems that are hard to modernize.[^cpam-m2209] Operators sign in to the vault with phishing-resistant authentication ([Part 2](#pvwa)).

## Part 2: The components {#components}

| From | To | How | What for |
|---|---|---|---|
| Privileged access workstation | PVWA | HTTPS | Sign in, request access, start a session |
| Privileged access workstation (browser) | HTML5 Gateway | Secure WebSocket, port 443 | A PSM session with no RDP client |
| HTML5 Gateway | PSM | RDP, TCP 3389 | The session itself |
| PVWA, CPM, PSM, PSM for SSH | Digital Vault | Vault protocol, TCP 1858 | Credentials, policy, recordings |
| CPM | Targets | The target's own protocol, through a plugin | Change, verify and reconcile passwords |
| PSM, PSM for SSH | Targets | RDP, SSH, a web console or a client application | Isolated, recorded sessions |
| Digital Vault | SIEM | Syslog | Audit events |

: How the components connect (from CyberArk's port and HTML5 Gateway pages, cited below) {.striped .hover}

### Digital Vault

The vault stores privileged account passwords and SSH keys, and the session recordings, in **Safes**. Each Safe carries its own access control, dual control, time and network-area restrictions, versioning and activity log.[^cpam-intro] Every object version gets its own AES-256 key; the Server Key should sit on an HSM and the Recovery Private Key in a physical safe.[^cpam-dvsec]

CyberArk's security standard for the vault server is strict: a dedicated physical machine built from original Microsoft media, no third-party software, **not joined to any domain**, the operating system hardened by the installer against CIS guidance for Windows Server, and the Windows firewall managed by the vault so that only the vault port, TCP 1858 by default, is open.[^cpam-dvsec] Its outbound connections are limited to syslog, LDAP, RADIUS, SMTP and HTTPS.[^cpam-ports] A **DR Vault** keeps a standby copy on a separate machine and takes over when the production vault fails; PVWA can be set to fail over to it.[^cpam-dr]

**FIPS 140-3.** From 15.2, the vault, PVWA (including its SAML and OpenID libraries), the CPM, PSM and PSM for SSH use a FIPS 140-3 certified object module, under a mode set centrally in PVWA: Unrestricted, Compliant or Enforced.[^cpam-fips] The agency must run the servers on Windows Server 2025 in FIPS mode. Vault Cluster Management, distributed vaults for active-active session management, Auto-Detection and RADIUS authentication aren't covered, and an upgrade from an earlier version starts in Unrestricted mode.[^cpam-fips] SC-13 needs validated cryptography, so the mode is a setting to record, not a default to assume *(design guidance)*.

### PVWA (Password Vault Web Access) {#pvwa}

PVWA is the web portal for operators, auditors and administrators, and the REST API for automation.[^cpam-intro] Its sign-in methods include LDAP, RADIUS, SAML 2.0, OpenID Connect and a PKI personal certificate, alone or with a password.[^cpam-pvwaauth][^cpam-pki] From 15.2 the REST API accepts OAuth 2.0 tokens with Microsoft Entra ID as the identity provider.[^cpam-rn152]

For a federal operator, PVWA sign-in goes through Entra ID by SAML, so that Conditional Access and phishing-resistant authentication strength apply, or by PIV through the PKI method *(design guidance)*. CyberArk's SAML page uses AD FS in its examples and doesn't describe Entra ID specifically; its PKI pages don't name PIV.[^cpam-saml][^cpam-pki] Both work in principle *(inference)*; test them in the pilot.

### CPM (Central Policy Manager)

The CPM changes passwords on policy, **verifies** that the vault's copy matches the target, and **reconciles** a password that has drifted, using a reconciliation account.[^cpam-cpm] When it changes a password it also updates every **dependent account** that uses it: Windows services, scheduled tasks, IIS application pools, COM+ applications and configuration files.[^cpam-dep] Discovery finds privileged accounts and the services and tasks that run as them.[^cpam-disc]

The workbook's CPM detail, for each kind of service identity across the migration, is in the [Service Account Migration guide](../books/guides/service-account-migration.md#cyberark). This page doesn't repeat it.

### PSM (Privileged Session Manager) and PSM for SSH

PSM opens the session to the target **through a proxy machine**, so the operator never sees the credential and the session is isolated from the operator's workstation.[^cpam-psm] Sessions are recorded as video by default, with text recordings and an audit record of each command and keystroke.[^cpam-rec] Authorized auditors can watch a live session, take it over or end it.[^cpam-live]

**PSM for Windows** accepts a standard RDP client such as mstsc. **PSM for SSH** gives native SSH, SFTP and SCP access through the proxy with command recording, and can restrict commands.[^cpam-psmp]

### Connection components

A **connection component** is the launcher PSM uses for one kind of target. The defaults include PSM-RDP, PSM-SSH, PSM-OpenSSH, PSM-Telnet, PSM-TOAD and PSM-SQLPlus; the release notes add PSM-WinSCP, PSM-VSPHERE and SQL Server Management Studio components.[^cpam-cc][^cpam-rn150] Web consoles run through PSM in a controlled Chrome or Edge session.[^cpam-web] Each platform in PVWA names the components its accounts may use, so the platform is where the agency decides how an administrator may reach a target type *(inference)*.

### HTML5 Gateway

The HTML5 Gateway lets an operator open a PSM session in a browser: "Rather than opening an RDP connection, the end user requires only a web browser."[^cpam-html5] The browser connects to the gateway over a secure WebSocket on port 443, and the gateway connects to PSM by RDP on TCP 3389. The gateway runs on Linux, uses Apache Guacamole, and validates each session's token against PVWA.[^cpam-html5][^cpam-html5inst]

It doesn't support smart card redirection or printer redirection.[^cpam-html5] An operator who needs a PIV card inside the target session has to use PSM for Windows from the workstation instead *(inference)*. The gateway suits browser-only access from a privileged access workstation and reduces the client software to manage *(design guidance)*.

### Privilege Threat Analytics

Privilege Threat Analytics (PTA) is part of the self-hosted product and is administered from PVWA.[^cpam-pta] It sends its incidents to a SIEM in CEF or LEEF over syslog.[^cpam-ptasiem]

### Integrations

- **SIEM.** The vault sends audit events by syslog over TLS, TCP or UDP, formatted by an XSLT translator, with a filter that chooses which events go.[^cpam-siem] For the SaaS, Microsoft Sentinel's Idira Audit connector reads the platform's audit events through its REST API.[^cpam-sentinel] The [Book 12 telemetry section](../books/b12-security-operations/05-from-log-warehouse-to-detection.md#privileged-session-telemetry) lists the events the program forwards.
- **ServiceNow.** PVWA can require a valid change or incident ticket before a password is shown or a session starts, and checks its format, state, approval, time window and requester.[^cpam-snow] That is the [Book 13 ticket-to-machine](../books/b13-governance/10-ticket-to-machine.md) pattern applied to a manual session.

## Part 3: Self-hosted or Privilege Cloud {#deployment}

| | Self-hosted (PAM - Self-Hosted) | Privilege Cloud (SaaS) |
|---|---|---|
| Who runs the vault, PVWA and DR | The agency | CyberArk, as a service[^cpam-pcarch] |
| What stays on the agency's network | Everything | The Connector (CPM and PSM), PSM for SSH, the Secure Tunnel for SIEM and remote access, the identity connector and the connector management agent[^cpam-pcarch] |
| Authorization | The agency's own system authorization; outside FedRAMP's scope[^cpam-frscope] | FedRAMP High, agency authorization, inside the Idira Identity Security Government Services Platform (FR2001619337), whose description names "Privileged Access Manager SaaS for Government"[^cpam-mkt] |
| Release cadence | The agency upgrades; 15.2 LTS supported to July 2029[^cpam-eol] | The service is updated by CyberArk |
| Zero-standing-privilege access | Secure Infrastructure Access works with both[^cpam-sia] | Secure Infrastructure Access; Secure Cloud Access for just-in-time access to the AWS, Azure and Google Cloud consoles[^cpam-sca] |

Both fit a moderate civilian system; a FedRAMP High package covers a Moderate system's needs *(inference)*. The choice turns on four questions *(design guidance)*:

1. **Who can run the vault to CyberArk's standard?** A dedicated, non-domain-joined, physically secured server with an HSM, a DR vault and LTS upgrades every few years is real operating work. Privilege Cloud moves it to the provider.
2. **What does the authorizing official want to inherit?** Privilege Cloud's package lets the system inherit the provider's controls; self-hosted puts every control in the agency's own package.
3. **Are any of the FIPS exclusions in play?** Self-hosted lists components that aren't FIPS compliant.[^cpam-fips] Ask the provider for the equivalent statement for the SaaS, which the Marketplace listing doesn't give.
4. **Which agency deployment already exists?** An agency already running one model moves to the other only with a reason, because it means re-onboarding every account and rewriting every platform *(design guidance)*.

Secure Infrastructure Access, the new name for Dynamic Privileged Access, gives native access to Windows, Linux, databases and Kubernetes with either vaulted credentials or **zero standing privileges**, where the access is removed when the session ends.[^cpam-sia] It isn't named in the FedRAMP listing's description, so confirm it is inside the authorized boundary before relying on it *(design guidance)*.

## Part 4: CDM {#cdm}

### The capabilities

CDM groups its capabilities into Asset Management, Identity and Access Management, Network Security Management and Data Protection Management, with the agency and federal dashboards.[^cpam-cdm] Identity and Access Management has four:[^cpam-idam]

| Capability | CISA's description | What CyberArk contributes *(inference)* |
|---|---|---|
| TRUST | Only properly vetted users get credentials and access commensurate with their role | Nothing directly; vetting is HR and personnel security ([Book 03](../books/b03-hr-identity/index.md)) |
| CRED | "Account credentials are assigned to and are used only by authorized users or services" | The vault, the CPM's rotation and PSM's credential isolation |
| PRIV | "Ensures that privileges for logical access are assigned to authorized people or accounts", with Identity Lifecycle Management and Privilege Access Management sub-capabilities | Privilege Access Management: PSM, PTA and the vault's access control |
| BEHAVE | An authorized user behaves appropriately for the role | PTA's analytics and PSM's recordings |

### The Approved Products List

CISA manages the CDM Approved Products List. The current list is dated April 2025, and CISA says the list "is not accepting new submissions for the indefinite future".[^cpam-apl] It has 352 CyberArk rows in three families: Privileged Account Security (339), Endpoint Privilege Management (9) and Workforce and Customer Access (4). Most rows are tagged CRED; 15 are tagged PRIV.[^cpam-apl] Vendors self-attest against CDM's technical requirements; CISA doesn't test the products.[^cpam-apl]

The APL is the route M-19-17 points to: it tells agencies to deploy ICAM capabilities through the CDM program.[^cpam-m1917] Products on it can be bought through a CDM DEFEND task order, through GSA's Multiple Award Schedule, where a CDM logo marks them, or through the NASA SEWP CDM catalog.[^cpam-acq] The FIPS 201 Approved Products List that GSA keeps for PIV is a different list.[^cpam-m1917]

### The data model and the dashboard

CDM Data Model 6.0 deprecated the Master User Record and the identity modeling (ACCOUNT, BEHAVE, CRED, PRIV, TRUST, User), and removed the Master User Record section. It still lists "inventories of … privileged users per system boundary and per organizational unit" as inventory metadata.[^cpam-cdmdm] The agency and federal dashboards receive and summarize tool data, and every civilian agency uses CISA's hosted dashboard.[^cpam-dash] A DEFEND integrator deploys and integrates the tools at the agency.[^cpam-acq]

What follows for the program *(inference)*:

- **For CDM, the vault is a source of privileged-user counts per system**, delivered through the agency's CDM integration, not a stream of sessions.
- **The detailed evidence** (vault check-outs, rotations, session starts and ends, recordings) goes to the agency's SIEM and into the authorization package, under M-26-14 ([Part 5](#requirements)).
- **CDM is the acquisition route** to name in the program's ICAM roadmap, as M-19-17 asks; the [M-19-17 crosswalk](../reference/m-19-17-ficam-crosswalk.md) tracks it.

## Part 5: Federal requirements {#requirements}

The product supports these requirements; it doesn't by itself satisfy any of them. The agency sets each control's parameters, policy and procedures, and the assessor decides.

| Requirement | What it asks | What CyberArk contributes | Evidence the ISSO keeps |
|---|---|---|---|
| OMB M-22-09 | Phishing-resistant MFA; granular, dynamic permissions instead of static roles; PAM not a substitute for MFA[^cpam-m2209] | Brokered, time-limited access to systems PIM can't reach | Platform policies; PVWA's sign-in configuration |
| EO 14028 §3(b) and §10(k) | A Zero Trust plan; least-privileged access for every access decision[^cpam-eo] | The standing-account half of least privilege | The vault's Safe and platform inventory |
| CISA Zero Trust Maturity Model v2.0, Identity, Access Management | Optimal: "automation to authorize just-in-time and just-enough access"; visibility of privileged credential activity[^cpam-ztmm] | Session-based access; recordings and audit | Session logs and recordings |
| BOD 25-01 (SCuBA MS.AAD.7.4, 7.5) | No permanent active highly privileged roles; provisioning only through a PAM system[^cpam-scuba] | An equivalent PAM capability, which the baseline allows; in this workbook, PIM governs Entra roles | ScubaGear results |
| OMB M-26-14 and the Logging Reference Architecture §6.2.4 | Logs that identify the identity behind each operation and changes to privilege levels; privileged activity records with actor, action, target, time and outcome[^cpam-m2614][^cpam-lra] | The vault's audit events and PSM's session events | The SIEM's retained records |
| OMB M-19-17 | ICAM capabilities aligned to the FICAM architecture and CDM[^cpam-m1917] | An APL-listed product | The acquisition record |
| CISA and NSA, *IAM Recommended Best Practices for Administrators* | Manage privileged accounts with a PAM solution with strong identity governance; just-in-time provisioning; auditing of privileged use[^cpam-esf] | The vault, CPM, PSM and PTA | — |
| NIST SP 800-53 Rev. 5, Moderate | AC-2, AC-3, AC-5, AC-6(1)(2)(5)(7)(9)(10), AC-17, AU-2, AU-3, AU-6, AU-12, IA-2, IA-5(1)(2)(6), CM-5, SC-12, SC-13 are in the Moderate baseline[^cpam-sp80053] | Rotation (IA-5); brokered, recorded sessions (AC-6(9), AC-17, AU-12); access reviews of Safes (AC-6(7)); FIPS mode (SC-13) | Each control's row in [Book 14, Appendix A](../books/b14-compliance/appendix-a-control-crosswalk.md) |

M-21-31's event logging tiers and its 12-month active and 18-month cold retention figures were rescinded with it.[^cpam-m2614] M-21-31 had made "Privileged Identity & Credential Management" a top-criticality log category,[^cpam-m2131] which is useful history but no longer a requirement. Book 12 holds the current retention figures ([Chapter 05](../books/b12-security-operations/05-from-log-warehouse-to-detection.md)).

## Part 6: Risks and decisions {#risks}

**Risks to manage**

- **Release support.** Release 14.4's support ends in December 2026, 14.0 in January 2027, and 14.2 in June 2027. Upgrades go only from one LTS release to another, or to the latest.[^cpam-eol]
- **FIPS mode is opt-in.** An upgrade lands in Unrestricted mode, and some components aren't covered ([Part 2](#components)).
- **The APL is frozen.** New Idira-named products can't be added, and the list predates the acquisition.[^cpam-apl] Check the part numbers at purchase.
- **The HTML5 Gateway can't pass a smart card.** Sessions that need PIV inside the target go through PSM for Windows.
- **The vault can become a second identity system.** Onboarding Entra roles or accounts PIM already governs creates two sources of truth for the same privilege *(design guidance)*.

**Decisions the agency owns**

| Decision | Options | Owner |
|---|---|---|
| Deployment model | Self-hosted; Privilege Cloud | CISO, with the authorizing official |
| Which standing accounts go into the vault first | Tier 0 AD; server local administrators; network and appliance administrators; service accounts on passwords | CISO, with the identity architect |
| Operator sign-in | Entra ID by SAML with phishing-resistant strength; PIV through the PKI method | Identity architect |
| FIPS mode | Compliant; Enforced | ISSO |
| Ticket validation | Required for Tier 0 sessions; for all sessions | CISO, with the change manager |

## What couldn't be verified {#what-couldnt-be-verified}

- **The FIPS 140-3 certificate number.** CyberArk's page names a certified module but not its certificate.[^cpam-fips]
- **Entra ID as the SAML identity provider for PVWA.** CyberArk's SAML page is generic and uses AD FS in its examples.[^cpam-saml]
- **PIV by name.** No page read names PIV or CAC; the PKI certificate method and PSM's smart card support are the documented paths.[^cpam-pki]
- **A Sentinel connector for the self-hosted vault.** Microsoft's connector reference lists Idira Audit and Idira EPM, both over REST, and no syslog or CEF connector for the self-hosted vault; no CyberArk page read describes one either.[^cpam-sentinel] The self-hosted path in [Book 12, Chapter 05](../books/b12-security-operations/05-from-log-warehouse-to-detection.md#privileged-session-telemetry) uses the generic syslog connectors.
- **Which services are inside the FedRAMP boundary.** The listing describes the privileged access manager SaaS, but not Secure Infrastructure Access, Secure Cloud Access or secrets management.[^cpam-mkt]
- **cyberark.com's product pages.** The site now redirects to Palo Alto Networks; none of its pages were used.

## Status and review

**Draft.** Every claim was checked against primary sources on December 2, 2026. Inferences and design guidance are labeled. It builds on [Book 04](../books/b04-access/index.md), the [Privileged Access guide](../books/guides/privileged-access-implementation.md) and the [Service Account Migration guide](../books/guides/service-account-migration.md#cyberark).

[^cpam-rn152]: CyberArk, Idira Privileged Access Manager - Self-Hosted 15.2, "What's new in 15.2" (the Idira rebranding; FIPS 140-3; OAuth 2.0 with Microsoft Entra ID for the REST API), <https://docs.cyberark.com/pam-self-hosted/latest/en/content/release%20notes/rn-whatsnew15-2.htm>, accessed December 2, 2026.
[^cpam-rn150]: CyberArk, PAM - Self-Hosted 15.0, "What's new in 15.0" (CPM plugins and PSM connection components), <https://docs.cyberark.com/pam-self-hosted/latest/en/content/release%20notes/rn-whatsnew15-0.htm>, accessed December 2, 2026.
[^cpam-intro]: CyberArk, PAM - Self-Hosted, "Introducing the solution" (Digital Vault, Safes, PVWA, PSM, PSM for SSH; per-object encryption), <https://docs.cyberark.com/pam-self-hosted/latest/en/content/pasimp/introducing-the-privileged-account-security-solution-intro.htm>, accessed December 2, 2026.
[^cpam-dvsec]: CyberArk, PAM - Self-Hosted, "Digital Vault Server security standards and requirements", <https://docs.cyberark.com/pam-self-hosted/latest/en/content/security/cyberark-dv-server-security-standards-requirements.htm>, accessed December 2, 2026.
[^cpam-ports]: CyberArk, PAM - Self-Hosted, "Standard ports and protocols — Vault", <https://docs.cyberark.com/pam-self-hosted/latest/en/content/pas%20sysreq/standard%20ports%20-%20vault.htm>, accessed December 2, 2026.
[^cpam-dr]: CyberArk, PAM - Self-Hosted, "Disaster Recovery Vault", <https://docs.cyberark.com/pam-self-hosted/latest/en/content/pasimp/cyberark-disaster-recovery-vault-description.htm>, accessed December 2, 2026.
[^cpam-fips]: CyberArk, PAM - Self-Hosted, "FIPS 140-3 compliance", <https://docs.cyberark.com/pam-self-hosted/latest/en/content/security/fips-140-3-compliance.htm>, accessed December 2, 2026.
[^cpam-pvwaauth]: CyberArk, PAM - Self-Hosted, "Define authentication methods in PVWA", <https://docs.cyberark.com/pam-self-hosted/latest/en/content/pas%20inst/defining-authentication-methods-in-pvwa.htm>, accessed December 2, 2026.
[^cpam-saml]: CyberArk, PAM - Self-Hosted, "SAML authentication", <https://docs.cyberark.com/pam-self-hosted/latest/en/content/pas%20inst/saml-authentication.htm>, accessed December 2, 2026.
[^cpam-pki]: CyberArk, PAM - Self-Hosted, "PKI authentication (personal certificate)", <https://docs.cyberark.com/pam-self-hosted/latest/en/content/pas%20inst/pki-authentication-personal-certificate.htm>, and "Configure smart card (PKI) authentication" for PSM, <https://docs.cyberark.com/pam-self-hosted/latest/en/content/pasimp/configuresmartcard%20-%20pki.htm>, accessed December 2, 2026.
[^cpam-cpm]: CyberArk, PAM - Self-Hosted, "Change credentials", "Verify credentials" and "Reconcile credentials", <https://docs.cyberark.com/pam-self-hosted/latest/en/content/landing%20pages/lp-change-creds.htm>, <https://docs.cyberark.com/pam-self-hosted/latest/en/content/landing%20pages/lp-verify-creds.htm>, <https://docs.cyberark.com/pam-self-hosted/latest/en/content/landing%20pages/lp-reconcile-creds.htm>, accessed December 2, 2026.
[^cpam-dep]: CyberArk, PAM - Self-Hosted, "Dependent accounts", <https://docs.cyberark.com/pam-self-hosted/latest/en/content/landing%20pages/lp-dependent-accounts.htm>, and the 15.0 release notes' plugin list, <https://docs.cyberark.com/pam-self-hosted/latest/en/content/release%20notes/rn-whatsnew15-0.htm>, accessed December 2, 2026.
[^cpam-disc]: CyberArk, PAM - Self-Hosted, "Manage discovery processes", <https://docs.cyberark.com/pam-self-hosted/latest/en/content/pasimp/managing-discovery-processes.htm>, accessed December 2, 2026.
[^cpam-psm]: CyberArk, PAM - Self-Hosted, "Privileged Session Manager introduction", <https://docs.cyberark.com/pam-self-hosted/latest/en/content/pasimp/privileged-session%20manager-introduction.htm>, accessed December 2, 2026.
[^cpam-rec]: CyberArk, PAM - Self-Hosted, "Configure recordings and audits in PSM", <https://docs.cyberark.com/pam-self-hosted/latest/en/content/pasimp/configure-recordings-and-audits-in-psm.htm>, accessed December 2, 2026.
[^cpam-live]: CyberArk, PAM - Self-Hosted, "Monitor live sessions", <https://docs.cyberark.com/pam-self-hosted/latest/en/content/pasimp/monitoring-live-sessions.htm>, accessed December 2, 2026.
[^cpam-psmp]: CyberArk, PAM - Self-Hosted, "Introduction to PSM for SSH", <https://docs.cyberark.com/pam-self-hosted/latest/en/content/pasimp/introduction-to-psmp.htm>, accessed December 2, 2026.
[^cpam-cc]: CyberArk, PAM - Self-Hosted, "Options — connection components", <https://docs.cyberark.com/pam-self-hosted/latest/en/content/pasref/options%20-%20connection%20components.htm>, accessed December 2, 2026.
[^cpam-web]: CyberArk, PAM - Self-Hosted, "Install and configure the PSM server machine for web applications", <https://docs.cyberark.com/pam-self-hosted/latest/en/content/pas%20inst/install_configurepsmservermachineforwebapps.htm>, accessed December 2, 2026.
[^cpam-html5]: CyberArk, PAM - Self-Hosted, "PSM for HTML5 (HTML5 Gateway)", <https://docs.cyberark.com/pam-self-hosted/latest/en/content/pasimp/psm_html5.htm>, accessed December 2, 2026.
[^cpam-html5inst]: CyberArk, PAM - Self-Hosted, "Install the HTML5 Gateway", <https://docs.cyberark.com/pam-self-hosted/latest/en/content/pas%20inst/install_psm_html5.htm>, accessed December 2, 2026.
[^cpam-pta]: CyberArk, PAM - Self-Hosted, "Privilege Threat Analytics administration", <https://docs.cyberark.com/pam-self-hosted/latest/en/content/landing%20pages/lp_threatanalyticsadmin.htm>, accessed December 2, 2026.
[^cpam-ptasiem]: CyberArk, PAM - Self-Hosted, "Send PTA syslog records to SIEM", <https://docs.cyberark.com/pam-self-hosted/latest/en/content/pta/outbound-sending-%20pta-syslog-records-to-siem.htm>, accessed December 2, 2026.
[^cpam-siem]: CyberArk, PAM - Self-Hosted, "Integrate with SIEM applications", <https://docs.cyberark.com/pam-self-hosted/latest/en/content/pasimp/dv-integrating-with-siem-applications.htm>, accessed December 2, 2026.
[^cpam-sentinel]: Microsoft Learn, "Find your Microsoft Sentinel data connector" (Idira Audit, table `CyberArk_AuditEvents_CL`, and Idira EPM, table `CyberArkEPM_Events_CL`, both through REST API), <https://learn.microsoft.com/azure/sentinel/data-connectors-reference>, and "Microsoft Sentinel tables and connectors reference", <https://learn.microsoft.com/azure/sentinel/sentinel-tables-connectors-reference>, accessed December 2, 2026.
[^cpam-snow]: CyberArk, PAM - Self-Hosted, "ServiceNow ticketing integration", <https://docs.cyberark.com/pam-self-hosted/latest/en/content/pasimp/ticketingintegrationservicenow.htm>, accessed December 2, 2026.
[^cpam-eol]: CyberArk, "End-of-life policy: self-hosted products", <https://docs.cyberark.com/end-of-life-policy/latest/en/eol-self-hosted-products/>, accessed December 2, 2026.
[^cpam-pcarch]: CyberArk, Privilege Cloud, "Detailed architecture", <https://docs.cyberark.com/snapshot/privilege-cloud-shared-services/en/content/privilege%20cloud/privcloud-detailed-architecture.htm>, accessed December 2, 2026.
[^cpam-sia]: CyberArk, Secure Infrastructure Access, "Introduction", <https://docs.cyberark.com/snapshot/ispss-access/en/content/getstarted/acc-intro.htm>, accessed December 2, 2026.
[^cpam-sca]: CyberArk, Secure Cloud Access, "Overview", <https://docs.cyberark.com/snapshot/sca/en/content/introduction/sca_overview-sca.htm>, accessed December 2, 2026.
[^cpam-mkt]: FedRAMP, Marketplace data (`data.json` and `fedramp-frc-cso-pkg.json`), packages FR2001619337 (Idira Identity Security Government Services Platform) and FR2001619708 (Idira Endpoint Privilege Manager for Government): High, agency authorization, Rev5, FedRAMP Authorized March 14, 2024, <https://github.com/FedRAMP/marketplace-fedramp-gov-data>, accessed December 2, 2026.
[^cpam-frscope]: FedRAMP, "Minimum Assessment Scope" (2026 boundary rulesets: software delivered for installation on agency systems and not operated in a shared responsibility model is "entirely outside the scope of FedRAMP"), <https://www.fedramp.gov/2026/reference/minimum-assessment-scope/>, accessed December 2, 2026.
[^cpam-cdm]: Cybersecurity and Infrastructure Security Agency, "Continuous Diagnostics and Mitigation (CDM) Program", <https://www.cisa.gov/resources-tools/programs/continuous-diagnostics-and-mitigation-cdm-program>, accessed December 2, 2026.
[^cpam-idam]: Cybersecurity and Infrastructure Security Agency, "CDM Capabilities: Identity and Access Management", <https://www.cisa.gov/resources-tools/resources/cdm-capabilities-identity-and-access-management>, accessed December 2, 2026.
[^cpam-dash]: Cybersecurity and Infrastructure Security Agency, "CDM Agency and Federal Dashboards", <https://www.cisa.gov/resources-tools/resources/cdm-agency-and-federal-dashboards>, accessed December 2, 2026.
[^cpam-cdmdm]: Cybersecurity and Infrastructure Security Agency, *CDM Data Model Document* 6.0.1 (revision table and change log; inventory metadata examples), <https://www.cisa.gov/resources-tools/resources/cdm-data-model-document-601-0>, accessed December 2, 2026.
[^cpam-apl]: Cybersecurity and Infrastructure Security Agency, "CDM Program Approved Products List (APL)" and the April 2025 list (`April_2025_APL_4.23.25.xlsx`, published May 1, 2025; row counts and capability tags counted from the Product List sheet), <https://www.cisa.gov/cdm-program-approved-products-list-apl>, accessed December 2, 2026.
[^cpam-acq]: Cybersecurity and Infrastructure Security Agency, "CDM Acquisition Approach" (DEFEND task orders; GSA MAS; NASA SEWP), <https://www.cisa.gov/cdm-acquisition-approach>, accessed December 2, 2026.
[^cpam-m1917]: Office of Management and Budget, M-19-17, *Enabling Mission Delivery through Improved Identity, Credential, and Access Management*, May 21, 2019, <https://www.whitehouse.gov/wp-content/uploads/2019/05/M-19-17.pdf>, accessed December 2, 2026.
[^cpam-m2209]: Office of Management and Budget, M-22-09, *Moving the U.S. Government Toward Zero Trust Cybersecurity Principles*, January 26, 2022, <https://www.whitehouse.gov/wp-content/uploads/2022/01/M-22-09.pdf>, accessed December 2, 2026.
[^cpam-m2614]: Office of Management and Budget, M-26-14, *Ensuring Effective and Efficient Agency Logging and Network Visibility to Defend Against Evolving Cyber Threats*, May 22, 2026 ("Effective immediately, OMB Memorandum M-21-31 is rescinded"), <https://www.whitehouse.gov/wp-content/uploads/2026/05/M-26-14-Ensuring-Effective-and-Efficient-Agency-Logging-and-Network-Visibility-to-Defend-Against-Evolving-Cyber-Threats.pdf>, accessed December 2, 2026.
[^cpam-m2131]: Office of Management and Budget, M-21-31, *Improving the Federal Government's Investigative and Remediation Capabilities Related to Cybersecurity Incidents*, August 27, 2021 (rescinded), <https://www.whitehouse.gov/wp-content/uploads/2021/08/M-21-31-Improving-the-Federal-Governments-Investigative-and-Remediation-Capabilities-Related-to-Cybersecurity-Incidents.pdf>, accessed December 2, 2026.
[^cpam-lra]: Cybersecurity and Infrastructure Security Agency, *Logging Reference Architecture*, §6.2.4, "Privileged and Administrative Activity", <https://www.cisa.gov/sites/default/files/2026-11/logging-reference-architecture-508c.pdf>, accessed December 2, 2026.
[^cpam-eo]: Executive Order 14028, *Improving the Nation's Cybersecurity*, May 12, 2021, §3(b)(ii) and §10(k), 86 FR 26633, <https://www.govinfo.gov/content/pkg/FR-2021-05-17/html/2021-10460.htm>, accessed December 2, 2026.
[^cpam-ztmm]: Cybersecurity and Infrastructure Security Agency, *Zero Trust Maturity Model*, version 2.0, April 2023, Identity pillar, Access Management and Visibility and Analytics, <https://www.cisa.gov/sites/default/files/2023-04/zero_trust_maturity_model_v2_508.pdf>, accessed December 2, 2026.
[^cpam-scuba]: Cybersecurity and Infrastructure Security Agency, ScubaGear, Microsoft Entra ID secure configuration baseline, MS.AAD.7.4v1 and MS.AAD.7.5v1 (BOD 25-01 requirements) and the note on third-party PAM, <https://raw.githubusercontent.com/cisagov/ScubaGear/main/PowerShell/ScubaGear/baselines/aad.md>, accessed December 2, 2026.
[^cpam-esf]: National Security Agency and Cybersecurity and Infrastructure Security Agency, Enduring Security Framework, *Identity and Access Management Recommended Best Practices for Administrators*, PP-23-0248, March 2023, <https://www.cisa.gov/sites/default/files/2023-12/ESF%20IDENTITY%20AND%20ACCESS%20MANAGEMENT%20RECOMMENDED%20BEST%20PRACTICES%20FOR%20ADMINISTRATORS%20PP-23-0248_508C.pdf>, accessed December 2, 2026.
[^cpam-sp80053]: National Institute of Standards and Technology, SP 800-53 Rev. 5, Moderate baseline (OSCAL profile 5.2.0), <https://raw.githubusercontent.com/usnistgov/oscal-content/main/nist.gov/SP800-53/rev5/json/NIST_SP-800-53_rev5_MODERATE-baseline_profile.json>, accessed December 2, 2026.

*Original research for project use.*
