---
title: "Microsoft's Security Suite or Specialist Tools"
subtitle: "What federal agencies have authorized, where the suite fits a Microsoft 365 GCC agency, and when to keep or add another vendor"
description: "Research draft: Microsoft Defender, Sentinel, Purview, Entra and Intune compared with the specialist tools agencies also use, category by category, with the agency authorizations recorded on the FedRAMP Marketplace, the evidence on why agencies run a mix, GCC limits, and a rule for choosing."
research-status: draft
research-type: evaluation
research-book: "Book 12"
date-modified: 2026-12-15
last-reviewed: 2026-12-15
---

# Microsoft's Security Suite or Specialist Tools {.unnumbered}

Agencies on Microsoft 365 GCC often already hold licenses for much of Microsoft's security suite. Many also run CrowdStrike, Splunk, Zscaler, Okta or Tenable. This evaluation asks three questions: what do agencies use, where does the Microsoft suite fit, and when is a specialist the better choice?

**Short answer:** the public record shows a mix, not a switch to one vendor. The workbook recommends starting with the tool the agency already owns, testing it against the requirement, and adding a specialist only for a gap someone has written down *(design guidance)*.

::: {.callout-note}
## Sources and labels
Facts were checked on December 15, 2026, and are footnoted. Statements marked *(design guidance)* are the workbook's recommendations. Statements marked *(general knowledge)* reflect common market understanding and have no primary source here. Product names are examples, not endorsements. The [verification log](https://github.com/WhalerMike/modernization-workbook/blob/main/docs/evaluations/_verification/microsoft-security-suite-or-specialists.md) lists every claim.
:::

## What the research found

- **Both are widely authorized.** Microsoft 365 GCC has 99 recorded agency authorizations, and CrowdStrike, Okta, Zscaler and Splunk each have more than 25.[^sts-mkt]
- **No public source counts who runs Defender, Sentinel or Purview.** The Marketplace records Microsoft 365 and Azure as whole offerings, so it can't show which security products inside them an agency turned on.
- **The government lacks a full view too.** In June 2025 GAO reported that CISA "has not fully achieved government-wide visibility into agency EDR solutions."[^sts-gao]
- **Licensing shapes the choice.** Microsoft offered agencies free, limited-time G5 security features and installation help after a 2021 White House summit, according to ProPublica.[^sts-propublica]
- **CISA funds non-Microsoft tools as well.** CrowdStrike says CISA chose it in 2021 as one of the major platforms for endpoint detection and response (EDR).[^sts-cs2021]

## What agencies have authorized {#what-agencies-have-authorized}

The FedRAMP Marketplace records each agency authorization of a cloud offering. It is the best public evidence of federal use, with three limits:

- An authorization shows that an agency approved the offering, not how widely it is deployed.
- Software an agency runs itself, such as an on-premises SIEM or scanner, doesn't appear.
- Counts for broad offerings cover every service in them, not only security.

Compare the rows with care. They aren't market shares.

| Offering | Main category | Certification class | Authorizations | Agencies named |
|---|---|---|---|---|
| Microsoft 365 GCC | Whole productivity suite | D | 99 | 52 |
| Azure Commercial Cloud | Whole cloud platform, including Sentinel | D | 89 | 42 |
| Okta (two offerings) | Identity | C and D | 48 | 25 |
| Zscaler Private Access (two) | Private application access | C and D | 42 | 21 |
| CrowdStrike Falcon for Government | EDR | D | 37 | 20 |
| Zscaler Internet Access (two) | Secure web gateway | C and D | 35 | 19 |
| Splunk Cloud Platform (two) | SIEM and log analytics | C and D | 29 | 16 |
| Google Cloud | Whole cloud platform, including Google SecOps | D | 29 | 14 |
| Palo Alto Networks (two) | Cortex, Prisma and other services | C and D | 28 | 17 |
| Tenable Government Solutions | Vulnerability management | C | 19 | 12 |
| Qualys (two) | Vulnerability management | C and D | 19 | 16 |
| RelativityOne Government | eDiscovery | C | 19 | 15 |
| Varonis (two) | Data security | C | 10 | 5 |
| BeyondTrust | Privileged access | C | 9 | 8 |
| Elastic Cloud (two) | SIEM and search | C and D | 9 | 7 |
| Proofpoint email security (two) | Email security | C | 9 | 4 |
| SentinelOne Singularity | EDR | D | 8 | 4 |
| Wiz for U.S. Government | Cloud posture | D | 8 | 8 |
| Armis | Asset and OT visibility | C | 7 | 6 |
| Tanium Cloud | Endpoint management | C | 5 | 3 |
| Netskope NewEdge Government | Security service edge | D | 4 | 4 |
| Trellix GovCloud Security Platform | Endpoint security | D | 4 | 4 |

