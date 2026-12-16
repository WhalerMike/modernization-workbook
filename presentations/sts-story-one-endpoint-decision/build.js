// Building Security Tool Selection — the story deck: one endpoint decision, followed through every chapter.
// Teaches the whole developer workbook (docs/project-plans/developer-workbooks/security-tool-selection/) through the one
// case its kit's fictional fixtures hold (examples/security-tool-selection/tests/fixtures): a contract for Fabrikam
// Endpoint that has to be renewed or ended, and an owned tool, Microsoft Defender for Endpoint, that is switched off.
// Every terminal slide shows the chapter's real Lab 1 output (data/kit-captures/sts/). The result is fictional and says
// nothing about a real product. Laid out with ../_build/devwb.js in page mode; cite names are the chapters' footnotes.
// Build (Git Bash): source /c/tmp/deckenv.sh && DATECODE="…" node presentations/sts-story-one-endpoint-decision/build.js
const D = "docs/project-plans/developer-workbooks/security-tool-selection/";
require("../_build/devwb.js")({
  workbook: "sts", dir: __dirname,
  pages: [D + "01-what-the-agency-owns.md", D + "02-the-requirement-and-the-pilot-plan.md", D + "03-the-shortlist-and-fedramp.md",
    D + "04-coverage-against-the-inventory.md", D + "05-detections-effort-and-cost.md", D + "06-gaps-and-the-decision.md",
    D + "07-the-change-and-the-retirement.md", D + "08-reassessment-and-evidence.md", D + "09-deploying-to-test-and-production.md"],
  base: "STS_Story_One_Endpoint_Decision",
  series: "Building Security Tool Selection — One Endpoint Decision",
  title: "One Endpoint Decision",
  deckTitle: "One endpoint decision, every check",
  subtitle: "Building Security Tool Selection — one fictional case, followed through every chapter",
  map: "100 days to notice · a rigged requirement · the wrong edition · a hidden zero · a late isolation · wrong numbers · an unwatched device · a new plan",
  slides: [
    {
      say: `Welcome to the story deck for Building Security Tool Selection. We'll follow one fictional decision through all nine chapters. An agency runs an endpoint tool called Fabrikam Endpoint, and its contract is coming up. The agency also owns Microsoft Defender for Endpoint, inside a license, and has never switched it on. Which one should it use? Every output on these slides is what the kit really printed. But the data is made up, so the result says nothing about a real product. The workbook is a draft, waiting for the editor's review.`,
      detail: `The case lives in examples/security-tool-selection/tests/fixtures. Fabrikam, Northwind, Litware, Proseware and Tailspin are fictional vendors. The results for Microsoft Defender for Endpoint in the fixtures are invented too. The kit reads records and compares them; it changes nothing, and it recommends no product.`,
      cite: [], ref: "the workbook index; the nine chapters",
    },
    {
      part: "Why", title: "The choice is easy to rig by accident",
      body: [
        { lead: "Nobody in this case cheats. The records still have mistakes that could tilt the answer." },
        { steps: [
          { title: "Before the pilot", text: "a tool nobody listed, a requirement that names today's product, a listing for the wrong edition" },
          { title: "During the pilot", text: "a total that hides a zero, a retest that hides a miss, hours that can't be compared" },
          { title: "At the decision", text: "two wrong numbers, and a signature before the test ended" },
          { title: "Afterwards", text: "a device nobody watched, a key that still works, a fact that changed" },
        ] },
        { callout: "the kit checks the records. People make the decision.", label: "The split: ", color: "teal", icon: "FaLightbulb" },
      ],
      sources: "Sources: Building Security Tool Selection, Chapters 01–09; the kit's fixtures (fictional).",
      say: `Why check the records at all? Because this kind of choice is easy to tilt by accident. Nobody in our case cheats. But the records have mistakes that could push the answer one way. Before the pilot, someone writes a requirement around today's product. During it, a good total hides a zero. At the decision, two numbers are wrong. And afterwards, a device goes two days with nobody watching. The kit's job is to catch those mistakes while they're still cheap to fix. It checks records. People still make the decision.`,
      detail: `The planted mistakes, by chapter: 01 an unregistered plan and a tool with no owner; 02 EDR-2 names a product, EDR-3 has no pass mark; 03 the wrong edition and an unflagged candidate; 04 no Linux coverage for today's tool; 05 two active antivirus products and one-sided hours; 06 two wrong numbers and an early signature; 07 two unwatched days, an untested rule and a log with no home; 08 an unlogged trigger.`,
      cite: [], ref: "each chapter's “Lab 1”",
    },
    {
      part: "What", title: "Scene 1: 100 days to the notice date",
      body: [
        { terminal: "01-4", lines: "2,5-6,13,20,23" },
        { bullets: ["**Owned but off:** the license for the other tool is already paid for", "**PL-04:** the agency owns a plan that its own register doesn't list", "**TL-01:** the notice date sets the deadline for everything after this"] },
      ],
      sources: "Sources: Building Security Tool Selection, Ch 01, “Lab 1”; Microsoft Learn, List subscribedSkus and service plan identifiers.",
      say: `Scene one, June twenty-second. The kit compares the agency's tool register with its licenses. For endpoint detection, it says owned, but off. Fabrikam is active, and the licenses also include Defender for Endpoint. Two lines fail. The agency owns a cloud app security plan that isn't in its register at all. And the vulnerability scanner has no owner. But the line that matters most is a warning. One hundred days to the notice date for Fabrikam. After that, the agency loses the choice. So the pilot, the decision and the paperwork all have to fit in a hundred days.`,
      detail: `WINDEFATP is the service plan for Microsoft Defender for Endpoint. The license list comes from Microsoft Graph's subscribedSkus; plan names from Microsoft's published identifiers. The kit's four marks: one tool, overlap, owned but off, nothing. FN-07 and FN-10 also show overlaps (SIEM and privileged access), which the guide would take one at a time. TL-01 counts whole days from June 22 to the notice date.`,
      cite: ["sts01-sku", "sts01-plans", "sts01-status"], ref: "Chapter 01, “The code,” “Lab 1”",
    },
    {
      part: "What", title: "Scene 2: a requirement that had a favorite",
      body: [
        { terminal: "02-3", lines: "1,3-4,6-7,9-10" },
        { callout: "“alert as well as Fabrikam Endpoint” makes today's tool the pass mark. The signed version says “alert on each agreed test technique.”", label: "The fix: ", color: "teal", icon: "FaLightbulb" },
      ],
      sources: "Sources: Building Security Tool Selection, Ch 02, “Lab 1.” Fixture data.",
      say: `Scene two. The first draft of the requirement. Look at the second line: alert as well as Fabrikam Endpoint. It sounds reasonable. But it makes today's product the pass mark, so today's product can't lose. The kit fails it, because it names a vendor. It also fails a requirement with no pass mark, and one with no source. And the pilot plan quotes an older version of the record, which shows as a different hash. The signed version fixes all of it. One warning, though. A script can find a product's name. It can't find a description that only one product fits. For that, you need a reader from outside the project.`,
      detail: `The kit hashes the requirement record; the pilot plan quotes that hash, so changing a pass mark after signing shows as PLAN-03. The signed record was dated June 8, the plan June 15, and the pilot started June 22; 39 days against a 30-day minimum in the settings. The signed run prints 11 pass, 0 fail.`,
      cite: [], ref: "Chapter 02, “The code,” “What it leaves to you,” “Lab 1”",
    },
    {
      part: "What", title: "Scene 3: the right vendor, the wrong edition",
      body: [
        { terminal: "03-3", lines: "2-7" },
        { bullets: ["**Proseware:** a certified ID, but for the commercial edition, not the one on the quote", "**Tailspin:** still in process, and nobody told the authorizing official", "Both were dropped for written reasons: one can't isolate a device, the other won't be certified in time"] },
      ],
      sources: "Sources: Building Security Tool Selection, Ch 03, “Lab 1”; FedRAMP Marketplace product data (the fixtures' IDs are fictional).",
      say: `Scene three. Four candidates, and the kit looks each one up in FedRAMP's listing data. Two are fine. Proseware has a real problem that's easy to miss. Its I D is certified, but it belongs to the commercial edition. The quote is for the government edition. Tailspin is still in process, and nobody flagged that to the authorizing official. Neither problem ends the story by itself. In the final list, Proseware is dropped because it can't isolate a device, and Tailspin because it won't be certified in time for the pilot. Those reasons stay in the file. So the shortlist is the owned tool, and today's tool.`,
      detail: `In the live data, the kit reads the public products.json; in the lab it reads a fictional snapshot. The check compares the offering's name with the one on the quote, its status and its class. The final run prints 3 pass, 0 fail, with the two dropped candidates as Info lines.`,
      cite: ["sts03-mkt"], ref: "Chapter 03, “The code,” “Lab 1”",
    },
    {
      part: "Who", title: "Who is in the room",
      body: [
        { cards: [
          { title: "Pilot lead", text: "Keeps the rules fixed and the evidence complete", color: "navy" },
          { title: "Two analysts", text: "Work both consoles, and log their hours each day", color: "teal" },
          { title: "CISO", text: "Signs the requirement first and the decision last", color: "amber" },
          { title: "Authorizing official", text: "Accepts, or refuses, any gap in a must", color: "red" },
        ] },
        { lead: "Check yourself: both tools are about to be measured on 12 devices. Before you see the result, what would make the totals misleading?" },
      ],
      sources: "Sources: Security Tool Selection: An Implementation Guide, “Who does what”; Building Security Tool Selection, Ch 04–06.",
      say: `Before the pilot, look at who is in the room. The pilot lead keeps the rules fixed. Two analysts work both consoles, and write down their hours each day. The C I S O signs the requirement before the pilot, and the decision after it. And the authorizing official accepts, or refuses, any gap that's left in a must-have. Now a question for you. Both tools are about to be measured on the same twelve devices. What could make the two totals misleading? Think about it for a moment. The answer is in the next scene.`,
      detail: `Answer, given in scene 4: a total hides its platforms. Today's tool covers 83.3% overall and 0% of Linux. The roles come from the guide's RACI; the platform owner, the ISSO and contracting staff have the roles the guide's table gives them.`,
      cite: [], ref: "the guide, “Who does what”; Chapter 04, “Lab 1”",
    },
    {
      part: "How", title: "Scene 4: 83.3% that hides a zero",
      body: [
        { terminal: "04-4", lines: "2-11" },
        { bullets: ["Today's tool covers no Linux servers at all. Its total doesn't say so", "The owned tool misses one workstation that stopped reporting", "It also reports a device the inventory doesn't have. That isn't extra coverage"] },
      ],
      sources: "Sources: Building Security Tool Selection, Ch 04, “Lab 1”; Microsoft Learn, DeviceInfo table and runHuntingQuery. Fixture data.",
      say: `Scene four, and the answer. A total hides its platforms. Fabrikam covers ten of twelve devices, or eighty-three point three percent. That doesn't sound terrible. But read down the table. Linux: zero. Two servers with no agent at all. The owned tool covers eleven of twelve, and the one it misses is a workstation that has stopped reporting. The pass mark is ninety percent, so Fabrikam misses a must-have. The owned tool also reports a device called old nine, which isn't in the inventory. Don't count that as a bonus. It means that the inventory is wrong, and somebody has to fix it.`,
      detail: `EDR-1 is a must with a pass mark of 90; EDR-5 (Linux) is a should with a pass mark of 100. Devices not seen within the settings' 7 days count as stale, not covered. Device names in the kit: ws-006 stale, lnx-01 and lnx-02 not covered by today's tool, old-09 not in the inventory. Percentages are rounded down, so a tool can't reach a pass mark by rounding.`,
      cite: ["sts04-devinfo", "sts04-hunt"], ref: "Chapter 04, “The code,” “Lab 1”",
    },
    {
      part: "How", title: "Scene 5: 22 minutes to isolate a device",
      body: [
        { terminal: "05-3", lines: "2,5,9-10,13,15" },
        { bullets: ["**T4:** the pass mark is 15 minutes. The owned tool took 22, so it misses a must", "**T2:** it passed on the second run. The first miss stays in the record", "**AVMODE:** one device had two active antivirus products", "**EFFORT:** only one analyst used the owned tool, so the hours can't be compared"] },
      ],
      sources: "Sources: Building Security Tool Selection, Ch 05, “Lab 1”; Microsoft Learn, Antivirus compatibility; Defender alongside other solutions. Fixture data.",
      say: `Scene five. Now the owned tool gets its bad news. An analyst asks it to isolate a workstation, and it takes twenty-two minutes. The pass mark is fifteen. So it misses a must-have too. Look at the smaller findings as well, because each one protects the comparison. One test passed only on the second run, and the first miss stays in the record. One device had two active antivirus products, which Microsoft advises against. And one analyst never opened the new console. So eleven and a half hours against twelve isn't a fair comparison. It looks like a tie, and it isn't one.`,
      detail: `T1 to T5 are the plan's tests. AMRunningMode Normal on ws-003 means a second active antivirus; the plan allows passive mode. Hours: 11.5 on 4 days with one analyst, 12.0 on 4 days with two. Cost over three years: 33,200 for the owned tool with an estimated ingestion volume (a warning), and 77,000 for today's tool. All figures are fictional.`,
      cite: ["sts05-av", "sts05-sxs", "sts05-cost"], ref: "Chapter 05, “The code,” “Lab 1”",
    },
    {
      part: "How", title: "Check: both tools missed a must. Now what?",
      body: [
        { lead: "The owned tool isolates too slowly. Today's tool leaves two Linux servers uncovered. What can the agency do?" },
        { cards: [
          { title: "A", text: "Nothing. Both failed, so start again", color: "navy" },
          { title: "B", text: "Choose one, if each gap has a complete record and an approver", color: "teal" },
          { title: "C", text: "Choose the cheaper one and note the gap later", color: "amber" },
        ] },
      ],
      sources: "Sources: Building Security Tool Selection, Ch 06; Security Tool Selection: An Implementation Guide, “Step 6.”",
      say: `Here's the check. Both tools have missed a must-have, but not the same one. The owned tool isolates too slowly. Today's tool leaves two Linux servers uncovered. What can the agency do now? A: nothing, both failed, so start again. B: choose one, if each gap has a complete record and someone with the authority to accept it. Or C: choose the cheaper one, and write the gap down later. Pause here if you'd like to think. The next scene opens with the answer.`,
      detail: `Answer: B, explained on the next slide. "Neither" (A) is also a legitimate outcome in the guide when both miss a must, but it isn't the only one. C fails the kit's DEC-02, which needs a complete gap record for every missed must before the decision.`,
      cite: [], ref: "Chapter 06, “The code”; the guide, “Step 6”",
    },
    {
      part: "How", title: "Scene 6: the draft that didn't add up",
      body: [
        { terminal: "06-5", lines: "4-8" },
        { table: { head: ["", "Musts missed", "Coverage", "Cost, three years"], w: [3.2, 2.8, 2.6, 3.55], rows: [
          ["Owned tool", "EDR-3, isolation", "91.6%", "33,200"],
          ["Today's tool", "EDR-1, coverage", "83.3%", "77,000"],
        ] }, pt: 13 },
        { callout: "Linux coverage now, and a slow isolation accepted until a review date.", label: "The signed decision: ", color: "teal", icon: "FaLightbulb" },
      ],
      sources: "Sources: Building Security Tool Selection, Ch 06, “Lab 1.” Fictional data: not a finding about any real product.",
      say: `The answer is B. Starting again is allowed, but it isn't the only choice. The draft decision picks the owned tool, and then fails four checks. The gap record has no compensating control, and no approver. The coverage is written as ninety-five percent, and the run says ninety-one point six. The other tool's cost is too low. And it was signed before the pilot ended. In the corrected record, the C I S O still picks the owned tool. The authorizing official accepts the slow isolation, with a compensating control, until January. The answer didn't change. But now every number can be traced, and somebody has accepted the risk by name.`,
      detail: `Draft errors: coverage 95 against the run's 91.6; cost 59,000 against the run's 77,000; signed July 20, before the pilot ended on July 31; no best argument for the other option; GAP-1 incomplete. The signed record is dated August 10, 2026, with GAP-1 accepted by the authorizing official and reviewed by January 31, 2027; next review August 10, 2027. The fictional result isn't evidence about any real product.`,
      cite: [], ref: "Chapter 06, “The code,” “Lab 1”",
    },
    {
      part: "How", title: "Scene 7: two days with nobody watching",
      body: [
        { cols: [
          [{ terminal: "07-3", lines: "2-4" }],
          [{ terminal: "07-5", lines: "2,7-8" }],
        ] },
        { bullets: ["**ws-004:** neither tool reported on September 16 and 17", "One rule was moved and never tested. One log had no home after the change", "One install, one working API key and one firewall rule with no proof were left behind"] },
      ],
      sources: "Sources: Building Security Tool Selection, Ch 07, “Lab 1”; Microsoft Learn, Migrate to Defender for Endpoint; DeviceTvmSoftwareInventory. Fixture data.",
      say: `Scene seven. The change, in September. One workstation has two days when neither tool reported. That's the gap to avoid. Microsoft's own order for this move puts the uninstall last. One detection rule was moved, but never tested. One log has nowhere to live, although it has to be kept until March. Then the retirement, in October. The kit still finds one install. An A P I key still works. And a firewall rule is marked done, with no evidence. That last one is worth remembering. Done isn't a fact until someone can show it.`,
      detail: `CHG-01 ws-004, September 16 and 17. CHG-02 "Macro starts a shell" not tested in the new tool. CHG-03 the device timeline, kept until March 31, 2027. RET-01 10 installs before and 1 now; RET-06 the ticketing connector's key is still there; RET-07 the outbound rule marked done on October 6 with no evidence. An empty software result counts only if the same query found the product before.`,
      cite: ["sts07-switch", "sts07-rules", "sts07-tvm", "sts07-hunt"], ref: "Chapter 07, “The code,” “Lab 1”",
    },
    {
      part: "How", title: "Scene 8: the facts changed, so look again",
      body: [
        { terminal: "08-3", lines: "2-3" },
        { terminal: "08-5" },
        { bullets: ["**TRG-01:** a certification class changed, and someone logged it", "**TRG-02:** the licenses now include a new security plan, and nobody logged it", "Every run leaves a hashed record, chained to the one before"] },
      ],
      sources: "Sources: Building Security Tool Selection, Ch 08, “Lab 1”; FedRAMP Marketplace product data. Fixture data.",
      say: `Scene eight. Months later, the kit compares a new export with the approved one. Two facts have changed. The owned tool's FedRAMP class is different, and that's already in the trigger log, so it passes. But the licenses now include a plan for insider risk, and that isn't in the log. That puts the agency back where it started: owned, but off. Except that this time, somebody knows. The case also leaves evidence. Each run writes a record with a hash, and each record points to the one before it. If someone edits a result later, the chain shows it.`,
      detail: `In the fixtures, the offering moved from Class C to Class D; the trigger log names it. INSIDER_RISK is a service plan in the newer snapshot that isn't in the trigger log. The case run wrote eight evidence records; the check prints 38 files matching SHA256SUMS and an unbroken chain of 8 records. The failures from the earlier scenes stay in the records on purpose.`,
      cite: ["sts08-mkt"], ref: "Chapter 08, “The code,” “Lab 1”",
    },
    {
      part: "How", title: "Scene 9: schedule the watching, not the choice",
      body: [
        { cols: [
          [{ bullets: ["The read-only export and the reassessment", "Test first, with a dry run, then production", "A certificate for sign-in, never a stored secret"], label: "On a schedule", color: "teal" }],
          [{ bullets: ["The requirement and its pass marks", "The decision, and any accepted gap", "The change and the retirement"], label: "Stays with people", color: "navy" }],
        ] },
        { terminal: "09-4" },
      ],
      sources: "Sources: Building Security Tool Selection, Ch 09; Microsoft Learn, Connect-MgGraph and List subscribedSkus; FedRAMP Marketplace data.",
      say: `The last scene is about what to automate. Only one part of this goes on a schedule: the read-only export, and the check for changed facts. It signs in with a certificate, and never with a stored secret. Set it up in a test tenant first, with a dry run. The choice itself stays with people. So do the requirement, the accepted gaps and the retirement. The tests for the deployment scripts pass here, but they use stand-ins. Nobody has run this in a real tenant yet, and the chapter says so.`,
      detail: `The deployment uses preflight, a scheduled run and dry-run modes, with settings per environment. The permissions are read-only: LicenseAssignment.Read.All for the license list. The FedRAMP listing is public. The 11 deployment tests run against stand-ins.`,
      cite: ["sts09-connect", "sts09-sku", "sts09-mkt"], ref: "Chapter 09, “The code,” “Lab 1”",
    },
    {
      part: "How", title: "Run it yourself",
      body: [
        { steps: [
          { title: "Run the case", text: "Lab 1 in Chapters 01 to 09 needs PowerShell 7 and Pester, and no tenant" },
          { title: "Find the mistakes", text: "read each output before you read the chapter's explanation" },
          { title: "Use your own records", text: "start with the tool whose notice date comes first" },
        ] },
        { callout: "the kit supports an agency's evidence. The assessor decides whether a control is satisfied, and the agency decides which tool to use.", label: "What it can't do: ", color: "amber", icon: "FaTriangleExclamation" },
      ],
      sources: "Sources: Building Security Tool Selection, index; Security Tool Selection: An Implementation Guide, “The order of the gates.”",
      say: `Now it's your turn. Every lab you've seen runs on a laptop, with no tenant. Run it, and try to find each mistake before you read the explanation. Then use your own records, and start with the tool whose notice date comes first. Remember what the kit can't do. It can't tell you which tool to buy, and it doesn't satisfy a control. What it can do is show whether your test was fair, whether your numbers are right, and whether anyone was left unwatched. The rest is up to your people. Thanks for watching.`,
      detail: `Kit: examples/security-tool-selection, also packaged as security-tool-selection-code.zip. Gate and requirement pairs are in the guide's "Requirements and KSIs" table.`,
      cite: [], ref: "the workbook index",
    },
  ],
});
