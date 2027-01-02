---
title: "Appendix A — Lifecycle Rules"
description: "The rules that keep HR-driven lifecycle automation safe: scope, leave versus leaver, event precedence, rescinded offers, cancellations, partial leavers, the quarantine contract, manager links, rehire and conversion."
doc-type: workbook-chapter
audience: [Technical, Customer]
family: b03-hr-identity
book: B03
part: Appendix
series-order: 90
status: baseline
lifecycle: active
tiers_adopted: []
lifecycle_review: 2027-04-01
---

# Appendix A — Lifecycle Rules

*Automation is only as safe as the rules for the cases nobody planned for.*

::: {.callout-note}
## In this appendix
Which records are in scope. Why leave is not a leaver. What wins when two events land together. Rescinded offers, cancellations and partial leavers. The quarantine contract. Manager links. Contractor leavers. Rehire and conversion.
:::

## Scope

A scope filter decides which HR records provision at all. Write it down, version it, and treat a change to it as a change to access policy:

- **Included:** covered worker types in an active, pre-hire or leave status, within a lookahead limit for future-dated hires.
- **Excluded:** test and training records, historical records, populations without an approved lifecycle owner, and named individuals on a governed exclusion list with a reason and an expiry.
- **Every exclusion leaves evidence:** the record, the rule that excluded it, and the version of the filter in force. A record that silently fails to provision is a missing identity (Chapter 11).
- **The directory-side filter matches the middleware filter.** The API-driven provisioning app applies its own scoping filter rules to every record it receives,[^aA-api-faqs] so if Entra provisioning scoping and the middleware disagree, the difference is drift.

## Leave is not a leaver

Furlough, leave without pay, suspension and similar nonpay or nonduty statuses (the 4xx nature-of-action family, Chapter 08 — for example 450 Suspension, 460 LWOP, 471 and 472 Furlough) keep the person.[^aA-gppa] The account stays, a status is stamped, and policy — Conditional Access, access packages — restricts what it can do. Return to duty (the 2xx family) lifts the restrictions.[^aA-gppa] Details and secondments are movers, not leavers. Treating any of these as a separation locks out people who are still employed and destroys their access history.

## Precedence

![Event precedence: a separation wins; a worker-type change is applied before a mover; nonpay status restricts but never disables as a leaver; corrections and cancellations re-derive from the corrected record.](../../images/diagrams/b03-hr-identity/art/appa-event-precedence.png){fig-alt="Events for one person in one cycle are ordered by effective date and then by four rules. Rule 1, separation present: the leaver wins, and pending mover and conversion changes are dropped and logged. Rule 2, worker type changed: apply the conversion first, then evaluate the mover. Rule 3, nonpay or nonduty status: restrict, and never disable as a leaver. Rule 4, correction or cancellation: work it out again from the corrected record, and reverse with evidence."}

When two personnel actions for one person land in the same processing cycle, order them by effective date and then apply these rules:

## Rescinded offers and cancellations

- **A rescinded offer cleans up.** An account created before day one for a hire that never happens is disabled and disposed of on a short retention, with the cancellation recorded as its reason.
- **A cancelled action reverses with evidence.** A cancellation or correction (nature-of-action 001 Cancellation, 002 Correction)[^aA-gppa] re-derives the person's state from the corrected record. A cancelled separation re-enables what the separation disabled; it does not restore manually granted access without review.

## Partial leavers

A leaver whose sign-in is disabled but whose sessions were not revoked — or whose PIV revocation failed — is a security incident, not a backlog item. The leaver run records every step; a rerun resumes from the first incomplete step; and the block steps (disable, revoke sessions) are verified by reading the account back, not assumed from a successful call (Chapter 09). Lifecycle Workflows has built-in tasks for both, "Disable user account" and "Revoke all refresh tokens for user", but the disable task doesn't support users who hold Microsoft Entra role assignments or belong to or own role-assignable groups, so privileged leavers need their own verified block path.[^aA-lcw-tasks]