: Agency authorizations recorded on the FedRAMP Marketplace, December 15, 2026[^sts-mkt] {.striped .hover}

Where a row covers two offerings, the authorizations are added together, and an agency that uses both is counted once under "Agencies named."

## The suite, category by category {#the-suite}

"Defender, Sentinel and Purview" leaves out several products. This table lists the full set, common alternatives, and where the workbook already covers each one. [Book 14, Appendix B](../books/b14-compliance/appendix-b-product-inventory-questionnaire.md) has the questionnaire for recording what the agency runs today.

| Category | Microsoft | Common alternatives *(general knowledge)* | Covered in |
|---|---|---|---|
| Endpoint detection and response | Defender for Endpoint | CrowdStrike, SentinelOne, Trellix, Cortex XDR | [Defender XDR guide](../books/guides/defender-xdr-implementation.md) |
| SIEM and automated response | Sentinel | Splunk, Elastic, Google SecOps, Cortex XSIAM, IBM QRadar | [Book 12, Chapter 05](../books/b12-security-operations/05-from-log-warehouse-to-detection.md) |
| Data protection | Purview | Varonis, Forcepoint, Symantec DLP, Netskope | [Book 20](../books/b20-information-protection/index.md) |
| eDiscovery | Purview eDiscovery | RelativityOne | Not compared elsewhere |
| Identity provider | Entra ID, Entra ID Protection | Okta, Ping Identity | [Book 02](../books/b02-identity/index.md) |
| Identity governance | Entra ID Governance | SailPoint, Saviynt | [Book 04, Chapter 09](../books/b04-access/09-access-governance.md) |
| Privileged access | Entra Privileged Identity Management (PIM) | CyberArk, BeyondTrust, Delinea | [CyberArk evaluation](cyberark-pam-federal.md) |
| Active Directory threat detection | Defender for Identity | CrowdStrike, Semperis, Silverfort | [Book 02, Chapter 06](../books/b02-identity/06-who-owns-the-migration.md) |
| Device management | Intune, Configuration Manager | Tanium, BigFix, Jamf, Omnissa Workspace ONE | [Book 05](../books/b05-devices/index.md) |
| Email security | Defender for Office 365 | Proofpoint, Mimecast, Abnormal AI | Not compared elsewhere |
| SaaS security | Defender for Cloud Apps | Netskope, Zscaler, Palo Alto Networks | [Defender XDR guide](../books/guides/defender-xdr-implementation.md) |
| Cloud posture | Defender for Cloud | Wiz, Prisma Cloud and Cortex Cloud | [Book 12, Chapter 08](../books/b12-security-operations/08-cloud-native-posture.md) |
| Network access | Entra Internet Access, Entra Private Access | Zscaler, Prisma Access, Netskope, Cisco | [Book 09, Chapter 05](../books/b09-network/05-sd-wan-sase-and-governed-transport.md) |
| Vulnerability management | Defender Vulnerability Management | Tenable, Qualys, Rapid7 | [Book 12, Chapter 06](../books/b12-security-operations/06-vulnerability-management.md) |
| Operational technology (OT) and IoT | Defender for IoT | Claroty, Nozomi Networks, Dragos, Armis | Not compared elsewhere |
| Security AI assistant | Security Copilot | CrowdStrike Charlotte AI, Gemini in Google SecOps | Not compared elsewhere |

