// Building Information Protection, Chapter 09 — Deploying to Test and Production: the narrated tour.
// Every fact comes from docs/project-plans/developer-workbooks/information-protection/09-deploying-to-test-and-production.md;
// cite names are that chapter's footnotes. Lab 1 uses stand-in modules and a fixture tenant. Layout: ../_build/devwb.js.
// Build (Git Bash): source /c/tmp/deckenv.sh && DATECODE="…" node presentations/dw-ip-09-deploying-test-production/build.js
require("../_build/devwb.js")({
  workbook: "ip", chapter: 9, dir: __dirname,
  base: "DW_IP_09_Deploying_Test_Production",
  title: "Deploying to Test and Production",
  map: "Trust in what the kit reads · app-only and delegated · Learn's facts · settings, preflight, scheduled run · who · two labs · production · evidence · dangers",
  slides: [
    {
      say: `Welcome to Building Information Protection, a developer workbook in the Federal Modernization Workbook. This is Chapter 9: deploying to test and production. The kit never writes to Purview, so deploying it is about trust in what it reads: the right tenant, the right versions, the right account, and evidence that test passed before production starts. We'll read the settings template, the preflight's six checks and the scheduled run, then walk two labs. The chapter has been reviewed and approved. The code is illustrative: the runbook's tests use stand-in modules and a fixture tenant, and it hasn't been run against a live tenant.`,
      detail: `The runbook behind the guide's G12 Operations and evidence monthly cadence. You read the settings template, the preflight's six checks and the scheduled run. Lab 1 runs the runbook's tests with stand-in modules and a fixture tenant; Lab 2 runs the preflight and one scheduled run in a test tenant, then sets out the production step. Read only, in both environments.`,
      cite: [],
      ref: "Opening; “In this chapter”",
    },
    {
      part: "Why", title: "Why deploying a read-only kit is about trust",
      body: [
        { lead: "The kit never writes to Purview: deploying it is about trust in what it reads." },
        { cols: [[{ bullets: [
          "The right tenant",
          "The right versions",
          "The right account",
          "Evidence that test passed before production starts",
        ], label: "What has to be true", color: "navy", pt: 14 }], [{ bullets: [
          "The monthly run happens in test under a change record",
          "Its evidence passes the test stage's go/no-go",
          "Production can start from that evidence",
        ], label: "By the end of the chapter", color: "teal", pt: 14 }]] },
      ],
      sources: "Sources: Chapter 09, opening, “Goal and audience.”",
      say: `Why is deploying a read-only kit worth a chapter? Because the kit never writes to Purview, so what you're deploying is trust in what it reads. The right tenant, the right module versions, the right account, and evidence that the test stage passed before production starts. By the end of this chapter, the monthly run happens in test under a change record, its evidence passes the test stage's go or no-go, and production can start from that evidence.`,
      detail: `The kit never writes to Purview, so deploying it is about trust in what it reads: the right tenant, the right versions, the right account, and evidence that test passed before production starts. Goal: by the end the monthly run happens in test under a change record, its evidence passes the test stage's go/no-go, and production can start from that evidence. Audience: the developer who deploys the kit and the operator who owns the schedule.`,
      cite: [],
      ref: "Opening; “Goal and audience”",
    },
    {
      part: "Why", title: "App-only for the schedule, delegated for one read",
      body: [
        { steps: [
          { title: "The guide's G12", text: "Runs the baseline export monthly “under a read-only role”" },
          { title: "Information Protection, Chapter 12", text: "An unattended schedule uses app-only authentication with a certificate, registered as a workload identity with an owner" },
          { title: "Learn's app-only page", text: "Two connection commands; the primary .onmicrosoft.com domain as the organization; the thumbprint, Windows only" },
          { title: "Rights Management stays delegated", text: "A scheduled app-only run sets reads.rightsManagement to false; the operator runs that read by hand under PIM" },
        ], pt: 13 },
      ],
      sources: "Sources: Learn, App-only authentication for unattended scripts. Chapter 09, “Start with the guide and Book 20.”",
      say: `Here's where the design starts. The guide runs the baseline export monthly, under a read-only role. The Information Protection book adds that an unattended schedule uses app-only authentication with a certificate, as Microsoft documents, registered as a workload identity with an owner. Microsoft Learn's app-only page gives the two connection commands, the primary on-microsoft dot com domain as the organization, and the certificate thumbprint, on Windows only. But Learn's page for the Rights Management connection doesn't give certificate sign-in clearly, so that one read stays delegated. A scheduled app-only run turns it off, and the operator runs it by hand, under Privileged Identity Management.`,
      detail: `The guide's G12 runs the baseline export monthly "under a read-only role"; Information Protection (Book 20), Chapter 12 adds that an unattended schedule uses app-only authentication with a certificate, as Microsoft documents, registered as a workload identity with an owner. Learn's app-only page gives the two connection commands, the primary .onmicrosoft.com domain as the organization, and the thumbprint as Windows only. Learn's Connect-AipService page doesn't give certificate sign-in clearly, so the Rights Management read stays delegated: a scheduled app-only run sets reads.rightsManagement to false, and the operator runs that read by hand under PIM.`,
      cite: ["ip09-app"],
      ref: "“Start with the guide and Book 20”",
    },
    {
      part: "What", title: "What Microsoft Learn says about the modules",
      body: [
        { table: { head: ["Item", "Value"], w: [3.3, 8.85], rows: [
          ["App-only connections", "Connect-ExchangeOnline and Connect-IPPSSession with -CertificateThumbPrint, -AppID, -Organization; the primary .onmicrosoft.com domain; thumbprint only in Windows"],
          ["Module and PowerShell", "ExchangeOnlineManagement 3.10.0 and later need PowerShell 7.6.0; AIPService 3.1.0.0 for PowerShell 7.4 and later"],
          ["Get-ConnectionInformation", "Module 3.0.0 or later"],
        ] }, pt: 13 },
      ],
      sources: "Sources: Learn, App-only authentication; About the Exchange Online PowerShell module; Install the AIPService module; Get-ConnectionInformation. Chapter 09, “Verified facts.”",
      say: `These are the facts from Microsoft Learn that the code depends on. App-only connections to Exchange Online and to Security and Compliance PowerShell take a certificate thumbprint, an app I D and the organization, which is the primary on-microsoft dot com domain, and the thumbprint works only in Windows. The Exchange Online module from version three point ten needs PowerShell seven point six. The Rights Management module needs version three point one for PowerShell seven point four and later. And the connection information command needs module version three or later.`,
      detail: `App-only connections: Connect-ExchangeOnline and Connect-IPPSSession with -CertificateThumbPrint, -AppID, -Organization; the primary .onmicrosoft.com domain; thumbprint only in Windows (ip09-app). Module and PowerShell: ExchangeOnlineManagement 3.10.0 and later need PowerShell 7.6.0 (ip09-exo); AIPService 3.1.0.0 for PowerShell 7.4 and later (ip09-aip). Get-ConnectionInformation: module 3.0.0 or later (ip09-conn).`,
      cite: ["ip09-app", "ip09-exo", "ip09-aip", "ip09-conn"],
      ref: "“Verified facts”",
    },
    {
      part: "What", title: "One settings file per environment, no secrets",
      body: [
        { bullets: [
          "deploy/settings.template.json: environment, cloud, tenant, the operator's UPN or the app's ID",
          "The certificate thumbprint and organization; the reads; the output root",
          "The last approved export (baselinePath) and the inputs",
          "No secret is stored: the certificate stays in the Windows certificate store",
        ], label: "The settings", color: "navy", pt: 14 },
      ],
      sources: "Sources: examples/information-protection (deploy/settings.template.json). Chapter 09, “The code.”",
      say: `Each environment gets one settings file, copied from the template. It holds the environment, the cloud, the tenant, and either the operator's sign-in name or the app's I D. Then the certificate thumbprint and the organization, which reads to run, the output root, the last approved export, and the inputs. No secret is stored in it. The certificate stays in the Windows certificate store, and the file names it only by thumbprint.`,
      detail: `deploy/settings.template.json: environment, cloud, tenant, the operator's UPN or the app's ID, certificate thumbprint and organization, the reads, the output root, the last approved export and the inputs. No secret is stored; the certificate stays in the Windows certificate store.`,
      cite: [],
      ref: "“The code”",
    },
    {
      part: "What", title: "The preflight's six checks",
      body: [
        { table: { head: ["Row", "What it checks"], w: [1.6, 10.55], rows: [
          ["PF-01", "Settings and inputs: every input exists and nothing is a placeholder"],
          ["PF-02", "ExchangeOnlineManagement 3.0.0 or later, and not 3.10.0 or later on PowerShell before 7.6"],
          ["PF-03", "AIPService 3.1.0.0 or later when the Rights Management read is on"],
          ["PF-04", "The app-only certificate is in the store and the organization is a .onmicrosoft.com domain"],
          ["PF-05", "The output root is writable"],
          ["PF-06", "Production only: the test stage's evidence passes Test-IpEvidence -Stage test"],
        ] }, pt: 13 },
      ],
      sources: "Sources: examples/information-protection (deploy/Test-IpPreflight.ps1). Chapter 09, “The code.”",
      say: `The preflight runs six checks. First, the settings and inputs: every input exists, and nothing is still a placeholder. Second, the Exchange Online module: version three or later, and not three point ten or later on PowerShell before seven point six. Third, the Rights Management module, version three point one or later, when that read is on. Fourth, the app-only certificate is in the store, and the organization is an on-microsoft dot com domain. Fifth, the output root is writable. And sixth, for production only: the test stage's evidence passes the test stage's go or no-go.`,
      detail: `deploy/Test-IpPreflight.ps1: PF-01 settings and inputs, every input exists and nothing is a placeholder; PF-02 ExchangeOnlineManagement 3.0.0 or later, and not 3.10.0 or later on PowerShell before 7.6; PF-03 AIPService 3.1.0.0 or later when the Rights Management read is on; PF-04 the app-only certificate is in the store and the organization is a .onmicrosoft.com domain; PF-05 the output root is writable; PF-06 production only, the test stage's evidence passes Test-IpEvidence -Stage test.`,
      cite: [],
      ref: "“The code”",
    },
    {
      part: "What", title: "The scheduled run, and what each stage needs",
      body: [
        { steps: [
          { title: "Preflight, recorded as evidence", text: "The run stops if it fails" },
          { title: "The live export", text: "Recorded" },
          { title: "Every check and drift against baselinePath", text: "Each recorded" },
          { title: "A summary run folder, recorded", text: "All under one change record" },
        ], pt: 13 },
        { callout: "test needs preflight, export, access, labels, protection, DLP, auto-labeling and audit; production adds drift and the scheduled run (config/requirements.json).", label: "The stages: ", icon: "FaRoute", color: "teal" },
      ],
      sources: "Sources: examples/information-protection (deploy/Invoke-IpScheduledRun.ps1; config/requirements.json). Chapter 09, “The code.”",
      say: `The scheduled run does four things, all under one change record. It runs the preflight and records it as evidence, and if the preflight fails, the run stops. It runs the live export, and records it. It runs every check, and drift against the last approved export, recording each one. And it records a summary run folder. The stages' steps are in the kit's requirements file. The test stage needs the preflight, the export, access, labels, protection, D L P, auto-labeling and audit. Production adds drift and the scheduled run.`,
      detail: `deploy/Invoke-IpScheduledRun.ps1: preflight, recorded as evidence (and the run stops if it fails); the live export, recorded; every check and drift against baselinePath, each recorded; a summary run folder, recorded. All under one change record. The stages' steps are in config/requirements.json: test needs preflight, export, access, labels, protection, DLP, auto-labeling and audit; production adds drift and the scheduled run.`,
      cite: [],
      ref: "“The code”",
    },
    {
      part: "Who", title: "Who deploys, who owns the schedule",
      body: [
        { cards: [
          { title: "Developer", text: "Deploys the kit: the settings, the preflight, the scheduled run", color: "navy" },
          { title: "Operator", text: "Owns the schedule; runs the Rights Management read by hand under PIM", color: "teal" },
          { title: "ISSO", text: "Keeps the preflight, export, check and summary records, with the change record, and the go/no-go output", color: "amber" },
        ], pt: 13 },
        { callout: "the runbook's tests use stand-in module lists and a fixture tenant; it hasn't been run against a live tenant. The scheduled task's own setup is the agency's.", label: "Illustrative code: ", icon: "FaFileShield", color: "red" },
      ],
      sources: "Sources: Chapter 09, “Goal and audience,” the “Illustrative code” callout, “Federal requirements and evidence.”",
      say: `Who's involved? The developer deploys the kit. The operator owns the schedule, and runs the Rights Management read by hand. And the security officer keeps the preflight, export, check and summary records, with the change record, and the go or no-go output. One caution: the runbook's tests use stand-in module lists and a fixture tenant, and it hasn't been run against a live tenant. A scheduled task's own setup, the account it runs as and its trigger, is the agency's. This chapter doesn't create one.`,
      detail: `Audience: the developer who deploys the kit and the operator who owns the schedule. The operator runs the Rights Management read by hand under PIM. What the ISSO keeps: the preflight, export, check and summary records, with the change record, and the go/no-go output. Illustrative code: the runbook's tests use stand-in module lists and a fixture tenant. It hasn't been run against a live tenant. A scheduled task's own setup (the account it runs as, its trigger) is the agency's; this chapter doesn't create one.`,
      cite: [],
      ref: "“Goal and audience”; the “Illustrative code” callout",
    },
    {
      part: "How", title: "Lab 1: read the settings template",
      body: [
        { cols: [[{ terminal: "09-3", lines: "1-2,4-20", pt: 9.5 }], [{ bullets: [
          "Every value is a placeholder except the cloud and the reads",
          "The preflight fails on any placeholder it needs",
          "Keep the filled copy inside the agency's boundary",
        ], label: "Read it", color: "navy", pt: 13 }]], split: 0.66 },
      ],
      sources: "Sources: examples/information-protection (deploy/settings.template.json). Chapter 09, “Lab 1: stand-ins, no tenant,” step 1.",
      say: `Lab 1 needs PowerShell 7 point 1 or later with Pester 5, and no tenant. After the usual run folder, step 1 reads the settings template. The cloud is G C C. The reads turn Rights Management on and the inventory off. The app section holds an app I D, a thumbprint and the organization, and the operator's account holds the read roles through Privileged Identity Management. Every other value is a placeholder, and the preflight fails on any placeholder it needs.`,
      detail: `You need PowerShell 7.1 or later with Pester 5. Setup: Set-Location to the kit's folder and make $Run under C:\\FMWLabs\\results\\information-protection-09\\lab1; this lab writes nothing in it: the tests work in Pester's own temporary drive. Step 1: Get-Content deploy/settings.template.json. Every value is a placeholder except the cloud and the reads; the preflight fails on any placeholder it needs. The template's comment: one per environment (test, production); no secrets; delegated sign-in uses adminUpn; app-only uses a certificate in the Windows certificate store, named by thumbprint; keep the filled copy inside the agency's boundary. The slide leaves out the comment line.`,
      cite: [],
      ref: "“Lab 1: stand-ins, no tenant,” step 1",
    },
    {
      part: "How", title: "Lab 1: run the runbook's tests",
      body: [
        { cols: [[{ terminal: "09-4", pt: 11 }], [{ bullets: [
          "Module 3.10 on PowerShell 7.6: passes; on 7.4: fails",
          "An AIPService too old for PowerShell 7",
          "A certificate with the wrong organization",
          "Production without a test go/no-go: held",
          "One scheduled run against the fixture tenant, with twelve evidence records",
          "A run that stops after a failed preflight",
        ], label: "What the eight tests run", color: "navy", pt: 13 }]], split: 0.42 },
      ],
      sources: "Sources: examples/information-protection (deploy/tests; stand-in modules, fixture tenant). Chapter 09, “Lab 1: stand-ins, no tenant,” step 2.",
      say: `Step 2 runs the runbook's tests: eight pass, none fail. They run the preflight with module three point ten on PowerShell seven point six, which passes, and on seven point four, which fails. An A I P Service module too old for PowerShell 7. A certificate with the wrong organization. And production without a test go or no-go, which is held. Then one scheduled run against the fixture tenant, with twelve evidence records, and a run that stops after a failed preflight. Nothing to clean up.`,
      detail: `Step 2: Invoke-Pester -Path deploy/tests -Output None -PassThru | Select-Object PassedCount, FailedCount: 8 passed, 0 failed. They run the preflight with module 3.10 on PowerShell 7.6 (passes) and 7.4 (fails), an AIPService too old for PowerShell 7, a certificate with the wrong organization, and production without a test go/no-go (held). Then one scheduled run against the fixture tenant, with twelve evidence records, and a run that stops after a failed preflight. After the steps: Get-ChildItem C:\\FMWLabs\\results\\information-protection-09\\lab1 -Name lists one line per run.`,
      cite: [],
      ref: "“Lab 1: stand-ins, no tenant,” step 2; after the steps",
    },
    {
      part: "How", title: "Lab 2: the preflight and one scheduled run",
      body: [
        { steps: [
          { title: "Run the preflight", text: "./deploy/Test-IpPreflight.ps1 -SettingsPath <settings-file> -OutputPath <run-folder>/preflight; fix each failing row" },
          { title: "Run one scheduled run by hand", text: "./deploy/Invoke-IpScheduledRun.ps1 -SettingsPath <settings-file> -RunRoot <run-folder> -EvidencePath <evidence-folder> -ChangeRecord <change-record>" },
          { title: "Ask for the test stage's go/no-go", text: "./Invoke-IpEvidence.ps1 -EvidencePath <evidence-folder> -Check -Stage test" },
          { title: "Back it out", text: "Nothing changed in the tenant; delete <run-folder>, keep the evidence folder" },
        ], pt: 12.5 },
        { callout: "a test tenant, never production; <settings-file> is your filled copy of the template with environment test.", label: "Where: ", icon: "FaTriangleExclamation", color: "red" },
      ],
      sources: "Sources: Chapter 09, “Lab 2: a test tenant.”",
      say: `Lab 2 uses a test tenant, never production, with your filled copy of the template, environment set to test, and the change record that approves the test run. Run the preflight, and fix each failing row before going on; the module row tells you which module or PowerShell version to install. Run one scheduled run by hand, with the evidence folder and the change record. Then ask for the test stage's go or no-go. Each step row that fails names a check whose findings are still open: close them in the tenant or the plan, run again, and ask again. Nothing changed in the tenant. Delete the run folder, but keep the evidence folder.`,
      detail: `Use a test tenant, never production. Placeholders: <settings-file> (your filled copy of deploy/settings.template.json with environment test), <run-folder>, <evidence-folder>, <change-record> (the change record that approves the test run). 1 ./deploy/Test-IpPreflight.ps1 -SettingsPath <settings-file> -OutputPath <run-folder>/preflight: fix each failing row before going on; PF-02 tells you which module version or PowerShell version to install. 2 ./deploy/Invoke-IpScheduledRun.ps1 -SettingsPath <settings-file> -RunRoot <run-folder> -EvidencePath <evidence-folder> -ChangeRecord <change-record>. 3 ./Invoke-IpEvidence.ps1 -EvidencePath <evidence-folder> -Check -Stage test: each STEP row that fails names a check whose findings are still open; close them in the tenant or the plan, run again, and ask again. 4 Nothing changed in the tenant: Remove-Item -Recurse -Force <run-folder>; keep the evidence folder.`,
      cite: [],
      ref: "“Lab 2: a test tenant,” steps 1–4",
    },
    {
      part: "How", title: "Production: a second settings file and PF-06",
      body: [
        { bullets: [
          "A second settings file with environment production",
          "baselinePath names the last approved production export",
          "The scheduled run is given -TestEvidencePath <evidence-folder>",
          "PF-06 reads the test stage's go/no-go: production waits until it passes",
        ], label: "Production", color: "navy", pt: 14 },
        { callout: "keep the test stage's evidence folder: it is what production's PF-06 reads.", label: "Why keep it: ", icon: "FaFingerprint", color: "amber" },
      ],
      sources: "Sources: examples/information-protection (deploy/). Chapter 09, “Lab 2: a test tenant,” Production; “Dangers.”",
      say: `Production uses a second settings file, with the environment set to production, and the baseline path naming the last approved production export. The scheduled run is given the test stage's evidence folder, so the sixth preflight check can read the test stage's go or no-go. That's why you keep the test evidence folder: it's what production's preflight reads. Production doesn't start on hope. It waits until the test stage's evidence passes.`,
      detail: `Production uses a second settings file with environment production, baselinePath naming the last approved production export, and the scheduled run given -TestEvidencePath <evidence-folder> so PF-06 can read the test stage's go/no-go. Lab 2, step 4: keep the evidence folder; it is what production's PF-06 reads. Danger: production started on hope; mitigation: PF-06 holds it until the test stage's evidence passes.`,
      cite: [],
      ref: "“Lab 2: a test tenant,” Production; “Dangers”",
    },
    {
      part: "How", title: "Federal requirements and the evidence",
      body: [
        { table: { head: ["Requirement it supports", "KSI", "What the ISSO keeps"], w: [4.6, 2.4, 5.15], rows: [
          ["CM-3 (preflight and runs under a change record); CA-7 (the scheduled run)", "KSI-CMT-LMC", "The preflight, export, check and summary records, with the change record, and the go/no-go output"],
        ] }, pt: 13.5 },
        { lead: "The runbook supports these controls; the agency's assessor decides whether a control is satisfied." },
      ],
      sources: "Sources: Chapter 09, “Federal requirements and evidence.”",
      say: `Here's what the runbook supports, from NIST's catalog. The preflight and the runs under a change record support configuration change control. The scheduled run supports continuous monitoring. The chapter pairs one FedRAMP indicator with them. The security officer keeps the preflight, export, check and summary records, with the change record, and the go or no-go output. The runbook supports these controls; the agency's assessor decides whether each is satisfied.`,
      detail: `Requirement it supports: CM-3 (preflight and runs under a change record); CA-7 (the scheduled run). KSI: KSI-CMT-LMC. What the ISSO keeps: the preflight, export, check and summary records, with the change record, and the go/no-go output. The runbook supports these controls; the agency's assessor decides whether a control is satisfied.`,
      cite: [],
      ref: "“Federal requirements and evidence”",
    },
    {
      part: "How", title: "Dangers, and the guard for each",
      body: [
        { table: { head: ["Danger", "Mitigation"], w: [5.6, 6.55], rows: [
          ["Production started on hope", "PF-06 holds it until the test stage's evidence passes"],
          ["A certificate secret in a settings file", "The thumbprint only; the certificate stays in the store"],
          ["An app-only run expected to read Rights Management", "Set reads.rightsManagement to false and run that read delegated under PIM"],
          ["A module upgrade breaks the schedule", "PF-02 catches 3.10 on PowerShell before 7.6 before anything connects"],
        ] }, pt: 13 },
      ],
      sources: "Sources: Learn, About the Exchange Online PowerShell module. Chapter 09, “Dangers.”",
      say: `What goes wrong in deployment? Production started on hope: the sixth preflight check holds it until the test stage's evidence passes. A certificate secret in a settings file: the file holds the thumbprint only, and the certificate stays in the store. An app-only run expected to read Rights Management: turn that read off, and run it delegated under Privileged Identity Management. And a module upgrade that breaks the schedule: the module check catches version three point ten on PowerShell before seven point six, before anything connects.`,
      detail: `Production started on hope: PF-06 holds it until the test stage's evidence passes. A certificate secret in a settings file: the thumbprint only; the certificate stays in the store. An app-only run expected to read Rights Management: set reads.rightsManagement to false and run that read delegated under PIM. A module upgrade breaks the schedule: PF-02 catches 3.10 on PowerShell before 7.6 before anything connects.`,
      cite: ["ip09-exo"],
      ref: "“Dangers”",
    },
    {
      part: "How", title: "Done when: the chapter's checklist",
      body: [
        { bullets: [
          "Settings for test and production, with no secrets",
          "The app registration for app-only, with an owner, registered as a workload identity",
          "A passing test-stage go/no-go before production's first run",
          "The monthly schedule under a standing change record, with the evidence folder backed up",
        ], label: "Checklist", color: "navy", pt: 15 },
        { callout: "this is the workbook's last chapter; the workbook index lists every chapter.", label: "The end: ", icon: "FaBook", color: "amber" },
      ],
      sources: "Sources: Chapter 09, “Checklist”; “Continue the book.”",
      say: `Here's what done looks like. Settings for test and production, with no secrets in either. The app registration for app-only sign-in, with an owner, registered as a workload identity. A passing test-stage go or no-go before production's first run. And the monthly schedule under a standing change record, with the evidence folder backed up. That's the last chapter of Building Information Protection. Thanks for watching.`,
      detail: `Checklist: settings for test and production, with no secrets; the app registration for app-only, with an owner, registered as a workload identity; a passing test-stage go/no-go before production's first run; the monthly schedule under a standing change record, with the evidence folder backed up. Continue the book: previous, Chapter 08 — Drift, Metrics and the Monthly Evidence Run; the workbook index.`,
      cite: [],
      ref: "“Checklist”; “Continue the book”",
    },
  ],
});