## The quarantine contract

Records that fail validation, or actions that fail permanently, go to a quarantine with a defined contract:

- every entry carries a failure reason, an unchanged copy of the HR record, and the attempted payload;
- nothing in quarantine resolves itself — a person decides, and the decision is recorded;
- each failure class has a service level and an escalation path, with separation-related failures at the top;
- a resolved entry is re-injected through the normal path, never applied by hand to the directory;
- "won't fix" is an audited decision with an owner and a reason.

This is the middleware's quarantine of failed *records*. Microsoft uses the same word for a state of the provisioning *job*: the job goes into quarantine on credential or configuration errors, when the mandatory notification email is empty, when accidental-deletion prevention trips, or when failures pass an escrow threshold; Microsoft emails a notification, incremental cycles slow to once a day, and a job left in quarantine for more than four weeks is disabled.[^aA-ms-quar][^aA-ms-config][^aA-ms-accdel] While the job is quarantined, no record moves, whatever this contract says. Each needs its own runbook: the record quarantine follows this contract; the job quarantine belongs to whoever operates the provisioning service, who restores the job and then has every record received in the meantime reconciled. Lifecycle Workflows uses the word a third way: a workflow whose scheduled run would exceed an execution limit is quarantined and doesn't run again until an administrator approves it ([Chapter 08](08-joiner-mover-leaver.md)).

