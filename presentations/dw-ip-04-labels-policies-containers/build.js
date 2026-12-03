// Building Information Protection, Chapter 04 — Labels, Policies and Containers: the narrated tour.
// Every fact comes from docs/project-plans/developer-workbooks/information-protection/04-labels-policies-and-containers.md;
// cite names are that chapter's footnotes. Layout and notes: ../_build/devwb.js.
// Build (Git Bash): source /c/tmp/deckenv.sh && DATECODE="…" node presentations/dw-ip-04-labels-policies-containers/build.js
require("../_build/devwb.js")({
  workbook: "ip", chapter: 4, dir: __dirname,
  base: "DW_IP_04_Labels_Policies_Containers",
  title: "Labels, Policies and Containers",
  map: "Why a label check · what the guide and Learn give · what they leave · the check's rows · who · two labs · evidence · dangers",
  slides: [
    {
      say: `Welcome to Building Information Protection, a developer workbook in the Federal Modernization Workbook. This is Chapter 4: labels, policies and containers. A label is a promise about who can open the content. When the rights quietly grow by one person, the label still says the same thing on the screen. The guide's pass is that the export matches the design table, and this chapter's code makes that comparison line by line. We'll start from the guide's validate step, read what the label check writes, and walk two labs: one on fixtures that finds four faults, and one against a test tenant. The chapter has been reviewed and approved; the code is illustrative, tested against fixtures.`,
      detail: `The code behind the guide's G2 The label taxonomy, G3 Publication and defaults and G4 Container labels. The guide's pass is "the export matches the design table"; the chapter shows how Invoke-IpLabels makes that comparison line by line from labels.json and label-policies.json. Lab 1 finds four faults in the fixtures; Lab 2 compares a test tenant with its plan. Chapter review status: approved (last reviewed December 2, 2026).`,
      cite: [],
      ref: "Opening; “In this chapter”",
    },
    {
      part: "Why", title: "Why the labels need a line-by-line check",
      body: [
        { lead: "A label is a promise about who can open the content. When the rights grow by one person, the label still looks the same." },
        { cols: [[{ bullets: [
          "Say, label by label, where the tenant differs from the taxonomy",
          "Say, policy by policy, where it differs from the publishing table",
          "Point at the exact setting that moved",
        ], label: "By the end of the chapter you can", color: "navy", pt: 14 }], [{ bullets: [
          "The developer who owns the label checks",
          "The platform owner who keeps the plan",
        ], label: "Who it's for", color: "teal", pt: 14 }]] },
        { callout: "the taxonomy and the publishing table are Information Protection, Chapter 02's design.", label: "Program: ", icon: "FaBook", color: "amber" },
      ],
      sources: "Sources: Chapter 04, opening, “Goal and audience.” Information Protection, Chapter 02, the taxonomy and publishing policies.",
      say: `Why does a label need code behind it? Because a label is a promise about who can open the content, and nothing on the screen changes when that promise quietly widens. By the end of this chapter you can say, label by label and policy by policy, where the tenant differs from the design: the taxonomy and the publishing table in the book Information Protection. It's written for the developer who owns the label checks, and for the platform owner who keeps the plan the export is checked against.`,
      detail: `Goal and audience: for the developer who owns the label checks, and the platform owner who keeps the plan. By the end you can say, label by label and policy by policy, where the tenant differs from Book 20 (Information Protection), Chapter 02's taxonomy and publishing table.`,
      cite: [],
      ref: "Opening epigraph; “Goal and audience”",
    },
    {
      part: "Why", title: "What the guide and Microsoft Learn give you",
      body: [
        { table: { head: ["Source", "What it gives"], w: [3.4, 8.75], rows: [
          ["Guide, G2", "Get-Label by priority, saved; the pass: one row per designed label, in order, no extra label"],
          ["Guide, G3", "Get-LabelPolicy with its labels, scope, exclusions and Settings; the pass: each policy as designed"],
          ["Learn, New-Label", "EncryptionRightsDefinitions grants rights to users, mail-enabled groups or domains as identity:rights"],
          ["Learn, Set-LabelPolicy", "Default and mandatory settings per policy with -AdvancedSettings; the default label by GUID"],
          ["Learn, GCC planning page", "Manual and mandatory labels, and labels for groups and sites: Available"],
        ] }, pt: 12.5 },
      ],
      sources: "Sources: Learn, New-Label; Set-LabelPolicy; Plan for Microsoft Purview, GCC deployments. Chapter 04, “What the guide gives you,” “Verified facts.”",
      say: `Here's the starting point. The guide's gate 2 lists the labels by priority and saves them; gate 3 lists each label policy with its labels, scope, exclusions and settings. Both passes are a comparison with the design: one row per designed label, in order, with no extra label, and each policy as designed. Microsoft Learn adds the details the code depends on. A label's rights are written as identity, colon, rights, for users, mail-enabled groups or domains. Default and mandatory settings are set per policy, and the default label is named by its GUID. And Learn's G C C planning page lists manual and mandatory labels, and labels for groups and sites, as available.`,
      detail: `G2 lists Get-Label by priority and saves it; G3 lists Get-LabelPolicy with its labels, scope, exclusions and Settings. Both passes are a comparison with the design: one row per designed label, in order, no extra label; each policy's labels, scope, exclusion group and default settings as designed. Verified facts: EncryptionRightsDefinitions grants rights to users, mail-enabled groups or domains as identity:rights (New-Label). Default and mandatory settings are set per policy with Set-LabelPolicy -AdvancedSettings; the default label by GUID. In GCC, manual and mandatory labels, and labels for groups and sites, are Available.`,
      cite: ["ip04-newlabel", "ip04-policy", "ip04-gcc"],
      ref: "“What the guide gives you”; “Verified facts”",
    },
    {
      part: "What", title: "What the guide leaves to you",
      body: [
        { table: { head: ["Left to you", "Why it matters", "What the kit does"], w: [2.8, 4.6, 4.75], rows: [
          ["The design as data", "A comparison needs something to compare with", "The plan's labels and labelPolicies hold the design table"],
          ["Rights holders", "Rights are identity:RIGHTS;identity:RIGHTS; a person can be added beside the group", "Compares the identities; rights go to groups or the domain, never individuals"],
          ["GUIDs in settings", "defaultlabelid, outlookdefaultlabel and teamworkdefaultlabelid carry a GUID, not a name", "Resolves names to GUIDs from the same export"],
        ] }, pt: 12.5 },
      ],
      sources: "Sources: Learn, New-Label (EncryptionRightsDefinitions); Learn, Learn about sensitivity labels. Chapter 04, “What it leaves to you.”",
      say: `What does that leave to you? First, the design as data: the plan holds the design table, its labels and its label policies. Second, rights holders. A label's rights are a list of identity and rights pairs, so the check compares the identities, and a person added beside the holders group fails. The book Information Protection says rights go to groups or the domain, never to individuals, and Microsoft Learn notes that Rights Management doesn't support security groups that aren't email-enabled. Third, the default label settings in a policy carry a label's GUID, not its name, so the check resolves names to GUIDs from the same export.`,
      detail: `The design as data: the plan's labels and labelPolicies hold the design table. Rights holders: a label's EncryptionRightsDefinitions is identity:RIGHTS;identity:RIGHTS. The check compares the identities, so a person added beside the holders group fails, as Book 20 says rights go to groups or the domain, never individuals (citing Learn: Rights Management doesn't support non-email-enabled security groups). GUIDs in settings: a policy's default label settings (defaultlabelid, outlookdefaultlabel, teamworkdefaultlabelid) carry a label GUID, not its name, as Book 20, Chapter 03 sets them. The check resolves names to GUIDs from the same export.`,
      cite: ["ip04-newlabel", "ip04-b20"],
      ref: "“What it leaves to you”",
    },
    {
      part: "What", title: "What the label check writes",
      body: [
        { table: { head: ["Row", "What it checks"], w: [2.4, 9.75], rows: [
          ["LBL-nn", "Per planned label: exists (by name, display name or GUID); encryption on or off; header text; rightsTo identities; any properties the plan names"],
          ["LBL-EXTRA", "A label in the tenant the plan doesn't have: unpublish it or add it to the plan with a decision record, never delete it"],
          ["LBL-ORDER", "The planned priorities are in the same order in the tenant"],
          ["POL-nn", "Per planned policy: its labels (missing and extra), its scope (ExchangeLocation), its exclusion group, each planned setting"],
          ["POL-ORDER", "The policies' priorities are in the planned order"],
        ] }, pt: 12 },
        { callout: "labels.csv keeps the label table with each label's findings.", label: "Also: ", icon: "FaTableList", color: "teal" },
      ],
      sources: "Sources: examples/information-protection (Invoke-IpLabels.ps1). Chapter 04, “The code.”",
      say: `The label check reads the plan and the snapshot and writes one row per check. One row per planned label: does it exist, by name, display name or GUID; is encryption on or off; what's the header text; who holds the rights; and any other property the plan names. A label the plan doesn't have fails, and the message carries the book's rule: unpublish it, or add it to the plan with a decision record, but never delete it. Another row checks the priority order. Then one row per planned policy: its labels, missing and extra, its scope, its exclusion group and each planned setting, and a last row for the policies' order. The label table is written alongside.`,
      detail: `Invoke-IpLabels reads the plan and the snapshot and writes one row per check. LBL-nn per planned label: exists (by name, display name or GUID); encryption on or off; header text; rightsTo identities; and any properties the plan names (for a container label, for example SiteAndGroupProtectionAllowAccessToGuestUsers), compared as written. LBL-EXTRA: a label in the tenant the plan doesn't have fails, with Book 20's rule in the message: unpublish it or add it to the plan with a decision record, never delete it. LBL-ORDER: the planned priorities are in the same order in the tenant. POL-nn per planned policy: its labels (missing and extra), its scope (ExchangeLocation), its exclusion group, and each planned setting. POL-ORDER: the policies' priorities are in the planned order. labels.csv keeps the label table with each label's findings. Tag ch04 covers the four faults and the GUID resolution.`,
      cite: [],
      ref: "“The code”",
    },
    {
      part: "What", title: "Container labels and the settings a policy holds",
      body: [
        { cards: [
          { title: "Container labels", text: "A label for sites and groups is checked on the properties the plan names, such as SiteAndGroupProtectionAllowAccessToGuestUsers, compared as written", color: "navy" },
          { title: "Default labels by GUID", text: "defaultlabelid, outlookdefaultlabel, teamworkdefaultlabelid: the plan names the label; the export holds its GUID", color: "teal" },
          { title: "Mandatory labeling", text: "mandatory and teamworkmandatory are settings like the others, compared with the plan", color: "amber" },
        ], pt: 13 },
        { lead: "Learn: defaults and mandatory labeling are set per policy with Set-LabelPolicy -AdvancedSettings." },
      ],
      sources: "Sources: Learn, Set-LabelPolicy (-AdvancedSettings). Chapter 04, “What it leaves to you,” “The code,” Lab 1 step 3.",
      say: `Two parts of the check deserve a closer look. Container labels, the labels for sites and groups, carry properties the plan names, such as whether guests are allowed in, and the check compares each one exactly as written. And a policy's settings. Microsoft Learn sets the default label and mandatory labeling per policy, through its advanced settings, and names the default label by its GUID. So the plan names the label for documents, for Outlook and for Teams, and the check turns each name into the GUID the export holds before comparing. Mandatory labeling, for documents and for Teams, is compared like any other setting.`,
      detail: `LBL-nn compares any properties the plan names; for a container label, for example SiteAndGroupProtectionAllowAccessToGuestUsers, compared as written. A policy's default label settings (defaultlabelid, outlookdefaultlabel, teamworkdefaultlabelid) carry a label GUID, not its name; the check resolves names to GUIDs from the same export. Lab 1 step 3 shows the fixture policy's Settings as five [key, value] strings: mandatory, defaultlabelid, outlookdefaultlabel, teamworkdefaultlabelid and teamworkmandatory; the plan names three of them by label name. Verified fact: default and mandatory settings are set per policy with Set-LabelPolicy -AdvancedSettings; the default label by GUID.`,
      cite: ["ip04-policy"],
      ref: "“What it leaves to you”; “The code”; Lab 1, step 3",
    },
    {
      part: "Who", title: "Who keeps the plan, and what the code doesn't do",
      body: [
        { cards: [
          { title: "Developer", text: "Owns the label checks and the kit", color: "navy" },
          { title: "Platform owner", text: "Keeps the plan, filled from the design table and the decision records", color: "teal" },
          { title: "Change record", text: "Every failing row is a plan to correct or a label to change under one", color: "amber" },
        ], pt: 13.5 },
        { callout: "Learn's Get-Label and Get-LabelPolicy pages don't list output properties; the fixtures use the parameter names. The check reads the design; it doesn't test that a label behaves.", label: "Illustrative code: ", icon: "FaFileShield", color: "red" },
      ],
      sources: "Sources: Chapter 04, “Goal and audience,” the “Illustrative code” callout, Lab 2 step 2, “Dangers.”",
      say: `Who's involved? The developer owns the label checks. The platform owner keeps the plan, and fills it from the design table and the decision records, never by copying the tenant. Every failing row is either a plan to correct, or a label to change through the book's procedure, under a change record. Two cautions from the chapter. Microsoft Learn's pages for the two listing cmdlets don't list their output properties, so the fixtures use the parameter names, and Chapter 2's second lab is where you confirm them. And the check reads the design. It doesn't test that a label behaves, that a holder can open it and a non-holder is refused. Those are the book's manual tests.`,
      detail: `Audience: the developer who owns the label checks, and the platform owner who keeps the plan. Lab 2: every failing row is either a plan to correct or a label to change through Book 20's procedure, under a change record. Danger: the plan copied from the tenant passes by definition; fill it from the design table and the decision records. Illustrative code: Lab 1 reads fictional fixtures. Learn's Get-Label and Get-LabelPolicy pages don't list output properties; the fixtures use the parameter names, and Chapter 02's Lab 2 is where you confirm them. The check reads the design; it doesn't test that a label behaves (open as a holder, be refused as a non-holder). Those are Book 20's manual tests.`,
      cite: [],
      ref: "“Goal and audience”; the “Illustrative code” callout; Lab 2",
    },
    {
      part: "How", title: "Lab 1: run the label check",
      body: [
        { terminal: "04-3", pt: 10 },
      ],
      sources: "Sources: examples/information-protection (fictional fixtures). Chapter 04, “Lab 1: fixtures, no tenant,” step 1.",
      say: `Lab 1 runs on the kit's fictional fixtures, with no tenant. In PowerShell 7, in the kit's folder, make the run's results folder, then run the label check. Thirteen rows, and four fail. The C U I specified tax label's rights go to the holders group and to one person, j dot doe, whom the plan doesn't have. The C U I Specified site label lets guests in, where the plan says it shouldn't. A legacy label, Confidential, is in the tenant but not in the plan, and the message says unpublish it or add it with a decision record, never delete it. And the production policy no longer publishes the C U I Specified site label. The priority order passes, and so do the defaults.`,
      detail: `Work in the kit's folder, in PowerShell 7.1 or later with Pester 5. Set-Location C:\\FMWLabs\\information-protection-code\\information-protection; make the run's results folder ($Run). Step 1: ./Invoke-IpLabels.ps1 -SettingsPath tests/fixtures/settings.lab.json -SnapshotPath tests/fixtures/snapshots/2026-11-24 -OutputPath "$Run/labels" -AsOf 2026-11-24T12:00:00Z. Four rows fail. LBL-05: someone added j.doe@contoso.example to the CUI Specified label's rights (CUI//SP-TAX). LBL-08: the CUI Specified site label lets guests in. LBL-EXTRA: a legacy label the plan doesn't have, Confidential (legacy). POL-01: the production policy, B20-Labels-All, no longer publishes the CUI Specified site label. The defaults pass: the policy's GUIDs resolve to Internal and Internal site. Summary: labels: Fail (9 pass, 4 fail, 0 other).`,
      cite: [],
      ref: "“Lab 1: fixtures, no tenant,” setup and step 1",
    },
    {
      part: "How", title: "Lab 1: the label table",
      body: [
        { terminal: "04-4", pt: 11 },
        { bullets: [
          "Two labels encrypt: CUI Basic, with rights to the domain, and CUI//SP-TAX",
          "CUI//SP-TAX's rights show the holders group and one person: the LBL-05 fault",
          "Eight labels in priority order 0 to 7; LBL-ORDER passes",
        ], label: "Read it", color: "navy", pt: 13 },
      ],
      sources: "Sources: examples/information-protection (fictional fixtures). Chapter 04, “Lab 1: fixtures, no tenant,” step 2.",
      say: `Step 2 reads the label table the check wrote. Eight labels, in priority order from zero to seven: three for content without encryption, two that encrypt, and three site labels. C U I Basic encrypts, with the header C U I and rights to the whole domain. The C U I specified tax label encrypts too, and its rights column is where the fault shows: the holders group, and beside it, one person. That's exactly the kind of change that leaves the label looking the same on the screen. This table, with each label's findings, is what the evidence keeps.`,
      detail: `Step 2: Import-Csv "$Run/labels/labels.csv" | Format-Table Label, Priority, Encryption, Header, RightsTo -AutoSize. Eight labels, priorities 0 to 7: Public, Internal, CUI, CUI Basic (encrypts; header CUI; rights to contoso.example), CUI//SP-TAX (encrypts; header CUI//SP-TAX; rights to fti-holders@contoso.example and j.doe@contoso.example), Internal site, CUI site, CUI Specified site. labels.csv keeps the label table with each label's findings; the checklist files it as the Configured evidence for AC-16 and MP-3.`,
      cite: [],
      ref: "“Lab 1: fixtures, no tenant,” step 2",
    },
    {
      part: "How", title: "Lab 1: a policy's settings, and the tests",
      body: [
        { cols: [[{ terminal: "04-5", pt: 10.5 }], [{ terminal: "04-6", pt: 10.5 }]], split: 0.6 },
        { bullets: [
          "Five [key, value] strings; the plan names three of them by label name",
          "The two default GUIDs resolve to Internal and Internal site, so the defaults pass",
          "The ch04 tests cover the four faults and the GUID resolution: 2 passed, 0 failed",
        ], label: "Read it", color: "navy", pt: 13 },
      ],
      sources: "Sources: examples/information-protection (fictional fixtures; tests/Kit.Tests.ps1, tag ch04). Chapter 04, “Lab 1,” steps 3–4.",
      say: `Step 3 shows a policy's settings the way the export holds them: five strings, each a key and a value. Mandatory labeling is on. The default label for documents and for Outlook is one GUID, and the default for Teams is another. The plan names three of these by label name, and the check resolves each name to its GUID from the same export: here, Internal and Internal site, so the defaults pass. Step 4 runs the chapter's tests, which cover the four faults and the GUID resolution: two passed, none failed. Nothing to clean up; the results stay in the run folder.`,
      detail: `Step 3: (Get-Content tests/fixtures/snapshots/2026-11-24/label-policies.json | ConvertFrom-Json)[0].Settings. Five [key, value] strings: mandatory true; defaultlabelid and outlookdefaultlabel 00000000-0000-4000-9000-000000000002; teamworkdefaultlabelid 00000000-0000-4000-9000-000000000006; teamworkmandatory true. The plan names three of them by label name. Step 4: Invoke-Pester -Path tests/Kit.Tests.ps1 -TagFilter ch04 -Output None -PassThru | Select-Object PassedCount, FailedCount; expected 2 passed, 0 failed. Nothing to clean up: the kit's folder is as unzipped, and the run's results stay in $Run; Get-ChildItem C:\\FMWLabs\\results\\information-protection-04\\lab1 -Name lists every run.`,
      cite: [],
      ref: "“Lab 1: fixtures, no tenant,” steps 3–4",
    },
    {
      part: "How", title: "Lab 2: compare a test tenant with its plan",
      body: [
        { steps: [
          { title: "Export the test tenant", text: "./Export-IpBaseline.ps1 -SettingsPath <settings-file> -OutputPath <output-folder>/snapshot" },
          { title: "Compare it with the plan", text: "./Invoke-IpLabels.ps1 -SettingsPath <settings-file> -SnapshotPath <output-folder>/snapshot -OutputPath <output-folder>/labels" },
          { title: "Back it out", text: "Remove-Item -Recurse -Force <output-folder>; nothing changed in the tenant" },
        ], pt: 13 },
        { callout: "a test tenant, never production, where Information Protection, Chapter 02's How section has built the taxonomy. Never delete a label to make LBL-EXTRA pass.", label: "Where: ", icon: "FaTriangleExclamation", color: "red" },
      ],
      sources: "Sources: examples/information-protection. Chapter 04, “Lab 2: a test tenant.”",
      say: `Lab 2 uses a test tenant, never production, where the taxonomy has been built following the book Information Protection. Your settings file names your plan, filled from the design table. Export the test tenant, then compare the export with the plan. Every failing row is either a plan to correct, or a label to change through the book's procedure, under a change record. And never delete a label to make the extra-label row pass. Back it out by removing the output folder: the check only reads, so nothing changed in the tenant.`,
      detail: `Use a test tenant, never production, where Book 20, Chapter 02's How section has built the taxonomy. Work in examples/information-protection. Replace <settings-file> (with inputs.plan naming your plan, filled from the design table) and <output-folder>. 1 ./Export-IpBaseline.ps1 -SettingsPath <settings-file> -OutputPath <output-folder>/snapshot. 2 ./Invoke-IpLabels.ps1 -SettingsPath <settings-file> -SnapshotPath <output-folder>/snapshot -OutputPath <output-folder>/labels. Every failing row is either a plan to correct or a label to change through Book 20's procedure, under a change record. Never delete a label to make LBL-EXTRA pass. 3 Back it out: Remove-Item -Recurse -Force <output-folder>; nothing changed in the tenant. For running the read-only assessment against production, see the workbook's Assessments you can run against production.`,
      cite: [],
      ref: "“Lab 2: a test tenant”",
    },
    {
      part: "How", title: "Federal requirements and the evidence",
      body: [
        { table: { head: ["Requirement it supports", "KSI", "What the ISSO keeps"], w: [5.6, 1.2, 5.35], rows: [
          ["AC-16 Security and Privacy Attributes; MP-3 Media Marking; AC-3 Access Enforcement; AC-21 Information Sharing", "—", "labels.csv and results.csv, with the plan they were checked against"],
        ] }, pt: 13 },
        { lead: "No KSI is named: the two indicators the chapter weighed, KSI-MLA-RVL and KSI-SVC-ACM, don't list these four controls in Governance, Drift & Evidence, Appendix A." },
        { lead: "The check supports these controls; the agency's assessor decides whether a control is satisfied." },
      ],
      sources: "Sources: NIST SP 800-53 Rev. 5. Chapter 04, “Federal requirements and evidence”; Governance, Drift & Evidence, Appendix A.",
      say: `Here's what this check supports, from NIST's control catalog: security and privacy attributes, media marking, access enforcement, and information sharing. The information system security officer keeps the label table and the results, with the plan they were checked against. The row names no key security indicator. The chapter checked the pairings in the book Governance, Drift & Evidence, and the indicators it considered don't list these controls, so none is named. And as always, the check supports these controls; the agency's assessor decides whether a control is satisfied.`,
      detail: `Requirement it supports: AC-16 Security and Privacy Attributes; MP-3 Media Marking; AC-3 Access Enforcement; AC-21 Information Sharing. KSI: none (—). What the ISSO keeps: labels.csv and results.csv, with the plan they were checked against. The chapter's note: each KSI appears only beside a control it cites in Book 13 (Governance, Drift & Evidence), Appendix A; the two indicators it considered list other controls and none of these four, so a row whose evidence supports none of an indicator's controls doesn't name it, and a row left with no indicator shows —. The check supports these controls; the agency's assessor decides whether a control is satisfied.`,
      cite: [],
      ref: "“Federal requirements and evidence”",
    },
    {
      part: "How", title: "Dangers, and the guard for each",
      body: [
        { table: { head: ["Danger", "Mitigation"], w: [5.2, 6.95], rows: [
          ["Deleting a label to clear LBL-EXTRA", "Unpublish it or add it to the plan; content keeps the label's meaning"],
          ["A container label's group settings changed after publishing", "Not applied to groups that already carry it (Security Operations & Telemetry, Chapter 09); plan a new label"],
          ["The plan copied from the tenant", "Then it passes by definition; fill it from the design table and the decision records"],
        ] }, pt: 13.5 },
      ],
      sources: "Sources: Chapter 04, “Dangers”; Security Operations & Telemetry, Chapter 09, labels on Teams, groups and sites.",
      say: `What can go wrong? Deleting a label to clear the extra-label failure. Don't: unpublish it, or add it to the plan, because content keeps the label's meaning. Changing a container label's group settings after it's published. The change isn't applied to groups that already carry the label, as the book Security Operations and Telemetry explains, so plan a new label instead. And copying the plan from the tenant. Then the check passes by definition, and proves nothing. Fill the plan from the design table and the decision records.`,
      detail: `Deleting a label to clear LBL-EXTRA: unpublish it or add it to the plan; content keeps the label's meaning. A container label's group settings changed after publishing: not applied to groups that already carry it (Book 12, Security Operations & Telemetry, Chapter 09); plan a new label. The plan copied from the tenant: then it passes by definition; fill it from the design table and the decision records.`,
      cite: [],
      ref: "“Dangers”",
    },
    {
      part: "How", title: "Done when: the chapter's checklist",
      body: [
        { bullets: [
          "The plan's labels and policies filled from the design table",
          "LBL and POL rows pass on the test tenant, or each failure has a change record",
          "The label table filed as the Configured evidence for AC-16 and MP-3",
        ], label: "Checklist", color: "navy", pt: 15 },
        { callout: "Chapter 05, Rights Management and Message Encryption, checks the protection side: the super user feature, message encryption and the mail flow rules.", label: "Next: ", icon: "FaRoute", color: "amber" },
      ],
      sources: "Sources: Chapter 04, “Checklist”; “Continue the book.”",
      say: `Here's what done looks like. The plan's labels and policies are filled from the design table. The label and policy rows pass on the test tenant, or each failure has a change record. And the label table is filed as the configured evidence for security attributes and media marking. Next, Chapter 5 turns to the protection side: the Rights Management service, the super user feature, message encryption, and the mail flow rules. Thanks for watching.`,
      detail: `Checklist: the plan's labels and policies filled from the design table; LBL and POL rows pass on the test tenant, or each failure has a change record; the label table filed as the Configured evidence for AC-16 and MP-3. Next: Chapter 05 — Rights Management and Message Encryption.`,
      cite: [],
      ref: "“Checklist”; “Continue the book”",
    },
  ],
});
