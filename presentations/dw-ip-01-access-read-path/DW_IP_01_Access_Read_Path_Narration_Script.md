# Building Information Protection, Chapter 01 — Access and the Read Path — narration script (practice copy)

## Slide 1 — Chapter 01: Access and the Read Path

Welcome to Building Information Protection, a developer workbook in the Federal Modernization Workbook. This is Chapter 1: access, and the read path. Every check in this workbook reads through the same three shells. So first we prove they read the right tenant, and that the people who can see what Purview holds are the ones the role register names. We'll start from the guide's commands and Microsoft Learn, read how the kit declares every read, checks the settings and checks the role groups, then walk two labs, the evidence and the dangers. The chapter has been reviewed and approved, and the code is illustrative, tested against fixtures.

## Slide 2 — Why prove the read path first

Why start here? Because every later check reads through the same three shells, and a session connected to the wrong tenant returns a clean-looking answer. Nothing in that answer tells you it came from somewhere else. So by the end of this chapter you can say which cmdlet each file in a snapshot came from, in which shell, and with which role. You can say that a snapshot came from the tenant and cloud the settings name. And you can say whether the Purview role groups hold exactly the people the role register names. It's for the developer who owns the kit's read path, and the security officer reads the result as a review aid.

## Slide 3 — What the guide and Microsoft Learn give you

Start from what the guide and Microsoft Learn already give you. The guide's shells table names three shells: Security and Compliance PowerShell, Exchange Online PowerShell, and the A I P Service module. Learn's connection page says the first two need no connection address in Microsoft 365 or Microsoft 365 G C C, so a commercial test tenant and a G C C tenant connect the same way. And the guide's audit gate adds the role check that the book Information Protection asks for: Get Role Group Member, for each role group, such as the insider risk investigators.

## Slide 4 — What the guide leaves to you

What does that leave to you? First, which tenant answered. Learn's Get Connection Information returns each connection's tenant I D, and whether it's a Security and Compliance session; the kit compares that with the settings before it reads anything, as Chapter 2 shows. Second, what right means for a role group. Learn's wording supports adding security groups to Purview role groups only in commercial organizations, and G C C is unclear. So in G C C the program assigns individual users and keeps a role register. The register is the design; the export is what's there. Third, which role each read needs. The guide names roles per gate; the kit keeps them per cmdlet, so a reviewer sees the whole read path at once.

## Slide 5 — Declared reads: config/calls.json

Here's how the kit declares its reads. One file, config slash calls dot json, lists every read the export runs, in order. Each has its cmdlet, the shell it runs in, the file it writes, a role that can run it, and its Microsoft Learn page. Every one is a Get or an Export cmdlet, and a test fails if one isn't. Two reads are optional and run only when the settings turn them on: the Rights Management configuration, and the content explorer counts. And one function, Get I P Required Permission, prints the whole table, which is what Lab 1 reads.

## Slide 6 — The settings: a named cloud and a real tenant

The settings come next. Read I P Settings reads one settings file per environment: lab, test or production. The cloud must be G C C or commercial. Anything else throws, and there is no default, so a run can't quietly assume a cloud. The tenant I D and tenant domain must be real values, not placeholders. And input paths resolve against the settings file's own folder.

## Slide 7 — The access check: three files

The access check, Invoke I P Access, writes three files. The results file has a settings row, a row that checks the snapshot's manifest names the settings' tenant and cloud, and one role row per role group in the register. The role groups file holds each finding, member by member: someone who holds the role but isn't in the register fails; someone in the register who doesn't hold it fails; an overdue review warns. The permissions file is the declared reads, for the security officer's record. Learn's Get Role Group Member page lists no output properties, so the kit matches a member by sign-in name, address or name. The chapter's tests pin all of this.

## Slide 8 — Who keeps the register, who reads the result

