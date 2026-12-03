// Building Information Protection — the story deck: one tax label, followed through every chapter.
// Teaches the whole developer workbook (docs/project-plans/developer-workbooks/information-protection/) through one case
// from the kit's own fictional fixtures (examples/information-protection/tests/fixtures): the specified-CUI tax class
// CUI-SP-TAX and its label CUI//SP-TAX in the contoso.example tenant. The class register (inputs/class-register.csv)
// gives the class its owner, label and types; the plan (inputs/protection-plan.json) encrypts the label for the
// fti-holders group and publishes it in B20-Labels-CUI-SP; the November 24, 2026 snapshot (snapshots/2026-11-24) adds
// j.doe@contoso.example to its rights and turns the super user feature on; the October 24 snapshot is the approved
// baseline the drift run compares with. Nine scenes in chapter order, each with a story slide, a "Try it" slide showing
// the chapter's real Lab 1 output (data/kit-captures/ip/), and, for scenes 1 to 8, a one-question check whose answer
// opens the next slide's narration. Chapter 09's Lab 1 runs stand-ins: its scene shows the settings template and the
// runbook's tests, as the chapter does. Tying the fixture items into one case is the deck's own framing (design
// guidance), said on the slides. Laid out with ../_build/devwb.js in page mode; cite names are the nine chapters'
// footnotes (prefixes ip01- to ip09-). No new facts.
// Build (Git Bash): source /c/tmp/deckenv.sh && DATECODE="…" node presentations/ip-story-one-tax-label/build.js
const D = "docs/project-plans/developer-workbooks/information-protection/";
require("../_build/devwb.js")({
  workbook: "ip", dir: __dirname,
  pages: [D + "01-access-and-the-read-path.md", D + "02-the-baseline-export.md", D + "03-the-data-inventory.md",
    D + "04-labels-policies-and-containers.md", D + "05-rights-management-and-message-encryption.md",
    D + "06-dlp-and-auto-labeling.md", D + "07-audit-and-the-synthetic-events.md",
    D + "08-drift-metrics-and-the-monthly-evidence-run.md", D + "09-deploying-to-test-and-production.md"],
  base: "IP_Story_One_Tax_Label",
  series: "Building Information Protection — One Tax Label",
  title: "One Tax Label, Every Check",
  deckTitle: "One Tax Label, Every Check",
  subtitle: "Building Information Protection — one fictional label, followed through every chapter",
  map: "Who reads · the export · the tax class · rights grow by one · decrypt everything · stages · the late event · drift and evidence · test, then production",
  slides: [
    {
      say: `Welcome to the story deck for Building Information Protection. Instead of nine chapters one at a time, we'll follow one fictional label through all of them: the C U I specified tax label, in the contoso dot example tenant, from the class register to the November monthly evidence run. Every value comes from the kit's own test fixtures, and every output on a slide is what the kit really printed. Tying those fixture items into one case is this deck's own framing, a design aid, not something the chapters claim. The workbook has been reviewed and approved. The code is illustrative: tested against fictional fixtures, and not run against a production tenant.`,
      detail: `The case: in examples/information-protection/tests/fixtures, inputs/class-register.csv has the class CUI-SP-TAX (owner: CUI program manager; label CUI//SP-TAX; types U.S. Individual Taxpayer Identification Number (ITIN) and Federal Tax Account Number). inputs/protection-plan.json encrypts CUI//SP-TAX (priority 4, header CUI//SP-TAX, rights to fti-holders@contoso.example) and publishes it in B20-Labels-CUI-SP, scoped to fti-holders@contoso.example. The October 24, 2026 snapshot is the approved baseline; the November 24, 2026 snapshot adds j.doe@contoso.example to the label's rights (the label's Name there is CUI-SP-TAX, its display name CUI//SP-TAX) and turns the super user feature on. The plan also names FMP-DLP-Endpoint-CUI-SP-v1 and B20-Copilot-Exclude-CUI-SP. Chapters 01–09; each chapter's review-status is approved.`,
      cite: [],
      ref: "the workbook index; the nine chapters",
    },
    {
      part: "Why", title: "A label is a promise about who can open it",
      body: [
        { lead: "When a label's rights quietly grow by one person, the label still says the same thing on the screen. Nine scenes, one label:" },
        { steps: [
          { title: "Scenes 1–2", text: "prove who reads, and that the export came from the right tenant" },
          { title: "Scene 3", text: "the tax class: an owner, a label, and one type the tenant doesn't have" },
          { title: "Scenes 4–5", text: "the label's rights grow by one person; a super user can decrypt everything" },
          { title: "Scenes 6–7", text: "policies held to their stage; a label removal that shows up late in audit" },
          { title: "Scenes 8–9", text: "drift with no ticket, the month's evidence, then test before production" },
        ] },
      ],
      sources: "Sources: Building Information Protection, index and Chapters 01–09; Chapter 04's opening line; the kit's fixtures.",
      say: `Why follow one label? Chapter four puts it this way: a label is a promise about who can open the content, and when the rights quietly grow by one person, the label still says the same thing on the screen. The kit never writes to Purview. It reads, compares with the agency's plan, and keeps evidence. Here's the route. Scenes one and two prove who reads and which tenant answered. Scene three checks the tax class itself. Scenes four and five find who can really open the files. Scenes six and seven hold policies to their stage and test the audit log. Scene eight compares two months, and scene nine deploys the kit, test before production.`,
      detail: `The kit reads the configuration that decides protection (labels and their rights, label policies, DLP and auto-labeling modes, Rights Management and mail settings, audit, role groups) and writes nothing to the tenant (workbook index). Scenes: 1 Chapter 01; 2 Chapter 02; 3 Chapter 03; 4 Chapter 04; 5 Chapter 05; 6 Chapter 06; 7 Chapter 07; 8 Chapter 08; 9 Chapter 09.`,
      cite: [],
      ref: "the workbook index; Chapter 04, opening",
    },
    {
      part: "Why", title: "The case: CUI//SP-TAX in the kit's fixtures",
      body: [
        { table: { head: ["Fixture", "What it says about the tax label"], w: [3.6, 8.55], rows: [
          ["Class register", "Class CUI-SP-TAX: owner CUI program manager; label CUI//SP-TAX; types ITIN and Federal Tax Account Number"],
          ["Protection plan", "Encrypted; header CUI//SP-TAX; rights to fti-holders@contoso.example; published by B20-Labels-CUI-SP"],
          ["Plan, DLP", "FMP-DLP-Endpoint-CUI-SP-v1 to enforce; B20-Copilot-Exclude-CUI-SP in simulation"],
          ["Snapshot, Oct 24", "The last approved export: the baseline"],
          ["Snapshot, Nov 24", "This month's export: what the checks read"],
        ] }, pt: 12.5 },
        { callout: "the fixtures are separate test data; following one label through them is this deck's framing, not a claim the chapters make.", label: "Design guidance: ", color: "amber", icon: "FaTriangleExclamation" },
      ],
      sources: "Sources: the kit's fixtures: inputs/class-register.csv, inputs/protection-plan.json, snapshots/2026-10-24 and 2026-11-24 (fictional).",
      say: `Here's the case. In the kit's class register, the class C U I S P TAX is owned by the C U I program manager, labeled C U I S P TAX, and found by two types: the I T I N, and a Federal Tax Account Number. The protection plan encrypts the label, marks it with a header, and gives rights to one group, the F T I holders, through its own label policy. The plan also names an endpoint D L P policy and a Copilot exclusion policy for the specified class. Two exports frame the month: October twenty-fourth, the last approved one, and November twenty-fourth. One caution: the fixtures are separate test data. Following one label through them is this deck's framing.`,
      detail: `inputs/class-register.csv: "CUI-SP-TAX","CUI program manager","CUI//SP-TAX","U.S. Individual Taxpayer Identification Number (ITIN); Federal Tax Account Number". inputs/protection-plan.json: { name: "CUI//SP-TAX", priority 4, encryption true, header "CUI//SP-TAX", rightsTo ["fti-holders@contoso.example"] }; labelPolicies B20-Labels-CUI-SP, scope fti-holders@contoso.example, labels [CUI//SP-TAX]; dlpPolicies FMP-DLP-Endpoint-CUI-SP-v1 (enforce), B20-Copilot-Exclude-CUI-SP (simulation, also in copilotPolicies). Drift compares snapshots/2026-10-24 (the approved baseline) with snapshots/2026-11-24.`,
      cite: [],
      ref: "the kit's fixtures; Chapters 03, 04, 06 and 08, “Lab 1”",
    },
    // ---------------------------------------------------------------- Scene 1: Chapter 01
    {
      part: "What", title: "Scene 1: who may read what Purview holds",
      body: [
        { terminal: "01-3" },
        { callout: "adding security groups to Purview role groups is supported only in commercial organizations, so in GCC the program assigns individual users and keeps a role register.", label: "Microsoft Learn: ", color: "teal" },
      ],
      sources: "Sources: Chapter 01, “What it leaves to you,” “Lab 1,” step 1 (fictional fixtures); Learn, Get-RoleGroupMember; Connect to Security & Compliance PowerShell.",
      say: `Scene one. Before anyone says anything about the tax label, prove who's reading. The settings name the cloud, G C C or commercial, with no default, and the tenant. The access check passes both: the November snapshot came from the settings' tenant. Then it holds the Purview role groups to the register. Microsoft Learn says security groups in Purview role groups are supported only in commercial organizations, so in G C C the program assigns individual users and keeps a register. Here, someone holds Insider Risk Management Investigators who isn't in the register, and one investigator's review is overdue. Each is a change to the group or the register, under a change record.`,
      detail: `Chapter 01, Lab 1 step 1: ./Invoke-IpAccess.ps1 … -AsOf 2026-11-24T12:00:00Z: ACC-01 Pass (environment lab, cloud gcc, tenant contoso.example); ACC-02 Pass (exported 2026-11-24T08:00:00Z from tenant 00000000-0000-4000-8000-0000000000c0, gcc); ROLE-01 Warn (Communication Compliance Investigators: review overdue: cc.one@contoso.example); ROLE-02 Fail (Insider Risk Management Investigators: not in the register: extra.person@contoso.example). Connect-IPPSSession and Connect-ExchangeOnline need no connection URI in Microsoft 365 or Microsoft 365 GCC. Learn's Get-RoleGroupMember page lists no output properties, so the kit matches a member by sign-in name, address or name. Requirement: AC-5 Separation of Duties; AC-6 Least Privilege; KSI-IAM-ELP; the ISSO keeps role-groups.csv, permissions.csv and the role register.`,
      cite: ["ip01-scc", "ip01-rgm"],
      ref: "Chapter 01, “What it leaves to you,” “The code,” “Lab 1,” step 1",
    },
    {
      part: "What", title: "Try it: the role faults and the read path",
      body: [
        { terminal: "01-4" },
        { terminal: "01-5", lines: "1-4,15,19" },
      ],
      sources: "Sources: Chapter 01, “Lab 1,” steps 2–3 (fictional fixtures); Chapter 02, Verified facts; Learn, Get-AipServiceConfiguration.",
      say: `Try it. From the kit's folder, read the role findings member by member: the overdue review, and the person the register doesn't name. Then read the read path. Every file a snapshot holds comes from one declared cmdlet, in one shell, with a role that can run it: sixteen reads, eleven in Security and Compliance PowerShell, four in Exchange Online, one in the A I P Service module. Two of them matter most for our label. Get Label reads its rights. And the last line, Get A I P Service Configuration, is the only place the super user state shows. Microsoft Learn says you must use PowerShell to see the full protection configuration. Remember that line for scene five.`,
      detail: `Chapter 01, Lab 1 step 2: Import-Csv "$Run/access/role-groups.csv": cc.one@contoso.example review overdue; extra.person@contoso.example holds the role but is not in the register. Step 3: permissions.csv, sixteen reads (rows shown: labels, Get-Label, Compliance Administrator or Information Protection Admin; irmConfiguration; aipConfiguration, Get-AipServiceConfiguration, Global Reader or another role Connect-AipService accepts). The read roles are held through PIM. Get-AipServiceConfiguration returns SuperUsersEnabled and SuperUsers (Chapter 02).`,
      cite: ["ip02-aip", "ip02-label"],
      ref: "Chapter 01, “Lab 1,” steps 2–3; Chapter 02, “What Book 20 gives you”",
    },
    {
      part: "What", title: "Check 1: what proves which tenant answered?",
      body: [
        { lead: "An export connects, reads, and returns clean-looking files. What must the kit confirm before it reads anything?" },
        { cards: [
          { title: "A", text: "That the role groups match the register", color: "navy" },
          { title: "B", text: "That the connected session's TenantID is the settings' tenant", color: "teal" },
          { title: "C", text: "That the label count matches last month's", color: "amber" },
        ] },
      ],
      sources: "Sources: Chapter 01, “What it leaves to you”; Chapter 02, “Runners”; Learn, Get-ConnectionInformation.",
      say: `Check one. An export connects, reads, and returns clean-looking files. What must the kit confirm before it reads anything? A: that the role groups match the register. B: that the connected session's tenant I D is the one the settings name. Or C: that the label count matches last month's. Hold your answer; scene two answers it.`,
      detail: `Answer: B. A session connected to the wrong tenant returns a clean-looking answer (Chapter 01). Learn's Get-ConnectionInformation returns each connection's TenantID, State and IsEopSession (True for Security & Compliance), module 3.0.0 or later; the live runner compares TenantID with the settings after each Exchange module connection and stops: "Nothing was read." (Chapter 02).`,
      cite: ["ip01-conninfo", "ip09-conn"],
      ref: "Chapter 01, “What it leaves to you”; Chapter 02, “Runners”",
    },
    // ---------------------------------------------------------------- Scene 2: Chapter 02
    {
      part: "What", title: "Scene 2: one export, one shell at a time",
      body: [
        { terminal: "02-4", pt: 10.5 },
      ],
      sources: "Sources: Chapter 02, “The code,” “Lab 1,” step 2 (fictional fixtures); Learn, Turn auditing on or off; Export-ContentExplorerData.",
      say: `The answer is B. After each Exchange module connection, the export asks Get Connection Information for the session's tenant I D, and if it isn't the settings' tenant, it stops: nothing was read. Scene two. The export is the one place the kit touches Purview. It runs every Security and Compliance read, disconnects, then Exchange Online, then Rights Management, one shell at a time. Nine labels, our tax label among them. Audit status is read in Exchange Online, because Microsoft Learn says Security and Compliance PowerShell always reports it off. Content counts are taken only for types the tenant's catalog has. The manifest records each read, its count, and every file's S H A two fifty-six.`,
      detail: `Chapter 02, Lab 1 step 2: ./Export-IpBaseline.ps1 -FixturePath tests/fixtures/tenant -AsOf 2026-11-24T08:00:00Z: 16 files, scc then exo then aip; labels.json 9 items; content-explorer.json 9 items (three types the tenant has, in three workloads). The live runner connects with Connect-IPPSSession, Connect-ExchangeOnline -ShowBanner:$false or Connect-AipService, and disconnects each. UnifiedAuditLogIngestionEnabled always reads False in Security & Compliance PowerShell. Export-ContentExplorerData returns TotalCount, one type or label per call. Requirement: CM-3 Configuration Change Control; CA-7 Continuous Monitoring; KSI-CMT-LMC; the ISSO keeps the dated snapshot folder and its manifest with the change ticket.`,
      cite: ["ip02-audit", "ip02-ce"],
      ref: "Chapter 02, “What it leaves to you,” “The code,” “Lab 1,” step 2",
    },
    {
      part: "What", title: "Try it: list the reads, then the manifest",
      body: [
        { terminal: "02-3", lines: "1-4,19", pt: 10.5 },
        { terminal: "02-5", lines: "1-4,17" },
        { callout: "the Rights Management read runs delegated only: Learn's Connect-AipService page doesn't settle certificate sign-in clearly.", label: "Kept delegated: ", color: "amber" },
      ],
      sources: "Sources: Chapter 02, “Runners,” “Lab 1,” steps 1 and 3, Verified facts; Learn, Connect-AipService; app-only authentication; module requirements.",
      say: `Try it. List every read, its shell and its role, without connecting. That list is where least privilege starts, and the agency confirms the roles. Then read the manifest's record: every read says read. If the settings turned the Rights Management read off, its line would say skipped, and the file wouldn't be there. One thing to keep in mind: that Rights Management read runs delegated only. Microsoft Learn gives app-only sign-in for the two Exchange module shells, but its Connect A I P Service page doesn't settle certificate sign-in clearly. Versions matter too: Exchange Online Management three ten needs PowerShell seven point six, and A I P Service three point one for PowerShell seven point four and later.`,
      detail: `Chapter 02, Lab 1 step 1: ./Export-IpBaseline.ps1 -ListOnly (sixteen reads, in the order the export runs them). Step 3: (Get-Content "$Run/snapshot/manifest.json" | ConvertFrom-Json).reads: every read "read"; with reads.rightsManagement off, the last line would say "skipped". App-only: -CertificateThumbPrint, -AppID, -Organization (the primary .onmicrosoft.com domain); thumbprint only on Windows. Connect-AipService's syntax block lists no certificate parameter set, while its Example 4 uses -CertificateThumbprint with -ServicePrincipal. ExchangeOnlineManagement 3.10.0 and later need PowerShell 7.6.0; AIPService 3.1.0.0 for PowerShell 7.4 and later.`,
      cite: ["ip02-aipconnect", "ip02-app", "ip02-exo", "ip02-aipinstall"],
      ref: "Chapter 02, “Runners,” “Lab 1,” steps 1 and 3, “Verified facts”",
    },
    {
      part: "What", title: "Check 2: a type the tenant doesn't have",
      body: [
        { lead: "The tax class names Federal Tax Account Number, a type the tenant's catalog doesn't have. What does the export do with it?" },
        { cards: [
          { title: "A", text: "Stops the whole export", color: "navy" },
          { title: "B", text: "Counts it as zero items", color: "amber" },
          { title: "C", text: "Doesn't send it; the inventory check reports it", color: "teal" },
        ] },
      ],
      sources: "Sources: Chapter 02, “The export”; Chapter 03, “The code.”",
      say: `Check two. The tax class names a Federal Tax Account Number type, and the tenant's catalog doesn't have it. What does the export do? A: stop the whole export. B: count it as zero items. Or C: not send it, and let the inventory check report it. Scene three shows the answer.`,
      detail: `Answer: C. Content explorer counts run for each type the class register names that is in the catalog the export has just read; a type the tenant doesn't have isn't sent; Chapter 03 reports it (Chapter 02, “The export”).`,
      cite: [],
      ref: "Chapter 02, “The export”; Chapter 03, “The code”",
    },
    // ---------------------------------------------------------------- Scene 3: Chapter 03
    {
      part: "What", title: "Scene 3: the tax class can't find all of itself",
      body: [
        { terminal: "03-3", pt: 11 },
        { callout: "a misspelled type, a type never imported or a type for another cloud silently finds nothing. INV fails on any type the catalog doesn't have.", label: "Why it fails: ", color: "red", icon: "FaTriangleExclamation" },
      ],
      sources: "Sources: Chapter 03, “The code,” “Lab 1,” step 1, Dangers (fictional fixtures).",
      say: `The answer is C: the export doesn't send it, and the inventory reports it. Scene three. For each class, the check asks: does it have an owner and a label, does every type that finds it exist in the tenant, and how much content do those types find? Our tax class has an owner and a label, but it fails. The Federal Tax Account Number isn't in the tenant's catalog, so the export never counted it. Its I T I N counts are still there: two hundred fifty-four items, most in SharePoint. That's the danger the chapter names: a misspelled or missing type silently finds nothing. The case records class fails too: it has no owner.`,
      detail: `Chapter 03, Lab 1 step 1: ./Invoke-IpInventory.ps1 … -AsOf 2026-11-24T12:00:00Z: INV-02 Fail: CUI-SP-TAX: not in the tenant's catalog: Federal Tax Account Number; 254 item(s): EXO 37, ODB 12, SharePoint 205. INV-03 Fail: CASE-RECORDS: no owner. INV-04 Warn: INTERNAL names no type (labeled by default or by hand). INV-01 Pass. Fail when the class has no owner or no label, or names a type not in the catalog (a misspelling, a type never imported, a type for another cloud). Requirement: RA-2 Security Categorization; CM-12 Information Location; PM-5(1) Inventory of PII; KSI-PIY-GIV; the ISSO keeps inventory.csv with its date, and the class register.`,
      cite: ["ip03-export"],
      ref: "Chapter 03, “The code,” “Lab 1,” step 1, “Dangers”",
    },
    {
      part: "What", title: "Try it: where the tax content is",
      body: [
        { terminal: "03-4", lines: "1-3,7-9" },
        { callout: "content explorer is available in GCC; Teams data in content explorer is in development, so the counts cover Exchange, OneDrive and SharePoint.", label: "Microsoft Learn: ", color: "teal" },
      ],
      sources: "Sources: Chapter 03, “What it leaves to you,” “Lab 1,” step 2, Verified facts; Learn, Purview GCC deployments; Content Explorer prerequisites.",
      say: `Try it. Read where the content is, class by type by workload. For the tax class: thirty-seven items in Exchange, twelve in OneDrive, two hundred five in SharePoint. Microsoft Learn lists content explorer as available in G C C, with Teams data still in development, so the counts cover those three workloads. And reading counts needs only the Content Explorer List viewer role; Content viewer would show the items themselves. So the reader sees where the tax content is, without seeing a single taxpayer's record.`,
      detail: `Chapter 03, Lab 1 step 2: Import-Csv "$Run/inventory/inventory.csv" (rows for CUI-SP-TAX shown). The kit keeps TotalCount per type and workload and leaves the item export to Book 20's paging loop when an owner asks. Content Explorer List viewer and Content viewer are separate from the other Purview roles; counts need only the List viewer role.`,
      cite: ["ip03-gcc", "ip03-roles"],
      ref: "Chapter 03, “What it leaves to you,” “Lab 1,” step 2, “Verified facts,” “Dangers”",
    },
    {
      part: "What", title: "Check 3: what does 254 items mean?",
      body: [
        { lead: "Content explorer counts 254 items of the tax class. What is that number?" },
        { cards: [
          { title: "A", text: "An exact census of the tax content", color: "navy" },
          { title: "B", text: "A dated snapshot of what had been classified: where to start", color: "teal" },
          { title: "C", text: "The number of files already labeled CUI//SP-TAX", color: "amber" },
        ] },
      ],
      sources: "Sources: Chapter 03, “Illustrative code,” Dangers.",
      say: `Check three. Content explorer counts two hundred fifty-four items of the tax class. What is that number? A: an exact census of the tax content. B: a dated snapshot of what the service had classified, read as where to start. Or C: the number of files already carrying the tax label.`,
      detail: `Answer: B. Content explorer counts are a snapshot of what the service had classified when the export ran: read them as “where to start”, not as an exact census; say so in the record (Chapter 03).`,
      cite: [],
      ref: "Chapter 03, “Illustrative code,” “Dangers”",
    },
    {
      part: "Who", title: "Who answers for the tax label",
      body: [
        { table: { head: ["Who", "Their part, in the chapters"], w: [3.3, 8.85], rows: [
          ["CUI program manager", "Owns the tax class in the register; approves the partner DLP exception (fixtures)"],
          ["Platform owner", "Keeps the plan; runs recovery; moves policies between stages; gets P2 drift within a business day"],
          ["Policy owner", "Approves before an auto-labeling policy may say Enable"],
          ["Operator", "Holds the read roles through PIM; runs the synthetic tests; owns the schedule"],
          ["ISSO", "Keeps the evidence each chapter names; reviews the read list"],
          ["Authorizing official", "Gets drift that weakens CUI protection, as a possible significant change"],
        ] }, pt: 12 },
      ],
      sources: "Sources: Chapters 02–09, “Goal and audience,” Checklists, Dangers; Chapter 08, “The code”; the fixtures' class and exception registers.",
      say: `The answer is B: a dated snapshot, where to start. Before the checks go deeper, who answers for the tax label? In the fixtures, the C U I program manager owns the class. The platform owner keeps the plan, runs recovery, moves policies between stages, and gets ordinary drift within a business day. The policy owner approves before an auto-labeling policy may enforce. The operator holds the read roles through P I M, runs the synthetic tests and owns the schedule. The I S S O keeps the evidence. And drift that weakens C U I protection goes to the authorizing official as a possible significant change. And the assessor, not the kit, decides on the controls.`,
      detail: `Class owner and exception approver: inputs/class-register.csv and inputs/exceptions.csv (EXC-001, CUI program manager). Platform owner: keeps the plan (Chapter 04), runs recovery (Chapter 05), moves policies between stages (Chapter 06); P2 goes to the platform owner within a business day (Chapter 08, from the severity ladder in Governance, Drift & Evidence). G9: no auto-labeling policy may say Enable without the policy owner's approval (Chapter 06). Operator: read roles through PIM (Chapter 01), quarterly synthetic tests (Chapter 07), schedule (Chapter 09). ISSO: reviews Export-IpBaseline -ListOnly (Chapter 02 checklist), files the evidence (Chapter 08). Authorizing official: Chapter 08, Dangers.`,
      cite: [],
      ref: "Chapters 01–09, “Goal and audience”; Chapter 06, “What the guide gives you”; Chapter 08, “The code,” “Dangers”",
    },
    // ---------------------------------------------------------------- Scene 4: Chapter 04
    {
      part: "How", title: "Scene 4: the label's rights grow by one person",
      body: [
        { terminal: "04-3", pt: 10.5 },
      ],
      sources: "Sources: Chapter 04, “What it leaves to you,” “The code,” “Lab 1,” step 1 (fictional fixtures); Learn, New-Label; Learn about sensitivity labels.",
      say: `Scene four. The label check compares the tenant with the plan, label by label. Our tax label fails, row L B L five: its rights now go to the F T I holders group and to one person, j dot doe. Microsoft Learn's rights format is identity colon rights, for users, mail-enabled groups or domains, so a person can be added beside the group. The program's rule, from the book Information Protection, is that rights go to groups or the domain, never individuals. Our label's own policy passes. Nearby, the specified site label lets guests in, and the production policy no longer publishes it. And one legacy label isn't in the plan: unpublish it or add it, never delete it.`,
      detail: `Chapter 04, Lab 1 step 1: ./Invoke-IpLabels.ps1 … -AsOf 2026-11-24T12:00:00Z: LBL-05 Fail: CUI//SP-TAX: rights go to fti-holders@contoso.example, j.doe@contoso.example, plan says fti-holders@contoso.example. POL-02 Pass: B20-Labels-CUI-SP as planned. LBL-08 Fail: CUI Specified site: SiteAndGroupProtectionAllowAccessToGuestUsers is 'True', plan says 'False'. POL-01 Fail: B20-Labels-All missing CUI Specified site. LBL-EXTRA Fail: Confidential (legacy). EncryptionRightsDefinitions is identity:RIGHTS;identity:RIGHTS. Rights go to mail-enabled groups, Microsoft 365 groups or the tenant's domain; never individuals (program design). Requirement: AC-16, MP-3, AC-3, AC-21 (no indicator); the ISSO keeps labels.csv and results.csv with the plan.`,
      cite: ["ip04-newlabel", "ip04-b20"],
      ref: "Chapter 04, “What it leaves to you,” “The code,” “Lab 1,” step 1, “Dangers”",
    },
    {
      part: "How", title: "Try it: the label table and its defaults",
      body: [
        { terminal: "04-4" },
        { terminal: "04-5" },
      ],
      sources: "Sources: Chapter 04, “What it leaves to you,” “Lab 1,” steps 2–3, Verified facts; Learn, Set-LabelPolicy; Purview GCC deployments.",
      say: `Try it. Read the label table: priority, encryption, header and who gets rights. Only two labels encrypt, C U I Basic for the tenant's domain, and our tax label, with two identities where the plan has one. Then look at a policy's settings as the export holds them. The defaults carry label G U I Ds, not names, set with Set Label Policy's advanced settings, so the check resolves each G U I D from the same export. One limit, in the chapter's own words: the check reads the design. It doesn't open a file as a holder and get refused as a non-holder. Those are manual tests.`,
      detail: `Chapter 04, Lab 1 step 2: labels.csv: CUI Basic encrypted, header CUI, rights contoso.example; CUI//SP-TAX encrypted, header CUI//SP-TAX, rights fti-holders@contoso.example; j.doe@contoso.example. Step 3: B20-Labels-All settings: mandatory true; defaultlabelid and outlookdefaultlabel the GUID of Internal; teamworkdefaultlabelid the GUID of Internal site; teamworkmandatory true. Manual and mandatory labels, and labels for groups and sites, are Available in GCC (Learn's GCC page).`,
      cite: ["ip04-policy", "ip04-gcc"],
      ref: "Chapter 04, “What it leaves to you,” “Lab 1,” steps 2–3, “Illustrative code”",
    },
    {
      part: "How", title: "Check 4: who can open a tax file now?",
      body: [
        { lead: "The tax label still reads CUI//SP-TAX on the screen. In the November export, who holds rights to open a file it protects?" },
        { cards: [
          { title: "A", text: "Only the fti-holders group, as the plan says", color: "navy" },
          { title: "B", text: "The fti-holders group, and j.doe as an individual", color: "teal" },
          { title: "C", text: "No one, until the label is republished", color: "amber" },
        ] },
      ],
      sources: "Sources: Chapter 04, opening line, “Lab 1,” steps 1–2.",
      say: `Check four. The tax label still reads the same on the screen. In the November export, who holds rights to open a file it protects? A: only the F T I holders group, as the plan says. B: the group, and j dot doe as an individual. Or C: no one, until the label is republished.`,
      detail: `Answer: B. LBL-05 and labels.csv: rights to fti-holders@contoso.example and j.doe@contoso.example. “When the rights quietly grow by one person, the label still says the same thing on the screen” (Chapter 04).`,
      cite: [],
      ref: "Chapter 04, opening; “Lab 1,” steps 1–2",
    },
    // ---------------------------------------------------------------- Scene 5: Chapter 05
    {
      part: "How", title: "Scene 5: someone can decrypt everything",
      body: [
        { terminal: "05-3", pt: 10.5 },
        { callout: "disabling the super user feature doesn't remove users from the super user list, so the recovery procedure removes them too.", label: "Microsoft Learn: ", color: "teal" },
      ],
      sources: "Sources: Chapter 05, “What it leaves to you,” “The code,” “Lab 1,” step 1, Verified facts; Learn, Get-AipServiceConfiguration; the super user feature cmdlets.",
      say: `The answer is B. And scene five finds one more person who can open it. The protection check reads the Rights Management configuration, the read we flagged in scene one. The super user feature is on, with a standing super user, recovery dot operator: a standing ability to decrypt everything, tax files included. The recovery procedure ends by turning the feature off; this check is there for the day someone forgets that step. Microsoft Learn adds a catch: disabling the feature doesn't remove users from the list, so the procedure removes them too. Two more faults: social I D sign-in is on for encrypted mail, and the partner Do Not Forward rule is still only auditing.`,
      detail: `Chapter 05, Lab 1 step 1: ./Invoke-IpProtection.ps1 … -AsOf 2026-11-24T12:00:00Z: RMS-01 Pass (FunctionalState Enabled); RMS-02 Fail (Super user feature: Enabled); RMS-03 Fail (standing super user(s): recovery.operator@contoso.example); OME-01 Fail (SocialIdSignIn 'True', plan 'False'); MFR-02 Fail (Partner Do Not Forward: Mode Audit, stage enforce needs Enforce). The super user feature's availability in GCC is not yet specified on Learn's GCC page; confirm it in the test tenant before the recovery procedure depends on it. Requirement: SC-12, SC-13, SC-28, SC-8; AC-5 and AC-6 for recovery; KSI-SVC-SIN, KSI-SVC-ASM, KSI-IAM-JIT; the ISSO keeps results.csv, mail-flow-rules.csv and the PIM activation history for each recovery.`,
      cite: ["ip05-aip", "ip05-su"],
      ref: "Chapter 05, opening; “The code,” “Lab 1,” step 1, “Illustrative code”",
    },
    {
      part: "How", title: "Try it: the mail flow rules by stage",
      body: [
        { terminal: "05-4" },
        { callout: "Audit and AuditAndNotify test a rule; Enforce acts. A rule whose stage is enforce must be enabled in Enforce.", label: "Microsoft Learn: ", color: "teal" },
        { callout: "the super user feature's GCC availability is not yet specified on Learn's GCC page: confirm it in the test tenant first.", label: "Not yet specified: ", color: "amber", icon: "FaTriangleExclamation" },
      ],
      sources: "Sources: Chapter 05, “The code,” “Lab 1,” step 2, “Illustrative code,” Verified facts; Learn, test mail flow rules; Purview GCC; Get-PolicyConfig.",
      say: `Try it. Read the mail flow rule table. Each rule has a stage in the plan. Microsoft Learn says Audit and Audit And Notify test a rule, and Enforce acts, so a rule staged to enforce that's still in Audit fails. The partner Do Not Forward rule is the one. Message encryption and mail flow rules are listed as available in G C C, and co-authoring on encrypted files passes. But one thing isn't settled: Learn's G C C page doesn't yet specify the super user feature's availability. Confirm it in the test tenant before the recovery procedure depends on it. And Test I R M Configuration stays manual: it sends a test, it isn't a read.`,
      detail: `Chapter 05, Lab 1 step 2: mail-flow-rules.csv: Encrypt external [secure], enforce, Enabled, Enforce, Encrypt; Partner Do Not Forward, enforce, Enabled, Audit, Do Not Forward. audit is enabled in Audit or AuditAndNotify; enforce is enabled in Enforce; retired is disabled. Message Encryption and Advanced Message Encryption Available in GCC; mail flow rules available in Exchange Online for GCC. COA-01: EnableLabelCoauth, as planned.`,
      cite: ["ip05-rules", "ip05-gcc", "ip05-coauth"],
      ref: "Chapter 05, “What it leaves to you,” “The code,” “Lab 1,” step 2, “Illustrative code”",
    },
    {
      part: "How", title: "Check 5: is turning the feature off enough?",
      body: [
        { lead: "After a recovery, the operator disables the super user feature. Is the tax content safe from a standing super user now?" },
        { cards: [
          { title: "A", text: "Yes: disabled means no one can use it", color: "navy" },
          { title: "B", text: "Not yet: disabling doesn't remove users from the list; remove them too", color: "teal" },
          { title: "C", text: "Only once the label is re-encrypted", color: "amber" },
        ] },
      ],
      sources: "Sources: Chapter 05, Verified facts, Checklist; Learn, Disable-AipServiceSuperUserFeature.",
      say: `Check five. After a recovery, the operator disables the super user feature. Is the procedure finished? A: yes, disabled means no one can use it. B: not yet, because disabling doesn't remove users from the list, so they're removed too. Or C: only once the label is re-encrypted. Hold that; scene six opens with the answer.`,
      detail: `Answer: B. Disabling doesn't remove users from the super user list, so the procedure removes them too (Chapter 05, Verified facts). Checklist: RMS rows pass after a rehearsed recovery.`,
      cite: [],
      ref: "Chapter 05, “Verified facts,” “Checklist”",
    },
    // ---------------------------------------------------------------- Scene 6: Chapter 06
    {
      part: "How", title: "Scene 6: each policy held to its stage",
      body: [
        { table: { head: ["Stage", "Allowed Mode"], w: [2.2, 6], rows: [
          ["simulation", "TestWithoutNotifications or TestWithNotifications"],
          ["notify", "TestWithNotifications"], ["enforce", "Enable"], ["retired", "Disable"],
        ] }, pt: 11 },
        { terminal: "06-3", lines: "1-5,7-11", pt: 10.5 },
      ],
      sources: "Sources: Chapter 06, “The code,” “Lab 1,” step 1 (fictional fixtures); Learn, New-DlpCompliancePolicy; New-DlpComplianceRule.",
      say: `The answer was B: disable the feature, and remove the users. Scene six. Simulation is the pilot, and enforcement is a decision someone recorded. The check maps each stage to the modes Microsoft Learn gives, and holds each policy to the stage the plan gave it. The two policies whose names carry the specified class are as planned: the endpoint policy enforces, and the Copilot policy is in simulation. But the retired ring policy is back in a test mode. And the partner domain exception that expired on October thirty-first is still in the production rule. Every exception is looked up in one register, with an approver and an expiry.`,
      detail: `Chapter 06, Lab 1 step 1: ./Invoke-IpDlp.ps1 … -AsOf 2026-11-24T12:00:00Z: DLP-03 Pass: FMP-DLP-Endpoint-CUI-SP-v1 Enable, as stage enforce says; DLP-04 Pass: B20-Copilot-Exclude-CUI-SP TestWithoutNotifications, as stage simulation says; DLP-02 Fail: FMP-DLP-CUI-ExternalEmail-v1 TestWithNotifications, stage retired; EXC-02 Fail: oldpartner.example, EXC-002 expired 2026-10-31; EXC-EXPIRED Fail. Exceptions read: rule-level ExceptIfRecipientDomainIs and policy-level ExchangeSenderMemberOfException. Requirement: AC-4, MP-7, SI-4, IR-4 (DLP); AC-16, CM-12 (auto-labeling); KSI-MLA-RVL; the ISSO keeps results.csv, exceptions.csv and the exception register.`,
      cite: ["ip06-dlp", "ip06-rule"],
      ref: "Chapter 06, opening; “The code,” “Lab 1,” step 1",
    },
    {
      part: "How", title: "Try it: auto-labeling and its approval",
      body: [
        { terminal: "06-5" },
        { callout: "the portal can turn an auto-labeling policy on by itself seven days after simulation if nobody edits it. Leave that option unselected.", label: "Microsoft Learn: ", color: "amber", icon: "FaTriangleExclamation" },
      ],
      sources: "Sources: Chapter 06, “What the guide gives you,” “Lab 1,” step 3, Dangers, “Illustrative code”; Learn, auto-labeling; Purview GCC deployments.",
      say: `Try it. Run the auto-labeling check. Batch two is labeling, set to Enable, but the plan still has it in simulation: enforcing without the approval the plan records. Microsoft Learn explains how that can happen: the portal can turn a policy on by itself seven days after simulation, if nobody edits it. So leave that option unselected, and let the check and the drift run catch it. The plan's custom type, the Contoso case number, is in the catalog. One G C C note: D L P and service-side auto-labeling are available, but D L P simulation mode's dashboard isn't listed, so the stage simulation relies only on the mode value.`,
      detail: `Chapter 06, Lab 1 step 3: ./Invoke-IpAutoLabel.ps1 … : AUTO-01 Pass (Batch1, Enable, stage enforce); AUTO-02 Fail (FMP-Auto-CUIBasic-Batch2-v1: Enable, but the plan's stage is simulation); AUTO-EXTRA Pass; SIT-01 Pass (Contoso Case Number in the catalog, publisher Contoso Information Protection). Auto-labeling Mode: the same four values (and PendingDeletion). DLP for files, email, Teams and endpoints, and service-side auto-labeling, Available in GCC; simulation mode not listed. Chapter 08's drift run shows batch 2 moved this month with no change ticket.`,
      cite: ["ip06-auto", "ip06-gcc"],
      ref: "Chapter 06, “What the guide gives you,” “Lab 1,” step 3, “Illustrative code,” “Dangers”",
    },
    {
      part: "How", title: "Check 6: a policy in simulation, as planned",
      body: [
        { lead: "The Copilot exclusion policy for the specified class passes: simulation, as planned. What has that row proved?" },
        { cards: [
          { title: "A", text: "That Copilot can't reach the tax content", color: "navy" },
          { title: "B", text: "That the policy's mode matches its stage; not that it works", color: "teal" },
          { title: "C", text: "That the policy is ready to enforce", color: "amber" },
        ] },
      ],
      sources: "Sources: Chapter 06, “Illustrative code,” “Lab 1,” step 1.",
      say: `Check six. The Copilot exclusion policy passes: it's in simulation, as the plan says. What has that row proved? A: that Copilot can't reach the tax content. B: that the policy's mode matches its stage, and not that it works. Or C: that the policy is ready to enforce.`,
      detail: `Answer: B. The check reads modes and exceptions; it doesn't measure whether a policy works. Book 20's synthetic tests (Chapter 07) and the DLP alert dispositions do that (Chapter 06, “Illustrative code”).`,
      cite: [],
      ref: "Chapter 06, “Illustrative code”",
    },
    // ---------------------------------------------------------------- Scene 7: Chapter 07
    {
      part: "How", title: "Scene 7: a label removal, seen late",
      body: [
        { terminal: "07-4", pt: 10.5 },
        { callout: "the test is a test user applying and then removing a label on a test document. Reading it as the tax label's removal is this deck's framing.", label: "Design guidance: ", color: "amber" },
      ],
      sources: "Sources: Chapter 07, “What the guide gives you,” “What it leaves to you,” “Lab 1,” step 2; Learn, audit log activities; Search the audit log.",
      say: `The answer is B: a mode that matches its stage, not proof that it works. Scene seven is where something is tested. An audit setting says the log is on; a synthetic event, found in time, says the log works. As a test user, in Office for the web, apply a label to a test document, then remove it. Ingestion is on, and retention is a year. The label applied appeared in an hour and twelve minutes. The Copilot interaction, in under an hour. But the label removal took five and a half hours, past the plan's four-hour target. Microsoft Learn gives no guaranteed latency; the target is the program's. For a tax file, a removal is exactly the event you'd want soon.`,
      detail: `Chapter 07, Lab 1 step 2: ./Invoke-IpAudit.ps1 … -AsOf 2026-11-24T15:00:00Z: AUD-01 Pass (ingestion on); RET-01 Pass (FMP-Audit-InfoProtection-1y, TwelveMonths, priority 200); SYN-01 Pass (FileSensitivityLabelApplied, 1.2 h); SYN-02 Fail (FileSensitivityLabelRemoved, 5.5 h; target 4 h); SYN-03 Pass (CopilotInteraction, 0.8 h). Office for the web records FileSensitivityLabelApplied and FileSensitivityLabelRemoved; desktop apps SensitivityLabelApplied and SensitivityLabelRemoved. The plan sets audit.synthetic.withinHours (four hours in the fixtures). Requirement: AU-2, AU-12, AU-6, AU-11, SI-4; KSI-MLA-LET, KSI-MLA-OSM; the ISSO keeps synthetic-search.json, synthetic.csv and results.csv.`,
      cite: ["ip07-ops", "ip07-search", "ip07-on"],
      ref: "Chapter 07, opening; “What the guide gives you,” “The code,” “Lab 1,” step 2",
    },
    {
      part: "How", title: "Try it: search the test, then read the timing",
      body: [
        { terminal: "07-3", pt: 10.5 },
        { terminal: "07-5" },
      ],
      sources: "Sources: Chapter 07, “The code,” “Lab 1,” steps 1 and 3, Verified facts; Learn, Search-UnifiedAuditLog best practices; Purview GCC deployments.",
      say: `Try it. Search the fixture tenant's audit log for the test, as if it started at nine in the morning. The search names one test user and a start time, and writes one file: the operations expected, when the test started, when the search ran, and what it found, so the evidence record can hash it. Then read the timing, event by event. Searching needs only the View-Only Audit Logs or Audit Logs role. Audit Standard and Premium, with one-year and ten-year retention, are listed as available in G C C. The kit searches only the test user's events; it reads no one else's activity.`,
      detail: `Chapter 07, Lab 1 step 1: ./Search-IpSyntheticEvents.ps1 -FixturePath tests/fixtures/tenant -UserId test.user@contoso.example -StartedAt 2026-11-24T09:00:00Z -AsOf 2026-11-24T15:00:00Z: 3 events written. Step 3: synthetic.csv: FileSensitivityLabelApplied 2026-11-24T10:12:00Z 1.2; FileSensitivityLabelRemoved 2026-11-24T14:30:00Z 5.5; CopilotInteraction 2026-11-24T09:48:00Z 0.8. Search roles: View-Only Audit Logs or Audit Logs. Audit search enhancements are on the GCC engineering backlog.`,
      cite: ["ip07-bp", "ip07-gcc"],
      ref: "Chapter 07, “The code,” “Lab 1,” steps 1 and 3, “Verified facts”",
    },
    {
      part: "How", title: "Check 7: the event came late. Now what?",
      body: [
        { lead: "The label removal appeared 5.5 hours after the test started, past the four-hour target. What do you do?" },
        { cards: [
          { title: "A", text: "Record a gap: the audit log is broken", color: "navy" },
          { title: "B", text: "Search again before you record a gap; record the timing either way", color: "teal" },
          { title: "C", text: "Drop the test until next quarter", color: "amber" },
        ] },
      ],
      sources: "Sources: Chapter 07, Dangers, Checklist.",
      say: `Check seven. The label removal showed up five and a half hours after the test started, past the four-hour target. What do you do? A: record a gap, the audit log is broken. B: search again before you record a gap, and record the timing either way. Or C: drop the test until next quarter.`,
      detail: `Answer: B. A late event treated as missing: search again before you record a gap; record the timing either way (Chapter 07, Dangers). The checklist runs a synthetic test after ring 1, after ring 3, and quarterly, each with its search file.`,
      cite: [],
      ref: "Chapter 07, “Dangers,” “Checklist”",
    },
    // ---------------------------------------------------------------- Scene 8: Chapter 08
    {
      part: "How", title: "Scene 8: October against November",
      body: [
        { terminal: "08-4" },
        { callout: "a difference is explained only when a ticket for that file and item was approved between the two exports.", label: "Explained: ", color: "teal" },
      ],
      sources: "Sources: Chapter 08, “Start with Book 20, Chapter 12,” “The code,” “Lab 1,” steps 1–2, Dangers (fictional fixtures).",
      say: `The answer is B: search again, and record the timing either way. Scene eight compares October's approved export with November's. Drift is a difference no change ticket explains. Look at the two rights rows. C U I Basic's rights widened, and a ticket approved in November explains it: it passes. Our tax label's rights gained j dot doe, with no ticket. Content is re-protected as users next open it: restore it, or approve it. And the super user rows are P one, which halts and alerts, because a standing ability to decrypt everything is one of the signals the book Information Protection says to watch first. Drift that weakens C U I protection also goes to the authorizing official.`,
      detail: `Chapter 08, Lab 1 step 1: ./Invoke-IpDrift.ps1 -BaselinePath snapshots/2026-10-24 -SnapshotPath snapshots/2026-11-24: DRIFT-03 Pass: CUI Basic EncryptionRightsDefinitions widened (PRINT, EXTRACT, FORWARD), explained by CHG-1042 (approved 2026-11-03); DRIFT-04 Fail: CUI-SP-TAX (the label's Name; display name CUI//SP-TAX): j.doe@contoso.example:VIEW,VIEWRIGHTSDATA added, no change ticket; DRIFT-06 and DRIFT-07 Fail, P1: SuperUsersEnabled Disabled -> Enabled; SuperUsers '' -> recovery.operator@contoso.example. Also DRIFT-01, -02, -05 Fail (P2); DRIFT-08 Pass (CHG-1050). Severity from the ladder in Governance, Drift & Evidence: P1 halts and alerts; P2 goes to the platform owner within a business day. Requirement: CM-3; CA-7; KSI-CMT-LMC.`,
      cite: [],
      ref: "Chapter 08, “Start with Book 20, Chapter 12,” “The code,” “Lab 1,” steps 1–2, “Dangers”",
    },
    {
      part: "How", title: "Try it: run the month, then ask for a go",
      body: [
        { terminal: "08-5", lines: "1-10", pt: 10.5 },
        { terminal: "08-7", lines: "1-4,7-9,15", pt: 10.5 },
      ],
      sources: "Sources: Chapter 08, “The code,” “Lab 1,” steps 3–5; Learn, Turn auditing on or off (changes to auditing are audited).",
      say: `Try it. Run the month: every check from the first seven chapters, drift, then the metrics, each recorded as evidence. Every check reports failures, because the fixtures carry the faults we've followed. The metrics count six unexplained drifts, and say plainly which nine metrics the kit can't compute, never zero. Each record holds the step's controls and indicators, every file's S H A two fifty-six, and the hash of the record before it. The files and the chain pass. Then ask the test stage's go or no-go. It fails: steps have no record, and every check that ran found something. A run that found problems is evidence, but it isn't a go.`,
      detail: `Chapter 08, Lab 1 step 3: ./Invoke-IpMonthlyRun.ps1: nine runs, nine records (access … drift Fail; metrics Pass). Step 4: metrics.md: M11 Unexplained drift 6; M12 Expired exceptions 1 of 3; M8 2 of 3; M1–M7, M9, M10 “not computed by the kit”. Step 5: ./Invoke-IpEvidence.ps1 -Check: SUMS Pass (38 files), CHAIN Pass (9 records); -Stage test: STEP-PREFLIGHT and STEP-EXPORT Fail (no record); the check steps Fail (recorded, but the run's own check failed); exit code 1. The drift run is a backstop: the audit log records Purview changes as they happen, and Security Operations & Telemetry is where a detection for a policy-mode change belongs. Changes to auditing are audited (Search-UnifiedAuditLog -Operations Set-AdminAuditLogConfig).`,
      cite: ["ip08-audit"],
      ref: "Chapter 08, “The code,” “Illustrative code,” “Lab 1,” steps 3–5",
    },
    {
      part: "How", title: "Check 8: can production start now?",
      body: [
        { lead: "The test stage's go/no-go fails: open findings, and two steps with no record. Can the production run start?" },
        { cards: [
          { title: "A", text: "Yes: the findings are recorded as evidence", color: "navy" },
          { title: "B", text: "Yes, once a second person signs off", color: "amber" },
          { title: "C", text: "No: production's preflight holds it until the test stage's evidence passes", color: "teal" },
        ] },
      ],
      sources: "Sources: Chapter 08, “Lab 1,” step 5; Chapter 09, “The code,” Dangers.",
      say: `Check eight. The test stage's go or no-go fails: open findings, and two steps with no record. Can the production run start? A: yes, the findings are recorded as evidence. B: yes, once a second person signs off. Or C: no, production's preflight holds it until the test stage's evidence passes.`,
      detail: `Answer: C. PF-06, production only: the test stage's evidence passes Test-IpEvidence -Stage test (Chapter 09). Danger: production started on hope; mitigation: PF-06 holds it until the test stage's evidence passes.`,
      cite: [],
      ref: "Chapter 08, “Lab 1,” step 5; Chapter 09, “The code,” “Dangers”",
    },
    // ---------------------------------------------------------------- Scene 9: Chapter 09
    {
      part: "How", title: "Scene 9: test, then production",
      body: [
        { steps: [
          { title: "PF-01 to PF-03", text: "inputs filled; ExchangeOnlineManagement and PowerShell versions; AIPService when the Rights Management read is on" },
          { title: "PF-04 and PF-05", text: "the app-only certificate in the store, a .onmicrosoft.com organization; a writable output root" },
          { title: "PF-06", text: "production only: the test stage's evidence passes" },
          { title: "Scheduled run", text: "preflight, export, every check and drift, a summary: each recorded, under one change record" },
        ] },
        { callout: "a scheduled app-only run sets reads.rightsManagement to false; the operator runs that read by hand under PIM.", label: "The super user read: ", color: "amber" },
      ],
      sources: "Sources: Chapter 09, “Start with the guide and Book 20,” “The code,” Dangers; Learn, app-only authentication; module requirements.",
      say: `The answer is C. Scene nine deploys the kit. It never writes to Purview, so deploying it is about trust in what it reads: the right tenant, the right versions, the right account. The preflight checks six things, and the sixth holds production until the test stage's evidence passes. An unattended run signs in app-only, with a certificate in the Windows store, named by thumbprint, as Microsoft Learn documents. But remember scene five: the Rights Management read, the one that found the standing super user, stays delegated. A scheduled run turns it off, and the operator runs it by hand under P I M. So the check that guards everything in our tax label still needs a person, every month.`,
      detail: `Chapter 09: deploy/Test-IpPreflight.ps1 PF-01 settings and inputs; PF-02 ExchangeOnlineManagement 3.0.0 or later, and not 3.10.0 or later on PowerShell before 7.6; PF-03 AIPService 3.1.0.0 or later when the Rights Management read is on; PF-04 the app-only certificate in the store and a .onmicrosoft.com organization; PF-05 the output root writable; PF-06 production only. deploy/Invoke-IpScheduledRun.ps1 runs preflight (stops if it fails), the live export, every check and drift against baselinePath, and a summary, each recorded. Test needs preflight, export, access, labels, protection, DLP, auto-labeling and audit; production adds drift and the scheduled run. Requirement: CM-3 (preflight and runs under a change record); CA-7 (the scheduled run); KSI-CMT-LMC. Not run against a live tenant.`,
      cite: ["ip09-app", "ip09-exo", "ip09-aip"],
      ref: "Chapter 09, “Start with the guide and Book 20,” “The code,” “Dangers”",
    },
    {
      part: "How", title: "Try it: the settings template and the runbook",
      body: [
        { terminal: "09-3", lines: "1-12,19-20", pt: 10 },
        { terminal: "09-4" },
      ],
      sources: "Sources: Chapter 09, “Lab 1,” steps 1–2 (stand-ins and a fixture tenant), “Illustrative code,” Checklist.",
      say: `Try it. Chapter nine's lab runs stand-ins, so here is what it shows. The settings template: one per environment, no secrets, every value a placeholder except the cloud and the reads, and the preflight fails on any placeholder it needs. Then the runbook's tests, eight passing: a module too new for the PowerShell, a certificate with the wrong organization, production held without a test go, and one scheduled run on the fixture tenant with twelve evidence records. That's the story: one label, checked from its register to its rights to its evidence. The checks support the controls; the assessor decides. And the label on the screen is only as good as the record behind it.`,
      detail: `Chapter 09, Lab 1 step 1: Get-Content deploy/settings.template.json (environment, cloud gcc, tenantId, tenantDomain, adminUpn, app, reads with rightsManagement true and inventory false, outputRoot, baselinePath, inputs). Step 2: Invoke-Pester -Path deploy/tests: 8 passed, 0 failed: module 3.10 on PowerShell 7.6 passes and on 7.4 fails, an AIPService too old for PowerShell 7, a certificate with the wrong organization, production without a test go/no-go (held), one scheduled run against the fixture tenant with twelve evidence records, and a run that stops after a failed preflight. The runbook hasn't been run against a live tenant; a scheduled task's own setup is the agency's.`,
      cite: [],
      ref: "Chapter 09, “Lab 1,” steps 1–2, “Illustrative code”",
    },
  ],
});
