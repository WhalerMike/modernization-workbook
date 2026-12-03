// Building Information Protection, Chapter 02 — The Baseline Export: the narrated tour.
// Every fact comes from docs/project-plans/developer-workbooks/information-protection/02-the-baseline-export.md;
// cite names are that chapter's footnotes. Layout and notes: ../_build/devwb.js.
// Build (Git Bash): source /c/tmp/deckenv.sh && DATECODE="…" node presentations/dw-ip-02-baseline-export/build.js
require("../_build/devwb.js")({
  workbook: "ip", chapter: 2, dir: __dirname,
  base: "DW_IP_02_Baseline_Export",
  title: "The Baseline Export",
  map: "Why one export · what Learn and the book give · what they leave · runners · one shell at a time · the manifest · who · two labs · facts · evidence · dangers",
  slides: [
    {
      say: `Welcome to Building Information Protection, a developer workbook in the Federal Modernization Workbook. This is Chapter 2: the baseline export. Every later check reads a file, not the tenant. The export is the one place the kit touches Purview, so it reads only, reads the right tenant, and says what it read. We'll start from the configuration baseline commands in the book Information Protection and Microsoft Learn's pages, read how the kit turns them into one export with a tenant check and a manifest, then walk two labs, the facts, the evidence and the dangers. The chapter has been reviewed and approved, and the code is illustrative, tested against fixtures.`,
      detail: `The code behind the baseline export in the guide's G12 Operations and evidence. Information Protection, Chapter 12 (the configuration baseline) gives three blocks of commands that write nine JSON files. You read how Export-IpBaseline turns them into one export with a tenant check, seven more reads the later chapters need, and a manifest. Lab 1 lists the reads and exports a fixture tenant; Lab 2 exports a test tenant. Read cmdlets only. Review status: approved (last reviewed December 2, 2026).`,
      cite: [],
      ref: "Opening; “In this chapter”",
    },
    {
      part: "Why", title: "Why one export, and why it only reads",
      body: [
        { lead: "Every later check reads a file, not the tenant. The export is the one place the kit touches Purview." },
        { cols: [[{ bullets: [
          "Which files a snapshot holds, and which shell each came from",
          "Which optional reads were skipped, and why",
          "That the snapshot came from the tenant the settings name",
        ], label: "By the end of the chapter you can say", color: "navy", pt: 14 }], [{ bullets: [
          "The developer who owns the export",
          "The operator who schedules it",
        ], label: "Who it's for", color: "teal", pt: 14 }]] },
      ],
      sources: "Sources: Chapter 02, opening, “Goal and audience.”",
      say: `Why one export? Because every later check reads a file, not the tenant. That makes the export the one place the kit touches Purview, so it has three jobs: it reads only, it reads the right tenant, and it says what it read. By the end of this chapter you can say which files a snapshot holds, which shell each came from, which optional reads were skipped and why, and that the snapshot came from the tenant the settings name. It's for the developer who owns the export and the operator who schedules it.`,
      detail: `Goal and audience: for the developer who owns the export and the operator who schedules it. By the end you can say which files a snapshot holds, which shell each came from, which optional reads were skipped and why, and that the snapshot came from the tenant the settings name. You need PowerShell 7.1 or later with Pester 5 for Lab 1.`,
      cite: [],
      ref: "Opening; “Goal and audience”",
    },
    {
      part: "Why", title: "What the configuration baseline gives you",
      body: [
        { table: { head: ["Block", "Shell", "Files it writes"], w: [1.4, 3.4, 7.35], rows: [
          ["1", "Security & Compliance PowerShell", "labels, label-policies, autolabel-policies, autolabel-rules, dlp-policies, dlp-rules (.json)"],
          ["2", "Exchange Online PowerShell", "irm-configuration.json, audit-status.json"],
          ["3", "AIPService module", "aipservice-configuration.json"],
        ] }, pt: 13 },
        { cols: [[{ callout: "read in Exchange Online PowerShell: in Security & Compliance PowerShell, UnifiedAuditLogIngestionEnabled always reads False.", label: "Audit status: ", icon: "FaTriangleExclamation", color: "amber" }], [{ callout: "Get-AipServiceConfiguration is the only way to see the super user state.", label: "Rights Management: ", icon: "FaKey", color: "teal" }]] },
      ],
      sources: "Sources: Learn, Turn auditing on or off; Get-AipServiceConfiguration. Chapter 02, “What Book 20 gives you.”",
      say: `Start from what the book Information Protection already gives you. Its configuration baseline is three blocks of commands that write nine JSON files. The first connects to Security and Compliance PowerShell and exports labels, label policies, auto-labeling policies and rules, and D L P policies and rules. The second connects to Exchange Online PowerShell for the I R M configuration and audit status. The third connects to the A I P Service module for the Rights Management configuration. Microsoft Learn explains two choices. Audit status is read in Exchange Online, because in Security and Compliance PowerShell the ingestion setting always reads false. And Learn says you must use PowerShell to see the full protection configuration, which is the only way to see the super user state.`,
      detail: `Information Protection, Chapter 12's three blocks connect to Security & Compliance PowerShell and export labels.json, label-policies.json, autolabel-policies.json, autolabel-rules.json, dlp-policies.json and dlp-rules.json; connect to Exchange Online PowerShell for irm-configuration.json and audit-status.json; and connect to the AIPService module for aipservice-configuration.json. Audit status is read in Exchange Online PowerShell because in Security & Compliance PowerShell UnifiedAuditLogIngestionEnabled always reads False. Get-AipServiceConfiguration is the only way to see the super user state: "You must use PowerShell to see a full list of protection configuration values."`,
      cite: ["ip02-audit", "ip02-aip"],
      ref: "“Start with Book 20's commands” — “What Book 20 gives you”",
    },
    {
      part: "What", title: "What the three blocks leave to you",
      body: [
        { table: { head: ["The gap", "What the export does"], w: [3.4, 8.75], rows: [
          ["Which tenant answered", "The blocks connect and read; nothing checks the tenant. The export checks it before any read"],
          ["The reads the checks need beyond the nine", "Seven more: the type catalog, policy configuration (co-authoring), audit retention policies, role group members, mail flow rules, message encryption configuration and, optionally, content explorer counts"],
          ["One shell at a time", "Chapter 12 disconnects between blocks; the export does the same, in the same order"],
          ["A record of the export", "Which reads ran, how many items each returned, which optional reads were off"],
        ] }, pt: 12.5 },
      ],
      sources: "Sources: Chapter 02, “What it leaves to you.”",
      say: `What do the three blocks leave to you? First, which tenant answered: the blocks connect and read, and nothing checks the tenant. Second, the reads the checks need beyond the nine files. There are seven more: the sensitive information type catalog, the policy configuration for co-authoring, audit retention policies, role group members, mail flow rules, the message encryption configuration and, optionally, content explorer counts. Third, one shell at a time. The book's blocks disconnect between shells, and the export does the same, in the same order. And fourth, a record of the export: which reads ran, how many items each returned, and which optional reads were off.`,
      detail: `What it leaves to you. Which tenant answered: the blocks connect and read; nothing checks the tenant. The reads the checks need beyond the nine: the sensitive information type catalog, the policy configuration (co-authoring), audit retention policies, role group members, mail flow rules, the message encryption configuration and, optionally, content explorer counts. One shell at a time: Chapter 12 disconnects between blocks; the export does the same, in the same order. A record of the export: which reads ran, how many items each returned, which optional reads were off.`,
      cite: [],
      ref: "“What it leaves to you”",
    },
    {
      part: "What", title: "Runners: the same code reads a tenant or a fixture",
      body: [
        { cols: [[{ bullets: [
          "Connect-IPPSSession, Connect-ExchangeOnline -ShowBanner:$false or Connect-AipService",
          "Delegated with the settings' adminUpn, or app-only with a certificate (settings.app) for the two Exchange module shells",
          "After each Exchange module connection, Get-ConnectionInformation: a TenantID that isn't the settings' tenantId stops the run. “Nothing was read.”",
          "The Rights Management read runs delegated only",
        ], label: "New-IpLiveRunner", color: "navy", pt: 13 }], [{ bullets: [
          "Reads tests/fixtures/tenant/<cmdlet>.json instead",
          "Logs each connect, read and disconnect",
          "So a test can show the shells run one at a time",
        ], label: "New-IpFixtureRunner", color: "teal", pt: 13 }]], split: 0.58 },
      ],
      sources: "Sources: Learn, App-only authentication; Connect-AipService. examples/information-protection (runners). Chapter 02, “The code” — “Runners.”",
      say: `The export calls cmdlets through a runner, so the same code reads a tenant or a fixture. The live runner connects to each shell, delegated with the settings' admin account, or app-only with a certificate for the two Exchange module shells, as Learn's app-only page describes. After each Exchange module connection it reads the connection information, and if the tenant I D isn't the settings' tenant, it stops: nothing was read. The Rights Management read runs delegated only, because Learn's Connect A I P Service page doesn't settle certificate sign-in clearly. The fixture runner reads a file per cmdlet instead, and logs each connect, read and disconnect, so a test can show the shells run one at a time.`,
      detail: `New-IpLiveRunner connects with Connect-IPPSSession, Connect-ExchangeOnline -ShowBanner:$false or Connect-AipService, delegated with the settings' adminUpn, or app-only with a certificate (settings.app) for the two Exchange module shells. After each Exchange module connection it calls Get-ConnectionInformation and stops if the connected session's TenantID isn't the settings' tenantId: "Nothing was read." It disconnects with Disconnect-ExchangeOnline -Confirm:$false or Disconnect-AipService. The Rights Management read runs delegated only; Learn's Connect-AipService page doesn't settle certificate sign-in clearly (its syntax block lists no certificate parameter set, while its Example 4 uses -CertificateThumbprint with -ServicePrincipal). New-IpFixtureRunner reads tests/fixtures/tenant/<cmdlet>.json instead, and logs each connect, read and disconnect.`,
      cite: ["ip02-app", "ip02-aipconnect"],
      ref: "“The code” — “Runners”",
    },
    {
      part: "What", title: "The export: one shell at a time",
      body: [
        { steps: [
          { title: "scc, then exo, then aip", text: "Export-IpBaseline runs every read in config/calls.json for one shell, disconnects, and moves to the next" },
          { title: "Role group members expand", text: "Get-RoleGroupMember -Identity for each role group the role register names" },
          { title: "Content explorer counts expand", text: "Export-ContentExplorerData per type the class register names that is in the catalog just read, in each workload (EXO, ODB, SharePoint); keeps TotalCount" },
          { title: "The snapshot folder", text: "One JSON file per read, and manifest.json: tenant, cloud, mode, each read's status and count, every file's SHA-256" },
        ], pt: 13 },
        { callout: "a type the tenant doesn't have isn't sent; Chapter 03 reports it.", label: "Missing types: ", icon: "FaListCheck", color: "amber" },
      ],
      sources: "Sources: Learn, Export-ContentExplorerData. examples/information-protection (Export-IpBaseline). Chapter 02, “The export.”",
      say: `The export itself runs every read in the calls file for one shell, disconnects, and moves to the next: Security and Compliance, then Exchange Online, then the A I P Service module. Two reads expand. Role group members run once for each role group the role register names. And content explorer counts run once for each sensitive information type the class register names that's in the catalog the export has just read, in each workload: Exchange, OneDrive and SharePoint. The kit keeps the total count Learn's page describes. A type the tenant doesn't have isn't sent; Chapter 3 reports it. The snapshot folder gets one JSON file per read, and a manifest with the tenant, cloud, mode, each read's status and count, and every file's hash.`,
      detail: `Export-IpBaseline runs every read in config/calls.json for one shell, disconnects, and moves to the next: scc, then exo, then aip. Role group members run Get-RoleGroupMember -Identity for each role group the role register names. Content explorer counts run Export-ContentExplorerData for each sensitive information type the class register names that is in the catalog the export has just read, in each workload (EXO, ODB, SharePoint), and keep TotalCount. A type the tenant doesn't have isn't sent; Chapter 03 reports it. The snapshot folder gets one JSON file per read and a manifest.json with the tenant, cloud, mode, each read's status and count, and every file's SHA-256.`,
      cite: ["ip02-ce"],
      ref: "“The code” — “The export”",
    },
    {
      part: "What", title: "The tests, and what the fixtures can't prove",
      body: [
        { bullets: [
          "Connects one shell at a time and disconnects each",
          "Writes every declared file, and the tenant in the manifest",
          "Reads the same items as the committed November snapshot",
          "Counts only types the tenant has",
          "Skips an optional read the settings turn off, and says so",
        ], label: "tests/Kit.Tests.ps1, tag ch02", color: "navy", pt: 14 },
        { callout: "the fixtures' property names follow the cmdlets' parameter names on Learn, which doesn't list the cmdlets' output properties. Lab 2 is where a real export shows the real names.", label: "Illustrative code: ", icon: "FaFileShield", color: "red" },
      ],
      sources: "Sources: examples/information-protection (tests/Kit.Tests.ps1). Chapter 02, “The tests,” the “Illustrative code” callout.",
      say: `The chapter's tests pin the export's behavior. It connects one shell at a time and disconnects each. It writes every declared file, and the tenant in the manifest. It reads the same items as the committed November snapshot. It counts only types the tenant has. And it skips an optional read the settings turn off, and says so. One caution. Lab 1 reads a fictional fixture tenant, and the fixtures' property names follow the cmdlets' parameter names on Learn, because Learn doesn't list the cmdlets' output properties. Lab 2 is where a real export shows the real names. The kit hasn't been run against a production tenant.`,
      detail: `tests/Kit.Tests.ps1, tag ch02: the export connects one shell at a time and disconnects each; writes every declared file and the tenant in the manifest; reads the same items as the committed November snapshot; counts only types the tenant has; and skips an optional read the settings turn off, saying so. Illustrative code: Lab 1 reads a fictional fixture tenant. The fixtures' property names follow the cmdlets' parameter names on Learn, which doesn't list the cmdlets' output properties; Lab 2 is where a real export shows the real names. The kit hasn't been run against a production tenant.`,
      cite: [],
      ref: "“The tests”; the “Illustrative code” callout",
    },
    {
      part: "Who", title: "Who owns the export, who schedules it",
      body: [
        { cards: [
          { title: "Developer", text: "Owns the export, the runners and their tests; a property name that differs is a kit change, made with a test", color: "navy" },
          { title: "Operator", text: "Schedules the export, holds the read roles through PIM, keeps the modules at the versions Learn requires", color: "teal" },
          { title: "ISSO", text: "Reviews the -ListOnly table; keeps the dated snapshot and its manifest with the change ticket", color: "amber" },
        ], pt: 13.5 },
        { callout: "it names groups, label rights and super users: keep it with the system security plan's access.", label: "The snapshot: ", icon: "FaTriangleExclamation", color: "red" },
      ],
      sources: "Sources: Chapter 02, “Goal and audience,” “Lab 2,” “Federal requirements and evidence,” “Dangers,” “Checklist.”",
      say: `Who's involved? The developer owns the export, the runners and their tests; when a real property name differs from the fixtures', that's a change to the kit, made with a test. The operator schedules the export, signs in with the read roles through Privileged Identity Management, and keeps the modules at the versions Learn requires. The security officer reviews the list of reads with the operator, and keeps the dated snapshot and its manifest, committed with the change ticket. And everyone treats the snapshot with care: it names groups, label rights and super users, so it's kept with the system security plan's access.`,
      detail: `Audience: the developer who owns the export and the operator who schedules it. Checklist: modules at the versions in Verified facts on the operator's workstation; Export-IpBaseline -ListOnly reviewed with the ISSO. Federal requirements and evidence: the ISSO keeps the dated snapshot folder and its manifest, committed with the change ticket. Lab 2 step 3: a property name that differs is a change to the kit, made with a test. Lab 2 step 4 and Dangers: the snapshot names groups, label rights and super users, so keep it with the system security plan's access, or delete it.`,
      cite: [],
      ref: "“Goal and audience”; “Checklist”; “Dangers”",
    },
    {
      part: "How", title: "Lab 1: list every read without connecting",
      body: [
        { terminal: "02-3", pt: 10 },
      ],
      sources: "Sources: examples/information-protection (config/calls.json). Chapter 02, “Lab 1: fixtures, no tenant,” step 1.",
      say: `Lab 1 needs PowerShell 7 with Pester, in the kit's folder, with a results folder for this run. Step 1 lists every read, its shell, its file and its role, without connecting. Sixteen reads, in the order the export runs them: eleven in Security and Compliance, four in Exchange Online, and one in the A I P Service module. The file column is the book's nine file names plus seven more. The roles are where least privilege starts; the agency confirms them.`,
      detail: `You need PowerShell 7.1 or later with Pester 5. Set-Location C:\\FMWLabs\\information-protection-code\\information-protection, then make the run folder $Run. Step 1: ./Export-IpBaseline.ps1 -SettingsPath tests/fixtures/settings.lab.json -ListOnly. Sixteen reads, in the order the export runs them. The roles are where least privilege starts; the agency confirms them.`,
      cite: [],
      ref: "“Lab 1: fixtures, no tenant,” step 1",
    },
    {
      part: "How", title: "Lab 1: export the fixture tenant",
      body: [
        { terminal: "02-4", pt: 10.5 },
      ],
      sources: "Sources: examples/information-protection (fictional fixture tenant). Chapter 02, “Lab 1: fixtures, no tenant,” step 2.",
      say: `Step 2 exports the fixture tenant through the same code path a live run uses. One line per read: Security and Compliance first, then Exchange Online, then Rights Management. Nine labels, four D L P policies, and nine content counts, which are three types the tenant has, in three workloads. The last line says sixteen files were exported, in fixture mode, from the Contoso tenant, and names the run's snapshot folder.`,
      detail: `Step 2: ./Export-IpBaseline.ps1 -SettingsPath tests/fixtures/settings.lab.json -FixturePath tests/fixtures/tenant -OutputPath "$Run/snapshot" -AsOf 2026-11-24T08:00:00Z. One line per read, Security & Compliance first, then Exchange Online, then Rights Management. Nine labels, four DLP policies, nine content counts (three types the tenant has, in three workloads). The last line names the run's snapshot folder, from the kit's folder.`,
      cite: [],
      ref: "“Lab 1: fixtures, no tenant,” step 2",
    },
    {
      part: "How", title: "Lab 1: the manifest's record, and the tests",
      body: [
        { cols: [[{ terminal: "02-5", lines: "1-8,17-19", pt: 10.5 }], [{ terminal: "02-6", pt: 10.5 }, { lead: "Every read says read. With reads.rightsManagement off, the last line would say skipped, and the file wouldn't be there." }]], split: 0.6 },
      ],
      sources: "Sources: examples/information-protection (manifest.json; tests/Kit.Tests.ps1). Chapter 02, “Lab 1: fixtures, no tenant,” steps 3 and 4.",
      say: `Step 3 reads the manifest's record of the reads: the shell, the cmdlet, the status and the count. Every read says read. If the Rights Management read were turned off in the settings, its line would say skipped, and the file wouldn't be there, so the record says what didn't run as well as what did. Step 4 runs the chapter's tests: eight pass, none fail. The run's results stay in its own folder; there's nothing to clean up.`,
      detail: `Step 3: (Get-Content "$Run/snapshot/manifest.json" | ConvertFrom-Json).reads | Format-Table shell, cmdlet, status, count -AutoSize. Every read says read. With reads.rightsManagement off, the last line would say skipped, and the file wouldn't be there. The slide leaves out the middle rows, all read. Step 4: Invoke-Pester -Path tests/Kit.Tests.ps1 -TagFilter ch02 -Output None -PassThru | Select-Object PassedCount, FailedCount. Expected: 8 passed, 0 failed. After the steps: Get-ChildItem C:\\FMWLabs\\results\\information-protection-02\\lab1 -Name.`,
      cite: [],
      ref: "“Lab 1: fixtures, no tenant,” steps 3 and 4",
    },
    {
      part: "How", title: "Lab 2: export a test tenant",
      body: [
        { steps: [
          { title: "Install the modules, if they aren't there", text: "Install-Module -Name ExchangeOnlineManagement, AIPService -Scope CurrentUser" },
          { title: "Export the test tenant; you sign in three times, once per shell", text: "./Export-IpBaseline.ps1 -SettingsPath <settings-file> -OutputPath <output-folder>/snapshot" },
          { title: "Compare the real property names with the fixtures'", text: "Get-Member on the first label: the checks read EncryptionEnabled, EncryptionRightsDefinitions, ApplyContentMarkingHeaderEnabled, ApplyContentMarkingHeaderText, Priority" },
          { title: "Back it out", text: "The export changed nothing: keep the snapshot with the system security plan's access, or Remove-Item -Recurse -Force <output-folder>" },
        ], pt: 12.5 },
        { callout: "a test tenant, never production; PowerShell 7.6 or later, ExchangeOnlineManagement 3.10 or later, AIPService 3.1.0.0 or later; read roles through PIM.", label: "Where: ", icon: "FaTriangleExclamation", color: "red" },
      ],
      sources: "Sources: Learn, About the Exchange Online PowerShell module; Install the AIPService PowerShell module. Chapter 02, “Lab 2: a test tenant.”",
      say: `Lab 2 uses a test tenant, never production, with PowerShell 7.6 or later, Exchange Online Management 3.10 or later, and A I P Service 3.1 or later, the versions Learn requires. Sign in with an account that holds the read roles through Privileged Identity Management. Step 1 installs the modules if they aren't there. Step 2 exports the test tenant; you sign in three times, once per shell. If it stops saying it connected to another tenant, the account signed in to the wrong tenant, and nothing was read. Step 3 compares the real property names on a label with the fixtures'. A name that differs is a change to the kit, made with a test. Step 4 backs it out: keep the snapshot with the system security plan's access, or delete it.`,
      detail: `Use a test tenant, never production, with PowerShell 7.6 or later, ExchangeOnlineManagement 3.10 or later and AIPService 3.1.0.0 or later. Sign in with an account that holds the read roles through PIM. 1 Install-Module -Name ExchangeOnlineManagement, AIPService -Scope CurrentUser. 2 ./Export-IpBaseline.ps1 -SettingsPath <settings-file> -OutputPath <output-folder>/snapshot; if it stops with "Connected to tenant …, not the settings' tenant", nothing was read. 3 (Get-Content <output-folder>/snapshot/labels.json | ConvertFrom-Json)[0] | Get-Member -MemberType NoteProperty | Select-Object Name; the checks read EncryptionEnabled, EncryptionRightsDefinitions, ApplyContentMarkingHeaderEnabled, ApplyContentMarkingHeaderText and Priority from a label. 4 Remove-Item -Recurse -Force <output-folder>. The snapshot names groups, label rights and super users.`,
      cite: ["ip02-exo", "ip02-aipinstall"],
      ref: "“Lab 2: a test tenant”",
    },
    {
      part: "How", title: "The facts the code depends on",
      body: [
        { table: { head: ["Item", "Value"], w: [3.0, 9.15], rows: [
          ["Labels", "Get-Label, Security & Compliance PowerShell only; -IncludeDetailedLabelActions expands label actions into properties"],
          ["Content counts", "Export-ContentExplorerData returns TotalCount, MorePagesAvailable, RecordsReturned, PageCookie; one type or label per call"],
          ["Module and PowerShell", "ExchangeOnlineManagement 3.10.0 and later need PowerShell 7.6.0; AIPService needs 3.1.0.0 for PowerShell 7.4 and later"],
          ["App-only", "-CertificateThumbPrint, -AppID, -Organization (the primary .onmicrosoft.com domain); the thumbprint works only on Windows"],
          ["Rights Management unattended", "Connect-AipService's syntax lists no certificate parameter set; its Example 4 uses one. The kit keeps this read delegated"],
        ] }, pt: 12 },
      ],
      sources: "Sources: Learn, Get-Label; Export-ContentExplorerData; Exchange Online PowerShell module; AIPService install; App-only authentication; Connect-AipService. Chapter 02, “Verified facts.”",
      say: `These are the facts the code depends on, all from Microsoft Learn. Get Label runs only in Security and Compliance PowerShell, and a switch expands label actions into properties. Export Content Explorer Data returns a total count and paging fields, one type or label per call. Exchange Online Management 3.10 and later need PowerShell 7.6, and A I P Service needs 3.1 for PowerShell 7.4 and later. App-only sign-in takes a certificate thumbprint, an app I D and the primary on-microsoft domain, and the thumbprint works only on Windows. And Connect A I P Service's syntax lists no certificate parameter set, while one of its examples uses a certificate, so the kit keeps that read delegated.`,
      detail: `Verified facts (audit status and the Rights Management configuration are on the "What the configuration baseline gives you" slide). Labels: Get-Label, Security & Compliance PowerShell only; -IncludeDetailedLabelActions expands label actions into properties. Content counts: Export-ContentExplorerData returns TotalCount, MorePagesAvailable, RecordsReturned, PageCookie; one type or label per call. Module and PowerShell: ExchangeOnlineManagement 3.10.0 and later need PowerShell 7.6.0; AIPService needs 3.1.0.0 for PowerShell 7.4 and later. App-only: Connect-IPPSSession and Connect-ExchangeOnline with -CertificateThumbPrint, -AppID and -Organization (the primary .onmicrosoft.com domain); the thumbprint works only on Windows. Rights Management unattended: Connect-AipService's syntax block lists no certificate parameter set, while its Example 4 uses -CertificateThumbprint with -ServicePrincipal; the kit keeps this read delegated.`,
      cite: ["ip02-label", "ip02-ce", "ip02-exo", "ip02-aipinstall", "ip02-app", "ip02-aipconnect"],
      ref: "“Verified facts”",
    },
    {
      part: "How", title: "Federal requirements and the evidence",
      body: [
        { table: { head: ["Requirement it supports", "KSI", "What the ISSO keeps"], w: [4.9, 2.3, 4.95], rows: [
          ["CM-3 Configuration Change Control; CA-7 Continuous Monitoring", "KSI-CMT-LMC", "The dated snapshot folder and its manifest, committed with the change ticket"],
        ] }, pt: 13.5 },
        { lead: "The export supports these controls; the agency's assessor decides whether a control is satisfied." },
        { callout: "Governance, Drift & Evidence, Appendix A lists CM-2, CM-2(2) and CM-2(3) among KSI-SVC-ACM's related controls, not CA-7 or CM-3, so this row doesn't name it.", label: "Not named: ", icon: "FaBook", color: "teal" },
      ],
      sources: "Sources: NIST SP 800-53 Rev. 5; FedRAMP, Key Security Indicators. Chapter 02, “Federal requirements and evidence.”",
      say: `Here's what the export proves, against NIST's control catalog. The dated snapshot folder and its manifest, committed with the change ticket, support configuration change control and continuous monitoring. The chapter pairs them with one of FedRAMP's Key Security Indicators. It also explains an indicator it leaves out: the requirements mapping in Governance, Drift and Evidence ties that one to the baseline configuration controls, not to these two, so this row doesn't name it. The export supports these controls; the agency's assessor decides whether a control is satisfied.`,
      detail: `Federal requirements and evidence: CM-3 Configuration Change Control; CA-7 Continuous Monitoring; KSI-CMT-LMC; the ISSO keeps the dated snapshot folder and its manifest, committed with the change ticket. KSI-SVC-ACM appears only beside a control it cites: Governance, Drift & Evidence, Appendix A lists CM-2, CM-2(2) and CM-2(3) among that indicator's related controls, not CA-7 or CM-3, so a row whose evidence supports those controls doesn't name it. The export supports these controls; the agency's assessor decides whether a control is satisfied.`,
      cite: [],
      ref: "“Federal requirements and evidence”",
    },
    {
      part: "How", title: "Dangers, and the guard for each",
      body: [
        { table: { head: ["Danger", "Mitigation"], w: [5.0, 7.15], rows: [
          ["Two Exchange module shells at once, with cmdlets of the same name", "One shell at a time, disconnected before the next"],
          ["An export from the wrong tenant", "Get-ConnectionInformation against tenantId before any read"],
          ["A snapshot in a public place", "It names groups, rights and super users: keep it with the system security plan's access"],
          ["A property name that differs from the fixtures", "Lab 2 step 3; a kit change with a test, never a silent default"],
        ] }, pt: 13 },
      ],
      sources: "Sources: examples/information-protection (Export-IpBaseline, runners). Chapter 02, “Dangers.”",
      say: `What can go wrong? Two Exchange module shells open at once, with cmdlets of the same name. The guard is one shell at a time, disconnected before the next. An export from the wrong tenant: the connection's tenant is checked against the settings before any read. A snapshot left in a public place: it names groups, rights and super users, so it's kept with the system security plan's access. And a property name that differs from the fixtures: Lab 2's comparison finds it, and the fix is a kit change with a test, never a silent default.`,
      detail: `Dangers in the export. Two Exchange module shells at once, with cmdlets of the same name: one shell at a time, disconnected before the next. An export from the wrong tenant: Get-ConnectionInformation against tenantId before any read. A snapshot in a public place: it names groups, rights and super users; keep it with the system security plan's access. A property name that differs from the fixtures: Lab 2 step 3; a kit change with a test, never a silent default.`,
      cite: [],
      ref: "“Dangers”",
    },
    {
      part: "How", title: "Done when: the chapter's checklist",
      body: [
        { cols: [[{ bullets: [
          "Modules at the versions in Verified facts on the operator's workstation",
          "Export-IpBaseline -ListOnly reviewed with the ISSO",
        ], label: "Before the first export", color: "navy", pt: 14 }], [{ bullets: [
          "A test-tenant export with the tenant check passing",
          "Real property names compared with the fixtures'",
        ], label: "The test tenant", color: "teal", pt: 14 }]] },
        { callout: "Chapter 03, The Data Inventory, checks the class register against the type catalog and summarizes the counts this export took.", label: "Next: ", icon: "FaRoute", color: "amber" },
      ],
      sources: "Sources: Chapter 02, “Checklist”; “Continue the book.” Chapter 03, “In this chapter.”",
      say: `Here's what done looks like. The modules at the versions Learn requires, on the operator's workstation. The list of reads reviewed with the security officer. A test-tenant export with the tenant check passing. And the real property names compared with the fixtures'. Next, Chapter 3 is the data inventory: it checks the class register against the tenant's type catalog, and summarizes the counts this export took. Thanks for watching.`,
      detail: `Checklist: Modules at the versions in Verified facts on the operator's workstation. Export-IpBaseline -ListOnly reviewed with the ISSO. A test-tenant export with the tenant check passing. Real property names compared with the fixtures'. Next: Chapter 03 — The Data Inventory.`,
      cite: [],
      ref: "“Checklist”; “Continue the book”",
    },
  ],
});
