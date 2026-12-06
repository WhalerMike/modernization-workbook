# Building Information Protection, Chapter 08 — Drift, Metrics and the Monthly Evidence Run — narration script (practice copy)

## Slide 1 — Chapter 08: Drift, Metrics and the Monthly Evidence Run

Welcome to Building Information Protection, a developer workbook in the Federal Modernization Workbook. This is Chapter 8: drift, metrics and the monthly evidence run. Drift is a difference no one can explain. The audit log says who changed it; the drift run says that nobody approved it. We'll start from the drift signals and metrics the program sets, read the code that compares two exports, the monthly run and the evidence chain, and walk two labs, including a month with six unexplained changes. The chapter has been reviewed and approved; the code is illustrative, tested against fixtures.

## Slide 2 — Why drift needs a ticket to pass

Why does drift need a ticket to pass? Because a change in itself isn't the problem; a change nobody approved is. The audit log says who changed something. The drift run says that nobody approved it. By the end of this chapter you can say what changed in Purview this month, which changes were approved, what the metrics are, and that the evidence hasn't been altered since it was recorded. It's for the developer who owns the monthly run, and the security officer who files its evidence.

## Slide 3 — The six drift signals to watch first

The Information Protection book defines drift as any difference between today's export and the last approved one that no change ticket explains. It names six signals to watch first, because each weakens protection quietly. A policy back in a test mode, or disabled. A label's rights widened, or its encryption turned off. A label removed from a policy, or a scope narrowed. The super user feature turned on. Audit turned off. And a Copilot policy changed. The Governance, Drift and Evidence book owns the drift engine itself, and its severity ladder.

## Slide 4 — Twelve metrics, and “not measured”

The same chapter lists twelve metrics, and sets one rule: a metric that depends on a feature the tenant isn't licensed for, or that its cloud doesn't have, is reported as not measured, never as zero. Microsoft Learn adds one fact the code depends on: changes to auditing are themselves audited, so a search for the audit configuration operation finds them. And keep this in mind: the drift run is a backstop, not the first alarm. The audit log records Purview changes as they happen, and a detection for a policy-mode change belongs with the Security Operations and Telemetry book.

## Slide 5 — What Chapter 12 leaves to you

What does that leave to you? Three things. The comparison itself, item by item and property by property, for each exported file. What explained means. The kit's change list names a ticket, the file, the item and the approval date, and a difference is explained only when a ticket for that file and item was approved between the two exports. And which metrics the configuration can give at all. Most of the twelve need alert dispositions, test records or content data, not configuration.

## Slide 6 — The drift code: signals, severity, tickets

Here's the drift code. A configuration file lists, for each exported file, the properties compared, and the signal each difference raises, with its severity from the ladder. P 1 halts and alerts; P 2 goes to the platform owner within a business day. Two refinements: a D L P policy leaving enforcement raises enforcement off, and the super user feature turning on, a super user appearing, or audit turning off all raise P 1. A change to any policy the plan lists as a Copilot policy raises the Copilot signal. Then one drift row per difference: pass with the ticket that explains it, fail with the signal's action when none does.

## Slide 7 — The monthly run and the metrics it computes

The monthly run runs every check from Chapters 1 to 7, then drift, then the metrics. For each check, plan conformance is the passing rows out of all the passing and failing rows. Three of the twelve metrics come from the run: synthetic events found in time, unexplained drift, and expired exceptions. The other nine are reported as not computed by the kit, each with where its data comes from. That's the rule from the program: never a zero for something nothing measured.

## Slide 8 — The evidence record and the chain

With an evidence path, each run folder is recorded. The record holds the step's controls and indicators, taken from the kit's requirements file, which carries the guide's pairs. It holds the run's own check result. And it holds every file's hash, and the hash of the record before it, so the records form a chain. The evidence check verifies the folder and the chain. Add the test stage, and it also asks whether every step the test stage needs has a record whose run passed. The evidence tests and the chapter's tagged tests cover it.

## Slide 9 — Who runs the month, who answers the drift

