---
title: "HR-Driven Identity: An Implementation Guide"
description: "A gated guide for running the HR-driven identity lifecycle in Microsoft Entra ID once the HR pipeline exists: who writes each account state and attribute, employee and contractor sources, joiner workflows and day-one access, access packages assigned from HR attributes with reviews of what remains after a move, PIV certificate binding tied to HR events, separation timing and deprovisioning, and drift, reconciliation and evidence. Each gate states the federal requirement it supports, the evidence an ISSO keeps, each feature's availability in GCC, an interim path, and the validation kit check that proves it. It links Book 03 for the design and hands the pipeline build to the Oracle HCM guide."
doc-type: workbook-guide
audience: [Technical, Customer]
family: guides
status: draft
lifecycle: active
tiers_adopted: []
lifecycle_review: 2027-05-01
research-status: draft
research-type: implementation guide
research-book: "Book 03"
review-status: approved
reviewed-sha256: 58c887631d46ad21ca86d390f8a907aa3e99253ffc5daa7803a51c8c6b4d10f2
last-reviewed: 2027-01-01
---
# HR-Driven Identity: An Implementation Guide

*The pipeline makes the account exist; this guide makes the HR record decide everything that happens to it after that, and proves it did.*

::: {.callout-note}
## In this guide
How an agency makes its HR system of record decide who exists in Microsoft Entra ID and what they can reach, as gated steps an operator can run. First, how to read the guide and what it hands to other pages, where agencies start, the track at a glance, prerequisites and the path on one page. Then seven gates: fix who writes each account state and attribute; bring employees and contractors in from their sources; make joiners ready on day one; assign access from attributes and review what a move leaves behind; bind PIV credentials to HR events; time separations and deprovisioning; and keep the record true with drift checks and evidence. Each gate carries its federal requirements and the evidence an ISSO keeps, each feature's availability in GCC, an interim path, a **Validate** step and rollback. Then the dangers, the evidence, rollback, a checklist and what couldn't be verified.
:::