: Microsoft security products, alternatives and existing coverage {.striped .hover}

Being in this table doesn't mean a product is authorized. On December 15, 2026, a search of the Marketplace found no offering from Forcepoint, Dragos, Jamf, Semperis or Silverfort. Claroty's was in process, and Ping Identity's and Delinea's new ones were in initial implementation.[^sts-mkt] Software an agency runs on its own systems is outside FedRAMP and is assessed in the agency's own authorization.

## Why agencies run a mix

- **Licensing.** ProPublica reported in November 2024 that Microsoft's offer gave agencies temporary G5 security features and consultants to install them. Former Microsoft salespeople said they advised agencies to drop competing products. Microsoft said agencies "were free to engage with other vendors."[^sts-propublica]
- **Government-wide pricing.** GSA's OneGov agreements cover Microsoft and several competitors ([next section](#buying-dates)).
- **CISA's programs.** The Continuous Diagnostics and Mitigation (CDM) program "partially supports" agency EDR, according to GAO.[^sts-gao] In October 2026 CrowdStrike announced that its SIEM had joined a CISA-funded shared service for eligible agencies that already use its EDR.[^sts-cs2026]
- **Estates that aren't all Microsoft.** Network equipment, Linux, several clouds and OT often come with tools of their own *(general knowledge)*.
- **Concentration risk.** Some agencies prefer that one vendor not supply the platform, the identity provider and the tools that watch both *(general knowledge)*.

Large enterprises show a similar split. Microsoft reported 28.6% of the modern endpoint security market for 2024, citing IDC.[^sts-idc] That is first place, and it leaves more than 70% with other vendors.

## Where the suite is strong, and where to test it

These are the workbook's judgments for a GCC agency *(design guidance)*.

| Position | Categories | Why |
|---|---|---|
| Start with Microsoft | Identity provider, Microsoft 365 data protection, Entra and Azure privileged roles | The controls sit inside the service they protect |
| Compare before deciding | EDR, SIEM, email security, device management, vulnerability management | Strong specialists exist, and the agency may already run one well |
| Expect to need more | OT, privileged accounts outside Entra and Azure, data outside Microsoft 365, clouds Defender doesn't cover | The suite doesn't reach the whole estate |

For network access, use the requirements and coexistence designs in [Book 09, Chapter 05](../books/b09-network/05-sd-wan-sase-and-governed-transport.md).

### GCC limits to check first

- **Defender:** GCC has most of the suite, but not Defender for IoT's enterprise IoT security.[^sts-xdrgov] The [Defender XDR guide](../books/guides/defender-xdr-implementation.md) lists availability feature by feature.
- **Defender for Identity:** new features reach GCC within 90 days of release.[^sts-mdigov]
- **Purview:** availability varies by feature. Microsoft's GCC planning page gives the status of each.[^sts-purviewgcc]
- **Sentinel:** it runs in Azure, not in Microsoft 365 GCC. After March 31, 2027, it will be supported only in the Defender portal.[^sts-sentinelportal]
- **Security Copilot:** Microsoft's FAQ doesn't say whether it is available in GCC.[^sts-copilot] Get a written answer from Microsoft before planning on it.

## How to choose {#how-to-choose}

