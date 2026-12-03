// Building Information Protection, Chapter 01 — Access and the Read Path: the narrated tour.
// Every fact comes from docs/project-plans/developer-workbooks/information-protection/01-access-and-the-read-path.md;
// cite names are that chapter's footnotes. Layout and notes: ../_build/devwb.js.
// Build (Git Bash): source /c/tmp/deckenv.sh && DATECODE="…" node presentations/dw-ip-01-access-read-path/build.js
require("../_build/devwb.js")({
  workbook: "ip", chapter: 1, dir: __dirname,
  base: "DW_IP_01_Access_Read_Path",
  title: "Access and the Read Path",
  map: "Why prove the read path · what Learn gives · what it leaves · declared reads · the settings · the access check · who · two labs · facts · evidence · dangers",
  slides: [
    {
      say: `Welcome to Building Information Protection, a developer workbook in the Federal Modernization Workbook. This is Chapter 1: access, and the read path. Every check in this workbook reads through the same three shells. So first we prove they read the right tenant, and that the people who can see what Purview holds are the ones the role register names. We'll start from the guide's commands and Microsoft Learn, read how the kit declares every read, checks the settings and checks the role groups, then walk two labs, the evidence and the dangers. The chapter has been reviewed and approved, and the code is illustrative, tested against fixtures.`,
      detail: `The code behind the access half of the guide's G1 Classes, decisions and inventory, and the role check in G10. You start with what Learn and the guide give you: three shells with no extra parameters for GCC, read roles held through PIM, and Get-RoleGroupMember for each role group. Then you read how the kit declares every read in config/calls.json and how Invoke-IpAccess checks the snapshot's tenant and the role register. Lab 1 runs the check on the fixtures; Lab 2 runs it on a test tenant's export. Review status: approved (last reviewed December 2, 2026).`,
      cite: [],
      ref: "Opening; “In this chapter”",
    },
    {
      part: "Why", title: "Why prove the read path first",
      body: [
        { lead: "Every later check reads through the same three shells. A session connected to the wrong tenant returns a clean-looking answer." },
        { cols: [[{ bullets: [
          "Which cmdlet each file in a snapshot came from, in which shell, with which role",
          "That a snapshot came from the tenant and cloud the settings name",
          "Whether the Purview role groups hold exactly the people the role register names",
        ], label: "By the end of the chapter you can say", color: "navy", pt: 14 }], [{ bullets: [
          "The developer who owns the kit's read path",
          "The ISSO, who reads the result as a review aid",
        ], label: "Who it's for", color: "teal", pt: 14 }]] },
      ],
      sources: "Sources: Chapter 01, opening, “Goal and audience,” “What it leaves to you,” the “Illustrative code” callout.",
      say: `Why start here? Because every later check reads through the same three shells, and a session connected to the wrong tenant returns a clean-looking answer. Nothing in that answer tells you it came from somewhere else. So by the end of this chapter you can say which cmdlet each file in a snapshot came from, in which shell, and with which role. You can say that a snapshot came from the tenant and cloud the settings name. And you can say whether the Purview role groups hold exactly the people the role register names. It's for the developer who owns the kit's read path, and the security officer reads the result as a review aid.`,
      detail: `Goal and audience: for the developer who owns the kit's read path. By the end you can say which cmdlet each file in a snapshot came from, in which shell, and with which role; that a snapshot came from the tenant and cloud the settings name; whether the Purview role groups hold exactly the people the role register names. The Illustrative code callout: treat the result as a review aid for the ISSO, not as the authority on who holds what. You need PowerShell 7.1 or later with Pester 5.`,
      cite: [],
      ref: "“Goal and audience”; “What it leaves to you”",
    },
    {
      part: "Why", title: "What the guide and Microsoft Learn give you",
      body: [
        { table: { head: ["Shell", "Connect with", "Used for"], w: [3.6, 3.6, 4.95], rows: [
          ["Security & Compliance PowerShell", "Connect-IPPSSession", "Labels, DLP, role groups, content explorer"],
          ["Exchange Online PowerShell", "Connect-ExchangeOnline", "IRM, audit status, mail flow, message encryption"],
          ["AIPService module", "Connect-AipService", "The Rights Management configuration"],
        ] }, pt: 13 },
        { callout: "Connect-IPPSSession and Connect-ExchangeOnline need no connection URI in Microsoft 365 or Microsoft 365 GCC, so a commercial test tenant and a GCC tenant connect the same way.", label: "GCC: ", icon: "FaCloud", color: "teal" },
        { code: ["# G10's role check, from Information Protection, Chapter 10", "Get-RoleGroupMember -Identity '<irm-investigators-role-group-name>'"], pt: 13 },
      ],
      sources: "Sources: Learn, Connect to Security & Compliance PowerShell. examples/information-protection config/calls.json. Chapter 01, “What the guide and Learn give you.”",
      say: `Start from what the guide and Microsoft Learn already give you. The guide's shells table names three shells: Security and Compliance PowerShell, Exchange Online PowerShell, and the A I P Service module. Learn's connection page says the first two need no connection address in Microsoft 365 or Microsoft 365 G C C, so a commercial test tenant and a G C C tenant connect the same way. And the guide's audit gate adds the role check that the book Information Protection asks for: Get Role Group Member, for each role group, such as the insider risk investigators.`,
      detail: `The guide's shells table names three shells. Connect-IPPSSession and Connect-ExchangeOnline need no ConnectionUri or AzureADAuthorizationEndpointUri in Microsoft 365 or Microsoft 365 GCC, so a commercial test tenant and a GCC tenant connect the same way. G10 adds the role check that Information Protection, Chapter 10 (role separation) asks for: Get-RoleGroupMember -Identity '<irm-investigators-role-group-name>'. The "Used for" column is drawn from the kit's declared reads (Lab 1, step 3).`,
      cite: ["ip01-scc"],
      ref: "“Start with the guide's commands” — “What the guide and Learn give you”",
    },
    {
      part: "What", title: "What the guide leaves to you",
      body: [
        { table: { head: ["The gap", "Why it matters", "What the kit adds"], w: [2.9, 4.6, 4.65], rows: [
          ["Which tenant answered", "A session in the wrong tenant returns a clean-looking answer", "Get-ConnectionInformation's TenantID compared with the settings before anything is read (Chapter 02)"],
          ["What “right” means for a role group", "In GCC the program assigns individual users, so the export alone can't say who should be there", "A role register: the register is the design, the export is what's there"],
          ["Which role each read needs", "The guide names roles per gate", "Roles kept per cmdlet, so a reviewer sees the whole read path at once"],
        ] }, pt: 12.5 },
        { callout: "Learn's wording supports security groups in Purview role groups only in commercial organizations; GCC is unclear.", label: "Role groups: ", icon: "FaUserCheck", color: "amber" },
      ],
      sources: "Sources: Learn, Get-ConnectionInformation. Chapter 01, “What it leaves to you,” “Verified facts.”",
      say: `What does that leave to you? First, which tenant answered. Learn's Get Connection Information returns each connection's tenant I D, and whether it's a Security and Compliance session; the kit compares that with the settings before it reads anything, as Chapter 2 shows. Second, what right means for a role group. Learn's wording supports adding security groups to Purview role groups only in commercial organizations, and G C C is unclear. So in G C C the program assigns individual users and keeps a role register. The register is the design; the export is what's there. Third, which role each read needs. The guide names roles per gate; the kit keeps them per cmdlet, so a reviewer sees the whole read path at once.`,
      detail: `Which tenant answered: Learn's Get-ConnectionInformation returns each connection's TenantID and whether it is a Security & Compliance session (IsEopSession); the kit compares it with the settings before it reads anything (Chapter 02). What "right" means for a role group: Learn says adding security groups to Purview role groups is supported only in commercial organizations, so in GCC the program assigns individual users and keeps a role register (Information Protection, Chapter 10, role separation). Verified facts: "per Learn's wording; GCC unclear, so individual users and a register." Which role each read needs: the guide names roles per gate; the kit keeps them per cmdlet.`,
      cite: ["ip01-conninfo"],
      ref: "“What it leaves to you”; “Verified facts”",
    },
    {
      part: "What", title: "Declared reads: config/calls.json",
      body: [
        { lead: "Every read the export runs, in order, each with five fields:" },
        { cards: [
          { title: "cmdlet and shell", text: "The cmdlet, and the shell it runs in: scc, exo or aip", color: "navy" },
          { title: "file", text: "The file it writes in the snapshot", color: "teal" },
          { title: "role and doc", text: "A role that can run it, and its Microsoft Learn page", color: "amber" },
        ], pt: 13.5 },
        { bullets: [
          "All are Get- or Export- cmdlets; a test fails if one isn't",
          "Two reads are optional and run only when the settings turn them on: reads.rightsManagement and reads.inventory",
          "Get-IpRequiredPermission prints the table",
        ], pt: 14 },
      ],
      sources: "Sources: examples/information-protection config/calls.json. Chapter 01, “The code” — “Declared reads.”",
      say: `Here's how the kit declares its reads. One file, config slash calls dot json, lists every read the export runs, in order. Each has its cmdlet, the shell it runs in, the file it writes, a role that can run it, and its Microsoft Learn page. Every one is a Get or an Export cmdlet, and a test fails if one isn't. Two reads are optional and run only when the settings turn them on: the Rights Management configuration, and the content explorer counts. And one function, Get I P Required Permission, prints the whole table, which is what Lab 1 reads.`,
      detail: `config/calls.json lists every read the export runs, in order: its cmdlet, the shell it runs in (scc, exo or aip), the file it writes, a role that can run it and the Learn page (doc). All are Get- or Export- cmdlets; a test fails if one isn't. Two reads are optional and run only when the settings turn them on: the Rights Management configuration (reads.rightsManagement) and the content explorer counts (reads.inventory). Get-IpRequiredPermission prints the table.`,
      cite: [],
      ref: "“The code” — “Declared reads”",
    },
    {
      part: "What", title: "The settings: a named cloud and a real tenant",
      body: [
        { steps: [
          { title: "One settings file per environment", text: "Read-IpSettings reads lab, test or production" },
          { title: "cloud must be gcc or commercial", text: "Anything else throws, and there is no default" },
          { title: "tenantId and tenantDomain must be real values", text: "Not placeholders" },
          { title: "Input paths resolve against the settings file's own folder", text: "So the role register and other inputs travel with the settings" },
        ], pt: 14 },
      ],
      sources: "Sources: examples/information-protection (Read-IpSettings). Chapter 01, “The code” — “The settings.”",
      say: `The settings come next. Read I P Settings reads one settings file per environment: lab, test or production. The cloud must be G C C or commercial. Anything else throws, and there is no default, so a run can't quietly assume a cloud. The tenant I D and tenant domain must be real values, not placeholders. And input paths resolve against the settings file's own folder.`,
      detail: `Read-IpSettings reads one settings file per environment (lab, test or production). cloud must be gcc or commercial; anything else throws, and there is no default. tenantId and tenantDomain must be real values, not placeholders. Input paths resolve against the settings file's own folder. Tests (tag ch01): the settings refuse an unknown cloud and a placeholder tenant.`,
      cite: [],
      ref: "“The code” — “The settings”",
    },
    {
      part: "What", title: "The access check: three files",
      body: [
        { table: { head: ["File", "What it holds"], w: [2.6, 9.55], rows: [
          ["results.csv", "ACC-01 the settings; ACC-02 the snapshot's manifest names the settings' tenant and cloud; one ROLE-nn row per role group in the register"],
          ["role-groups.csv", "Each finding, member by member: holds the role but isn't in the register (fail); in the register but doesn't hold it (fail); review overdue (warn)"],
          ["permissions.csv", "The declared reads, for the ISSO's record"],
        ] }, pt: 13 },
        { callout: "Learn's Get-RoleGroupMember page lists no output properties, so the kit matches a member by any of its sign-in name, address or name.", label: "Matching: ", icon: "FaFingerprint", color: "amber" },
        { lead: "Tests, tag ch01: the settings refuse an unknown cloud and a placeholder tenant; every read is a read cmdlet with a shell, file, role and Learn page; the check finds the fixtures' role faults." },
      ],
      sources: "Sources: Learn, Get-RoleGroupMember. examples/information-protection (Invoke-IpAccess, tests/Kit.Tests.ps1). Chapter 01, “The access check,” “The tests.”",
      say: `The access check, Invoke I P Access, writes three files. The results file has a settings row, a row that checks the snapshot's manifest names the settings' tenant and cloud, and one role row per role group in the register. The role groups file holds each finding, member by member: someone who holds the role but isn't in the register fails; someone in the register who doesn't hold it fails; an overdue review warns. The permissions file is the declared reads, for the security officer's record. Learn's Get Role Group Member page lists no output properties, so the kit matches a member by sign-in name, address or name. The chapter's tests pin all of this.`,
      detail: `Invoke-IpAccess writes three files. results.csv: ACC-01 the settings; ACC-02 the snapshot's manifest names the settings' tenant and cloud; one ROLE-nn row per role group in the register. role-groups.csv: each finding, member by member: holds the role but isn't in the register (fail), in the register but doesn't hold it (fail), review overdue (warn). permissions.csv: the declared reads, for the ISSO's record. Learn's Get-RoleGroupMember page lists no output properties, so the kit matches a member by any of its sign-in name, address or name. tests/Kit.Tests.ps1, tag ch01: the settings refuse an unknown cloud and a placeholder tenant; every read is a read cmdlet with a shell, file, role and Learn page; the access check finds the fixtures' role faults.`,
      cite: ["ip01-rgm"],
      ref: "“The access check”; “The tests”",
    },
    {
      part: "Who", title: "Who keeps the register, who reads the result",
      body: [
        { cards: [
          { title: "Developer", text: "Owns the kit's read path: the declared reads, the settings and the access check, with their tests", color: "navy" },
          { title: "ISSO", text: "Keeps role-groups.csv, permissions.csv and the role register as evidence", color: "teal" },
          { title: "The register's approvers", text: "Fill it from the insider risk charter; approvedBy and reviewBy say who and until when", color: "amber" },
        ], pt: 13.5 },
        { callout: "Lab 1 reads fictional fixtures, and the kit has not been run against a production tenant. Treat the result as a review aid for the ISSO, not as the authority on who holds what.", label: "Illustrative code: ", icon: "FaFileShield", color: "red" },
      ],
      sources: "Sources: Chapter 01, “Goal and audience,” the “Illustrative code” callout, “Federal requirements and evidence,” “Dangers,” “Checklist.”",
      say: `Who's involved? The developer owns the kit's read path: the declared reads, the settings and the access check, with their tests. The security officer keeps the role groups file, the permissions file and the role register as evidence. And the register itself is filled from the insider risk charter, with approved-by and review-by columns that say who approved each entry and when it's due for review. One caution: Lab 1 reads fictional fixtures, and the kit hasn't been run against a production tenant. Treat the result as a review aid for the security officer, not as the authority on who holds what.`,
      detail: `Audience: the developer who owns the kit's read path. Federal requirements and evidence: what the ISSO keeps is role-groups.csv, permissions.csv and the role register. Checklist: the role register filled from the insider risk charter. Dangers: the register's approvedBy and reviewBy columns; ROLE rows warn when a review is overdue. Illustrative code: Lab 1 reads fictional fixtures. The kit has not been run against a production tenant. Treat the result as a review aid for the ISSO, not as the authority on who holds what.`,
      cite: [],
      ref: "“Goal and audience”; the “Illustrative code” callout; “Federal requirements and evidence”; “Checklist”",
    },
    {
      part: "How", title: "Lab 1: run the access check on fixtures",
      body: [
        { terminal: "01-3" },
        { lead: "ACC-02 passes: the snapshot came from the settings' tenant. ROLE-02 fails on a member the register doesn't name; ROLE-01 warns on an overdue review." },
      ],
      sources: "Sources: examples/information-protection (fictional fixtures). Chapter 01, “Lab 1: fixtures, no tenant,” step 1.",
      say: `Lab 1 needs PowerShell 7 with Pester, in the kit's folder, with a results folder for this run. Step 1 runs the access check on the November snapshot. The settings row passes: the lab environment, G C C, the Contoso tenant. The snapshot row passes, because the snapshot came from the settings' tenant. Then the role rows. The insider risk investigators role group fails: extra dot person holds the role but isn't in the register. And the communication compliance investigators group warns: that investigator's review date has passed. Two pass, one fails, one other. The last line names the run's access folder.`,
      detail: `You need PowerShell 7.1 or later with Pester 5. Set-Location C:\\FMWLabs\\information-protection-code\\information-protection, then make the run folder $Run. Step 1: ./Invoke-IpAccess.ps1 -SettingsPath tests/fixtures/settings.lab.json -SnapshotPath tests/fixtures/snapshots/2026-11-24 -OutputPath "$Run/access" -AsOf 2026-11-24T12:00:00Z. The snapshot came from the settings' tenant, so ACC-02 passes. ROLE-02 fails: extra.person@contoso.example holds Insider Risk Management Investigators but isn't in the register. ROLE-01 warns: the Communication Compliance investigator's review date has passed. access: Fail (2 pass, 1 fail, 1 other).`,
      cite: [],
      ref: "“Lab 1: fixtures, no tenant,” step 1",
    },
    {
      part: "How", title: "Lab 1: the findings member by member, and the tests",
      body: [
        { terminal: "01-4" },
        { terminal: "01-6" },
        { lead: "Each finding is a change to the role group or the register, under a change record." },
      ],
      sources: "Sources: examples/information-protection (fictional fixtures; tests/Kit.Tests.ps1). Chapter 01, “Lab 1: fixtures, no tenant,” steps 2 and 4.",
      say: `Step 2 reads the findings member by member. Two rows: the overdue review for the communication compliance investigator, and the person who holds the insider risk role but isn't in the register. Each is a change, either to the role group or to the register, under a change record. Step 4 runs the chapter's tests: eight pass, none fail.`,
      detail: `Step 2: Import-Csv "$Run/access/role-groups.csv" | Format-Table -AutoSize. Two rows: the overdue review and the person the register doesn't name. Each is a change to the role group or the register, under a change record. Step 4: Invoke-Pester -Path tests/Kit.Tests.ps1 -TagFilter ch01 -Output None -PassThru | Select-Object PassedCount, FailedCount. Expected: PassedCount 8, FailedCount 0. After the steps: Get-ChildItem C:\\FMWLabs\\results\\information-protection-01\\lab1 -Name lists one line per run; nothing to clean up.`,
      cite: [],
      ref: "“Lab 1: fixtures, no tenant,” steps 2 and 4",
    },
    {
      part: "How", title: "Lab 1: what each file in a snapshot needs",
      body: [
        { terminal: "01-5", pt: 10.5 },
      ],
      sources: "Sources: examples/information-protection (permissions.csv from config/calls.json). Chapter 01, “Lab 1: fixtures, no tenant,” step 3.",
      say: `Step 3 reads what each file in a snapshot needs. Sixteen reads: eleven in Security and Compliance PowerShell, four in Exchange Online PowerShell, and one in the A I P Service module. Each line names its cmdlet and a role that can run it: Compliance Administrator for most of the Security and Compliance reads, Organization Management or view-only roles for Exchange, Content Explorer List viewer for the counts, and Global Reader for the Rights Management configuration. The Out String width keeps the role column whole in a narrow window.`,
      detail: `Step 3: Import-Csv "$Run/access/permissions.csv" | Format-Table Read, Shell, Cmdlet, Role -AutoSize | Out-String -Width 200. Sixteen reads: eleven in Security & Compliance PowerShell, four in Exchange Online PowerShell, one in the AIPService module. Out-String -Width 200 keeps the Role column whole in a narrow window. The roles are the kit's declared roles from config/calls.json.`,
      cite: [],
      ref: "“Lab 1: fixtures, no tenant,” step 3",
    },
    {
      part: "How", title: "Lab 2: the same check on a test tenant's export",
      body: [
        { steps: [
          { title: "Export the test tenant", text: "./Export-IpBaseline.ps1 -SettingsPath <settings-file> -OutputPath <output-folder>/snapshot (Chapter 02)" },
          { title: "Run the access check on it", text: "./Invoke-IpAccess.ps1 -SettingsPath <settings-file> -SnapshotPath <output-folder>/snapshot -OutputPath <output-folder>/access" },
          { title: "Read the rows", text: "ACC-02 passes; each failing ROLE row is a member to remove or a register entry to add, under a change record" },
          { title: "Back it out", text: "The check changed nothing in the tenant: Remove-Item -Recurse -Force <output-folder>, unless you keep it as evidence" },
        ], pt: 13 },
        { callout: "a test tenant, never production; an account holding the read roles in config/calls.json through PIM; settings with environment test, the tenant's ID and domain, and the role register.", label: "Where: ", icon: "FaTriangleExclamation", color: "red" },
      ],
      sources: "Sources: examples/information-protection (Export-IpBaseline, Invoke-IpAccess). Chapter 01, “Lab 2: a test tenant.”",
      say: `Lab 2 uses a test tenant, never production, and an account that holds the read roles in the calls file through Privileged Identity Management. Your settings file names the test environment, the tenant's I D and domain, and a role register that names the test tenant's role groups. Step 1 exports the tenant, which Chapter 2 explains. Step 2 runs the access check on that export. The snapshot row passes, and each failing role row is a member to remove or a register entry to add, under a change record. The check changed nothing in the tenant, so backing out is deleting the folder, unless you keep it as evidence.`,
      detail: `Use a test tenant, never production. Sign in with an account that holds the read roles in config/calls.json through PIM. Work in examples/information-protection. Replace <settings-file> (your copy of deploy/settings.template.json for the test tenant, with environment test, the tenant's ID and domain, and the role register naming the test tenant's role groups) and <output-folder> (a folder inside the agency's boundary). 1 ./Export-IpBaseline.ps1 -SettingsPath <settings-file> -OutputPath <output-folder>/snapshot. 2 ./Invoke-IpAccess.ps1 -SettingsPath <settings-file> -SnapshotPath <output-folder>/snapshot -OutputPath <output-folder>/access. 3 Remove-Item -Recurse -Force <output-folder>. To run this read-only assessment against production, see the reference page Assessments you can run against production.`,
      cite: [],
      ref: "“Lab 2: a test tenant”",
    },
    {
      part: "How", title: "The facts the code depends on",
      body: [
        { table: { head: ["Item", "Value", "Source"], w: [3.3, 6.6, 2.25], rows: [
          ["Security & Compliance and Exchange Online in GCC", "No ConnectionUri or AzureADAuthorizationEndpointUri needed in Microsoft 365 or Microsoft 365 GCC", "Learn"],
          ["The session's tenant", "Get-ConnectionInformation returns TenantID, State and IsEopSession (True for Security & Compliance); module 3.0.0 or later", "Learn"],
          ["Role group members", "Get-RoleGroupMember -Identity; the page lists no output properties", "Learn"],
          ["Security groups in Purview role groups", "Supported only in commercial organizations, per Learn's wording; GCC unclear, so individual users and a register", "Information Protection, Ch. 10"],
        ] }, pt: 12.5 },
      ],
      sources: "Sources: Learn, Connect to Security & Compliance PowerShell; Get-ConnectionInformation; Get-RoleGroupMember. Chapter 01, “Verified facts.”",
      say: `These are the facts the code depends on. Security and Compliance and Exchange Online need no connection address in Microsoft 365 or Microsoft 365 G C C. Get Connection Information returns the tenant I D, the state, and whether the session is Security and Compliance, from module version 3 onward. Get Role Group Member takes an identity, and its page lists no output properties. And on security groups in Purview role groups, Learn's wording supports them only in commercial organizations, and G C C is unclear, so the program uses individual users and a register, as the book Information Protection describes.`,
      detail: `Verified facts. Security & Compliance and Exchange Online in GCC: no ConnectionUri or AzureADAuthorizationEndpointUri needed in Microsoft 365 or Microsoft 365 GCC. The session's tenant: Get-ConnectionInformation returns TenantID, State and IsEopSession (True for Security & Compliance); module 3.0.0 or later. Role group members: Get-RoleGroupMember -Identity; the page lists no output properties. Security groups in Purview role groups: supported only in commercial organizations, per Learn's wording; GCC unclear, so individual users and a register (Information Protection, Chapter 10, role separation).`,
      cite: ["ip01-scc", "ip01-conninfo", "ip01-rgm"],
      ref: "“Verified facts”",
    },
    {
      part: "How", title: "Federal requirements and the evidence",
      body: [
        { table: { head: ["Requirement it supports", "KSI", "What the ISSO keeps"], w: [4.6, 2.4, 5.15], rows: [
          ["AC-5 Separation of Duties; AC-6 Least Privilege", "KSI-IAM-ELP", "role-groups.csv, permissions.csv, the role register"],
        ] }, pt: 14 },
        { lead: "The check supports these controls; the agency's assessor decides whether a control is satisfied." },
        { callout: "FedRAMP's indicators for cloud service providers; the agency uses them as a vocabulary for its own evidence.", label: "KSIs: ", icon: "FaBook", color: "teal" },
      ],
      sources: "Sources: NIST SP 800-53 Rev. 5; FedRAMP, Key Security Indicators. Chapter 01, “Federal requirements and evidence.”",
      say: `Here's what this check proves, against NIST's control catalog. The role groups file, the permissions file and the role register support separation of duties and least privilege. The chapter pairs them with one of FedRAMP's Key Security Indicators. Those are written for cloud service providers, so the agency uses them as a vocabulary for its own evidence. The security officer keeps all three files. The check supports these controls; the agency's assessor decides whether a control is satisfied.`,
      detail: `Federal requirements and evidence: AC-5 Separation of Duties; AC-6 Least Privilege; KSI-IAM-ELP; the ISSO keeps role-groups.csv, permissions.csv and the role register. The check supports these controls; the agency's assessor decides whether a control is satisfied. KSIs are FedRAMP's indicators for cloud service providers; the agency uses them as a vocabulary for its own evidence.`,
      cite: [],
      ref: "“Federal requirements and evidence”",
    },
    {
      part: "How", title: "Dangers, and the guard for each",
      body: [
        { table: { head: ["Danger", "Mitigation"], w: [4.2, 7.95], rows: [
          ["A clean answer from the wrong tenant", "The export stops when TenantID isn't the settings' tenant; ACC-02 checks the snapshot again"],
          ["A reader role held standing", "Hold the read roles through PIM (Access & Privilege); the export runs only while the role is active"],
          ["The register drifts from the charter", "The register's approvedBy and reviewBy columns; ROLE rows warn when a review is overdue"],
        ] }, pt: 13.5 },
      ],
      sources: "Sources: examples/information-protection (Export-IpBaseline, Invoke-IpAccess). Chapter 01, “Dangers.”",
      say: `What can go wrong? A clean answer from the wrong tenant. The export stops when the connected tenant isn't the settings' tenant, and the snapshot row checks the snapshot again. A reader role held standing. Hold the read roles through Privileged Identity Management, as the book Access and Privilege describes, so the export runs only while the role is active. And the register drifting from the charter. The register's approved-by and review-by columns guard that, and the role rows warn when a review is overdue.`,
      detail: `Dangers in the read path. A clean answer from the wrong tenant: the export stops when TenantID isn't the settings' tenant; ACC-02 checks the snapshot again. A reader role held standing: hold the read roles through PIM (Access & Privilege); the export runs only while the role is active. The register drifts from the charter: the register's approvedBy and reviewBy columns; ROLE rows warn when a review is overdue.`,
      cite: [],
      ref: "“Dangers”",
    },
    {
      part: "How", title: "Done when: the chapter's checklist",
      body: [
        { cols: [[{ bullets: [
          "Settings for each environment, with cloud and the tenant filled in",
          "The read roles in config/calls.json assigned through PIM to the operator account",
        ], label: "The read path", color: "navy", pt: 14 }], [{ bullets: [
          "The role register filled from the insider risk charter",
          "Invoke-IpAccess passes on the test tenant's export",
        ], label: "The register and the check", color: "teal", pt: 14 }]] },
        { callout: "Chapter 02, The Baseline Export, is the one place the kit touches Purview: it reads only, reads the right tenant, and says what it read.", label: "Next: ", icon: "FaRoute", color: "amber" },
      ],
      sources: "Sources: Chapter 01, “Checklist”; “Continue the book.” Chapter 02, opening.",
      say: `Here's what done looks like. Settings for each environment, with the cloud and the tenant filled in. The read roles in the calls file assigned through Privileged Identity Management to the operator account. The role register filled from the insider risk charter. And the access check passing on the test tenant's export. Next, Chapter 2 is the baseline export: the one place the kit touches Purview. Thanks for watching.`,
      detail: `Checklist: Settings for each environment, with cloud and the tenant filled in. The read roles in config/calls.json assigned through PIM to the operator account. The role register filled from the insider risk charter. Invoke-IpAccess passes on the test tenant's export. Next: Chapter 02 — The Baseline Export.`,
      cite: [],
      ref: "“Checklist”; “Continue the book”",
    },
  ],
});
