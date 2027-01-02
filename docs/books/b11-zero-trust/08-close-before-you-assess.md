---
title: "Chapter 08 — Close Before You Assess"
description: "Why the program builds the architecture a BOD 25-01 finding depends on before it runs ScubaGear and the Zero Trust Assessment as confirmation, how it routes every finding to one of three responses, and how continuous reassessment keeps every open deviation owned and dated."
doc-type: workbook-chapter
audience: [Executive, Technical, Customer]
family: b11-zero-trust
book: B11
part: How
series-order: 8
status: baseline
lifecycle: active
tiers_adopted: []
lifecycle_review: 2027-04-01
---

# Chapter 08 — Close Before You Assess

*Run the assessor before the architecture exists and you get an accurate list that never shrinks; build the architecture first and the same assessor becomes proof that it holds.*

::: {.callout-note}
## In this chapter
What ScubaGear and the Zero Trust Assessment can't do, and why "remediate deviations" collapses into re-scanning when the architecture beneath a finding is missing. The six-phase sequence that puts assessment at the fifth step, the four layers to build before it, and the three responses every finding is routed to. How continuous reassessment then keeps each open deviation owned, dated and aging, and where this argument stops.
:::

![The chapter on one page.](../../images/diagrams/b11-zero-trust/art/ch08-opening.png){#fig-ch08-opening fig-alt="Chapter overview. Close Before You Assess: A thermometer does not cure a fever. Part 1, First: Understand it. What is missing?; How will we fix it? Part 2, Then build: From the bottom up. Names and certificates; Devices we know; Old sign-in, gone; Then the rules. Part 3, Then test: Step five. Run the tools. Part 4, Keep going: Each finding. Change a setting; Or build what is missing; Or accept it, in writing. If you test first: The list is right, and it never gets shorter; You scan again, and nothing has changed. Fix it, then test it."}

Agencies met BOD 25-01's early dates: tenants were inventoried by February 21, 2025, and ScubaGear was deployed and reporting by April 25, 2025.[^c08-bod2501] Many now treat "ScubaGear is running and reporting" as the answer. It isn't one. ScubaGear measures deviation from a baseline; it doesn't close any. Neither does Microsoft's Zero Trust Assessment, which Microsoft describes as read-only.[^c08-zta-start] Both are diagnostic instruments, in the same category as a thermometer. A thermometer that reports a fever every day for a year isn't a treatment plan, and an agency that runs ScubaGear on a schedule without an architecture to close what it finds is reading the same thermometer on a loop.

The program's discipline is the reverse order: close the architectural gap first, then assess, and keep assessing afterward, because continuous reporting is itself a BOD 25-01 obligation. Run in the wrong order, both tools produce an accurate, growing list of findings and no way to act on it coherently. Run in the right order, they become what the directive intends: confirmation that a built architecture is holding, in evidence an assessor can trust.

![The program's six-phase sequence: four phases close findings, then assessment confirms and the authorizing official decides.](../../images/diagrams/b11-zero-trust/art/ch08-close-then-assess.png){#fig-ch08-close-then-assess fig-alt="Fix first and then test: testing is step five and not step one. Build what the fix needs: step 1, understand what is missing and why; step 2, design how to close each gap; step 3, build it and put it in place; step 4, assign an owner and a date for each item, including risk acceptances. Then check and decide: step 5, test, when ScubaGear and the Zero Trust Assessment confirm what you built; step 6, authorize, when the authorizing official decides on evidence. Keep testing: step 6 loops back to step 5. A first look helps you plan, but it is not the plan."}

## What the assessors can't do

ScubaGear and the Zero Trust Assessment both read configuration and score it, ScubaGear against SCuBA's SHALL and SHOULD policies and the Zero Trust Assessment against Microsoft's pillar-organized tests ([Chapter 05](05-two-assessment-tools.md)). The question this chapter turns on isn't which tool to run. The answer there is both, for different questions. It is what either tool is structurally able to do once it runs. Neither can:

- **Design the Conditional Access set, the legacy-authentication retirement and the device and workload identity chain** that move a tenant's identity pillar toward the Advanced stage of CISA's maturity model ([Chapter 03](03-what-the-mandates-require.md)). The Zero Trust Assessment can score the gap; it can't close it.
- **Build the naming and addressing plane** underneath the DNS records the baselines check. ScubaGear's Exchange Online baseline requires an SPF policy that fails non-approved senders for every domain and a DMARC policy at `p=reject` for every second-level domain, and ScubaGear checks the published records. Since ScubaGear 2.0.0 the SPF policy, MS.EXO.2.2v3, accepts a soft fail (`~all`) as well as a hard fail (`-all`); CISA's BOD 25-01 list has named that version since December 11, 2026, in place of MS.EXO.2.2v2, which accepted only the hard fail ([Chapter 04](04-scuba-and-bod-25-01.md)).[^c08-exo][^c08-required] It can tell you a record is missing; it can't give the agency an authoritative DNS service with an owner for every zone ([Book 08](../b08-ddi/index.md)). (The source paper said ScubaGear reports DNSSEC; none of the 2.0.0 Microsoft 365 baselines mentions DNSSEC, and neither did those of 1.8.0.[^c08-baselines])
- **Resolve a conflict between obligations.** Where TIC 3.0, Zero Trust and FedRAMP pull in different directions on a boundary ([Book 09](../b09-network/index.md), [Book 10](../b10-cloud-boundary/index.md)), both assessors report the symptoms as separate findings. Neither identifies the conflict as structural, because that isn't what a conformance check does.

BOD 25-01 asks agencies to "remediate deviations from the secure configuration baselines."[^c08-bod2501] That presumes an agency can: that there is an architecture able to absorb the fix. Where it doesn't exist yet, "remediate" collapses into "re-run the scan and file another plan-of-action line," which is compliance theater dressed as continuous monitoring.

![Repeated scanning compared with fixing and then scanning.](../../images/diagrams/b11-zero-trust/art/ch08-thermometer.png){#fig-ch08-thermometer fig-alt="A thermometer does not cure a fever, and running the scan again changes nothing. If you scan and scan again, you get the same findings and a longer list every week; after a year you have a very accurate list and nothing is fixed. If you fix and then scan, there are fewer findings because each one had an owner; after a year the scan proves it, which is what the scan is for. Saying we run ScubaGear is not the answer: how many findings did you close?"}

## Two kinds of finding

Some SCuBA deviations are one-line configuration changes an administrator can make today. Others can't be closed without architecture beneath them. Legacy authentication stays reachable because nobody has a plan to move the applications, devices and service accounts that still use it. For service accounts, the plan is the Non-Person Identity track; [*Non-Person Identity: Zero Trust, SASE and Other Clouds*](../guides/non-person-identity-zero-trust-sase.md#scorecard) scores what keeping one costs. Conditional Access gaps trace back to devices that carry no verifiable identity. Treating both kinds the same way, as "ScubaGear says fix it," is how a remediation backlog becomes permanent instead of shrinking.

The same shape appears at the authorization level. In the program's reading of the Federal Compliance series, part of its control set reduces to Microsoft 365 tenant configuration, the surface ScubaGear measures, while the rest exists as evaluable rules only because architecture was built under it: supply-chain evidence, privacy data-flow mapping, training records, incident response and continuity ([The series as a map](../b14-compliance/12-the-series-as-a-map.md)). That split is the program's reading, not a count the series publishes and not a FedRAMP figure. FedRAMP's 2026 Key Security Indicators, which apply to cloud service providers, run to 46 indicators across ten themes, and the pattern holds there too: an indicator such as automated configuration management reviewed for drift can be evidenced by conformance tooling, while supply-chain monitoring or recovery planning can't.[^c08-ksi] No amount of running ScubaGear more often produces evidence for work that hasn't been built.

::: {.callout-warning}
## A hypothetical example, not a real finding
An assessment flags `MS.AAD.1.1v1` ("Legacy authentication SHALL be blocked"). The agency scans again every month, and the finding is still there every month, because it has no owner and nobody has a plan for the applications that still use legacy authentication. Then the agency routes it through the sequence below. The finding gets an owner, the applications are inventoried and moved, the blocking policy is enforced, and the next scan confirms the change.
:::

## The sequence: architecture before assessment

The close-then-assess sequence has six phases, and it puts the assessment tools at the fifth step, not the first:

| Phase | What happens | Where the assessment tools fit |
|---|---|---|
| 1 — Understand | Identify gaps and root causes against the target control set, including the SCuBA baselines and the Zero Trust pillars | Not run as an operating loop yet. A first read-only run can inform the gap list, but running the assessor as the program here only produces an unowned findings list |
| 2 — Design | Choose the pattern that closes each gap with continuous evidence: DNS and PKI, network access control, certificate-based authentication, the Conditional Access design | Not yet |
| 3 — Implement | Run the runbooks, deploy the infrastructure, configure the integrations | Not yet |
| 4 — Govern | Put owners, plans of action and milestones, risk acceptances and a responsibility matrix around what has been built | Not yet |
| **5 — Validate** | Confirm the built architecture produces the state it was designed to produce | **ScubaGear and the Zero Trust Assessment run here, as confirmation, not discovery** |
| 6 — Authorize | The authorizing official decides on the evidence; continuous monitoring follows | Continuous ScubaGear and Zero Trust Assessment evidence feeds the authorization package and BOD 25-01 reporting |

This isn't an idiosyncratic order. NIST's Risk Management Framework runs Implement, then Assess, then Authorize, then Monitor.[^c08-sp80037] BOD 25-01 makes the same point for new tenants: the mandatory baselines are implemented, and continuous monitoring begins, before the authorizing official grants the ATO.[^c08-bod2501] (The source paper described phase 6 as submitting KSI-ready evidence to FedRAMP 20x evaluators. FedRAMP certifies the cloud service offering; an agency's own Microsoft 365 tenant is authorized by the agency's authorizing official, so phase 6 here is the agency's decision.[^c08-ksi])

An agency that runs ScubaGear as its program before phase 2 is reading a thermometer before the treatment plan exists. The findings are accurate. There's no framework yet to act on them coherently, so they pile up as point fixes that never add up to a defensible, integrated posture, and the continuous-reporting feed reports that pile to CISA faithfully, on schedule, indefinitely.

## Closing findings first: what "architecture" means here

For the surface BOD 25-01 governs, closing findings before assessing means building, in this order, the layers a SCuBA deviation or a Zero Trust Assessment gap actually depends on:

1. **Naming and addressing, and certificates.** Authoritative DNS with owned zones makes the SPF and DMARC records the Exchange Online baseline requires something an agency publishes deliberately rather than discovers missing; a governed certificate lifecycle underpins certificate-based authentication and device identity. See [Book 08](../b08-ddi/index.md) and [Book 07](../b07-pki/index.md).
2. **Device and workload identity.** The Conditional Access policies that answer the mandatory Entra ID items, and the identity-pillar maturity the Zero Trust Assessment scores, assume that devices and workloads carry verifiable identity: managed, compliant devices ([Book 05](../b05-devices/index.md)), device certificates ([Book 07, Chapter 06](../b07-pki/06-device-and-user-certificates.md)), network access control ([Book 09, Chapter 07](../b09-network/07-network-access-control.md)) and managed identities for workloads.
3. **Legacy-authentication elimination.** A phased retirement of legacy protocols, not a single Conditional Access toggle, is what closes the findings that reference them. Book 04's CA001 addresses MS.AAD.1.1v1 only after every remaining legacy client has moved to modern authentication ([Book 04, Chapter 07](../b04-access/07-the-conditional-access-policy-library.md)); on-premises, NTLM goes the same way in phases ([Book 06, Chapter 15](../b06-data-platform/15-the-three-phases-of-ntlm-elimination.md)). Flipping the toggle without the plan just breaks whatever still depends on the old path.
4. **Governance of exceptions.** Remediation under BOD 25-01 doesn't mean zero deviations at all times. The directive lets an authorizing official accept risk for a deviation under agency policy, and requires agencies to explain deviations when they report.[^c08-bod2501] CISA's guidance has operationally required deviations appear in the tool output as "Omitted" with a rationale, approved through the organization's risk management process, and supplies a template for tracking planned fixes and dates.[^c08-guidance] The workbook's recommended rule is that every open deviation is either being remediated on a date or is a documented, dated, owned risk acceptance, never a silent gap.

![The four layers to build, in order.](../../images/diagrams/b11-zero-trust/art/ch08-bottom-up.png){#fig-ch08-bottom-up fig-alt="Build from the bottom up, because many findings cannot close until the layer below exists. Layer 1, at the bottom: names, addresses and certificates, with DNS you own and certificates that renew. Layer 2: devices and services with an identity, so a policy can tell them apart. Layer 3: old sign-in retired; move the applications first and then block it. Layer 4, at the top: rules for exceptions, each with an owner and a date. Start at 1."}

Only once these layers exist does "remediate deviations" become a bounded task that can be finished, instead of an open-ended chase.

## Route every finding to one of three responses

![Every finding goes to one of three responses, and each response ends in an owner and a date.](../../images/diagrams/b11-zero-trust/art/ch08-finding-triage.png){#fig-ch08-finding-triage fig-alt="Every finding goes one of three ways, and no finding stays without an answer. Ask of a finding from ScubaGear or the Zero Trust Assessment: can a setting fix it today and break nothing? If yes, change the setting through normal change control. If no because something is missing, build what is missing, with an owner and a date. If no because we need it this way for now, accept the risk: the authorizing official signs with a review date, and it shows as Omitted with a reason. Then test again: it is closed, or it is still open and getting older."}

Not every finding waits for architecture. The program routes each current ScubaGear and Zero Trust Assessment finding to exactly one response, and records which:

| Response | When | What it produces |
|---|---|---|
| Configuration change | The fix is a setting and nothing depends on the old behavior | A change record and, at the next run, a passing result |
| Architectural work | The fix depends on a layer that doesn't exist yet | An owner, a target date and a link to the work item for that layer |
| Risk acceptance | The deviation is operationally required for now | An authorizing-official decision with a review date, reflected as "Omitted" with a rationale in the tool output |

A finding with no response recorded is the only state the program treats as a failure. Routing is also what stops the two kinds of finding from being worked as one queue.

## Where each finding family is closed {#finding-families}

Zero Trust assessments raise the same families of finding again and again. The architectural work for each lives in the book or guide that owns the subject; this table is the map. Each destination follows [Book 00, Appendix D](../b00-orientation/appendix-d-control-states-and-evidence.md)'s conventions, and [Chapter 10](10-evidence-not-verdicts.md#the-closure-chain) carries each finding through the closure chain. A finding is ready for closure when every applicable state has evidence; the authorizing official or assessor decides.

| Finding family | Where the closure content is |
|---|---|
| Emergency access | [Book 04, Chapter 04](../b04-access/04-privileged-roles-and-tiers.md#emergency-access-reference-architecture); alerts in [Book 12, Appendix B](../b12-security-operations/appendix-b-identity-and-application-detections.md#closure-map); incident runbook in [Book 15, Appendix B](../b15-day2-operations/appendix-b-recovery-and-escalation-runbooks.md#runbook-emergency-access-incident) |
| Standing privilege and PIM | [Book 04, Chapter 08](../b04-access/08-pim-self-request-with-approval.md#role-setting-export-and-exception-register); exception governance in [Book 13, Chapter 14](../b13-governance/14-application-secret-and-configuration-governance.md#standing-privilege-exceptions) |
| Phishing-resistant admin authentication | [Book 04, Appendix D](../b04-access/appendix-d-phishing-resistant-authentication-runbooks.md); [Book 07, Chapter 09](../b07-pki/09-federal-workforce-credentials.md#administrators-piv-in-the-privileged-strength); [Book 05, Chapter 08](../b05-devices/08-gpo-to-intune-policy-migration.md#windows-hardening-rollout) |
| Conditional Access gaps | [Book 04, Chapter 07](../b04-access/07-the-conditional-access-policy-library.md#policy-design-matrix) |
| Application secrets | [Book 13, Chapter 14](../b13-governance/14-application-secret-and-configuration-governance.md#secrets-governance); [Book 18, Appendix A, WP3](../b18-application-modernization/appendix-a-identity-remediation-work-packages.md#wp3-secret-to-managed-identity) |
| Ownerless privileged applications | [Book 13, Chapter 14](../b13-governance/14-application-secret-and-configuration-governance.md#application-governance-record); [Book 18, Appendix A, WP1](../b18-application-modernization/appendix-a-identity-remediation-work-packages.md#wp1-owner-assignment) |
| Redirect URI risk | [Book 08, Chapter 06](../b08-ddi/06-dns-identity-and-dnssec.md#redirect-uris-and-dns-ownership); [Book 18, Appendix A, WP4](../b18-application-modernization/appendix-a-identity-remediation-work-packages.md#wp4-redirect-uri-cleanup) |
| Device compliance gaps | [Book 05, Chapter 10](../b05-devices/10-operating-and-evidencing-the-fleet.md#compliance-architecture) |
| Endpoint hardening gaps | [Book 05, Chapter 08](../b05-devices/08-gpo-to-intune-policy-migration.md#windows-hardening-rollout); the [Defender XDR implementation guide](../guides/defender-xdr-implementation.md) |
| Network access gaps | The [Global Secure Access implementation guide](../guides/global-secure-access-implementation.md); [Book 09, Chapter 05](../b09-network/05-sd-wan-sase-and-governed-transport.md) |
| DDoS, WAF and public exposure | The [Azure Security Engineering implementation guide](../guides/azure-security-implementation.md); [Book 10, Chapter 05](../b10-cloud-boundary/05-the-landing-zone.md) |
| No labels, defaults or containers | [Book 20, Chapters 02 to 04](../b20-information-protection/index.md) |
| Rights Management and mail encryption | [Book 20, Chapters 05 and 06](../b20-information-protection/index.md) |
| Audit and visibility gaps | [Book 12, Chapter 02](../b12-security-operations/02-the-evidence-contract.md#data-and-endpoint-telemetry); [Book 20, Chapter 10](../b20-information-protection/10-audit-insider-risk-and-communication-compliance.md); the [Defender XDR implementation guide](../guides/defender-xdr-implementation.md) |
| Skipped or unevaluated tests | [Chapter 10](10-evidence-not-verdicts.md#a-normalized-result-taxonomy); [Book 13, Chapter 12](../b13-governance/12-governance-at-scale.md#disposition-register) |

## Then assess, continuously

BOD 25-01's reporting obligation can be met by continuous integration with CISA's monitoring or by quarterly reporting, and CISA's implementation guidance offers three methods for doing so: manual CyberScope upload, CISA-hosted ScubaConnect, or an agency-hosted semi-automated model ([Chapter 04](04-scuba-and-bod-25-01.md)).[^c08-bod2501] Any of them is an accepted way to meet the directive's reporting requirement. What a point-in-time scan doesn't give the program on its own is a durable run-to-run record, aging of each open deviation against a remediation target, and a clean signal for "this deviation is new" versus "this is a known, governed exception." <!-- claims-ok: the directive's own reporting options -->

The program builds that layer on top of the assessors' output without reimplementing either assessor. For ScubaGear it layers drift detection, exception lifecycle and a continuous-monitoring gate over the pass and fail verdicts. For Zero Trust Assessment results, and for maturity self-assessments against CISA's model, it sorts every below-target finding into one of three dispositions: actionable new drift, a lapsed acceptance, or a governed exception. It flags acceptances that can be retired, computes drift between runs, and fails the pipeline only when something is genuinely unowned. The layer is explicit about what it isn't: not an assessor, not a maturity model, not a remediator. It stands on the tool's own output and doesn't guess at its format. [Chapter 09](09-running-the-assessment.md) covers running the tools and ingesting their output, and [Chapter 10](10-evidence-not-verdicts.md) turns findings into a program. (The three dispositions classify a below-target finding in that layer's output; the three responses above route each finding to a fix. They are separate sets.) The Microsoft 365 operating model, SCuBA drift as typed remediation tasks with closure evidence, is in [Control Compliance Automation: Microsoft 365 and Azure](../b15-day2-operations/08-control-automation-m365-and-azure.md) (Vol VII Book 02 of the Federal Compliance series).

That is what turns "remediate deviations" and "continuous reporting" from a narrative claim into something an assessor or CISA can check independently: a re-runnable disposition of every open finding, dated, owned and aging against a target.

## Where this argument stops

- **It doesn't replace the directive's deadlines.** The inventory and deployment dates have passed; for Google Workspace tenants the inventory is due November 2, 2026, and tool deployment December 1, 2026.[^c08-guidance] The sequence is about how an agency spends its ongoing remediation effort, not about whether it deploys ScubaGear in the first place.
- **Some findings really are one-line fixes.** The point isn't to fix nothing until the architecture is done. It's not to mistake the scan for the fix, and to route each finding to the right response.
- **The Zero Trust Assessment isn't a BOD 25-01 requirement.** The directive names CISA's SCuBA tools.[^c08-bod2501] Assuming the Zero Trust Assessment substitutes for the federal baseline, or the reverse, reintroduces the gap [Chapter 05](05-two-assessment-tools.md) exists to close.
- **The configuration-versus-architecture split is the program's reading.** It is a useful proxy for how much of a control set reduces to configuration a conformance tool can see. It isn't a FedRAMP figure or a claim about any agency's control catalog, which will vary.

BOD 25-01 asks agencies to do two structurally different things: run an assessor, and remediate what it finds. ScubaGear and the Zero Trust Assessment do the first job well. Neither does, or is designed to do, the second. The order that serves the directive is architecture, then assessment, then continuous reassessment: build what closes the gap, measure that it's closed, and keep measuring.

## Certificates in this book and the CLM platform {#certificates-and-the-clm-platform}

{{< include ../b07-pki/_certificate-classes.md >}}

| Certificate | Book 07 class | Issued by | Renewed by | What the CLM platform does |
|---|---|---|---|---|
| HTTPS for every web and API endpoint (M-22-09) | Internal server TLS and Public-facing TLS | Retained AD CS; public CA | CyberArk Certificate Manager | Discovers and renews them |
| PIV and derived PIV for phishing-resistant MFA | PIV | Federal PKI | PIV card system | Nothing |
| Device certificates | Device and user auth (Intune) | Cloud PKI, or AD CS through the Intune connector | Intune | Nothing |
| DNSSEC validation | Not a Book 07 class | The DNS platform | Platform-managed, or not X.509 | Nothing: not X.509 |

![This book's certificates and the engine that renews each.](../../images/diagrams/b11-zero-trust/art/certs-clm.png){fig-alt="This book's certificates and the engine that renews each. CyberArk Certificate Manager renews and installs HTTPS certificates for every web and API endpoint, which M-22-09 calls for. The PIV card system renews PIV and derived PIV credentials for phishing-resistant MFA. Microsoft Intune renews device certificates. DNSSEC validation is platform-managed or not X.509, so there is no certificate to manage."}

The governed certificate lifecycle that certificate-based authentication and device identity rest on is three renewal engines, Intune, AD CS autoenrollment for domain controllers, and CyberArk Certificate Manager for server and public TLS, with PIV running on its own card and credential lifecycle ([Book 07, Chapter 08](../b07-pki/08-lifecycle-monitoring-and-decommissioning.md); [Chapter 05](../b07-pki/05-who-owns-the-certificate-estate.md)).[^clm-disc]


## Key takeaways

1. An assessment run before the architecture exists gives an accurate list that doesn't shrink.
2. Some findings are one-line changes. Others can't close until something is built beneath them.
3. Build the architecture first, and assess at the fifth of the six steps.
4. Route every finding to exactly one response, and record which.
5. This order doesn't replace the directive's deadlines.

::: {.callout-tip}
## Continue the book
[← Previous: Chapter 07 — Who Owns Zero Trust](07-who-owns-zero-trust.md) · [Book index](index.md) · [Next: Chapter 09 — Running the Assessment and Ingesting the Evidence →](09-running-the-assessment.md)
:::

[^c08-bod2501]: Cybersecurity and Infrastructure Security Agency, Binding Operational Directive 25-01, *Implementing Secure Practices for Cloud Services*, December 17, 2024, <https://www.cisa.gov/news-events/directives/bod-25-01-implementing-secure-practices-cloud-services> (accessed Oct 21, 2026).
[^c08-zta-start]: Microsoft Learn, "Get started with the Zero Trust Assessment," <https://learn.microsoft.com/security/zero-trust/assessment/get-started> (accessed Oct 21, 2026).
[^c08-exo]: Cybersecurity and Infrastructure Security Agency, ScubaGear, *Exchange Online secure configuration baseline* (MS.EXO.2.2v3, with its note that either hardfail or softfail complies, last modified October 2025; MS.EXO.4.1v1; MS.EXO.4.2v1), release v2.0.0, <https://github.com/cisagov/ScubaGear/blob/v2.0.0/PowerShell/ScubaGear/baselines/exo.md>, and release v2.0.0 notes ("MS.EXO.2.2v3 ... previously only hardfail was accepted"), <https://github.com/cisagov/ScubaGear/releases/tag/v2.0.0> (both accessed Oct 26, 2026).
[^c08-required]: Cybersecurity and Infrastructure Security Agency, "BOD 25-01: Implementing Secure Practices for Cloud Services Required Configurations," Exchange Online, MS.EXO.2.2v3 (MS.EXO.2.2v2 on Oct 26, 2026), <https://www.cisa.gov/resources-tools/services/bod-25-01-implementing-secure-practices-cloud-services-required-configurations>, updated December 11, 2026 (accessed Oct 26 and Dec 16, 2026).
[^c08-baselines]: Cybersecurity and Infrastructure Security Agency, ScubaGear baseline documents, release v2.0.0 (searched for "DNSSEC": no matches in any of the seven baselines, `aad.md`, `securitysuite.md`, `exo.md`, `powerbi.md`, `powerplatform.md`, `sharepoint.md` and `teams.md`, or in `removedpolicies.md`), <https://github.com/cisagov/ScubaGear/tree/v2.0.0/PowerShell/ScubaGear/baselines>; the same search of release v1.8.0's seven baselines also found none, <https://github.com/cisagov/ScubaGear/tree/v1.8.0/PowerShell/ScubaGear/baselines> (both accessed Oct 26, 2026).
[^c08-ksi]: FedRAMP, "Key Security Indicators," FedRAMP Consolidated Rules for 2026, <https://fedramp.gov/2026/reference/key-security-indicators/> (accessed Oct 21, 2026). 46 indicators across ten themes, including KSI-SVC-ACM (configuration management automated and reviewed for drift), KSI-SCR-MON and the Recovery Planning theme.
[^c08-sp80037]: National Institute of Standards and Technology, SP 800-37 Rev. 2, *Risk Management Framework for Information Systems and Organizations: A System Life Cycle Approach for Security and Privacy*, December 2018, <https://csrc.nist.gov/pubs/sp/800/37/r2/final> (accessed Oct 21, 2026).
[^c08-guidance]: Cybersecurity and Infrastructure Security Agency, "BOD 25-01 Implementation Guidance: Implementing Secure Practices for Cloud Services," updated July 27, 2026, <https://www.cisa.gov/news-events/directives/bod-25-01-implementation-guidance-implementing-secure-practices-cloud-services> (accessed Oct 21, 2026).
[^clm-disc]: CyberArk, 26.1, "Importing certificates from a CA" and "Certificate discovery," <https://docs.venafi.com/Docs/current/TopNav/Content/Discovery/cco-Discovery-importingCertsfromCA.php> (accessed Oct 23, 2026).
