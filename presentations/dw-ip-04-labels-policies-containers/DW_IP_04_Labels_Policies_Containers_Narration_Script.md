# Building Information Protection, Chapter 04 — Labels, Policies and Containers — narration script (practice copy)

## Slide 1 — Chapter 04: Labels, Policies and Containers

Welcome to Building Information Protection, a developer workbook in the Federal Modernization Workbook. This is Chapter 4: labels, policies and containers. A label is a promise about who can open the content. When the rights quietly grow by one person, the label still says the same thing on the screen. The guide's pass is that the export matches the design table, and this chapter's code makes that comparison line by line. We'll start from the guide's validate step, read what the label check writes, and walk two labs: one on fixtures that finds four faults, and one against a test tenant. The chapter has been reviewed and approved; the code is illustrative, tested against fixtures.

## Slide 2 — Why the labels need a line-by-line check

Why does a label need code behind it? Because a label is a promise about who can open the content, and nothing on the screen changes when that promise quietly widens. By the end of this chapter you can say, label by label and policy by policy, where the tenant differs from the design: the taxonomy and the publishing table in the book Information Protection. It's written for the developer who owns the label checks, and for the platform owner who keeps the plan the export is checked against.

## Slide 3 — What the guide and Microsoft Learn give you

Here's the starting point. The guide's gate 2 lists the labels by priority and saves them; gate 3 lists each label policy with its labels, scope, exclusions and settings. Both passes are a comparison with the design: one row per designed label, in order, with no extra label, and each policy as designed. Microsoft Learn adds the details the code depends on. A label's rights are written as identity, colon, rights, for users, mail-enabled groups or domains. Default and mandatory settings are set per policy, and the default label is named by its GUID. And Learn's G C C planning page lists manual and mandatory labels, and labels for groups and sites, as available.

## Slide 4 — What the guide leaves to you

What does that leave to you? First, the design as data: the plan holds the design table, its labels and its label policies. Second, rights holders. A label's rights are a list of identity and rights pairs, so the check compares the identities, and a person added beside the holders group fails. The book Information Protection says rights go to groups or the domain, never to individuals, and Microsoft Learn notes that Rights Management doesn't support security groups that aren't email-enabled. Third, the default label settings in a policy carry a label's GUID, not its name, so the check resolves names to GUIDs from the same export.

## Slide 5 — What the label check writes

The label check reads the plan and the snapshot and writes one row per check. One row per planned label: does it exist, by name, display name or GUID; is encryption on or off; what's the header text; who holds the rights; and any other property the plan names. A label the plan doesn't have fails, and the message carries the book's rule: unpublish it, or add it to the plan with a decision record, but never delete it. Another row checks the priority order. Then one row per planned policy: its labels, missing and extra, its scope, its exclusion group and each planned setting, and a last row for the policies' order. The label table is written alongside.

## Slide 6 — Container labels and the settings a policy holds

Two parts of the check deserve a closer look. Container labels, the labels for sites and groups, carry properties the plan names, such as whether guests are allowed in, and the check compares each one exactly as written. And a policy's settings. Microsoft Learn sets the default label and mandatory labeling per policy, through its advanced settings, and names the default label by its GUID. So the plan names the label for documents, for Outlook and for Teams, and the check turns each name into the GUID the export holds before comparing. Mandatory labeling, for documents and for Teams, is compared like any other setting.

## Slide 7 — Who keeps the plan, and what the code doesn't do

Who's involved? The developer owns the label checks. The platform owner keeps the plan, and fills it from the design table and the decision records, never by copying the tenant. Every failing row is either a plan to correct, or a label to change through the book's procedure, under a change record. Two cautions from the chapter. Microsoft Learn's pages for the two listing cmdlets don't list their output properties, so the fixtures use the parameter names, and Chapter 2's second lab is where you confirm them. And the check reads the design. It doesn't test that a label behaves, that a holder can open it and a non-holder is refused. Those are the book's manual tests.

## Slide 8 — Lab 1: run the label check

Lab 1 runs on the kit's fictional fixtures, with no tenant. In PowerShell 7, in the kit's folder, make the run's results folder, then run the label check. Thirteen rows, and four fail. The C U I specified tax label's rights go to the holders group and to one person, j dot doe, whom the plan doesn't have. The C U I Specified site label lets guests in, where the plan says it shouldn't. A legacy label, Confidential, is in the tenant but not in the plan, and the message says unpublish it or add it with a decision record, never delete it. And the production policy no longer publishes the C U I Specified site label. The priority order passes, and so do the defaults.

## Slide 9 — Lab 1: the label table

Step 2 reads the label table the check wrote. Eight labels, in priority order from zero to seven: three for content without encryption, two that encrypt, and three site labels. C U I Basic encrypts, with the header C U I and rights to the whole domain. The C U I specified tax label encrypts too, and its rights column is where the fault shows: the holders group, and beside it, one person. That's exactly the kind of change that leaves the label looking the same on the screen. This table, with each label's findings, is what the evidence keeps.

## Slide 10 — Lab 1: a policy's settings, and the tests

Step 3 shows a policy's settings the way the export holds them: five strings, each a key and a value. Mandatory labeling is on. The default label for documents and for Outlook is one GUID, and the default for Teams is another. The plan names three of these by label name, and the check resolves each name to its GUID from the same export: here, Internal and Internal site, so the defaults pass. Step 4 runs the chapter's tests, which cover the four faults and the GUID resolution: two passed, none failed. Nothing to clean up; the results stay in the run folder.

## Slide 11 — Lab 2: compare a test tenant with its plan

Lab 2 uses a test tenant, never production, where the taxonomy has been built following the book Information Protection. Your settings file names your plan, filled from the design table. Export the test tenant, then compare the export with the plan. Every failing row is either a plan to correct, or a label to change through the book's procedure, under a change record. And never delete a label to make the extra-label row pass. Back it out by removing the output folder: the check only reads, so nothing changed in the tenant.

## Slide 12 — Federal requirements and the evidence

Here's what this check supports, from NIST's control catalog: security and privacy attributes, media marking, access enforcement, and information sharing. The information system security officer keeps the label table and the results, with the plan they were checked against. The row names no key security indicator. The chapter checked the pairings in the book Governance, Drift & Evidence, and the indicators it considered don't list these controls, so none is named. And as always, the check supports these controls; the agency's assessor decides whether a control is satisfied.

## Slide 13 — Dangers, and the guard for each

What can go wrong? Deleting a label to clear the extra-label failure. Don't: unpublish it, or add it to the plan, because content keeps the label's meaning. Changing a container label's group settings after it's published. The change isn't applied to groups that already carry the label, as the book Security Operations and Telemetry explains, so plan a new label instead. And copying the plan from the tenant. Then the check passes by definition, and proves nothing. Fill the plan from the design table and the decision records.

## Slide 14 — Done when: the chapter's checklist

Here's what done looks like. The plan's labels and policies are filled from the design table. The label and policy rows pass on the test tenant, or each failure has a change record. And the label table is filed as the configured evidence for security attributes and media marking. Next, Chapter 5 turns to the protection side: the Rights Management service, the super user feature, message encryption, and the mail flow rules. Thanks for watching.
