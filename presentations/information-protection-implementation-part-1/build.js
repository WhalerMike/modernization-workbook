// Implementation guide — Information Protection with Microsoft Purview, IMPLEMENTATION SERIES, PART 1:
// orientation and Gates G1–G6 (classes and inventory, the label taxonomy, publication and defaults, container labels,
// Rights Management and recovery, message encryption). Part 2 is G7–G12, the synthetic events, requirements and dangers.
// The guide has been reviewed and approved (review-status: approved); the title slide says so. Laid out with
// ../_build/devwb.js in page mode: every fact comes from docs/books/guides/information-protection-implementation.md, and
// cite names are that guide's footnotes (Microsoft Learn, read November 11 and 24, 2026). The narration names sources by
// their originals and books by their titles. Not recorded yet: sources only (see README.md).
// Build (Git Bash): source /c/tmp/deckenv.sh && DATECODE="…" node presentations/information-protection-implementation-part-1/build.js
const G = "docs/books/guides/information-protection-implementation.md";
require("../_build/devwb.js")({
  workbook: "ip", pages: [G], dir: __dirname,
  base: "Information_Protection_Implementation_Part_1",
  series: "Companion guide: Information Protection, Part 1",
  title: "Information Protection, Part 1",
  deckTitle: "Information protection, Part 1: Gates 1 to 6",
  subtitle: "An implementation guide for Microsoft Purview in GCC: classes, labels, containers and encryption",
  map: "Why: a label isn't protection · What: GCC gaps, the gate order · Who: owners and shells · How: G1 to G6",
  slides: [
    {
      say: `Welcome. This is Part 1 of the narrated briefing for a companion guide in the Federal Modernization Workbook: Information Protection with Microsoft Purview. One thing first: the guide has been reviewed and approved. It builds the information protection that the book Information Protection designs, as twelve gates an operator runs in order, one per chapter of the book. Part 1 covers what Purview offers in G C C, the order of the gates, and Gates 1 to 6: the data classes, the labels, publication, containers, Rights Management and message encryption. Part 2 takes Gates 7 to 12. The facts come from Microsoft Learn, read in November 2026, and nothing here was run in a tenant. We'll go in four parts: why, what, who, and how.`,
      detail: `The guide builds Book 20's design (Information Protection) as twelve gates, one per chapter. Each gate: what done looks like, the Book 20 procedure to follow, a read-only Validate step from Microsoft Learn with its pass condition, the federal requirements and KSIs it supports, and the evidence. Review status: approved. The government-cloud table was read on Microsoft Learn on November 24, 2026, from the Purview GCC planning page (last updated August 24, 2026). Every command is one Book 20 already gives, checked on Learn on November 11, 2026. Audience: a civilian agency at FedRAMP Moderate in Microsoft 365 GCC. Nothing was run in a tenant; every command is unrun by the authors. Examples use the fictional contoso.example. The developer workbook Building Information Protection runs the same reads monthly through its kit, which writes nothing to the tenant.`,
      cite: [],
      ref: "Opening; “In this guide”; “How to read this guide”",
    },
    {
      part: "Why", title: "A published label isn't protected data",
      body: [
        { lead: "The label has to be on the content, its encryption has to open for the right people and stay shut for the rest, and the agency has to be able to show both." },
        { cards: [
          { title: "Information Protection", text: "The book owns the subject: each chapter's How section, the RACI, the evidence catalog and the metrics.", color: "navy" },
          { title: "This guide", text: "The order of the gates, GCC feature by feature, a read-only Validate step per gate, the requirements and KSIs.", color: "teal" },
          { title: "The kit", text: "Runs the same reads monthly, compares them with the plan, finds drift; writes nothing to the tenant.", color: "red" },
        ] },
      ],
      sources: "Sources: Guide, opening and “How to read this guide”; Information Protection (the book), Ch 12.",
      say: `Why a guide on top of a book? Because a published label isn't protected data. The label has to be on the content, its encryption has to open for the right people and stay shut for everyone else, and the agency has to be able to show both. The book Information Protection owns the subject: each chapter has its own how-to, and its last chapter holds the RACI, the evidence catalog and the metrics. This guide doesn't repeat them. It adds the order of the gates, one place that says what Purview offers in G C C, a read-only validate step for every gate with the result that passes, and the requirements each gate supports. The developer workbook's kit runs the same reads every month, and writes nothing to the tenant.`,
      detail: `Book 20 owns the subject. Each chapter carries a How section with prerequisites, pilot, audit phase, enforcement, rollback, exclusions, telemetry, evidence and day-two ownership, and Chapter 12 holds the implementation checklist, the RACI, the evidence catalog and the metrics. This guide adds the order of the gates and what each needs first, the GCC availability table, a read-only Validate step per gate with its pass condition, the federal requirements and FedRAMP KSIs each gate supports, and the synthetic events. The federal CUI framework, the label taxonomy as code and the first DLP baseline are in Security Operations & Telemetry, Chapter 09. Every Validate step reads; the changes are Book 20's, run under a change record with that chapter's rollback. The pass conditions are risk-based recommended. The kit examples/information-protection runs the reads monthly, compares them with the agency's plan, finds drift and keeps the evidence; it writes nothing to the tenant.`,
      cite: [],
      ref: "Opening; “How to read this guide”",
    },
    {
      part: "What", title: "What Purview doesn't offer in GCC yet",
      body: [
        { table: { head: ["Not available in GCC", "Interim path"], w: [4.9, 7.25], rows: [
          ["Default label for a SharePoint library", "Site owners label existing files; a service-side auto-labeling policy catches new ones"],
          ["Authentication context through site labels", "The container label's unmanaged-device setting with its Conditional Access policy"],
          ["Teams data in content explorer", "Inventory where Teams files live; DLP for Teams matches in activity explorer"],
          ["Client-side auto-labeling on Office mobile", "Service-side auto-labeling and DLP once content is saved"],
          ["Communication Compliance retention per policy", "The product default, recorded as a known limit"],
          ["DSPM for AI beyond Microsoft Copilot; \"browse to URL\"", "Endpoint DLP and browser controls for unapproved AI sites"],
        ] }, pt: 11.5 },
        { callout: "each gap gets a decision record naming its compensating control; none is a failed control. Read the page again at each reassessment.", label: "Rule: ", color: "teal" },
      ],
      sources: "Sources: Guide, “GCC availability by feature”; Learn, Plan for Microsoft Purview in GCC (read Nov 24, 2026).",
      say: `What does Purview offer in G C C? Microsoft Learn's G C C planning page, read in late November 2026, lists most of what the design needs as available. Six features aren't: the default label for a SharePoint library, authentication context through site labels, Teams data in content explorer, client-side auto-labeling on Office mobile apps, a retention period per communication compliance policy, and AI data security beyond Microsoft Copilot. Each gets a decision record that names its compensating control, and none counts as a failed control. A few more aren't listed at all, so the guide says not yet specified. That doesn't mean available. Microsoft says the status is subject to change, so read the page again at every reassessment.`,
      detail: `Read on Microsoft Learn on November 24, 2026, from "Plan for Microsoft Purview compliance and risk management solutions – GCC deployments," Step 4, last updated August 24, 2026. "Not yet specified" means the page doesn't list the feature. In development: SharePoint library default label; "default label policies to ensure documents being edited"; Teams data in content explorer; named entity SITs; new Exchange auto-labeling conditions; several insider risk templates. On engineering backlog: authentication context through site labels; mobile client-side auto-labeling; audit search enhancements; Communication Compliance retention period. DSPM for AI: available, but only Microsoft Copilot and supported AI sites, and no "browse to URL" policy. Not yet specified: the super user feature, EnableAIPIntegration (the features that depend on it are listed Available), DLP simulation mode. Interim paths: Book 20, Chapters 07, 04, 01, 09, 10 and 11; the Teams and mobile ones are risk-based recommended. Licensing: many features need an E5- or G5-level plan or an add-on; a missing license is a licensing decision, recorded the same way.`,
      cite: ["ip-gcc"],
      ref: "“GCC availability by feature”",
    },
    {
      part: "What", title: "Twelve gates, and three that come early",
      body: [
        { table: { head: ["Gate", "Done when", "Gate", "Done when"], w: [2.7, 3.4, 2.7, 3.35], rows: [
          ["G1 Classes", "Owner and decision record per class; dated inventory", "G7 SharePoint", "Label integration, co-authoring on"],
          ["G2 Taxonomy", "The label export matches the design", "G8 DLP", "Each outcome's policy, simulation to enforcement"],
          ["G3 Publication", "Rings, justified defaults, mandatory", "G9 Auto-labeling", "Tested types; simulation, then labeling"],
          ["G4 Containers", "Every CUI site carries its label", "G10 Audit", "On, retained, routed; charters"],
          ["G5 Rights Mgmt", "Super user off; recovery tested", "G11 AI", "Copilot audited; named labels excluded"],
          ["G6 Mail", "Approved scenarios encrypt", "G12 Operations", "Monthly baseline and drift run"],
        ] }, pt: 11 },
        { callout: "G10's audit check in week one; G5's recovery rehearsal before encrypting labels pass ring 1; G7's label integration before G9 scans.", label: "Early: ", color: "amber", icon: "FaTriangleExclamation" },
      ],
      sources: "Sources: Guide, “The order of the gates” and “The reference architecture.”",
      say: `Here are the twelve gates, one per chapter of the book. The first six build the classes, the labels, their publication, the container labels, Rights Management and message encryption. The last six make the protection work in SharePoint and OneDrive, then D L P, auto-labeling, audit, A I, and operations. The numbering follows the book, but three steps come early. Confirm that auditing is on in week one, because every later check searches the audit log. Rehearse Rights Management recovery before an encrypting label goes past the pilot ring, so nothing is encrypted that the agency can't recover. And turn on SharePoint's label integration before auto-labeling scans, because the services can't read encrypted files until it's on.`,
      detail: `The order of the gates and their dependencies: G2 needs G1; G3 needs G2; G4 needs G3's container labels; G6 needs G5; G8 and G9 need G3; G11 needs G3, G8 and G10; G12 runs once the others have their first evidence. Three steps come early: G10's first step (confirm auditing is on) in week one; G5's activation check and recovery rehearsal before G3 publishes an encrypting label beyond ring 1; G7's label integration before G9 scans SharePoint and OneDrive. Reference architecture (Book 20, Chapter 02): six planes, decisions, identity, policy, protection, data and monitoring. G1 is the decisions plane; G2 to G4 and G8 to G11 configure the policy plane; G5 to G7 make the protection plane work; G10 and G12 run the monitoring plane. Once a labeled file or message leaves the tenant, only the rights the label carries protect it. Closure-map rows: CM-12 is G2 to G4; CM-13 is G5 and G6; Book 20's part of CM-14 is G10 and G12.`,
      cite: [],
      ref: "“The order of the gates”; “The reference architecture”; “Assessment mapping”",
    },
    {
      part: "Who", title: "Gate owners, roles and the shells",
      body: [
        { table: { head: ["Shell", "Connect in GCC", "PowerShell"], w: [3.4, 5.15, 3.6], rows: [
          ["Security & Compliance", "Connect-IPPSSession: no extra parameters", "7.6+ for module 3.10; 5.1 too"],
          ["Exchange Online", "Connect-ExchangeOnline", "As above"],
          ["Rights Management", "Connect-AipService, default environment", "7.4+ with AIPService 3.1; 5.1"],
          ["SharePoint Online", "Connect-SPOService to the admin URL", "In 7 only via -UseWindowsPowerShell"],
        ] }, pt: 11.5 },
        { callout: "read roles through PIM; in GCC, Purview role groups take individual users, not security groups, so the program keeps a role register. The platform owner owns most gates; each class's policy owner approves.", label: "Who: ", color: "teal" },
      ],
      sources: "Sources: Guide, “Prerequisites” and each gate's owner; Learn, Security & Compliance and Exchange Online modules, AIPService, SharePoint shell.",
      say: `Who runs the gates? The platform owner owns most of them. Each data class's policy owner approves its labels, its recoveries and its auto-labeling, and site owners and the security monitor join where their gate needs them. Every reader holds a read role through privileged identity management. One G C C detail from Microsoft Learn: adding security groups to Purview role groups is supported only in commercial organizations, so in G C C the program assigns individual users and keeps a role register. And four shells. Security and Compliance and Exchange Online need no extra parameters in G C C. The Rights Management module uses its default environment. And the SharePoint shell runs in PowerShell 7 only by handing off to Windows PowerShell 5.1.`,
      detail: `Gate owners: G1 the policy owner for the classes, with the platform owner for the inventory; G2 the platform owner, with each class's policy owner; G3 and G6 the platform owner; G4 the platform owner, with the site owners; G5 the platform owner, the policy owner approving each recovery. The RACI is Book 20, Chapter 12's. Roles through PIM (Access & Privilege): Compliance Administrator or the narrower Purview role groups each chapter names; View-Only Audit Logs or Audit Logs for audit search; Global Reader or the Rights Management roles Connect-AipService accepts; SharePoint Administrator for SharePoint reads. Learn: adding security groups to Purview role groups is supported only in commercial organizations, so GCC assigns individual users (Book 20, Chapter 10's role separation). Shells: Connect-IPPSSession and Connect-ExchangeOnline need no extra parameters in Microsoft 365 GCC; module 3.10.0 and later need PowerShell 7.6.0 or later, all versions supported in Windows PowerShell 5.1. AIPService: Windows PowerShell 5.1, or PowerShell 7.4 and later with AIPService 3.1.0.0 or later; Learn lists no GCC-specific environment value, so the default is used. SharePoint Online Management Shell: in PowerShell 7 only by importing with -UseWindowsPowerShell. Decisions first: the class register, a decision record per control, the RACI, the ring groups (0 platform team in a test tenant, 1 pilot, 2 early adopters, 3 everyone in scope) and the exclusion register.`,
      cite: ["ip-audit-bp", "ip-connect-scc", "ip-exo-module", "ip-aip-install", "ip-spo-shell"],
      ref: "“Prerequisites”; each gate's Validate step (gate owner)",
    },
    {
      part: "How", title: "G1: classes, decisions and the inventory",
      body: [
        { steps: [
          { title: "Classes", text: "the class register: every class with its authority, owner and handling rule" },
          { title: "Decisions", text: "a decision record per control, from the book's template" },
          { title: "Inventory", text: "a dated count, per class, of where its content is today" },
        ] },
        { code: ["Get-DlpSensitiveInformationType | Select-Object Name, Id, Publisher", "Export-ContentExplorerData -TagType SensitiveInformationType -TagName '<type>' -Workload SharePoint"], label: "Validate (read-only)" },
        { callout: "content explorer needs its own two viewer roles; Teams data in content explorer is in development in GCC.", label: "GCC: ", color: "amber" },
      ],
      sources: "Sources: Guide, Step 1; Information Protection (the book), Ch 01; Learn, content explorer; Export-ContentExplorerData.",
      say: `Gate 1 is decisions before configuration. The agency decides its data classes, who owns each one, and the federal decisions that bind them, then finds where that data already lives. It's done when the class register lists every class with its authority, owner and handling rule; each control has a decision record; and a dated inventory shows, per class, where its content is today. The validate step reads the tenant's sensitive information type catalog, and counts each class's content one type and workload at a time. It passes when every type the register names is in the catalog, and a count comes back for each. In G C C, content explorer is available, but Teams data in it is still in development.`,
      detail: `Step 1 follows Book 20, Chapter 01 (classes, the federal overlay decisions, the inventory); the CUI framework is Security Operations & Telemetry, Chapter 09. Done when: the class register lists every class with authority, owner and handling rule; each Book 20 control has a decision record; a dated inventory shows per class which SITs find it and where it is. GCC: content explorer and activity explorer available; Teams data in content explorer in development (interim path: inventory the SharePoint and OneDrive locations that hold Teams files, read DLP for Teams matches in activity explorer). Content explorer needs the Content Explorer List viewer and Content viewer roles. Validate: Connect-IPPSSession; Get-DlpSensitiveInformationType to sit-catalog.csv; Export-ContentExplorerData one SIT and workload at a time (TotalCount, MorePagesAvailable), the full export with Chapter 01's paging loop. Pass: every type the register's Detection column names is in the file; a count returns for each type and workload. Supports RA-2, CM-12, PM-5(1), AC-6; 32 CFR Part 2002; OMB M-22-09 data categorization. KSIs: KSI-PIY-GIV, KSI-IAM-ELP. Evidence: class register, decision records, SIT catalog and inventory export.`,
      cite: ["ip-content-explorer", "ip-export-ce"],
      ref: "“Step 1: Classes, decisions and inventory”",
    },
    {
      part: "How", title: "G2: the label taxonomy",
      body: [
        { bullets: [
          "The classes become a **small set of labels** with content markings and encryption rights",
          "Rights go only to **mail-enabled groups, Microsoft 365 groups** or the tenant's domain",
          "Built in a **test tenant** first, then production, from the design table",
          "The move to **label groups** is irreversible and isn't listed for GCC: not without a decision record",
        ], pt: 14 },
        { code: ["Get-Label | Sort-Object Priority | Format-Table Priority, Name, DisplayName, ContentType, ParentId"], label: "Validate (read-only)" },
        { callout: "one row per label in the design table, in its priority order, and no label the design doesn't have; then the manual test, member and non-member.", label: "Pass: ", color: "teal" },
      ],
      sources: "Sources: Guide, Step 2; Information Protection (the book), Ch 02; Security Operations & Telemetry, Ch 09; Learn, Get-Label.",
      say: `Gate 2 turns the classes into a small set of sensitivity labels, each with its content marking and its encryption rights. Rights go only to mail-enabled groups, Microsoft 365 groups or the tenant's own domain. The labels are built in a test tenant first, then production, from the book's design table. One caution: the move to label groups, the modern label scheme, is irreversible and isn't listed for G C C, so the program doesn't start it without a decision record. The validate step exports the labels in priority order. It passes when there's one row per label in the design, in the design's order, and nothing extra. Then a manual test: apply the label, see the header, open it as a member, and be refused as a non-member.`,
      detail: `Step 2 follows Book 20, Chapter 02 (the taxonomy, encryption settings, building it in a test tenant); the New-Label syntax with the four corrections to earlier scripts is Security Operations & Telemetry, Chapter 09. Done when every label in the design table exists in test and then production with its scopes, header marking and encryption rights, and rights go only to mail-enabled groups, Microsoft 365 groups or the tenant's domain. GCC: manual and mandatory labels available; label groups (the modern label scheme) not listed for GCC and irreversible, so not started without a decision record. Validate: Get-Label sorted by Priority (Security & Compliance PowerShell only); Get-Label | ConvertTo-Json -Depth 10 to labels.json. Pass: one row per label, in the table's priority order, nothing extra; Chapter 02's manual test with expected and observed results recorded. Gate owner: the platform owner with each class's policy owner. Supports AC-16 and MP-3; 32 CFR Part 2002 marking. KSI: none (the guide's requirements table). Evidence: the design table, labels.json from test and production, the manual test record.`,
      cite: ["ip-get-label"],
      ref: "“Step 2: The label taxonomy”",
    },
    {
      part: "How", title: "G3: publication and defaults",
      body: [
        { steps: [
          { title: "Rings", text: "label policies reach a pilot first, then each ring, in the publishing table's order" },
          { title: "Defaults", text: "for documents, email, meetings, groups and sites, each with its reason" },
          { title: "Mandatory", text: "mandatory labeling, with one approved exclusion group" },
          { title: "Sample", text: "default applied, upgrade, downgrade with a justification: each in the audit log" },
        ] },
        { code: ["Get-LabelPolicy | Sort-Object Priority | Format-Table Name, Priority", "Search-UnifiedAuditLog -UserIds '<pilot-user-upn>' -RecordType SensitivityLabelAction ..."], label: "Validate (read-only)" },
      ],
      sources: "Sources: Guide, Step 3; Information Protection (the book), Ch 02–03; Learn, sensitivity labels and their policies; Set-LabelPolicy.",
      say: `Gate 3 publishes the labels. Label policies reach a pilot ring first, then each ring in turn, in the order of the book's publishing table. Each default, for documents, email, meetings, and groups and sites, has its reason, and labeling is mandatory for everyone in scope except one approved exclusion group. The validate step exports the label policies and their settings, and passes when each one's labels, scope, exclusion group, default and mandatory settings match the design, in order. Then the labeled sample: apply the default, upgrade, and downgrade with a justification. The audit log should show an event for each step. In G C C, the SharePoint library default and the editing default are still in development.`,
      detail: `Step 3 follows Book 20, Chapter 03 (defaults the agency can justify; enforcement). Done when the label policies of Chapter 02's publishing table exist in order, the production policy covers everyone in scope except the approved exclusion group, defaults and mandatory labeling are set, and the labeled sample passes. GCC: label policies, defaults and mandatory labeling available; the SharePoint library default label and "default label policies to ensure documents being edited" in development; Power BI defaults not listed for GCC. Validate: Get-LabelPolicy sorted by Priority; Name, Priority, Labels, ExchangeLocation, ExchangeLocationException, Settings to label-policies.json. Pass: each policy's labels, scope, exclusion group and Settings match the design, in order. After Chapter 03's labeled-sample test, Search-UnifiedAuditLog -RecordType SensitivityLabelAction for the pilot user over the last day. Pass: an event for each step (default applied, upgrade, downgrade with justification). Gate owner: the platform owner. Supports AC-16, MP-3, and AT-2 through the label menu's help link. KSI: none (the guide's requirements table). Evidence: label-policies.json, the labeled sample and its audit export, the exclusion group's membership.`,
      cite: ["ip-labelpolicy"],
      ref: "“Step 3: Publication and defaults”",
    },
    {
      part: "How", title: "G4: labels on teams, groups and sites",
      body: [
        { cols: [[{ bullets: [
          "A container label sets **privacy, guests, sharing** and **unmanaged-device** access",
          "The **files inside don't inherit** it",
          "New teams and sites **require** a label",
          "Change a published label's group settings? **Create a new label** instead",
        ], label: "The design", color: "navy", pt: 13 }], [{ bullets: [
          "Export the three container labels' settings",
          "**Get-SPOSite**: every site's label, sharing and Conditional Access policy",
          "Every CUI site has its label; unlabeled sites are **in a register**",
          "The book's **five tests** pass",
        ], label: "Validate", color: "teal", pt: 13 }]] },
        { callout: "authentication context through site labels is on the engineering backlog; use the unmanaged-device setting with its Conditional Access policy.", label: "GCC: ", color: "amber" },
      ],
      sources: "Sources: Guide, Step 4 and “Dangers”; Information Protection (the book), Ch 04; Learn, SharePoint Online Management Shell.",
      say: `Gate 4 labels the containers: teams, Microsoft 365 groups and SharePoint sites. A container label sets the container's privacy, guest access, sharing and unmanaged-device access, but the files inside don't inherit it. Every C U I team and site gets the label its class needs, and new ones require a label. One danger: change a published container label's group settings and the change doesn't reach groups that already carry it, so create a new label instead. The validate step exports the container labels, and lists every site with its label, its sharing and its Conditional Access policy. It passes when every C U I site has its label and every unlabeled site is in the register. In G C C, authentication context through site labels is still on the backlog.`,
      detail: `Step 4 follows Book 20, Chapter 04 (container classes and their settings; prerequisites: group label support in Entra ID and the label sync; enforcement). Done when every CUI-bearing team and site carries its class's container label, new teams and sites require a label, and the guest, sharing and unmanaged-device tests pass. GCC: container labels available; authentication context through labels on the engineering backlog (interim path: the container label's unmanaged-device setting with its app-enforced restrictions Conditional Access policy). Validate: Get-Label for 'Internal site', 'CUI site', 'CUI Specified site' to container-labels.json; Connect-SPOService then Get-SPOSite -Limit All with Url, Template, Owner, SharingCapability, SensitivityLabel, ConditionalAccessPolicy to sites.csv. Pass: every CUI-bearing site in the inventory has its label; every site without one is in the unlabeled-sites register; Chapter 04's five tests pass. Danger: a container label's group settings changed after publication isn't applied to groups that already carry it; create a new label (Security Operations & Telemetry, Chapter 09). Gate owner: the platform owner, with the site owners. Supports AC-3 and AC-21. KSI: none (the guide's requirements table). Evidence: the container label export, the site list, the test record.`,
      cite: ["ip-spo-shell"],
      ref: "“Step 4: Container labels”; “Dangers”",
    },
    {
      part: "How", title: "G5: Rights Management and recovery",
      body: [
        { steps: [
          { title: "Activate", text: "the Rights Management service, with an onboarding control that matches the ring" },
          { title: "Off at rest", text: "the super user feature off, and no standing super users" },
          { title: "Recover just in time", text: "turned on only through the PIM-gated procedure; the policy owner approves each recovery" },
          { title: "Test", text: "the decryption-continuity test after rings 1 and 3, then quarterly, ending with the feature off" },
        ] },
        { code: ["Get-AipService", "Get-AipServiceSuperUserFeature", "Get-AipServiceSuperUser"], label: "Validate (read-only)" },
        { callout: "the super user feature isn't listed on the GCC page: confirm it in the test tenant before recovery depends on it.", label: "GCC: ", color: "amber", icon: "FaTriangleExclamation" },
      ],
      sources: "Sources: Guide, Step 5 and “Dangers”; Information Protection (the book), Ch 05; Learn, Rights Management super users; Get-AipServiceConfiguration.",
      say: `Gate 5 is the one that keeps encryption from becoming a loss. The Rights Management service encrypts labeled content and mail. It's activated deliberately, with an onboarding control that matches the ring. And the agency keeps a just-in-time way to recover encrypted content when its owner is gone. The super user feature, which can decrypt everything, stays off at rest, with no standing super users. It's turned on only through a privileged identity management procedure, the policy owner approves each recovery, and it ends off again. The validate step passes when the service is enabled, the feature is disabled, and no super users are listed. One G C C caution: the feature isn't on the G C C page, so confirm it in the test tenant first.`,
      detail: `Step 5 follows Book 20, Chapter 05 (decide activation, onboarding and recovery; activate and stage; recover through a super user, just in time); the tenant key choice is Security Operations & Telemetry, Chapter 09. Done when the service is active, the onboarding control matches the ring, the super user feature is off with no standing super users, and the decryption-continuity test including recovery passes. GCC: the Rights Management service, BYOK and Double Key Encryption available; the super user feature not listed on the GCC page: confirm in the test tenant and record the result in the decision record. Validate (AIPService): Connect-AipService; Get-AipService; Get-AipServiceOnboardingControlPolicy; Get-AipServiceSuperUserFeature; Get-AipServiceSuperUser. Pass: Enabled; onboarding control matches the ring; super user feature Disabled; no super users. Chapter 05's six-step decryption-continuity test after rings 1 and 3, then quarterly, ending with the feature off. Dangers: encryption before recovery (G5's test before encrypting labels go past ring 1); the super user feature left on (off at rest; on only through the PIM-gated procedure; drift alerts on it). Supports SC-12, SC-13, SC-28, AC-5, AC-6. KSIs: KSI-SVC-SIN, KSI-SVC-ASM, KSI-IAM-JIT. Evidence: aipservice-configuration.json, the PIM activation history, the decryption-continuity test record.`,
      cite: ["ip-aip-su"],
      ref: "“Step 5: Rights Management and recovery”; “Dangers”",
    },
    {
      part: "How", title: "G6: message encryption",
      body: [
        { bullets: [
          "Mail leaving the agency is encrypted by a **label the sender chooses**, or a **mail flow rule** for each approved scenario",
          "Branding, **one-time passcodes** and the sign-in options the agency chose",
          "Message Encryption, Advanced Message Encryption and revocation: **available in GCC**",
        ], pt: 14 },
        { code: ["Get-IRMConfiguration | Format-List AzureRMSLicensingEnabled, SimplifiedClientAccessEnabled", "Test-IRMConfiguration -Sender <test-sender>@contoso.example -Recipient <test-recipient>@contoso.example", "Get-TransportRule | Format-Table Name, State, Mode, Priority"], label: "Validate (read-only)" },
        { callout: "AzureRMSLicensingEnabled True; OVERALL RESULT: PASS; each scenario's rule Enabled and in Enforce; an external recipient opens the test.", label: "Pass: ", color: "teal" },
      ],
      sources: "Sources: Guide, Step 6; Information Protection (the book), Ch 06; Learn, Set up Message Encryption; Plan for Microsoft Purview in GCC.",
      say: `Gate 6 encrypts mail. Mail that leaves the agency is encrypted either by a label the sender chooses, or by a mail flow rule for each scenario the agency approved, with its branding, one-time passcodes and sign-in options. In G C C, Message Encryption, Advanced Message Encryption and revocation are all available. The validate step reads the configuration, runs Microsoft's own end-to-end test from one test mailbox to another, and lists the transport rules. It passes when Rights Management licensing is on, the test's overall result is pass, and each approved scenario's rule is enabled and enforcing for its ring. Then the encrypted test with an external recipient, after each ring and every quarter. That's the end of Part 1. Part 2 takes Gates 7 to 12.`,
      detail: `Step 6 follows Book 20, Chapter 06 (the approved message scenarios; verify, brand and stage). Done when Test-IRMConfiguration passes, each approved scenario has its rule enforced for its scope, and the encrypted test passes with an external recipient. GCC: Message Encryption, Advanced Message Encryption and revocation available; mail flow rules available in Exchange Online for GCC. Validate (Exchange Online PowerShell): Connect-ExchangeOnline; Get-IRMConfiguration (AzureRMSLicensingEnabled, SimplifiedClientAccessEnabled, DecryptAttachmentForEncryptOnly, LicensingLocation); Test-IRMConfiguration from a test sender to a test recipient; Get-TransportRule (Name, State, Mode, Priority). Pass: AzureRMSLicensingEnabled True; OVERALL RESULT: PASS; each approved scenario's rule Enabled and in Enforce mode for its ring. Chapter 06's six-step encrypted test after each ring and quarterly. Gate owner: the platform owner. Supports SC-8, SC-13, AC-4, AC-21; CISA BOD 25-01 for the Exchange settings the SCuBA baselines assess. KSI: KSI-SVC-SIN. Evidence: irm-configuration.json, the transport rule and OME configuration export, the encrypted test record and its message trace. Part 1's gates support, and the assessor decides; KSIs are FedRAMP 20x indicators for cloud service providers that the agency lines its evidence up with. Part 2: G7 to G12, the synthetic events, requirements, dangers and what couldn't be verified.`,
      cite: ["ip-ome-setup", "ip-gcc"],
      ref: "“Step 6: Message encryption”",
    },
  ],
});
