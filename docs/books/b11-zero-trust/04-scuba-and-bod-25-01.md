---
title: "Chapter 04 — SCuBA and BOD 25-01"
description: "What CISA's SCuBA project provides, what Binding Operational Directive 25-01 requires of federal civilian agencies for their cloud tenants, which policies are mandatory, and where the directive stops."
doc-type: workbook-chapter
audience: [Executive, Technical, Customer]
family: b11-zero-trust
book: B11
part: What
series-order: 4
status: baseline
lifecycle: active
tiers_adopted: []
lifecycle_review: 2027-04-01
---

# Chapter 04 — SCuBA and BOD 25-01

*BOD 25-01 is a short list of concrete obligations, and the one that matters most is the one agencies count least: fixing what the scan finds.*

::: {.callout-note}
## In this chapter
What CISA's Secure Cloud Business Applications (SCuBA) project publishes, and the six required actions of BOD 25-01 with their dates. How the mandatory-policy list differs from the full baselines, how Google Workspace came into scope, and the ways agencies can report. What the directive doesn't cover, and why half of its required actions are administrative while the rest, which amount to remediation, are architectural.
:::

![The chapter on one page.](../../images/diagrams/b11-zero-trust/art/ch04-opening.png){#fig-ch04-opening fig-alt="Chapter overview. SCuBA and BOD 25-01: CISA wrote the list. You must do it, and prove it. Part 1, The list: CISA's baselines. 109 rules (For Microsoft 365); 56 are required (As of December 2026); Google Workspace, too. Part 2, Paperwork: It takes days. List your tenants; Run the tool and report; Explain what does not match. Part 3, Real work: This makes you safer. Fix what it finds; Keep up with new rules; Set up new tenants right. What it does not look at: Active Directory; Laptops and servers; The network; Azure subscriptions. You can pass, and still be open somewhere else. If the tool and CISA's page disagree, follow the page."}

CISA's Zero Trust Maturity Model and OMB M-22-09 describe a target for the whole agency ([Chapter 03](03-what-the-mandates-require.md)). BOD 25-01 is narrower and more concrete. It doesn't ask for "Zero Trust" or "better cloud security." It names a set of configuration settings for cloud business applications, tells agencies to implement them, and tells them how to prove it. For Microsoft 365 it is the most specific federal statement of what a correctly configured tenant looks like, which is why this book treats it as the Microsoft 365 baseline that a whole-agency assessment builds on.

![BOD 25-01's six required actions split into administrative obligations and the substantive one they exist to serve.](../../images/diagrams/b11-zero-trust/art/ch04-bod-25-01-obligations.png){#fig-ch04-bod-25-01-obligations fig-alt="The six actions in CISA's directive, BOD 25-01: three are paperwork and setup, and three are real work. Paperwork, done in days: action 1, list your tenants and update the list every year; action 2, run the tools and report, continuously or every quarter; action 6, explain in every report what does not match. Real work, which makes you safer: action 3, turn on the required settings, due June 20, 2025; action 4, keep up when the list changes, on CISA's dates; action 5, set up new tenants before anyone signs the authorization to operate. Count open problems and not reports sent: each one gets a fix date or a signed risk acceptance."}

## What SCuBA is

CISA established the SCuBA project in 2022 to address cybersecurity and visibility gaps in federal cloud business applications. It publishes secure configuration baselines for Microsoft 365 and Google Workspace, two no-cost assessment tools (ScubaGear for Microsoft 365 and ScubaGoggles for Google Workspace), and supporting guidance, including Hybrid Identity Solutions guidance on identity interoperability between on-premises and cloud systems and a Technical Reference Architecture.[^c04-scuba] The Hybrid Identity Solutions Guidance compares federation, pass-through authentication, password synchronization and cloud primary authentication, and recommends passwordless, cloud-primary authentication with cloud-only privileged accounts;[^c04-hisg] [Book 02, Appendix A](../b02-identity/appendix-a-federal-requirements-crosswalk.md#cisa-hybrid-identity-solutions-guidance) maps each of its recommendations to the workbook.

Each baseline is a document of numbered policies, each written as a SHALL or a SHOULD and identified by product and version, for example `MS.AAD.1.1v1`, "Legacy authentication SHALL be blocked."[^c04-aad] The baselines and the tool ship together: ScubaGear's repository holds the Microsoft 365 baseline documents alongside the code that tests them. The current release is ScubaGear 2.0.0, published October 22, 2026; its baselines cover Microsoft Entra ID, Security Suite, Exchange Online, Power BI, Power Platform, SharePoint and Teams. Security Suite replaces the Defender baseline that the previous release, 1.8.0 (May 7, 2026), shipped, and 2.0.0 also adds and renumbers policies.[^c04-scubagear][^c04-psgallery] This chapter's policy counts come from the 2.0.0 baseline documents. CISA's Required Configurations page, updated December 11, 2026, lists the same policy IDs that 2.0.0 marks as required; for the seven weeks before that the tool and the list disagreed. The section on the mandatory list below sets out what changed, and [Chapter 05](05-two-assessment-tools.md) covers what the version change means for an assessment.

## What BOD 25-01 requires

CISA issued Binding Operational Directive 25-01, *Implementing Secure Practices for Cloud Services*, on December 17, 2024. It binds Federal Civilian Executive Branch agencies, and it applies to every production or operational cloud tenant operating in or as a federal information system for which CISA has published a finalized SCuBA baseline. At issuance that meant Microsoft 365 only; baselines CISA finalizes later come into scope when they're issued.[^c04-bod2501] It has six required actions:[^c04-bod2501]

| # | Required action | Deadline |
|---|---|---|
| 1 | Identify every in-scope tenant and report its name and the owning agency or component | February 21, 2025; updated every year in the first quarter |
| 2 | Deploy all SCuBA assessment tools for in-scope tenants and begin continuous reporting, either through CISA's continuous monitoring solution or by reporting quarterly in a CISA-approved, machine-readable format | April 25, 2025 |
| 3 | Implement all mandatory SCuBA policies in effect at issuance, as listed on CISA's Required Configurations page | June 20, 2025 |
| 4 | Implement later updates to the mandatory policies | On the timelines the Required Configurations page sets |
| 5 | For a new tenant, implement the mandatory baselines and begin continuous monitoring before granting an authorization to operate | Before the ATO |
| 6 | Identify and explain deviations in the tool output when reporting to CISA | With each report |

Three further provisions shape how an agency lives with the directive. Authorizing officials may accept risk for deviations from the mandatory policies to meet operational needs, under agency policy, and CISA reviews and resolves the deviations they submit. CISA maintains the list of mandatory policies and notifies agencies when it changes. And any baseline not updated within one year automatically falls out of scope.[^c04-bod2501]

The directive's own background states the purpose plainly: agencies are to implement the baselines, use the tools, and "remediate deviations from the secure configuration baselines."[^c04-bod2501] (The source paper for this chapter tabulated BOD 25-01 as five obligations ending in "remediate"; the directive has six required actions, and remediation is what actions 3 to 5 amount to in practice, not a separate numbered action.)

### What "in scope" means

CISA's implementation guidance (updated July 27, 2026) defines the boundary more tightly than the directive's one sentence. A production or operational tenant is one used to conduct official government business; tenants used mainly for testing or development are out. The tenant must be part of a federal information system inside the agency's authorization boundary. And the scope is limited to software as a service: platform and infrastructure services are out, so Azure subscriptions are not covered even when they share an Entra ID tenant with Microsoft 365. Only the mandatory policies are required.[^c04-guidance]

## The mandatory list is a subset of the baselines

The baselines and the mandatory list are different things, and confusing them leads to two opposite mistakes: treating every SHALL in a baseline as binding, or treating the mandatory list as the whole of good practice.

The Required Configurations page is the authority for what BOD 25-01 makes binding. For Microsoft 365, the page as updated December 11, 2026 lists 56 policies, each due at the end of each fiscal quarter:[^c04-required]

| Product | Mandatory policies (Required Configurations page) | Policies in the ScubaGear 2.0.0 baseline | Marked as a BOD 25-01 requirement in 2.0.0 |
|---|---:|---:|---:|
| Microsoft Entra ID | 22 | 34 | 22 |
| Security Suite (replaces Microsoft Defender) | 8 | 24 | 8 |
| Exchange Online | 10 | 12 | 10 |
| Power Platform | 4 | 9 | 4 |
| SharePoint Online and OneDrive | 8 | 8 | 8 |
| Microsoft Teams | 4 | 14 | 4 |
| Power BI | none listed | 8 | 0 |
| **Total** | **56** | **109** | **56** |

The third column counts the numbered policy statements in each 2.0.0 baseline document, and the fourth counts the policies each document marks with its BOD 25-01 requirement indicator.[^c04-baselines] The two sets match policy for policy, not only in number. So in Entra ID, for example, 22 of 34 policies are on CISA's list. The rest are CISA's recommendations but not BOD 25-01 obligations at the time of writing.[^c04-required][^c04-aad]

![Required policies and all baseline policies, by product.](../../images/diagrams/b11-zero-trust/art/ch04-109-and-56.png){#fig-ch04-109-and-56 fig-alt="CISA's Microsoft 365 baseline holds 109 policies, and 56 are required, as of December 2026 with ScubaGear 2.0.0. Entra ID: 22 of 34. Security Suite: 8 of 24. Teams: 4 of 14. Exchange Online: 10 of 12. Power Platform: 4 of 9. SharePoint and OneDrive: 8 of 8. Power BI: 0 of 8. Do the 56 first, then look at the other 53, which are still good advice from CISA."}

The fall from 134 policies in 1.8.0 to 109 in 2.0.0 is mostly a move, not a loss. Release 2.0.0 retired the Defender baseline and moved its policies, Exchange Online sections 8 to 17 (data loss prevention, attachment filtering, malware scanning, impersonation, anti-spam, Safe Links, alerts and audit logging) and Teams sections 6 to 8 (data loss prevention and malware scanning) into the new Security Suite baseline, combining some of them along the way. It dropped a small number of SHOULD policies that ScubaGear couldn't assess. CISA publishes a migration file that maps every old policy ID to its new one, and a removed-policies document with the reason for each removal.[^c04-baselines][^c04-transition]

### What changed on December 11, 2026

The list changes. A revised policy carries a new version suffix, and the page gives the month each policy was added or modified: for example, MS.TEAMS.1.2v2 in August 2025, and MS.TEAMS.2.1v2 and 2.2v2 in August 2026.[^c04-required]

The largest change so far followed ScubaGear 2.0.0. Its release notes, on October 22, 2026, grouped the changes below under "BOD 25-01 required configuration policy changes," and its baselines marked 56 policies as BOD 25-01 requirements.[^c04-release][^c04-baselines] CISA's page still listed 50 on October 26, 2026. The December 11 update adopted every one of the tool's changes, so the two now agree.[^c04-required]

| Product | CISA's page on October 26, 2026 (50 policies) | CISA's page since December 11, 2026, and ScubaGear 2.0.0 (56 policies) |
|---|---|---|
| Entra ID | MS.AAD.3.2v1: an alternative MFA method, if phishing-resistant MFA isn't yet enforced | MS.AAD.3.2v2: MFA for all users, checked independently of MS.AAD.3.1v1 |
| Entra ID | MS.AAD.3.5 not listed | MS.AAD.3.5v2: SMS, voice call and email one-time passcodes disabled, no longer dependent on the authentication methods migration (MS.AAD.3.4v1) |
| Entra ID | Not listed | MS.AAD.9.1v1, new: risky AI agents blocked. Requires Entra ID P2 and either Microsoft Agent 365 or Microsoft 365 E7 |
| Defender, now Security Suite | Eight MS.DEFENDER policies: preset security policies (1.1 to 1.5), data loss prevention (4.1v2), alerts (5.1) and audit logging (6.1) | Eight MS.SECURITYSUITE policies: 1.1 to 1.3 (click-to-run attachments blocked, post-delivery scanning, malware quarantined or dropped) in place of the preset-policy requirements; 3.1 (data loss prevention), 4.1 (alerts) and 5.1 (audit logging) in place of their Defender counterparts; and two new ones, 6.1 (spam and phishing kept out of the inbox) and 6.2 (no allowed domains in inbound anti-spam policies) |
| Exchange Online | MS.EXO.2.2v2: SPF must hard-fail (`-all`) | MS.EXO.2.2v3: hard fail or soft fail (`~all`) both comply |
| SharePoint and OneDrive | Four policies | All eight policies, adding 1.3v1 (external sharing limited to approved domains or security groups), 3.1v1 (expiry of 30 days or less for "Anyone" links), 3.2v1 ("Anyone" links view-only) and 3.3v2 (reauthentication within 30 days for verification-code users, now also when sharing is set to existing guests) |

The SharePoint policies and MS.AAD.3.5 aren't new to the baselines; 2.0.0 was the first release to mark them as required.[^c04-release][^c04-aad] The table's sources are the release notes, the 2.0.0 baseline documents and CISA's page.[^c04-release][^c04-baselines][^c04-required]

What this means for an agency:

1. **Eight policies are newly binding.** They are MS.AAD.3.5v2, MS.AAD.9.1v1, MS.SECURITYSUITE.6.1v1 and 6.2v1, and the four added SharePoint policies. A tenant that fails one now has a BOD 25-01 deviation: fix it, or explain it in the report and have the authorizing official accept the risk under agency policy.[^c04-bod2501] If an earlier report recorded these failures only as notice of what was coming, reclassify them.
2. **The due date is the end of each fiscal quarter.** The page gives the new policies no separate start date.[^c04-required] The first quarter to end after the update ends December 31, 2026, so plan to that date.
3. **Some settings changed meaning as well as ID.** A domain whose SPF record ends in `~all` failed MS.EXO.2.2v2 and passes MS.EXO.2.2v3. MFA for all users, MS.AAD.3.2v2, is now checked whether or not phishing-resistant MFA is enforced.
4. **A 2.0.0 report matches the list by ID; a 1.8.0 report doesn't.** The eight Defender IDs, MS.AAD.3.2v1 and MS.EXO.2.2v2 are gone from the page and from 2.0.0's output. To compare with an earlier report, use CISA's migration file, not a string match.[^c04-transition]

The tool and the list can part again at the next release. When they do, the page governs: the directive makes later updates mandatory on the timelines the page sets.[^c04-bod2501] An agency should track the page, pin the baseline version it assesses against, and treat a new indicator in the repository as notice of what is coming rather than as an obligation already in force. ScubaGear 2.0.0 also adds three Entra ID SHOULD policies, MS.AAD.5.5v1 to 5.7v1 (application password and certificate lifetimes), that carry no BOD 25-01 indicator.[^c04-aad]

![CISA's page decides what is required; the tool gives early notice.](../../images/diagrams/b11-zero-trust/art/ch04-page-or-tool.png){#fig-ch04-page-or-tool fig-alt="If the tool and the page disagree, which has happened before and can happen again, the page decides. When ScubaGear marks a new policy it is a heads-up that it may be required soon. When CISA's Required Configurations page lists it, it is required, with a date. In October 2026 the tool marked 56 policies while the page listed 50; on December 11 the page listed 56, about seven weeks of warning for anyone who was looking. Follow the page and watch the tool. Pin the tool version you test with so results can be compared."}

### SCuBA and the CIS Microsoft 365 benchmark {#scuba-and-cis-m365}

The Center for Internet Security (CIS) also publishes a baseline for the same tenant: the CIS Microsoft 365 Foundations Benchmark, version 7.0.0.[^c04-cis-m365] Agencies ask whether they need both. For a federal civilian tenant the answer is SCuBA: BOD 25-01 makes its listed policies binding, and neither the directive nor its required list mentions CIS Benchmarks.[^c04-bod2501][^c04-required]

| Question | SCuBA baselines for Microsoft 365 | CIS Microsoft 365 Foundations Benchmark |
|---|---|---|
| Who publishes it | CISA | CIS, a nonprofit, through a community consensus process[^c04-cis-m365] |
| Is it binding on a federal civilian agency? | Yes, for the 56 policies on the Required Configurations page[^c04-required] | Not by any federal requirement found for this chapter. An agency can choose it as a source of CM-6 settings |
| How strength is marked | SHALL or SHOULD, with a BOD 25-01 indicator on the required policies[^c04-baselines] | Level 1 for essential settings, Level 2 for stronger ones that may reduce functionality[^c04-cis-learn] |
| What it covers | Entra ID, Security Suite, Exchange Online, Power BI, Power Platform, SharePoint and OneDrive, and Teams, each in its own document[^c04-baselines] | One document for the Microsoft 365 admin center, Defender, Purview, Intune, Entra, Exchange, SharePoint, Teams and Fabric. It has no Power Platform section[^c04-cis-doc] |
| Mapping to NIST SP 800-53 | In each policy's entry[^c04-baselines] | None in version 7.0.0.[^c04-cis-doc] An agency that uses it for CM-6 writes its own mapping |
| Assessment tool | ScubaGear, free; BOD 25-01 requires the SCuBA tools[^c04-bod2501] | CIS-CAT Pro, for CIS SecureSuite members.[^c04-cis-m365] Microsoft Purview Compliance Manager has Level 1 and Level 2 templates, but for version 4.0.0[^c04-cis-purview] |
| Terms of use | Open: Creative Commons Zero, except as noted[^c04-scubagear] | Free PDF for noncommercial use; CIS's terms restrict reposting, derivative works and claims of a compliance level[^c04-cis-m365][^c04-cis-terms] |

The two overlap in subject, but no official CISA or CIS mapping between them was found on December 16, 2026. Don't assume that a passing CIS result covers a SCuBA policy, or the reverse. This chapter compares what the publishers say about the two documents; it doesn't compare them setting by setting.

The workbook's recommendation for a tenant in scope:

1. **Start with SCuBA.** Implement the 56 required policies, then decide on the remaining SHALL and SHOULD policies as the agency's CM-6 settings.
2. **Use CIS as an optional cross-check.** It can point to a setting SCuBA doesn't address. If the agency adopts one, record it as the agency's own CM-6 choice, with its source and version, not as a BOD 25-01 requirement.
3. **Where they differ on a required policy, follow SCuBA.** Choosing the CIS value instead is a deviation: explain it in the report and have the authorizing official accept the risk.
4. **Report only SCuBA results to CISA.** A CIS score isn't a substitute: the directive asks for the output of CISA's tools.[^c04-bod2501]

![How to use the SCuBA baselines and the CIS benchmark together.](../../images/diagrams/b11-zero-trust/art/ch04-scuba-and-cis.png){#fig-ch04-scuba-and-cis fig-alt="SCuBA first and CIS second: two lists for the same tenant, and only one is required. SCuBA, from CISA, has 56 required policies: report these results to CISA, and if the two differ, follow this one. The CIS Benchmark is your choice: it is good for a second look, and you write it down as your own setting. Passing one does not mean passing the other; no official CISA or CIS mapping between them was found as of December 16, 2026."}

Outside the tenant the roles change. SCuBA doesn't cover servers, network devices or cloud accounts, and there CIS Benchmarks are one of the usual sources ([Book 12, Chapter 07](../b12-security-operations/07-patch-configuration-and-baselines.md#the-baseline-lifecycle)).

## Google Workspace is in scope

BOD 25-01 is no longer a Microsoft 365 directive only. CISA's Required Configurations page now lists mandatory policies for Google Workspace: Common Controls, Gmail, Google Calendar, Chat, Drive and Docs, Groups for Business and Meet, all with a due date of December 1, 2026.[^c04-required] The implementation guidance sets the Workspace milestones as tenant inventory by November 2, 2026, deployment of the assessment tools by December 1, 2026, and implementation of the mandatory policies by December 31, 2026.[^c04-guidance] The two CISA pages disagree on the policy date, so plan to December 1.

The Workspace assessor is ScubaGoggles. Version 1.0.0 (July 24, 2026) added a BOD 25-01 requirement indicator to the applicable policies and removed the project's alpha-state warning; 1.0.1 followed on July 28, 2026 as a fix to the installation dependencies, and 1.1.0 on October 22, 2026 added checks without changing the BOD 25-01 required configurations.[^c04-goggles] An agency with a Workspace tenant, even a small one used by a single component, now carries the same six obligations for it.

## How agencies report

The directive allows continuous integration with CISA's monitoring or quarterly manual reporting.[^c04-bod2501] CISA's implementation guidance, updated July 27, 2026, lets agencies choose among three methods, the third with variants:[^c04-guidance]

| Option | How it works |
|---|---|
| CISA-hosted ScubaConnect (Microsoft 365) | CISA manages reporting after initial setup; results feed the CDM dashboard |
| Agency-hosted (semi-automated) | The agency runs the tool and can keep local copies of the results. Runs and reports at least once a quarter, as self-hosted ScubaConnect reporting through CLAW or TALON, self-hosted ScubaConnect with a manual CyberScope upload, or manual ScubaGear runs reported through CLAW or TALON; the automated variants require development work on the agency side |
| Manual (CyberScope) | Results uploaded to CyberScope quarterly, or more often, from the most recent version of the tool |

![The three reporting methods CISA accepts.](../../images/diagrams/b11-zero-trust/art/ch04-three-ways-to-report.png){#fig-ch04-three-ways-to-report fig-alt="Three ways to send your results to CISA; all three count, so pick the one you can keep up. CISA runs it: ScubaConnect hosted by CISA, which you set up once, for Microsoft 365. You run it and it sends: your own host, with some setup work, at least every quarter. You upload it by hand to CyberScope, at least every quarter. Do not rename the results file, because CISA expects the name the tool gave it."}

ScubaConnect is CISA's cloud-native infrastructure for running the assessors centrally across many tenants, with GearConnect for ScubaGear and GogglesConnect for ScubaGoggles.[^c04-connect] Whatever the route, the reported artifact is the tool's JSON output file, named `ScubaResults_` plus a UUID, which agencies are told not to rename. A deviation that is operationally required appears in the output as "Omitted," with its rationale, and the guidance says omissions must be approved through the organization's security risk management process. CISA also provides a CSV template for tracking non-compliant policies, planned fixes and target dates, in effect a plan of action and milestones.[^c04-guidance]

## What BOD 25-01 doesn't cover

The directive governs cloud tenant configuration for products with a finalized SCuBA baseline. It says nothing about on-premises Active Directory, NTLM, domain controllers, Group Policy, endpoints, networks, or Azure infrastructure and platform services.[^c04-bod2501][^c04-guidance] A tenant that passes every mandatory policy can sit on top of a forest full of NTLM dependencies and unmanaged devices.

![What BOD 25-01 covers, and what it leaves out.](../../images/diagrams/b11-zero-trust/art/ch04-pass-and-exposed.png){#fig-ch04-pass-and-exposed fig-alt="You can pass and still be exposed, because of what the directive does not look at. BOD 25-01 looks at cloud tenant settings, in Microsoft 365 and Google Workspace. It does not look at everything around them: Active Directory and NTLM, laptops and servers, the network, and Azure subscriptions. A clean report can sit on top of an old forest. Chapter 06 covers the rest."}

That limit is the reason this book doesn't stop here. BOD 25-01 sets a firm floor for the Microsoft 365 and Workspace tenants. It doesn't certify Zero Trust maturity, which [Chapter 01](01-a-whole-agency-property.md) argues is a property of the whole agency. The estates the directive leaves out are covered in [Chapter 06](06-beyond-microsoft-365.md); NTLM retirement is [Book 06, Chapter 15](../b06-data-platform/15-the-three-phases-of-ntlm-elimination.md); and the Conditional Access policies that answer the mandatory Entra ID items are in [Book 04, Chapter 07](../b04-access/07-the-conditional-access-policy-library.md).

## Administrative obligations and substantive work

Agencies met the early dates: tenants inventoried, ScubaGear deployed, reports flowing. Many now treat "ScubaGear is running and reporting" as the compliance answer. That reading counts the wrong things.

Look at what each obligation takes. Reporting a tenant name is administrative. Installing an assessor and wiring its output to CISA is mechanical. Explaining a deviation is paperwork. Each of them can be done in days, and each is satisfied by a report that faithfully lists forty open deviations every week. Implementing the mandatory policies, keeping up with their revisions and bringing every new tenant to baseline before its ATO is different work. Some of it is a setting change. Much of it depends on things outside the tenant: legacy authentication can't be blocked until the applications and devices that use it have moved, and phishing-resistant MFA for every user can't be enforced until every user has a credential that qualifies. That is architecture, and it is the part of BOD 25-01 the directive exists for.

The workbook's recommended position follows. Count the administrative obligations as done when they're done, and measure compliance by the substantive work: how many mandatory policies hold, how many deviations are open, and whether every open deviation is either being remediated on a date or carried as a documented risk acceptance by the authorizing official. [Chapter 08](08-close-before-you-assess.md) turns that position into a sequence. [Chapter 05](05-two-assessment-tools.md) first looks at the two tools agencies use to measure it.

## Key takeaways

1. BOD 25-01 is a short list of obligations. The one that matters most is fixing what the scan finds.
2. The mandatory policies are a subset of the SCuBA baselines, so don't treat the two as the same.
3. Google Workspace is now in scope, not only Microsoft 365.
4. The directive says nothing about on-premises Active Directory or NTLM.
5. Running and reporting ScubaGear isn't the same as complying.

::: {.callout-tip}
## Continue the book
[← Previous: Chapter 03 — What CISA's Maturity Model and M-22-09 Actually Require](03-what-the-mandates-require.md) · [Book index](index.md) · [Next: Chapter 05 — ScubaGear and Microsoft's Zero Trust Assessment →](05-two-assessment-tools.md)
:::

[^c04-scuba]: Cybersecurity and Infrastructure Security Agency, "Secure Cloud Business Applications (SCuBA) Project," <https://www.cisa.gov/resources-tools/services/secure-cloud-business-applications-scuba-project> (accessed Oct 21, 2026).
[^c04-hisg]: Cybersecurity and Infrastructure Security Agency, *Hybrid Identity Solutions Guidance*, §1.4 (primary recommendation), §3.1 (authentication options), <https://www.cisa.gov/resources-tools/services/hybrid-identity-solutions-guidance-hisg> (accessed Oct 31, 2026).
[^c04-aad]: Cybersecurity and Infrastructure Security Agency, ScubaGear, *Microsoft Entra ID secure configuration baseline* (`aad.md`), release v2.0.0 (34 policies, 22 marked with a BOD 25-01 requirement indicator, including MS.AAD.3.2v2, MS.AAD.3.5v2 and MS.AAD.9.1v1, last modified March 2026; MS.AAD.5.5v1–5.7v1 are SHOULD policies without the indicator), <https://github.com/cisagov/ScubaGear/blob/v2.0.0/PowerShell/ScubaGear/baselines/aad.md>; release v1.8.0 (30 policies, including MS.AAD.3.5v1; no BOD 25-01 indicators), <https://github.com/cisagov/ScubaGear/blob/v1.8.0/PowerShell/ScubaGear/baselines/aad.md> (both accessed Oct 26, 2026).
[^c04-scubagear]: Cybersecurity and Infrastructure Security Agency, ScubaGear README, release v2.0.0 (Security Suite baseline in place of Defender), <https://github.com/cisagov/ScubaGear/blob/v2.0.0/README.md>; release v1.8.0, <https://github.com/cisagov/ScubaGear/blob/v1.8.0/README.md>; and ScubaGear releases, <https://github.com/cisagov/ScubaGear/releases> (v2.0.0 published October 22, 2026, with release notes on the Defender-to-Security Suite change and other baseline changes; v1.8.0 published May 7, 2026) (all accessed Oct 26, 2026).
[^c04-psgallery]: PowerShell Gallery, "ScubaGear," version history (1.8.0, May 7, 2026; 2.0.0, October 22, 2026, the latest stable version), <https://www.powershellgallery.com/packages/ScubaGear> (accessed Oct 26, 2026).
[^c04-bod2501]: Cybersecurity and Infrastructure Security Agency, Binding Operational Directive 25-01, *Implementing Secure Practices for Cloud Services*, December 17, 2024, <https://www.cisa.gov/news-events/directives/bod-25-01-implementing-secure-practices-cloud-services> (accessed Oct 21, 2026).
[^c04-guidance]: Cybersecurity and Infrastructure Security Agency, "BOD 25-01 Implementation Guidance: Implementing Secure Practices for Cloud Services," updated July 27, 2026, <https://www.cisa.gov/news-events/directives/bod-25-01-implementation-guidance-implementing-secure-practices-cloud-services> (accessed Oct 21, 2026).
[^c04-required]: Cybersecurity and Infrastructure Security Agency, "BOD 25-01: Implementing Secure Practices for Cloud Services Required Configurations," <https://www.cisa.gov/resources-tools/services/bod-25-01-implementing-secure-practices-cloud-services-required-configurations>, updated December 11, 2026 (accessed Dec 16, 2026; 56 Microsoft 365 policy IDs). Earlier version accessed Oct 21 and Oct 26, 2026; on Oct 26 it listed 50 Microsoft 365 policy IDs, including MS.DEFENDER.1.1v1–1.5v1, 4.1v2, 5.1v1 and 6.1v1, MS.AAD.3.2v1 and MS.EXO.2.2v2.
[^c04-baselines]: Cybersecurity and Infrastructure Security Agency, ScubaGear baseline documents, release v2.0.0 (`aad.md`, `securitysuite.md`, `exo.md`, `powerbi.md`, `powerplatform.md`, `sharepoint.md` and `teams.md`, plus `removedpolicies.md`), <https://github.com/cisagov/ScubaGear/tree/v2.0.0/PowerShell/ScubaGear/baselines>, compared with release v1.8.0 (`defender.md` in place of `securitysuite.md`; 134 policies in all), <https://github.com/cisagov/ScubaGear/tree/v1.8.0/PowerShell/ScubaGear/baselines> (both accessed Oct 26, 2026). Counts are of distinct numbered policy headings in each document, and of policies whose entry carries the "BOD 25-01 Requirement" badge.
[^c04-release]: Cybersecurity and Infrastructure Security Agency, ScubaGear release v2.0.0, October 22, 2026, release notes, section "Baselines," subsection "BOD 25-01 required configuration policy changes" (Additions, Removals and Updates), <https://github.com/cisagov/ScubaGear/releases/tag/v2.0.0> (accessed Oct 26, 2026).
[^c04-transition]: Cybersecurity and Infrastructure Security Agency, ScubaGear v2.0.0 documentation, "Transitioning from Defender to the Security Suite Baseline," <https://github.com/cisagov/ScubaGear/blob/v2.0.0/docs/configuration/defender-to-securitysuite-transition.md>, and the policy migration mapping `scuba-baseline-policy-migrations.csv`, <https://github.com/cisagov/ScubaGear/blob/v2.0.0/PowerShell/ScubaGear/mappings/scuba-baseline-policy-migrations.csv> (both accessed Oct 26, 2026).
[^c04-goggles]: Cybersecurity and Infrastructure Security Agency, ScubaGoggles releases (v1.0.0, July 24, 2026; v1.0.1, July 28, 2026; v1.1.0, October 22, 2026, whose notes state that no new required configuration policies were added), <https://github.com/cisagov/ScubaGoggles/releases> (accessed Oct 26, 2026).
[^c04-cis-m365]: Center for Internet Security, "CIS Microsoft 365 Benchmarks" (Microsoft 365 Foundations 7.0.0; community consensus process; free PDF for noncommercial use; CIS-CAT Pro for SecureSuite members), <https://www.cisecurity.org/benchmark/microsoft_365> (accessed Dec 16, 2026).
[^c04-cis-doc]: Center for Internet Security, *CIS Microsoft 365 Foundations Benchmark*, version 7.0.0, May 20, 2026 (table of contents, and a text search for SP 800-53 references), available from <https://www.cisecurity.org/benchmark/microsoft_365> (read Dec 16, 2026).
[^c04-cis-terms]: Center for Internet Security, "Terms of Use for Non-Member CIS Products," <https://www.cisecurity.org/terms-of-use-for-non-member-cis-products> (accessed Dec 16, 2026).
[^c04-cis-learn]: Microsoft Learn, "Center for Internet Security (CIS) Benchmarks," <https://learn.microsoft.com/en-us/compliance/regulatory/offering-cis-benchmark> (accessed Dec 16, 2026).
[^c04-cis-purview]: Microsoft Learn, Microsoft Purview Compliance Manager regulations list ("CIS Microsoft 365 Foundations Benchmark Level 1 V4.0.0" and "Level 2 V4.0.0"), <https://learn.microsoft.com/en-us/purview/compliance-manager-regulations-list> (accessed Dec 16, 2026).
[^c04-connect]: Cybersecurity and Infrastructure Security Agency, ScubaConnect README, <https://github.com/cisagov/ScubaConnect> (accessed Oct 21, 2026).
