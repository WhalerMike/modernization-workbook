// Implementation guide — Information Protection with Microsoft Purview, IMPLEMENTATION SERIES, PART 2:
// Gates G7–G12 (SharePoint and OneDrive, DLP and endpoint DLP, auto-labeling and sensitive information types, audit,
// insider risk and communication compliance, AI data security, operations and evidence), then the synthetic events,
// the requirements, the dangers and what couldn't be verified. Part 1 is the orientation and G1–G6.
// The guide has been reviewed and approved (review-status: approved); the title slide says so. Laid out with
// ../_build/devwb.js in page mode: every fact comes from docs/books/guides/information-protection-implementation.md, and
// cite names are that guide's footnotes (Microsoft Learn, read November 11 and 24, 2026). The narration names sources by
// their originals and books by their titles. Not recorded yet: sources only (see README.md).
// Build (Git Bash): source /c/tmp/deckenv.sh && DATECODE="…" node presentations/information-protection-implementation-part-2/build.js
const G = "docs/books/guides/information-protection-implementation.md";
require("../_build/devwb.js")({
  workbook: "ip", pages: [G], dir: __dirname,
  base: "Information_Protection_Implementation_Part_2",
  series: "Companion guide: Information Protection, Part 2",
  title: "Information Protection, Part 2",
  deckTitle: "Information protection, Part 2: Gates 7 to 12",
  subtitle: "An implementation guide for Microsoft Purview in GCC: workloads, DLP, audit, AI and operations",
  map: "Why: protection in the workloads · What: GCC for G7–G12 · Who: owners · How: G7 to G12, synthetic events, evidence",
  slides: [
    {
      say: `Welcome to Part 2 of the narrated briefing for Information Protection with Microsoft Purview, a companion guide in the Federal Modernization Workbook. The guide has been reviewed and approved. Part 1 set up the classes, the labels, their publication, the container labels, Rights Management and message encryption. Part 2 takes Gates 7 to 12: SharePoint and OneDrive, D L P, auto-labeling, audit and insider risk, A I, and operations. Then the synthetic events that prove the monitoring works end to end, the requirements, the dangers, and what couldn't be verified. The facts come from Microsoft Learn, read in November 2026, and nothing was run in a tenant. We'll go in four parts: why, what, who, and how.`,
      detail: `Part 2 of the series for the companion guide Information Protection with Microsoft Purview (review status: approved). Gates G7 to G12, one per chapter of Book 20 (Information Protection), Chapters 07 to 12; then the synthetic events, the requirements and KSIs, the dangers and what couldn't be verified. Government-cloud facts read on Microsoft Learn on November 24, 2026, from the Purview GCC planning page (last updated August 24, 2026); commands from Book 20, checked on Learn on November 11, 2026. Audience: a civilian agency at FedRAMP Moderate in Microsoft 365 GCC. Nothing was run in a tenant; every command is unrun by the authors. Examples use the fictional contoso.example.`,
      cite: [],
      ref: "Opening; “In this guide”",
    },
    {
      part: "Why", title: "Where protection meets the workloads",
      body: [
        { lead: "Labels and encryption only protect what the services can still read, search and check, and only what the agency can see happening." },
        { cards: [
          { title: "G7 before G9", text: "SharePoint and OneDrive can't read encrypted files until label integration is on, so auto-labeling can't scan them.", color: "navy" },
          { title: "G10 in week one", text: "Every later Validate step searches the audit log, so auditing is confirmed first.", color: "teal" },
          { title: "G12 every month", text: "A dated baseline, compared with the last approved one: every unexplained difference is drift.", color: "red" },
        ] },
      ],
      sources: "Sources: Guide, “The order of the gates,” Steps 7, 10 and 12.",
      say: `Why do the last six gates matter? Because labels and encryption only protect what the services can still read, search and check, and only what the agency can see happening. That's why three of these gates shape the whole order. SharePoint and OneDrive can't read encrypted files until label integration is on, so Gate 7 comes before auto-labeling scans. Every later check searches the audit log, so Gate 10's first step, confirming that auditing is on, happens in week one. And Gate 12 makes it last: a dated baseline every month, compared with the last approved one, where every difference no change ticket explains is drift.`,
      detail: `The order of the gates: G10's first step (confirm auditing is on) runs in week one because every later Validate step searches the audit log; G7's label integration comes before G9 scans SharePoint and OneDrive because the services can't read encrypted files until it's on; G11 needs G3, G8 and G10; G12 runs once the others have their first evidence. Step 7: until label integration is on, SharePoint and OneDrive can't search, scan, co-author or apply DLP to the files labels encrypt. Step 12: the configuration is exported monthly as a dated baseline, compared with the last approved one, and every difference no change ticket explains is drift (Book 20, Chapter 12; the drift engine is Governance, Drift & Evidence, Chapter 06).`,
      cite: [],
      ref: "“The order of the gates”; Steps 7, 10 and 12",
    },
    {
      part: "What", title: "GCC availability for Gates 7 to 12",
      body: [
        { table: { head: ["Feature", "GCC", "Gate"], w: [6.6, 4.35, 1.2], rows: [
          ["Co-authoring on encrypted documents", "Available", "G7"],
          ["Label integration for SharePoint and OneDrive", "Not yet specified; dependents Available", "G7"],
          ["DLP for SharePoint, OneDrive, email, Teams; endpoint DLP", "Available", "G8"],
          ["DLP simulation mode", "Not yet specified", "G8"],
          ["Service-side auto-labeling; exact data match", "Available", "G9"],
          ["Named entity types; new Exchange conditions", "In development", "G9"],
          ["Audit (Standard) and (Premium), 1- and 10-year retention", "Available", "G10"],
          ["Several insider risk templates and indicators", "In development", "G10"],
          ["DSPM for AI", "Microsoft Copilot and supported AI sites only", "G11"],
        ] }, pt: 11 },
      ],
      sources: "Sources: Guide, “GCC availability by feature” and Steps 7–11; Learn, Plan for Microsoft Purview in GCC (read Nov 24, 2026).",
      say: `What does G C C offer for these gates? Co-authoring on encrypted files is available. SharePoint's label integration isn't listed on its own, though the features that depend on it are, so the guide says confirm it in the test tenant. D L P for SharePoint, OneDrive, email and Teams, and endpoint D L P, are available; simulation mode isn't listed, so the program treats test mode as the pilot either way. Service-side auto-labeling and exact data match are available; named entity types and new Exchange conditions are still in development. Both audit tiers, with one- and ten-year retention, are available. And Purview's A I data security sees only Microsoft Copilot and supported A I sites.`,
      detail: `From the Purview GCC planning page, read November 24, 2026. G7: co-authoring available; EnableAIPIntegration not listed (the features that depend on it are listed Available): confirm in the test tenant; the library default label in development, so IRM stays on a library until its files are labeled. G8: DLP for SharePoint, OneDrive, email and Teams chat and channel messages, endpoint DLP and the alerts dashboard available; simulation mode not listed separately, so TestWithoutNotifications is the pilot. G9: service-side auto-labeling and exact data match available; named entity types and new Exchange auto-labeling conditions in development; client-side auto-labeling on mobile on the engineering backlog; custom trainable classifiers not listed. G10: Audit (Standard) and (Premium) with one-year and ten-year retention available; audit search enhancements on the engineering backlog; the Management Activity API endpoint for GCC is manage-gcc.office.com; data leaks by disgruntled users, security policy violation templates and indicators, and Defender for Endpoint indicators in development; Communication Compliance can't set a retention period per policy. G11: DSPM for AI only Microsoft Copilot and supported AI sites, no "browse to URL" policy; the DLP for Copilot location isn't its own row; web grounding off by default.`,
      cite: ["ip-gcc"],
      ref: "“GCC availability by feature”; Steps 7–11, GCC",
    },
    {
      part: "Who", title: "Who owns Gates 7 to 12",
      body: [
        { table: { head: ["Gate", "Owner", "Approves or joins"], w: [3.6, 3.4, 5.15], rows: [
          ["G7 SharePoint and OneDrive", "Platform owner", "—"],
          ["G8 DLP and endpoint DLP", "Platform owner", "The security monitor, for alerts"],
          ["G9 Auto-labeling", "Platform owner", "The policy owner approves each move to Enable"],
          ["G10 Audit", "Platform owner", "The charter's owner, for insider risk and communication compliance"],
          ["G11 AI data security", "Platform owner", "The policy owner approves the label exclusions"],
          ["G12 Operations and evidence", "Platform owner", "The assessor samples the package"],
        ] }, pt: 12 },
        { callout: "insider risk and communication compliance start only after a charter settles the privacy, legal and labor-relations questions.", label: "Charter first: ", color: "teal" },
      ],
      sources: "Sources: Guide, Steps 7–12 (gate owners) and Step 10; Information Protection (the book), Ch 10 and 12.",
      say: `Who owns these gates? The platform owner runs every one of them, with someone else at the decisions that aren't theirs to make. The security monitor joins for D L P alerts. Each data class's policy owner approves every auto-labeling policy's move into labeling, and the labels kept out of Copilot. Insider risk and communication compliance belong to the owner of a charter, and they don't start until that charter settles the privacy, legal and labor-relations questions. Audit itself is the floor, and doesn't wait for the charter. And for operations, the assessor samples the evidence package. The full RACI is in the last chapter of the book Information Protection.`,
      detail: `Gate owners from the guide's Validate steps: G7 the platform owner; G8 the platform owner, with the security monitor for alerts; G9 the platform owner, the policy owner approving each move to Enable; G10 the platform owner for audit, the charter's owner for insider risk and communication compliance; G11 the platform owner, the policy owner approving the label exclusions; G12 the platform owner, the assessor sampling the package. Step 10: audit is the floor (on, retained and routed to the log platform); Insider Risk Management and Communication Compliance come only after a charter settles the privacy, legal and labor-relations questions (Book 20, Chapter 10). Role groups hold only the people the role register names; in GCC, Purview role groups take individual users. The RACI is Book 20, Chapter 12's.`,
      cite: [],
      ref: "Steps 7–12, gate owners; “Step 10”",
    },
    {
      part: "How", title: "G7: SharePoint and OneDrive",
      body: [
        { steps: [
          { title: "Label integration", text: "with PDF support, so the services can search, scan, co-author and apply DLP to encrypted files" },
          { title: "Legacy IRM", text: "every IRM library migrated to labels, or recorded with a date" },
          { title: "Co-authoring", text: "on for files encrypted with labels" },
        ] },
        { code: ["Get-SPOTenant | Format-List EnableAIPIntegration, EnableSensitivityLabelforPDF", "Get-PolicyConfig | Format-List EnableLabelCoauth"], label: "Validate (read-only): all three True" },
        { callout: "encrypting SharePoint files with user-defined permissions: the services can't process them, so search, DLP and co-authoring stop.", label: "Danger: ", color: "red", icon: "FaTriangleExclamation" },
      ],
      sources: "Sources: Guide, Step 7 and “Dangers”; Information Protection (the book), Ch 07; Learn, labels in SharePoint and OneDrive; co-authoring.",
      say: `Gate 7 makes protection work where the files live. Until label integration is on, SharePoint and OneDrive can't search, scan, co-author or apply D L P to the files labels encrypt. So this gate turns it on, with P D F support; moves every legacy I R M library to labels, or records it with a date; and turns on co-authoring for encrypted files. The validate step reads two tenant settings in the SharePoint shell and one in Security and Compliance, and passes when all three are true. Then the book's eight labeled-file tests. One danger: encrypt SharePoint files with user-defined permissions and the services can't process them, so use administrator-defined permissions for file labels.`,
      detail: `Step 7 follows Book 20, Chapter 07 (turn on label integration; move legacy IRM libraries; turn on co-authoring). Done when label integration with PDF support is on, every legacy IRM library is migrated or recorded with a date, co-authoring on encrypted files is on, and the labeled-files tests pass. GCC: co-authoring available; label integration not listed separately, the features that depend on it listed Available: confirm in the test tenant; the library default label in development, so IRM stays on a library until its files are labeled. Validate: Connect-SPOService; Get-SPOTenant (EnableAIPIntegration, EnableSensitivityLabelforPDF); Connect-IPPSSession; Get-PolicyConfig (EnableLabelCoauth). Pass: all three True; Chapter 07's eight tests with the audit records. Danger: encrypting with user-defined permissions in SharePoint; administrator-defined permissions for file labels. Gate owner: the platform owner. Supports AC-3 and SC-28. KSI: KSI-SVC-SIN. Evidence: the tenant setting export, the IRM library list with migration dates, the test record.`,
      cite: ["ip-spo-labels", "ip-coauth"],
      ref: "“Step 7: SharePoint and OneDrive”; “Dangers”",
    },
    {
      part: "How", title: "G8: DLP and endpoint DLP",
      body: [
        { steps: [
          { title: "Outcome", text: "each policy starts from a data outcome: \"CUI isn't sent outside the agency except through the approved partner path\"" },
          { title: "Simulation", text: "TestWithoutNotifications is the pilot" },
          { title: "Enforce by ring", text: "Enable for everyone in scope; ring versions retired" },
          { title: "Exceptions", text: "narrow, in the register, with an expiry" },
        ] },
        { code: ["Get-DlpCompliancePolicy | Format-Table Name, Mode, Enabled, Workload", "Search-UnifiedAuditLog ... -RecordType ComplianceDLPExchange"], label: "Validate (read-only)" },
      ],
      sources: "Sources: Guide, Step 8; Information Protection (the book), Ch 08; Learn, New-DlpCompliancePolicy (Mode); services that support auditing.",
      say: `Gate 8 is data loss prevention. Each policy starts from a data outcome, such as C U I isn't sent outside the agency except through the approved partner path. It runs in test mode without notifications as its pilot, then enforces ring by ring, with exceptions that stay narrow, sit in a register, and expire. It's done when every outcome's policy is enabled for everyone in scope, the ring versions are retired, and synthetic content is blocked on each surface with an alert. The validate step lists each policy's mode, and passes when nothing is in a test mode the rollout plan doesn't put there. Then the synthetic test: its match has to reach the audit log, for Exchange, for SharePoint and for endpoints.`,
      detail: `Step 8 follows Book 20, Chapter 08 (design from data outcomes; workload DLP from simulation to enforcement; endpoint DLP on Windows devices); Book 12's first DLP baseline is Security Operations & Telemetry, Chapter 09. Done when every outcome has its policy in Enable for everyone in scope, the ring versions are retired, every exception is in the register with an expiry, and the synthetic content is blocked on each surface with an alert. GCC: DLP for SharePoint, OneDrive, email and Teams, endpoint DLP and the alerts dashboard available; simulation mode not listed separately, so TestWithoutNotifications is the pilot whether or not the dashboard is there. Validate: Get-DlpCompliancePolicy (Name, Mode, Enabled, Workload); Get-DlpComplianceRule. Pass: each production policy Enable; retired ring policies Disable; nothing in a test mode the plan doesn't put there. After the synthetic test, Search-UnifiedAuditLog -RecordType ComplianceDLPExchange over the last day to dlp-exchange-last-day.csv; repeat with ComplianceDLPSharePoint and DLPEndpoint. Gate owner: the platform owner, with the security monitor for alerts. Supports AC-4, MP-7, SI-4, IR-4; CISA BOD 25-01. KSI: KSI-MLA-RVL (the guide's requirements table). Evidence: dlp-policies.json, dlp-rules.json, the synthetic test record per surface, the exception register.`,
      cite: ["ip-dlp-policy", "ip-dlp-audit"],
      ref: "“Step 8: DLP and endpoint DLP”",
    },
    {
      part: "How", title: "G9: auto-labeling and sensitive types",
      body: [
        { cols: [[{ bullets: [
          "Sensitive information types, **custom types as code**, exact data match, classifiers",
          "Each custom type matches its **positive** sample and not its **negative** one",
          "Service-side policies run in **simulation** first, with a precision record",
          "**Enable** only with the policy owner's approval",
        ], label: "The gate", color: "navy", pt: 13 }], [{ bullets: [
          "**\"Not available\"** in a simulation is a partial result, not zero matches",
          "The portal's option **turns a policy on** after seven days unedited: leave it unselected",
          "Check **Mode** after every simulation",
        ], label: "Dangers", color: "red", pt: 13 }]] },
        { code: ["Test-DataClassification -ClassificationNames 'Contoso Case Number' -TextToClassify '...'", "Get-AutoSensitivityLabelPolicy | Format-List Name, Mode, Enabled"], label: "Validate (read-only)" },
      ],
      sources: "Sources: Guide, Step 9 and “Dangers”; Information Protection (the book), Ch 09; Learn, custom types in PowerShell; auto-labeling; simulation results.",
      say: `Gate 9 finds what users didn't label. Sensitive information types, custom types kept as code, exact data match and classifiers find the content, and service-side policies label it, in simulation first. Each custom type has to match its positive sample and not its negative one, and each policy moves to labeling only with a simulation precision record and the policy owner's approval. Two dangers from Microsoft Learn. A simulation result that says not available is a partial result, not zero matches. And the portal offers to turn a policy on by itself seven days after simulation if nobody edits it. Leave that option unselected, and check each policy's mode after every simulation. None may say enable without an approval in the change record.`,
      detail: `Step 9 follows Book 20, Chapter 09 (the classifier ladder; custom types as code; exact data match; service-side auto-labeling from simulation to rollout). Done when every custom type matches its positive sample and not its negative one, each auto-labeling policy has a simulation precision record and moved to Enable only with the policy owner's approval, and no policy turned itself on after the seven-day option. GCC: service-side auto-labeling and exact data match available; named entity types and new Exchange conditions in development; client-side auto-labeling on mobile on the engineering backlog; custom trainable classifiers not listed. Validate: Test-DataClassification with 'Contoso Case Number' on a positive and a negative sample (the first returns the high-confidence pattern, the second the low one); Get-AutoSensitivityLabelPolicy (Name, Mode, Enabled, SharePointLocation). Pass: simulation policies TestWithoutNotifications or TestWithNotifications; approved ones Enable; none Enable without an approval in the change record. Dangers: "Not available" read as zero (rerun; export results before editing); a policy turns itself on (leave the option unselected; check Mode). Supports AC-16 and CM-12; OMB M-22-09 automated categorization. KSI: none (the guide's requirements table). Evidence: autolabel-policies.json, autolabel-rules.json, the rule packages, the simulation precision record.`,
      cite: ["ip-sit-ps", "ip-autolabel"],
      ref: "“Step 9: Auto-labeling and sensitive information types”; “Dangers”",
    },
    {
      part: "How", title: "G10: audit, insider risk, communication",
      body: [
        { steps: [
          { title: "On", text: "unified audit ingestion, read in Exchange Online PowerShell: Security & Compliance always reads False" },
          { title: "Retained", text: "the retention policies the evidence contract needs" },
          { title: "Routed", text: "to the log platform; GCC's Management Activity API is manage-gcc.office.com" },
          { title: "Found", text: "the synthetic label events, by search and in the log platform" },
          { title: "Chartered", text: "insider risk and communication compliance role groups hold only the register's people" },
        ] },
        { code: ["Get-AdminAuditLogConfig | Format-List UnifiedAuditLogIngestionEnabled"], label: "Validate (read-only), in Exchange Online PowerShell" },
      ],
      sources: "Sources: Guide, Step 10 and “Dangers”; Information Protection (the book), Ch 10; Learn, turn auditing on or off; audit log retention policies.",
      say: `Gate 10 is the floor everything else stands on: audit is on, retained, and routed to the log platform. One trap from Microsoft Learn: read the ingestion setting in Exchange Online PowerShell. In Security and Compliance it always reads false, so a check there fails, or gets fixed needlessly. Then the retention policies the evidence needs, each with its duration and priority. Then the synthetic test: a label applied and removed has to be found by search within the target time, and in the log platform. And where a charter is signed, the insider risk and communication compliance role groups hold only the people the register names. Auditing is never turned off to undo anything.`,
      detail: `Step 10 follows Book 20, Chapter 10 (audit is the floor; turn on, retain and test Purview Audit; the charter; insider risk and communication compliance under a charter); routing to the log platform is Security Operations & Telemetry, Chapter 04. Done when unified audit ingestion is on, the retention policies exist, the synthetic label events are found by search and in the log platform, and, where the charter is signed, the role groups hold only the people the register names. GCC: Audit (Standard) and (Premium) with 1- and 10-year retention available; audit search enhancements on the engineering backlog; Management Activity API endpoint manage-gcc.office.com. Validate: Connect-ExchangeOnline; Get-AdminAuditLogConfig (UnifiedAuditLogIngestionEnabled; always False in Security & Compliance PowerShell); Connect-IPPSSession; Get-UnifiedAuditLogRetentionPolicy sorted by Priority. Pass: True; each policy the decision record names present with its duration and priority. Search-UnifiedAuditLog for the pilot user over four hours with FileSensitivityLabelApplied, FileSensitivityLabelRemoved, SensitivityLabelApplied, SensitivityLabelRemoved; the same events in the log platform. Get-RoleGroupMember for the insider risk investigators group. Supports AU-2, AU-12, AU-6, AU-11, SI-4, AC-5, PM-12; OMB M-26-14 logging; M-22-09 audit of access to data; CISA BOD 25-01. KSIs: KSI-MLA-LET, KSI-MLA-OSM (the guide's requirements table). Evidence: audit-status.json, the retention export, the synthetic-event record, the role register and charter.`,
      cite: ["ip-audit-on", "ip-audit-retention"],
      ref: "“Step 10: Audit, insider risk and communication compliance”; “Dangers”",
    },
    {
      part: "How", title: "G11: AI data security",
      body: [
        { bullets: [
          "Microsoft 365 Copilot works in the **user's security context** and honors labels and their usage rights",
          "So the controls of **G2 to G10 are the AI controls**; Purview adds visibility and DLP for the Copilot location",
          "A DLP policy keeps the labels the decision record names **out of Copilot processing**",
          "Tests: a labeled file **cited but not summarized**; a synthetic sensitive value **refused** in a prompt",
        ], pt: 13.5 },
        { code: ["Search-UnifiedAuditLog ... -Operations CopilotInteraction -ResultSize 50", "Get-DlpCompliancePolicy -Identity 'B20-Copilot-Exclude-CUI-SP' | Format-List Name, Mode"], label: "Validate (read-only)" },
        { callout: "a change to the Copilot DLP policy takes up to four hours to reach Copilot: test after that.", label: "Wait: ", color: "amber", icon: "FaTriangleExclamation" },
      ],
      sources: "Sources: Guide, Step 11 and “Dangers”; Information Protection (the book), Ch 11; Learn, audit log activities (CopilotInteraction).",
      say: `Gate 11 is A I data security, and it builds on everything before it. Microsoft 365 Copilot works in the user's own security context and honors labels and their usage rights, so the controls of Gates 2 to 10 are the A I controls. Purview adds visibility into A I interactions, and D L P for the Copilot location, which keeps the labels the decision record names out of Copilot processing. The validate step finds the pilot user's Copilot interactions in the audit log, and checks that the exclusion policy is enabled. Then two tests: a labeled file is cited but not summarized, and a synthetic sensitive value is refused in a prompt. A policy change takes up to four hours to reach Copilot, so test after that.`,
      detail: `Step 11 follows Book 20, Chapter 11 (the AI data decisions; govern sensitive data in AI interactions); identities for AI agents are AI Identity Governance (Book 17). Done when Copilot interactions are audited, the labels the decision record names are excluded from Copilot processing by a DLP policy in Enable, and Chapter 11's tests pass. GCC: Purview's controls for Microsoft Copilot available; DSPM for AI sees only Microsoft Copilot and supported AI sites and can't create the "browse to URL" policy (interim: endpoint DLP and browser controls for unapproved AI sites); the DLP for Copilot location isn't its own row; web grounding off by default. Validate: Search-UnifiedAuditLog -Operations CopilotInteraction over the last day; Get-DlpCompliancePolicy -Identity "B20-Copilot-Exclude-CUI-SP" (Name, Mode). Pass: interactions from the pilot user appear; the policy is Enable; Chapter 11's tests pass; test after four hours. Gate owner: the platform owner; the policy owner approves the label exclusions. Supports AC-6, AC-4 and SI-4. KSI: none (the guide's requirements table). Evidence: the Copilot DLP export, the AI test record, the audit export, DSPM data risk assessments where available.`,
      cite: ["ip-copilot-audit"],
      ref: "“Step 11: AI data security”; “Dangers”",
    },
    {
      part: "How", title: "G12: operations and evidence",
      body: [
        { steps: [
          { title: "Monthly baseline", text: "nine exports under a read-only role, committed with their change ticket and SHA-256 values" },
          { title: "Drift run", text: "a policy back in test mode, rights widened, a label unpublished, the super user feature on, audit off, the Copilot policy changed" },
          { title: "Every difference", text: "has a change ticket, or it is drift" },
          { title: "Quarterly", text: "the synthetic tests filed; the metrics reported with their trend" },
        ] },
        { callout: "a label is never deleted to undo a change, and auditing is never turned off to undo anything.", label: "Two rules for every rollback: ", color: "red", icon: "FaTriangleExclamation" },
      ],
      sources: "Sources: Guide, Step 12 and “Dangers”; Information Protection (the book), Ch 12; Governance, Drift & Evidence, Ch 06.",
      say: `Gate 12 keeps it all true. Every month the configuration is exported as a dated baseline: nine files, from the labels to the audit status and the Rights Management configuration, each with its hash, run under a read-only role and committed with its change ticket. The drift run compares it with the last approved baseline. A policy back in test mode, rights widened, a label unpublished, the super user feature turned on, audit off, the Copilot policy changed: each difference needs a change ticket, or it's drift. Changes to auditing are themselves in the audit log. The synthetic tests are filed every quarter, and the metrics reported with their trend. And two rules for every rollback: never delete a label, and never turn auditing off.`,
      detail: `Step 12 follows Book 20, Chapter 12 (change control; the configuration baseline; drift detection; incident response for data events; the operating cadence); the drift engine is Governance, Drift & Evidence, Chapter 06. Done when the baseline export runs monthly under a read-only role and is committed with its change ticket, the drift run has no unexplained differences, the quarterly synthetic tests are filed, and the metrics are reported with their trend. Validate: Chapter 12's three export blocks into <evidence-folder>; labels.json, label-policies.json, autolabel-policies.json, autolabel-rules.json, dlp-policies.json, dlp-rules.json, irm-configuration.json, audit-status.json and aipservice-configuration.json present, non-empty, SHA-256 recorded; each drift-table row checked against the last approved export; Search-UnifiedAuditLog -Operations Set-AdminAuditLogConfig over 30 days, every result with a change ticket. Gate owner: the platform owner; the assessor samples the package. Rollback: each gate's is in its Book 20 chapter and the implementation checklist; auditing is never turned off to undo anything, and a label is never deleted. Supports CM-3, CA-7, IR-4, AU-6. KSIs: KSI-CMT-LMC, KSI-INR-RIR (the guide's requirements table). Evidence: the monthly exports, drift results, metrics history, exclusion register, closure-chain entries. The developer workbook's kit (examples/information-protection) runs these reads and the drift comparison; it writes nothing to the tenant.`,
      cite: ["ip-audit-on"],
      ref: "“Step 12: Operations and evidence”; “Dangers” (rollback)",
    },
    {
      part: "How", title: "Synthetic events, end to end",
      body: [
        { table: { head: ["Test (gate)", "Expected", "Where"], w: [4.6, 4.45, 3.1], rows: [
          ["Label applied and removed (G3, G10)", "FileSensitivityLabelApplied, …Removed", "Audit search; log platform"],
          ["Downgrade with justification (G3)", "The justification in the event", "Activity explorer; audit"],
          ["CUI file to a lower-labeled site (G4)", "Document sensitivity mismatch, and an email", "Audit search"],
          ["Super user recovery (G5)", "AddSuperUser, then removal", "Get-AipServiceAdminLog"],
          ["Encrypted message, external tester (G6)", "Arrives encrypted; the rule's hit", "Message trace"],
          ["Synthetic CUI sent out (G8)", "Blocked; a DLP alert", "ComplianceDLPExchange; alerts"],
          ["Sensitive value in a Copilot prompt (G11)", "Refused", "Audit search; activity explorer"],
        ] }, pt: 11 },
      ],
      sources: "Sources: Guide, “Synthetic events”; Information Protection (the book), Ch 12 (operating cadence).",
      say: `How does the agency show that the telemetry, the route and the response all work? With synthetic events, which the guide gathers into one list. A label applied and removed, found in audit search and in the log platform. A downgrade, with its justification. A C U I file uploaded to a lower-labeled site, which raises a sensitivity mismatch event and an email to the uploader and the owners. A super user recovery, visible in the Rights Management admin log, then removed. An encrypted message to an external tester. Synthetic C U I sent out, blocked, with a D L P alert. And a sensitive value in a Copilot prompt, refused. They run on the operating cadence, under a change record.`,
      detail: `Searchable synthetic events show the assessor that the telemetry, the route and the response work end to end: the minimum evidence for Book 20's part of closure-map row CM-14. Each is a Book 20 test; the guide gives the one list. Label applied and removed in Office for the web (G3, G10): FileSensitivityLabelApplied and FileSensitivityLabelRemoved; audit search, the log platform. Downgrade with justification (G3): the justification in the label event; activity explorer, audit search. CUI file uploaded to a lower-labeled site (G4): "Detected document sensitivity mismatch" and the email to the uploader and owners; audit search. Super user recovery (G5): AddSuperUser and SetSuperUserFeatureState in the admin log, then removal; Get-AipServiceAdminLog. Encrypted message to an external tester (G6): arrives encrypted; the rule's hit in message trace. Synthetic CUI sent outside the tenant (G8): blocked, a DLP alert; ComplianceDLPExchange in audit search, the DLP alerts queue. Synthetic sensitive value in a Copilot prompt (G11): refused; audit search, activity explorer. Run on Book 20, Chapter 12's operating cadence under a change record.`,
      cite: [],
      ref: "“Synthetic events”",
    },
    {
      part: "How", title: "Requirements, dangers and the unverified",
      body: [
        { table: { head: ["Danger", "Guard"], w: [5.0, 7.15], rows: [
          ["A label deleted to undo a change", "Unpublish or change it; never delete"],
          ["Encryption before recovery", "G5's recovery test before ring 2"],
          ["Audit status read in the wrong shell", "Exchange Online PowerShell"],
          ["A feature assumed in GCC", "Check the table at each reassessment; record a decision"],
        ] }, pt: 11.5 },
        { callout: "the super user feature, label integration, DLP simulation and the Copilot DLP location in GCC; a GCC value for Connect-AipService; tenant behavior: nothing was run in a tenant.", label: "Not yet verified: ", color: "amber", icon: "FaTriangleExclamation" },
      ],
      sources: "Sources: Guide, “Requirements and KSIs,” “Dangers,” “What couldn't be verified.” KSIs: FedRAMP 20x indicators for providers.",
      say: `Last, the requirements, the dangers and what couldn't be verified. Each gate supports controls, from risk assessment and marking to encryption, audit and change control, and the evidence the security officer keeps is listed gate by gate. The gates support those controls; the agency's assessor decides whether a control is satisfied. The biggest dangers: a label deleted to undo a change, encryption before recovery, audit status read in the wrong shell, and a feature assumed in G C C. And what couldn't be verified: four G C C features the planning page doesn't list on their own, a G C C value for the Rights Management connection, and tenant behavior itself, because nothing here was run in a tenant. The workbook and the learning path take it from here.`,
      detail: `Requirements and KSIs by gate (the guide's table): G1 RA-2, CM-12, PM-5(1), AC-6; 32 CFR Part 2002; M-22-09 (KSI-PIY-GIV, KSI-IAM-ELP). G2 AC-16, MP-3. G3 AC-16, MP-3, AT-2. G4 AC-3, AC-21. G5 SC-12, SC-13, SC-28, AC-5, AC-6 (KSI-SVC-SIN, KSI-SVC-ASM, KSI-IAM-JIT). G6 SC-8, SC-13, AC-4, AC-21; BOD 25-01 (KSI-SVC-SIN). G7 AC-3, SC-28 (KSI-SVC-SIN). G8 AC-4, MP-7, SI-4, IR-4; BOD 25-01 (KSI-MLA-RVL). G9 AC-16, CM-12; M-22-09. G10 AU-2, AU-12, AU-6, AU-11, SI-4, AC-5, PM-12; M-26-14; BOD 25-01 (KSI-MLA-LET, KSI-MLA-OSM). G11 AC-6, AC-4, SI-4. G12 CM-3, CA-7, IR-4, AU-6 (KSI-CMT-LMC, KSI-INR-RIR). Each KSI appears only beside a control it cites in Governance, Drift & Evidence, Appendix A. The gates support these controls; the agency's assessor decides; KSIs bind cloud service providers and the agency uses them as a vocabulary for its own evidence. Dangers also include: the super user feature left on; "Not available" read as zero; a policy turns itself on; user-defined permissions in SharePoint; label groups migration started casually; a container label's group settings changed after publication; a Copilot DLP change tested too soon. What couldn't be verified: the super user feature in GCC; EnableAIPIntegration in GCC; DLP simulation mode and the DLP for Copilot location in GCC; a GCC value for Connect-AipService; the SharePoint module in PowerShell 7; two rows the GCC page gives twice; the FedRAMP KSI mapping (carried from Book 20, Appendix A); tenant behavior.`,
      cite: ["ip-audit-on", "ip-autolabel"],
      ref: "“Requirements and KSIs”; “Dangers and how to avoid them”; “What couldn't be verified”",
    },
  ],
});