![The guide on one page.](../../images/diagrams/guides/art/hri-impl-opening.png){#fig-hri-impl-opening fig-alt="Chapter overview. Let HR Start It. Let Machines Finish It. A person joins, moves or leaves. Their accounts should follow. Part 1, Get it clean: Gates 1 and 2. One writer for each fact; A source for contractors, too. Part 2, Join: Gate 3. Ready on day one; No tickets. Part 3, Move: Gate 4. New job, new access; Old access goes. Part 4, Leave: Gates 5 and 6. Block first; Then the card and the PC. Part 5, Prove it: Gate 7. Look for strays; Count the days. Count these: Ready on day one?; How long to block a leaver?; Accounts with no person? HR has the facts first. Everything else should listen."}

## Watch or download

A two-part narrated deck series follows this guide at the level of its gates: for each gate, what done means, the steps, the commands from the developer workbook's first lab, the federal requirement and evidence, government-cloud availability and rollback. Each part has a deck for presenting live, a narrated self-running deck with captions, a video and its narration script.

| Part | Gates | Deck, narrated deck and video | Narration script |
|---|---|---|---|
| Part 1: writers, sources and joiners (about 16 minutes) | G1–G3 | [Deck](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/HR_Driven_Identity_Implementation_Part_1.pptx) · [Narrated](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/HR_Driven_Identity_Implementation_Part_1_Narrated.pptx) (about 16 min, captions) · [▶ Watch](../../presentations/watch.html?v=HR_Driven_Identity_Implementation_Part_1_Narrated) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/HR_Driven_Identity_Implementation_Part_1_Narrated.mp4) | [Script](https://github.com/WhalerMike/modernization-workbook/blob/main/presentations/hr-driven-identity-implementation-part-1/HR_Driven_Identity_Implementation_Part_1_Narration_Script.md) · [Captions](https://github.com/WhalerMike/modernization-workbook/blob/main/presentations/hr-driven-identity-implementation-part-1/HR_Driven_Identity_Implementation_Part_1_Narrated.vtt) |
| Part 2: access, credentials, separation and drift (about 16 minutes) | G4–G7 | [Deck](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/HR_Driven_Identity_Implementation_Part_2.pptx) · [Narrated](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/HR_Driven_Identity_Implementation_Part_2_Narrated.pptx) (about 16 min, captions) · [▶ Watch](../../presentations/watch.html?v=HR_Driven_Identity_Implementation_Part_2_Narrated) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/HR_Driven_Identity_Implementation_Part_2_Narrated.mp4) | [Script](https://github.com/WhalerMike/modernization-workbook/blob/main/presentations/hr-driven-identity-implementation-part-2/HR_Driven_Identity_Implementation_Part_2_Narration_Script.md) · [Captions](https://github.com/WhalerMike/modernization-workbook/blob/main/presentations/hr-driven-identity-implementation-part-2/HR_Driven_Identity_Implementation_Part_2_Narrated.vtt) |

: The implementation deck series {.striped .hover}

The [Presentations](../../presentations/index.md#implementation-hr-driven-identity-part-1) page lists them with the other decks. To learn the gates in order, with a fixture lab and a knowledge check for each, use the [learning path](../../training/hr-driven-identity/index.md).

## How to read this guide

[Book 03](../b03-hr-identity/index.md) holds the design: why HR is the source of authority, the attribute authority map, the canonical schema, joiner, mover and leaver, credentials, access, drift and the phase model. This guide doesn't restate it. Each step says what to do, links the chapter that explains why, and adds only what the chapters don't give: the order of work in the tenant, the federal requirement and the ISSO's evidence per gate, and what's available in a government cloud.

**What this guide adds.** Book 03 designs the lifecycle, and three pages build parts of it. [Building Book 03's HR Pipeline](hcm-entra-implementation.md) builds the feed from Oracle Fusion Cloud HCM into Entra ID: the middleware, the provisioning apps and shadow mode. [Attribute-Driven Migration: An Implementation Guide](attribute-driven-migration-implementation.md) builds the attribute foundation every track shares: the slot register, the proof that values are true, the group library, PIV binding coverage and attribute drift. Neither runs the lifecycle that happens to a person *after* the account exists. Nobody says, as gates, how to name one writer for each account state, how to run contractors from a source other than HR, how to assign access packages from HR attributes and review what a move leaves behind, how to tie a card's issuance and revocation to HR events, how to prove a separation blocked access in time, or what an ISSO files at each step. That's this guide.

| This guide owns | Handed to |
|---|---|
| One writer per account-state transition, and the lifecycle rows of the register | The slot register itself: [ADM implementation guide, Gate 1](attribute-driven-migration-implementation.md#gate-1-schema-and-slots) |
| Running the employee and contractor sources as lifecycle inputs | The feed, middleware and provisioning apps: [Building Book 03's HR Pipeline, Part 1](hcm-entra-implementation.md#part-1-the-entra-side); the contractor source decision: [the contractor evaluation](../../evaluations/oracle-contingent-worker-contractor-source.md#part-6-recommendation) |
| Joiner, mover and leaver workflows as tenant configuration, with their guardrails and evidence | The design: [Book 03, Chapter 08](../b03-hr-identity/08-joiner-mover-leaver.md); the workflow sequences on the Oracle feed: [the pipeline guide](hcm-entra-implementation.md#the-sequences) |
| Access packages assigned from attributes, and residual-access reviews | Dynamic group rules and units: [ADM implementation guide, Gate 4](attribute-driven-migration-implementation.md#gate-4-the-dynamic-group-library-and-administrative-units) |
| Credential events tied to HR events, CBA configuration | Binding coverage and affinity: [ADM implementation guide, Gate 6](attribute-driven-migration-implementation.md#gate-6-piv-binding) |
| Separation timing, lifecycle metrics, lifecycle drift classes | Attribute drift and the nightly comparison: [ADM implementation guide, Gate 9](attribute-driven-migration-implementation.md#gate-9-keep-the-attributes-true) |
| — | The schedule: the [Identity Lifecycle & Provisioning plan](../../project-plans/identity-lifecycle.md) |

: What this guide owns, and what it hands off {.striped .hover}

**Where the facts come from.** Facts carried from the books and guides rely on their own verification logs. Facts they don't carry were checked against Microsoft Learn and federal primary sources on November 1, 2026, and are footnoted; the [verification log](https://github.com/WhalerMike/modernization-workbook/blob/main/docs/books/guides/_verification/hr-driven-identity-implementation.md) lists them. *(Design guidance)* marks the program's recommendations; *(inference)* marks a conclusion the sources support but don't state. The audience is a civilian agency at FedRAMP Moderate. The federal configuration authorities are CISA (the SCuBA baselines under BOD 25-01), NIST SP 800-53 Rev. 5 at Moderate, NIST SP 800-63 and FIPS 201-3; the [federal framework crosswalk](../../reference/federal-framework-crosswalk.md) lists every federal source the books cite.

**The validation kit.** Each **Validate** step names the read-only [validation kit](https://github.com/WhalerMike/modernization-workbook/tree/main/examples/validation-kit) checks that prove part of the gate, and says "no kit check yet" where none exists. The checks read Microsoft Graph or an export and change nothing. They're fixture-tested, not proven against a live tenant. The code a gate needs beyond the kit, such as the writer scan, contractor end dates, workflows and policies as code, the CBA checks and separation timing, is in the developer workbook [*Building HR-Driven Identity*](../../project-plans/developer-workbooks/hr-driven-identity/index.md).

<!-- labs:begin labs (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-tip}
## Labs for this guide
Every gate's hands-on work is a lab in the developer workbook [*Building HR-Driven Identity*](../../project-plans/developer-workbooks/hr-driven-identity/index.md): Lab 1 on a laptop with the kit's fixtures, Lab 2 in a non-production environment. [The Labs page](../../training/labs.md#hr) lists them chapter by chapter, with what each needs and a direct link; each gate below links its own labs.
:::

<!-- labs:end -->

## Where agencies start {#where-agencies-start}

This guide assumes the starting state below *(design guidance: the common case, not a survey)*. Where yours differs, the gates still apply; the interim paths change.

| Area | Assumed starting state | What this guide does with it |
|---|---|---|
| Directory | On-premises Active Directory, synced to Entra ID; accounts created by help desk tickets or scripts from an HR extract; OU placement drives policy | Keeps AD as a landing zone until each population is cloud-mastered; closes the manual paths gate by gate |
| HR system | A legacy HR system now, moving to Federal HR 2.0's Oracle Fusion Cloud HCM in the agency's wave ([Book 03, Chapter 03](../b03-hr-identity/03-federal-hr-2-0.md)) | Runs the lifecycle against whichever source the pipeline reads; the source swap changes the feed, not these gates |
| Contractors | Outside HR, on COR spreadsheets, a suitability register or the PIV sponsorship records ([Book 03, Chapter 06](../b03-hr-identity/06-canonical-attribute-schema.md#contractors-and-vendors-the-population-hrit-doesnt-cover)) | Gives them a source and an enforced end date in Gate 2 |
| Credentials | PIV cards from the card management system, bound in AD through `altSecurityIdentities` and synced | Ties issuance and revocation to HR events in Gate 5 |
| Tenant | Microsoft 365 GCC, where Entra ID runs in Microsoft's commercial cloud[^hri-gov-identity] ([Book 14, Chapter 03](../b14-compliance/03-the-baseline-and-the-crosswalk.md#two-facts-not-one)) | Checks each feature in GCC, per gate |
| Licensing | Entra ID P1 everywhere; Entra ID Governance not yet bought, or bought for a pilot | Names the gates that need Governance; gives an interim path for each |

: The starting state this guide assumes {.striped .hover}

**How GCC availability is checked.** Learn publishes no separate Entra table for GCC, because GCC tenants use the commercial Entra service;[^hri-gov-identity] Learn's feature availability page names Entra ID Governance as available in GCC.[^hri-feat] So, in each gate, GCC availability reads "commercial service" unless Learn says otherwise *(inference)*. Each gate's paragraph lists only the features that gate uses. All were read on November 1, 2026.

**Where the parts run.** The HR platform is Oracle Fusion Cloud HCM, which OPM runs; the FedRAMP package and impact level that cover OPM's instance are still to confirm with OPM ([HR 2.0 governance explainer](../explainers/hr2-shared-governance-fedramp-boundary.md#oracles-hr-platform-today)). The lifecycle's own automation runs in Azure: a Lifecycle Workflows custom task extension calls an Azure Logic App on the consumption plan, and Learn names no other target.[^hri-lcw-ext] Applications an agency hosts on AWS or Oracle Cloud get lifecycle changes only through the access Entra ID grants them, by provisioning or federation, which this guide doesn't build; what the pipeline must resolve across Oracle, Azure, AWS and on-premises is in [DNS for HR-Driven Identity Across Clouds](../explainers/hr-identity-dns.md).

## The track at a glance

**Source of truth.** HR for employees; for contractors, one authority per fact, hung on a federal sponsor mastered in HR ([Book 03, Chapter 06](../b03-hr-identity/06-canonical-attribute-schema.md#one-fact-one-authority)). The identity platform stays authoritative for credentials, sessions and policy ([Book 03, Chapter 04](../b03-hr-identity/04-attribute-authority.md#system-of-record-versus-identity-provider)). OMB M-22-09 describes the same split: enterprise identity systems keep the metadata about a user current by drawing on systems such as human resources, contract management and personnel security.[^hri-m2209]

**Done when** *(design guidance, from Book 03's Phase 4 and 6 gates)*:

- every account traces to a worker record or a contractor record, through one key;
- every create, change, enable, disable and delete comes from an HR or contractor event, by a named writer;
- every entitlement resolves to a rule, an attribute and a record, and a move leaves nothing unreviewed;
- every separation blocks access within the approved interval, revokes the credential, and leaves evidence an assessor can read.

![What drives every step of this track, from Book 03, Chapter 08: the nature-of-action family on each SF-50 classifies the HR event into one identity event, and nonpay status is not a separation.](../../images/diagrams/b03-hr-identity/art/ch08-personnel-action-lifecycle.png){#fig-hri-personnel-action-lifecycle fig-alt="The first digit of the nature-of-action code on an SF-50 sets the identity event, and the effective date sets the time. 1xx, accessions: joiner; the account is ready before day one. 5xx, conversions: same person and key, with access worked out again. 7xx, position, duty station and name changes: mover; attributes are updated and remaining access reviewed. 4xx, nonpay or nonduty status: not a leaver; the person is kept and the account restricted by policy. 2xx, return to duty: reinstate and lift restrictions. 3xx, separations: leaver; block first, then revoke. 001 and 002, cancellations and corrections: reverse, or work it out again, with evidence. This is a proposed interpretation, not an OPM rule."}

## Prerequisites {#prerequisites}

- **The pipeline, live for the foundation scope.** The Identity Lifecycle plan's Gate 3: the HR feed live, shadow differences explained, zero unmatched creations ([pipeline guide, build phases](hcm-entra-implementation.md#build-phases-mapped-to-book-03)).
- **The attribute foundation.** The [ADM implementation guide's](attribute-driven-migration-implementation.md) Gates 1 and 2: the slot register signed and the attributes proven on the pilot. This guide doesn't re-decide them.
- **The decisions Book 03 puts in Phase 1.** The enterprise person key, the authority map, the worker-type taxonomy and code lists, the privacy basis ([Book 03, Chapter 12](../b03-hr-identity/12-execution-plan.md#phase-1-attribute-authority-and-schema); plan decisions D-I1 and D-I2, task I0.4).
- **Licenses.** API-driven inbound provisioning needs Entra ID P1. Lifecycle Workflows, entitlement management and access reviews need Entra ID Governance (or the Entra Suite) for the member users they govern, including reviewers, though some entitlement-management and review capabilities still run under P2.[^hri-lic] Automatic assignment policies need Governance or the Entra Suite.[^hri-auto]
- **Roles, through PIM.** Lifecycle Workflows Administrator for workflows and custom task extensions; Identity Governance Administrator for automatic assignment policies, which catalog owners and access package managers can't create;[^hri-auto] Privileged Authentication Administrator for the certificate-based authentication trust store (the issuing CAs and their CRLs) and Authentication Policy Administrator for the bindings and the method.[^hri-crl] A custom task extension also needs Logic App Contributor, Contributor or Owner on the Logic App; Logic App Operator isn't enough.[^hri-lcw-ext] Put Lifecycle Workflows Administrator behind approval, because an on-demand run ignores a workflow's scope ([Book 03, Chapter 08](../b03-hr-identity/08-joiner-mover-leaver.md#guardrails-at-agency-scale)).
- **Logs leaving Entra ID.** Audit, sign-in and provisioning logs routed to the agency's SIEM or a storage account before the first gate, because Entra's own retention is short and not retroactive ([Book 03, Chapter 11](../b03-hr-identity/11-drift-metrics-and-evidence.md#the-evidence-each-event-leaves)).

## The path on one page

| Gate | Done when | Validate with | Plan tasks |
|---|---|---|---|
| [G1 Writers](#step-1-name-one-writer-for-every-state-and-attribute) | Every account-state transition and HR attribute has one recorded writer; other write paths removed | VK-HR-04, VK-HR-07; no kit check for writers yet | I1.2, I1.4 |
| [G2 Sources](#step-2-bring-in-employees-and-contractors-from-their-sources) | Employees from HR; contractors from a named source with an enforced earliest end | VK-HR-01, VK-HR-07; no kit check for contractor end dates yet | D-I3, I5.2 |
| [G3 Joiners](#step-3-make-joiners-ready-on-day-one) | Pre-hire and day-one workflows run with limits; day-one readiness measured | VK-HR-05, VK-HR-06 | I2.3, I4.3 |
| [G4 Access and movers](#step-4-assign-access-from-attributes-and-review-what-a-move-leaves) | Department access by automatic assignment; requests approved by the supervisor of record; residual access reviewed after a move | VK-DG-05, VK-HR-03; no kit check for assignment policies yet | I4.4, I4.5 |
| [G5 Credentials](#step-5-bind-credentials-to-hr-events) | CBA trusts the issuing CAs with CRLs; issuance and revocation follow HR and contractor events | VK-PIV-01; no kit check for CBA settings yet | I1.6 |
| [G6 Separation](#step-6-time-separations-and-deprovisioning) | The leaver blocks first, revokes in parallel, reconciles and disposes last; intervals measured | VK-HR-05, VK-HR-06 | I4.1, I4.2, I4.6 |
| [G7 Drift and evidence](#step-7-keep-the-record-true-and-file-the-evidence) | Lifecycle drift classes found and closed at the source; metrics on the ConMon cadence | VK-HR-01, 03, 04, 07; VK-DG-05 | IG5, then Book 03 Phase 6 |

: The seven gates of HR-driven identity {.striped .hover}

The [Identity Lifecycle & Provisioning plan](../../project-plans/identity-lifecycle.md) schedules this work with owners and decide-by weeks. Book 03's [phase model](../b03-hr-identity/12-execution-plan.md) is the source of every gate's threshold; the thresholds are proposed starting criteria the agency approves or replaces.

## Step 1: Name one writer for every state and attribute {#step-1-name-one-writer-for-every-state-and-attribute}

A rule that reads an attribute hands the access decision to whoever can write it ([Book 03, Chapter 06](../b03-hr-identity/06-canonical-attribute-schema.md#writers)). Account state is the same: the pipeline's `active` value and Lifecycle Workflows' enable, disable and delete tasks can both write it, for cloud and synced users alike ([Book 03, Chapter 04](../b03-hr-identity/04-attribute-authority.md#operating-rules)).

![One writer for each attribute.](../../images/diagrams/guides/art/hri-impl-two-writers.png){#fig-hri-impl-two-writers fig-alt="Who Gets to Write This? Two writers will undo each other. Step 1, A person leaves: HR says so. Step 2, The workflow turns them off: Good. Step 3, Another system turns them on: It had old news. Step 4, They can sign in again: Nobody meant to do it. Pick one writer for each fact. Write it down. The other one only helps if the first one fails."}

**Prerequisites.** The signed slot register ([ADM Gate 1](attribute-driven-migration-implementation.md#gate-1-schema-and-slots)) and the authority map (plan task I1.2).

**Steps.**

1. **Add the lifecycle rows to the register.** For each transition, name the writer and the backstop *(design guidance, from Book 03, Chapter 08)*:

    | Transition or value | Writer | Backstop |
    |---|---|---|
    | Account created | Inbound provisioning, from the HR or contractor record | None: nothing else creates workforce accounts |
    | Enabled at hire | The pipeline's `active` true on the hire date, or the day-one workflow's enable task: pick one | The other, recorded as backstop |
    | Disabled at separation | The pipeline's `active` false, no later than the leaver workflow's first run | The leaver workflow's disable task |
    | Re-enabled on a cancelled separation | The pipeline, re-deriving from the corrected record ([Appendix A](../b03-hr-identity/appendix-a-lifecycle-rules.md#rescinded-offers-and-cancellations)) | None |
    | Deleted at disposition | The post-separation workflow's delete task; never `/bulkUpload` | None |
    | `employeeHireDate`, `employeeLeaveDateTime` | Inbound provisioning only | None |
    | `manager` | Inbound provisioning; HR, not IT, writes a new supervisor ([Appendix A](../b03-hr-identity/appendix-a-lifecycle-rules.md#manager-links)) | None |
    | `certificateUserIds` or `altSecurityIdentities` | The card management system integration (Gate 5) | None |

    : Lifecycle rows for the writer register {.striped .hover}

2. **Write the scope filter down and version it.** Which records provision at all, including leave, secondment and pre-hire lookahead; the directory-side filter matches the middleware's ([Appendix A, Scope](../b03-hr-identity/appendix-a-lifecycle-rules.md#scope)). Leave isn't a leaver ([Appendix A](../b03-hr-identity/appendix-a-lifecycle-rules.md#leave-is-not-a-leaver)).
3. **Remove the other write paths.** Help desk, self-service and Exchange-admin writes to the slots and the date carriers; in AD, the ACLs on the target OUs ([Book 03, Chapter 06](../b03-hr-identity/06-canonical-attribute-schema.md#writers)). Book 03 notes that whoever can write `altSecurityIdentities` in AD decides which certificate signs in as which synced user ([Book 03, Chapter 09](../b03-hr-identity/09-credentials-and-certificates.md#binding-the-piv-certificate-to-the-entra-user)); that path goes on the list too.
4. **Write the audit query for each protected value.** The unauthorized-write drift class reads the Entra audit log and AD change auditing for writes by anything but the named writer ([Book 03, Chapter 11](../b03-hr-identity/11-drift-metrics-and-evidence.md#drift-between-hr-and-the-directory)). Save the query now; Gate 7 runs it.

**Federal requirements and evidence.**

| Requirement | KSI | What the ISSO keeps |
|---|---|---|
| NIST SP 800-53 AC-2 (account types, conditions of membership, account managers) and IA-4 (identifier management), both in the Moderate baseline[^hri-nist-mod] | KSI-IAM-ELP, KSI-IAM-JIT | The signed register with the lifecycle rows; the scope filter, versioned |
| AU-6 (audit record review) for writes outside the named writer | KSI-MLA-RVL | The saved audit queries and the AD auditing settings |
| The privacy basis for the feed (Privacy Act; the agency's SORNs and PIA) | None | The privacy office's determination for each flow ([Book 03, Appendix B](../b03-hr-identity/appendix-b-security-and-privacy.md#the-privacy-basis)) |

: Gate 1 requirements and evidence. The control mapping is Book 03's ([Chapter 11](../b03-hr-identity/11-drift-metrics-and-evidence.md#control-support-nist-sp-800-53-rev.-5)) {.striped .hover}

The KSI column in each gate's table names the FedRAMP 20x Key Security Indicators whose related SP 800-53 controls include the row's control.[^hri-ksi] KSIs are indicators for cloud service providers: the agency authorizes its own system and lines its evidence up with what its providers report against them, and it doesn't report KSIs itself ([Book 00, Appendix B](../b00-orientation/appendix-b-engagement-archetype.md)). Which record supports which indicator is the program's mapping *(design guidance)*.

**GCC availability.** User and group management, dynamic groups and directory synchronization (Connect Sync and cloud sync): commercial service in GCC.[^hri-gov-identity]

**Interim path.** Until AD retires, sync is a writer too: for synced users the extension slots are AD-mastered and read-only in Entra ID ([Book 03, Chapter 06](../b03-hr-identity/06-canonical-attribute-schema.md#design-rules)). Record the provisioning agent's gMSA as the AD-side writer and review the OU ACLs every quarter until the population is cloud-mastered *(design guidance)*.

::: {.callout-important}
## Validate (G1 Writers)
- **VK-HR-04** reports zero duplicate `employeeId` values, and **VK-HR-07** reports the fill rate of the key, worker type, manager and coded slots against the threshold. Both measure the values, not the writers.
- No kit check reads who can write. The evidence is the delegation export, the OU ACL review and a clean run of the saved audit queries over the pilot's last 30 days.
- Gate owner: the ICAM governance body, with the data architect.
:::

<!-- labs:begin try-g1 (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-tip}
## Try it: G1 Writers
- **On a laptop, no tenant:** [Chapter 01, Lab 1](../../project-plans/developer-workbooks/hr-driven-identity/01-the-writer-register-as-code.md#lab-1-fixtures-no-tenant) of *The Writer Register as Code*
- **In test tenant:** [Chapter 01, Lab 2](../../project-plans/developer-workbooks/hr-driven-identity/01-the-writer-register-as-code.md#lab-2-test-tenant)
- **As training:** [Module 1: Name one writer for every account state](../../training/hr-driven-identity/01-one-writer-per-state.md), with a knowledge check
:::

<!-- labs:end -->

**Rollback.** A writer change is a register change, signed like the original. A removed write permission comes back only by recorded change with an end date.

## Step 2: Bring in employees and contractors from their sources {#step-2-bring-in-employees-and-contractors-from-their-sources}

Employees come from HR through the pipeline. Contractors aren't in Federal HR 2.0's scope and need their own source, mapped into the same canonical record ([Book 03, Chapter 06](../b03-hr-identity/06-canonical-attribute-schema.md#contractors-and-vendors-the-population-hrit-doesnt-cover)).

![The earliest end date decides when a contractor's access ends.](../../images/diagrams/guides/art/hri-impl-earliest-end.png){#fig-hri-impl-earliest-end fig-alt="Contractors: Which Date Comes First? The first one wins. The contract ends. The suitability decision is withdrawn. The card is canceled. The sponsor leaves, and nobody takes over. The sponsor does not answer the review. Whichever one happens first, access stops that day: Do not wait for the date in a spreadsheet."}

**Prerequisites.** Gate 1. The contractor source decision (plan decision D-I3), informed by the [evaluation's recommendation](../../evaluations/oracle-contingent-worker-contractor-source.md#part-6-recommendation): an agency-owned contractor system of record now, with the Oracle contingent worker as a later source swap.

**Steps.**

1. **Employees: run the lifecycle against the live feed.** The pipeline guide builds the apps and the sequences. This gate checks only that the feed reads hires and separations by published date, so pre-hire and pre-separation workflows have time to run ([pipeline guide, the two decisions](hcm-entra-implementation.md#the-two-decisions-to-make-first)).
2. **Contractors: measure before changing anything.** Reconcile the register, the card management system and the contractor accounts in both directories, read only, on the enterprise person key. Report orphans and expired engagements ([Book 03, Chapter 06](../b03-hr-identity/06-canonical-attribute-schema.md#sequence-start-with-what-already-exists); [evaluation, phase 0](../../evaluations/oracle-contingent-worker-contractor-source.md#the-phased-path)).
3. **Settle the six questions with the register's owner**: owner, content, freshness, privacy basis, join key and coverage ([Book 03, Chapter 06](../b03-hr-identity/06-canonical-attribute-schema.md#before-a-register-becomes-an-authority)).
4. **Ship the contractor leaver first.** The middleware computes the earliest end (contract end capped by completion date, suitability withdrawn, card terminated, sponsor gone past the grace period, sponsor recertification missed) and sends the leave date and `active` false itself ([Appendix A, Contractor leavers](../b03-hr-identity/appendix-a-lifecycle-rules.md#contractor-leavers)). Then the joiner, with the sponsorship request as its output.
5. **Map contractors into the canonical record.** Worker type code `CTR`, the sponsor as `manager`, organization from the sponsor, and a contract reference ([evaluation, mapping](../../evaluations/oracle-contingent-worker-contractor-source.md#mapping-into-the-canonical-schema)). The contractor source gets its own API-driven provisioning app through the same middleware.
6. **Recertify sponsors with a review.** An access review on the contractor access package, with **Manager** as reviewer (the sponsor) and a named fallback reviewer; Learn offers monthly, quarterly, bi-annual and annual frequencies, and a no-response default of no change, remove access or take recommendations.[^hri-ar-ap] Bi-annual matches Book 03's example 180-day recertification; set no-response to remove access, so a missed recertification ends access as the earliest-end rule says *(design guidance)*.

**Pending proof.** The contractor PIV path is the program's design and hasn't yet been validated in practice; the criteria for Proved are in the evaluation's [Status and review](../../evaluations/oracle-contingent-worker-contractor-source.md#status-and-review).

**Federal requirements and evidence.**

| Requirement | KSI | What the ISSO keeps |
|---|---|---|
| AC-2 and PS-7 (external personnel security), in the Moderate baseline[^hri-nist-mod] | KSI-IAM-JIT (AC-2); KSI-SCR-MON (PS-7) | The contractor source decision record; the read-only reconciliation report; end-date-to-block intervals for contractors ([Book 03, Chapter 11](../b03-hr-identity/11-drift-metrics-and-evidence.md#control-support-nist-sp-800-53-rev.-5)) |
| IA-4(4) (identify each individual by status, such as contractor) | KSI-IAM-AAM, KSI-IAM-ELP, KSI-IAM-JIT | The worker type code on every account, from the source record |
| OMB M-22-09: enterprise identity draws on HR, contract management and personnel security[^hri-m2209]; OMB M-19-17 for the agency's ICAM governance ([contractor evaluation, decisions](../../evaluations/oracle-contingent-worker-contractor-source.md#decisions-and-owners)) | None | The authority-per-fact table, signed by the governance body |
| The Privacy Act basis for each contractor record flow | None | The privacy office's determination for the register and the card system ([Book 03, Chapter 06](../b03-hr-identity/06-canonical-attribute-schema.md#before-a-register-becomes-an-authority)) |
| SA-9 (external system services): FedRAMP use of the HR platform's cloud service, Oracle Fusion Cloud HCM; package and impact level to confirm with OPM[^hri-ksi-sa9] | KSI-SCR-MIT, KSI-SCR-MON, which the provider reports | The FedRAMP authorization the agency relies on for the HR platform ([HR 2.0 governance explainer](../explainers/hr2-shared-governance-fedramp-boundary.md#oracles-hr-platform-today)); the agency's own system holds the feed |

: Gate 2 requirements and evidence {.striped .hover}

**GCC availability.** API-driven inbound provisioning, the provisioning agent and access reviews: commercial service in GCC.[^hri-gov-identity]

**Interim path.** Until the contractor source can feed the middleware, keep contractors on the governed exception path: each account carries the contract end date as `employeeLeaveDateTime`, so the leaver workflow still fires, and the sponsor review in step 6 runs on it *(design guidance)*. Retire the COR spreadsheets as a source of truth even before the replacement is automated ([Book 03, Chapter 12](../b03-hr-identity/12-execution-plan.md#phase-1-attribute-authority-and-schema)).

::: {.callout-important}
## Validate (G2 Sources)
- **VK-HR-01** lists enabled member users with no `employeeId`, excluding exceptions with an owner; contractors without a key show here. **VK-HR-07** reports the worker type fill rate.
- No kit check reads contractor end dates. The evidence is the reconciliation report (step 2), re-run after the contractor leaver ships, with zero enabled contractor accounts past their earliest end.
- Gate owner: the ICAM governance body; the contractor source's owner signs the authority table.
:::

<!-- labs:begin try-g2 (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-tip}
## Try it: G2 Sources
- **On a laptop, no tenant:** [Chapter 02, Lab 1](../../project-plans/developer-workbooks/hr-driven-identity/02-contractor-sources-and-end-dates.md#lab-1-fixtures-no-tenant) of *Contractor Sources and Enforced End Dates*
- **In test tenant:** [Chapter 02, Lab 2](../../project-plans/developer-workbooks/hr-driven-identity/02-contractor-sources-and-end-dates.md#lab-2-test-tenant)
- **As training:** [Module 2: Run contractors from their own source](../../training/hr-driven-identity/02-contractor-sources.md), with a knowledge check
:::

<!-- labs:end -->

**Rollback.** Pause the contractor provisioning app (a paused job keeps its state); contractors return to the exception path while the cause is fixed. The read-only reconciliation needs no rollback.

## Step 3: Make joiners ready on day one {#step-3-make-joiners-ready-on-day-one}

The account exists, disabled, before day one, because the pipeline sent it early ([Book 03, Appendix C](../b03-hr-identity/appendix-c-acceptance-and-cutover.md#acceptance)). This gate makes everything else ready by the start of the first day and measures it.

![How a new hire signs in before the card is issued.](../../images/diagrams/guides/art/hri-impl-first-morning.png){#fig-hri-impl-first-morning fig-alt="The First Morning: How a new person gets in before they have a card. Step 1, Before day one: The account is ready, but off. Step 2, Day one: It turns on. Step 3, A short pass: It goes to their manager. It ends soon. Step 4, The PIV card: Now the pass is not needed. Did it work? Count how many people were ready at the start of day one. The short pass is a Temporary Access Pass."}

**Prerequisites.** Gate 2 for the population. Entra ID Governance licenses. The tenant's Temporary Access Pass policy enabled.

**Steps.**

1. **Build few workflows, scoped by code.** A pre-hire, a day-one, a mover, a leaver, a post-leaver, and the rehire and conversion workflows, scoped by the coded attributes, never one per organization ([Book 03, Chapter 08](../b03-hr-identity/08-joiner-mover-leaver.md#guardrails-at-agency-scale)). Learn gives two different tenant ceilings: the licensing page says 50 workflows, the service limits page says 100, with 25 tasks per workflow, 100 custom task extensions and five administrative scopes per workflow.[^hri-lic][^hri-limits] Budget to 50 until Microsoft reconciles them *(design guidance)*.
2. **Set the trigger times and the tenant schedule.** The hire date's time portion early in the day; the tenant schedule runs every 3 hours by default and can be set from 1 to 24.[^hri-lcw-time][^hri-lcw-api] Set it once, with the leaver in mind, because every workflow shares it ([Book 03, Chapter 08](../b03-hr-identity/08-joiner-mover-leaver.md#triggers-and-schedule)).
3. **Bridge to the card with a Temporary Access Pass.** The pre-hire workflow's built-in task generates a pass and emails it to the manager. It uses the hire date as the pass's start time, needs the manager and the manager's mail populated, and works only for a user with no other authentication methods, sign-ins or Entra role assignments.[^hri-tap-task] Learn recommends a 24-hour maximum lifetime for a pass sent to a new hire; the tenant policy allows 10 minutes to 30 days and can force one-time use.[^hri-lcw-time][^hri-tap] A rehire whose old account kept its methods doesn't qualify, so the rehire workflow needs its own path *(inference)*.
4. **Give baseline access by package, not by group add.** The day-one workflow requests the onboarding package; department access comes from automatic assignment (Gate 4). Never add a new hire directly to an application group ([Book 04, Chapter 09](../b04-access/09-access-governance.md#lifecycle-workflows-at-the-access-level)).
5. **Set execution limits on every scheduled workflow** a little above normal weekly volume, so an anomaly quarantines and a normal week doesn't ([Book 03, Chapter 08](../b03-hr-identity/08-joiner-mover-leaver.md#guardrails-at-agency-scale)).
6. **Measure day-one readiness**: the share of new hires whose account, licenses and baseline access exist at the start of day one ([Book 03, Chapter 11](../b03-hr-identity/11-drift-metrics-and-evidence.md#the-measured-lifecycle)).

<!-- pair:begin fig-learn-tap-task (generated by scripts/portal_script_pairs.py from data/portal-script-pairs.yml) -->

::: {.panel-tabset group="portal-script"}

#### Portal

![The pre-hire task that creates a Temporary Access Pass and emails it to the new hire's manager. Image: Microsoft Learn, [Lifecycle Workflows tasks and definitions](https://learn.microsoft.com/entra/id-governance/lifecycle-workflow-tasks), CC BY 4.0.](../../images/learn/entra-id-governance-lifecycle-workflow-tasks/tap-task.png){#fig-learn-tap-task fig-alt="Screenshot of Workflows task: TAP task. Title Generate TAP and Send Email, subtitle Onboard new hire employee. Basics: Task name Generate TAP and Send Email; Task description Generate Temporary Access Pass and send via email to user's manager. Configure: an information note says the pass is generated and emailed to the manager listed in the manager attribute on the user's profile; To recipient shows [Manager attribute on user profile], greyed. Temporary access pass (TAP) settings: a pass is created based on these settings and the tenant settings; Activation duration slider at 1 with Hours selected (options Minutes, Hours, Days); One-time use toggle No; Enable task checked."}

#### Bash

*Related script.* The kit checks the pre-hire workflow's Temporary Access Pass task (its lifetime and one-time use) in the reviewed configuration before it's deployed.

```bash
python python/joiner_workflows.py lint tests/fixtures/ch03/bad-workflows --budget 2
```

![What it prints, run on the kit's fixtures](../../project-plans/developer-workbooks/hr-driven-identity/captures/03-3.png){.lightbox fig-alt="Terminal window showing python python/joiner_workflows.py lint tests/fixtures/ch03/bad-workflows --bu… and what it printed"}

From Lab 1 of [Chapter 03 — Joiner Workflows as Code and the Temporary Access Pass Bridge](../../project-plans/developer-workbooks/hr-driven-identity/03-joiner-workflows-as-code.md), run on the kit's fixtures ([the same output as text](https://github.com/WhalerMike/modernization-workbook/blob/main/data/kit-captures/hr/03-3.txt)); the lab's earlier steps come first.

:::

<!-- pair:end -->

<!-- pair:begin fig-learn-workflow-schedule-settings (generated by scripts/portal_script_pairs.py from data/portal-script-pairs.yml) -->

::: {.panel-tabset group="portal-script"}

#### Portal

![The one tenant-wide schedule every workflow shares, at its default of 3 hours. Image: Microsoft Learn, [Customize a workflow schedule](https://learn.microsoft.com/entra/id-governance/customize-workflow-schedule), CC BY 4.0.](../../images/learn/entra-id-governance-customize-workflow-schedule/workflow-schedule-settings.png){#fig-learn-workflow-schedule-settings fig-alt="Screenshot of the settings for a workflow schedule. Breadcrumb Dashboard, Identity Governance | Lifecycle workflows (Preview); page title Lifecycle workflows (Preview) | Workflow settings (Preview). Left menu: Overview, Workflows, Deleted workflows, Custom extensions, Workflow settings (selected), Audit logs, Troubleshoot, New support request. Main area: Customize workflow schedule, Configure the schedule for execution of all the workflows in your tenant, with a Workflow schedule slider and a box set to 3 hours. Save and Discard buttons. The page labels still say Preview."}

#### Windows PowerShell 5.1

*Related script.* VK-HR-06 reads the Lifecycle Workflows settings, including the schedule interval this screen sets, and checks the execution limits.

```powershell
Import-Module ./powershell/ValidationKit/ValidationKit.psd1
$ctx = Get-VkRunContext -FixturePath .\tests\fixtures\fail -AsOf '2026-10-29T00:00:00Z'
Invoke-VkHr06 -Context $ctx | Select-Object -ExpandProperty Details | Format-List Severity, Object, Issue
```

![What it prints, run on the kit's fixtures](captures/hr-driven-identity-implementation--fig-learn-workflow-schedule-settings.png){.lightbox fig-alt="Terminal window showing Import-Module ./powershell/ValidationKit/ValidationKit.psd1 and what it printed"}

Run from `examples/validation-kit` on the kit's own fixtures ([the same output as text](https://github.com/WhalerMike/modernization-workbook/blob/main/data/kit-captures/guides/hr-driven-identity-implementation--fig-learn-workflow-schedule-settings.txt)).

:::

<!-- pair:end -->

**Federal requirements and evidence.**

| Requirement | KSI | What the ISSO keeps |
|---|---|---|
| AC-2(1) (automated system account management), Moderate baseline[^hri-nist-mod] | KSI-IAM-JIT | Workflow definitions and versions; run history exported past Entra's 30-day view ([Book 03, Chapter 11](../b03-hr-identity/11-drift-metrics-and-evidence.md#the-evidence-each-event-leaves)) |
| IA-5 (authenticator management): the initial authenticator is time-limited and goes to an accountable person | KSI-IAM-APM | The TAP policy export (lifetime, one-time use) and the task's arguments |
| OMB M-22-09: phishing-resistant MFA for agency staff, contractors and partners[^hri-m2209] | KSI-IAM-APM, as [Book 02, Chapter 10](../b02-identity/10-migrating-and-governing.md) maps it | The bridge ends when the card is bound (Gate 5); accounts still on a pass past the agreed window are a finding |

: Gate 3 requirements and evidence {.striped .hover}

**GCC availability.** Lifecycle Workflows, entitlement management and Temporary Access Pass: commercial service in GCC.[^hri-gov-identity]

**Interim path.** Before Governance is licensed, the pipeline creates the account disabled and enables it on the hire date as the single writer; the help desk issues the pass under a written procedure, and the onboarding access comes from dynamic groups ([ADM Gate 4](attribute-driven-migration-implementation.md#gate-4-the-dynamic-group-library-and-administrative-units)) *(design guidance)*.

::: {.callout-important}
## Validate (G3 Joiners)
- **VK-HR-05** reports users whose hire date is in the past with no processing record: late HR data or a missed catch-up window. **VK-HR-06** reports whether execution limits are set and the workflow count against the ceiling. The kit's ceiling is 100; hold it to 50 (step 1).
- The pre-hire and day-one runs' history for the pilot's last hire cohort, and the day-one readiness rate against the approved threshold.
- Gate owner: identity engineering, with HR for the timeliness of hire entries.
:::

<!-- labs:begin try-g3 (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-tip}
## Try it: G3 Joiners
- **On a laptop, no tenant:** [Chapter 03, Lab 1](../../project-plans/developer-workbooks/hr-driven-identity/03-joiner-workflows-as-code.md#lab-1-fixtures-no-tenant) of *Joiner Workflows as Code and the Temporary Access Pass Bridge*
- **In test tenant:** [Chapter 03, Lab 2](../../project-plans/developer-workbooks/hr-driven-identity/03-joiner-workflows-as-code.md#lab-2-test-tenant)
- **As training:** [Module 3: Make joiners ready on day one](../../training/hr-driven-identity/03-joiners-and-the-temporary-access-pass.md), with a knowledge check
:::

<!-- labs:end -->

**Rollback.** Disable the workflow's schedule; it keeps its versions. Joiners fall back to the interim path.

## Step 4: Assign access from attributes and review what a move leaves {#step-4-assign-access-from-attributes-and-review-what-a-move-leaves}

Dynamic groups carry rule-decided access ([ADM Gate 4](attribute-driven-migration-implementation.md#gate-4-the-dynamic-group-library-and-administrative-units)). Access packages carry what a rule can't decide alone, with approvals that route to the supervisor of record, and reviews of what remains ([Book 03, Chapter 10](../b03-hr-identity/10-from-attributes-to-access.md#access-packages-and-access-reviews)).

![What happens to old access after a move.](../../images/diagrams/guides/art/hri-impl-new-job.png){#fig-hri-impl-new-job fig-alt="New Job. What About the Old Access? It should not come along. Old team: It goes. By itself; After a short handover. New team: It comes. By itself; Because HR changed the code. Everything else: Someone looks. Things given by hand; Keep it, or not? Admin access has no handover time: It goes at once."}

**Prerequisites.** Gate 3. The code lists owned by HR. The dynamic group library designed.

**Steps.**

1. **Department packages by automatic assignment.** An automatic assignment policy assigns the package to everyone matching a rule on user attributes, and removes it when they stop matching. The rule uses the dynamic membership properties, including the extension attributes, and covers at most 15,000 users per policy.[^hri-auto] Write it on the coded slots with the guards ([Book 03, Chapter 10](../b03-hr-identity/10-from-attributes-to-access.md#rule-patterns)).
2. **One automatic policy per package.** Learn supports more than one only if no user ever matches two or moves from one to another; otherwise users can lose access. Entitlement management creates a hidden dynamic group per policy; don't modify it or reuse it.[^hri-auto]
3. **No `memberOf` in any rule.** From November 3, 2026, an automatic assignment policy whose rule uses `memberOf` is quarantined: it stays, but adds and removes nothing until the operator is removed. Learn publishes a read-only script to find them.[^hri-auto] Run it now.
4. **Set a grace period for movers.** A policy can keep access for a set time after a user leaves scope.[^hri-auto] Book 04 keeps a handover grace for standard access and zero for Tier 1 and privileged access ([Book 04, Chapter 09](../b04-access/09-access-governance.md#lifecycle-workflows-at-the-access-level)).
5. **Request policies route to the manager.** **Manager as approver**, with a fallback approver for users with no manager ([Book 03, Chapter 10](../b03-hr-identity/10-from-attributes-to-access.md#access-packages-and-access-reviews)).
6. **The mover workflow reviews the residual.** An attribute-change workflow on the organization code removes the old department's packages, requests the new one, and starts a review of everything held outside packages ([Book 03, Chapter 08](../b03-hr-identity/08-joiner-mover-leaver.md#mover)). Measure the transfer-to-review interval.
7. **Privileged access stays out of rules.** HR attributes decide who may *request* eligibility through a package; the role is activated through PIM ([Book 03, Chapter 10](../b03-hr-identity/10-from-attributes-to-access.md#where-dynamic-membership-stops)).
8. **Plan a reorganization as a mass mover**: rehearse, let the execution limit quarantine it, release after checking against HR ([Book 03, Chapter 08](../b03-hr-identity/08-joiner-mover-leaver.md#guardrails-at-agency-scale)).

<!-- pair:begin fig-learn-auto-assignment-rule-configuration (generated by scripts/portal_script_pairs.py from data/portal-script-pairs.yml) -->

::: {.panel-tabset group="portal-script"}

#### Portal

![An automatic assignment policy's rule, built from user attributes (Learn's example uses department; the workbook recommends coded attributes). Image: Microsoft Learn, [Configure an automatic assignment policy for an access package in entitlement management](https://learn.microsoft.com/entra/id-governance/entitlement-management-access-package-auto-assignment-policy), CC BY 4.0.](../../images/learn/entra-id-governance-entitlement-management-access-package-auto-assignment-policy/auto-assignment-rule-configuration.png){#fig-learn-auto-assignment-rule-configuration fig-alt="Screenshot of an access package automatic assignment policy rule configuration. Breadcrumb Home, Identity Governance | Access packages, Sales Team | Policies, Create a policy; page title Dynamic membership rules. Toolbar Save, Discard, Got feedback. Tabs Configure Rules (selected) and Validate Rules (Preview). Rule builder row: Property department, Operator Equals, Value Sales. Links Add expression and Get custom extension properties. Rule syntax box: (user.department -eq 'Sales')."}

#### Bash

*Related script.* The kit checks the access packages' automatic assignment rules in the reviewed configuration before they're deployed.

```bash
python python/access_assignment.py lint tests/fixtures/ch04/bad-access --population tests/fixtures/ch04/population.json
```

![What it prints, run on the kit's fixtures](../../project-plans/developer-workbooks/hr-driven-identity/captures/04-3.png){.lightbox fig-alt="Terminal window showing python python/access_assignment.py lint tests/fixtures/ch04/bad-access --popu… and what it printed"}

From Lab 1 of [Chapter 04 — Access from Attributes and the Mover's Residual Review](../../project-plans/developer-workbooks/hr-driven-identity/04-access-from-attributes-and-the-mover-review.md), run on the kit's fixtures ([the same output as text](https://github.com/WhalerMike/modernization-workbook/blob/main/data/kit-captures/hr/04-3.txt)); the lab's earlier steps come first.

:::

<!-- pair:end -->

**Federal requirements and evidence.**

| Requirement | KSI | What the ISSO keeps |
|---|---|---|
| AC-2 (authorize access on organization-defined attributes), AC-6 (least privilege), AC-5 (separation of duties), Moderate baseline[^hri-nist-mod] | KSI-IAM-JIT (AC-2, AC-5, AC-6); KSI-IAM-ELP (AC-6) | Assignment policy exports with their rules; the separation-of-duties settings ([Book 04, Chapter 09](../b04-access/09-access-governance.md#separation-of-duties)) |
| PS-5 (personnel transfer) | KSI-IAM-ELP, KSI-IAM-JIT | Transfer-to-review intervals; the residual-review decisions |
| AC-2 account review | KSI-IAM-JIT | Access review results, exported before the 30-day history window closes ([Book 04, Chapter 09](../b04-access/09-access-governance.md#how-the-program-evidences-reviews)) |
| CISA SCuBA MS.AAD.7.5v1: highly privileged roles provisioned only through a privileged access management system (BOD 25-01 required)[^hri-bod] | KSI-IAM-JIT, as [Book 04, Chapter 10](../b04-access/10-access-as-code-and-evidence.md) maps PIM | PIM eligibility through packages; no standing role from a rule |

: Gate 4 requirements and evidence {.striped .hover}

**GCC availability.** Entitlement management, access reviews, PIM and dynamic groups: commercial service in GCC.[^hri-gov-identity] Administrative units with dynamic membership rules exist only in the global Azure cloud;[^hri-au-dyn] GCC tenants, on the commercial service, have them.

**Interim path.** Before Governance is licensed, department access stays on dynamic groups; packages and automatic assignment wait.

::: {.callout-important}
## Validate (G4 Access and movers)
- **VK-DG-05**, against a snapshot taken before a test move, shows exactly the expected membership changes; **VK-HR-03** reconciles counts per organization code with the HR export.
- No kit check reads automatic assignment policies yet. The evidence is the policy export, the `memberOf` scan's output with zero rows, and the mover workflow's run history for the test user.
- Gate owner: the CISO. This gate and the cross-track mover proof ([ADM Gate 7](attribute-driven-migration-implementation.md#gate-7-prove-a-mover-across-the-tracks)) can share one test move.
:::

<!-- labs:begin try-g4 (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-tip}
## Try it: G4 Access and movers
- **On a laptop, no tenant:** [Chapter 04, Lab 1](../../project-plans/developer-workbooks/hr-driven-identity/04-access-from-attributes-and-the-mover-review.md#lab-1-fixtures-no-tenant) of *Access from Attributes and the Mover's Residual Review*
- **In test tenant:** [Chapter 04, Lab 2](../../project-plans/developer-workbooks/hr-driven-identity/04-access-from-attributes-and-the-mover-review.md#lab-2-test-tenant)
- **As training:** [Module 4: Assign access from attributes and review what a move leaves](../../training/hr-driven-identity/04-access-and-movers.md), with a knowledge check
:::

<!-- labs:end -->

**Rollback.** Remove the automatic policy; Learn's checkboxes control whether assignments are removed. Keep the dynamic group that carried the access until the package has run clean for a full cycle *(design guidance)*.

## Step 5: Bind credentials to HR events {#step-5-bind-credentials-to-hr-events}

A PIV card without the binding to the account is a badge. The binding identifies one certificate, so a reissue changes it and the card management system has to rewrite it ([Book 03, Chapter 09](../b03-hr-identity/09-credentials-and-certificates.md#binding-the-piv-certificate-to-the-entra-user)). Coverage and affinity are [ADM Gate 6](attribute-driven-migration-implementation.md#gate-6-piv-binding)'s; this gate ties the credential's lifecycle to the person's.

**Prerequisites.** The issuing CAs' CRL sizes checked (plan task I1.6). ADM Gate 6's affinity decision.

**Steps.**

1. **Trust the issuing CAs, each with a CRL.** Without a configured CRL, Entra doesn't check revocation. A CRL must download within 10 seconds and stay under 20 MB for interactive sign-in in the commercial service, which GCC uses; the service-side limit is 65 MB. If Entra can't download a configured CRL, CBA fails for that CA's certificates, so host CRLs on highly available endpoints; Learn recommends HTTP.[^hri-crl]
2. **Require phishing-resistant strength.** Raise PIV certificates to multifactor by issuer or policy OID and require the phishing-resistant authentication strength ([Book 04, Chapter 03](../b04-access/03-the-conditional-access-model.md#authentication-strengths)).
3. **Make issuance an HR or contractor event's output.** No card request without a joiner record and a sponsor; the card system writes the binding at issuance and removes it at revocation ([Book 03, Chapter 09](../b03-hr-identity/09-credentials-and-certificates.md#the-contractor-piv-path)).
4. **End the bridge.** When the binding lands, the Temporary Access Pass from Gate 3 is no longer needed; record the proofing level as data ([Book 03, Chapter 09](../b03-hr-identity/09-credentials-and-certificates.md#assurance-as-data)).
5. **Feed the card system's events back.** Termination, revocation, suspension and expiry, keyed on the enterprise person key. For contractors a termination or expiry ends the engagement; for employees it's credential drift, never a leaver ([Appendix A](../b03-hr-identity/appendix-a-lifecycle-rules.md#contractor-leavers)).
6. **Handle the mover that reissues.** A legal name change rewrites the binding; a move that ends eligibility is a leaver for the credential ([Book 03, Chapter 09](../b03-hr-identity/09-credentials-and-certificates.md#mover-usually-nothing-sometimes-a-reissue)).

<!-- pair:begin fig-learn-require-validation (generated by scripts/portal_script_pairs.py from data/portal-script-pairs.yml) -->

::: {.panel-tabset group="portal-script"}

#### Portal

![The tenant setting that makes every CA's CRL check mandatory (shown unchecked; the guide's rule is a CRL for every issuing CA). Image: Microsoft Learn, [Understand Microsoft Entra certificate-based authentication Certificate revocation list](https://learn.microsoft.com/entra/identity/authentication/concept-certificate-based-authentication-certificate-revocation-list), CC BY 4.0.](../../images/learn/identity-authentication-concept-certificate-based-authentication-certificate-revocation-list/require-validation.png){#fig-learn-require-validation fig-alt="Screenshot of how to require CRL validation. Section heading Certificate revocation list (CRL) validation. Text: this setting requires a CRL check for every certificate authority; if the CRL distribution point is empty or not configured for your CAs, authentication fails; you can exempt certificate authorities from the requirement. A checkbox labeled Require CRL validation (recommended), unchecked, outlined in red."}

#### Bash

```bash
python python/cba_check.py check --cloud gcc --exports tests/fixtures/ch05/exports --crl tests/fixtures/ch05/crl-measurements.csv --expected config/cba-expected.json --as-of 2026-11-01 --out out/ch05/check
```

![What it prints, run on the kit's fixtures](../../project-plans/developer-workbooks/hr-driven-identity/captures/05-3.png){.lightbox fig-alt="Terminal window showing python python/cba_check.py check --cloud gcc --exports tests/fixtures/ch05/ex… and what it printed"}

From Lab 1 of [Chapter 05 — Certificate-Based Authentication Checks](../../project-plans/developer-workbooks/hr-driven-identity/05-certificate-based-authentication-checks.md), run on the kit's fixtures ([the same output as text](https://github.com/WhalerMike/modernization-workbook/blob/main/data/kit-captures/hr/05-3.txt)); the lab's earlier steps come first.

:::

<!-- pair:end -->

**Federal requirements and evidence.**

| Requirement | KSI | What the ISSO keeps |
|---|---|---|
| IA-2(12) (acceptance of PIV credentials) and IA-5(2) (public key-based authentication), Moderate baseline[^hri-nist-mod] | None lists IA-2(12); KSI-IAM-APM, KSI-IAM-ELP, KSI-IAM-SNU, KSI-SVC-ASM (IA-5(2)) | The CBA configuration export: trusted CAs, CRL settings, binding rules, required affinity |
| CISA SCuBA MS.AAD.3.1v1 (phishing-resistant MFA for all users) and MS.AAD.3.6v1 (for highly privileged roles), BOD 25-01 required[^hri-bod] | KSI-IAM-APM, as [Book 04, Chapter 10](../b04-access/10-access-as-code-and-evidence.md) maps it | The ScubaGear report; the authentication strength policy |
| FIPS 201-3: issuance only after a proper authority authorizes it; termination and reissuance rules ([Book 03, Chapter 09](../b03-hr-identity/09-credentials-and-certificates.md#the-canonical-leaver-sequence)) | None | The card system's issuance and revocation records, joined to the HR or contractor event |
| NIST SP 800-63-4 (proofing and authentication assurance) | None | Proofing level and authenticator assurance as attributes, per person |

: Gate 5 requirements and evidence {.striped .hover}

**GCC availability.** Certificate-based authentication and Conditional Access: commercial service in GCC, with the commercial CRL limits (step 1).[^hri-gov-identity][^hri-crl]

**Interim path.** After AD retires, who writes `certificateUserIds` for cloud-mastered users is an open pilot: Microsoft documents neither the permission a workload needs nor the write's behavior ([ADM Gate 6](attribute-driven-migration-implementation.md#gate-6-piv-binding)). Until it closes, keep the binding in `altSecurityIdentities`, synced by Entra Connect, for every population still synced.

::: {.callout-important}
## Validate (G5 Credentials)
- **VK-PIV-01** reports pilot card holders with no binding or only low-affinity values, by account, never by value.
- No kit check reads the CBA configuration or the CRL. The evidence is the configuration export, each CA's CRL size and download time against the cloud's limits, and a revoked test certificate refused at sign-in after the next CRL publication.
- Gate owner: the CISO, with the PIV and credentialing office.
:::

<!-- labs:begin try-g5 (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-tip}
## Try it: G5 Credentials
- **On a laptop, no tenant:** [Chapter 05, Lab 1](../../project-plans/developer-workbooks/hr-driven-identity/05-certificate-based-authentication-checks.md#lab-1-fixtures-no-tenant) of *Certificate-Based Authentication Checks*
- **In test tenant:** [Chapter 05, Lab 2](../../project-plans/developer-workbooks/hr-driven-identity/05-certificate-based-authentication-checks.md#lab-2-test-tenant)
- **As training:** [Module 5: Check certificate-based authentication](../../training/hr-driven-identity/05-certificate-based-authentication.md), with a knowledge check
:::

<!-- labs:end -->

**Rollback.** Required affinity back to its previous value; a CA exempted from CRL validation only while its CRL is fixed, with an end date. Binding values are restored from the card system, never edited in the directory.

## Step 6: Time separations and deprovisioning {#step-6-time-separations-and-deprovisioning}

The leaver blocks first, then revokes credentials, devices and access in parallel, reconciles, and disposes of the object last ([Book 03, Chapter 09](../b03-hr-identity/09-credentials-and-certificates.md#the-canonical-leaver-sequence)). This gate configures that order and proves the timing.

![The order of a separation.](../../images/diagrams/guides/art/hri-impl-block-first.png){#fig-hri-impl-block-first fig-alt="Block First. Clean Up After. When someone leaves, the order matters. Step 1, Block: Turn off the account. End every session. Step 2, Take back: The card, the PC, the access. Step 3, Check: Is it really off? Read it back. Step 4, Delete: Last of all. HR told us late? The timer may skip them. Look for late entries each day."}

**Prerequisites.** Gates 1, 3 and 5. The Intune and card-system custom task extensions built ([Book 19, Chapter 05](../b19-developer-workbook/05-lifecycle-workflows-custom-extensions.md); [examples/lifecycle-extensions](https://github.com/WhalerMike/modernization-workbook/tree/main/examples/lifecycle-extensions)).

**Steps.**

1. **Order the leaver workflow as the sequence.** Disable and revoke refresh tokens first; then one custom task, **Launch and wait**, that starts the Intune retire or wipe and the card revocation and reports both; then the removals. Delete goes in a separate post-separation workflow ([Book 03, Chapter 09](../b03-hr-identity/09-credentials-and-certificates.md#running-it-from-lifecycle-workflows)). A custom task extension's wait can be set from 30 minutes to 3 hours; past it the task fails.[^hri-limits][^hri-lcw-ext] Route that failure to a high-priority exception, not a retry loop.
2. **Time the leave date late in the day**, and size the tenant schedule so the block lands within the approved interval; the interval includes the schedule ([Book 03, Chapter 08](../b03-hr-identity/08-joiner-mover-leaver.md#triggers-and-schedule)).
3. **Coordinate the two writers.** The pipeline sends `active` false no later than the leaver workflow's first run, so a later re-send can't undo the disable ([pipeline guide, sequences](hcm-entra-implementation.md#the-sequences)).
4. **Build the emergency path.** Out-of-band block at once, then the on-demand workflow running the same sequence, never a shorter one; on-demand runs are a change, behind PIM approval ([Book 03, Chapter 08](../b03-hr-identity/08-joiner-mover-leaver.md#emergency-termination)).
5. **Catch late separations.** A new workflow on the time-based trigger has no automatic catch-up: give it a **Within** range that covers HR's normal delay, such as seven days. A separation entered later than that range (or than three days, in a workflow created before Microsoft's change) misses the scheduled trigger; report them and run them on demand ([Book 03, Chapter 08](../b03-hr-identity/08-joiner-mover-leaver.md#triggers-and-schedule)).
6. **Verify the block by reading it back.** A disabled account with unrevoked sessions, or a failed card revocation, is an incident. Privileged leavers need their own verified path, because the disable task doesn't support users with role assignments ([Appendix A, Partial leavers](../b03-hr-identity/appendix-a-lifecycle-rules.md#partial-leavers)).
7. **Dispose last, under the disposition rule.** Retire or wipe devices before deleting the user; for synced users the delete happens in AD ([Book 03, Chapter 08](../b03-hr-identity/08-joiner-mover-leaver.md#deletion)).
8. **Reach the other tracks.** The leaver hands sponsored service accounts and agents to the non-person track ([non-person guide, Step 6](non-person-identity-implementation.md#step-6-run-the-lifecycle); [Book 03, Chapter 08](../b03-hr-identity/08-joiner-mover-leaver.md#one-leaver-reaches-four-tracks)).
9. **Run the acceptance rows**: separation, leave without pay, cancelled separation, conversion ([Book 03, Appendix C](../b03-hr-identity/appendix-c-acceptance-and-cutover.md#acceptance)).

<!-- pair:begin fig-learn-custom-task-launch-wait (generated by scripts/portal_script_pairs.py from data/portal-script-pairs.yml) -->

::: {.panel-tabset group="portal-script"}

#### Portal

![The Launch and wait choice that holds the leaver until the Intune and card revocation steps report back. Image: Microsoft Learn, [Workflow Extensibility](https://learn.microsoft.com/entra/id-governance/lifecycle-workflow-extensibility), CC BY 4.0.](../../images/learn/entra-id-governance-lifecycle-workflow-extensibility/custom-task-launch-wait.png){#fig-learn-custom-task-launch-wait fig-alt="Screenshot of custom task launch and wait task choice. Page title Create a custom extension; tabs Basics, Task behavior (selected), Details, Review + create. Lifecycle Workflow task behavior: choose how the workflow behaves when the Logic App runs. Behavior: Launch and continue (consider the task completed when the Logic App was launched) or Launch and wait (consider the task in progress until the Logic App responds), the latter selected; Wait time (minutes) 30. The Launch and wait option and wait time are outlined in red. Response authorization: System-assigned managed identity (Default) selected; other options No authorization and Existing application. Buttons Review + create (disabled), Previous, Next: Details."}

#### Bash

*Related script.* The kit compares the deployed extension's callback settings, the launch-and-wait behavior, with its registry.

```bash
python tools/lcwext.py check-extension config/integrations.json --name cms-revocation tests/fixtures/extension-get.json
python tools/lcwext.py check-workflow config/integrations.json --name cms-revocation --extension-id c1d2e3f4-a5b6-4c7d-8e9f-0a1b2c3d4e01 tests/fixtures/workflow-get-leaver.json
```

![What it prints, run on the kit's fixtures](../b19-developer-workbook/captures/05-10.png){.lightbox fig-alt="Terminal window showing python tools/lcwext.py check-extension config/integrations.json --name cms-re… and what it printed"}

From Lab 1 of [Chapter 05 — Lifecycle Workflows Custom Extensions](../b19-developer-workbook/05-lifecycle-workflows-custom-extensions.md), run on the kit's fixtures ([the same output as text](https://github.com/WhalerMike/modernization-workbook/blob/main/data/kit-captures/adm/05-10.txt)); the lab's earlier steps come first.

**Evidence this step supports:** NIST SP 800-53 Rev. 5 AC-2, AC-2(3); FedRAMP 20x KSIs KSI-IAM-AAM (step `R-LCW-1` in [requirements.json](https://github.com/WhalerMike/modernization-workbook/blob/main/examples/drift-pipeline/deploy/requirements.json)).

:::

<!-- pair:end -->

**Federal requirements and evidence.**

| Requirement | KSI | What the ISSO keeps |
|---|---|---|
| PS-4 (personnel termination): access disabled within the organization-defined period, authenticators revoked; AC-2(3) (disable accounts); both Moderate[^hri-nist-mod] | KSI-IAM-ELP (PS-4); KSI-IAM-AAM (AC-2(3)); KSI-IAM-JIT, KSI-IAM-SUS (both) | Separation-to-block and separation-to-revocation intervals per leaver; the workflow run, the Intune action records, the card system's revocation record and the CRL that published it ([Book 03, Chapter 09](../b03-hr-identity/09-credentials-and-certificates.md#what-the-evidence-must-show)) |
| PS-7 for contractors | KSI-SCR-MON | End-date-to-block intervals |
| FIPS 201-3: a card that can't be collected is terminated within 18 hours of notification ([Book 03, Chapter 09](../b03-hr-identity/09-credentials-and-certificates.md#the-canonical-leaver-sequence)) | None | The notice timestamp and the revocation timestamp |
| AC-2(13) (disable accounts for high-risk individuals), Moderate[^hri-nist-mod] | KSI-IAM-AAM, KSI-IAM-SUS | The emergency path's runs, logged as changes, with the out-of-band actions |

: Gate 6 requirements and evidence {.striped .hover}

**GCC availability.** Lifecycle Workflows and PIM: commercial service in GCC. Custom task extensions have no row of their own. A GCC tenant is a commercial Entra tenant that operates with the Azure public cloud,[^hri-gov-identity] so the Logic App for a GCC tenant's extension most likely sits in a commercial Azure subscription linked to that tenant *(inference; see [What couldn't be verified](#what-couldnt-be-verified))*.

**Interim path.** Until the custom task extensions exist, the leaver runs its built-in tasks and a leaver checklist with a named owner per row covers the card, the devices and the other tracks; the separation-to-revocation interval measures how long it takes ([Book 03, Chapter 08](../b03-hr-identity/08-joiner-mover-leaver.md#one-leaver-reaches-four-tracks)).

::: {.callout-important}
## Validate (G6 Separation)
- **VK-HR-05** reports users whose leave date is in the past with no processing record: the late separations step 5 must have run on demand. **VK-HR-06** confirms execution limits on the leaver workflows.
- The leaver runs for a full pay-period cycle on the covered population: zero missed leavers, separation-to-block within the approved threshold, and every exception closed through an alternate path ([Book 03, Chapter 12](../b03-hr-identity/12-execution-plan.md#phase-4-lifecycle-automation-and-attribute-derived-access)).
- Gate owner: security, which owns the leaver path end to end.
:::

<!-- labs:begin try-g6 (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-tip}
## Try it: G6 Separation
- **On a laptop, no tenant:** [Chapter 06, Lab 1](../../project-plans/developer-workbooks/hr-driven-identity/06-separation-timing.md#lab-1-fixtures-no-tenant) of *Separation Timing from the Logs*
- **In test tenant:** [Chapter 06, Lab 2](../../project-plans/developer-workbooks/hr-driven-identity/06-separation-timing.md#lab-2-test-tenant)
- **As training:** [Module 6: Time separations from the logs](../../training/hr-driven-identity/06-separation-timing.md), with a knowledge check
:::

<!-- labs:end -->

**Rollback.** A cancelled separation re-enables from the corrected record, with evidence; manually granted access comes back only by request and review ([Appendix A](../b03-hr-identity/appendix-a-lifecycle-rules.md#rescinded-offers-and-cancellations)). A deleted cloud user can be restored for 30 days ([Book 03, Chapter 08](../b03-hr-identity/08-joiner-mover-leaver.md#deletion)).

## Step 7: Keep the record true and file the evidence {#step-7-keep-the-record-true-and-file-the-evidence}

Attribute drift is ADM Gate 9's. This gate adds the lifecycle classes, the metrics and the evidence file.

**Prerequisites.** Gates 1 to 6 on the pilot. Logs leaving Entra ID.

**Steps.**

1. **Run the lifecycle drift classes**: missing identity, stale access, orphan account, unauthorized write (Gate 1's queries), credential drift and contractor credential drift ([Book 03, Chapter 11](../b03-hr-identity/11-drift-metrics-and-evidence.md#drift-between-hr-and-the-directory)). Send findings to the same queue as [ADM Gate 9](attribute-driven-migration-implementation.md#gate-9-keep-the-attributes-true).
2. **Fix at the source.** Each finding goes to the owner of the fact and comes back through the pipeline, never as a directory edit ([identity maintenance explainer](../explainers/identity-maintenance.md#the-fixes-that-still-happen)).
3. **Report the six metrics** on the continuous monitoring cadence, with thresholds the agency sets ([Book 03, Chapter 11](../b03-hr-identity/11-drift-metrics-and-evidence.md#the-measured-lifecycle)).
4. **Prove the sole source, then close the ticket path.** Seven days of provisioning logs against the directory audit log, per population ([Book 03, Appendix C](../b03-hr-identity/appendix-c-acceptance-and-cutover.md#proving-hr-is-the-sole-source)).
5. **Keep the evidence outside the directory**, for the records schedule's period, because the account is disposed of and the evidence has to outlive it ([Book 03, Chapter 11](../b03-hr-identity/11-drift-metrics-and-evidence.md#the-evidence-each-event-leaves)).

**Federal requirements and evidence.**

| Requirement | KSI | What the ISSO keeps |
|---|---|---|
| CA-7 (continuous monitoring: system-level metrics), Moderate[^hri-nist-mod] | KSI-MLA-EVC | The six metrics per reporting period, with thresholds |
| AU-6 and AU-11 (review and retention of audit records), SI-12 | KSI-MLA-RVL (AU-6); KSI-MLA-OSM (AU-11); none lists SI-12 | The log export configuration; findings with closure at the source; retention set to the records schedule |
| BOD 25-01 continuous reporting ([Book 02, Appendix A](../b02-identity/appendix-a-federal-requirements-crosswalk.md#cisa-bod-25-01-and-the-scuba-baselines)) | None | ScubaGear results for the identity policies in Gates 4 and 5 |

: Gate 7 requirements and evidence {.striped .hover}

**GCC availability.** Basic and advanced security and usage reports, and SIEM connectivity: commercial service in GCC.[^hri-gov-identity]

**Interim path.** Before the SIEM takes identity logs, route them to a storage account from day one; logs that expired before export can't be recovered ([Book 03, Chapter 11](../b03-hr-identity/11-drift-metrics-and-evidence.md#the-evidence-each-event-leaves)).

::: {.callout-important}
## Validate (G7 Drift and evidence)
- On the drift cadence: **VK-HR-01** and **VK-HR-04** (uncorrelated accounts and duplicate keys), **VK-HR-03** (counts against HR), **VK-HR-07** (fill and value rules) and **VK-DG-05** (membership change over the threshold), with the [HCM correlation tool](https://github.com/WhalerMike/modernization-workbook/tree/main/examples/hcm-entra#correlate-hr-with-the-directories) for record-by-record drift.
- No kit check reads credential drift or the metrics. The evidence is the card system and Intune reports joined on the person, and the metrics report.
- Gate owner: the CISO. Recurring.
:::

<!-- labs:begin try-g7 (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-tip}
## Try it: G7 Drift and evidence
- **On a laptop, no tenant:** [Chapter 07, Lab 1](../../project-plans/developer-workbooks/hr-driven-identity/07-lifecycle-drift-and-evidence.md#lab-1-fixtures-no-tenant) of *Lifecycle Drift, Metrics and Evidence*
- **In test tenant:** [Chapter 07, Lab 2](../../project-plans/developer-workbooks/hr-driven-identity/07-lifecycle-drift-and-evidence.md#lab-2-test-tenant)
- **As training:** [Module 7: Find lifecycle drift and file the evidence](../../training/hr-driven-identity/07-drift-and-evidence.md), with a knowledge check
:::

<!-- labs:end -->

**Rollback.** None. This is the standing loop.

## Control states, change safety and assessment mapping {#hrd-control-states}

The blocks below follow [Book 00, Appendix D](../b00-orientation/appendix-d-control-states-and-evidence.md) and point back to the gates that already do the work.

**Control states.** <!-- Book 00, Appendix D: Designed, Configured, Enforced, Evidenced, Operated -->

| State | This page | Evidence |
|---|---|---|
| Designed | [Prerequisites](#prerequisites) (Book 03's Phase 1 decisions); [G1 Writers](#step-1-name-one-writer-for-every-state-and-attribute); [G2 Sources](#step-2-bring-in-employees-and-contractors-from-their-sources) | The signed register with its lifecycle rows; the source decisions and authority-per-fact table |
| Configured | [G3](#step-3-make-joiners-ready-on-day-one) and [G6](#step-6-time-separations-and-deprovisioning) workflows; [G4](#step-4-assign-access-from-attributes-and-review-what-a-move-leaves) assignment policies; [G5](#step-5-bind-credentials-to-hr-events) CBA trust store and bindings | Workflow definitions and versions; assignment policy exports; the CBA configuration export |
| Enforced | Workflows scheduled for the covered population with execution limits; other write paths removed (G1); phishing-resistant strength required (G5) | The schedule and execution-limit settings; the delegation export with the removed paths; the authentication strength policy |
| Evidenced | Each gate's **Validate**, and the acceptance rows of [Book 03, Appendix C](../b03-hr-identity/appendix-c-acceptance-and-cutover.md#acceptance) | Kit runs (VK-HR, VK-DG-05, VK-PIV-01); workflow run history; separation-to-block intervals |
| Operated | [G7 Drift and evidence](#step-7-keep-the-record-true-and-file-the-evidence) | Drift findings closed at the source; the six metrics on the ConMon cadence; the log export configuration |

A finding this page addresses is ready for closure when every applicable state has evidence; the authorizing official or assessor decides.

**How-template coverage.**

| Subsection | Where this guide covers it |
|---|---|
| Prerequisites | [Prerequisites](#prerequisites) and each gate's own; government-cloud availability in each gate |
| Pilot | Each gate runs first on the pilot population: G1's audit queries over the pilot, G3's first hire cohort, G5's pilot card holders, G7's "Gates 1 to 6 on the pilot" |
| Report-only or audit phase | The pipeline's shadow mode before Gate 3 of the Identity Lifecycle plan ([pipeline guide](hcm-entra-implementation.md#build-phases-mapped-to-book-03)); execution limits that quarantine an anomalous run (G3, G4); a reorganization rehearsed as a mass mover (G4) |
| Enforcement | Population by population, as each gate's Validate passes; the ticket path closed only after the sole-source proof (G7) |
| Rollback | [Rollback](#rollback) |
| Exclusions | Privileged users take their own verified leaver path (G6); privileged roles stay out of attribute rules (G4); emergency access accounts are cloud-only and outside the HR feed, and stay excluded from any Conditional Access policy that G5's authentication strength adds ([privileged access guide, G2](privileged-access-implementation.md#step-2-build-and-test-emergency-access-first)) |
| Telemetry | Audit, sign-in and provisioning logs routed out of Entra ID before the first gate; workflow run history; CRL download time and size (G5) |
| Evidence | [Evidence](#evidence) and its checklist |
| Day-two ownership | Gate owners in each Validate; security owns the leaver path end to end (G6); fact owners close drift at the source (G7) |

: Where each How-template subsection is covered {.striped .hover}

**Change safety**

| Ring | Scope | Exit criteria |
|---|---|---|
| 0 | Test users in a non-production tenant (each chapter's Lab 2 in [the developer workbook](../../project-plans/developer-workbooks/hr-driven-identity/index.md)) | Each workflow and policy behaves as its file says |
| 1 | The pilot population | The gate's Validate passes; for G6, a full pay-period cycle with zero missed leavers |
| 2 | Further populations, one at a time | The same Validate per population; drift findings for it closed at the source |
| 3 | Every population HR or the contractor source masters | The sole-source proof per population (G7); the ticket path closed |

- **Emergency access:** the emergency accounts sit outside the HR feed and every workflow scope, and are excluded from any policy that requires the phishing-resistant strength; the exclusion is tested in the [privileged access guide's G2](privileged-access-implementation.md#step-2-build-and-test-emergency-access-first) *(the workbook's recommendation, [WD-150](../../about/decision-register.md#wd-150), so there is a way in when sign-in fails)*.
- **Change window:** workflow, policy and CBA changes go through the change record; on-demand runs are a change behind PIM approval and a second person (G6, [Dangers](#dangers)).
- **Backout triggers:** an execution limit tripped by a normal week, a missed leaver, a separation-to-block interval past the approved threshold, or a CRL download failure, each set in the change record before the population moves *(the workbook's recommendation, [WD-150](../../about/decision-register.md#wd-150), so each change has a way back when something fails)*.
- **Post-change validation:** the gate's **Validate** after each population, and VK-HR-05 for late separations.

::: {.callout-note appearance="simple"}
## Assessment mapping {#hrd-assessment-mapping}
- **Microsoft Zero Trust pillar:** Identity
- **CISA ZTMM pillar:** Identity
- **Depends on:** the attribute foundation ([ADM implementation guide](attribute-driven-migration-implementation.md)); the HR feed ([pipeline guide](hcm-entra-implementation.md)); Devices for the leaver's retire or wipe ([Intune track guide](intune-track-implementation.md)); PKI for the issuing CAs and CRLs ([Book 07](../b07-pki/index.md)); privileged access for PIM eligibility through packages ([privileged access guide](privileged-access-implementation.md))
- **Attack chain interrupted:** Initial Access and Persistence (a leaver's or expired contractor's valid account blocked and its credential revoked on time), Privilege Escalation (residual access after a move reviewed and removed)
:::

## Dangers and how to avoid them {#dangers}

| Danger | What goes wrong | Mitigation |
|---|---|---|
| **`memberOf` in an assignment rule** | From November 3, 2026, the policy is quarantined and stops adding and removing assignments[^hri-auto] | Learn's read-only scan; rebuild on coded slots (Gate 4) |
| **Overlapping automatic policies** | A user in two policies, or moving between them, can lose access[^hri-auto] | One automatic policy per package |
| **On-demand runs** | They ignore scope and execution limits ([Book 03, Chapter 08](../b03-hr-identity/08-joiner-mover-leaver.md#guardrails-at-agency-scale)) | PIM approval, a second person, logged as a change |
| **Late HR entry** | Past the trigger's range, the scheduled workflow skips the user; new workflows have no automatic three-day catch-up | VK-HR-05; on-demand catch-up; HR timeliness as a control |
| **Two writers of account state** | A late `active` true undoes the workflow's disable | Gate 1's register; the pipeline sends false first |
| **The pass that never arrives** | The TAP task fails for a user with existing methods, sign-ins or role assignments[^hri-tap-task] | A separate rehire path; the help desk procedure as backstop |
| **Unreachable CRL** | CBA fails for every certificate from that CA[^hri-crl] | Highly available HTTP endpoints; monitor download time and size |
| **Deleting before retiring devices** | Device certificates stay valid on hardware not recovered ([Book 03, Chapter 09](../b03-hr-identity/09-credentials-and-certificates.md#device-certificates-intune-and-microsoft-cloud-pki)) | Dispose last; delete in a separate workflow |
| **Trusted contractor end dates** | A spreadsheet's end date nobody updates keeps access alive | The middleware's earliest-end rule; sponsor review with remove-on-no-response |
| **The workflow ceiling** | Learn gives 50 and 100 on two pages[^hri-lic][^hri-limits] | Budget to 50 |

: Dangers in HR-driven identity {.striped .hover}

## Evidence {#evidence}

Each gate's table names what the ISSO keeps. Together they make one file per population:

- the register with its lifecycle rows, the scope filter and the audit queries (G1);
- the source decisions, the authority-per-fact table, the reconciliation reports and the privacy determinations (G2);
- workflow definitions, versions and exported run history; the TAP policy (G3, G6);
- assignment policy exports, review results and transfer-to-review intervals (G4);
- the CBA configuration, CRL measurements and card-system records joined to events (G5);
- separation-to-block and separation-to-revocation intervals, exceptions and their closure (G6);
- drift findings with closure at the source, the six metrics and the sole-source proof (G7).

Book 03's [control support table](../b03-hr-identity/11-drift-metrics-and-evidence.md#control-support-nist-sp-800-53-rev.-5) says what each control still needs from the agency, and the companion guide's [federal requirements](attribute-driven-migration.md#federal-requirements) map the evidence across the four tracks. File every kit run with its date, tenant and check version.

**Evidence checklist**

- [ ] **Configuration:** the register, workflow definitions and versions, assignment policy exports, the TAP policy and the CBA configuration export, in the evidence store
- [ ] **Operational:** exported workflow run history, provisioning and audit logs, drift findings and the six metrics, kept for the records schedule's period
- [ ] **Test:** each gate's **Validate** result and Book 03's acceptance rows, with expected and observed outcome, date and tester
- [ ] **Exception:** late separations run on demand, contractors on the exception path, time-boxed CRL exemptions and privileged leavers' alternate path, each with its approver and end date
- [ ] **Assessor-ready artifact:** one evidence file per population, as listed above, with ScubaGear results for the Gate 4 and 5 identity policies, traceable to the four above

## Rollback

| Gate | Rollback |
|---|---|
| G1 Writers | A signed register change; a removed permission restored by recorded change with an end date |
| G2 Sources | Pause the contractor app; contractors back on the exception path |
| G3 Joiners | Disable the workflow's schedule; interim path |
| G4 Access and movers | Remove the automatic policy; keep the dynamic group until the package runs clean |
| G5 Credentials | Required affinity back; time-boxed CRL exemption; bindings restored from the card system |
| G6 Separation | Re-derive from the corrected record; restore within 30 days |
| G7 Drift | Standing loop: fix at the source |

: Rollback by gate {.striped .hover}

## Checklist

- [ ] Lifecycle rows in the writer register; scope filter versioned; other write paths removed; audit queries saved (G1)
- [ ] Employee feed reading by published date; contractor source named, its leaver shipped first, sponsors recertified with remove-on-no-response (G2)
- [ ] Few workflows scoped by code, execution limits set, budget held to 50; TAP bridge; day-one readiness measured (G3)
- [ ] Department packages by automatic assignment; no `memberOf`; manager approval with fallback; residual review after a move (G4)
- [ ] CBA with a CRL for every issuing CA, sized to the cloud's limits; phishing-resistant strength; issuance and revocation from events (G5)
- [ ] Leaver blocks first, reconciles, disposes last; emergency and late-separation paths; a pay-period cycle with zero missed leavers (G6)
- [ ] Lifecycle drift classes in the queue; six metrics reported; sole-source proof; logs kept outside the directory (G7)

## What couldn't be verified {#what-couldnt-be-verified}

- **The workflow ceiling.** Learn's licensing page says 50 workflows; its service limits page says 100. The validation kit's own ceiling is 100; the guide budgets to 50 until Microsoft reconciles the two pages.
- **Where a GCC tenant's custom task extension can run.** No Learn page says which subscription the Logic App must sit in. The guide's reading, a commercial subscription linked to the tenant, is an inference from the GCC service description.
- **A separate GCC table.** Learn publishes none; GCC availability here follows from GCC using the commercial Entra service, except Entra ID Governance, which Learn names for GCC directly.
- **The writer of `certificateUserIds` after AD**, for cloud-mastered users ([ADM Gate 6](attribute-driven-migration-implementation.md#gate-6-piv-binding)).
- **The card system's event interface and the contractor PIV path**, pending proof ([Book 03, Chapter 12](../b03-hr-identity/12-execution-plan.md#open-verification-register)).
- **NIST control text.** Today's check confirmed that each control cited is in the Moderate baseline; the control text relies on Book 03's log.
- **Tenant behavior.** Nothing in this guide was run in a tenant; the kit checks are fixture-tested.

## Back to the books

[Book 03](../b03-hr-identity/index.md) · [Building Book 03's HR Pipeline](hcm-entra-implementation.md) · [Attribute-Driven Migration: An Implementation Guide](attribute-driven-migration-implementation.md) · [Attribute-Driven Migration guide](attribute-driven-migration.md#four-tracks) · [Identity Lifecycle & Provisioning plan](../../project-plans/identity-lifecycle.md) · [Contractors as Oracle Contingent Workers](../../evaluations/oracle-contingent-worker-contractor-source.md) · [Identity maintenance](../explainers/identity-maintenance.md) · [Book 04, Chapter 09](../b04-access/09-access-governance.md) · [Book 02, Appendix A](../b02-identity/appendix-a-federal-requirements-crosswalk.md) · [Non-person identity guide](non-person-identity-implementation.md) · [Building HR-Driven Identity](../../project-plans/developer-workbooks/hr-driven-identity/index.md) (the developer workbook)

<!-- revisions:start: generated by scripts/generate_revisions.py from data/editions.yml; edit those, not this section -->

## Version and revision history {#version-history}

**Version 2.5**, in [edition 2026.12.4](../../about/archive.md#edition-2026-12-4) (December 10, 2026). Every edition is kept on the [Archive](../../about/archive.md) page; every change between editions is in the [commit history](https://github.com/WhalerMike/modernization-workbook/commits/main/docs/books/guides/hr-driven-identity-implementation.md).

| Version | Edition | Date | Changes |
|---|---|---|---|
| 2.5 | [2026.12.4](../../about/archive.md#edition-2026-12-4) | 2026-12-10 | Record edition 2026.12.3: ZTA and Book 11 decks re-recorded, zta-results -Detail ([#1004](https://github.com/WhalerMike/modernization-workbook/pull/1004)) |
| 2.4 | [2026.12.3](../../about/archive.md#edition-2026-12-3) | 2026-12-10 | Record edition 2026.12.2: the 8 re-recorded decks ([#988](https://github.com/WhalerMike/modernization-workbook/pull/988)) |
| 2.3 | [2026.12.2](../../about/archive.md#edition-2026-12-2) | 2026-12-06 | Record edition 2026.12.1: every deck with a video, and the narration audio on a companion Release ([#986](https://github.com/WhalerMike/modernization-workbook/pull/986)) |
| 2.2 | [2026.12.1](../../about/archive.md#edition-2026-12-1) | 2026-12-06 | Record edition 2026.12: 42 re-recorded decks, every published deck and the Word editions ([#983](https://github.com/WhalerMike/modernization-workbook/pull/983)) |
| 2.1 | [2026.12](../../about/archive.md#edition-2026-12) | 2026-12-05 | Record Release 2.0 (edition 2026.11.5, the baseline) ([#494](https://github.com/WhalerMike/modernization-workbook/pull/494)); Provider notices: AWS plan wording in the kit; labs box wording in the guides ([#538](https://github.com/WhalerMike/modernization-workbook/pull/538)); ZTA closure, Phase 4: implementation guides carry control states, change safety and evidence ([#571](https://github.com/WhalerMike/modernization-workbook/pull/571)); Decisions of November 11, 2026: record and apply ([#584](https://github.com/WhalerMike/modernization-workbook/pull/584)); GCC Moderate only: remove GCC High and DoD (guides-training) ([#617](https://github.com/WhalerMike/modernization-workbook/pull/617)); Commercial Azure and PIV only: remove Azure Government and CAC (rest) ([#625](https://github.com/WhalerMike/modernization-workbook/pull/625)); Approve all waiting pages (Nov 18) and the accepted decisions ([#653](https://github.com/WhalerMike/modernization-workbook/pull/653)); Guides: reuse existing diagrams (14 guides) ([#698](https://github.com/WhalerMike/modernization-workbook/pull/698)); and 9 more ([all changes](https://github.com/WhalerMike/modernization-workbook/compare/edition-2026.11.5...edition-2026.12)) |
| 2.0 | [2026.11.5](../../about/archive.md#edition-2026-11-5) | 2026-11-08 | Release 2.0, the baseline: checked against every other book; Draft becomes Baseline; Edition 2026.11.4: record the edition and point deck links at it ([#362](https://github.com/WhalerMike/modernization-workbook/pull/362)); Review gate ignores the edition tag in deck links; four decks build again ([#363](https://github.com/WhalerMike/modernization-workbook/pull/363)); Fix confirmed crosswalk errors in guides and explainers ([#406](https://github.com/WhalerMike/modernization-workbook/pull/406)); Guides and explainers: fix inconsistency findings (Oracle platform, Wave 2 count, emergency class, name change, contractor source) ([#442](https://github.com/WhalerMike/modernization-workbook/pull/442)); Decisions pass: guides, reference and training ([#455](https://github.com/WhalerMike/modernization-workbook/pull/455)); Approve 116 gated pages (Nov 7); fix RMF map stale-review test ([#457](https://github.com/WhalerMike/modernization-workbook/pull/457)); Consistency read D: Books 15-19, guides, non-book pages ([#483](https://github.com/WhalerMike/modernization-workbook/pull/483)) |
| 1.4 | [2026.11.4](../../about/archive.md#edition-2026-11-4) | 2026-11-05 | Approve ten pages on Mike's word, and drop two names from the briefs ([#360](https://github.com/WhalerMike/modernization-workbook/pull/360)) |
| 1.3 | [2026.11.3](../../about/archive.md#edition-2026-11-3) | 2026-11-05 | Review gate: Mike's approval of the 15 implementation guides gated on November 3 ([#348](https://github.com/WhalerMike/modernization-workbook/pull/348)) |
| 1.2 | [2026.11.2](../../about/archive.md#edition-2026-11-2) | 2026-11-02 | Labs: one page that lists every lab, and "Try it" links in the guides ([#290](https://github.com/WhalerMike/modernization-workbook/pull/290)); HR-Driven Identity: federal requirements and KSIs for every scripted step ([#304](https://github.com/WhalerMike/modernization-workbook/pull/304)) |
| 1.1 | [2026.11.1](../../about/archive.md#edition-2026-11-1) | 2026-11-01 | Edition 2026.11: record the edition, and publish the four gate-level decks and videos ([#282](https://github.com/WhalerMike/modernization-workbook/pull/282)) |
| 1.0 | [2026.11](../../about/archive.md#edition-2026-11) | 2026-11-01 | HR-Driven Identity: An Implementation Guide (draft) ([#272](https://github.com/WhalerMike/modernization-workbook/pull/272)); Building HR-Driven Identity: a developer workbook with labs ([#276](https://github.com/WhalerMike/modernization-workbook/pull/276)); Gate-level deck series for HR-Driven Identity and Ticket-to-Machine (sources) ([#280](https://github.com/WhalerMike/modernization-workbook/pull/280)) |

: Versions of this guide, newest first {.striped .hover}

<!-- revisions:end -->

[^hri-feat]: Microsoft Learn, "Microsoft Entra feature availability" (Entra ID Governance available in GCC), <https://learn.microsoft.com/entra/identity/authentication/feature-availability> (read November 1, 2026).
[^hri-gov-identity]: Microsoft Learn, "Office 365 GCC" service description, customer support ("Office 365 GCC operates in conjunction with Azure Public Cloud"), <https://learn.microsoft.com/office365/servicedescriptions/office-365-platform-service-description/office-365-us-government/gcc> (read November 15, 2026).
[^hri-lic]: Microsoft Learn, "Microsoft Entra ID Governance licensing fundamentals" (API-driven provisioning from P1; entitlement management, access reviews and Lifecycle Workflows need ID Governance for member users, some capabilities under P2; Lifecycle Workflows up to 50 workflows and 100 custom task extensions), <https://learn.microsoft.com/entra/id-governance/licensing-fundamentals> (read November 1, 2026).
[^hri-limits]: Microsoft Learn, "Microsoft Entra ID Governance service limits," Lifecycle Workflows (100 workflows, 25 tasks per workflow, 100 custom task extensions, schedule 1 to 24 hours, 10 users per on-demand selection, custom task extension timeout 30 minutes to 3 hours, 5 administrative scopes per workflow) and Entitlement Management (15,000 assignments per automatic assignment policy), <https://learn.microsoft.com/entra/id-governance/governance-service-limits> (read November 1, 2026).
[^hri-auto]: Microsoft Learn, "Configure an automatic assignment policy for an access package in entitlement management" (rule on supported and extension attributes; assignments added and removed automatically; one policy per package unless scopes never overlap; hidden dynamic group per policy; grace period after leaving scope; at most 15,000 identities; ID Governance or Entra Suite; Identity Governance Administrator, not catalog owners or access package managers; `memberOf` policies quarantined from November 3, 2026, with a read-only scan), <https://learn.microsoft.com/entra/id-governance/entitlement-management-access-package-auto-assignment-policy> (read November 1, 2026).
[^hri-ar-ap]: Microsoft Learn, "Create an access review of an access package in entitlement management" (frequency annually, bi-annually, quarterly or monthly; Manager as reviewer with a fallback; if reviewers don't respond: no change, remove access or take recommendations; ID Governance licenses), <https://learn.microsoft.com/entra/id-governance/entitlement-management-access-reviews-create> (read November 1, 2026).
[^hri-tap-task]: Microsoft Learn, "Lifecycle Workflow built-in tasks," "Generate Temporary Access Pass and send via email to user's manager" (hire date as the pass's start time; manager and manager's mail required; TAP policy enabled; the user must have no other authentication methods, sign-ins or Entra role assignments), <https://learn.microsoft.com/entra/id-governance/lifecycle-workflow-tasks> (read November 1, 2026).
[^hri-tap]: Microsoft Learn, "Configure Temporary Access Pass to register passwordless authentication methods," "Enable the Temporary Access Pass policy" (lifetime 10 minutes to 43,200 minutes; one-time use enforceable for the tenant), <https://learn.microsoft.com/entra/identity/authentication/howto-authentication-temporary-access-pass> (read November 1, 2026).
[^hri-lcw-time]: Microsoft Learn, "How to synchronize attributes for Lifecycle workflows," "Importance of time" (hire time early in the day, leave time late; the tenant schedule, default 3 hours, can delay a run; 24-hour maximum TAP lifetime for new hires), <https://learn.microsoft.com/entra/id-governance/how-to-lifecycle-workflow-sync-attributes> (read November 1, 2026).
[^hri-lcw-api]: Microsoft Learn, "Overview of Lifecycle Workflows APIs" (workflow versions instead of in-place updates; one tenant-wide schedule, default every three hours, settable from 1 to 24 hours), <https://learn.microsoft.com/graph/api/resources/identitygovernance-lifecycleworkflows-overview?view=graph-rest-1.0> (read November 1, 2026).
[^hri-lcw-ext]: Microsoft Learn, "Lifecycle Workflows custom task extension" (custom task extensions call Azure Logic Apps; a consumption Logic App; Logic App Contributor, Contributor or Owner, not Logic App Operator; launch and wait fails when no response arrives in the configured time; response authorized by the system-assigned managed identity by default), <https://learn.microsoft.com/entra/id-governance/lifecycle-workflow-extensibility> (read November 1, 2026).
[^hri-crl]: Microsoft Learn, "Microsoft Entra certificate-based authentication Certificate Revocation List (CRL)" (no CRL configured, no revocation check; one CRL endpoint, HTTP recommended; interactive limit 20 MB public, 10-second download; service limit 65 MB public; CBA fails if a configured CRL can't be downloaded; Authentication Policy Administrator configures CRLs), <https://learn.microsoft.com/entra/identity/authentication/concept-certificate-based-authentication-certificate-revocation-list> (read November 1, 2026).
[^hri-au-dyn]: Microsoft Learn, "Manage users or devices for an administrative unit with rules for dynamic membership groups," Prerequisites ("Global Azure cloud"), <https://learn.microsoft.com/entra/identity/role-based-access-control/admin-units-members-dynamic> (read November 1, 2026).
[^hri-m2209]: Office of Management and Budget, M-22-09, *Moving the U.S. Government Toward Zero Trust Cybersecurity Principles*, January 26, 2022, section A, Identity (actions: centralized identity management; phishing-resistant MFA for agency staff, contractors and partners; enterprise identity systems draw on human resources, contract management and personnel security systems), pages 5 and 6, <https://www.whitehouse.gov/wp-content/uploads/2022/01/M-22-09.pdf> (read November 1, 2026).
[^hri-bod]: Cybersecurity and Infrastructure Security Agency, "BOD 25-01: Implementing Secure Practices for Cloud Services Required Configurations," Microsoft Entra ID policies MS.AAD.3.1v1, MS.AAD.3.6v1 and MS.AAD.7.5v1, <https://www.cisa.gov/resources-tools/services/bod-25-01-implementing-secure-practices-cloud-services-required-configurations> (read November 1, 2026).
[^hri-nist-mod]: National Institute of Standards and Technology, SP 800-53B Moderate baseline, OSCAL profile (AC-2, AC-2(1), AC-2(3), AC-2(13), AC-5, AC-6, AU-6, AU-11, CA-7, IA-2(12), IA-4, IA-4(4), IA-5(2), PS-4, PS-5, PS-7 and SI-12 all included), <https://github.com/usnistgov/oscal-content/blob/main/nist.gov/SP800-53/rev5/json/NIST_SP-800-53_rev5_MODERATE-baseline_profile.json> (read November 1, 2026). Control text: SP 800-53 Rev. 5, <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>, as checked for [Book 03, Chapter 11](../b03-hr-identity/11-drift-metrics-and-evidence.md#control-support-nist-sp-800-53-rev.-5).
[^hri-ksi]: FedRAMP, "Key Security Indicators," *FedRAMP Consolidated Rules for 2026*, indicator titles and "Related SP 800-53 Controls," including the mapping updates of October 13, 2026, <https://www.fedramp.gov/2026/reference/key-security-indicators/> (read November 2, 2026; the indicator IDs are carried from Book 13, Appendix A and Book 14, Chapter 03).
[^hri-ksi-sa9]: SA-9 in the Moderate baseline, with KSI-SCR-MIT and KSI-SCR-MON: [Book 13, Appendix A](../b13-governance/appendix-a-requirements-mapping.md) and [Book 14, Appendix A](../b14-compliance/appendix-a-control-crosswalk.md), each carrying FedRAMP's control and indicator pages (accessed Oct 21, 2026).
