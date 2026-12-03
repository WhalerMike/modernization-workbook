// Building Information Protection, Chapter 08 — Drift, Metrics and the Monthly Evidence Run: the narrated tour.
// Every fact comes from docs/project-plans/developer-workbooks/information-protection/08-drift-metrics-and-the-monthly-evidence-run.md;
// cite names are that chapter's footnotes. Layout and notes: ../_build/devwb.js.
// Build (Git Bash): source /c/tmp/deckenv.sh && DATECODE="…" node presentations/dw-ip-08-drift-metrics-evidence/build.js
require("../_build/devwb.js")({
  workbook: "ip", chapter: 8, dir: __dirname,
  base: "DW_IP_08_Drift_Metrics_Evidence",
  title: "Drift, Metrics and the Monthly Evidence Run",
  map: "Drift is a difference no one can explain · the signals and metrics · what they leave · drift, the run, the record · who · two labs · evidence · dangers",
  slides: [
    {
      say: `Welcome to Building Information Protection, a developer workbook in the Federal Modernization Workbook. This is Chapter 8: drift, metrics and the monthly evidence run. Drift is a difference no one can explain. The audit log says who changed it; the drift run says that nobody approved it. We'll start from the drift signals and metrics the program sets, read the code that compares two exports, the monthly run and the evidence chain, and walk two labs, including a month with six unexplained changes. The chapter has been reviewed and approved; the code is illustrative, tested against fixtures.`,
      detail: `The code behind the guide's G12 Operations and evidence: the Information Protection book's Chapter 12 drift signals, its metrics and its evidence catalog. You read how Invoke-IpDrift classifies and explains differences, how Invoke-IpMetrics reports only what it can compute, and how Invoke-IpEvidence chains the records. Lab 1 runs a month on the fixtures; Lab 2 runs one on a test tenant.`,
      cite: [],
      ref: "Opening; “In this chapter”",
    },
    {
      part: "Why", title: "Why drift needs a ticket to pass",
      body: [
        { lead: "Drift is a difference no one can explain. The audit log says who changed it; the drift run says that nobody approved it." },
        { cols: [[{ bullets: [
          "Say what changed in Purview this month",
          "Which changes were approved",
          "What the metrics are",
          "That the evidence hasn't been altered since it was recorded",
        ], label: "By the end of the chapter you can", color: "navy", pt: 14 }], [{ bullets: [
          "The developer who owns the monthly run",
          "The ISSO who files its evidence",
        ], label: "Who it's for", color: "teal", pt: 14 }]] },
      ],
      sources: "Sources: Chapter 08, opening, “Goal and audience.”",
      say: `Why does drift need a ticket to pass? Because a change in itself isn't the problem; a change nobody approved is. The audit log says who changed something. The drift run says that nobody approved it. By the end of this chapter you can say what changed in Purview this month, which changes were approved, what the metrics are, and that the evidence hasn't been altered since it was recorded. It's for the developer who owns the monthly run, and the security officer who files its evidence.`,
      detail: `Goal: by the end you can say what changed in Purview this month, which changes were approved, what the metrics are, and that the evidence hasn't been altered since it was recorded. Audience: the developer who owns the monthly run and the ISSO who files its evidence.`,
      cite: [],
      ref: "Opening; “Goal and audience”",
    },
    {
      part: "Why", title: "The six drift signals to watch first",
      body: [
        { lead: "Drift: any difference between today's export and the last approved one that no change ticket explains." },
        { cards: [
          { title: "Enforcement", text: "A policy back in a test mode, or disabled", color: "navy" },
          { title: "Rights", text: "A label's rights widened, or encryption off", color: "navy" },
          { title: "Published", text: "A label removed from a policy, or a scope narrowed", color: "teal" },
          { title: "Super user", text: "The super user feature on", color: "red" },
        ], pt: 12.5 },
        { callout: "audit off, and a Copilot policy changed. Each weakens protection quietly. Governance, Drift & Evidence, Chapter 06 owns the drift engine and its severity ladder.", label: "And: ", icon: "FaTriangleExclamation", color: "amber" },
      ],
      sources: "Sources: Information Protection, Chapter 12, Drift detection; Governance, Drift & Evidence, Chapter 06. Chapter 08, “What Chapter 12 gives you.”",
      say: `The Information Protection book defines drift as any difference between today's export and the last approved one that no change ticket explains. It names six signals to watch first, because each weakens protection quietly. A policy back in a test mode, or disabled. A label's rights widened, or its encryption turned off. A label removed from a policy, or a scope narrowed. The super user feature turned on. Audit turned off. And a Copilot policy changed. The Governance, Drift and Evidence book owns the drift engine itself, and its severity ladder.`,
      detail: `Drift is "any difference between today's export and the last approved one that no change ticket explains." Chapter 12 of Information Protection (Book 20) names six signals to watch first, because each weakens protection quietly: a policy back in a test mode or disabled; a label's rights widened or encryption off; a label removed from a policy or a scope narrowed; the super user feature on; audit off; a Copilot policy changed. Governance, Drift & Evidence (Book 13), Chapter 06 owns the drift engine and its severity ladder.`,
      cite: [],
      ref: "“Start with Book 20, Chapter 12” — “What Chapter 12 gives you”",
    },
    {
      part: "Why", title: "Twelve metrics, and “not measured”",
      body: [
        { lead: "Chapter 12 lists twelve metrics. A metric that depends on a feature the tenant isn't licensed for, or that its cloud doesn't have, is reported as “not measured”, never as zero." },
        { callout: "Search-UnifiedAuditLog -Operations Set-AdminAuditLogConfig finds a change to auditing itself: changes to auditing are audited.", label: "Learn: ", icon: "FaFileShield", color: "teal" },
        { callout: "the drift run is a backstop, not the first alarm: the audit log records Purview changes as they happen, and Security Operations & Telemetry is where a detection for a policy-mode change belongs.", label: "Illustrative code: ", icon: "FaTriangleExclamation", color: "red" },
      ],
      sources: "Sources: Learn, Turn auditing on or off (audit records when auditing status is changed). Chapter 08, “What Chapter 12 gives you,” “Verified facts,” the callout.",
      say: `The same chapter lists twelve metrics, and sets one rule: a metric that depends on a feature the tenant isn't licensed for, or that its cloud doesn't have, is reported as not measured, never as zero. Microsoft Learn adds one fact the code depends on: changes to auditing are themselves audited, so a search for the audit configuration operation finds them. And keep this in mind: the drift run is a backstop, not the first alarm. The audit log records Purview changes as they happen, and a detection for a policy-mode change belongs with the Security Operations and Telemetry book.`,
      detail: `Chapter 12 also lists twelve metrics, and says a metric that depends on a feature the tenant isn't licensed for, or that its cloud doesn't have, is reported as "not measured", never as zero. Verified fact: changes to auditing are audited: Search-UnifiedAuditLog -Operations Set-AdminAuditLogConfig (ip08-audit). Illustrative code: Lab 1 reads fictional fixtures. The drift run is a backstop, not the first alarm: the audit log records Purview changes as they happen, and Security Operations & Telemetry (Book 12) is where a detection for a policy-mode change belongs.`,
      cite: ["ip08-audit"],
      ref: "“What Chapter 12 gives you”; “Verified facts”; the “Illustrative code” callout",
    },
    {
      part: "What", title: "What Chapter 12 leaves to you",
      body: [
        { cards: [
          { title: "The comparison itself", text: "Item by item and property by property, for each file", color: "navy" },
          { title: "“Explained”", text: "templates/changes.csv names a ticket, the file, the item and the approval date; explained when a ticket for that file and item was approved between the two exports", color: "teal" },
          { title: "Which metrics configuration can give", text: "Most need alert dispositions, test records or content data, not configuration", color: "amber" },
        ], pt: 13 },
      ],
      sources: "Sources: Chapter 08, “What it leaves to you.”",
      say: `What does that leave to you? Three things. The comparison itself, item by item and property by property, for each exported file. What explained means. The kit's change list names a ticket, the file, the item and the approval date, and a difference is explained only when a ticket for that file and item was approved between the two exports. And which metrics the configuration can give at all. Most of the twelve need alert dispositions, test records or content data, not configuration.`,
      detail: `The comparison itself, item by item and property by property, for each file. "Explained": the change list (templates/changes.csv) names a ticket, the file, the item and the approval date; a difference is explained when a ticket for that file and item was approved between the two exports. Which metrics the configuration can give: most of Chapter 12's metrics need alert dispositions, test records or content data, not configuration.`,
      cite: [],
      ref: "“What it leaves to you”",
    },
    {
      part: "What", title: "The drift code: signals, severity, tickets",
      body: [
        { bullets: [
          "config/drift.json: per file, the properties compared and the signal each difference raises, with its severity from the ladder",
          "P1 halts and alerts; P2 goes to the platform owner within a business day",
          "A DLP policy leaving Enable raises enforcement off; super user Enabled, a super user added, or audit False raise P1",
          "A difference on a policy in copilotPolicies, or its rules, raises the Copilot signal",
        ], label: "config/drift.json", color: "navy", pt: 13 },
        { callout: "one DRIFT-nn row per difference: Pass with the ticket that explains it, Fail with the signal's action when none does. drift.csv keeps every difference with its old and new value.", label: "Invoke-IpDrift: ", icon: "FaRightLeft", color: "teal" },
      ],
      sources: "Sources: examples/information-protection (config/drift.json, Invoke-IpDrift). Chapter 08, “The code.”",
      say: `Here's the drift code. A configuration file lists, for each exported file, the properties compared, and the signal each difference raises, with its severity from the ladder. P 1 halts and alerts; P 2 goes to the platform owner within a business day. Two refinements: a D L P policy leaving enforcement raises enforcement off, and the super user feature turning on, a super user appearing, or audit turning off all raise P 1. A change to any policy the plan lists as a Copilot policy raises the Copilot signal. Then one drift row per difference: pass with the ticket that explains it, fail with the signal's action when none does.`,
      detail: `config/drift.json lists, per file, the properties compared and the signal each difference raises, with the severity from the Governance, Drift & Evidence ladder (P1 halts and alerts; P2 goes to the platform owner within a business day). Two refinements: a DLP policy leaving Enable raises enforcement off; the super user feature turning Enabled, a super user appearing, or audit turning False raise P1. A difference on a policy the plan lists in copilotPolicies, or on its rules, raises the Copilot signal. Invoke-IpDrift writes one DRIFT-nn row per difference: Pass with the ticket that explains it, Fail with the signal's action when none does. drift.csv keeps every difference with its old and new value.`,
      cite: [],
      ref: "“The code”",
    },
    {
      part: "What", title: "The monthly run and the metrics it computes",
      body: [
        { cols: [[{ bullets: [
          "Invoke-IpMonthlyRun.ps1: every check from Chapters 01 to 07, then drift, then Invoke-IpMetrics",
          "Plan conformance per check: passing rows of all passing and failing rows",
        ], label: "The run", color: "navy", pt: 13.5 }], [{ bullets: [
          "M8 synthetic events found in time",
          "M11 unexplained drift",
          "M12 expired exceptions",
          "M1 to M7, M9 and M10: “not computed by the kit”, each with where its data comes from",
        ], label: "The metrics", color: "teal", pt: 13.5 }]] },
      ],
      sources: "Sources: examples/information-protection (Invoke-IpMonthlyRun, Invoke-IpMetrics). Chapter 08, “The code.”",
      say: `The monthly run runs every check from Chapters 1 to 7, then drift, then the metrics. For each check, plan conformance is the passing rows out of all the passing and failing rows. Three of the twelve metrics come from the run: synthetic events found in time, unexplained drift, and expired exceptions. The other nine are reported as not computed by the kit, each with where its data comes from. That's the rule from the program: never a zero for something nothing measured.`,
      detail: `Invoke-IpMonthlyRun.ps1 runs every check from Chapters 01 to 07, drift, then Invoke-IpMetrics: plan conformance per check (passing rows of all passing and failing rows); M8, synthetic events found in time; M11, unexplained drift; M12, expired exceptions; M1 to M7, M9 and M10 as "not computed by the kit", each with where its data comes from.`,
      cite: [],
      ref: "“The code”",
    },
    {
      part: "What", title: "The evidence record and the chain",
      body: [
        { bullets: [
          "The step's controls and KSIs, from config/requirements.json (the guide's pairs)",
          "The run's own check result",
          "Every file's SHA-256, and the hash of the record before it",
        ], label: "With -EvidencePath, Write-IpEvidence records each run folder", color: "navy", pt: 14 },
        { callout: "-Check verifies the folder and the chain; -Check -Stage test also asks whether every step the test stage needs has a record whose run passed.", label: "Invoke-IpEvidence.ps1: ", icon: "FaFingerprint", color: "amber" },
      ],
      sources: "Sources: examples/information-protection (Write-IpEvidence, Invoke-IpEvidence; tests/Evidence.Tests.ps1). Chapter 08, “The code.”",
      say: `With an evidence path, each run folder is recorded. The record holds the step's controls and indicators, taken from the kit's requirements file, which carries the guide's pairs. It holds the run's own check result. And it holds every file's hash, and the hash of the record before it, so the records form a chain. The evidence check verifies the folder and the chain. Add the test stage, and it also asks whether every step the test stage needs has a record whose run passed. The evidence tests and the chapter's tagged tests cover it.`,
      detail: `With -EvidencePath, each run folder is recorded by Write-IpEvidence: a record with the step's controls and KSIs (config/requirements.json, the guide's pairs), the run's own check result, every file's SHA-256 and the hash of the record before it. Invoke-IpEvidence.ps1 -Check verifies the folder and the chain; -Stage test also asks whether every step the test stage needs has a record whose run passed. Tests: tests/Evidence.Tests.ps1 and tag ch08 in tests/Kit.Tests.ps1.`,
      cite: [],
      ref: "“The code”",
    },
    {
      part: "Who", title: "Who runs the month, who answers the drift",
      body: [
        { cards: [
          { title: "Developer", text: "Owns the monthly run, the drift configuration and the metrics", color: "navy" },
          { title: "Platform owner", text: "Gets P2 drift within a business day; keeps the change list with every Purview change", color: "teal" },
          { title: "ISSO", text: "Files the evidence; checks the folder before it goes to the assessor", color: "amber" },
          { title: "Authorizing official", text: "Gets a drift that weakens CUI protection, as a possible significant change", color: "red" },
        ], pt: 12.5 },
      ],
      sources: "Sources: Chapter 08, “Goal and audience,” “The code,” “Dangers,” “Checklist.”",
      say: `Who's involved? The developer owns the monthly run. The platform owner gets P 2 drift within a business day, and keeps the change list up to date with every Purview change, by file and item. The security officer files the evidence, and checks the folder before it goes to the assessor. And a drift that weakens C U I protection isn't routine: it goes to the authorizing official as a possible significant change.`,
      detail: `Audience: the developer who owns the monthly run and the ISSO who files its evidence. P2 goes to the platform owner within a business day; P1 halts and alerts. Checklist: the change list kept with every Purview change, by file and item; every unexplained drift explained or reversed within one business day; the evidence folder checked before it goes to the assessor. Dangers: a drift that weakens CUI protection goes to the authorizing official as a possible significant change (Information Protection, Chapter 12).`,
      cite: [],
      ref: "“Goal and audience”; “The code”; “Dangers”; “Checklist”",
    },
    {
      part: "How", title: "Lab 1: compare October with November",
      body: [
        { terminal: "08-4", pt: 11 },
        { terminal: "08-3", lines: "10", pt: 11 },
        { lead: "Two pass with a ticket: CHG-1042 widened CUI Basic's rights to tenant users; CHG-1050 set the audit retention to a year." },
      ],
      sources: "Sources: examples/information-protection (fictional fixtures). Chapter 08, “Lab 1: fixtures, no tenant,” steps 1–2.",
      say: `Lab 1 needs PowerShell 7 point 1 or later with Pester 5, and a run folder, as in the earlier chapters. Step 1 compares October's approved export with November's. Step 2 reads the differences. Eight of them. Two pass, because a ticket explains them: one widened the C U I Basic label's rights to tenant users, and one set the information protection audit retention to a year. Six fail with no ticket. And two of those are P 1: the super user feature turned on, with a standing super user added.`,
      detail: `Step 1: ./Invoke-IpDrift.ps1 -SettingsPath tests/fixtures/settings.lab.json -BaselinePath tests/fixtures/snapshots/2026-10-24 -SnapshotPath tests/fixtures/snapshots/2026-11-24 -OutputPath "$Run/drift" -AsOf 2026-11-24T12:00:00Z. drift: Fail (2 pass, 6 fail, 0 other). Step 2: Import-Csv "$Run/drift/drift.csv" | Format-Table Item, Property, Signal, Severity, Ticket -AutoSize. Eight differences. Two pass: CHG-1042 widened CUI Basic's rights to tenant users, and CHG-1050 set the information protection audit retention to a year. The slide shows step 2's table and step 1's summary line; step 1's DRIFT rows are long, and the next slide reads them.`,
      cite: [],
      ref: "“Lab 1: fixtures, no tenant,” steps 1–2",
    },
    {
      part: "How", title: "Lab 1: the six differences no ticket explains",
      body: [
        { table: { head: ["Difference", "Signal", "Severity"], w: [7.4, 2.6, 2.15], rows: [
          ["The retired DLP policy back in simulation", "enforcement", "P2"],
          ["Auto-labeling batch 2 turned on", "enforcement", "P2"],
          ["A person added to the CUI Specified label's rights", "rights", "P2"],
          ["A label dropped from the production policy", "published", "P2"],
          ["The super user feature turned on", "superuser", "P1"],
          ["A standing super user added", "superuser", "P1"],
        ] }, pt: 13 },
        { lead: "Each Fail carries the signal's action: for the super user, “disable it unless a recovery ticket is open.”" },
      ],
      sources: "Sources: examples/information-protection (fictional fixtures). Chapter 08, “Lab 1: fixtures, no tenant,” step 1.",
      say: `Here are the six that fail. The retired D L P policy is back in simulation. Auto-labeling batch 2 was turned on. A person was added to the rights of the C U I Specified label. A label was dropped from the production label policy. And, at P 1, the super user feature was turned on, with a standing super user. Each failing row carries the signal's action. For the super user, it's a standing ability to decrypt everything, so disable it unless a recovery ticket is open.`,
      detail: `Six fail with no ticket: DRIFT-01 the retired DLP policy back in simulation (FMP-DLP-CUI-ExternalEmail-v1, Disable to TestWithNotifications); DRIFT-02 auto-labeling batch 2 turned on (FMP-Auto-CUIBasic-Batch2-v1, TestWithoutNotifications to Enable); DRIFT-04 a person added to the CUI Specified label's rights (CUI-SP-TAX: content is re-protected as users next open it: restore or approve); DRIFT-05 a label dropped from the production policy (B20-Labels-All: users may no longer apply the label, or defaults stop applying); DRIFT-06 and DRIFT-07, at P1, the super user feature turned on with a standing super user (a standing ability to decrypt everything: disable it unless a recovery ticket is open).`,
      cite: [],
      ref: "“Lab 1: fixtures, no tenant,” step 1",
    },
    {
      part: "How", title: "Lab 1: run the month, with evidence",
      body: [
        { cols: [[{ terminal: "08-5", lines: "2-10", pt: 11.5 }], [{ bullets: [
          "Nine runs, nine records",
          "Every check reports failures: the fixtures carry the faults Chapters 01 to 07 found",
          "The metrics run passes its own check",
        ], label: "Read it", color: "navy", pt: 13.5 }]], split: 0.55 },
      ],
      sources: "Sources: examples/information-protection (fictional fixtures). Chapter 08, “Lab 1: fixtures, no tenant,” step 3.",
      say: `Step 3 runs the month, with evidence: every check, drift and the metrics, each recorded. Nine runs, nine records. Every check reports failures, because the fixtures carry the faults the earlier chapters found: one in access, four in labels, four in protection, six in drift, and so on. Only the metrics run passes its own check.`,
      detail: `Step 3: ./Invoke-IpMonthlyRun.ps1 -SettingsPath tests/fixtures/settings.lab.json -SnapshotPath tests/fixtures/snapshots/2026-11-24 -BaselinePath tests/fixtures/snapshots/2026-10-24 -SyntheticPath tests/fixtures/synthetic/2026-11-24.json -RunRoot "$Run/month" -EvidencePath "$Run/evidence" -AsOf 2026-11-24T15:00:00Z. access 1, inventory 2, labels 4, protection 4, dlp 3, autolabel 1, audit 1, drift 6 fail(s); metrics Pass; records 0001 to 0009. Nine runs, nine records. Every check reports failures, because the fixtures carry the faults Chapters 01 to 07 found. The slide leaves out the command line.`,
      cite: [],
      ref: "“Lab 1: fixtures, no tenant,” step 3",
    },
    {
      part: "How", title: "Lab 1: read the metrics",
      body: [
        { terminal: "08-6", lines: "2,4-17,21,26", pt: 9.5 },
      ],
      sources: "Sources: examples/information-protection (fictional fixtures). Chapter 08, “Lab 1: fixtures, no tenant,” step 4.",
      say: `Step 4 reads the metrics. Plan conformance per check: two of three for access, nine of thirteen for labels, four of five for audit. Then the three the kit computes. Two synthetic events of three found in time; that's the late event from Chapter 7. Six unexplained drifts. One expired exception of three. And then the nine metrics the kit says plainly it doesn't compute, each with where its number lives: the site list, content explorer, alert dispositions, the alert queue's timestamps, the quarterly test records. Never as zero.`,
      detail: `Step 4: Get-Content "$Run/month/metrics/metrics.md". Plan conformance: access 2 of 3; inventory 1 of 3; labels 9 of 13; protection 4 of 8; dlp 6 of 9; autolabel 3 of 4; audit 4 of 5. M8 Audit-search success for synthetic events 2 of 3; M11 Unexplained drift 6; M12 Expired exceptions 1 of 3 (the exception register). M1 to M7, M9, M10 not computed by the kit, each with its source: the SharePoint site list with labels (guide G4); content explorer by label and type; content explorer with the label definitions; DLP alert dispositions; activity explorer DLP events; the alert queue's timestamps; the quarterly test records (G5, G6); DSPM data risk assessment exports. The slide leaves out some of the not-computed rows.`,
      cite: [],
      ref: "“Lab 1: fixtures, no tenant,” step 4",
    },
    {
      part: "How", title: "Lab 1: the chain, the go/no-go, the tests",
      body: [
        { cols: [[{ terminal: "08-7", lines: "1-3,7-15", pt: 9.5 }], [{ terminal: "08-8", pt: 10.5 }, { callout: "a run that found problems is evidence, but it isn't a go.", label: "Read it: ", icon: "FaListCheck", color: "teal" }]], split: 0.66 },
      ],
      sources: "Sources: examples/information-protection (fictional fixtures; tests). Chapter 08, “Lab 1: fixtures, no tenant,” steps 5–6.",
      say: `Step 5 checks the evidence. Thirty-eight files match their hashes, and the nine records form an unbroken chain. Then it asks for the test stage's go or no-go, and that fails. The pre-flight and export steps have no record in this folder, and every check that ran found something. The command exits with an error. A run that found problems is evidence, but it isn't a go. Step 6 runs the evidence tests: fifteen pass, none fail. Nothing to clean up; the run's results stay in its own folder.`,
      detail: `Step 5: ./Invoke-IpEvidence.ps1 -EvidencePath "$Run/evidence" -Check: SUMS Pass, 38 files match SHA256SUMS; CHAIN Pass, 9 records, chain unbroken. ./Invoke-IpEvidence.ps1 -EvidencePath "$Run/evidence" -Check -Stage test: the same two lines, then STEP-PREFLIGHT and STEP-EXPORT Fail, no record; STEP-ACCESS, STEP-LABELS, STEP-PROTECTION, STEP-DLP, STEP-AUTOLABEL, STEP-AUDIT Fail, recorded, but the run's own check failed; exit code 1. The slide leaves out the repeated SUMS and CHAIN lines. Step 6: Invoke-Pester -Path tests/Evidence.Tests.ps1 -Output None -PassThru | Select-Object PassedCount, FailedCount: 15 passed, 0 failed.`,
      cite: [],
      ref: "“Lab 1: fixtures, no tenant,” steps 5–6",
    },
    {
      part: "How", title: "Lab 2: a month in a test tenant",
      body: [
        { steps: [
          { title: "Compare the two exports", text: "./Invoke-IpDrift.ps1 -SettingsPath <settings-file> -BaselinePath <first-export> -SnapshotPath <second-export> -OutputPath <output-folder>/drift" },
          { title: "Remove the ticket and run it again", text: "The policy change passed with your ticket; without it, it fails" },
          { title: "Run the month with evidence, and check it", text: "./Invoke-IpMonthlyRun.ps1 ... -EvidencePath <output-folder>/evidence; ./Invoke-IpEvidence.ps1 ... -Check" },
          { title: "Back it out", text: "Return the policy to its earlier mode under the same test change record; keep or delete the evidence" },
        ], pt: 12.5 },
        { callout: "a test tenant, never production; two exports at least a day apart (Chapter 02), with one policy's mode changed between them under a test change record.", label: "Where: ", icon: "FaTriangleExclamation", color: "red" },
      ],
      sources: "Sources: Chapter 08, “Lab 2: a test tenant.”",
      say: `Lab 2 uses a test tenant, never production, and two exports at least a day apart. Between them, change one policy's mode under a test change record, and add that record to your change list. Compare the two exports: the policy change passes, with your ticket. Now remove the ticket from the change list and run it again: it fails. Then run the month with evidence, and check it. To back it out, return the policy to its earlier mode under the same test change record. The run itself changed nothing.`,
      detail: `Use a test tenant, never production, and two exports at least a day apart (Chapter 02). Between them, change one policy's mode under a test change record and add that record to your change list. Placeholders: <settings-file>, <output-folder>, <first-export>, <second-export>. 1 ./Invoke-IpDrift.ps1 -SettingsPath <settings-file> -BaselinePath <first-export> -SnapshotPath <second-export> -OutputPath <output-folder>/drift: the policy change passes with your ticket; remove the ticket and run again: it fails. 2 ./Invoke-IpMonthlyRun.ps1 -SettingsPath <settings-file> -SnapshotPath <second-export> -BaselinePath <first-export> -RunRoot <output-folder>/month -EvidencePath <output-folder>/evidence; ./Invoke-IpEvidence.ps1 -EvidencePath <output-folder>/evidence -Check. 3 Return the policy to its earlier mode under the same test change record; Remove-Item -Recurse -Force <output-folder>, or keep the evidence folder.`,
      cite: [],
      ref: "“Lab 2: a test tenant”",
    },
    {
      part: "How", title: "Federal requirements and the evidence",
      body: [
        { table: { head: ["Requirement it supports", "KSI", "What the ISSO keeps"], w: [4.6, 2.4, 5.15], rows: [
          ["CM-3 Configuration Change Control; CA-7 Continuous Monitoring", "KSI-CMT-LMC", "drift.csv, metrics.md, records/, records.csv, SHA256SUMS"],
        ] }, pt: 13.5 },
        { lead: "The run supports these controls; the agency's assessor decides whether a control is satisfied. KSIs are FedRAMP's indicators for cloud service providers; the agency uses them as a vocabulary for its own evidence." },
      ],
      sources: "Sources: Chapter 08, “Federal requirements and evidence.”",
      say: `Here's what the run supports, from NIST's catalog: configuration change control, and continuous monitoring, with the one FedRAMP indicator the chapter pairs with them. The security officer keeps the drift file, the metrics, the records, the records index and the hash file. The chapter is careful here: it leaves out a second indicator, S V C A C M, because its related controls are C M 2 and its enhancements, not these two. The run supports these controls; the agency's assessor decides whether each is satisfied. The indicators are FedRAMP's, for cloud service providers; the agency uses them as a vocabulary for its own evidence.`,
      detail: `Requirement it supports: CM-3 Configuration Change Control; CA-7 Continuous Monitoring. KSI: KSI-CMT-LMC. What the ISSO keeps: drift.csv, metrics.md, records/, records.csv, SHA256SUMS. KSI-SVC-ACM appears only beside a control it cites: Governance, Drift & Evidence, Appendix A lists CM-2, CM-2(2) and CM-2(3) among that indicator's related controls, not CA-7 or CM-3, so a row whose evidence supports those controls doesn't name it. The run supports these controls; the agency's assessor decides whether a control is satisfied. KSIs are FedRAMP's indicators for cloud service providers; the agency uses them as a vocabulary for its own evidence.`,
      cite: [],
      ref: "“Federal requirements and evidence”",
    },
    {
      part: "How", title: "Dangers, and the checklist",
      body: [
        { table: { head: ["Danger", "Mitigation"], w: [5.6, 6.55], rows: [
          ["A ticket written after the fact to clear drift", "The ticket must be approved between the two exports"],
          ["A metric shown as zero when nothing measured it", "“not computed by the kit”, with the source named"],
          ["Evidence edited after it was recorded", "SHA256SUMS and the record chain; -Check fails on any change"],
          ["A drift that weakens CUI protection handled as routine", "To the authorizing official as a possible significant change"],
        ] }, pt: 12 },
        { callout: "the change list kept with every Purview change; the monthly run scheduled (Chapter 09) against the last approved export; unexplained drift explained or reversed within one business day; the evidence checked before the assessor.", label: "Checklist: ", icon: "FaListCheck", color: "teal" },
      ],
      sources: "Sources: Chapter 08, “Dangers,” “Checklist”; “Continue the book.”",
      say: `Last, the dangers. A ticket written after the fact to clear drift: the ticket must be approved between the two exports. A metric shown as zero when nothing measured it: the kit says not computed, and names the source. Evidence edited after it was recorded: the hash file and the record chain, so the check fails on any change. And a drift that weakens C U I protection handled as routine: it goes to the authorizing official. The checklist: keep the change list, schedule the monthly run, explain or reverse unexplained drift within a business day, and check the evidence before the assessor sees it. Next, Chapter 9: deploying to test and production. Thanks for watching.`,
      detail: `Dangers: a ticket written after the fact to clear drift (the ticket must be approved between the two exports); a metric shown as zero when nothing measured it ("not computed by the kit", with the source named); evidence edited after it was recorded (SHA256SUMS and the record chain; -Check fails on any change); a drift that weakens CUI protection handled as routine (it goes to the authorizing official as a possible significant change, Information Protection, Chapter 12). Checklist: the change list kept with every Purview change, by file and item; the monthly run scheduled (Chapter 09) against the last approved export; every unexplained drift explained or reversed within one business day; the evidence folder checked before it goes to the assessor. Next: Chapter 09 — Deploying to Test and Production.`,
      cite: [],
      ref: "“Dangers”; “Checklist”; “Continue the book”",
    },
  ],
});
