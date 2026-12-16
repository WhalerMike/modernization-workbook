// Companion guide — Security Tool Selection: An Implementation Guide. The guide is a draft, awaiting the editor's review;
// the title slide says so. A narrated Why / What / Who / How deck, laid out with ../_build/devwb.js in page mode: every
// fact comes from docs/books/guides/security-tool-selection-implementation.md, and cite names are that guide's footnotes
// (read December 15, 2026). The narration names sources by their originals and books by their titles. The deck
// recommends no product: product names are examples.
// Build (Git Bash): source /c/tmp/deckenv.sh && DATECODE="…" node presentations/guide-security-tool-selection/build.js
const G = "docs/books/guides/security-tool-selection-implementation.md";
require("../_build/devwb.js")({
  workbook: "sts", pages: [G], dir: __dirname,
  base: "Guide_Security_Tool_Selection",
  series: "Companion guide: Security Tool Selection",
  title: "Security Tool Selection",
  deckTitle: "Owned tool or specialist? Prove it",
  subtitle: "An implementation guide: eight gates from the license list to the last uninstall",
  map: "Why: paying twice · What: eight gates, GCC · Who: the RACI · How: own, require, shortlist, pilot, decide, change, retire",
  slides: [
    {
      say: `Welcome. This is the narrated briefing for a companion guide in the Federal Modernization Workbook: Security Tool Selection. The guide is a draft, waiting for the editor's review. It answers one question. Your agency already owns a security tool inside a license. Is it good enough, or do you need a specialist? The guide doesn't pick a winner. It gives you eight gates, run in order, so that the choice rests on your own devices, your own analysts and a record that others can check.`,
      detail: `The guide turns the six-step rule of the evaluation "Microsoft's Security Suite or Specialist Tools" into eight gates an agency can run and prove. It doesn't repeat the evaluation's product tables. Audience: a civilian agency at FedRAMP Moderate on Microsoft 365 GCC with commercial Azure. Product names are examples, not endorsements. Nothing in the guide was run in a tenant; the FedRAMP Marketplace query and the coverage comparison (on made-up names) were run on December 15, 2026.`,
      cite: [], ref: "Opening; “How to read this guide”",
    },
    {
      part: "Why", title: "The usual starting point",
      body: [
        { lead: "Security features already paid for, specialist tools beside them, and no single list that shows both." },
        { cards: [
          { title: "Owned but off", text: "Licenses include security features that nobody has turned on.", color: "amber" },
          { title: "A trusted specialist", text: "At least one tool that the analysts know well.", color: "navy" },
          { title: "No single list", text: "Nobody can show both in one place.", color: "red" },
        ] },
        { callout: "make each overlap deliberate. Sometimes paying for two tools is right.", label: "The aim: ", color: "teal", icon: "FaLightbulb" },
      ],
      sources: "Sources: Guide, “Where agencies are” and “Step 1”; MEGABYTE Act of 2016, section 2(b).",
      say: `The guide assumes a common starting point. The agency's Microsoft licenses include security features that nobody has turned on. It also runs at least one specialist tool that its analysts know well. And there is no single list of either. Agencies are already expected to know this. The MEGABYTE Act of 2016 had O M B direct each C I O to keep a comprehensive inventory of software licenses, and to analyze how they are used. Overlap is normal at the start, and sometimes two tools are the right answer. The aim is to make each overlap deliberate.`,
      detail: `Where agencies are: Microsoft 365 GCC licenses that include security features nobody has turned on, at least one specialist tool that analysts know well, and no single list of either (the guide's assumption). MEGABYTE Act: OMB directs CIOs to establish a comprehensive inventory of software licenses, track them and analyze usage to make cost-effective decisions.`,
      cite: ["sts-megabyte"], ref: "“Where agencies are”; “Step 1”",
    },
    {
      part: "What", title: "Eight gates, one function at a time",
      body: [
        { table: { head: ["Gate", "Done when"], w: [3.4, 8.75], rows: [
          ["G1 What you own", "Every security tool and unused license is on one list"],
          ["G2 Requirement", "Signed, and it names no product"],
          ["G3 Shortlist", "Two or three candidates, each with a dated FedRAMP status"],
          ["G4 Pilot plan", "Scope, tests and pass marks approved before anything is installed"],
          ["G5 Side by side", "Both tools saw the same devices, data and tests"],
          ["G6 Decide", "The decision record is signed"],
          ["G7 Change", "The chosen tool covers the full scope with no break in monitoring"],
          ["G8 Retire", "The old tool is gone, or its reason to stay is signed"],
        ] }, pt: 13 },
      ],
      sources: "Sources: Guide, “The order of the gates.” The gates are the workbook's own recommendation.",
      say: `Here are the eight gates. List what the agency owns. Write the requirement. Shortlist two or three candidates. Plan the pilot. Run the tools side by side. Record the gaps and decide. Make the change. Then retire the old tool. You do the first gate once, for everything. The rest you run one function at a time, such as endpoint detection, or the SIEM. Start with the function whose contract renews first, because that date limits how long a pilot can run. And you can stop early. If one working tool already covers a function, and nothing else overlaps with it, write that down and move on. Not every function needs a pilot.`,
      detail: `G1 covers every function and is done once; the other gates run once per function. Starting with the earliest renewal is risk-based recommended. Stop early when one working tool covers a function and nothing else the agency pays for overlaps with it. Control states: Designed = G2 and G4; Configured = G5; Enforced = G7; Evidenced = G5 and G6; Operated = G8.`,
      cite: [], ref: "“The order of the gates”; “The track at a glance”",
    },
    {
      part: "What", title: "What to check in GCC first",
      body: [
        { table: { head: ["The gates rely on", "In GCC"], w: [3.8, 8.35], rows: [
          ["License list in Graph", "Worldwide Graph endpoints"],
          ["Defender for Endpoint", "Offered, with differences from commercial: check each feature"],
          ["Sentinel, Defender portal", "Generally available features, yes; preview features, no"],
          ["SIEM rule migration tool", "Needs Security Copilot; Microsoft's FAQ doesn't mention GCC. Plan to translate rules by hand"],
          ["Specialist products", "Each has its own FedRAMP listing"],
        ] }, pt: 14 },
        { callout: "don't write a requirement that only a preview feature supports.", label: "Rule: ", color: "amber", icon: "FaTriangleExclamation" },
      ],
      sources: "Sources: Microsoft Learn, Defender for Endpoint for US Government; Sentinel feature support; SIEM migration; Security Copilot FAQ (Dec 15, 2026).",
      say: `This guide is for Microsoft 365 G C C. So check what is available there before you write a requirement around it. Microsoft Learn says Defender for Endpoint is offered for G C C, with some differences from the commercial service. For Sentinel in the Defender portal, features in general availability are there, and preview features are not. One tool needs care. Sentinel's migration helper for Splunk and QRadar rules needs Security Copilot, and Microsoft's questions page for Security Copilot doesn't mention G C C. So plan to translate rules by hand. And every specialist product has its own FedRAMP listing to check.`,
      detail: `License list: GCC uses the worldwide Graph endpoints; fallback is the Microsoft 365 admin center's license page. Sentinel's SIEM migration experience is generally available in commercial Azure, but needs Security Copilot turned on in the tenant; the Security Copilot FAQ doesn't mention GCC, so the guide doesn't rely on it. Learn's Splunk rule migration guidance is the interim path.`,
      cite: ["sts-mde-gov", "sts-sent-feat", "sts-siem-mig", "sts-copilot", "sts-splunk"], ref: "“GCC availability”; “What couldn't be verified”",
    },
    {
      part: "Who", title: "Who decides, and who does the work",
      body: [
        { table: { head: ["Role", "What they carry"], w: [3.2, 8.95], rows: [
          ["CISO", "Accountable for the decision, and for every gate but the change"],
          ["Authorizing official", "Decides each gap that remains in a must"],
          ["Platform owner", "Accountable for the change; does much of the inventory, pilot and retirement"],
          ["SOC analysts", "Help plan the pilot, work both consoles, and move the detections"],
          ["ISSO", "Checks FedRAMP status; works on the requirement and the decision evidence"],
          ["Contracting", "Renewal and notice dates, and the end of the old contract"],
        ] }, pt: 14 },
      ],
      sources: "Sources: Guide, “Who does what”; Security Operations & Telemetry, Ch 10, responsibility matrix.",
      say: `Who does this? The C I S O owns the decision. The authorizing official has one job that nobody else can do: decide whether to accept a gap that remains in a must-have requirement. The platform owner is accountable for the change, and does much of the work around it. The analysts matter more than people expect. They work both consoles during the pilot, and they move the detections afterwards. The ISSO checks FedRAMP status and keeps the evidence. And contracting staff need to be there from the first gate, because the notice date in the contract sets the schedule for everyone else.`,
      detail: `RACI (risk-based recommended): CISO accountable for G1 to G6 and G8, informed on G7; platform owner accountable and responsible for G7, responsible for G1, G2, G4, G5 and G8; SOC analysts responsible for G4, G5 and G7; ISSO responsible for G2, G3 and G6; contracting responsible for G1 and G8; the authorizing official decides accepted gaps at G6.`,
      cite: [], ref: "“Who does what”",
    },
    {
      part: "How", title: "Gate 1: record what the agency owns",
      body: [
        { code: ["Connect-MgGraph -Scopes 'LicenseAssignment.Read.All'", "Get-MgSubscribedSku -All | ForEach-Object {", "  $sku = $_.SkuPartNumber", "  $_.ServicePlans | Select-Object @{ n = 'Sku'; e = { $sku } }, ServicePlanName, ProvisioningStatus", "}"], label: "The service plans inside each license (read-only)", pt: 13 },
        { cards: [
          { title: "One tool", text: "Write it down. You may be done.", color: "teal" },
          { title: "Overlap", text: "Two active tools. Is that deliberate?", color: "amber" },
          { title: "Owned but off", text: "You pay for it and don't use it. Test it.", color: "navy" },
          { title: "Nothing", text: "A function nobody covers.", color: "red" },
        ] },
        { callout: "“Success” means the service is provisioned. It doesn't mean anyone configured it.", label: "Careful: ", color: "red", icon: "FaTriangleExclamation" },
      ],
      sources: "Sources: Microsoft Learn, Get-MgSubscribedSku and servicePlanInfo; Compliance & Evidence, Appendix B; Guide, “Step 1.”",
      say: `Gate one is a list. Two commands export the agency's Microsoft licenses, and the service plans inside them. The product inventory questionnaire covers everything else. Then give each security function one of four marks. One tool. Overlap. Owned, but off. Or nothing. For each tool, add its owner, its renewal date, and how much of the estate it covers today. Read the license export with care. Microsoft Learn says that a provisioning status of Success means the service is provisioned. It doesn't mean that anyone configured it, or that it protects a single device.`,
      detail: `Pass: every security service plan in the export appears in the questionnaire, in use or not. Done when every function has a mark, and every tool has an owner and a renewal date. Supports CM-8 and the MEGABYTE Act's license inventory; KSI-PIY-GIV. Evidence: the questionnaire, licenses.csv, service-plans.csv and the marked function list.`,
      cite: ["sts-sku", "sts-plan"], ref: "“Step 1”",
    },
    {
      part: "How", title: "Gate 2: a requirement that names no product",
      body: [
        { table: { head: ["Requirement", "Type", "Source", "Pass mark (example)"], w: [5.2, 1.2, 2.6, 3.15], rows: [
          ["Report from every in-scope device", "Must", "SI-4; M-22-09", "95% of the inventory"],
          ["Alert on each agreed test technique", "Must", "SI-4", "Every must-list technique"],
          ["Isolate a device on an analyst's order", "Must", "IR-4", "Within 15 minutes"],
          ["Send alerts to the SIEM", "Must", "AU-6", "Arrives with its device ID"],
          ["Cover Linux in the same console", "Should", "Agency risk", "Agency sets it"],
        ] }, pt: 14 },
        { callout: "ask an outsider to read it. They shouldn't be able to tell which product the team prefers.", label: "The test: ", color: "teal", icon: "FaLightbulb" },
      ],
      sources: "Sources: Guide, “Step 2” (illustrative pass marks); NIST SP 800-53 SI-4, IR-4, AU-6; OMB M-22-09 and M-26-14.",
      say: `Gate two. Write what the function must do, before anyone names a product. A requirement copied from a data sheet will always select that product. Here is an example for endpoint detection, with example pass marks. Each line has a source, a test and a pass mark. Each is a must or a should, and a must needs a federal source, or a risk that the C I S O has signed. Then try a simple test. Give the record to someone outside the project. If they can tell which product the team prefers, rewrite it. For a SIEM, start from O M B memorandum M twenty-six fourteen, which names no product either.`,
      detail: `Pass marks in the table are illustrative; the agency sets its own. Also state the platforms with device counts, the evidence the tool has to produce (the evidence contract) and the exit: which data and rules the agency must be able to export, and in what format. Supports SA-4; no KSI claimed. Evidence: the signed requirement record with its date.`,
      cite: [], ref: "“Step 2”; “Requirement record”",
    },
    {
      part: "How", title: "Gate 3: check the listing, not the brochure",
      body: [
        { code: ["fedramp_id             : F1607197917", "cloud_service_offering : Splunk Cloud Platform for FedRAMP Moderate", "status                 : FedRAMP Certified", "cert_class             : Class C", "", "fedramp_id             : FR2314156865", "cloud_service_offering : Splunk Cloud Platform for FedRAMP High", "status                 : FedRAMP Certified", "cert_class             : Class D"], label: "FedRAMP's public data for one product name, December 15, 2026 (an example, not an endorsement)", pt: 13 },
        { bullets: ["Shortlist the owned tool, today's tool, and one or two others at most", "Match the ID to the offering on the quote: similar names, different listings", "Class C is Moderate; a Class D offering can serve a Moderate system when the boundary treatment is documented"] },
      ],
      sources: "Sources: FedRAMP Marketplace product data (Dec 15, 2026); Compliance & Evidence, Appendix B, scope rule.",
      say: `Gate three. Put the tool you own and the tool you run today on the list, and add one or two others at most. Then check each cloud offering in FedRAMP's own public data, not in a brochure. Here is a real answer for one product name, read on December fifteenth. One name, two listings, with different I Ds and different classes. So match the I D to the offering on the quote. Class C is Moderate. An offering certified only at Class D can serve a Moderate system, when you document how the boundary is treated. Software that runs on your own servers has no listing. You assess it inside your own authorization.`,
      detail: `Query: https://www.fedramp.gov/marketplace/products.json, filtered on cloud_service_offering; no sign-in. Pass: the exact offering is FedRAMP Certified, or its different status is on the flag list for the authorizing official. Record ID, status, class and the date. Supports SA-9 and SR-3; KSI-SCR-MIT and KSI-SCR-MON.`,
      cite: ["sts-mkt"], ref: "“Step 3”",
    },
    {
      part: "How", title: "Gate 4: fix the rules before the test",
      body: [
        { steps: [
          { title: "Same scope", text: "the same devices and log sources for both tools, and they look like the real estate" },
          { title: "Long enough", text: "a patch cycle and a month-end: at least 30 days" },
          { title: "Same analysts", text: "on both consoles, swapping who goes first" },
          { title: "Same help", text: "equal vendor support, and a record of any tuning" },
          { title: "Fixed pass marks", text: "copied from the requirement and not changed" },
          { title: "A way to stop", text: "backout triggers, such as a crashed application" },
        ] },
        { callout: "avoid one weighted score. A low price can hide an uncovered server.", label: "Requirements first: ", color: "amber", icon: "FaTriangleExclamation" },
      ],
      sources: "Sources: Guide, “Step 4” (risk-based recommended: the workbook's own guidance).",
      say: `Gate four. Set the rules before either tool runs. A pass mark chosen after the results are in isn't a test. Give both tools the same devices, and choose devices that look like the real estate. Run for at least thirty days, so you see a patch cycle and a month-end. Have the same people work both consoles, and expect the familiar one to look better at first. Give both vendors the same help. And avoid one weighted score. Compare on the must-haves first, and then on effort and cost. A single score lets a low price hide an uncovered server. These are this workbook's own recommendations, so adjust them, but do it before day one.`,
      detail: `The cost model lists licenses, ingestion and retention, servers, training, staff hours and the cost of leaving. Use safe simulations in an approved window, and tell the SOC lead. Validate: every must has a test, and the signature date is earlier than the first agent install or log connection. Supports CA-2 and CM-3(2); KSI-PIY-RIS with CA-2.`,
      cite: [], ref: "“Step 4”",
    },
    {
      part: "How", title: "Gate 5: two tools, one device, no fight",
      body: [
        { cols: [
          [{ bullets: ["One product protects, the other watches", "Defender Antivirus in **passive mode**, on an onboarded device", "On Windows Server, set the registry value **before** onboarding", "Each product excludes the other, narrowly"], label: "Endpoint tools", color: "navy" }],
          [{ bullets: ["Both tools need the same events, so copy a few sources", "Three to five log sources, for a limited time", "Measure the daily volume in week one", "Put the end date in the plan"], label: "SIEM", color: "teal" }],
        ] },
        { callout: "real-time protection, network protection and attack surface reduction rules don't work in passive mode. A passive pilot compares detection, not prevention.", label: "The limit: ", color: "red", icon: "FaTriangleExclamation" },
      ],
      sources: "Sources: Microsoft Learn, Defender alongside other solutions; Antivirus compatibility; EDR in block mode; Sentinel side by side.",
      say: `Gate five is the pilot. Microsoft advises against two products doing the same job on one device. So let one protect, while the other watches. Microsoft Learn says Defender Antivirus can run in passive mode beside another product, once the device is onboarded. On Windows Server that isn't automatic, so set the registry value before you onboard. Know the limit too. Real-time protection, network protection and attack surface reduction rules don't work in passive mode. So a passive pilot compares detection, not prevention. For a SIEM, Microsoft recommends sending alerts across, rather than copying all logs to both. For a short pilot, this guide suggests copying a few sources, with an end date.`,
      detail: `ForceDefenderPassiveMode on Windows Server, set before onboarding. EDR in block mode needs Plan 2 and is left off for a detection-only comparison. Get-MpComputerStatus, AMRunningMode: passive passes; Normal means two active products. Custom indicators also don't work in passive mode. To compare prevention, give each product its own group of matching devices. Microsoft recommends sending the older SIEM's alerts to Sentinel rather than all logs to both. The limited copy is risk-based recommended.`,
      cite: ["sts-sxs", "sts-avcompat", "sts-block", "sts-sbs"], ref: "“Step 5”, endpoint tools and SIEM",
    },
    {
      part: "How", title: "Measure against the inventory, not the console",
      body: [
        { code: ["Tool           : current         Tool           : candidate", "Inventory      : 4               Inventory      : 4", "Covered        : 3               Covered        : 2", "Percent        : 75              Percent        : 50", "Missing        : ws-003          Missing        : srv-01 ws-002", "NotInInventory :                 NotInInventory : old-9"], label: "The guide's coverage comparison, on made-up device names (shown side by side)", pt: 13.5 },
        { bullets: ["**Coverage:** the console can't show a device it never saw", "**Detection:** record the misses as carefully as the hits", "**Effort:** log analyst hours every day", "**Cost:** the measured log volume, not a vendor's estimate"] },
      ],
      sources: "Sources: Guide, “Step 5,” Record the results and Validate; Microsoft Learn, Manage and Monitor Costs for Microsoft Sentinel.",
      say: `Then measure four things. Start with coverage, and measure it against your own inventory. A console can't show you a device that it never saw. In this made-up example, the candidate tool reports a device called old nine, which isn't in the inventory. That isn't extra coverage. It's an inventory problem to fix. Next, detection. Record the misses as carefully as the hits. Then effort. Log the analysts' hours every day, because nobody remembers them accurately a month later. And last, cost. Use the log volume that you measured, not a vendor's estimate.`,
      detail: `The comparison matches short names, because some tools report full domain names; if two domains reuse a name, match on a shared device ID. Pass: every missing device has an explanation. Sentinel's billable volume comes from the Usage table query. Supports SI-4, AU-6 and CA-2; KSI-MLA-RVL and KSI-PIY-RIS.`,
      cite: ["sts-usage"], ref: "“Step 5”, Record the results and Validate",
    },
    {
      part: "How", title: "Gate 6: four outcomes, one signed record",
      body: [
        { table: { head: ["Outcome", "When"], w: [3.2, 8.95], rows: [
          ["Use the owned tool", "It supported every must"],
          ["Keep the specialist", "It supports a must the owned tool missed, or moving costs more than it saves"],
          ["Use both, divided", "Each covers something the other can't. Write down the boundary"],
          ["Neither", "Both missed a must. Go back to the shortlist"],
        ] }, pt: 15 },
        { callout: "a license already paid for is a reason to test a tool first. It isn't a reason to choose it.", label: "Remember: ", color: "teal", icon: "FaLightbulb" },
        { bullets: ["Try the cheap fixes and retest before calling something a gap", "State the losing option's best argument", "The authorizing official decides any gap left in a must"] },
      ],
      sources: "Sources: Guide, “Step 6,” gap record and selection decision record.",
      say: `Gate six is the decision. List every must-have that each tool missed. Try the cheap fixes first, such as a setting, or a feature you already license, and test again. Then there are four outcomes. Use the owned tool. Keep the specialist. Use both, with a written boundary between them. Or neither, and go back to the shortlist. A license that's already paid for is a reason to test a tool first. It isn't a reason to choose it. And a familiar console means retraining is a cost to count. It isn't a reason to skip the pilot. Write down the losing option's best argument too.`,
      detail: `The record carries the decision, the requirement and plan with dates, versions and FedRAMP IDs, coverage by platform, detection, effort, full cost over the same years with the renewal price, open gaps, the best argument for the other option, the overlap's retirement date and the next review. Validate: trace two results to their raw evidence files. Supports RA-3, CA-5 and CA-6; KSI-SCR-MIT with RA-3.`,
      cite: [], ref: "“Step 6”; “Record templates”",
    },
    {
      part: "How", title: "Gate 7: no day when nobody is watching",
      body: [
        { steps: [
          { title: "Overlap, then remove", text: "the new tool reports from a device before the old one leaves it" },
          { title: "Move the detections", text: "keep the rules that earned their place, and test each one after translation" },
          { title: "Give the old logs a home", text: "settle retention before the old SIEM is turned off" },
          { title: "Update the paperwork first", text: "logging plan, security plans, incident response plan, on-call guide" },
        ] },
        { callout: "on a server with tamper protection, Defender Antivirus can go from passive to active, but not back. Test the return path on one server first.", label: "Rollback: ", color: "red", icon: "FaTriangleExclamation" },
      ],
      sources: "Sources: Microsoft Learn, Migrate to Defender for Endpoint; Antivirus compatibility; Migrate Splunk detection rules.",
      say: `Gate seven. The main risk is a period when neither tool is watching. So overlap, then remove. The new tool must report from a device before the old one leaves it. Move the detections too, not only the agents. Microsoft's Splunk guidance advises against moving every rule blindly, and suggests a review of rules with no alerts in the past six to twelve months. Find a home for the old logs before you turn anything off. And test your rollback early. Microsoft Learn says that on a server with tamper protection on, Defender Antivirus can change from passive to active, but not back again.`,
      detail: `Move in rings with exit criteria. Microsoft's order for Defender for Endpoint: prepare, set up with Defender Antivirus passive, onboard, confirm, then uninstall the other product. Validate: rerun the coverage comparison at full scope, rerun the test list in production, and confirm no device has a day when neither tool reported. Supports CM-3, SI-4 and AU-11; KSI-CMT-LMC, KSI-MLA-RVL and KSI-MLA-OSM.`,
      cite: ["sts-switch", "sts-splunk", "sts-avcompat"], ref: "“Step 7”",
    },
    {
      part: "How", title: "Gate 8: leave nothing behind, then look again",
      body: [
        { cols: [
          [{ bullets: ["The agent, on every device", "Exclusions made for it", "Service accounts and API keys", "Firewall rules and SIEM connectors", "The agency's data, and proof of deletion", "The contract, before the notice date"], label: "Remove", color: "red" }],
          [{ bullets: ["Every year", "A renewal or a price change", "A change in FedRAMP status", "A new federal requirement", "A major incident"], label: "Reassess when", color: "teal" }],
        ] },
        { callout: "run the software query before the retirement as well. If it never found the product, an empty result proves nothing.", label: "Proof: ", color: "amber", icon: "FaTriangleExclamation" },
      ],
      sources: "Sources: Microsoft Learn, DeviceTvmSoftwareInventory; Guide, “Step 8” and “Dangers.”",
      say: `Gate eight. An old agent that's left running is still software with high privileges, still a cost, and no longer anyone's job. Remove it everywhere. Then remove what's easy to forget: the antivirus exclusions, where an attacker can hide, the service accounts, the keys, the firewall rules and the connectors. Get your data back, and get the vendor's written word that its copy was deleted. Then prove it. Query the software inventory before and after. If the first query never found the product, an empty second one proves nothing. Look at the decision again every year, and whenever the facts change.`,
      detail: `Query: DeviceTvmSoftwareInventory where SoftwareVendor has the retired vendor, summarized by device count; needs Defender Vulnerability Management data. If both tools stay, record why, who owns each and when that will be reviewed. Supports CM-8, AC-2 and MP-6; KSI-PIY-GIV and KSI-IAM-APM.`,
      cite: ["sts-tvm"], ref: "“Step 8”; “Dangers and how to avoid them”",
    },
    {
      part: "How", title: "What isn't verified, and where to start",
      body: [
        { cols: [
          [{ bullets: ["Security Copilot in GCC: not stated", "Other vendors' products side by side: check their own support terms", "Pass marks and 30 days: starting points, not federal values", "Nothing was run in a tenant"], label: "Not verified", color: "amber" }],
          [{ bullets: ["The **guide**: eight gates and three record templates", "The **developer workbook**: a read-only kit that checks the records", "The **learning path**: five modules with labs and knowledge checks"], label: "Where to go", color: "navy" }],
        ] },
        { callout: "find the contract with the nearest renewal or notice date, and start with that function.", label: "First step: ", color: "teal", icon: "FaLightbulb" },
      ],
      sources: "Sources: Guide, “What couldn't be verified,” “The pieces” and “The order of the gates”; Microsoft Learn, Security Copilot FAQ.",
      say: `Some things couldn't be verified. Microsoft's questions page doesn't say whether Security Copilot is available in G C C. Check each vendor's own support terms before you run products side by side. The example pass marks and the thirty days are starting points, not federal values. And nothing here was run in a tenant. The gates support federal requirements. Your assessor decides whether a control is satisfied. To go further, the guide has templates for the three records, the developer workbook has a kit that checks them, and the learning path has five modules. Where to start? Find the contract with the nearest renewal, and begin with that function.`,
      detail: `Also unverified: OMB's current software license directive (the law was read, the OMB documents that carry it out were not) and the exact text Learn gives for passive mode (one page says Passive, another Passive mode; accept either). Gates and requirements: the table in "Requirements and KSIs." KSIs are FedRAMP indicators for cloud providers; the agency uses them as a shared vocabulary.`,
      cite: ["sts-copilot", "sts-phase3"], ref: "“What couldn't be verified”; “The pieces”; “Requirements and KSIs”",
    },
  ],
});