This applies the owned-tool-first rule in [Book 12, Chapter 08](../books/b12-security-operations/08-cloud-native-posture.md#the-owned-tool-first-decision-across-a-multi-cloud-estate) to every category *(design guidance)*. Under that rule, a Microsoft product has to earn its place by reaching the platforms it is meant to cover.

1. **Record what the agency owns.** Include licenses that are paid for but not turned on.
2. **Write the requirement first.** Name the control, the platforms to cover and the evidence needed.
3. **Test the owned tool in a pilot.** Use the agency's own tenant and data.
4. **Write down each gap.** A gap is a requirement the tool didn't support in the pilot, not a missing feature on a comparison chart.
5. **Add a specialist for that gap.** Check its FedRAMP listing on the day of the decision.
6. **Retire the overlap.** Two tools for one job need a reason and an owner.

**Don't replace a working EDR or SIEM only because a license now includes another.** Run both side by side first, and compare detections, coverage, analyst effort and full cost.

### What to measure in a pilot

| Measure | Question |
|---|---|
| Coverage | What share of the authoritative inventory reports to the tool? |
| Detection | Which agreed test techniques raised an alert, and how fast? |
| Effort | How many analyst hours did triage and tuning take? |
| Cost | What is the full cost, including log ingestion, retention and staff? |
| Evidence | Does the output fit the [evidence contract](../books/b12-security-operations/02-the-evidence-contract.md)? |
| Exit | Can the agency export its data and detection rules? |

For SIEM cost, size the pilot against OMB M-26-14, which replaced M-21-31 in May 2026. [Book 12, Chapter 01](../books/b12-security-operations/01-you-cant-defend-what-you-cant-see.md) gives its logging baseline.

## Federal requirements this choice supports

No product satisfies a requirement by being installed. The agency still owns the parameters, the procedures and the assessment.

| Category | Supports | Evidence to keep |
|---|---|---|
| EDR | SI-3, SI-4; OMB M-22-09 (Devices) | Coverage against inventory; detection test results |
| SIEM | AU-6, SI-4; OMB M-26-14 | Enabled rules, incidents and closures |
| Data protection | AC-4, SC-28 | Label and DLP policy exports; alert reviews |
| Privileged access | AC-6, AC-6(5) | Role assignments, approvals and session records |
| Vulnerability management | RA-5; BOD 26-04 | Scan scope and dated findings |
| Cloud posture | CM-6, CA-7 | Posture findings and their closure |

[Book 12, Appendix A](../books/b12-security-operations/appendix-a-requirements-mapping.md) has the full mapping.

## Buying dates to check {#buying-dates}

| GSA OneGov offer | Date | Status on December 15, 2026 |
|---|---|---|
| Microsoft, including Sentinel and Entra ID Governance discounts | Opt-in "through September 2026"[^sts-onegov-ms] | The announced window has passed, but GSA still lists the offer with "Dates vary";[^sts-onegov] confirm with GSA |
| Google SecOps | December 31, 2026[^sts-onegov] | Expires in about two weeks |
| Tenable cloud security | March 31, 2027[^sts-onegov-ten] | Open |
| Elastic | September 30, 2027[^sts-onegov] | Open |
| Palo Alto Networks (software firewalls, Prisma Access, cloud security) | January 31, 2028[^sts-onegov-pan] | Open |

: OneGov security offers and their dates {.striped .hover}

A discount is not a reason to choose a tool. Price the renewal, not only the first term *(design guidance)*.

## Decisions the agency owns

| Decision | Who decides |
|---|---|
| Which tool is primary in each category | CISO, with the platform owners |
| Whether one vendor may supply both the platform and its monitoring | CIO and CISO |
| Whether to accept a documented gap | Authorizing official |
| When an overlapping tool retires | CISO and the contract owner |

## What couldn't be verified

- How many agencies run Defender, Sentinel or Purview. No public count was found.
- SIEM market share. No primary source was found.
- Whether Microsoft's OneGov opt-in window was extended past September 2026.
- Whether Security Copilot is available in GCC.
- The alternatives marked *(general knowledge)*. They are examples to start a market survey, not the result of one.

**Status:** research draft. It needs the editor's review before it is used as guidance.

[^sts-mkt]: FedRAMP Marketplace product data, <https://www.fedramp.gov/marketplace/products.json> (last change December 15, 2026; accessed Dec 15, 2026). "Authorizations" is the record's own count; "Agencies named" counts the distinct names in its agency authorization list. Offering IDs are in the verification log.
[^sts-gao]: Government Accountability Office, GAO-25-107470, *Cybersecurity: Network Monitoring Program Needs Further Guidance and Actions*, June 11, 2025, <https://files.gao.gov/reports/GAO-25-107470/index.html> (accessed Dec 15, 2026).
[^sts-propublica]: ProPublica, "Microsoft's 'Free' Plan to Upgrade Government Cybersecurity Boxed Out Competitors, Insiders Say," November 15, 2024, <https://www.propublica.org/article/microsoft-white-house-offer-cybersecurity-biden-nadella> (accessed Dec 15, 2026). Third-party source.
[^sts-cs2021]: CrowdStrike, "CISA Selects CrowdStrike to Protect the Nation's Critical Endpoints and Workloads," December 1, 2021, <https://www.crowdstrike.com/en-us/press-releases/cisa-selects-crowdstrike-to-protect-the-nations-critical-endpoints-and-workloads/> (accessed Dec 15, 2026). Vendor statement.
[^sts-cs2026]: CrowdStrike, "CrowdStrike Expands Federal SOC Modernization Through CISA-Funded SIEMaaS," October 1, 2026, <https://www.crowdstrike.com/en-us/blog/crowdstrike-expands-federal-soc-modernization-via-cisa-siemaas/> (accessed Dec 15, 2026). Vendor statement.
[^sts-idc]: Microsoft Security Blog, "Microsoft ranked number one in modern endpoint security market share third year in a row," August 27, 2025, citing IDC, *Worldwide Modern Endpoint Security Market Shares, 2024* (US53349725, May 2025), <https://www.microsoft.com/en-us/security/blog/?p=141891> (accessed Dec 15, 2026). Vendor statement; the IDC report wasn't read.
[^sts-xdrgov]: Microsoft Learn, "Microsoft Defender for US Government," <https://learn.microsoft.com/defender-xdr/usgov> (accessed Dec 15, 2026).
[^sts-mdigov]: Microsoft Learn, "Microsoft Defender for Identity for US Government offerings," <https://learn.microsoft.com/defender-for-identity/us-govt-gcc-high> (accessed Dec 15, 2026). The page covers GCC despite its address.
[^sts-purviewgcc]: Microsoft Learn, "Plan for Microsoft Purview compliance and risk management solutions – GCC deployments," <https://learn.microsoft.com/office365/servicedescriptions/microsoft-365-service-descriptions/microsoft-365-tenantlevel-services-licensing-guidance/plan-for-microsoft-purview-gcc-deployments> (accessed Dec 15, 2026).
[^sts-sentinelportal]: Microsoft Learn, "Microsoft Sentinel in the Microsoft Defender portal," <https://learn.microsoft.com/azure/sentinel/microsoft-sentinel-defender-portal> (accessed Dec 15, 2026).
[^sts-copilot]: Microsoft Learn, "Microsoft Security Copilot frequently asked questions," <https://learn.microsoft.com/copilot/security/faq-security-copilot> (accessed Dec 15, 2026).
[^sts-onegov]: General Services Administration, OneGov offers, <https://itvmo.gsa.gov/onegov/> (accessed Dec 15, 2026).
[^sts-onegov-ms]: General Services Administration, "Multi-Billion Dollar GSA OneGov Agreement with Microsoft Brings Steep Discounts for Microsoft 365, Copilot, and Azure Cloud Services," September 2, 2025, <https://www.gsa.gov/about-us/newsroom/news-releases/multibillion-dollar-gsa-onegov-agreement-with-microsoft-brings-steep-discounts-09022025> (accessed Dec 15, 2026).
[^sts-onegov-ten]: General Services Administration, "GSA, Tenable Announce OneGov Agreement to Strengthen Federal Cloud Security," December 11, 2025, <https://www.gsa.gov/about-gsa/newsroom/news-releases/gsa-tenable-announce-onegov-agreement-12112025> (accessed Dec 15, 2026).
[^sts-onegov-pan]: General Services Administration, "GSA Fortifies Federal Cybersecurity Defenses with Palo Alto Networks OneGov Agreement," December 4, 2025, <https://www.gsa.gov/about-us/newsroom/news-releases/gsa-fortifies-federal-cybersecurity-with-palo-alto-networks-onegov-12042025> (accessed Dec 15, 2026).