Who's involved? The developer owns the monthly run. The platform owner gets P 2 drift within a business day, and keeps the change list up to date with every Purview change, by file and item. The security officer files the evidence, and checks the folder before it goes to the assessor. And a drift that weakens C U I protection isn't routine: it goes to the authorizing official as a possible significant change.

## Slide 10 — Lab 1: compare October with November

Lab 1 needs PowerShell 7 point 1 or later with Pester 5, and a run folder, as in the earlier chapters. Step 1 compares October's approved export with November's. Step 2 reads the differences. Eight of them. Two pass, because a ticket explains them: one widened the C U I Basic label's rights to tenant users, and one set the information protection audit retention to a year. Six fail with no ticket. And two of those are P 1: the super user feature turned on, with a standing super user added.

## Slide 11 — Lab 1: the six differences no ticket explains

Here are the six that fail. The retired D L P policy is back in simulation. Auto-labeling batch 2 was turned on. A person was added to the rights of the C U I Specified label. A label was dropped from the production label policy. And, at P 1, the super user feature was turned on, with a standing super user. Each failing row carries the signal's action. For the super user, it's a standing ability to decrypt everything, so disable it unless a recovery ticket is open.

## Slide 12 — Lab 1: run the month, with evidence

Step 3 runs the month, with evidence: every check, drift and the metrics, each recorded. Nine runs, nine records. Every check reports failures, because the fixtures carry the faults the earlier chapters found: one in access, four in labels, four in protection, six in drift, and so on. Only the metrics run passes its own check.

## Slide 13 — Lab 1: read the metrics

Step 4 reads the metrics. Plan conformance per check: two of three for access, nine of thirteen for labels, four of five for audit. Then the three the kit computes. Two synthetic events of three found in time; that's the late event from Chapter 7. Six unexplained drifts. One expired exception of three. And then the nine metrics the kit says plainly it doesn't compute, each with where its number lives: the site list, content explorer, alert dispositions, the alert queue's timestamps, the quarterly test records. Never as zero.

## Slide 14 — Lab 1: the chain, the go/no-go, the tests

Step 5 checks the evidence. Thirty-eight files match their hashes, and the nine records form an unbroken chain. Then it asks for the test stage's go or no-go, and that fails. The pre-flight and export steps have no record in this folder, and every check that ran found something. The command exits with an error. A run that found problems is evidence, but it isn't a go. Step 6 runs the evidence tests: fifteen pass, none fail. Nothing to clean up; the run's results stay in its own folder.

## Slide 15 — Lab 2: a month in a test tenant

Lab 2 uses a test tenant, never production, and two exports at least a day apart. Between them, change one policy's mode under a test change record, and add that record to your change list. Compare the two exports: the policy change passes, with your ticket. Now remove the ticket from the change list and run it again: it fails. Then run the month with evidence, and check it. To back it out, return the policy to its earlier mode under the same test change record. The run itself changed nothing.

## Slide 16 — Federal requirements and the evidence

Here's what the run supports, from NIST's catalog: configuration change control, and continuous monitoring, with the one FedRAMP indicator the chapter pairs with them. The security officer keeps the drift file, the metrics, the records, the records index and the hash file. The chapter is careful here: it leaves out a second indicator, S V C A C M, because its related controls are C M 2 and its enhancements, not these two. The run supports these controls; the agency's assessor decides whether each is satisfied. The indicators are FedRAMP's, for cloud service providers; the agency uses them as a vocabulary for its own evidence.

## Slide 17 — Dangers, and the checklist

Last, the dangers. A ticket written after the fact to clear drift: the ticket must be approved between the two exports. A metric shown as zero when nothing measured it: the kit says not computed, and names the source. Evidence edited after it was recorded: the hash file and the record chain, so the check fails on any change. And a drift that weakens C U I protection handled as routine: it goes to the authorizing official. The checklist: keep the change list, schedule the monthly run, explain or reverse unexplained drift within a business day, and check the evidence before the assessor sees it. Next, Chapter 9: deploying to test and production. Thanks for watching.
