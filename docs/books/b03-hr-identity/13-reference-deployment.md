---
title: "Chapter 13 — Reference Deployment (Illustrative)"
description: "An illustrative walk-through of the book for a mid-size federal civilian agency in Wave 2: the starting estate, what each phase does and finds, the evidence package an assessor receives, and what the agency keeps afterward. A pattern, not an attested engagement."
doc-type: workbook-chapter
audience: [Executive, Technical, Customer]
family: b03-hr-identity
book: B03
part: How
series-order: 13
status: baseline
lifecycle: active
tiers_adopted: []
lifecycle_review: 2027-04-01
---

# Chapter 13 — Reference Deployment (Illustrative)

*What the book looks like when one agency runs it end to end.*

::: {.callout-note}
## In this chapter
The agency archetype and its starting estate. What each phase of Chapter 12 does and typically finds. The evidence package. What survives the engagement.
:::

![The chapter on one page.](../../images/diagrams/b03-hr-identity/art/ch13-opening.png){#fig-ch13-opening fig-alt="Chapter overview. Reference Deployment: A made-up agency does it from start to end. Part 1, Where they start: Like many agencies. 50,000 employees (Made up); Tickets make accounts; Contractors in spreadsheets. Part 2, What they do: Phase by phase. Agree on the facts; Watch for 30 days; Leavers first; Then each group. Part 3, What they find: Old mistakes. Accounts of people who left; Bosses who left; Wrong departments. Part 4, What they keep: It is theirs. The list of facts; The rules; The proof. What changed: They can say how fast they block; The proof is made every day (Not before the audit). This is a pattern. It is not a real agency. All the numbers are examples."}

::: {.callout-important}
## Illustrative, not an engagement record
This chapter is a pattern. The agency, the numbers and the findings are representative, not drawn from a specific engagement, and there are no agency identifiers, contractor names or dates in it. Replace the prose with measured values when real, releasable engagement material exists.
:::

## The agency

A federal civilian agency of about fifty thousand employees and several thousand active contractors, in Federal HR 2.0 Wave 2 — the agencies that transition to the Core HCM platform in FY 2027[^c13-hr20memo] — with a Microsoft 365 GCC tenant, which Microsoft documents as meeting FedRAMP Moderate and pairs with Entra ID in Azure's commercial cloud.[^c13-gcc-plan][^c13-gcc-pairing] <!-- claims-ok: the vendor's statement, attributed -->

Its HR data exchange today is typical:

- The HR system of record is run by a legacy HR shared service provider, under that provider's interconnection agreements. The agency is the data steward but doesn't own the exchange contract. That system is scheduled to be replaced by the Core HCM platform during the agency's wave (Chapter 03).
- USA Staffing, OPM's talent acquisition and onboarding system, is the upstream hire trigger; new-hire data flows from USA Staffing to the HR system of record.[^c13-usas-pia]
- PIV cards are issued through a shared-service PIV issuer and its card management system.
- Several thousand contractors are tracked in COR spreadsheets: a sponsor, a contract number and an end date per person, kept current by hand.
- There is no HR-driven provisioning. Accounts are created, changed and disabled from tickets and email; organizational assignments are handled by hand; there's no drift detection between HR and the directories and no provisioning evidence.
- The agency is planning its move from Active Directory to Entra ID at the same time as its Core HCM onboarding.
- About two-thirds of users are still mastered in on-premises AD.

![The illustrative agency before and after: tickets as the only channel from HR to IT become one governed path from Core HCM standard attributes to Entra ID, with Active Directory only where still needed.](../../images/diagrams/b03-hr-identity/art/ch13-reference-estate.png){fig-alt="Two rows. Before, with no HR-driven identity: an HR system that knows every hire, move and separation reaches IT only through tickets and email, which feed Active Directory, where accounts are created by hand, which syncs to Entra ID. After, with HR-driven identity: Core HCM, with OPM standard attributes, feeds a governed identity model with a record of every event, which feeds Entra ID for cloud-managed populations, and Active Directory only where it is still needed."}

## Phase by phase

**Phase 0 — Program alignment.** The integrated project team inventories integration points. The identity provisioning feed is listed alongside payroll and benefits, with the Core HCM interconnection go-live as its deadline.

**Phase 1 — Attribute authority and schema.** The authority map and the canonical schema (Chapter 06) are signed. Code lists for organization, worker type and position category are agreed with HR. The correlation baseline finds the usual problems: a few percent of enabled accounts with no `employeeId`, duplicate identities from contractor-to-employee conversions, and service accounts sitting in user OUs. Each gets an owner and a date.

**Phase 2 — Pipeline build and test.** The middleware is built against extracts from the current HR system *and* sandbox extracts from Core HCM, because the source will change mid-program. Only the source contract and boundary transformation differ; the governed identity model and downstream lifecycle policy remain stable. The leaver workflow's custom task extensions retire a test device and revoke a test certificate in the test tenant.

**Phase 3 — Hybrid go-live (pilot).** Two provisioning agents go in. Thirty days of shadow mode surface the differences between what HR says and what AD holds: stale departments, managers who left years ago, and accounts created by ticket for hires HR had already cancelled. Once every difference is explained, the pilot population is ready for cutover; the ticket path for account creation closes for it in Phase 5, after cutover and seven days of sole-source proof (Appendix C).

**Phase 4 — Lifecycle automation and derived access.** Leaver automation goes first. In the first month the drift report shows a burst of high-severity findings: separated workers whose accounts the manual process hadn't reached, and orphan accounts left by years of ticket-driven account creation that the HR-driven pipeline can now see (Chapter 11). Each high-severity finding blocks the dependent provisioning action until it's resolved. Dynamic groups replace hand-maintained ones application by application; a test reorganization in HR moves a division's access with no directory edits.

![The first month's burst of findings is the measurement working.](../../images/diagrams/b03-hr-identity/art/ch13-first-month-burst.png){#fig-ch13-first-month-burst fig-alt="An illustration without real numbers. Before, years of missed leavers and orphan accounts exist but nobody sees them. In month one, the drift report shows a burst of high-severity findings, because the pipeline can now see them. After that the count falls as each is resolved. The problem did not grow; it became visible."}

**Phase 5 — Cutover to cloud-mastered.** At the agency's Core HCM cutover, the source contract and boundary transformation switch source. New hires land cloud-mastered in Entra ID directly; existing AD-mastered populations follow per population as their dependencies on AD retire.

![When the HR system changes, only the first link of the chain changes.](../../images/diagrams/b03-hr-identity/art/ch13-swap-the-source.png){#fig-ch13-swap-the-source fig-alt="At the Core HCM cutover, two things change: the HR system, from the legacy system to Core HCM, and the connection that translates its data. Everything after that stays as it is: the governed identity model, the lifecycle rules, the directories, the access rules and the evidence."}

**Phase 6 — Sustained posture.** The six lifecycle metrics go into the monthly ConMon report. The separation-to-revocation interval, measured for the first time, becomes a number the agency can defend.

## The evidence package

At any point after Phase 4, the agency can hand an assessor:

- the signed attribute authority map, canonical schema and code lists;
- the source-contract, transformation, and workforce identity service configuration, under change control;
- the provenance records and provisioning logs for every HR event in the period;
- Lifecycle Workflows run history, including the device and CMS steps for every leaver;[^c13-lcw-overview]
- drift findings with severity, class and remediation;
- the six lifecycle metrics for the period.

It's produced by operating the pipeline, not assembled before the assessment.

## What survives the engagement

The schema, the code lists, the workflows, the rules and the evidence belong to the agency, not to whichever integrator delivered the work. The next assessment reads the same records; the Core HCM cutover connects a new source contract to the same governed identity model; the next reorganization is a set of mover events against the same pipeline.

## Companion

[Book 02 — Identity & Directory](../b02-identity/index.md), and in particular [Chapter 09 — Building the Entra ID Target](../b02-identity/09-building-the-entra-target.md), covers directory migration, the companion dimension to inbound provisioning. An agency usually runs both programs at once.

## Key takeaways

1. This is an illustration of the book run end to end, not a report on a real agency.
2. The Core HCM interconnection's go-live is the deadline for the identity feed.
3. After Phase 4, the agency can hand an assessor its evidence package at any time.
4. The schema, code lists, workflows, rules and evidence belong to the agency, not to the integrator.

::: {.callout-tip}
## Continue the book
[← Previous: Chapter 12 — Execution Plan](12-execution-plan.md) · [Book index](index.md) · [Next: Chapter 14 — Privacy for Workforce Identity →](14-privacy-for-workforce-identity.md)
:::

[^c13-hr20memo]: Office of Management and Budget and Office of Personnel Management, *Creating "Federal HR 2.0" by Consolidating Core Human Capital Management Across the Federal Government*, December 10, 2025 (§I and Appendix A, Agency Transitions: Wave 2 is all remaining agencies, transitioning fully in FY 2027; wave membership is listed in the memo's Appendix A), <https://www.opm.gov/chcoc/latest-memos/creating-federal-hr-20-by-consolidating-core-human-capital-management-across-the-federal-government.pdf> (accessed Oct 20, 2026).
[^c13-gcc-plan]: Microsoft Learn, "Plan for Microsoft 365 Government - GCC deployments" ("provides compliance with US government requirements for cloud services, including FedRAMP Moderate"), <https://learn.microsoft.com/en-us/microsoftteams/plan-for-government-gcc> (accessed Oct 20, 2026).
[^c13-gcc-pairing]: Microsoft Learn, "Cloud feature availability for US Government customers" (Microsoft 365 integration: "Office 365 and Office 365 GCC are paired with Microsoft Entra ID in Azure"), <https://learn.microsoft.com/en-us/azure/security/fundamentals/feature-availability> (accessed Oct 20, 2026).
[^c13-usas-pia]: U.S. Office of Personnel Management, *Privacy Impact Assessment for USA Staffing* (OPM Form 5003), August 12, 2026 (Abstract; §6.1, sharing with subscribing agencies during hiring and onboarding), <https://www.opm.gov/information-management/privacy-policy/privacy-policy/usas-pia/> (accessed Oct 20, 2026).
[^c13-lcw-overview]: Microsoft Learn, "What are lifecycle workflows?" (workflow history and auditing), <https://learn.microsoft.com/en-us/entra/id-governance/what-are-lifecycle-workflows> (accessed Oct 20, 2026).
