---
title: "Chapter 05 — ScubaGear and Microsoft's Zero Trust Assessment"
description: "The two free, read-only assessments agencies run against their Microsoft cloud, what each one checks, where they overlap and where they don't, and why both are evidence inputs rather than verdicts."
doc-type: workbook-chapter
audience: [Executive, Technical, Customer]
family: b11-zero-trust
book: B11
part: What
series-order: 5
status: baseline
lifecycle: active
tiers_adopted: []
lifecycle_review: 2027-04-01
---

# Chapter 05 — ScubaGear and Microsoft's Zero Trust Assessment

*One tool asks whether a tenant meets the federal baseline, the other asks how far the environment is from Zero Trust; an agency needs both answers, and neither tool closes a finding.*

::: {.callout-note}
## In this chapter
What CISA's ScubaGear and Microsoft's Zero Trust Assessment each check, how they run and what they need to run. Where they overlap (mostly Entra ID identity, and now part of email and collaboration threat protection) and where each covers ground the other doesn't. Why their findings should be reconciled at the control level, and why the output of both is sensitive.
:::

![The chapter on one page.](../../images/diagrams/b11-zero-trust/art/ch05-opening.png){#fig-ch05-opening fig-alt="Chapter overview. ScubaGear and the Zero Trust Assessment: They ask different questions. Use both. Part 1, Only ScubaGear: CISA's baseline. Mail flow; Teams; SharePoint and OneDrive; Power Platform. Part 2, Both: They meet here. Sign-in; Conditional Access; Admin roles; Mail protection. Part 3, Only Microsoft's: How mature are you?. Devices; Network; Data. How to use them: Same problem twice? Count it once; The report shows every weak spot (Guard it like a password); Neither one fixes it (A person does). Drop one, and you cannot see part of your agency."}

Agencies routinely run two free assessments of their Microsoft cloud and then ask whether they need both, or drop one because "it covers identity." They answer different questions. ScubaGear answers a compliance question: does this Microsoft 365 tenant meet CISA's secure configuration baselines, and the BOD 25-01 mandatory policies among them ([Chapter 04](04-scuba-and-bod-25-01.md))? The Zero Trust Assessment answers a maturity question: how close is this Microsoft cloud environment, across identity, devices, network and data, to Microsoft's Zero Trust guidance? The two tools intersect heavily on one surface, Entra ID identity, and each covers a large area the other doesn't.

The program's recommendation is to run both: ScubaGear to demonstrate and keep the federal baseline for Microsoft 365, the Zero Trust Assessment to drive maturity across the wider Microsoft estate. Reconcile them at the control level, never tool to tool. And treat both as what this book calls them throughout: evidence inputs to a whole-agency picture, not verdicts on it.

![ScubaGear and the Zero Trust Assessment overlap on Entra ID identity and part of threat protection; each covers ground the other doesn't.](../../images/diagrams/b11-zero-trust/art/ch05-two-tools-overlap.png){#fig-ch05-two-tools-overlap fig-alt="Two tools and where they meet: they share identity and mail protection, and the rest is not shared. Only ScubaGear, with CISA's baseline, covers mail flow with SPF, DKIM and DMARC, Teams meetings and guests, SharePoint and OneDrive sharing, and Power Platform. Both look at sign-in and MFA, Conditional Access, administrator roles, and Safe Links and Safe Attachments, with different checks in the same area. Only the Zero Trust Assessment, with Microsoft's guidance, covers devices in Intune, Azure networks, Purview data labels, and security operations and AI agents. Match them on the tenant setting and the NIST SP 800-53 control, never by comparing one report with the other."}

## The two tools at a glance

| | ScubaGear (CISA) | Zero Trust Assessment (Microsoft) |
|---|---|---|
| Question it answers | Does the tenant meet the federal baseline? | How mature is the environment against Zero Trust guidance? |
| Authority behind it | CISA's SCuBA secure configuration baselines; BOD 25-01 requires agencies to deploy it[^c05-bod2501] | Microsoft's Zero Trust and Secure Future Initiative guidance, drawing on NIST, CISA and CIS standards and Microsoft's internal baselines[^c05-zta-overview] |
| Current version | 2.0.0, October 22, 2026 (previously 1.8.0, May 7, 2026)[^c05-scubagear-gallery] | 3.1.0, October 20, 2026[^c05-zta-release] |
| Scope | Microsoft 365: Entra ID, Security Suite (which replaced Defender in 2.0.0), Exchange Online, Power BI, Power Platform, SharePoint and OneDrive, Teams[^c05-scubagear] | Entra ID, Intune, Azure, Exchange Online, SharePoint and Microsoft Purview, organized by Zero Trust pillar[^c05-zta-start][^c05-zta-code] |
| How it runs | PowerShell queries the Microsoft 365 APIs; Open Policy Agent evaluates the settings against Rego policies[^c05-scubagear] | PowerShell 7 module (`ZeroTrustAssessment`) connecting to Microsoft Graph, Azure, Exchange, SharePoint and Azure Information Protection[^c05-zta-start] |
| Output | HTML, JSON and CSV[^c05-scubagear] | HTML report, with the collected data in a local export folder[^c05-zta-start] |
| Finding identifier | Policy ID, for example `MS.AAD.1.1v1`[^c05-aad] | Numeric test ID, for example `41039`[^c05-zta-code] |
| Severity model | SHALL or SHOULD in the baseline; BOD 25-01 mandatory or not[^c05-required] | Risk level High, Medium or Low[^c05-zta-code] |
| Changes the tenant? | No; it reads configuration[^c05-scubagear] | No; Microsoft describes it as read-only and keeping all data on the local machine[^c05-zta-start] |

## ScubaGear

ScubaGear is CISA's assessment tool for Microsoft 365. It runs in Windows PowerShell 5, installs from the PowerShell Gallery, and is invoked with `Invoke-SCuBA`.[^c05-scubagear] By default it assesses Entra ID, Security Suite, Exchange Online, SharePoint and OneDrive, and Teams; Power Platform and Power BI are added with `-ProductNames`. The `-M365Environment` parameter selects the cloud (`commercial` or `gcc`) and is required when signing in interactively to a GCC tenant; with service principal authentication, 2.0.0 works the environment out itself.[^c05-params][^c05-scuba-release]

"Read-only" describes what ScubaGear does, not the roles it needs. Global Reader is enough for Entra ID, the security suite, Exchange Online, SharePoint and Teams, but Power Platform needs the Power Platform Administrator role with a Power Apps for Office 365 license, and Power BI needs a Fabric Administrator (or Global Administrator) with a Power BI or Fabric license. The first run also asks an administrator to consent to a set of Microsoft Graph read permissions.[^c05-perms] Plan the run account accordingly, and keep it under the same privileged-access controls as any administrator ([Book 04](../b04-access/index.md)).

For BOD 25-01 reporting, CISA wants results from the most recent version of the tool.[^c05-guidance] That matters now: ScubaGear 2.0.0, released October 22, 2026, replaces the Defender baseline with a Security Suite baseline and adds and renumbers policies, and its release notes list changes to the BOD 25-01 required configurations. CISA's Required Configurations page still listed the 1.8.0-era policy IDs on October 26, 2026, and adopted the 2.0.0 changes on December 11, 2026, so a 1.8.0 report no longer matches the list.[^c05-aad][^c05-required][^c05-scubagear-gallery] [Chapter 04](04-scuba-and-bod-25-01.md) sets out what changed. Pin the version and the baseline you assess against, record both with every result, and expect the score to move when the version changes even though the tenant didn't.

## The Zero Trust Assessment

Microsoft's Zero Trust Assessment is a PowerShell module, `ZeroTrustAssessment`, that tests a tenant against hundreds of configuration items aligned with Microsoft's Secure Future Initiative and the Zero Trust pillars, and then guides remediation.[^c05-zta-overview] It is open source, maintained on GitHub, and it is also the assessment component of Microsoft's Zero Trust Workshop.[^c05-zta-workshop] ("ZTTT" in some program documents is internal shorthand, not a Microsoft name.)

Running it takes more privilege than its read-only behavior suggests. Microsoft's instructions require PowerShell 7.6 or later, an administrator in a consent role (Cloud Application Administrator, Application Administrator, Privileged Role Administrator or Global Administrator) for the first connection, and for later runs Global Reader, with Security Reader for protection policies and SharePoint Administrator for the SharePoint tenant commands.[^c05-zta-start][^c05-zta-perms][^c05-zta-release] Before Microsoft Learn revised its pages on November 15, 2026, the get-started page named a Global Administrator for the first connection and Exchange Administrator among four roles for later runs, while also saying a Global Reader was enough; Learn and the tool's own guide now agree. The program's role set is stated once, in [Chapter 07](07-who-owns-zero-trust.md); test it in your tenant before you write the run book. `Connect-ZtAssessment` requests 34 Microsoft Graph read permissions (Learn's list before the revision had 21), then signs in separately to Azure, Exchange and SharePoint; `Invoke-ZtAssessment` writes `ZeroTrustAssessmentReport.html` to a local folder. Runtime varies with tenant size, throttling and the tests selected; the run's default timeout is 24 hours.[^c05-zta-start][^c05-zta-perms]

Microsoft's documentation doesn't discuss government clouds. The 3.1.0 source code does: `Connect-ZtAssessment` takes an `-Environment` parameter, and a GCC tenant uses the default `Global` value with the commercial endpoints.[^c05-zta-code] Confirm the run in your own cloud before relying on it.

The [Zero Trust Assessment implementation guide](../guides/zero-trust-assessment-implementation.md) turns this into a procedure, from consent and the per-cloud connection to a normalized, re-run and hashed result.

The tool grows quickly. Release 3.1.0 holds 364 tests. By the pillar each test declares, Identity is the largest group at 135, followed by Network (70), Security Operations (57) and Devices (43), with smaller groups for Data, AI and Infrastructure.[^c05-zta-code] Microsoft's get-started page still describes the report's tabs as Identity, Devices, Network and Data.[^c05-zta-start]

## Where they overlap, and where they don't

| ScubaGear only | Both | Zero Trust Assessment only |
|---|---|---|
| Exchange Online mail flow: external forwarding, SPF, DKIM, DMARC, SMTP AUTH | Entra ID identity: legacy authentication, MFA, Conditional Access, privileged roles, risky users, application consent | Intune device compliance and configuration |
| Teams meeting and external-access policies | Defender for Office 365 threat policies: Safe Links, Safe Attachments, anti-phishing, anti-spam (SCuBA's Security Suite baseline from 2.0.0; the Zero Trust Assessment's Security Operations tests in 3.1.0) | Azure networking and infrastructure; Global Secure Access |
| SharePoint and OneDrive sharing | | Microsoft Purview labels, data loss prevention, rights management |
| Power Platform and Power BI governance | | Security operations (Sentinel, Defender for Endpoint) and AI agents |

The left column is the content of the SCuBA baselines that has no Zero Trust Assessment test in 3.1.0: none of its tests checks SPF, DKIM, external forwarding, SharePoint sharing settings or Power Platform governance.[^c05-baselines][^c05-zta-code] The middle row on threat policies is new. The source paper for this chapter said SCuBA's Defender baseline, now its Security Suite baseline, had essentially no Zero Trust Assessment counterpart; release 3.1.0 tests Safe Links, Safe Attachments, anti-phishing and anti-spam policies and Teams protection policies.[^c05-zta-release][^c05-zta-code] The overlap will keep moving as both tools release.

::: {.callout-warning}
## An older snapshot, for scale only
An earlier analysis of Microsoft's public demo report, with 295 checks, put about 47% of the Zero Trust Assessment's checks (140) in an area a SCuBA baseline also covers, almost all of it Identity, and about 53% (155) in areas with no SCuBA baseline. Those figures predate release 3.1.0, which has 364 tests and adds threat-protection checks that change the split. Your tenant's split comes from running both tools against it; [Chapter 09](09-running-the-assessment.md) shows how the program ingests both reports, and [Chapter 10](10-evidence-not-verdicts.md) shows how it reconciles them at the control level.
:::

Two caveats matter more than any percentage.

1. **Shared surface isn't duplicate checks.** SCuBA's Entra ID baseline has 34 policies in ScubaGear 2.0.0. Twenty-two of them are on CISA's BOD 25-01 list, the same 22 ScubaGear marks as required; the Zero Trust Assessment has 135 identity tests.[^c05-aad][^c05-required][^c05-zta-code] "Shared" means the same area, not the same check. Only a subset have a true one-to-one counterpart (legacy authentication, MFA, Conditional Access basics, privileged-role hygiene, risky users, application consent). The rest is the Zero Trust Assessment going deeper than the federal baseline.
2. **The inverse gap.** SCuBA's Exchange Online, Teams, SharePoint and Power Platform baselines still have no Zero Trust Assessment counterpart, and 26 of BOD 25-01's 56 mandatory Microsoft 365 policies sit in those four products.[^c05-required][^c05-baselines] Dropping ScubaGear because "the Zero Trust Assessment covers identity" would leave mandatory policies unassessed, and it would stop the reporting BOD 25-01 requires. The Zero Trust Assessment isn't a BOD 25-01 tool; the directive names CISA's SCuBA assessment tools.[^c05-bod2501]

![What an agency loses by dropping either tool.](../../images/diagrams/b11-zero-trust/art/ch05-drop-one.png){#fig-ch05-drop-one fig-alt="Drop one tool and you go blind somewhere; the other one covers it is not true. If you drop ScubaGear because the other tool checks identity, you lose at least 26 of the 56 required policies, because nobody checks mail flow, Teams, SharePoint or Power Platform. If you drop the Zero Trust Assessment because ScubaGear already runs, you lose devices, networks and data, which nobody checks against Microsoft's guidance. Run both: they are free and they only read, so neither one changes your tenant."}

## What this means for an agency

- **Keep ScubaGear for BOD 25-01.** It is the tool aligned to the federal Microsoft 365 baseline, including the workloads the Zero Trust Assessment doesn't touch, and its JSON output is what CISA receives.[^c05-guidance]
- **Add the Zero Trust Assessment for breadth.** It extends coverage to devices, Azure infrastructure, network, data and security operations, and its risk levels help put the findings in order.
- **Reconcile at the control level.** The two tools use different identifiers and different frameworks, so match their findings through a common spine: the tenant setting itself, and the NIST SP 800-53 control it supports. CISA maps each SCuBA policy to NIST SP 800-53 Rev. 5 controls, "limited to controls found within the FedRAMP High baseline."[^c05-scuba-mappings] The High baseline contains every Moderate control, so the mapping serves a Moderate system too *(inference)*. The program holds that mapping as data, SCuBA policy ID to control to typed remediation task; the operating model is in [Control Compliance Automation: Microsoft 365 and Azure](../b15-day2-operations/08-control-automation-m365-and-azure.md) (Vol VII Book 02 of the Federal Compliance series), and [Appendix A](appendix-a-requirements-mapping.md) maps pillars to controls.
- **Treat all output as sensitive.** Each report is a map of where the tenant is weak. Microsoft warns that the report and export folder contain information attackers could use and should be shared only with authorized staff, and advises deleting the local folder once the report is stored securely.[^c05-zta-start] Keep both tools' output inside the authorization boundary and remediate through normal change control.

![Findings from both tools reconciled at the setting and the control.](../../images/diagrams/b11-zero-trust/art/ch05-match-in-the-middle.png){#fig-ch05-match-in-the-middle fig-alt="Two names for the same problem; match them in the middle. ScubaGear calls it MS.AAD.1.1v1 and rates it SHALL. The Zero Trust Assessment uses a test number and rates it High, Medium or Low. They meet at the tenant setting, old sign-in is blocked, and at the control, CM-7. That makes one finding with one owner and one fix, counted once. CISA already maps its policies to NIST SP 800-53 controls; you map the other tool to the same list."}

## What neither tool does

Both tools read configuration and score it, against a prescriptive baseline in ScubaGear's case and against a maturity-oriented test set in the Zero Trust Assessment's. Neither writes to the tenant, and neither can design the Conditional Access set, the legacy-authentication retirement or the device-identity layer that a finding depends on. A score is a reading, not a treatment plan. [Chapter 08](08-close-before-you-assess.md) puts the two tools where they belong in the sequence, and [Chapter 10](10-evidence-not-verdicts.md) turns their findings into a program.

![Handling assessment output as sensitive data.](../../images/diagrams/b11-zero-trust/art/ch05-report-is-a-map.png){#fig-ch05-report-is-a-map fig-alt="The assessment report is a map for an attacker, because it lists every weak spot you have. Run it on your own clean host inside your boundary. Move the report, unchanged, to the safe evidence store. Delete the local copy and the export folder too. Share it with a few people who need it. Do not email it or post it; treat it like a password list."}

## Key takeaways

1. ScubaGear asks whether a tenant meets the federal baseline. The Zero Trust Assessment asks how far it is from Zero Trust.
2. An agency needs both answers. Neither tool covers everything the other does.
3. Keep ScubaGear for BOD 25-01.
4. Both tools read and score configuration. Neither one closes a finding.

::: {.callout-tip}
## Continue the book
[← Previous: Chapter 04 — SCuBA and BOD 25-01](04-scuba-and-bod-25-01.md) · [Book index](index.md) · [Next: Chapter 06 — Beyond Microsoft 365: Networks, Other Clouds and Virtualized Estates →](06-beyond-microsoft-365.md)
:::

[^c05-bod2501]: Cybersecurity and Infrastructure Security Agency, Binding Operational Directive 25-01, *Implementing Secure Practices for Cloud Services*, December 17, 2024, <https://www.cisa.gov/news-events/directives/bod-25-01-implementing-secure-practices-cloud-services> (accessed Oct 21, 2026).
[^c05-zta-overview]: Microsoft Learn, "What is the Zero Trust Assessment?," <https://learn.microsoft.com/security/zero-trust/assessment/overview> (accessed Oct 21, 2026).
[^c05-scubagear-gallery]: PowerShell Gallery, "ScubaGear," version history (2.0.0, October 22, 2026, latest stable), <https://www.powershellgallery.com/packages/ScubaGear>; Cybersecurity and Infrastructure Security Agency, ScubaGear release v2.0.0, release notes, "BOD 25-01 required configuration policy changes," <https://github.com/cisagov/ScubaGear/releases/tag/v2.0.0>; CISA, BOD 25-01 Required Configurations page, <https://www.cisa.gov/resources-tools/services/bod-25-01-implementing-secure-practices-cloud-services-required-configurations> (all accessed Oct 26, 2026).
[^c05-zta-release]: Microsoft, Zero Trust Assessment release 3.1.0, published October 20, 2026 (release notes: PowerShell 7.6 or later; new Security Operations tests for directory, email and collaboration, endpoint protection and Sentinel), <https://github.com/microsoft/zerotrustassessment/releases> (accessed Oct 21, 2026).
[^c05-scubagear]: Cybersecurity and Infrastructure Security Agency, ScubaGear README, release v2.0.0 (baselines, PowerShell 5 installation, `Invoke-SCuBA`), <https://github.com/cisagov/ScubaGear/blob/v2.0.0/README.md> (accessed Oct 26, 2026).
[^c05-scuba-release]: Cybersecurity and Infrastructure Security Agency, ScubaGear release v2.0.0, October 22, 2026, release notes ("Dynamically determine M365Environment during non-interactive authentication"), <https://github.com/cisagov/ScubaGear/releases/tag/v2.0.0> (accessed Oct 26, 2026).

[^c05-scuba-mappings]: Cybersecurity and Infrastructure Security Agency, ScubaGear v2.0.0 documentation, "Mappings," <https://github.com/cisagov/ScubaGear/blob/v2.0.0/docs/misc/mappings.md> (accessed Oct 26, 2026).
[^c05-zta-start]: Microsoft Learn, "Get started with the Zero Trust Assessment," <https://learn.microsoft.com/security/zero-trust/assessment/get-started> (accessed Oct 21, 2026; rechecked Dec 8, 2026 against the November 15, 2026 revision).
[^c05-zta-perms]: Microsoft Learn, "Zero Trust Assessment permissions" (consent roles; Global Reader for the Graph context; workload roles; 34 delegated Graph permissions), <https://learn.microsoft.com/security/zero-trust/assessment/permissions>, and "Run and resume assessments" (runtime varies; `-Timeout` defaults to 24 hours), <https://learn.microsoft.com/security/zero-trust/assessment/run-assessment> (both accessed Dec 8, 2026).
[^c05-zta-code]: Microsoft, Zero Trust Assessment source code, tag 3.1.0: test definitions in `src/powershell/tests/` (364 `Test-Assessment.*.ps1` files; `Pillar`, `RiskLevel`, `Service` and `TestId` attributes counted by the writer) and `src/powershell/public/Connect-ZtAssessment.ps1` (`-Environment`, `-ExchangeEnvironmentName`), <https://github.com/microsoft/zerotrustassessment/tree/3.1.0/src/powershell> (accessed Oct 21, 2026).
[^c05-aad]: Cybersecurity and Infrastructure Security Agency, ScubaGear, *Microsoft Entra ID secure configuration baseline* (`aad.md`), release v2.0.0 (34 policies, 22 with the BOD 25-01 requirement indicator), <https://github.com/cisagov/ScubaGear/blob/v2.0.0/PowerShell/ScubaGear/baselines/aad.md> (accessed Oct 26, 2026).
[^c05-required]: Cybersecurity and Infrastructure Security Agency, "BOD 25-01: Implementing Secure Practices for Cloud Services Required Configurations," <https://www.cisa.gov/resources-tools/services/bod-25-01-implementing-secure-practices-cloud-services-required-configurations>, updated December 11, 2026 (accessed Oct 21, Oct 26 and Dec 16, 2026).
[^c05-params]: Cybersecurity and Infrastructure Security Agency, ScubaGear, "Parameters" (`M365Environment`, `ProductNames`), release v2.0.0, <https://github.com/cisagov/ScubaGear/blob/v2.0.0/docs/configuration/parameters.md> (accessed Oct 26, 2026).
[^c05-perms]: Cybersecurity and Infrastructure Security Agency, ScubaGear, "Interactive Permissions," release v2.0.0, <https://github.com/cisagov/ScubaGear/blob/v2.0.0/docs/prerequisites/interactive.md> (accessed Oct 26, 2026).
[^c05-guidance]: Cybersecurity and Infrastructure Security Agency, "BOD 25-01 Implementation Guidance: Implementing Secure Practices for Cloud Services," updated July 27, 2026, <https://www.cisa.gov/news-events/directives/bod-25-01-implementation-guidance-implementing-secure-practices-cloud-services> (accessed Oct 21, 2026).
[^c05-zta-workshop]: Microsoft Learn, "The Microsoft Zero Trust Workshop," <https://learn.microsoft.com/security/zero-trust/workshop-zero-trust-overview> (accessed Oct 21, 2026).
[^c05-baselines]: Cybersecurity and Infrastructure Security Agency, ScubaGear baseline documents, release v2.0.0 (policies marked with the BOD 25-01 requirement indicator: Exchange Online 10, Teams 4, SharePoint 8, Power Platform 4), <https://github.com/cisagov/ScubaGear/tree/v2.0.0/PowerShell/ScubaGear/baselines> (accessed Oct 26, 2026).
