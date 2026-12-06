# Building Information Protection, Chapter 03 — The Data Inventory — narration script (practice copy)

## Slide 1 — Chapter 03: The Data Inventory

Welcome to Building Information Protection, a developer workbook in the Federal Modernization Workbook. This is Chapter 3: the data inventory. A class nobody owns, or one the tenant has no way to find, is a label waiting to be applied to nothing. So this chapter checks the class register against the tenant's own type catalog, and counts where the content is, so the rollout can start where the data is. We'll start from the guide's Validate step, read how the kit checks the register and summarizes the counts, then walk two labs, the facts, the evidence and the dangers. The chapter has been reviewed and approved, and the code is illustrative, tested against fixtures.

## Slide 2 — Why check the class register

Why check the register at all? Because a class nobody owns, or one the tenant has no way to find, is a label waiting to be applied to nothing. The register can look complete on paper and still name a type the tenant doesn't have. So by the end of this chapter you can say, for each class, whether it has an owner and a label, whether every type that finds it exists in the tenant, and how much content those types find in Exchange, OneDrive and SharePoint. It's for the developer who supports the policy owners' class register.

## Slide 3 — What the guide's Validate step gives you

Start from what the guide already gives you. Its first gate's Validate step exports the sensitive information type catalog to a file, and counts one type in one workload with Export Content Explorer Data. The pass is that every type the register names is in the catalog, and a count returns for each. And the book Information Protection has a paging loop, in its data inventory chapter, that exports the items themselves.

## Slide 4 — What the Validate step leaves to you

What does that leave to you? First, the register as data. The class register is a document, and the check needs it as rows. Second, counts, not items. The rollout needs to know where to start, not every file name, so the kit keeps the total count per type and workload, and leaves the item export to the book's paging loop when an owner asks for it. Third, G C C. Microsoft Learn's G C C deployment plan says content explorer is available, and Teams data in content explorer is in development. So the counts cover Exchange, OneDrive and SharePoint.

## Slide 5 — The class register as data

Here's the register as data. The template class register has four columns: the class, its owner, which is a role, its label, and the sensitive information types that find it, separated by semicolons. With the inventory read turned on in the settings, the export from Chapter 2 counts each type the catalog has, in each workload. So by the time the inventory check runs, the counts are already in the snapshot.

## Slide 6 — The inventory check: one row per class

The inventory check writes one row per class. It fails when the class has no owner or no label, or names a type that isn't in the tenant's catalog. That could be a misspelling, a type never imported, or a type for another cloud. It warns when the class names no type at all: the class is labeled by default or by hand, not found by detection, and that's a decision for the owner to record. Otherwise it passes, with the total and the count per workload. A second file, the inventory file, keeps one row per class, type and workload, and the chapter's test checks the two faults and the counts.

## Slide 7 — Who owns the classes, who keeps the count

Who's involved? The policy owners own the class register. A failing row is a register fix for them, an owner, a label or a type name, and a class found by default labeling is a decision for them to record. The developer supports the register: the template, the inventory check and its test. And the security officer keeps the inventory file with its date, and the class register. One caution: Lab 1 reads fictional fixtures, and content explorer counts are a snapshot of what the service had classified when the export ran. Read them as where to start, not as an exact census.

## Slide 8 — Lab 1: run the inventory check

Lab 1 needs PowerShell 7 with Pester, in the kit's folder, with a results folder for this run. Step 1 runs the inventory check on the November snapshot. The privacy class passes, with 5,576 items, most of them in SharePoint. The special tax class fails: it names Federal Tax Account Number, a type the tenant doesn't have, so the export didn't count it, though its taxpayer identification number counts are still there. The case records class fails because it has no owner. And the internal class warns: it's found by the default label, not by detection. One pass, two fail, one other.

## Slide 9 — Lab 1: where the content is, and the test

Step 2 reads where the content is: one row per class, type and workload. Most of the privacy class's Social Security numbers, 3,874 of them, are in SharePoint. That's why the first auto-labeling batch, in Chapter 6, is SharePoint sites. The case records class is the same shape: almost all of it in SharePoint, none in Exchange. Step 3 runs the chapter's test: one passes, none fail. The run's results stay in its own folder; there's nothing to clean up.

## Slide 10 — Lab 2: count a test tenant

Lab 2 uses a test tenant, never production, with some test content that holds a built-in type, such as the Social Security number type, using test values your security team keeps for D L P tests, never real numbers. The account needs the Content Explorer List viewer role as well as the read roles. Your settings file turns the inventory read on and names your test register. Step 1 exports with the counts. Step 2 runs the inventory check. Each class's row shows where its content is, and a failing row is a register fix for the policy owner: an owner, a label or a type name. Nothing changed in the tenant, so backing out is deleting the folder if you don't keep it.

## Slide 11 — The facts the code depends on

These are the facts the code depends on, all from Microsoft Learn. Content explorer and activity explorer are available in G C C, and Teams data in content explorer is in development. Content explorer has two roles of its own, List viewer and Content viewer, separate from the other Purview roles. And Export Content Explorer Data returns the total count in its first record, one type or label per call, which is why the export makes one call per type and workload.

## Slide 12 — Federal requirements and the evidence

Here's what the inventory proves, against NIST's control catalog. The dated inventory file and the class register support security categorization, information location, and the inventory of personally identifiable information. The chapter pairs them with one of FedRAMP's Key Security Indicators, and the security officer keeps both files. The check supports these controls; the agency's assessor decides whether a control is satisfied.

## Slide 13 — Dangers, and the guard for each

What can go wrong? A misspelled type in the register silently finds nothing. The guard is the inventory row, which fails on a type the catalog doesn't have. Counts read as a census. They're a dated snapshot of what had been classified, so say so in the record. And Content viewer granted just to read counts. Counts need only the List viewer role; Content viewer shows the items themselves.

## Slide 14 — Done when: the chapter's checklist

Here's what done looks like. The class register filled from the register in the book Information Protection, with an owner for every class. Every type the register names is in the tenant's catalog. And a dated count per class and workload, filed with the register. Next, Chapter 4 covers labels, policies and containers. Thanks for watching.
