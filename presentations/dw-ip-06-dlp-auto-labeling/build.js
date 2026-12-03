// Building Information Protection, Chapter 06 — DLP and Auto-Labeling: the narrated tour.
// Every fact comes from docs/project-plans/developer-workbooks/information-protection/06-dlp-and-auto-labeling.md;
// cite names are that chapter's footnotes. Layout and notes: ../_build/devwb.js.
// Build (Git Bash): source /c/tmp/deckenv.sh && DATECODE="…" node presentations/dw-ip-06-dlp-auto-labeling/build.js
require("../_build/devwb.js")({
  workbook: "ip", chapter: 6, dir: __dirname,
  base: "DW_IP_06_DLP_Auto_Labeling",
  title: "DLP and Auto-Labeling",
  map: "Why stages · what the guide and Learn give · what they leave · stages and modes · exceptions · who · two labs · evidence · dangers",
  slides: [
    {
      say: `Welcome to Building Information Protection, a developer workbook in the Federal Modernization Workbook. This is Chapter 6: D L P and auto-labeling. Simulation is the pilot, and enforcement is a decision someone recorded. The check holds each policy to the stage that decision gave it, and holds every D L P exception to the register. We'll start from the guide's validate steps, read how the code maps a stage to the modes Microsoft Learn gives, and walk two labs: one on fixtures that finds three faults, and one against a test tenant mid-rollout. The chapter has been reviewed and approved; the code is illustrative, tested against fixtures.`,
      detail: `The code behind the guide's G8 DLP and endpoint DLP, G9 Auto-labeling and sensitive information types and the Copilot DLP policy of G11. The chapter shows how Invoke-IpDlp and Invoke-IpAutoLabel compare each policy's Mode with its planned stage, and how every DLP exception is held to the register. Lab 1 finds three faults; Lab 2 checks a test tenant mid-rollout. Chapter review status: approved (last reviewed December 2, 2026).`,
      cite: [],
      ref: "Opening; “In this chapter”",
    },
    {
      part: "Why", title: "Why each policy needs a stage",
      body: [
        { lead: "Simulation is the pilot, and enforcement is a decision someone recorded. A policy can move without that decision." },
        { cols: [[{ bullets: [
          "Say which policies enforce and which are still in simulation",
          "Say which moved without approval",
          "Say which exceptions have outlived their approval",
        ], label: "By the end of the chapter you can", color: "navy", pt: 14 }], [{ bullets: [
          "The developer who owns the DLP and auto-labeling checks",
          "The platform owner who moves policies between stages",
        ], label: "Who it's for", color: "teal", pt: 14 }]] },
        { callout: "the portal can turn an auto-labeling policy on by itself seven days after simulation if nobody edits it.", label: "Learn: ", icon: "FaTriangleExclamation", color: "red" },
      ],
      sources: "Sources: Learn, Automatically apply a sensitivity label to Microsoft 365 data. Chapter 06, opening, “Goal and audience,” “What the guide gives you.”",
      say: `Why does a policy need a stage? Because simulation is the pilot, and enforcement is a decision someone recorded, but a policy can move without that decision. Microsoft Learn says the portal can turn an auto-labeling policy on by itself, seven days after simulation, if nobody edits it, and the book Information Protection warns about exactly that. By the end of this chapter you can say which policies enforce, which are still in simulation, which moved without approval, and which exceptions have outlived their approval. It's for the developer who owns these checks, and the platform owner who moves policies between stages.`,
      detail: `Goal and audience: for the developer who owns the DLP and auto-labeling checks, and the platform owner who moves policies between stages. By the end you can say which policies enforce, which are still in simulation, which moved without approval, and which exceptions have outlived their approval. Book 20, Chapter 09 warns why: the portal can turn a policy on by itself seven days after simulation if nobody edits it (Learn, Automatically apply a sensitivity label to Microsoft 365 data).`,
      cite: ["ip06-auto"],
      ref: "Opening epigraph; “Goal and audience”; “What the guide gives you”",
    },
    {
      part: "Why", title: "What the guide and Microsoft Learn give you",
      body: [
        { table: { head: ["Source", "What it gives"], w: [3.3, 8.85], rows: [
          ["Guide, G8", "Get-DlpCompliancePolicy with Mode, and Get-DlpComplianceRule; the pass: each production policy Enable, retired ring policies Disable, nothing in a test mode the plan doesn't put there"],
          ["Guide, G9", "Get-AutoSensitivityLabelPolicy; none may say Enable without the policy owner's approval"],
          ["Learn, DLP Mode", "Enable, Disable, TestWithNotifications, TestWithoutNotifications"],
          ["Learn, auto-labeling Mode", "The same four (and PendingDeletion)"],
          ["Learn, GCC planning page", "DLP for files, email, Teams and endpoints, and service-side auto-labeling, Available; simulation mode not listed"],
        ] }, pt: 12 },
      ],
      sources: "Sources: Learn, New-DlpCompliancePolicy; New-AutoSensitivityLabelPolicy; Plan for Microsoft Purview, GCC deployments. Chapter 06, “What the guide gives you.”",
      say: `Here's the starting point. The guide's gate 8 lists the D L P policies with their mode, and their rules. It passes when each outcome's production policy is enabled, retired ring policies are disabled, and nothing is in a test mode the rollout plan doesn't put there. Gate 9 lists the auto-labeling policies, and none may be enabled without the policy owner's approval. Microsoft Learn gives the four modes both kinds of policy use: enable, disable, test with notifications, and test without. And Learn's G C C planning page lists D L P for files, email, Teams and endpoints, and service-side auto-labeling, as available. Simulation mode isn't listed.`,
      detail: `G8 lists Get-DlpCompliancePolicy with Mode and Get-DlpComplianceRule; the pass is that each outcome's production policy is Enable, retired ring policies are Disable, and nothing is in a test mode the rollout plan doesn't put there. G9 lists Get-AutoSensitivityLabelPolicy; none may say Enable without the policy owner's approval. Verified facts: DLP Mode: Enable, Disable, TestWithNotifications, TestWithoutNotifications. Auto-labeling Mode: the same four (and PendingDeletion); the portal option to turn a policy on after seven days. DLP and auto-labeling in GCC: DLP for files, email, Teams and endpoints, and service-side auto-labeling, Available; simulation mode not listed.`,
      cite: ["ip06-dlp", "ip06-auto", "ip06-gcc"],
      ref: "“What the guide gives you”; “Verified facts”",
    },
    {
      part: "What", title: "What the guide leaves to you",
      body: [
        { cards: [
          { title: "The rollout plan as data", text: "Each policy and its stage, in the plan's dlpPolicies and autoLabelPolicies", color: "navy" },
          { title: "Exceptions with expiry", text: "Every exception in one register with an approver and an expiry; the check reads the exceptions in the export and looks each one up", color: "teal" },
        ], pt: 14 },
        { lead: "Learn: rule-level ExceptIfRecipientDomainIs; policy-level ExchangeSenderMemberOfException." },
      ],
      sources: "Sources: Learn, New-DlpComplianceRule; New-DlpCompliancePolicy. Chapter 06, “What it leaves to you,” “Verified facts.”",
      say: `What does the guide leave to you? Two things. First, the rollout plan as data: each D L P and auto-labeling policy, with its stage, in the plan. Without it, nothing says whether a policy in test mode is supposed to be there. Second, exceptions with expiry. The book Information Protection puts every exception in one register, with an approver and an expiry date. Microsoft Learn shows where exceptions live in the tenant: a recipient-domain exception on a rule, and a sender-group exception on a policy. The check reads every one of them in the export and looks each one up in the register.`,
      detail: `The rollout plan as data: each policy and its stage, in the plan's dlpPolicies and autoLabelPolicies. Exceptions with expiry: Book 20, Chapter 08 puts every exception in one register with an approver and an expiry. The check reads the exceptions in the export and looks each one up. Verified fact: exceptions are rule-level ExceptIfRecipientDomainIs and policy-level ExchangeSenderMemberOfException (Learn, New-DlpComplianceRule and New-DlpCompliancePolicy).`,
      cite: ["ip06-rule"],
      ref: "“What it leaves to you”; “Verified facts”",
    },
    {
      part: "What", title: "Stages and the modes each one allows",
      body: [
        { table: { head: ["Stage", "Allowed Mode"], w: [3.0, 9.15], rows: [
          ["simulation", "TestWithoutNotifications or TestWithNotifications"],
          ["notify", "TestWithNotifications"],
          ["enforce", "Enable"],
          ["retired", "Disable"],
        ] }, pt: 14 },
        { bullets: [
          "Enable early: “enforcing without the approval the plan records”",
          "Out of Enable while the stage is enforce: “enforcement is off”",
          "A planned policy missing from the export fails; an exported one the plan doesn't name fails (DLP-EXTRA, AUTO-EXTRA)",
        ], label: "Which way it moved", color: "navy", pt: 13 },
      ],
      sources: "Sources: Learn, New-DlpCompliancePolicy (Mode); New-AutoSensitivityLabelPolicy (Mode). Chapter 06, “The code,” Stages and modes.",
      say: `Here's the heart of the check. A function maps each stage to the modes Microsoft Learn gives for both cmdlets. A policy in simulation may test with or without notifications. At the notify stage, it tests with notifications. At enforce, it's enabled. Retired, it's disabled. A planned policy missing from the export fails, and so does an exported policy the plan doesn't name. And the message says which way it moved. Enabled early reads: enforcing without the approval the plan records. Out of enable while the stage is enforce reads: enforcement is off.`,
      detail: `Test-IpStage maps a stage to the Mode values Learn gives for both cmdlets: simulation, TestWithoutNotifications or TestWithNotifications; notify, TestWithNotifications; enforce, Enable; retired, Disable. A policy missing from the export fails; an exported policy the plan doesn't name fails (DLP-EXTRA, AUTO-EXTRA). The message says which way it moved: Enable early is "enforcing without the approval the plan records"; out of Enable while the stage is enforce is "enforcement is off".`,
      cite: ["ip06-dlp", "ip06-auto"],
      ref: "“The code”",
    },
    {
      part: "What", title: "Every exception held to the register",
      body: [
        { steps: [
          { title: "Read every exception in the export", text: "Each ExceptIfRecipientDomainIs in a rule and each ExchangeSenderMemberOfException on a policy" },
          { title: "Look each one up", text: "In templates/exceptions.csv, by kind, policy and target; no entry fails, an expired entry fails" },
          { title: "List the whole register's expired entries", text: "EXC-EXPIRED: every register entry past expiry, whatever it covers" },
          { title: "Check the custom types", text: "Invoke-IpAutoLabel checks that each custom sensitive information type the plan names is in the catalog" },
        ], pt: 13 },
      ],
      sources: "Sources: Learn, New-DlpComplianceRule; New-DlpCompliancePolicy. examples/information-protection (Invoke-IpDlp.ps1, Invoke-IpAutoLabel.ps1). Chapter 06, “The code.”",
      say: `Then the exceptions. The D L P check reads every recipient-domain exception in a rule, and every sender-group exception on a policy, and looks each one up in the kit's exception register by kind, policy and target. An exception with no entry fails, and so does one whose entry has expired. A separate row lists every register entry past its expiry, whatever it covers. And the auto-labeling check also confirms that each custom sensitive information type the plan names is in the catalog. The chapter's tests cover the three faults, and an exception with no register entry.`,
      detail: `Invoke-IpDlp then reads every ExceptIfRecipientDomainIs in a rule and every ExchangeSenderMemberOfException on a policy, and looks each up in templates/exceptions.csv by kind, policy and target. No entry fails; an expired entry fails; EXC-EXPIRED lists every register entry past expiry, whatever it covers. Invoke-IpAutoLabel also checks that each custom type the plan names is in the catalog. Tag ch06 covers the three faults and an exception with no register entry.`,
      cite: ["ip06-rule"],
      ref: "“The code”",
    },
    {
      part: "Who", title: "Who approves a move, and what the check can't see",
      body: [
        { cards: [
          { title: "Developer", text: "Owns the DLP and auto-labeling checks", color: "navy" },
          { title: "Platform owner", text: "Moves policies between stages, under a change record that updates the plan", color: "teal" },
          { title: "Policy owner", text: "Approves an auto-labeling policy before it says Enable", color: "amber" },
        ], pt: 13.5 },
        { callout: "the check reads modes and exceptions; it doesn't measure whether a policy works. DLP simulation mode's dashboard isn't listed for GCC; the stage simulation relies only on the Mode value.", label: "Illustrative code: ", icon: "FaFileShield", color: "red" },
      ],
      sources: "Sources: Learn, Plan for Microsoft Purview, GCC deployments. Chapter 06, “Goal and audience,” G9, the “Illustrative code” callout, “Checklist.”",
      say: `Who's involved? The developer owns the checks. The platform owner moves policies between stages, and each move is made under a change record that updates the plan in the same change. And each auto-labeling policy's owner approves it before it's enabled. Two cautions. The check reads modes and exceptions; it doesn't measure whether a policy works. The book's synthetic tests and the D L P alert dispositions do that. And Microsoft Learn's G C C page doesn't list the dashboard for D L P simulation mode, so the simulation stage relies only on the mode value.`,
      detail: `Audience: the developer who owns the DLP and auto-labeling checks, and the platform owner who moves policies between stages. G9: none may say Enable without the policy owner's approval. Checklist: each stage move made under a change record that updates the plan in the same change. Illustrative code: Lab 1 reads fictional fixtures. The check reads modes and exceptions; it doesn't measure whether a policy works. Book 20's synthetic tests (Chapter 07) and the DLP alert dispositions do that. DLP simulation mode's dashboard isn't listed for GCC; the stage simulation relies only on the Mode value.`,
      cite: ["ip06-gcc"],
      ref: "“Goal and audience”; the “Illustrative code” callout; “Checklist”",
    },
    {
      part: "How", title: "Lab 1: run the DLP check",
      body: [
        { terminal: "06-3", pt: 9.5 },
      ],
      sources: "Sources: examples/information-protection (fictional fixtures). Chapter 06, “Lab 1: fixtures, no tenant,” step 1.",
      say: `Lab 1 runs on the kit's fictional fixtures, with no tenant. In PowerShell 7, in the kit's folder, make the run's results folder, then run the D L P check. Three rows fail. The retired ring policy, version 1 of the external email policy, is back in test with notifications, though the plan has it retired. And old partner dot example is still an exception in the production rule, but its register entry expired on October 31, so both its own row and the expired-register row fail. The Copilot policy passes: it's in simulation, as planned. The other two exceptions are in the register, each with an approver and an expiry.`,
      detail: `Work in the kit's folder, in PowerShell 7.1 or later with Pester 5. Set-Location C:\\FMWLabs\\information-protection-code\\information-protection; make the run's results folder ($Run). Step 1: ./Invoke-IpDlp.ps1 -SettingsPath tests/fixtures/settings.lab.json -SnapshotPath tests/fixtures/snapshots/2026-11-24 -OutputPath "$Run/dlp" -AsOf 2026-11-24T12:00:00Z. DLP-02 fails: the retired ring policy FMP-DLP-CUI-ExternalEmail-v1 is back in TestWithNotifications. EXC-02 and EXC-EXPIRED fail: oldpartner.example is still an exception in the production rule, and its register entry expired on October 31. The Copilot policy (B20-Copilot-Exclude-CUI-SP) passes: it is in simulation, as planned. Summary: dlp: Fail (6 pass, 3 fail, 0 other).`,
      cite: [],
      ref: "“Lab 1: fixtures, no tenant,” setup and step 1",
    },
    {
      part: "How", title: "Lab 1: the exceptions the export holds",
      body: [
        { terminal: "06-4", pt: 10.5 },
        { bullets: [
          "Two recipient-domain exceptions and one sender group, all on the production policy, v2",
          "oldpartner.example: register entry EXC-002 expired 2026-10-31, so the row fails",
          "Each row names the register entry it was matched to",
        ], label: "Read it", color: "navy", pt: 13 },
      ],
      sources: "Sources: examples/information-protection (fictional fixtures). Chapter 06, “Lab 1: fixtures, no tenant,” step 2.",
      say: `Step 2 reads the exceptions the export holds, as the check wrote them. Three exceptions, all on the production policy, version 2. Two recipient domains, partner dot example and old partner dot example, and one sender group. Each row names the register entry it was matched to, and that entry's expiry. Partner dot example's entry runs to June 2027, and the sender group's to March 2027, so both pass. Old partner dot example's entry expired at the end of October 2026, so it fails. The exception is still in the rule; its approval isn't.`,
      detail: `Step 2: Import-Csv "$Run/dlp/exceptions.csv" | Format-Table -AutoSize. dlp-recipient-domain, FMP-DLP-CUI-ExternalEmail-v2, partner.example, EXC-001, 2027-06-30, Pass. dlp-recipient-domain, FMP-DLP-CUI-ExternalEmail-v2, oldpartner.example, EXC-002, 2026-10-31, Fail. dlp-sender-group, FMP-DLP-CUI-ExternalEmail-v2, dlp-exceptions@contoso.example, EXC-003, 2027-03-31, Pass. The DLP check's output names the approvers: EXC-001 approved by the CUI program manager; EXC-003 approved by the platform owner.`,
      cite: [],
      ref: "“Lab 1: fixtures, no tenant,” step 2",
    },
    {
      part: "How", title: "Lab 1: the auto-labeling check, and the tests",
      body: [
        { terminal: "06-5", pt: 10 },
        { cols: [[{ terminal: "06-6", pt: 10.5 }], [{ bullets: [
          "AUTO-02: batch 2 is labeling, but the plan still has it in simulation",
          "Chapter 08's drift run shows it moved this month with no change ticket",
        ], label: "Read it", color: "navy", pt: 12.5 }]], split: 0.42 },
      ],
      sources: "Sources: examples/information-protection (fictional fixtures; tests/Kit.Tests.ps1, tag ch06). Chapter 06, “Lab 1,” steps 3–4.",
      say: `Step 3 runs the auto-labeling check. Batch 1 is enabled, as its enforce stage says. Batch 2 is enabled too, but the plan still has it in simulation: it's labeling content without the approval the plan records. The drift run in Chapter 8 shows it moved this month, with no change ticket. No exported policy is missing from the plan, and the custom sensitive information type, Contoso Case Number, is in the catalog. Step 4 runs the chapter's tests: three passed, none failed. Nothing to clean up; the results stay in the run folder.`,
      detail: `Step 3: ./Invoke-IpAutoLabel.ps1 -SettingsPath tests/fixtures/settings.lab.json -SnapshotPath tests/fixtures/snapshots/2026-11-24 -OutputPath "$Run/autolabel" -AsOf 2026-11-24T12:00:00Z. AUTO-01 FMP-Auto-CUIBasic-Batch1-v1 passes (Enable, stage enforce). AUTO-02 fails: FMP-Auto-CUIBasic-Batch2-v1 is labeling (Enable), but the plan still has it in simulation. Chapter 08's drift run shows it moved this month with no change ticket. AUTO-EXTRA passes; SIT-01 Contoso Case Number is in the catalog, publisher Contoso Information Protection. autolabel: Fail (3 pass, 1 fail, 0 other). Step 4: Invoke-Pester -Path tests/Kit.Tests.ps1 -TagFilter ch06 -Output None -PassThru | Select-Object PassedCount, FailedCount; expected 3 passed, 0 failed. Get-ChildItem C:\\FMWLabs\\results\\information-protection-06\\lab1 -Name lists every run.`,
      cite: [],
      ref: "“Lab 1: fixtures, no tenant,” steps 3–4",
    },
    {
      part: "How", title: "Lab 2: a ring move before the change is made",
      body: [
        { steps: [
          { title: "Export and check", text: "./Export-IpBaseline.ps1 -SettingsPath <settings-file> -OutputPath <output-folder>/snapshot; then ./Invoke-IpDlp.ps1 on that snapshot: the policy's row passes" },
          { title: "Change the plan, not the tenant", text: "Set the policy's stage to enforce in the plan and run the check again: it fails with “enforcement is off”" },
          { title: "Back it out", text: "Put the plan's stage back to simulation; Remove-Item -Recurse -Force <output-folder>" },
        ], pt: 13 },
        { callout: "a test tenant, never production, with one DLP policy created in TestWithoutNotifications, at stage simulation in the plan.", label: "Where: ", icon: "FaTriangleExclamation", color: "red" },
      ],
      sources: "Sources: examples/information-protection. Chapter 06, “Lab 2: a test tenant.”",
      say: `Lab 2 uses a test tenant, never production, with one D L P policy created in test without notifications, as the book Information Protection shows, and the same policy in the plan at the simulation stage. Export and check, and the policy's row passes. Now change its stage in the plan to enforce, without touching the tenant, and run the check again. It fails, with enforcement is off. That's how a ring move shows up before the change is made. Back it out: put the plan's stage back to simulation and remove the output folder. Nothing changed in the tenant.`,
      detail: `Use a test tenant, never production, with one DLP policy created in TestWithoutNotifications as Book 20, Chapter 08 shows. Work in examples/information-protection. Replace <settings-file> (with the policy in the plan's dlpPolicies at stage simulation) and <output-folder>. 1 ./Export-IpBaseline.ps1 -SettingsPath <settings-file> -OutputPath <output-folder>/snapshot; ./Invoke-IpDlp.ps1 -SettingsPath <settings-file> -SnapshotPath <output-folder>/snapshot -OutputPath <output-folder>/dlp. The policy's row passes. Change its stage in the plan to enforce, without changing the tenant, and run the second command again: it fails with "enforcement is off". 2 Put the plan's stage back to simulation; Remove-Item -Recurse -Force <output-folder>.`,
      cite: [],
      ref: "“Lab 2: a test tenant”",
    },
    {
      part: "How", title: "Federal requirements and the evidence",
      body: [
        { table: { head: ["Requirement it supports", "KSI", "What the ISSO keeps"], w: [5.2, 2.2, 4.75], rows: [
          ["AC-4, MP-7, SI-4, IR-4 (DLP); AC-16, CM-12 (auto-labeling)", "KSI-MLA-RVL", "results.csv, exceptions.csv, the exception register"],
        ] }, pt: 14 },
        { lead: "The checks support these controls; the agency's assessor decides whether a control is satisfied." },
      ],
      sources: "Sources: NIST SP 800-53 Rev. 5; FedRAMP, Key Security Indicators. Chapter 06, “Federal requirements and evidence.”",
      say: `Here's what these checks support, from NIST's control catalog. For D L P: information flow enforcement, media use, system monitoring, and incident handling. For auto-labeling: security and privacy attributes, and information location. The chapter's row names one of FedRAMP's key security indicators, shown on the slide. The information system security officer keeps the results, the exceptions table, and the exception register itself. The checks support these controls; the agency's assessor decides whether a control is satisfied.`,
      detail: `Requirement it supports: AC-4, MP-7, SI-4, IR-4 (DLP); AC-16, CM-12 (auto-labeling). KSI: KSI-MLA-RVL (the chapter's row, as given). What the ISSO keeps: results.csv, exceptions.csv, the exception register. The chapter's note: each KSI appears only beside a control it cites in Book 13 (Governance, Drift & Evidence), Appendix A; other indicators it weighed don't list these controls, so the row doesn't name them. The checks support these controls; the agency's assessor decides whether a control is satisfied.`,
      cite: [],
      ref: "“Federal requirements and evidence”",
    },
    {
      part: "How", title: "Dangers, and the guard for each",
      body: [
        { table: { head: ["Danger", "Mitigation"], w: [5.4, 6.75], rows: [
          ["An auto-labeling policy turns itself on", "Leave the portal option unselected; AUTO rows and drift catch it"],
          ["An exception outlives its agreement", "EXC rows by expiry; EXC-EXPIRED for the whole register"],
          ["A Copilot policy rolled back for a test and left there", "It's a planned stage like any other; drift raises it to its own signal"],
        ] }, pt: 14 },
      ],
      sources: "Sources: Learn, Automatically apply a sensitivity label to Microsoft 365 data. Chapter 06, “Dangers.”",
      say: `What can go wrong? An auto-labeling policy turns itself on. Leave the portal's seven-day option unselected; the auto-labeling rows and the drift run catch it if it happens anyway. An exception outlives its agreement: the exception rows check each expiry, and the expired-register row covers the whole register. And a Copilot policy rolled back for a test and left there. It's a planned stage like any other, so the check sees it, and the drift run raises it to its own signal.`,
      detail: `An auto-labeling policy turns itself on: leave the portal option unselected; AUTO rows and drift catch it. An exception outlives its agreement: EXC rows by expiry; EXC-EXPIRED for the whole register. A Copilot policy rolled back for a test and left there: it's a planned stage like any other; drift raises it to its own signal.`,
      cite: ["ip06-auto"],
      ref: "“Dangers”",
    },
    {
      part: "How", title: "Done when: the chapter's checklist",
      body: [
        { bullets: [
          "Every DLP and auto-labeling policy in the plan with its stage",
          "Every exception in the register with approver and expiry",
          "Each stage move made under a change record that updates the plan in the same change",
        ], label: "Checklist", color: "navy", pt: 15 },
        { callout: "Chapter 07, Audit and the Synthetic Events.", label: "Next: ", icon: "FaRoute", color: "amber" },
      ],
      sources: "Sources: Chapter 06, “Checklist”; “Continue the book.”",
      say: `Here's what done looks like. Every D L P and auto-labeling policy is in the plan, with its stage. Every exception is in the register, with an approver and an expiry. And each stage move is made under a change record that updates the plan in the same change. Next, Chapter 7: audit and the synthetic events. Thanks for watching.`,
      detail: `Checklist: every DLP and auto-labeling policy in the plan with its stage; every exception in the register with approver and expiry; each stage move made under a change record that updates the plan in the same change. Next: Chapter 07 — Audit and the Synthetic Events.`,
      cite: [],
      ref: "“Checklist”; “Continue the book”",
    },
  ],
});
