// Building Information Protection, Chapter 07 — Audit and the Synthetic Events: the narrated tour.
// Every fact comes from docs/project-plans/developer-workbooks/information-protection/07-audit-and-the-synthetic-events.md;
// cite names are that chapter's footnotes. Layout and notes: ../_build/devwb.js.
// Build (Git Bash): source /c/tmp/deckenv.sh && DATECODE="…" node presentations/dw-ip-07-audit-synthetic-events/build.js
require("../_build/devwb.js")({
  workbook: "ip", chapter: 7, dir: __dirname,
  base: "DW_IP_07_Audit_Synthetic_Events",
  title: "Audit and the Synthetic Events",
  map: "A setting says the log is on; an event says it works · the guide's Validate step · Learn's facts · what it leaves · the search and the check · who · two labs · evidence · dangers",
  slides: [
    {
      say: `Welcome to Building Information Protection, a developer workbook in the Federal Modernization Workbook. This is Chapter 7: audit and the synthetic events. An audit setting says the log is on. A synthetic event, found where it should be and in time, says the log works. We'll start from the guide's Validate step and what Microsoft Learn says about the audit log, read the search that records each test and the check that times it, and walk two labs, including one event that arrives late. The chapter has been reviewed and approved; the code is illustrative, tested against fixtures.`,
      detail: `The code behind the guide's G10 Audit, insider risk and communication compliance, its audit check for G11, and the guide's synthetic events, which are the minimum evidence for the Information Protection book's part of closure-map row CM-14. You read how Search-IpSyntheticEvents records the search with its test, and how Invoke-IpAudit checks ingestion, retention and timing. Lab 1 finds one late event; Lab 2 runs the test in a test tenant.`,
      cite: [],
      ref: "Opening; “In this chapter”",
    },
    {
      part: "Why", title: "Why a synthetic event, not an audit setting",
      body: [
        { lead: "An audit setting says the log is on. A synthetic event, found where it should be and in time, says the log works." },
        { cols: [[{ bullets: [
          "Show, for one test, what was done",
          "When the search ran",
          "Which events it found",
          "How long each took to appear",
        ], label: "By the end of the chapter you can", color: "navy", pt: 14 }], [{ bullets: [
          "The developer who owns the audit checks",
          "The operator who runs the quarterly synthetic tests",
        ], label: "Who it's for", color: "teal", pt: 14 }]] },
      ],
      sources: "Sources: Chapter 07, opening, “Goal and audience.”",
      say: `Why a synthetic event, and not just the audit setting? Because a setting only says the log is on. A test event, found where it should be and within the planned time, says the log actually works. By the end of this chapter you can show, for one test, what was done, when the search ran, which events it found, and how long each took to appear. It's for the developer who owns the audit checks, and the operator who runs the quarterly synthetic tests.`,
      detail: `Goal: by the end you can show, for one test, what was done, when the search ran, which events it found and how long each took to appear. Audience: the developer who owns the audit checks and the operator who runs the quarterly synthetic tests.`,
      cite: [],
      ref: "“Goal and audience”",
    },
    {
      part: "Why", title: "What the guide's Validate step gives you",
      body: [
        { steps: [
          { title: "Read the audit status in Exchange Online PowerShell", text: "Get-AdminAuditLogConfig; in Security & Compliance PowerShell the property always reads False" },
          { title: "List the audit retention policies", text: "Get-UnifiedAuditLogRetentionPolicy" },
          { title: "Search the test user's label events", text: "The last four hours (G10); G11 searches CopilotInteraction" },
          { title: "The test itself", text: "As the test user, in Office for the web, apply a label to a test document, then remove it" },
        ], pt: 13.5 },
      ],
      sources: "Sources: Learn, Turn auditing on or off; Audit log activities. Chapter 07, “What the guide gives you.”",
      say: `Here's what the guide gives you. Read the audit status in Exchange Online PowerShell. Learn says that in Security and Compliance PowerShell the same property always reads false, so the shell matters. List the audit retention policies. And search the test user's label events from the last four hours; the A I step searches Copilot interactions too. The Information Protection book supplies the test itself: as the test user, in Office for the web, apply a label to a test document, and then remove it.`,
      detail: `G10 reads Get-AdminAuditLogConfig in Exchange Online PowerShell (in Security & Compliance PowerShell the property always reads False), lists Get-UnifiedAuditLogRetentionPolicy, and searches the test user's label events of the last four hours. G11 searches CopilotInteraction. The Information Protection book's audit chapter (Chapter 10) gives the test: as the test user, in Office for the web, apply a label to a test document and then remove it.`,
      cite: ["ip07-on", "ip07-ops"],
      ref: "“Start with the guide's Validate step” — “What the guide gives you”",
    },
    {
      part: "What", title: "What Microsoft Learn says about the audit log",
      body: [
        { table: { head: ["Item", "Value"], w: [3.4, 8.75], rows: [
          ["Where to read audit status", "Exchange Online PowerShell; always False in Security & Compliance PowerShell"],
          ["Label events", "Office for the web: FileSensitivityLabelApplied, FileSensitivityLabelRemoved; desktop apps: SensitivityLabelApplied, SensitivityLabelRemoved"],
          ["Copilot events", "CopilotInteraction"],
          ["Search latency", "No guaranteed latency"],
          ["Search roles", "View-Only Audit Logs or Audit Logs"],
          ["Audit in GCC", "Audit (Standard) and Audit (Premium), with one-year and ten-year retention, Available; search enhancements on engineering backlog"],
        ] }, pt: 12 },
      ],
      sources: "Sources: Learn, Turn auditing on or off; Audit log activities; Search the audit log; Search-UnifiedAuditLog best practices; Purview GCC deployments. Chapter 07, “Verified facts.”",
      say: `These are the facts from Microsoft Learn that the code depends on. Read the audit status in Exchange Online PowerShell. Office for the web records label applied and label removed under file sensitivity label operations; desktop apps use different names. Copilot records a Copilot interaction. Learn gives no guaranteed latency for audit search. Searching needs the View-Only Audit Logs or Audit Logs role. And in G C C, Learn's planning page lists Audit Standard and Audit Premium, with one-year and ten-year retention, as available, with audit search enhancements on the engineering backlog.`,
      detail: `Verified facts: where to read audit status, Exchange Online PowerShell, always False in Security & Compliance PowerShell (ip07-on). Label events: Office for the web records FileSensitivityLabelApplied and FileSensitivityLabelRemoved; desktop apps SensitivityLabelApplied and SensitivityLabelRemoved (ip07-ops). Copilot events: CopilotInteraction (ip07-ops). Search latency: no guaranteed latency (ip07-search). Search roles: View-Only Audit Logs or Audit Logs (ip07-bp). Audit in GCC: Audit (Standard) and Audit (Premium), with one-year and ten-year retention, Available; audit search enhancements on engineering backlog (ip07-gcc).`,
      cite: ["ip07-on", "ip07-ops", "ip07-search", "ip07-bp", "ip07-gcc"],
      ref: "“Verified facts”",
    },
    {
      part: "What", title: "What the guide's step leaves to you",
      body: [
        { cards: [
          { title: "When the test started", text: "Without it, “found” says nothing about delay. Learn gives no guaranteed latency; the plan sets the program's target, audit.synthetic.withinHours (four hours in the fixtures)", color: "navy" },
          { title: "One record", text: "The search, the operations expected, the start time and the events, in one file the evidence record can hash", color: "teal" },
        ], pt: 14 },
      ],
      sources: "Sources: Learn, Search the audit log (no guaranteed latency). Chapter 07, “What it leaves to you.”",
      say: `What does the guide's step leave to you? Two things. First, when the test started. Without a start time, found says nothing about delay. Learn gives no guaranteed latency for audit search, so the plan sets the program's own target, four hours in the fixtures. Second, one record: the search, the operations expected, the start time and the events found, all in one file that the evidence record can hash.`,
      detail: `When the test started: without it, "found" says nothing about delay. Learn gives no guaranteed latency for audit search; the plan sets the program's target (audit.synthetic.withinHours, four hours in the fixtures). One record: the search, the operations expected, the start time and the events, in one file the evidence record can hash.`,
      cite: ["ip07-search"],
      ref: "“What it leaves to you”",
    },
    {
      part: "What", title: "The search, written with its test",
      body: [
        { steps: [
          { title: "Connect", text: "Exchange Online PowerShell, through the runner (Chapter 02)" },
          { title: "Search", text: "Search-UnifiedAuditLog for the test user and the plan's operations, from the test's start to now" },
          { title: "Disconnect and write one JSON file", text: "startedAt, searchedAt, user, operations, and the events: time, user, operation, record type" },
        ], pt: 14 },
        { callout: "Search-IpSyntheticEvents.ps1 names one test user and a start time, so the test user's events can't be read as anything but a test.", label: "The script: ", icon: "FaUserClock", color: "teal" },
      ],
      sources: "Sources: examples/information-protection (Search-IpSyntheticEvents.ps1). Chapter 07, “The code,” “Dangers.”",
      say: `The first script records the search with its test. It connects to Exchange Online PowerShell through the runner from Chapter 2, runs the unified audit log search for the test user and the plan's operations, from the test's start until now, and disconnects. Then it writes one file: when the test started, when the search ran, the user, the operations expected, and each event found, with its time, user, operation and record type. Because it names one test user and one start time, those events can't be mistaken for anything but a test.`,
      detail: `Search-IpSyntheticEvents.ps1 connects to Exchange Online PowerShell through the runner (Chapter 02), runs Search-UnifiedAuditLog for the test user and the plan's operations from the test's start to now, disconnects, and writes startedAt, searchedAt, user, operations and the events (time, user, operation, record type) to one JSON file. Dangers: the test user's events read as anything but a test; mitigation: the search names one test user and a start time.`,
      cite: [],
      ref: "“The code”; “Dangers”",
    },
    {
      part: "What", title: "The audit check: ingestion, retention, timing",
      body: [
        { table: { head: ["Row", "What it checks"], w: [2.2, 9.95], rows: [
          ["AUD-01", "Ingestion on, from audit-status.json; a False fails with the reason to read it in Exchange Online PowerShell"],
          ["RET-nn", "Each retention policy the plan names, with its duration"],
          ["SYN-nn", "Each expected operation: found, and how many hours after the start; later than the target fails"],
          ["SYN-00", "Info, when no search is given"],
        ] }, pt: 13 },
        { lead: "synthetic.csv keeps the timing; the search file is copied into the run folder. Tag ch07 tests ingestion off, the late event and the search record." },
      ],
      sources: "Sources: examples/information-protection (Invoke-IpAudit, tests/Kit.Tests.ps1). Chapter 07, “The code.”",
      say: `The second script, the audit check, writes three kinds of rows. A U D 01 says ingestion is on, read from the audit status export. If it reads false, it fails, and says to read it in Exchange Online PowerShell. One R E T row for each retention policy the plan names, with its duration. And one S Y N row for each expected operation: found, and how many hours after the start. Later than the target fails. With no search given, there's a single information row. The timing goes into a synthetic C S V, and the search file is copied into the run folder. The chapter's tests cover ingestion off, the late event and the search record.`,
      detail: `Invoke-IpAudit writes AUD-01 ingestion on, from audit-status.json (a False fails with the reason to read it in Exchange Online PowerShell); RET-nn each retention policy the plan names, with its duration; SYN-nn each expected operation, found, and how many hours after the start (later than the target fails). With no search given, SYN-00 is Info. synthetic.csv keeps the timing; the search file is copied into the run folder. Tag ch07 covers ingestion off, the late event and the search record.`,
      cite: [],
      ref: "“The code”",
    },
    {
      part: "Who", title: "Who runs the test, who keeps the record",
      body: [
        { cards: [
          { title: "Developer", text: "Owns the audit checks: the search, the rows, the tests", color: "navy" },
          { title: "Operator", text: "Runs the synthetic test after ring 1, after ring 3, and quarterly", color: "teal" },
          { title: "ISSO", text: "Keeps synthetic-search.json, synthetic.csv and results.csv", color: "amber" },
        ], pt: 13.5 },
        { callout: "Lab 1 reads fictional fixtures. The kit searches only the test user's events and doesn't route audit data to the log platform; Security Operations & Telemetry, Chapter 04 does.", label: "Illustrative code: ", icon: "FaFileShield", color: "red" },
      ],
      sources: "Sources: Chapter 07, “Goal and audience,” the “Illustrative code” callout, “Federal requirements,” “Checklist.”",
      say: `Who's involved? The developer owns the audit checks. The operator runs the synthetic test after ring 1, after ring 3, and every quarter, each with its search file. And the security officer keeps the search file, the timing and the results. One caution: Lab 1 reads fictional fixtures, and the kit searches only the test user's events. It doesn't route audit data to the log platform. The Security Operations and Telemetry book does that, and the guide's pass also asks that the same events be found there.`,
      detail: `Audience: the developer who owns the audit checks and the operator who runs the quarterly synthetic tests. Checklist: a synthetic test after ring 1, after ring 3, and quarterly, each with its search file. What the ISSO keeps: synthetic-search.json, synthetic.csv, results.csv. Illustrative code: Lab 1 reads fictional fixtures. The kit searches only the test user's events. It doesn't route audit data to the log platform; Security Operations & Telemetry (Book 12), Chapter 04 does, and the guide's pass also asks that the events be found there.`,
      cite: [],
      ref: "“Goal and audience”; the “Illustrative code” callout; “Checklist”",
    },
    {
      part: "How", title: "Lab 1: the kit's folder and a run folder",
      body: [
        { terminal: "07-1", pt: 11.5 },
        { terminal: "07-2", pt: 11.5 },
        { bullets: [
          "PowerShell 7.1 or later with Pester 5",
          "The folder's name is your start time, in UTC: each run keeps its own results",
          "The data's date is -AsOf, which stays the same, so every run matches the page",
        ], label: "Setup", color: "navy", pt: 13 },
      ],
      sources: "Sources: examples/information-protection (fictional fixtures). Chapter 07, “Lab 1: fixtures, no tenant,” setup.",
      say: `Lab 1 needs PowerShell 7 point 1 or later with Pester 5, and no tenant. Go to the kit's folder, then make this run's results folder. Its name is the time you start, in U T C, so each run keeps its own results, and running the lab again never overwrites them. The data's date is set separately, with an as-of time that stays the same, so every run's results match the chapter.`,
      detail: `You need PowerShell 7.1 or later with Pester 5. Set-Location C:\\FMWLabs\\information-protection-code\\information-protection; $Run = "C:\\FMWLabs\\results\\information-protection-07\\lab1\\$(Get-Date -AsUTC -Format 'yyyy-MM-ddTHHmmssZ')"; New-Item -ItemType Directory -Path $Run -Force | Out-Null; $Run. The run's date is only the folder's name. The data's date is -AsOf, which stays the same, so every run's results match the page. The results folder sits outside the kit.`,
      cite: [],
      ref: "“Lab 1: fixtures, no tenant,” setup",
    },
    {
      part: "How", title: "Lab 1: search for the test, then check audit",
      body: [
        { terminal: "07-3", pt: 10.5 },
        { terminal: "07-4", lines: "2-7", pt: 10.5 },
      ],
      sources: "Sources: examples/information-protection (fictional fixtures). Chapter 07, “Lab 1: fixtures, no tenant,” steps 1–2.",
      say: `Step 1 searches the fixture tenant's audit log for the test user, as if the test started at nine in the morning. Three events, written to one file. Step 2 checks audit against the plan, with that search. Ingestion is on, and the one-year retention policy is in place. The applied label appeared an hour and a bit after the start, and the Copilot interaction in under an hour: both in time. But S Y N 02 fails. The label removal appeared five and a half hours after the test started, past the four-hour target.`,
      detail: `Step 1: ./Search-IpSyntheticEvents.ps1 -SettingsPath tests/fixtures/settings.lab.json -FixturePath tests/fixtures/tenant -UserId test.user@contoso.example -StartedAt 2026-11-24T09:00:00Z -OutputPath "$Run/synthetic.json" -AsOf 2026-11-24T15:00:00Z: 3 event(s) written. Step 2: ./Invoke-IpAudit.ps1 -SettingsPath tests/fixtures/settings.lab.json -SnapshotPath tests/fixtures/snapshots/2026-11-24 -SyntheticPath "$Run/synthetic.json" -OutputPath "$Run/audit" -AsOf 2026-11-24T15:00:00Z. AUD-01 Pass; RET-01 Pass, FMP-Audit-InfoProtection-1y, TwelveMonths, priority 200; SYN-01 Pass, FileSensitivityLabelApplied 1.2 h; SYN-02 Fail, FileSensitivityLabelRemoved 5.5 h, target 4 h; SYN-03 Pass, CopilotInteraction 0.8 h. audit: Fail (4 pass, 1 fail, 0 other). The slide leaves out step 2's command line.`,
      cite: [],
      ref: "“Lab 1: fixtures, no tenant,” steps 1–2",
    },
    {
      part: "How", title: "Lab 1: read the timing, run the tests",
      body: [
        { terminal: "07-5", pt: 11 },
        { cols: [[{ terminal: "07-6", pt: 11 }], [{ bullets: [
          "One late event: found, but 5.5 h after the start",
          "The timing is kept either way",
          "Nothing to clean up; list your runs with Get-ChildItem",
        ], label: "Expected result", color: "navy", pt: 13 }]], split: 0.5 },
      ],
      sources: "Sources: examples/information-protection (fictional fixtures; tests). Chapter 07, “Lab 1: fixtures, no tenant,” steps 3–4.",
      say: `Step 3 reads the timing file. Each operation, whether it was found, when it was created, and how many hours after the start: one point two, five point five, and point eight. That one late event is the point of the lab. It was found, but not in time, and the record says so either way. Step 4 runs the chapter's tests: three pass, none fail. There's nothing to clean up; this run's results stay in its own folder.`,
      detail: `Step 3: Import-Csv "$Run/audit/synthetic.csv" | Format-Table -AutoSize: FileSensitivityLabelApplied True 2026-11-24T10:12:00Z 1.2; FileSensitivityLabelRemoved True 2026-11-24T14:30:00Z 5.5; CopilotInteraction True 2026-11-24T09:48:00Z 0.8. Step 4: Invoke-Pester -Path tests/Kit.Tests.ps1 -TagFilter ch07 -Output None -PassThru | Select-Object PassedCount, FailedCount: 3 passed, 0 failed. After the steps: Get-ChildItem C:\\FMWLabs\\results\\information-protection-07\\lab1 -Name lists one line per run.`,
      cite: [],
      ref: "“Lab 1: fixtures, no tenant,” steps 3–4; after the steps",
    },
    {
      part: "How", title: "Lab 2: the test in a test tenant",
      body: [
        { steps: [
          { title: "Run the test in the browser", text: "As <test-user-upn>, in Office for the web: open the test document, apply a label, save, remove it, save; note <test-started-at>" },
          { title: "After an hour or more, search for it", text: "./Search-IpSyntheticEvents.ps1 -SettingsPath <settings-file> -UserId <test-user-upn> -StartedAt <test-started-at> -OutputPath <output-folder>/synthetic.json" },
          { title: "Export and check", text: "./Export-IpBaseline.ps1, then ./Invoke-IpAudit.ps1 with -SyntheticPath; a SYN row “not found” may only be late" },
          { title: "Back it out", text: "The label was removed in the test; keep the folder as the test record, or delete it" },
        ], pt: 12.5 },
        { callout: "a test tenant, never production; a test user licensed for Office for the web; the operator holds View-Only Audit Logs or Audit Logs.", label: "Where: ", icon: "FaTriangleExclamation", color: "red" },
      ],
      sources: "Sources: Learn, Search-UnifiedAuditLog best practices; Audit log activities. Chapter 07, “Lab 2: a test tenant.”",
      say: `Lab 2 uses a test tenant, never production, with a test user licensed for Office for the web and a test document in a test site. The operator needs the View-Only Audit Logs or Audit Logs role. First, run the test itself in the browser: as the test user, open the document, apply a label, save, remove the label, save, and note the time you started. After an hour or more, search for it. Then export and check. A synthetic row that fails as not found may only be late, so search again before you treat it as a gap. The label was already removed, so nothing else to back out.`,
      detail: `Use a test tenant, never production, with a test user licensed for Office for the web and a test document in a test site. The operator account needs View-Only Audit Logs or Audit Logs. Work in examples/information-protection. Placeholders: <settings-file>, <output-folder>, <test-user-upn>, <test-started-at> (UTC, yyyy-MM-ddTHH:mm:ssZ). 1 ./Search-IpSyntheticEvents.ps1 -SettingsPath <settings-file> -UserId <test-user-upn> -StartedAt <test-started-at> -OutputPath <output-folder>/synthetic.json. 2 ./Export-IpBaseline.ps1 -SettingsPath <settings-file> -OutputPath <output-folder>/snapshot; ./Invoke-IpAudit.ps1 -SettingsPath <settings-file> -SnapshotPath <output-folder>/snapshot -SyntheticPath <output-folder>/synthetic.json -OutputPath <output-folder>/audit. A SYN row that fails as "not found" may only be late: search again later. 3 The label was removed in the test; nothing else changed. Keep the folder as the test record or Remove-Item -Recurse -Force <output-folder>.`,
      cite: ["ip07-bp", "ip07-ops"],
      ref: "“Lab 2: a test tenant”",
    },
    {
      part: "How", title: "Federal requirements and the evidence",
      body: [
        { table: { head: ["Requirement it supports", "KSI", "What the ISSO keeps"], w: [4.2, 3.6, 4.35], rows: [
          ["AU-2, AU-12, AU-6, AU-11, SI-4", "KSI-MLA-LET, KSI-MLA-OSM", "synthetic-search.json, synthetic.csv, results.csv"],
        ] }, pt: 13.5 },
        { lead: "The check supports these controls; the agency's assessor decides whether a control is satisfied." },
        { callout: "for an assessor, the search file shows what was done, when the search ran, and what the log showed.", label: "Why one record: ", icon: "FaFileShield", color: "teal" },
      ],
      sources: "Sources: Chapter 07, “Federal requirements and evidence.”",
      say: `Here's what the check supports: five controls from NIST's catalog, A U 2, A U 12, A U 6, A U 11 and S I 4, and the two FedRAMP indicators the chapter pairs with them. The security officer keeps the search file, the timing file and the results. Because the search is written with its test record, an assessor sees what was done, when, and what the log showed. The check supports these controls; the agency's assessor decides whether each is satisfied.`,
      detail: `Requirement it supports: AU-2, AU-12, AU-6, AU-11, SI-4. KSI: KSI-MLA-LET, KSI-MLA-OSM. What the ISSO keeps: synthetic-search.json, synthetic.csv, results.csv. The check supports these controls; the agency's assessor decides whether a control is satisfied. The search is written with its test record, so an assessor sees what was done, when, and what the log showed.`,
      cite: [],
      ref: "“Federal requirements and evidence”",
    },
    {
      part: "How", title: "Dangers, and the guard for each",
      body: [
        { table: { head: ["Danger", "Mitigation"], w: [6.0, 6.15], rows: [
          ["Audit “fixed” because it read False in the wrong shell", "The export reads it in Exchange Online PowerShell"],
          ["A late event treated as missing", "Search again before you record a gap; record the timing either way"],
          ["The test user's events read as anything but a test", "The search names one test user and a start time"],
        ] }, pt: 14 },
      ],
      sources: "Sources: Learn, Turn auditing on or off. Chapter 07, “Dangers.”",
      say: `What goes wrong? Someone "fixes" audit because it read false in the wrong shell; the export reads it in Exchange Online PowerShell, where Learn says to. A late event gets treated as missing; search again before you record a gap, and record the timing either way. And the test user's events get read as something other than a test; the search names one test user and one start time.`,
      detail: `Audit "fixed" because it read False in the wrong shell: the export reads it in Exchange Online PowerShell. A late event treated as missing: search again before you record a gap; record the timing either way. The test user's events read as anything but a test: the search names one test user and a start time.`,
      cite: ["ip07-on"],
      ref: "“Dangers”",
    },
    {
      part: "How", title: "Done when: the chapter's checklist",
      body: [
        { bullets: [
          "The plan's retention policies and synthetic operations filled from the evidence contract",
          "A synthetic test after ring 1, after ring 3, and quarterly, each with its search file",
          "The same events found in the log platform",
        ], label: "Checklist", color: "navy", pt: 15 },
        { callout: "Chapter 08, Drift, Metrics and the Monthly Evidence Run.", label: "Next: ", icon: "FaRoute", color: "amber" },
      ],
      sources: "Sources: Chapter 07, “Checklist”; “Continue the book.”",
      say: `Here's what done looks like. The plan's retention policies and synthetic operations are filled in from the evidence contract. A synthetic test runs after ring 1, after ring 3, and every quarter, each with its search file. And the same events are found in the log platform. Next, Chapter 8: drift, metrics and the monthly evidence run. Thanks for watching.`,
      detail: `Checklist: the plan's retention policies and synthetic operations filled from the evidence contract; a synthetic test after ring 1, after ring 3, and quarterly, each with its search file; the same events found in the log platform. Next: Chapter 08 — Drift, Metrics and the Monthly Evidence Run.`,
      cite: [],
      ref: "“Checklist”; “Continue the book”",
    },
  ],
});