!["Quarantine" can mean a record, a job or a workflow, and each has its own way out.](../../images/diagrams/b03-hr-identity/art/appa-three-quarantines.png){#fig-appa-three-quarantines fig-alt="The word quarantine means three things. A record is held by the middleware because it failed validation; a person decides, and it goes back through the normal path. A provisioning job is held by Microsoft's service, for example on credential errors or too many deletions; whoever operates the service restores it, and after more than four weeks it is disabled. A workflow is held by Lifecycle Workflows because a run would exceed its limit; an administrator approves it."}

## Manager links

The `manager` relationship carries approvals, reviews and org charts (Chapter 10) — entitlement management, for example, finds a requestor's approving manager from it[^aA-ap-approval] — so its integrity rules are explicit:

- an unresolved manager reference never blocks a joiner — the account is created and the link is resolved when the supervisor's record arrives;
- a manager reference that points at a separated person is a finding;
- when a supervisor separates, their direct reports are handed back to HR for reassignment. HR, not IT, writes the new supervisor.

![When a supervisor leaves, HR reassigns the team; IT doesn't.](../../images/diagrams/b03-hr-identity/art/appa-manager-leaves.png){#fig-appa-manager-leaves fig-alt="A supervisor separates. Their direct reports now point at someone who has left, which is a finding. The reports are handed back to HR, which names the new supervisor. The pipeline carries the new link to the directory, and approvals and reviews have somewhere to go again. IT does not pick a name."}

## Contractor leavers {#contractor-leavers}

**Pending proof.** The contractor PIV path is the program's design and hasn't yet been validated in practice; the criteria for Proved are in the evaluation's [Status and review](../../evaluations/oracle-contingent-worker-contractor-source.md#status-and-review).

Contractors have no separation action in HR, so the contractor source supplies the leaver, and these rules apply *(design guidance)*:

- **Earliest end wins.** A contractor's access ends at the earliest of the end conditions in [Chapter 06](06-canonical-attribute-schema.md#one-fact-one-authority): the engagement end date, capped by the contract's current completion date; suitability withdrawn; the PIV card terminated; the sponsor leaving with no successor in the grace period; or a missed sponsor recertification. The middleware computes it and sends the leave date and `active` false itself, whatever the source's own end date does.
- **The card system is a leaver input, not the leaver.** A termination or expiry reported by the card management system ends a contractor's engagement; a suspension or reissue doesn't, and only rewrites the certificate binding. For employees the same events are credential drift (Chapter 11), because HR owns employment.
- **The end date is the notice.** On the earliest end date the leaver sends the PIV office its termination notice, so the 18-hour clock for a card that can't be collected starts on that date ([Chapter 09](09-credentials-and-certificates.md#the-contractor-piv-path)).
- **No record, no card.** A card request starts only from a contractor joiner, and a card with no contractor record is a drift finding, not a request to create one.

The evidence for each rule, and how agencies source contractors today, is in the evaluation [Contractors as Oracle Contingent Workers](../../evaluations/oracle-contingent-worker-contractor-source.md).

## Rehire and conversion

- **Rehire** re-links the returning person to their prior identity through the enterprise person key (Chapter 04). The provisioning service matches incoming records to existing users on a configured attribute pair (by default `externalId` to `employeeId`), so the key the feed sends decides whether a rehire re-links or creates a duplicate.[^aA-api-faqs] Manually granted access is not restored; it is requested again and reviewed.
- **Conversion** keeps the person and the key and re-derives every attribute from the new worker type. Manually assigned access tied to the old worker type is removed, privileged roles are reviewed, and a conversion from employee to contractor is treated as a risk case with a mandatory review.

::: {.callout-tip}
## Continue the book
[← Previous: Chapter 15 — External Partner Identity](15-external-partner-identity.md) · [Book index](index.md) · [Next: Appendix B — Security and Privacy Assessment →](appendix-b-security-and-privacy.md)
:::

[^aA-api-faqs]: Microsoft Learn, "Frequently asked questions about API-driven inbound provisioning" (scoping filters; matching attribute pair, by default `externalId` to `employeeId`), <https://learn.microsoft.com/en-us/entra/identity/app-provisioning/inbound-provisioning-api-faqs> (accessed Oct 20, 2026).
[^aA-gppa]: U.S. Office of Personnel Management, *Guide to Processing Personnel Actions*, November 2026 edition (Chapter 1, nature-of-action series; Chapter 15, Placement in Nonpay or Nonduty Status; Chapter 16, Return to Duty from Nonpay Status; Chapter 32, Corrections and Cancellations), <https://www.opm.gov/policy-data-oversight/data-analysis-documentation/personnel-documentation/processing-personnel-actions/guide_to_processing_personnel_actions.pdf> (accessed Nov 9, 2026).
[^aA-lcw-tasks]: Microsoft Learn, "Lifecycle Workflow built-in tasks" (Disable user account; Revoke all refresh tokens for user), <https://learn.microsoft.com/en-us/entra/id-governance/lifecycle-workflow-tasks> (accessed Oct 20, 2026).
[^aA-ap-approval]: Microsoft Learn, "Change approval and requestor information settings for an access package in entitlement management" (the manager is found from the user's Manager attribute), <https://learn.microsoft.com/en-us/entra/id-governance/entitlement-management-access-package-approval-policy> (accessed Oct 20, 2026).
[^aA-ms-quar]: Microsoft Learn, "Application provisioning in quarantine status" (causes; notification email; cycles reduced to daily; disabled after four weeks; escrow thresholds), <https://learn.microsoft.com/en-us/entra/identity/app-provisioning/application-provisioning-quarantine-status> (accessed Oct 25, 2026).
[^aA-ms-config]: Microsoft Learn, "Configure API-driven inbound provisioning app" ("If the Notification Email is left empty, then the provisioning goes into quarantine"), <https://learn.microsoft.com/en-us/entra/identity/app-provisioning/inbound-provisioning-api-configure-app> (accessed Oct 25, 2026).
[^aA-ms-accdel]: Microsoft Learn, "Enable accidental deletions prevention in the Microsoft Entra provisioning service" (over the threshold the job goes into quarantine until deletes are allowed or the cause is fixed), <https://learn.microsoft.com/en-us/entra/identity/app-provisioning/accidental-deletions> (accessed Oct 25, 2026).
