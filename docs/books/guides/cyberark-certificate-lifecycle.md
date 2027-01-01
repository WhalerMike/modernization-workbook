---
title: "Certificate Lifecycle on CyberArk Certificate Manager"
subtitle: "An implementation guide: building Book 07's certificate lifecycle on CyberArk Certificate Manager, Self-Hosted, from platform build to the six migration waves"
description: "Research under review: a narrated implementation guide for running Book 07's certificate lifecycle management on CyberArk Certificate Manager, Self-Hosted: what the platform is made of, platform build, FIPS posture, issuer integrations, Intune coexistence, discovery and ownership, enrollment automation, and the migration waves."
research-status: in review
research-type: implementation guide
research-book: "Book 07"
date-modified: 2026-10-23
aliases:
  - /docs/research/cyberark-certificate-lifecycle.html
review-status: approved
reviewed-sha256: c0c300fa6e70bc36c4baa753bc879e56a940ea632bfa9fdc053cf1ae1a4f7c08
last-reviewed: 2027-01-01
---
# Certificate Lifecycle on CyberArk Certificate Manager {.unnumbered}

[Book 07 — PKI & Certificates](../b07-pki/index.md) sets the certificate architecture: Microsoft Cloud PKI through Intune for managed devices, a hardened AD CS retained for servers and domain controllers, the Federal PKI for PIV, public CAs for internet-facing names, and one certificate lifecycle management (CLM) platform as the system of record for everything Intune and the PIV system don't manage. This implementation guide builds that CLM layer on CyberArk Certificate Manager, the workbook's recommendation for an agency whose existing machine-identity vendor is CyberArk, so it doesn't add a second CLM vendor.

## Watch or download

{{< fmw-video Research_CyberArk_CLM_Narrated >}}

