# Building Information Protection, Chapter 09 — Deploying to Test and Production — narration script (practice copy)

## Slide 1 — Chapter 09: Deploying to Test and Production

Welcome to Building Information Protection, a developer workbook in the Federal Modernization Workbook. This is Chapter 9: deploying to test and production. The kit never writes to Purview, so deploying it is about trust in what it reads: the right tenant, the right versions, the right account, and evidence that test passed before production starts. We'll read the settings template, the preflight's six checks and the scheduled run, then walk two labs. The chapter has been reviewed and approved. The code is illustrative: the runbook's tests use stand-in modules and a fixture tenant, and it hasn't been run against a live tenant.

## Slide 2 — Why deploying a read-only kit is about trust

Why is deploying a read-only kit worth a chapter? Because the kit never writes to Purview, so what you're deploying is trust in what it reads. The right tenant, the right module versions, the right account, and evidence that the test stage passed before production starts. By the end of this chapter, the monthly run happens in test under a change record, its evidence passes the test stage's go or no-go, and production can start from that evidence.

## Slide 3 — App-only for the schedule, delegated for one read

Here's where the design starts. The guide runs the baseline export monthly, under a read-only role. The Information Protection book adds that an unattended schedule uses app-only authentication with a certificate, as Microsoft documents, registered as a workload identity with an owner. Microsoft Learn's app-only page gives the two connection commands, the primary on-microsoft dot com domain as the organization, and the certificate thumbprint, on Windows only. But Learn's page for the Rights Management connection doesn't give certificate sign-in clearly, so that one read stays delegated. A scheduled app-only run turns it off, and the operator runs it by hand, under Privileged Identity Management.

## Slide 4 — What Microsoft Learn says about the modules

These are the facts from Microsoft Learn that the code depends on. App-only connections to Exchange Online and to Security and Compliance PowerShell take a certificate thumbprint, an app I D and the organization, which is the primary on-microsoft dot com domain, and the thumbprint works only in Windows. The Exchange Online module from version three point ten needs PowerShell seven point six. The Rights Management module needs version three point one for PowerShell seven point four and later. And the connection information command needs module version three or later.

## Slide 5 — One settings file per environment, no secrets

Each environment gets one settings file, copied from the template. It holds the environment, the cloud, the tenant, and either the operator's sign-in name or the app's I D. Then the certificate thumbprint and the organization, which reads to run, the output root, the last approved export, and the inputs. No secret is stored in it. The certificate stays in the Windows certificate store, and the file names it only by thumbprint.

## Slide 6 — The preflight's six checks

The preflight runs six checks. First, the settings and inputs: every input exists, and nothing is still a placeholder. Second, the Exchange Online module: version three or later, and not three point ten or later on PowerShell before seven point six. Third, the Rights Management module, version three point one or later, when that read is on. Fourth, the app-only certificate is in the store, and the organization is an on-microsoft dot com domain. Fifth, the output root is writable. And sixth, for production only: the test stage's evidence passes the test stage's go or no-go.

## Slide 7 — The scheduled run, and what each stage needs

The scheduled run does four things, all under one change record. It runs the preflight and records it as evidence, and if the preflight fails, the run stops. It runs the live export, and records it. It runs every check, and drift against the last approved export, recording each one. And it records a summary run folder. The stages' steps are in the kit's requirements file. The test stage needs the preflight, the export, access, labels, protection, D L P, auto-labeling and audit. Production adds drift and the scheduled run.

## Slide 8 — Who deploys, who owns the schedule

Who's involved? The developer deploys the kit. The operator owns the schedule, and runs the Rights Management read by hand. And the security officer keeps the preflight, export, check and summary records, with the change record, and the go or no-go output. One caution: the runbook's tests use stand-in module lists and a fixture tenant, and it hasn't been run against a live tenant. A scheduled task's own setup, the account it runs as and its trigger, is the agency's. This chapter doesn't create one.

## Slide 9 — Lab 1: read the settings template

Lab 1 needs PowerShell 7 point 1 or later with Pester 5, and no tenant. After the usual run folder, step 1 reads the settings template. The cloud is G C C. The reads turn Rights Management on and the inventory off. The app section holds an app I D, a thumbprint and the organization, and the operator's account holds the read roles through Privileged Identity Management. Every other value is a placeholder, and the preflight fails on any placeholder it needs.

## Slide 10 — Lab 1: run the runbook's tests

Step 2 runs the runbook's tests: eight pass, none fail. They run the preflight with module three point ten on PowerShell seven point six, which passes, and on seven point four, which fails. An A I P Service module too old for PowerShell 7. A certificate with the wrong organization. And production without a test go or no-go, which is held. Then one scheduled run against the fixture tenant, with twelve evidence records, and a run that stops after a failed preflight. Nothing to clean up.

## Slide 11 — Lab 2: the preflight and one scheduled run

Lab 2 uses a test tenant, never production, with your filled copy of the template, environment set to test, and the change record that approves the test run. Run the preflight, and fix each failing row before going on; the module row tells you which module or PowerShell version to install. Run one scheduled run by hand, with the evidence folder and the change record. Then ask for the test stage's go or no-go. Each step row that fails names a check whose findings are still open: close them in the tenant or the plan, run again, and ask again. Nothing changed in the tenant. Delete the run folder, but keep the evidence folder.

## Slide 12 — Production: a second settings file and PF-06

Production uses a second settings file, with the environment set to production, and the baseline path naming the last approved production export. The scheduled run is given the test stage's evidence folder, so the sixth preflight check can read the test stage's go or no-go. That's why you keep the test evidence folder: it's what production's preflight reads. Production doesn't start on hope. It waits until the test stage's evidence passes.

## Slide 13 — Federal requirements and the evidence

Here's what the runbook supports, from NIST's catalog. The preflight and the runs under a change record support configuration change control. The scheduled run supports continuous monitoring. The chapter pairs one FedRAMP indicator with them. The security officer keeps the preflight, export, check and summary records, with the change record, and the go or no-go output. The runbook supports these controls; the agency's assessor decides whether each is satisfied.

## Slide 14 — Dangers, and the guard for each

What goes wrong in deployment? Production started on hope: the sixth preflight check holds it until the test stage's evidence passes. A certificate secret in a settings file: the file holds the thumbprint only, and the certificate stays in the store. An app-only run expected to read Rights Management: turn that read off, and run it delegated under Privileged Identity Management. And a module upgrade that breaks the schedule: the module check catches version three point ten on PowerShell before seven point six, before anything connects.

## Slide 15 — Done when: the chapter's checklist

Here's what done looks like. Settings for test and production, with no secrets in either. The app registration for app-only sign-in, with an owner, registered as a workload identity. A passing test-stage go or no-go before production's first run. And the monthly schedule under a standing change record, with the evidence folder backed up. That's the last chapter of Building Information Protection. Thanks for watching.
