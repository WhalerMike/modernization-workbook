# Building Information Protection, Chapter 02 — The Baseline Export — narration script (practice copy)

## Slide 1 — Chapter 02: The Baseline Export

Welcome to Building Information Protection, a developer workbook in the Federal Modernization Workbook. This is Chapter 2: the baseline export. Every later check reads a file, not the tenant. The export is the one place the kit touches Purview, so it reads only, reads the right tenant, and says what it read. We'll start from the configuration baseline commands in the book Information Protection and Microsoft Learn's pages, read how the kit turns them into one export with a tenant check and a manifest, then walk two labs, the facts, the evidence and the dangers. The chapter has been reviewed and approved, and the code is illustrative, tested against fixtures.

## Slide 2 — Why one export, and why it only reads

Why one export? Because every later check reads a file, not the tenant. That makes the export the one place the kit touches Purview, so it has three jobs: it reads only, it reads the right tenant, and it says what it read. By the end of this chapter you can say which files a snapshot holds, which shell each came from, which optional reads were skipped and why, and that the snapshot came from the tenant the settings name. It's for the developer who owns the export and the operator who schedules it.

## Slide 3 — What the configuration baseline gives you

Start from what the book Information Protection already gives you. Its configuration baseline is three blocks of commands that write nine JSON files. The first connects to Security and Compliance PowerShell and exports labels, label policies, auto-labeling policies and rules, and D L P policies and rules. The second connects to Exchange Online PowerShell for the I R M configuration and audit status. The third connects to the A I P Service module for the Rights Management configuration. Microsoft Learn explains two choices. Audit status is read in Exchange Online, because in Security and Compliance PowerShell the ingestion setting always reads false. And Learn says you must use PowerShell to see the full protection configuration, which is the only way to see the super user state.

## Slide 4 — What the three blocks leave to you

What do the three blocks leave to you? First, which tenant answered: the blocks connect and read, and nothing checks the tenant. Second, the reads the checks need beyond the nine files. There are seven more: the sensitive information type catalog, the policy configuration for co-authoring, audit retention policies, role group members, mail flow rules, the message encryption configuration and, optionally, content explorer counts. Third, one shell at a time. The book's blocks disconnect between shells, and the export does the same, in the same order. And fourth, a record of the export: which reads ran, how many items each returned, and which optional reads were off.

## Slide 5 — Runners: the same code reads a tenant or a fixture

The export calls cmdlets through a runner, so the same code reads a tenant or a fixture. The live runner connects to each shell, delegated with the settings' admin account, or app-only with a certificate for the two Exchange module shells, as Learn's app-only page describes. After each Exchange module connection it reads the connection information, and if the tenant I D isn't the settings' tenant, it stops: nothing was read. The Rights Management read runs delegated only, because Learn's Connect A I P Service page doesn't settle certificate sign-in clearly. The fixture runner reads a file per cmdlet instead, and logs each connect, read and disconnect, so a test can show the shells run one at a time.

## Slide 6 — The export: one shell at a time

The export itself runs every read in the calls file for one shell, disconnects, and moves to the next: Security and Compliance, then Exchange Online, then the A I P Service module. Two reads expand. Role group members run once for each role group the role register names. And content explorer counts run once for each sensitive information type the class register names that's in the catalog the export has just read, in each workload: Exchange, OneDrive and SharePoint. The kit keeps the total count Learn's page describes. A type the tenant doesn't have isn't sent; Chapter 3 reports it. The snapshot folder gets one JSON file per read, and a manifest with the tenant, cloud, mode, each read's status and count, and every file's hash.

## Slide 7 — The tests, and what the fixtures can't prove

The chapter's tests pin the export's behavior. It connects one shell at a time and disconnects each. It writes every declared file, and the tenant in the manifest. It reads the same items as the committed November snapshot. It counts only types the tenant has. And it skips an optional read the settings turn off, and says so. One caution. Lab 1 reads a fictional fixture tenant, and the fixtures' property names follow the cmdlets' parameter names on Learn, because Learn doesn't list the cmdlets' output properties. Lab 2 is where a real export shows the real names. The kit hasn't been run against a production tenant.

## Slide 8 — Who owns the export, who schedules it