Who's involved? The developer owns the kit's read path: the declared reads, the settings and the access check, with their tests. The security officer keeps the role groups file, the permissions file and the role register as evidence. And the register itself is filled from the insider risk charter, with approved-by and review-by columns that say who approved each entry and when it's due for review. One caution: Lab 1 reads fictional fixtures, and the kit hasn't been run against a production tenant. Treat the result as a review aid for the security officer, not as the authority on who holds what.

## Slide 9 — Lab 1: run the access check on fixtures

Lab 1 needs PowerShell 7 with Pester, in the kit's folder, with a results folder for this run. Step 1 runs the access check on the November snapshot. The settings row passes: the lab environment, G C C, the Contoso tenant. The snapshot row passes, because the snapshot came from the settings' tenant. Then the role rows. The insider risk investigators role group fails: extra dot person holds the role but isn't in the register. And the communication compliance investigators group warns: that investigator's review date has passed. Two pass, one fails, one other. The last line names the run's access folder.

## Slide 10 — Lab 1: the findings member by member, and the tests

Step 2 reads the findings member by member. Two rows: the overdue review for the communication compliance investigator, and the person who holds the insider risk role but isn't in the register. Each is a change, either to the role group or to the register, under a change record. Step 4 runs the chapter's tests: eight pass, none fail.

## Slide 11 — Lab 1: what each file in a snapshot needs

Step 3 reads what each file in a snapshot needs. Sixteen reads: eleven in Security and Compliance PowerShell, four in Exchange Online PowerShell, and one in the A I P Service module. Each line names its cmdlet and a role that can run it: Compliance Administrator for most of the Security and Compliance reads, Organization Management or view-only roles for Exchange, Content Explorer List viewer for the counts, and Global Reader for the Rights Management configuration. The Out String width keeps the role column whole in a narrow window.

## Slide 12 — Lab 2: the same check on a test tenant's export

Lab 2 uses a test tenant, never production, and an account that holds the read roles in the calls file through Privileged Identity Management. Your settings file names the test environment, the tenant's I D and domain, and a role register that names the test tenant's role groups. Step 1 exports the tenant, which Chapter 2 explains. Step 2 runs the access check on that export. The snapshot row passes, and each failing role row is a member to remove or a register entry to add, under a change record. The check changed nothing in the tenant, so backing out is deleting the folder, unless you keep it as evidence.

## Slide 13 — The facts the code depends on

These are the facts the code depends on. Security and Compliance and Exchange Online need no connection address in Microsoft 365 or Microsoft 365 G C C. Get Connection Information returns the tenant I D, the state, and whether the session is Security and Compliance, from module version 3 onward. Get Role Group Member takes an identity, and its page lists no output properties. And on security groups in Purview role groups, Learn's wording supports them only in commercial organizations, and G C C is unclear, so the program uses individual users and a register, as the book Information Protection describes.

## Slide 14 — Federal requirements and the evidence

Here's what this check proves, against NIST's control catalog. The role groups file, the permissions file and the role register support separation of duties and least privilege. The chapter pairs them with one of FedRAMP's Key Security Indicators. Those are written for cloud service providers, so the agency uses them as a vocabulary for its own evidence. The security officer keeps all three files. The check supports these controls; the agency's assessor decides whether a control is satisfied.

## Slide 15 — Dangers, and the guard for each

What can go wrong? A clean answer from the wrong tenant. The export stops when the connected tenant isn't the settings' tenant, and the snapshot row checks the snapshot again. A reader role held standing. Hold the read roles through Privileged Identity Management, as the book Access and Privilege describes, so the export runs only while the role is active. And the register drifting from the charter. The register's approved-by and review-by columns guard that, and the role rows warn when a review is overdue.

## Slide 16 — Done when: the chapter's checklist

Here's what done looks like. Settings for each environment, with the cloud and the tenant filled in. The read roles in the calls file assigned through Privileged Identity Management to the operator account. The role register filled from the insider risk charter. And the access check passing on the test tenant's export. Next, Chapter 2 is the baseline export: the one place the kit touches Purview. Thanks for watching.
