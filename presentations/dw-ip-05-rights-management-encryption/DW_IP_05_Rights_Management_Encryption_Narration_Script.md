# Building Information Protection, Chapter 05 — Rights Management and Message Encryption — narration script (practice copy)

## Slide 1 — Chapter 05: Rights Management and Message Encryption

Welcome to Building Information Protection, a developer workbook in the Federal Modernization Workbook. This is Chapter 5: Rights Management and message encryption. The recovery procedure ends by turning the super user feature off. The check is there for the day someone forgets the last step. We'll start from the guide's validate steps, read what the protection check writes, from the Rights Management service to each mail flow rule and co-authoring on encrypted files, and walk two labs: one on fixtures that finds four faults, and one against a test tenant just after a rehearsed recovery. The chapter has been reviewed and approved; the code is illustrative, tested against fixtures.

## Slide 2 — Why the super user check can't wait

Why does this chapter need code? Because of one setting. The super user feature is a standing ability to decrypt everything. The recovery procedure turns it on for a recovery and ends by turning it off, and the check is there for the day someone forgets that last step. It's the one check in this chapter that can't wait for the monthly run. By the end, you can say whether anyone can decrypt everything right now, and whether each approved message scenario encrypts as designed. It's for the developer who owns the protection checks, and the platform owner who runs recovery.

## Slide 3 — What the guide and Microsoft Learn give you

Here's the starting point. For Rights Management, the guide reads the service, the super user feature and the super user list, and passes on enabled, disabled, and nobody listed. For message encryption, it reads the I R M configuration, runs the I R M test, and lists the mail flow rules: licensing on, an overall result of pass, and each scenario's rule enabled and enforcing. For co-authoring, it reads one policy setting, which must be true. Microsoft Learn adds a detail that shapes the recovery procedure: turning the super user feature off doesn't remove anyone from the super user list, so the procedure removes them too. And Learn's G C C pages list message encryption, advanced message encryption and mail flow rules as available.

## Slide 4 — What the guide leaves to you

What does the guide leave to you? First, the super user state in one read. Microsoft Learn's configuration cmdlet for the Rights Management service returns whether super users are enabled, and who they are, with the rest of the configuration, so the export already holds it. Second, what each mail flow rule should be. The plan gives each rule a stage, audit, enforce or retired, and the template it applies, as the book Information Protection stages them: a rule starts in audit mode and moves to enforce. Third, the I R M test stays manual. It sends a test message between two mailboxes, so it isn't a read of configuration, and the kit leaves it to the guide.

## Slide 5 — What the protection check writes

The protection check writes one row per check. Three for Rights Management: the service's state, the super user feature, which the plan has disabled at rest, and the super user list, which should be empty. If the Rights Management read was turned off, the first row is information only, and says to run the guide's gate by hand. One row for the I R M settings the plan names. One per message encryption configuration, for its planned properties, such as one-time passcodes on and social I D sign-in off. One per planned mail flow rule, for its state, its mode and its template. And one for co-authoring on encrypted files. The rule table is written alongside.

## Slide 6 — A mail flow rule's stage and its mode

Here's how a rule's stage becomes something the check can read. Microsoft Learn gives mail flow rules test modes: audit, and audit and notify, test a rule; enforce acts. So a rule the plan has at the audit stage must be enabled, in either test mode. A rule at the enforce stage must be enabled, in enforce. And a retired rule must be disabled. The check compares the template too, so a rule that enforces the wrong protection fails as well. A rule left in audit after its ring is exactly what these rows catch.

## Slide 7 — Who runs recovery, and what isn't yet specified

Who's involved? The developer owns the protection checks. The platform owner runs recovery, and recovery's last step turns the super user feature off and, because turning it off doesn't empty the list, removes the super users too. The information system security officer keeps the results, the rule table, and the privileged identity management activation history for each recovery. One caution from the chapter. Microsoft Learn's G C C page doesn't yet specify whether the super user feature is available, so confirm it in the test tenant before the recovery procedure depends on it.

## Slide 8 — Lab 1: run the protection check

Lab 1 runs on the kit's fictional fixtures, with no tenant. In PowerShell 7, in the kit's folder, make the run's results folder, then run the protection check. Eight rows, and four fail. The super user feature is enabled: a standing ability to decrypt everything, and the message says to run the recovery procedure's last step, or explain the open recovery ticket. And recovery dot operator is still a standing super user: the last step of a recovery wasn't run. Social I D sign-in is on, which the program turned off. And the partner Do Not Forward rule is still in audit, though its stage is enforce. The service, the I R M settings, the external encryption rule and co-authoring pass.

## Slide 9 — Lab 1: the mail flow rule table, and the tests

Step 2 reads the mail flow rule table. Two rules, both at the enforce stage and both enabled. The external encryption rule is in enforce mode, applying the Encrypt template. The partner Do Not Forward rule applies the right template, but it's still in audit mode, so it tests and doesn't act. That's the fault. Step 3 runs the chapter's tests, which cover the faults and the case where Rights Management wasn't read: two passed, none failed. Nothing to clean up; the results stay in the run folder.

## Slide 10 — Lab 2: a test tenant after a rehearsed recovery

Lab 2 uses a test tenant, never production, where the book's recovery procedure has been rehearsed. Your settings file turns the Rights Management read on. Export and check. After a completed recovery, the super user rows pass. Run it again during a rehearsal, after the feature is enabled and before the last step, and they fail: that's the check working. Then run the test the kit leaves to you: in Exchange Online PowerShell, the I R M test between two test mailboxes, and disconnect. Back it out by removing the output folder; nothing changed in the tenant.

## Slide 11 — Federal requirements and the evidence

Here's what this check supports, from NIST's control catalog: key establishment and management, cryptographic protection, protection of information at rest, and transmission confidentiality and integrity; and, for recovery, separation of duties and least privilege. The chapter lines these up with three of FedRAMP's key security indicators, shown on the slide. The information system security officer keeps the results, the mail flow rule table, and the privileged identity management activation history for each recovery. The check supports these controls; the assessor decides.

## Slide 12 — Dangers, and the guard for each

What can go wrong? The super user feature left on after a recovery. The two super user rows catch it, and the drift run in Chapter 8 raises it to priority one. A rule left in audit after its ring: the mail flow rule rows, checked by stage, catch that. And treating the service row's information result as a pass. It isn't one. It means the Rights Management read was off, so run the guide's gate by hand.

## Slide 13 — Done when: the chapter's checklist

Here's what done looks like. The plan's Rights Management, I R M, message encryption, mail flow rule and policy settings are filled from the decision records. The Rights Management rows pass after a rehearsed recovery. And the I R M test passes, and is filed with the export. Next, Chapter 6 turns to D L P and auto-labeling: each policy held to the stage its approval gave it, and every exception held to the register. Thanks for watching.