Who's involved? The developer owns the export, the runners and their tests; when a real property name differs from the fixtures', that's a change to the kit, made with a test. The operator schedules the export, signs in with the read roles through Privileged Identity Management, and keeps the modules at the versions Learn requires. The security officer reviews the list of reads with the operator, and keeps the dated snapshot and its manifest, committed with the change ticket. And everyone treats the snapshot with care: it names groups, label rights and super users, so it's kept with the system security plan's access.

## Slide 9 — Lab 1: list every read without connecting

Lab 1 needs PowerShell 7 with Pester, in the kit's folder, with a results folder for this run. Step 1 lists every read, its shell, its file and its role, without connecting. Sixteen reads, in the order the export runs them: eleven in Security and Compliance, four in Exchange Online, and one in the A I P Service module. The file column is the book's nine file names plus seven more. The roles are where least privilege starts; the agency confirms them.

## Slide 10 — Lab 1: export the fixture tenant

Step 2 exports the fixture tenant through the same code path a live run uses. One line per read: Security and Compliance first, then Exchange Online, then Rights Management. Nine labels, four D L P policies, and nine content counts, which are three types the tenant has, in three workloads. The last line says sixteen files were exported, in fixture mode, from the Contoso tenant, and names the run's snapshot folder.

## Slide 11 — Lab 1: the manifest's record, and the tests

Step 3 reads the manifest's record of the reads: the shell, the cmdlet, the status and the count. Every read says read. If the Rights Management read were turned off in the settings, its line would say skipped, and the file wouldn't be there, so the record says what didn't run as well as what did. Step 4 runs the chapter's tests: eight pass, none fail. The run's results stay in its own folder; there's nothing to clean up.

## Slide 12 — Lab 2: export a test tenant

Lab 2 uses a test tenant, never production, with PowerShell 7.6 or later, Exchange Online Management 3.10 or later, and A I P Service 3.1 or later, the versions Learn requires. Sign in with an account that holds the read roles through Privileged Identity Management. Step 1 installs the modules if they aren't there. Step 2 exports the test tenant; you sign in three times, once per shell. If it stops saying it connected to another tenant, the account signed in to the wrong tenant, and nothing was read. Step 3 compares the real property names on a label with the fixtures'. A name that differs is a change to the kit, made with a test. Step 4 backs it out: keep the snapshot with the system security plan's access, or delete it.

## Slide 13 — The facts the code depends on

These are the facts the code depends on, all from Microsoft Learn. Get Label runs only in Security and Compliance PowerShell, and a switch expands label actions into properties. Export Content Explorer Data returns a total count and paging fields, one type or label per call. Exchange Online Management 3.10 and later need PowerShell 7.6, and A I P Service needs 3.1 for PowerShell 7.4 and later. App-only sign-in takes a certificate thumbprint, an app I D and the primary on-microsoft domain, and the thumbprint works only on Windows. And Connect A I P Service's syntax lists no certificate parameter set, while one of its examples uses a certificate, so the kit keeps that read delegated.

## Slide 14 — Federal requirements and the evidence

Here's what the export proves, against NIST's control catalog. The dated snapshot folder and its manifest, committed with the change ticket, support configuration change control and continuous monitoring. The chapter pairs them with one of FedRAMP's Key Security Indicators. It also explains an indicator it leaves out: the requirements mapping in Governance, Drift and Evidence ties that one to the baseline configuration controls, not to these two, so this row doesn't name it. The export supports these controls; the agency's assessor decides whether a control is satisfied.

## Slide 15 — Dangers, and the guard for each

What can go wrong? Two Exchange module shells open at once, with cmdlets of the same name. The guard is one shell at a time, disconnected before the next. An export from the wrong tenant: the connection's tenant is checked against the settings before any read. A snapshot left in a public place: it names groups, rights and super users, so it's kept with the system security plan's access. And a property name that differs from the fixtures: Lab 2's comparison finds it, and the fix is a kit change with a test, never a silent default.

## Slide 16 — Done when: the chapter's checklist

Here's what done looks like. The modules at the versions Learn requires, on the operator's workstation. The list of reads reviewed with the security officer. A test-tenant export with the tenant check passing. And the real property names compared with the fixtures'. Next, Chapter 3 is the data inventory: it checks the class register against the tenant's type catalog, and summarizes the counts this export took. Thanks for watching.
