---
title: "Chapter 04 — Closure: A Control Closes Only With Its Proof"
description: "The workbook's recommended rules for when a control counts as closed: the mechanism that supports it has to exist, and its proof has to be recorded; a closure without its proof doesn't count; a vendor roadmap is not a commitment; every operation travels the authorized path; and necessity claims are about mechanisms, not products. With the controls these rules help an agency show and the corrections made to the source claims."
doc-type: workbook-chapter
audience: [Executive, Technical, Customer]
family: b14-compliance
book: B14
part: What
series-order: 4
status: baseline
lifecycle: active
tiers_adopted: []
lifecycle_review: 2027-04-01
---

# Chapter 04 — Closure: A Control Closes Only With Its Proof

*A control isn't closed because someone planned it, bought it or ticked a box. It is closed when the mechanism that supports it is running and the record shows it working.*

::: {.callout-note}
## In this chapter
What "closed" means in this book, as two tests: the mechanism that supports the control exists, and its proof is recorded. Why the program states some closures as necessity claims, and why those claims are about mechanism classes, never products. The rule that no closure counts without its proof, the rule that a vendor roadmap is not a commitment, and the rule that every operation travels the authorized path, each stated plainly and linked to the Book 13 chapters that carry them in full. Then the federal controls these rules help an agency show, a sample mapping of Zero Trust implementation evidence to SP 800-53 control families with the caveats an assessor will raise, and where the rules stop.
:::

