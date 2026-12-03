// Building Information Protection, Chapter 05 — Rights Management and Message Encryption: the narrated tour.
// Every fact comes from docs/project-plans/developer-workbooks/information-protection/05-rights-management-and-message-encryption.md;
// cite names are that chapter's footnotes. Layout and notes: ../_build/devwb.js.
// Build (Git Bash): source /c/tmp/deckenv.sh && DATECODE="…" node presentations/dw-ip-05-rights-management-encryption/build.js
require("../_build/devwb.js")({
  workbook: "ip", chapter: 5, dir: __dirname,
  base: "DW_IP_05_Rights_Management_Encryption",
  title: "Rights Management and Message Encryption",
  map: "Why the super user check · what the guide and Learn give · what they leave · the check's rows · rule stages · who · two labs · evidence · dangers",
  slides: [
    {
      say: `Welcome to Building Information Protection, a developer workbook in the Federal Modernization Workbook. This is Chapter 5: Rights Management and message encryption. The recovery procedure ends by turning the super user feature off. The check is there for the day someone forgets the last step. We'll start from the guide's validate steps, read what the protection check writes, from the Rights Management service to each mail flow rule and co-authoring on encrypted files, and walk two labs: one on fixtures that finds four faults, and one against a test tenant just after a rehearsed recovery. The chapter has been reviewed and approved; the code is illustrative, tested against fixtures.`,
      detail: `The code behind the guide's G5 Rights Management and recovery, G6 Message encryption and the co-authoring setting of G7. The chapter shows how Invoke-IpProtection reads aipservice-configuration.json, irm-configuration.json, ome-configuration.json, transport-rules.json and policy-config.json against the plan. Lab 1 finds four faults; Lab 2 checks a test tenant, including the state just after a rehearsed recovery. Chapter review status: approved (last reviewed December 2, 2026).`,
      cite: [],
      ref: "Opening; “In this chapter”",
    },
    {
      part: "Why", title: "Why the super user check can't wait",
      body: [
        { lead: "The super user feature is a standing ability to decrypt everything. Recovery turns it on; its last step turns it off." },
        { cols: [[{ bullets: [
          "Say whether anyone can decrypt everything right now",
          "Say whether each approved message scenario encrypts as designed",
          "Catch a recovery whose last step wasn't run",
        ], label: "By the end of the chapter you can", color: "navy", pt: 14 }], [{ bullets: [
          "The developer who owns the protection checks",
          "The platform owner who runs recovery",
        ], label: "Who it's for", color: "teal", pt: 14 }]] },
        { callout: "the super user feature is the one check that can't wait for the monthly run.", label: "Why now: ", icon: "FaUserShield", color: "red" },
      ],
      sources: "Sources: Chapter 05, opening, “Goal and audience,” chapter description.",
      say: `Why does this chapter need code? Because of one setting. The super user feature is a standing ability to decrypt everything. The recovery procedure turns it on for a recovery and ends by turning it off, and the check is there for the day someone forgets that last step. It's the one check in this chapter that can't wait for the monthly run. By the end, you can say whether anyone can decrypt everything right now, and whether each approved message scenario encrypts as designed. It's for the developer who owns the protection checks, and the platform owner who runs recovery.`,
      detail: `Goal and audience: for the developer who owns the protection checks and the platform owner who runs recovery. By the end you can say whether anyone can decrypt everything right now, and whether each approved message scenario encrypts as designed. The chapter's description: the Rights Management service enabled, the super user feature off at rest with no standing super users, the IRM and message encryption settings the plan names, each mail flow rule in the state and mode its stage says with the template it applies, and co-authoring on encrypted files. The super user feature is the one check that can't wait for the monthly run.`,
      cite: [],
      ref: "Opening epigraph; “Goal and audience”",
    },
    {
      part: "Why", title: "What the guide and Microsoft Learn give you",
      body: [
        { table: { head: ["Gate", "The guide's reads", "Passes on"], w: [1.6, 5.6, 4.95], rows: [
          ["G5", "Get-AipService, Get-AipServiceSuperUserFeature, Get-AipServiceSuperUser", "Enabled; Disabled; none listed"],
          ["G6", "Get-IRMConfiguration, Test-IRMConfiguration, Get-TransportRule", "AzureRMSLicensingEnabled True; OVERALL RESULT: PASS; each scenario's rule enabled and enforcing"],
          ["G7", "Get-PolicyConfig", "EnableLabelCoauth True"],
        ] }, pt: 12.5 },
        { bullets: [
          "Learn: disabling the super user feature doesn't remove users from the super user list, so the procedure removes them too",
          "Learn's GCC pages: Message Encryption and Advanced Message Encryption Available; mail flow rules available in Exchange Online for GCC",
        ], label: "Microsoft Learn adds", color: "teal", pt: 12.5 },
      ],
      sources: "Sources: Learn, Enable- and Disable-AipServiceSuperUserFeature; Plan for Microsoft Purview, GCC deployments; Exchange Online for US government. Chapter 05.",
      say: `Here's the starting point. For Rights Management, the guide reads the service, the super user feature and the super user list, and passes on enabled, disabled, and nobody listed. For message encryption, it reads the I R M configuration, runs the I R M test, and lists the mail flow rules: licensing on, an overall result of pass, and each scenario's rule enabled and enforcing. For co-authoring, it reads one policy setting, which must be true. Microsoft Learn adds a detail that shapes the recovery procedure: turning the super user feature off doesn't remove anyone from the super user list, so the procedure removes them too. And Learn's G C C pages list message encryption, advanced message encryption and mail flow rules as available.`,
      detail: `G5: Get-AipService, Get-AipServiceSuperUserFeature and Get-AipServiceSuperUser, passing on Enabled, Disabled and none listed. G6: Get-IRMConfiguration, Test-IRMConfiguration and Get-TransportRule, passing on AzureRMSLicensingEnabled True, OVERALL RESULT: PASS and each scenario's rule enabled and enforcing. G7: Get-PolicyConfig, passing on EnableLabelCoauth True. Verified facts: super user feature: enable as needed; disabling doesn't remove users from the super user list, so the procedure removes them too. Message Encryption in GCC: Message Encryption and Advanced Message Encryption Available; mail flow rules available in Exchange Online for GCC. Co-authoring: Get-PolicyConfig, EnableLabelCoauth.`,
      cite: ["ip05-su", "ip05-gcc", "ip05-coauth"],
      ref: "“What the guide gives you”; “Verified facts”",
    },
    {
      part: "What", title: "What the guide leaves to you",
      body: [
        { table: { head: ["Left to you", "What the chapter does"], w: [3.4, 8.75], rows: [
          ["One read for the super user state", "Get-AipServiceConfiguration returns SuperUsersEnabled and SuperUsers with the rest of the configuration; the export already holds it"],
          ["What each rule should be", "The plan gives each mail flow rule a stage (audit, enforce, retired) and its template: a rule starts in Audit mode and moves to Enforce"],
          ["Test-IRMConfiguration", "Stays manual: it sends a test between two mailboxes, so it isn't a read of configuration; the kit leaves it to the guide's G6"],
        ] }, pt: 13 },
      ],
      sources: "Sources: Learn, Get-AipServiceConfiguration; Test mail flow rules in Exchange Online. Chapter 05, “What it leaves to you.”",
      say: `What does the guide leave to you? First, the super user state in one read. Microsoft Learn's configuration cmdlet for the Rights Management service returns whether super users are enabled, and who they are, with the rest of the configuration, so the export already holds it. Second, what each mail flow rule should be. The plan gives each rule a stage, audit, enforce or retired, and the template it applies, as the book Information Protection stages them: a rule starts in audit mode and moves to enforce. Third, the I R M test stays manual. It sends a test message between two mailboxes, so it isn't a read of configuration, and the kit leaves it to the guide.`,
      detail: `One read for the super user state: Get-AipServiceConfiguration returns SuperUsersEnabled and SuperUsers with the rest of the configuration; the export already holds it. What each rule should be: the plan gives each mail flow rule a stage (audit, enforce, retired) and its template, as Book 20, Chapter 06 stages them: a rule starts in Audit mode and moves to Enforce. Test-IRMConfiguration stays manual: it sends a test between two mailboxes; it isn't a read of configuration, so the kit leaves it to the guide's G6 step.`,
      cite: ["ip05-aip", "ip05-rules"],
      ref: "“What it leaves to you”",
    },
    {
      part: "What", title: "What the protection check writes",
      body: [
        { table: { head: ["Row", "What it checks"], w: [2.2, 9.95], rows: [
          ["RMS-01", "The service's FunctionalState; with the Rights Management read off, an Info row that says to run G5 by hand"],
          ["RMS-02", "The super user feature matches the plan: Disabled at rest"],
          ["RMS-03", "No standing super users"],
          ["IRM-01", "The IRM settings the plan names"],
          ["OME-nn", "Each message encryption configuration's planned properties, for example OTPEnabled true and SocialIdSignIn false"],
          ["MFR-nn", "Each planned rule: State and Mode for its stage, and the template it applies"],
          ["COA-01", "Co-authoring on encrypted files"],
        ] }, pt: 12 },
      ],
      sources: "Sources: examples/information-protection (Invoke-IpProtection.ps1). Chapter 05, “The code.”",
      say: `The protection check writes one row per check. Three for Rights Management: the service's state, the super user feature, which the plan has disabled at rest, and the super user list, which should be empty. If the Rights Management read was turned off, the first row is information only, and says to run the guide's gate by hand. One row for the I R M settings the plan names. One per message encryption configuration, for its planned properties, such as one-time passcodes on and social I D sign-in off. One per planned mail flow rule, for its state, its mode and its template. And one for co-authoring on encrypted files. The rule table is written alongside.`,
      detail: `Invoke-IpProtection writes: RMS-01 the service's FunctionalState; RMS-02 the super user feature matches the plan (Disabled at rest); RMS-03 no standing super users. With the Rights Management read off, RMS-01 is an Info row that says to run G5 by hand. IRM-01 the IRM settings the plan names; OME-nn each message encryption configuration's planned properties (for example OTPEnabled true and SocialIdSignIn false). MFR-nn each planned rule: State and Mode for its stage and the template it applies. COA-01 co-authoring. mail-flow-rules.csv keeps the rule table. Tag ch05 covers the faults and the case where Rights Management wasn't read.`,
      cite: [],
      ref: "“The code”",
    },
    {
      part: "What", title: "A mail flow rule's stage and its mode",
      body: [
        { table: { head: ["Stage in the plan", "What the rule must be"], w: [3.4, 8.75], rows: [
          ["audit", "Enabled, in Audit or AuditAndNotify"],
          ["enforce", "Enabled, in Enforce"],
          ["retired", "Disabled"],
        ] }, pt: 15 },
        { lead: "Learn: Audit and AuditAndNotify test a rule; Enforce acts. The check also compares the template each rule applies." },
      ],
      sources: "Sources: Learn, Test mail flow rules in Exchange Online. Chapter 05, “The code,” “Verified facts.”",
      say: `Here's how a rule's stage becomes something the check can read. Microsoft Learn gives mail flow rules test modes: audit, and audit and notify, test a rule; enforce acts. So a rule the plan has at the audit stage must be enabled, in either test mode. A rule at the enforce stage must be enabled, in enforce. And a retired rule must be disabled. The check compares the template too, so a rule that enforces the wrong protection fails as well. A rule left in audit after its ring is exactly what these rows catch.`,
      detail: `MFR-nn each planned rule: State and Mode for its stage (audit is enabled in Audit or AuditAndNotify; enforce is enabled in Enforce; retired is disabled) and the template it applies. Verified fact: Audit and AuditAndNotify test a rule; Enforce acts (Learn, Test mail flow rules in Exchange Online). Danger: a rule left in Audit after its ring; mitigation: MFR rows by stage.`,
      cite: ["ip05-rules"],
      ref: "“The code”; “Verified facts”; “Dangers”",
    },
    {
      part: "Who", title: "Who runs recovery, and what isn't yet specified",
      body: [
        { cards: [
          { title: "Developer", text: "Owns the protection checks and the kit", color: "navy" },
          { title: "Platform owner", text: "Runs recovery; its last step turns the feature off and removes the super users", color: "teal" },
          { title: "ISSO", text: "Keeps the results, the rule table and the PIM activation history for each recovery", color: "amber" },
        ], pt: 13.5 },
        { callout: "the super user feature's availability in GCC is not yet specified on Learn's GCC page; confirm it in the test tenant before the recovery procedure depends on it.", label: "Illustrative code: ", icon: "FaFileShield", color: "red" },
      ],
      sources: "Sources: Learn, Enable- and Disable-AipServiceSuperUserFeature. Chapter 05, “Goal and audience,” the “Illustrative code” callout, evidence table.",
      say: `Who's involved? The developer owns the protection checks. The platform owner runs recovery, and recovery's last step turns the super user feature off and, because turning it off doesn't empty the list, removes the super users too. The information system security officer keeps the results, the rule table, and the privileged identity management activation history for each recovery. One caution from the chapter. Microsoft Learn's G C C page doesn't yet specify whether the super user feature is available, so confirm it in the test tenant before the recovery procedure depends on it.`,
      detail: `Audience: the developer who owns the protection checks and the platform owner who runs recovery. Verified fact: enable the super user feature as needed; disabling doesn't remove users from the super user list, so the procedure removes them too. What the ISSO keeps: results.csv, mail-flow-rules.csv, and the PIM activation history for each recovery. Illustrative code: Lab 1 reads fictional fixtures. The super user feature's availability in GCC is not yet specified on Learn's GCC page (the guide's "What couldn't be verified"); confirm it in the test tenant before the recovery procedure depends on it.`,
      cite: ["ip05-su"],
      ref: "“Goal and audience”; the “Illustrative code” callout; “Federal requirements and evidence”",
    },
    {
      part: "How", title: "Lab 1: run the protection check",
      body: [
        { terminal: "05-3", pt: 10 },
      ],
      sources: "Sources: examples/information-protection (fictional fixtures). Chapter 05, “Lab 1: fixtures, no tenant,” step 1.",
      say: `Lab 1 runs on the kit's fictional fixtures, with no tenant. In PowerShell 7, in the kit's folder, make the run's results folder, then run the protection check. Eight rows, and four fail. The super user feature is enabled: a standing ability to decrypt everything, and the message says to run the recovery procedure's last step, or explain the open recovery ticket. And recovery dot operator is still a standing super user: the last step of a recovery wasn't run. Social I D sign-in is on, which the program turned off. And the partner Do Not Forward rule is still in audit, though its stage is enforce. The service, the I R M settings, the external encryption rule and co-authoring pass.`,
      detail: `Work in the kit's folder, in PowerShell 7.1 or later with Pester 5. Set-Location C:\\FMWLabs\\information-protection-code\\information-protection; make the run's results folder ($Run). Step 1: ./Invoke-IpProtection.ps1 -SettingsPath tests/fixtures/settings.lab.json -SnapshotPath tests/fixtures/snapshots/2026-11-24 -OutputPath "$Run/protection" -AsOf 2026-11-24T12:00:00Z. Four rows fail. RMS-02 and RMS-03: the super user feature is on, with recovery.operator@contoso.example standing: the last step of a recovery wasn't run. OME-01: social ID sign-in is on, which the program turned off. MFR-02: the partner Do Not Forward rule is still in Audit, though its stage is enforce. Summary: protection: Fail (4 pass, 4 fail, 0 other).`,
      cite: [],
      ref: "“Lab 1: fixtures, no tenant,” setup and step 1",
    },
    {
      part: "How", title: "Lab 1: the mail flow rule table, and the tests",
      body: [
        { terminal: "05-4", pt: 11 },
        { cols: [[{ terminal: "05-5", pt: 11 }], [{ bullets: [
          "Both rules are at stage enforce and enabled",
          "Partner Do Not Forward is still in Audit: MFR-02",
          "The ch05 tests: the faults, and the case where Rights Management wasn't read",
        ], label: "Read it", color: "navy", pt: 12.5 }]], split: 0.45 },
      ],
      sources: "Sources: examples/information-protection (fictional fixtures; tests/Kit.Tests.ps1, tag ch05). Chapter 05, “Lab 1,” steps 2–3.",
      say: `Step 2 reads the mail flow rule table. Two rules, both at the enforce stage and both enabled. The external encryption rule is in enforce mode, applying the Encrypt template. The partner Do Not Forward rule applies the right template, but it's still in audit mode, so it tests and doesn't act. That's the fault. Step 3 runs the chapter's tests, which cover the faults and the case where Rights Management wasn't read: two passed, none failed. Nothing to clean up; the results stay in the run folder.`,
      detail: `Step 2: Import-Csv "$Run/protection/mail-flow-rules.csv" | Format-Table Rule, Stage, State, Mode, Template -AutoSize. Encrypt external [secure]: enforce, Enabled, Enforce, Encrypt. Partner Do Not Forward: enforce, Enabled, Audit, Do Not Forward. Step 3: Invoke-Pester -Path tests/Kit.Tests.ps1 -TagFilter ch05 -Output None -PassThru | Select-Object PassedCount, FailedCount; expected 2 passed, 0 failed. Nothing to clean up: the kit's folder is as unzipped, and the run's results stay in $Run; Get-ChildItem C:\\FMWLabs\\results\\information-protection-05\\lab1 -Name lists every run.`,
      cite: [],
      ref: "“Lab 1: fixtures, no tenant,” steps 2–3",
    },
    {
      part: "How", title: "Lab 2: a test tenant after a rehearsed recovery",
      body: [
        { steps: [
          { title: "Export and check", text: "./Export-IpBaseline.ps1 -SettingsPath <settings-file> -OutputPath <output-folder>/snapshot; then ./Invoke-IpProtection.ps1 on that snapshot" },
          { title: "Run the test the kit leaves to you", text: "Connect-ExchangeOnline; Test-IRMConfiguration -Sender <test-sender>@contoso.example -Recipient <test-recipient>@contoso.example; Disconnect-ExchangeOnline" },
          { title: "Back it out", text: "Remove-Item -Recurse -Force <output-folder>; nothing changed in the tenant" },
        ], pt: 12.5 },
        { callout: "RMS-02 and RMS-03 pass after a completed recovery. Run again mid-rehearsal, before the last step, and they fail: that is the check working.", label: "Read it: ", icon: "FaUserCheck", color: "amber" },
      ],
      sources: "Sources: examples/information-protection. Chapter 05, “Lab 2: a test tenant.”",
      say: `Lab 2 uses a test tenant, never production, where the book's recovery procedure has been rehearsed. Your settings file turns the Rights Management read on. Export and check. After a completed recovery, the super user rows pass. Run it again during a rehearsal, after the feature is enabled and before the last step, and they fail: that's the check working. Then run the test the kit leaves to you: in Exchange Online PowerShell, the I R M test between two test mailboxes, and disconnect. Back it out by removing the output folder; nothing changed in the tenant.`,
      detail: `Use a test tenant, never production, where Book 20, Chapter 05's recovery procedure has been rehearsed. Work in examples/information-protection. Replace <settings-file> (with reads.rightsManagement set to true) and <output-folder>. 1 ./Export-IpBaseline.ps1 -SettingsPath <settings-file> -OutputPath <output-folder>/snapshot; ./Invoke-IpProtection.ps1 -SettingsPath <settings-file> -SnapshotPath <output-folder>/snapshot -OutputPath <output-folder>/protection. RMS-02 and RMS-03 pass after a completed recovery; run it again during a rehearsal, after the feature is enabled and before the last step, and they fail. 2 (Exchange Online PowerShell; two test mailboxes) Connect-ExchangeOnline -UserPrincipalName <admin-upn>; Test-IRMConfiguration -Sender <test-sender>@contoso.example -Recipient <test-recipient>@contoso.example; Disconnect-ExchangeOnline -Confirm:$false. 3 Remove-Item -Recurse -Force <output-folder>.`,
      cite: [],
      ref: "“Lab 2: a test tenant”",
    },
    {
      part: "How", title: "Federal requirements and the evidence",
      body: [
        { table: { head: ["Requirement it supports", "KSI", "What the ISSO keeps"], w: [4.1, 3.6, 4.45], rows: [
          ["SC-12, SC-13, SC-28, SC-8; AC-5 and AC-6 for recovery", "KSI-SVC-SIN, KSI-SVC-ASM, KSI-IAM-JIT", "results.csv, mail-flow-rules.csv, and the PIM activation history for each recovery"],
        ] }, pt: 14 },
        { lead: "The check supports these controls; the agency's assessor decides whether a control is satisfied." },
      ],
      sources: "Sources: NIST SP 800-53 Rev. 5; FedRAMP, Key Security Indicators. Chapter 05, “Federal requirements and evidence.”",
      say: `Here's what this check supports, from NIST's control catalog: key establishment and management, cryptographic protection, protection of information at rest, and transmission confidentiality and integrity; and, for recovery, separation of duties and least privilege. The chapter lines these up with three of FedRAMP's key security indicators, shown on the slide. The information system security officer keeps the results, the mail flow rule table, and the privileged identity management activation history for each recovery. The check supports these controls; the assessor decides.`,
      detail: `Requirement it supports: SC-12, SC-13, SC-28, SC-8; AC-5 and AC-6 for recovery. KSIs: KSI-SVC-SIN, KSI-SVC-ASM, KSI-IAM-JIT (the chapter's row, as given). What the ISSO keeps: results.csv, mail-flow-rules.csv, and the PIM activation history for each recovery. The check supports these controls; the agency's assessor decides whether a control is satisfied.`,
      cite: [],
      ref: "“Federal requirements and evidence”",
    },
    {
      part: "How", title: "Dangers, and the guard for each",
      body: [
        { table: { head: ["Danger", "Mitigation"], w: [5.6, 6.55], rows: [
          ["The super user feature left on after a recovery", "RMS-02 and RMS-03; drift raises it to P1 (Chapter 08)"],
          ["A rule left in Audit after its ring", "MFR rows by stage"],
          ["Treating RMS-01 Info as a pass", "It means the read was off: run G5 by hand"],
        ] }, pt: 14 },
      ],
      sources: "Sources: Chapter 05, “Dangers.”",
      say: `What can go wrong? The super user feature left on after a recovery. The two super user rows catch it, and the drift run in Chapter 8 raises it to priority one. A rule left in audit after its ring: the mail flow rule rows, checked by stage, catch that. And treating the service row's information result as a pass. It isn't one. It means the Rights Management read was off, so run the guide's gate by hand.`,
      detail: `The super user feature left on after a recovery: RMS-02 and RMS-03; drift raises it to P1 (Chapter 08). A rule left in Audit after its ring: MFR rows by stage. Treating RMS-01 Info as a pass: it means the read was off: run G5 by hand.`,
      cite: [],
      ref: "“Dangers”",
    },
    {
      part: "How", title: "Done when: the chapter's checklist",
      body: [
        { bullets: [
          "The plan's rightsManagement, irm, ome, transportRules and policyConfig filled from the decision records",
          "RMS rows pass after a rehearsed recovery",
          "Test-IRMConfiguration passes, filed with the export",
        ], label: "Checklist", color: "navy", pt: 15 },
        { callout: "Chapter 06, DLP and Auto-Labeling, holds each policy to the stage its approval gave it, and every exception to the register.", label: "Next: ", icon: "FaRoute", color: "amber" },
      ],
      sources: "Sources: Chapter 05, “Checklist”; “Continue the book.”",
      say: `Here's what done looks like. The plan's Rights Management, I R M, message encryption, mail flow rule and policy settings are filled from the decision records. The Rights Management rows pass after a rehearsed recovery. And the I R M test passes, and is filed with the export. Next, Chapter 6 turns to D L P and auto-labeling: each policy held to the stage its approval gave it, and every exception held to the register. Thanks for watching.`,
      detail: `Checklist: the plan's rightsManagement, irm, ome, transportRules and policyConfig filled from the decision records; RMS rows pass after a rehearsed recovery; Test-IRMConfiguration passes, filed with the export. Next: Chapter 06 — DLP and Auto-Labeling.`,
      cite: [],
      ref: "“Checklist”; “Continue the book”",
    },
  ],
});