| Edition | File |
|---|---|
| Deck | [Research_CyberArk_CLM.pptx](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/Research_CyberArk_CLM.pptx) |
| Narrated, self-running (about 20 minutes, captions) | [Research_CyberArk_CLM_Narrated.pptx](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/Research_CyberArk_CLM_Narrated.pptx) |
| Narration script and caption track | [Script](https://github.com/WhalerMike/modernization-workbook/blob/main/presentations/research-cyberark-clm/Research_CyberArk_CLM_Narration_Script.md) · [Captions](https://github.com/WhalerMike/modernization-workbook/blob/main/presentations/research-cyberark-clm/Research_CyberArk_CLM_Narrated.vtt) |

## What it covers

![The guide on one page.](../../images/diagrams/guides/art/clm-opening.png){#fig-clm-opening fig-alt="Chapter overview. Know Every Certificate Before It Expires: One tool to find them, own them and renew them. Part 1, Build: Part 1. Set up the servers; Who may sign in? Part 2, Connect: Part 2. To those who issue certificates. Part 3, Find: Part 3. What do we have?; Who owns it?; Renew it by itself. Part 4, Move: Part 4. In six waves; Turn off the old one. PCs are not in this one: Intune gives PCs their certificates (That does not change). A certificate with no owner is the next outage."}

| Part | Content |
|---|---|
| Orientation | Book 07's issuer map and the CLM's role, and what "the platform" means; prerequisites and decisions: the self-hosted edition (no FedRAMP package exists for the SaaS edition), version 26.1, Windows Server and SQL Server requirements |
| Inside the platform | What the platform is made of: its server roles, the web tier, the back end (processing engines, log servers, the Message Bus), the components switched on per server, drivers, agents, the database and keys, what it connects to, a two-site reference topology, and one certificate's journey through it |
| 1. Build the platform | Architecture and high availability; FIPS posture, and what can't be claimed; console sign-in through Entra single sign-on with certificate-based authentication (design guidance); hardening and least-privilege service accounts; backup and recovery of the database and keys |
| 2. Connect the issuers | The AD CS driver, its permissions and scoping the CA account under ESC7; public and cloud CA drivers in 26.1 (the Entrust driver is gone); Intune coexistence: Intune keeps device certificates, and the CLM's own SCEP-CA option is documented but rejected as a second issuer |
| 3. Discover, own and automate | Discovery scans and CA import; ownership through policy folders tied to identity and CMDB owners; enrollment automation (ACME, EST, SCEP, REST, agents); Kubernetes through cert-manager inside the boundary; ServiceNow (only a third-party Store app) and SIEM |
| 4. Migrate and operate | The build mapped to Book 07's six waves (design guidance); renewal as public TLS lifetimes shrink; monitoring and drift; decommissioning AD CS with the CLM inventory; decisions, vendor asks and next steps |

The backup section holds an assessor's evidence checklist, a risks register, what couldn't be verified or sits behind a login, and the full source list.

## Inside the platform

"The platform" in this guide is CyberArk Certificate Manager, Self-Hosted: a cluster of Windows servers running the same software against one SQL Server database, with a role for each server set by the components switched on. [Book 07, Appendix C — Anatomy of the CLM Platform](../b07-pki/appendix-c-anatomy-of-the-clm-platform.md) describes each component, with notes to CyberArk's 26.1 documentation; the deck's "Inside the platform" section walks through the same four diagrams.

![The platform's server roles: web services and separate non-FIPS ACME servers behind a load balancer, back-end and log servers, the Message Bus, one SQL Server Always On database and an HSM pair.](../../images/diagrams/b07-pki/art/appC-server-roles.png){fig-alt="The server roles of CyberArk Certificate Manager, Self-Hosted: the same software, switched on for different jobs. A load balancer gives one name for the web console, the API, agents and SCEP. Two or more web services servers run the console, API, sign-in, agents and EST, and SCEP if used. Separate ACME servers, not in FIPS mode, have their own load balancer name, because ACME cannot run on a server in FIPS mode. Two or more back-end servers issue, renew, install, revoke, discover and validate. Log and event servers, two at larger sizes, are the only ones that send to the SIEM, email and SNMP. The Message Bus links every server to every other, across sites, over TLS on port 8883. All servers use one active SQL Server Always On database. An HSM pair or a software key protects the database's secrets; if the HSM cannot be reached, the platform stops."}

![What the platform connects to: issuers, installation targets, Entra ID, the CyberArk vault, enrollment clients, the SIEM and ServiceNow.](../../images/diagrams/b07-pki/art/appC-integrations.png){fig-alt="What CyberArk Certificate Manager connects to. In the center, the platform holds inventory, owners and policy, and requests, renews, installs and revokes. Issuers: AD CS, enterprise or standalone; public CAs such as DigiCert and Sectigo; and AWS Private CA and ACM. Where certificates are installed: Windows and IIS without an agent; appliances such as F5, NetScaler and Palo Alto; key stores in PEM, Java and PKCS 12; and cloud and Kubernetes, through Key Vault, AWS and cert-manager. Also connected: Microsoft Entra ID for console sign-in with SAML or OIDC and SCIM; the CyberArk vault for target passwords; self-service requests through ACME, EST, SCEP and REST; the SIEM, by syslog over TLS on port 6514; optionally ServiceNow, through a third-party app and a MID Server; and Kubernetes discovery, which needs the SaaS and so leaves the agency boundary."}

![A two-site reference topology (program design guidance).](../../images/diagrams/b07-pki/art/appC-reference-topology.png){fig-alt="A two-site reference layout for the lifecycle platform. Two load balancer names, one for the web console and API and one for ACME, lead to both sites. Site A, where the database is active, and site B each have four servers: web services, ACME only with FIPS mode off, a back end for that site, and a log server that sends events to the SIEM. The Message Bus needs port 8883 open between all eight servers. SQL Server Always On has one listener for every server, active in site A and standby in site B. HSM-A and HSM-B are in the vendor's high-availability group, with the same partition label on every server. Keep the sites close: a renewal takes about 15 seconds when the database is 30 ms away and about 2 seconds with no delay."}

![One certificate's journey through the platform.](../../images/diagrams/b07-pki/art/appC-certificate-journey.png){fig-alt="One certificate's journey in seven steps. One, find it through network scans, CA import and agents. Two, own it: rules give it a folder and a named owner. Three, issue it: the platform asks the CA. Four, install it: a driver or agent puts it in place. Five, check it with scans, revocation and expiry notices. Six, renew it before expiry, going back to step 3. Seven, end it: revoked or retired when no longer needed. Every step is logged: events go to the SIEM, and the inventory is the evidence an assessor reads."}

## What the research changed in Book 07

![Renewing by hand, and renewing with a tool.](../../images/diagrams/guides/art/clm-two-in-the-morning.png){#fig-clm-two-in-the-morning fig-alt="The Website Goes Down at 2 A.M. Nobody knew the certificate was there. By hand: Someone has to remember. A note on a calendar; That person left; It expired. By the tool: Nobody has to. It found the certificate; It has an owner; It renews before the date. It gets harder by hand each year: Public certificates will last fewer and fewer days."}

The research behind this guide corrected three points in Book 07, now updated:

- **ACME and FIPS** ([Chapter 08](../b07-pki/08-lifecycle-monitoring-and-decommissioning.md)): CyberArk's 26.1 installation guide says FIPS mode isn't supported for its ACME service at all, not only for the win-acme client, so the ACME service runs on dedicated servers outside the FIPS-mode server set.
- **Cloud PKI inventory** ([Chapter 04](../b07-pki/04-the-target-pki.md)): CyberArk documents no Cloud PKI import; reporting those certificates in the CLM needs a custom job from a Microsoft Graph beta report.
- **Scoping the CLM's CA account** ([Chapter 05](../b07-pki/05-who-owns-the-certificate-estate.md)): Microsoft publishes no Windows Server 2025 procedure for certificate-manager restrictions, so the scoping rests on template permissions plus tested allowed and denied requests.

## Status and review

**In review.** Every claim was checked against CyberArk's 26.1 documentation, Microsoft Learn, AWS documentation, the ServiceNow Store, the NIST CMVP list and FedRAMP Marketplace data on October 22, 2026. Open items, including Windows Server 2025 CA support in the vendor's integrations table, which cryptographic module the product uses, and console sign-in with PIV, are listed as vendor asks in the deck. To move this guide to **Proved**, build it in a lab or pilot boundary and record the evidence on this page. Comments and corrections are welcome as [issues on GitHub](https://github.com/WhalerMike/modernization-workbook/issues).

Related: [Book 07 — PKI & Certificates](../b07-pki/index.md), the [Book 07 technical deep dive](../../presentations/index.md#technical-b07), and the research explainer [Who Names the Device After AD?](../explainers/device-naming-after-ad.md), which covers the DNS names certificates carry.

<!-- revisions:start: generated by scripts/generate_revisions.py from data/editions.yml; edit those, not this section -->

## Version and revision history {#version-history}

**Version 2.5**, in [edition 2026.12.4](../../about/archive.md#edition-2026-12-4) (December 10, 2026). Every edition is kept on the [Archive](../../about/archive.md) page; every change between editions is in the [commit history](https://github.com/WhalerMike/modernization-workbook/commits/main/docs/books/guides/cyberark-certificate-lifecycle.md).

| Version | Edition | Date | Changes |
|---|---|---|---|
| 2.5 | [2026.12.4](../../about/archive.md#edition-2026-12-4) | 2026-12-10 | Record edition 2026.12.3: ZTA and Book 11 decks re-recorded, zta-results -Detail ([#1004](https://github.com/WhalerMike/modernization-workbook/pull/1004)) |
| 2.4 | [2026.12.3](../../about/archive.md#edition-2026-12-3) | 2026-12-10 | Record edition 2026.12.2: the 8 re-recorded decks ([#988](https://github.com/WhalerMike/modernization-workbook/pull/988)) |
| 2.3 | [2026.12.2](../../about/archive.md#edition-2026-12-2) | 2026-12-06 | Record edition 2026.12.1: every deck with a video, and the narration audio on a companion Release ([#986](https://github.com/WhalerMike/modernization-workbook/pull/986)) |
| 2.2 | [2026.12.1](../../about/archive.md#edition-2026-12-1) | 2026-12-06 | Record edition 2026.12: 42 re-recorded decks, every published deck and the Word editions ([#983](https://github.com/WhalerMike/modernization-workbook/pull/983)) |
| 2.1 | [2026.12](../../about/archive.md#edition-2026-12) | 2026-12-05 | Record Release 2.0 (edition 2026.11.5, the baseline) ([#494](https://github.com/WhalerMike/modernization-workbook/pull/494)); Commercial Azure and PIV only: remove Azure Government and CAC (rest) ([#625](https://github.com/WhalerMike/modernization-workbook/pull/625)); Approve all waiting pages (Nov 18) and the accepted decisions ([#653](https://github.com/WhalerMike/modernization-workbook/pull/653)); Guides and training: the workbook's decisions read as recommendations ([#902](https://github.com/WhalerMike/modernization-workbook/pull/902)); Approve all 293 waiting pages (Mike: "Approve all") ([#965](https://github.com/WhalerMike/modernization-workbook/pull/965)) |
| 2.0 | [2026.11.5](../../about/archive.md#edition-2026-11-5) | 2026-11-08 | Release 2.0, the baseline: checked against every other book; Draft becomes Baseline; Edition 2026.11.4: record the edition and point deck links at it ([#362](https://github.com/WhalerMike/modernization-workbook/pull/362)); Review gate ignores the edition tag in deck links; four decks build again ([#363](https://github.com/WhalerMike/modernization-workbook/pull/363)) |
| 1.3 | [2026.11.4](../../about/archive.md#edition-2026-11-4) | 2026-11-05 | Approve ten pages on Mike's word, and drop two names from the briefs ([#360](https://github.com/WhalerMike/modernization-workbook/pull/360)) |
| 1.2 | [2026.11.3](../../about/archive.md#edition-2026-11-3) | 2026-11-05 | Review gate: Mike's approval of the 15 implementation guides gated on November 3 ([#348](https://github.com/WhalerMike/modernization-workbook/pull/348)) |
| 1.1 | [2026.11.1](../../about/archive.md#edition-2026-11-1) | 2026-11-01 | Edition 2026.11: record the edition, and publish the four gate-level decks and videos ([#282](https://github.com/WhalerMike/modernization-workbook/pull/282)) |
| 1.0 | [2026.11](../../about/archive.md#edition-2026-11) | 2026-11-01 | Retire Research: move each page to a home by type (guides, training, reference, evaluations, explainers) ([#269](https://github.com/WhalerMike/modernization-workbook/pull/269)) |

: Versions of this guide, newest first {.striped .hover}

<!-- revisions:end -->