![The chapter on one page.](../../images/diagrams/b14-compliance/art/ch04-opening.png){#fig-ch04-opening fig-alt="Chapter overview. When can you say a control is done? Part 1, two tests, and it must pass both: is it there and working today, not on a roadmap; and is there a record of what was checked, when and by what? Part 2, what does not count, even if people mean well: we bought it, the vendor announced it, the ticket says done, it is in the document. Part 3, what does count, because a machine can check it: the check was run again, with the date and time, and any edit to it would show. Three rules: name the kind of tool and not the brand; put a date on vendor claims and ask again before you decide; and one path for every change. Everything needs one place that is right and one person who answers for it. Closed without proof is worse than open, because it hides the gap. The assessor and the authorizing official still decide."}

## What "closed" has to mean

[Chapter 03](03-the-baseline-and-the-crosswalk.md) ended on a question the crosswalk can't answer: is a control closed? A compliance program that can't answer it precisely ends up answering it loosely. A control gets called closed when the product that would close it has been purchased, when a vendor has announced the feature, when a change ticket has been marked complete, or when a document describes how it will work. None of those is the control operating.

Federal assessment asks something harder. SP 800-53 has the assessor determine "the extent to which the controls are implemented correctly, operating as intended, and producing the desired outcome."[^c04-sp80053] Weaknesses found that way go into a plan of action and milestones that documents the planned remediation, and that plan is updated from assessments, audits and continuous monitoring.[^c04-sp80053] An authorizing official reading a plan of action needs to know which items are genuinely done. A program that closes items without proof makes that impossible.

The program's answer is two tests, applied in order. Both are recommended design.

![A control counts as closed only when it passes two tests: the mechanism that supports it exists, and its proof is recorded.](../../images/diagrams/b14-compliance/art/ch04-when-a-control-closes.png){#fig-ch04-when-a-control-closes fig-alt="When is a control really closed? Two tests, and it must pass both. Test 1: is it there and working today? If no, or it is on a roadmap, it is open, so put it on the plan of action and milestones. If yes, go to test 2: is there a record that shows it? If no, it looks closed and you cannot show it, which is worse than open. If yes, it is closed, with the check, the time and what checked it. The assessor and the authorizing official still decide. These two tests are the workbook's design."}

1. **The mechanism exists.** The mechanism that supports the control is deployed and operating in the estate. A purchase order, a pilot that ended, or a feature on a roadmap fails this test. So does a mechanism that exists but can't reach the part of the estate the control covers.
2. **Its proof is recorded.** The closure carries a machine-readable verification, a time and the identity of what checked it. A closure without that payload is an assertion, however honest.

A control that fails the first test is open, and it belongs in the plan of action with a milestone. A control that passes the first test but fails the second is something worse than open: it looks closed and can't be shown to be. The rest of this chapter is the rules that keep each test honest.

## A control closes only when the mechanism that supports it exists

The series states some of its closures as *necessity claims*: for a named set of controls, a named class of mechanism is the only way to support them. The claim is stronger than a recommendation, and it is meant to be falsifiable. Every "required" in it has to pair with the control text, the protocol behavior or the physics that rules the alternatives out, never with an adjective.

The series states three such anchors. Each is the program's own argument, not a federal requirement; the corrections below come from checking the controls it names.

| Mechanism class | Controls the program says it supports | Why the program says there is no alternative | Checked against the control text |
|---|---|---|---|
| An authoritative naming and addressing plane (IPAM and DDI) | SC-20, SC-21, SC-22; CM-8, CM-8(1); IA-9 | You can't attest authoritative name resolution without an authoritative resolver, and you can't inventory what you can't enumerate. A scanner measures drift from a source of truth; it can't create one | SC-20 asks the system to return data origin and integrity artifacts with its authoritative answers; CM-8 asks for an inventory that accurately reflects the system and includes every component. The source also cited SC-20(1), which NIST has withdrawn and folded into SC-20. IA-9 is in no NIST baseline and FedRAMP lists no class for it, so it is a design choice, not a baseline obligation[^c04-sp80053][^c04-fr-controls] |
| An encrypted, application-aware transport overlay (SD-WAN) | SC-8, SC-8(1) on direct internet circuits; SC-5; SI-4 | A circuit has no encryption, path intelligence or telemetry of its own. Validated TLS provides SC-8's transmission protection for the flow that negotiates it; a network-layer overlay provides it for every flow on the circuit at once, including the DNS queries and legacy protocols TLS doesn't reach | SC-8(1) asks for cryptographic mechanisms and names no protocol, so TLS per flow and an overlay per circuit are both valid mechanisms. The claim is about completeness, not exclusivity, and other overlays (plain IPsec, zero-trust tunnels) also encrypt every flow. SC-5 is denial-of-service protection; treating traffic-class separation as part of it is the program's reading[^c04-sp80053] |
| Distributed policy enforcement for local breakout (TIC 3.0 enforcement points) | SC-7, SC-7(7); AC-4 | Breaking out locally removes the old central access point; an ungoverned local circuit is a boundary finding, not a modernization | SC-7(7) asks that split tunneling be prevented unless securely provisioned with defined safeguards; AC-4 asks for information flow enforcement. [Book 09, Chapter 05](../b09-network/05-sd-wan-sase-and-governed-transport.md) carries what TIC 3.0 asks of the branch edge[^c04-sp80053] |

: The program's three necessity anchors, with the corrections made in checking them {.striped .hover}

The transport argument behind the second and third rows is [Book 09, Chapter 02](../b09-network/02-transport-is-physics-control-is-compliance.md): local breakout solves a latency problem, provides none of the protection controls by itself, and without a governed edge it loses the boundary protection the old hairpin provided. The naming argument behind the first row is [Book 08](../b08-ddi/index.md). This chapter needs only the shape of the argument: a necessity claim names the mechanism, says why no other mechanism can support the control, and shows the control text that makes it so.

### Mechanism, not product

"No alternate closure path" is a claim about mechanism classes, never about vendors. "Only port-based authentication supports IA-3 for unmanaged network ports" names a protocol behavior. It doesn't name a product. Every product the series names is a deployed example of its mechanism, and for each layer there are certified alternatives that implement the same mechanism.

The workbook's recommended design follows from that: **many compliant paths exist before the agency chooses, and exactly one exists after.** The agency selects one implementation per layer, and once chosen it becomes the governed path. Two implementations of the same truth plane (two IPAM systems, two inventories, two identity sources) recreate the fragmented-truth problem the program exists to end ([Book 13, Chapter 03](../b13-governance/03-one-authoritative-record.md)). The choice is a decision with an owner ([Chapter 10](10-who-owns-compliance.md)), not a default that drifts.

![Many products can do the job before the choice; one does it afterward.](../../images/diagrams/b14-compliance/art/ch04-one-after.png){#fig-ch04-one-after fig-alt="Many good choices before, one after: pick one tool for each job and then everyone uses it. Before you choose, look at all of them: more than one product can do it, compare them fairly, and name the kind of tool, not the brand. After you choose, there is one: one list of addresses, one list of assets, one place for identity. Two tools for the same truth, and you are back to the start: they will disagree and nobody will know which one is right."}

## No closure counts without its proof

The second test has its own rule, and [Book 13, Chapter 04](../b13-governance/04-change-control-and-provenance.md#no-closure-counts-unless-it-carries-its-proof) states it in full. In short: a remediation task, a daily check, a plan-of-action milestone or a control test closed by a person clicking "complete", with no machine-readable verification attached, is prose, not evidence. It asserts that work happened. It proves nothing an assessor can consume.

The rule has three requirements, all recommended design:

1. **Every closure carries provenance.** The closing update carries the verification that justified it (the probe result, the posture query, the re-test output) with a timestamp and the identity of the checking mechanism. A closure record without that payload doesn't validate.
2. **Human-only closure is an exception state, not a path.** Operations need an escape hatch, so it stays possible. It is visibly flagged, counted separately and never folded into control tests, continuous-monitoring evidence or service-level figures.
3. **Reports are derivations, never compilations.** Continuous-monitoring roll-ups, plan-of-action aging and patch service levels are generated from the closure records by something that can be re-run and compared. A report that can't be regenerated from closure records is an artifact of effort, not of state.

For a compliance program the consequence is direct. Manual closure doesn't just fail to prove a single item; it poisons everything built on it. A dashboard, a service-level report or a monthly continuous-monitoring summary assembled from manually closed tasks is a compilation of assertions, every row unverified. Reporting isn't something added after closure. It is something a well-formed closure emits. [Book 13, Chapter 07](../b13-governance/07-evidence-over-attestation.md) builds the evidence model on that point, and [Book 12, Chapter 02](../b12-security-operations/02-the-evidence-contract.md) defines the record every source emits: an asset identity and a time.

### Proof is a read, so it can be automated fully

Verifying a closure is a read: probe the estate, attach the result, gate the close. That matters because the program caps how far automation may write to the estate ([Book 01, Chapter 11](../b01-transformation-arc/11-analysis-plan-delivery.md#how-far-automation-may-go)). The cap doesn't apply to proof. Where an estate change needs a human approver, the change still happens under that approval; checking that it happened and closing the coordination record with the result needs none. Closure verification is the one place a capped deployment can run at full automation.

### The program holds itself to the same rule

The series applies the rule to its own documents. Each series volume's book has a table of controls closed that is generated from the closure record and checked for drift, because hand-maintained numbers silently go wrong ([Chapter 03](03-the-baseline-and-the-crosswalk.md#a-hand-maintained-superset-and-a-generated-slice)). Beyond that, the workbook's recommended design binds each closure claim to a named test that would disprove it: the kit step a spine row names as its evidence, whose run records a finding when the mechanism isn't there. The spine check reports the share of claims that have one (`python scripts/render_authorities_table.py --coverage`); on December 1, 2026 it was 21 of 61 rows. That share is the program's own measure of how much of its closure story is proven rather than asserted. It is expected to rise, and it is published while it is low.

### What "closed" means when the evidence is continuous

The series tied this rule to FedRAMP 20x, saying a control is "closed" under the 2026 rules when its evidence is generated automatically, machine-readable, continuously updated and validated against a published indicator schema. FedRAMP doesn't define closure that way, and its indicators bind cloud providers, not agencies ([Chapter 03](03-the-baseline-and-the-crosswalk.md#the-indicators-bind-providers)). What FedRAMP does say points the same direction. It tells providers that indicators "aren't one-time requirements" and that the processes fulfilling them should continuously collect evidence, detect configuration drift, monitor control effectiveness over time and alert on deviations from baselines.[^c04-ksi-providers] It publishes its rules, including the indicators, as a machine-readable dataset with schemas.[^c04-rules-json] And it requires agencies to make sure their governance, risk, compliance and inventory tools can produce and ingest machine-readable artifacts, including at least OSCAL JSON.[^c04-agu]

The program therefore adopts the series' four properties as its own design for agency evidence: generated by the systems rather than assembled by staff, machine-readable, current on a defined cadence, and checkable by a program. They describe proof that passes the second test. They aren't a FedRAMP definition.

## A vendor roadmap is not a commitment

The first test fails quietly when a plan treats a vendor's announcement as a mechanism. The series names real products on purpose, because a necessity claim has to name a real mechanism, not a category: "the cloud provider's configuration remediation actions," not "some posture tool." That specificity has a cost. The market the series describes moves in weeks, not review cycles. In the program's own drafting, a workflow-platform capability documented as not yet built shipped within weeks, and native integrations treated as missing turned out to exist already. Neither statement was wrong when it was written; both were dated, sourced and stale within a month.

Authorization status moves the same way. FedRAMP stopped accepting FedRAMP Ready submissions after July 28, 2026, and on October 21, 2026 its Marketplace data listed 53 offerings as "Legacy FedRAMP Ready."[^c04-timeline][^c04-marketplace] A status read from the Marketplace in the spring can be wrong by the fall without anyone having made a mistake.

![Every vendor claim carries the date it was verified; before a plan or acquisition rests on it, it is confirmed again, and a changed claim goes back to the plan as an open item.](../../images/diagrams/b14-compliance/art/ch04-dated-vendor-claims.png){#fig-ch04-dated-vendor-claims fig-alt="The vendor said so; when? Every vendor claim gets old. Write it down with the date you checked. Before you decide, ask the vendor again and look at the FedRAMP Marketplace. If it is still true, use it with the new date, and now it can go in the plan. If it changed, fix the plan: a gap may open again or close. If you depend on it, put it in the contract, because a slide is not a promise."}

The rule, stated once for every book in the series, is recommended design:

1. **Every vendor capability claim is dated, not permanent.** A document's date code marks when its vendor claims were last verified. It never asserts that they are still current.
2. **Confirm before you commit.** Before a claim becomes the basis of a project plan, a procurement action or an acquisition decision, confirm the current state directly with the vendor and, for authorization status, on the FedRAMP Marketplace. Don't assume it from the series' snapshot.
3. **Gaps move both ways.** A closed gap can reopen and an open gap can close between two drafting sessions. Treat every "not yet built" and every "ships natively" as equally perishable.

Two federal hooks make the rule practical rather than a slogan. SA-4 asks an agency to put security and privacy functional requirements, assurance requirements and acceptance criteria in the acquisition contract, so a capability the plan depends on can be written into the contract rather than left in a roadmap slide. SA-4 is in all three NIST baselines and in FedRAMP Classes B, C and D.[^c04-sp80053][^c04-fr-controls] And the plan of action is where a roadmap item belongs until it ships: an open weakness with a milestone, not a closed control with a footnote. [Chapter 07](07-supply-chain-risk-management.md) carries the supplier side of the same discipline.

## Every operation travels the authorized path

Proof governs the end of an operation. The program's lifecycle rule governs the whole of it: every move, add, change, deletion and reset in the estate travels the same five clauses, and an operation that skips one is unauthorized by construction. It originates with the source of truth, carries an authorization that resolves from the authority model, executes under least privilege elevated just in time, closes with provenance, and emits verified evidence automatically. [Book 13, Chapter 04](../b13-governance/04-change-control-and-provenance.md#the-five-clause-path) states the five clauses and their provenance record in full, and [Book 00, Chapter 04](../b00-orientation/04-the-principles.md) states the rule as the program's second principle. This book doesn't restate them; it adds the compliance reading.

For compliance work, the source of truth that originates an operation is the control baseline and its plan of action. A remediation task with no baseline gap behind it has nothing to close against, and a closure with no originating gap can't be counted toward any control. Clause 3 is AC-6 in practice: SP 800-53 asks that only the access necessary to the assigned task be allowed, and a time-boxed, scoped elevation recorded in the closure is how the program shows it.[^c04-sp80053] [Book 04, Chapter 08](../b04-access/08-pim-self-request-with-approval.md) builds the elevation pattern.

### A source of truth for every object class

Clause 1 needs a source of truth for every kind of object a closure can touch, including non-human ones, where most estates have never designated one. [Book 13, Chapter 04](../b13-governance/04-change-control-and-provenance.md#where-work-comes-from) gives the registry for people, contractors, devices, declared infrastructure, compliance work and migration work. The series extends it to object classes that compliance closures touch often. These rows are recommended design:

| Object class | Source of truth | Projections (never truth) |
|---|---|---|
| Network names, addresses and segments | The IPAM and DDI system | Zone dumps, spreadsheets, scanner output |
| Assets and components (CM-8) | The authoritative inventory, keyed on the naming plane's join key | The workflow platform's configuration database (a reconciled projection), per-stack consoles |
| Service accounts, workload identities, app registrations | A non-human identity registry recording purpose, scope, expiry and owner | Directory service principals, key vault entries |
| AI systems | The agency's AI use case inventory, with a joiner, mover and leaver lifecycle | Deployment manifests, model endpoints |
| Applications | The application portfolio registry | App registrations, service-catalog entries |
| Certificates | The CLM platform's inventory, reconciled with the PKI's issuance records ([Book 07, Chapter 08](../b07-pki/08-lifecycle-monitoring-and-decommissioning.md)) | Local certificate stores, binding configurations |
| Organizational structure and physical location | The governed organization and location attributes | Directory OU trees, site topology |

: Further sources of truth the compliance closures depend on {.striped .hover}

The AI row isn't only design. OMB requires agencies to keep their annual AI use case inventory updated, and makes maintaining it a responsibility of the agency's Chief AI Officer.[^c04-m2521] Using that inventory as the source of truth for AI systems' lifecycle reuses an obligation the agency already has.

Two rules make the registry work. Every non-human item anchors to a human owner who can be resolved in the HR source of truth. If the chain doesn't end in a person, the item is orphaned: clause 2 can't find an approver for it, so no operation against it can be authorized and nothing can attest it. And non-human objects get a lifecycle too. Provisioning is a joiner, re-scoping or re-owning is a mover, decommissioning is a leaver, and reset (rotating credentials, secrets and keys) is the high-risk verb, because rotation is where standing privilege hides. An estate item with no record in its source of truth, or with an owner who can no longer be resolved, is an orphan finding, the most valuable output a discovery scan can produce.

![Every non-human item points to a person who answers for it.](../../images/diagrams/b14-compliance/art/ch04-everything-needs-a-person.png){#fig-ch04-everything-needs-a-person fig-alt="Everything needs a person, because servers, applications and robots cannot answer for themselves. A server, an application, a certificate and an AI system each point to a named person who works here, and HR can confirm it. If it has an owner, somebody can say yes or turn it off. If it has none, it is an orphan, and nobody can approve a change to it. When the owner leaves, the thing needs a new one. Treat it like a person: it joins, it moves, it leaves."}

## How the rules line up with the controls

The rules are the workbook's recommended design, not federal requirements. They are built to make the following controls easy to show. Statements are summarized from SP 800-53 Rev. 5, release 5.2.0; baselines are NIST SP 800-53B and FedRAMP's 2026 Rev5 control reference, cited separately.[^c04-sp80053][^c04-53b][^c04-fr-controls]

| Control | What it asks, in short | NIST SP 800-53B | FedRAMP 2026 classes | Where the rules support it |
|---|---|---|---|---|
| CA-2 Control Assessments | Assess whether controls are implemented correctly, operating as intended and producing the desired outcome | Low, Moderate, High | B, C, D | The two closure tests; the proof attached to every closure is what an assessor reads |
| CA-5 Plan of Action and Milestones | Document planned remediation of weaknesses; update it from assessments, audits and continuous monitoring | Low, Moderate, High | none listed on the page | Every control failing the first test, and every roadmap item, is a plan-of-action entry with a milestone |
| CA-7 Continuous Monitoring | A system-level strategy with metrics, frequencies, ongoing assessment, correlation, response and status reporting | Low, Moderate, High | B, C, D | Closure records stream into monitoring; reports are derived from them |
| CM-8 System Component Inventory | An inventory that accurately reflects the system and includes every component | Low, Moderate, High | B, C, D | The authoritative inventory as the source of truth for assets; consoles and the configuration database as projections |
| AC-6 Least Privilege | Allow only the access necessary for assigned tasks | Moderate, High | C, D | Clause 3: just-in-time, scoped elevation recorded in the closure |
| SA-4 Acquisition Process | Put security and privacy requirements, assurance requirements and acceptance criteria in acquisition contracts | Low, Moderate, High | B, C, D | A capability the plan depends on goes into the contract, not a roadmap |
| PM-4 Plan of Action and Milestones Process | An organization-level process that keeps plans of action developed, maintained and reported, and reviews them for consistency | none (organization level) | none | Plan-of-action aging derived from closure records, not compiled |

: Controls the closure rules are built to evidence {.striped .hover}

The CA-5 row repeats the anomaly [Chapter 03](03-the-baseline-and-the-crosswalk.md#two-facts-not-one) noted: FedRAMP's 2026 reference page shows no class line for CA-5. Keep a plan of action anyway. It is in every NIST baseline, and it is where every rule in this chapter sends an unfinished closure.

## Zero Trust evidence, by control family {#zero-trust-evidence-mapping}

A Zero Trust assessment reports by pillar: identity, devices, networks, data, infrastructure, security operations. An authorization package is organized by SP 800-53 control. The two don't line up one to one, and a package that pretends they do invites the wrong conclusion in both directions: that a passed Zero Trust test settles a control, or that a control with no Zero Trust test has no evidence. NIST's own Zero Trust practice guide, SP 1800-35, maps Zero Trust principles and technologies to commonly used security standards and guidelines rather than treating Zero Trust as a control set of its own,[^c04-1800-35] and SP 800-53 Rev. 5 has no Zero Trust control or family ([Book 11, Appendix A](../b11-zero-trust/appendix-a-requirements-mapping.md#reading-the-controls)).

The table below is a sample of how the program carries Zero Trust implementation evidence into a package, family by family. Each row names the family's intent in a phrase, the Zero Trust implementation that supports part of it, the evidence that implementation produces, and the caveat an assessor will raise. It is recommended design, a starting point for an agency's own mapping, not a crosswalk to adopt as written. The control-level list of what a Zero Trust program supports is [Book 11, Appendix A](../b11-zero-trust/appendix-a-requirements-mapping.md#nist-sp-800-53-controls-a-zero-trust-program-asserts); this book's [Appendix A](appendix-a-control-crosswalk.md) gives each control's baselines and the chapter that carries it.

| Family | Control intent, in short | Zero Trust implementation that supports part of it | Implementation evidence | Assessor caveat |
|---|---|---|---|---|
| Access Control (AC) | Accounts managed, access enforced as authorized, least privilege, information flow and remote access controlled (AC-2, AC-3, AC-6, AC-4, AC-17) | Conditional Access policy set, PIM eligible assignments, emergency access design, consent governance ([Book 04](../b04-access/index.md)) | Policy and role-setting exports with their enforcing state; the exclusion register; PIM activation records; emergency access alert and drill records ([Book 12, Appendix B](../b12-security-operations/appendix-b-identity-and-application-detections.md)) | The exports cover the Entra tenant. Least privilege also covers Azure RBAC, on-premises directories, databases and applications, which need their own evidence; a standing emergency access assignment is a documented exception, not a gap |
| Identification and Authentication (IA) | Users, devices and authenticators identified and authenticated; multifactor for privileged and non-privileged accounts (IA-2, IA-2(1), IA-2(2), IA-5) | Phishing-resistant authentication strength for administrators, authentication methods policy, device identity ([Book 04](../b04-access/index.md), [Book 07](../b07-pki/index.md)) | Authentication strength and methods policy exports; sign-in records showing the method used; registration coverage | A policy shows what is required, not who is covered; registration coverage and the sign-in sample show it. Systems that don't authenticate through Entra ID need their own evidence |
| Audit and Accountability (AU) | Events selected for logging, records generated, reviewed and retained (AU-2, AU-6, AU-11, AU-12) | Diagnostic settings for every plane, the evidence contract, detections with synthetic tests ([Book 12](../b12-security-operations/index.md)) | Diagnostic-setting and retention exports; the synthetic event found in the workspace; alert and review records | A log that exists isn't a log that is reviewed. AU-2's event selection and AU-11's retention period are the agency's own parameters, set in the system security plan |
| Configuration Management (CM) | Baselines and settings, change control, component inventory (CM-2, CM-3, CM-6, CM-8) | Device compliance and configuration baselines, SCuBA tenant baselines, configuration drift rules ([Book 05](../b05-devices/index.md), [Book 13](../b13-governance/index.md)) | Compliance and configuration policy exports; ScubaGear and Zero Trust Assessment results; device inventory with ownership and encryption state | A baseline result is evidence for the settings it tests, at the time it ran. Settings outside the tool's scope, and the change record behind each difference, are still needed |
| System and Communications Protection (SC) | Boundaries and flows, transmission protection, cryptographic keys, information at rest (SC-7, SC-8, SC-12, SC-28) | Compliant network and private access, encryption at rest on managed devices, sensitivity labels with encryption ([Book 09](../b09-network/index.md), [Book 12, Chapter 09](../b12-security-operations/09-data-protection-and-classification.md)) | Traffic and access logs; device encryption state; label and protection policy exports with a labeled sample | Device encryption covers devices, not every store of the information; SC-28 is scoped to the information the agency specifies, and SC-12 needs the key management evidence beside it |
| System and Information Integrity (SI) | Monitoring for attacks and unauthorized use, malicious code protection, flaw remediation (SI-4, SI-3, SI-2) | Defender for Endpoint onboarding and prevention, detection rules, vulnerability and patch pipelines ([Book 12](../b12-security-operations/index.md)) | Sensor onboarding and health coverage; alert history; detection test records; remediation records | Coverage is measured against the inventory, not the console's own device list; an asset the console doesn't know is invisible to both |
| Incident Response (IR) | Incident handling, monitoring and reporting, a tested plan (IR-4, IR-5, IR-6, IR-8) | Response playbooks, automatic attack disruption decisions, incident queue ([Book 12, Chapter 11](../b12-security-operations/11-detection-engineering-and-response.md)) | Incident records with actions, approvers and times; exercise records | Tooling isn't the plan; IR-8 is assessed on the plan document, its review and its distribution |
| Assessment, Authorization and Monitoring (CA) | Control assessments, plans of action, continuous monitoring (CA-2, CA-5, CA-7) | The Zero Trust assessment itself, run on a cadence with a normalized result register ([Book 11, Chapter 10](../b11-zero-trust/10-evidence-not-verdicts.md#a-normalized-result-taxonomy)) | Tool output with each result's disposition; the closure chain per finding; plan-of-action entries | A tool's pass is an input to the assessor, not a determination; a skipped or unlicensed test is a disposition, not a failure |

: Sample Zero Trust evidence mapping to SP 800-53 families, with assessor caveats (recommended design) {.striped .hover}

### Assessor caveats that apply to every row {#assessor-caveats}

- **The assessor determines, the mapping doesn't.** SP 800-53A has the assessor reach each determination by examining, interviewing and testing; the evidence above is what the assessor examines and what a test produces, not the determination itself.[^c04-53a] <!-- claims-ok: the assessor's determination, not a claim -->
- **One capability, several controls; one control, several capabilities.** Conditional Access supports parts of AC-3, AC-17 and IA-2 at once, and AC-6 needs evidence from more systems than Entra ID. A row is not an implementation statement; the system security plan writes one per control.
- **Organization-defined parameters come first.** Many controls ask the organization to define a frequency, a set of events or a time period. Evidence is read against those parameters, so they belong in the plan before the evidence is collected.
- **Shared responsibility.** For a cloud service, part of a control is the provider's, evidenced in its FedRAMP package, and part is the agency's configuration, evidenced here ([Book 10](../b10-cloud-boundary/index.md)).
- **Evidence has a date.** Configuration exports, assessment output and coverage figures are true at the time they were taken; [Chapter 11](11-the-authorization-package.md#evidence-freshness) sets how fresh each must be.
- **The Zero Trust pillars aren't families.** CISA's maturity model has five pillars and three cross-cutting capabilities;[^c04-ztmm] a family can draw on several pillars, and a pillar's evidence can serve several families. Report both views; don't fold one into the other.

## Honest limits

- **Proof is only as good as the probe.** A closure that carries a payload from a weak check proves little. Checks are reviewed like any other rule ([Book 13, Chapter 05](../b13-governance/05-deterministic-governance.md)).
- **A necessity claim can be wrong.** It is written to be falsifiable, so test it. If an alternative mechanism also supports the control, the claim narrows; the SC-8 row above already has.
- **Dated claims still need someone to re-date them.** The vendor rule works only if a named owner re-verifies before each decision ([Chapter 10](10-who-owns-compliance.md)).
- **The authorizing official still decides.** Closure with proof makes residual risk visible. It doesn't accept it; only the authorizing official does ([Book 13, Chapter 09](../b13-governance/09-who-governs.md)).

## Key takeaways

- A control is closed when the mechanism that supports it exists in the estate and its proof is recorded. Otherwise it is open, or attested only.
- Necessity claims name mechanism classes and show the control text behind them. Products are examples.
- No closure counts without its proof, and reports are derived from closure records, never compiled.
- A vendor roadmap is not a commitment. Date every claim and confirm it before a plan or contract rests on it.
- Every operation travels the authorized path, starting from a source of truth that names an owner.

::: {.callout-tip}
## Continue the book
[← Previous: Chapter 03 — The Control Baseline and the Crosswalk](03-the-baseline-and-the-crosswalk.md) · [Book index](index.md) · [Next: Chapter 05 — Program Management Controls →](05-program-management-controls.md)
:::

[^c04-sp80053]: National Institute of Standards and Technology, SP 800-53 Rev. 5, *Security and Privacy Controls for Information Systems and Organizations*, release 5.2.0 (planning note of August 27, 2025), <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; control statements read from the OSCAL catalog (version 5.2.0, last modified May 11, 2026), <https://github.com/usnistgov/oscal-content/blob/main/nist.gov/SP800-53/rev5/json/NIST_SP-800-53_rev5_catalog.json>, and identifiers and titles checked against the CSRC Cybersecurity and Privacy Reference Tool export for SP_800_53_5_2_0 (accessed Oct 21, 2026). Controls cited: AC-2, AC-3, AC-4, AC-6, AC-17, AU-2, AU-6, AU-11, AU-12, CA-2, CA-5, CA-7, CM-2, CM-3, CM-6, CM-8, CM-8(1), IA-2, IA-2(1), IA-2(2), IA-5, IA-9, IR-4, IR-5, IR-6, IR-8, PM-4, SA-4, SC-5, SC-7, SC-7(7), SC-8, SC-8(1), SC-12, SC-20, SC-20(1) (withdrawn, incorporated into SC-20), SC-21, SC-22, SC-28, SI-2, SI-3, SI-4 (the family-mapping controls read Nov 11, 2026).
[^c04-fr-controls]: FedRAMP, "Full Rev5 Control Reference," *FedRAMP Consolidated Rules for 2026*, family pages for AC, CA, CM, IA, PM, SA, SC and SI ("FedRAMP Rev5 Baselines" per control; IA-09, CA-05 and PM-04 show no class line), <https://www.fedramp.gov/2026/reference/controls/> (accessed Oct 21, 2026).
[^c04-53b]: National Institute of Standards and Technology, SP 800-53B, *Control Baselines for Information Systems and Organizations*, release 5.2.0, <https://csrc.nist.gov/pubs/sp/800/53/b/upd1/final>; baseline membership read from the OSCAL Low, Moderate and High baseline profiles, <https://github.com/usnistgov/oscal-content/tree/main/nist.gov/SP800-53/rev5/json> (accessed Oct 21, 2026).
[^c04-ksi-providers]: FedRAMP, "Key Security Indicators," Cloud Service Providers, FedRAMP 20x Certification Rules, *FedRAMP Consolidated Rules for 2026*, section "Encouraging Improvement," <https://www.fedramp.gov/2026/providers/20x/key-security-indicators/> (accessed Oct 21, 2026).
[^c04-rules-json]: FedRAMP, *FedRAMP Consolidated Rules for 2026*, machine-readable rules repository (`fedramp-consolidated-rules.json`, the canonical rules dataset, with schemas), <https://github.com/FedRAMP/rules> (accessed Oct 21, 2026).
[^c04-agu]: FedRAMP, "Agency Use of FedRAMP Certified Cloud Services," *FedRAMP Consolidated Rules for 2026*, rule AGU-AGC-GRC, <https://www.fedramp.gov/2026/reference/agency-use/> (accessed Oct 21, 2026).
[^c04-timeline]: FedRAMP, "Important Dates for the Consolidated Rules for 2026" (July 28, 2026: FedRAMP Ready goes legacy), <https://www.fedramp.gov/2026/timeline/> (accessed Oct 21, 2026).
[^c04-marketplace]: FedRAMP Marketplace product data, <https://www.fedramp.gov/marketplace/products.json>, dataset last changed October 21, 2026 (`status` field; 53 listings "Legacy FedRAMP Ready" of 781) (accessed Oct 21, 2026).
[^c04-m2521]: Office of Management and Budget, M-25-21, *Accelerating Federal Use of AI through Innovation, Governance, and Public Trust*, April 3, 2025, introduction ("updating their annual AI use case inventory") and the Chief AI Officer responsibilities, item E ("maintain the agency's AI Use Case Inventory"), <https://www.whitehouse.gov/wp-content/uploads/2025/02/M-25-21-Accelerating-Federal-Use-of-AI-through-Innovation-Governance-and-Public-Trust.pdf> (accessed Oct 21, 2026).
[^c04-1800-35]: National Institute of Standards and Technology, SP 1800-35, *Implementing a Zero Trust Architecture: High-Level Document*, June 2025 (the guide includes mappings "of ZTA principles and technologies to commonly used security standards and guidelines"), <https://csrc.nist.gov/pubs/sp/1800/35/final> (accessed Nov 11, 2026).
[^c04-53a]: National Institute of Standards and Technology, SP 800-53A Rev. 5, *Assessing Security and Privacy Controls in Information Systems and Organizations*, January 2022, §2.4.2 (assessment methods: examine, interview and test) and §3.3 (each determination produces a finding of satisfied or other than satisfied), <https://doi.org/10.6028/NIST.SP.800-53Ar5> (accessed Nov 11, 2026).
[^c04-ztmm]: Cybersecurity and Infrastructure Security Agency, *Zero Trust Maturity Model*, Version 2.0, April 2023, §5 (pillars) and §5.6 (cross-cutting capabilities), <https://www.cisa.gov/sites/default/files/2023-04/zero_trust_maturity_model_v2_508.pdf> (accessed Nov 11, 2026).
