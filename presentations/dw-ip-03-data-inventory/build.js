// Building Information Protection, Chapter 03 — The Data Inventory: the narrated tour.
// Every fact comes from docs/project-plans/developer-workbooks/information-protection/03-the-data-inventory.md;
// cite names are that chapter's footnotes. Layout and notes: ../_build/devwb.js.
// The inventory capture (03-4) is shown without its first class's rows: that class's sensitive information type
// name matches the build's neutrality list, so the slide states those counts from the step 1 capture instead.
// Build (Git Bash): source /c/tmp/deckenv.sh && DATECODE="…" node presentations/dw-ip-03-data-inventory/build.js
require("../_build/devwb.js")({
  workbook: "ip", chapter: 3, dir: __dirname,
  base: "DW_IP_03_Data_Inventory",
  title: "The Data Inventory",
  map: "Why a register needs checking · what the guide gives · what it leaves · the register as data · the INV rows · who · two labs · facts · evidence · dangers",
  slides: [
    {
      say: `Welcome to Building Information Protection, a developer workbook in the Federal Modernization Workbook. This is Chapter 3: the data inventory. A class nobody owns, or one the tenant has no way to find, is a label waiting to be applied to nothing. So this chapter checks the class register against the tenant's own type catalog, and counts where the content is, so the rollout can start where the data is. We'll start from the guide's Validate step, read how the kit checks the register and summarizes the counts, then walk two labs, the facts, the evidence and the dangers. The chapter has been reviewed and approved, and the code is illustrative, tested against fixtures.`,
      detail: `The code behind the inventory in the guide's G1 Classes, decisions and inventory. Information Protection, Chapter 01 (find where the data already is) exports the type catalog and pages through content explorer one type at a time. You read how Invoke-IpInventory checks the class register against the catalog and summarizes the counts the export took. Lab 1 finds the fixtures' two faults; Lab 2 counts a test tenant. Review status: approved (last reviewed December 2, 2026).`,
      cite: [],
      ref: "Opening; “In this chapter”",
    },
    {
      part: "Why", title: "Why check the class register",
      body: [
        { lead: "A class nobody owns, or one the tenant has no way to find, is a label waiting to be applied to nothing." },
        { cols: [[{ bullets: [
          "Whether each class has an owner and a label",
          "Whether every type that finds it exists in the tenant",
          "How much content those types find in Exchange, OneDrive and SharePoint",
        ], label: "By the end of the chapter you can say, for each class", color: "navy", pt: 14 }], [{ bullets: [
          "The developer who supports the policy owners' class register",
        ], label: "Who it's for", color: "teal", pt: 14 }]] },
      ],
      sources: "Sources: Chapter 03, opening, “Goal and audience.”",
      say: `Why check the register at all? Because a class nobody owns, or one the tenant has no way to find, is a label waiting to be applied to nothing. The register can look complete on paper and still name a type the tenant doesn't have. So by the end of this chapter you can say, for each class, whether it has an owner and a label, whether every type that finds it exists in the tenant, and how much content those types find in Exchange, OneDrive and SharePoint. It's for the developer who supports the policy owners' class register.`,
      detail: `Goal and audience: for the developer who supports the policy owners' class register. By the end you can say, for each class, whether it has an owner and a label, whether every type that finds it exists in the tenant, and how much content those types find in Exchange, OneDrive and SharePoint. You need PowerShell 7.1 or later with Pester 5 for Lab 1.`,
      cite: [],
      ref: "Opening; “Goal and audience”",
    },
    {
      part: "Why", title: "What the guide's Validate step gives you",
      body: [
        { steps: [
          { title: "Export the type catalog", text: "Get-DlpSensitiveInformationType to a CSV" },
          { title: "Count one type in one workload", text: "Export-ContentExplorerData" },
          { title: "The pass", text: "Every type the register names is in the catalog, and a count returns for each" },
        ], pt: 14 },
        { callout: "Information Protection, Chapter 01's paging loop exports the items themselves, when an owner asks for them.", label: "The items: ", icon: "FaBook", color: "teal" },
      ],
      sources: "Sources: Chapter 03, “What the guide gives you”; the guide's G1 Validate.",
      say: `Start from what the guide already gives you. Its first gate's Validate step exports the sensitive information type catalog to a file, and counts one type in one workload with Export Content Explorer Data. The pass is that every type the register names is in the catalog, and a count returns for each. And the book Information Protection has a paging loop, in its data inventory chapter, that exports the items themselves.`,
      detail: `G1's Validate exports Get-DlpSensitiveInformationType to a CSV and counts one type in one workload with Export-ContentExplorerData; the pass is that every type the register names is in the catalog and a count returns for each. Information Protection, Chapter 01's paging loop (find where the data already is) exports the items themselves.`,
      cite: [],
      ref: "“Start with the guide's Validate step” — “What the guide gives you”",
    },
    {
      part: "What", title: "What the Validate step leaves to you",
      body: [
        { table: { head: ["The gap", "What the kit does"], w: [3.0, 9.15], rows: [
          ["The register as data", "The class register is a document; the check needs it as rows"],
          ["Counts, not items", "The rollout needs to know where to start, not every file name: the kit keeps TotalCount per type and workload, and leaves the item export to the book's paging loop when an owner asks"],
          ["GCC", "Content explorer is available in GCC; Teams data in content explorer is in development, so the counts cover Exchange, OneDrive and SharePoint"],
        ] }, pt: 13 },
      ],
      sources: "Sources: Learn, Plan for Microsoft Purview solutions – GCC deployments. Chapter 03, “What it leaves to you.”",
      say: `What does that leave to you? First, the register as data. The class register is a document, and the check needs it as rows. Second, counts, not items. The rollout needs to know where to start, not every file name, so the kit keeps the total count per type and workload, and leaves the item export to the book's paging loop when an owner asks for it. Third, G C C. Microsoft Learn's G C C deployment plan says content explorer is available, and Teams data in content explorer is in development. So the counts cover Exchange, OneDrive and SharePoint.`,
      detail: `What it leaves to you. The register as data: the class register is a document; the check needs it as rows. Counts, not items: the rollout needs to know where to start, not every file name. The kit keeps TotalCount per type and workload, and leaves the item export to Information Protection, Chapter 01 when an owner asks for it. GCC: content explorer is available in GCC; Teams data in content explorer is in development (the guide's government cloud availability table), so the counts cover Exchange, OneDrive and SharePoint.`,
      cite: ["ip03-gcc"],
      ref: "“What it leaves to you”",
    },
    {
      part: "What", title: "The class register as data",
      body: [
        { table: { head: ["Column", "What it holds"], w: [2.4, 9.75], rows: [
          ["class", "The class name"],
          ["owner", "A role"],
          ["label", "The sensitivity label for the class"],
          ["sits", "The sensitive information type names that find it, separated by ;"],
        ] }, pt: 14 },
        { callout: "with reads.inventory on, the export (Chapter 02) counts each type the catalog has, in each workload.", label: "Counts: ", icon: "FaTableList", color: "teal" },
      ],
      sources: "Sources: examples/information-protection templates/class-register.csv. Chapter 03, “The code.”",
      say: `Here's the register as data. The template class register has four columns: the class, its owner, which is a role, its label, and the sensitive information types that find it, separated by semicolons. With the inventory read turned on in the settings, the export from Chapter 2 counts each type the catalog has, in each workload. So by the time the inventory check runs, the counts are already in the snapshot.`,
      detail: `templates/class-register.csv has four columns: class, owner (a role), label, and sits (the type names, separated by ;). With reads.inventory on, the export (Chapter 02) counts each type the catalog has, in each workload.`,
      cite: [],
      ref: "“The code”",
    },
    {
      part: "What", title: "The inventory check: one row per class",
      body: [
        { table: { head: ["Row", "When"], w: [1.6, 10.55], rows: [
          ["Fail", "The class has no owner or no label, or names a type that isn't in the tenant's catalog: a misspelling, a type never imported, a type for another cloud"],
          ["Warn", "The class names no type: it is labeled by default or by hand, not found by detection, which is a decision for the owner to record"],
          ["Pass", "Otherwise, with the total and the count per workload"],
        ] }, pt: 13.5 },
        { lead: "inventory.csv keeps one row per class, type and workload. Tag ch03 in tests/Kit.Tests.ps1 checks the two faults and the counts." },
      ],
      sources: "Sources: examples/information-protection (Invoke-IpInventory, tests/Kit.Tests.ps1). Chapter 03, “The code.”",
      say: `The inventory check writes one row per class. It fails when the class has no owner or no label, or names a type that isn't in the tenant's catalog. That could be a misspelling, a type never imported, or a type for another cloud. It warns when the class names no type at all: the class is labeled by default or by hand, not found by detection, and that's a decision for the owner to record. Otherwise it passes, with the total and the count per workload. A second file, the inventory file, keeps one row per class, type and workload, and the chapter's test checks the two faults and the counts.`,
      detail: `Invoke-IpInventory writes one INV-nn row per class. Fail when the class has no owner or no label, or names a type that isn't in the tenant's catalog (a misspelling, a type never imported, a type for another cloud). Warn when the class names no type: it is labeled by default or by hand, not found by detection, which is a decision for the owner to record. Pass otherwise, with the total and the count per workload. inventory.csv keeps one row per class, type and workload. Tag ch03 in tests/Kit.Tests.ps1 checks the two faults and the counts.`,
      cite: [],
      ref: "“The code”",
    },
    {
      part: "Who", title: "Who owns the classes, who keeps the count",
      body: [
        { cards: [
          { title: "Policy owners", text: "Own the class register; fix a failing row (owner, label or type name); record a decision for a class found by default labeling", color: "navy" },
          { title: "Developer", text: "Supports the register: the template, the inventory check and its test", color: "teal" },
          { title: "ISSO", text: "Keeps inventory.csv with its date, and the class register", color: "amber" },
        ], pt: 13.5 },
        { callout: "content explorer counts are a snapshot of what the service had classified when the export ran: read them as “where to start”, not as an exact census.", label: "Illustrative code: ", icon: "FaFileShield", color: "red" },
      ],
      sources: "Sources: Chapter 03, “Goal and audience,” “The code,” the “Illustrative code” callout, “Lab 2,” “Federal requirements and evidence.”",
      say: `Who's involved? The policy owners own the class register. A failing row is a register fix for them, an owner, a label or a type name, and a class found by default labeling is a decision for them to record. The developer supports the register: the template, the inventory check and its test. And the security officer keeps the inventory file with its date, and the class register. One caution: Lab 1 reads fictional fixtures, and content explorer counts are a snapshot of what the service had classified when the export ran. Read them as where to start, not as an exact census.`,
      detail: `Audience: the developer who supports the policy owners' class register. The code: a class that names no type is a decision for the owner to record. Lab 2: a failing row is a register fix (owner, label or type name) for the policy owner. Federal requirements and evidence: the ISSO keeps inventory.csv with its date, and the class register. Illustrative code: Lab 1 reads fictional fixtures. Content explorer counts are a snapshot of what the service had classified when the export ran: read them as "where to start", not as an exact census. The kit hasn't been run against a production tenant.`,
      cite: [],
      ref: "“Goal and audience”; the “Illustrative code” callout; “Lab 2”",
    },
    {
      part: "How", title: "Lab 1: run the inventory check",
      body: [
        { terminal: "03-3" },
        { lead: "INV-02 fails on a type the tenant doesn't have; its ITIN counts are still there. INV-03 fails: no owner. INV-04 warns: found by the default label, not detection." },
      ],
      sources: "Sources: examples/information-protection (fictional fixtures). Chapter 03, “Lab 1: fixtures, no tenant,” step 1.",
      say: `Lab 1 needs PowerShell 7 with Pester, in the kit's folder, with a results folder for this run. Step 1 runs the inventory check on the November snapshot. The privacy class passes, with 5,576 items, most of them in SharePoint. The special tax class fails: it names Federal Tax Account Number, a type the tenant doesn't have, so the export didn't count it, though its taxpayer identification number counts are still there. The case records class fails because it has no owner. And the internal class warns: it's found by the default label, not by detection. One pass, two fail, one other.`,
      detail: `You need PowerShell 7.1 or later with Pester 5. Set-Location C:\\FMWLabs\\information-protection-code\\information-protection, then make the run folder $Run. Step 1: ./Invoke-IpInventory.ps1 -SettingsPath tests/fixtures/settings.lab.json -SnapshotPath tests/fixtures/snapshots/2026-11-24 -OutputPath "$Run/inventory" -AsOf 2026-11-24T12:00:00Z. INV-02 fails: the tax class names Federal Tax Account Number, which the tenant doesn't have, so the export didn't count it; its ITIN counts are still there. INV-03 fails: the case-records class has no owner. INV-04 warns: INTERNAL is found by the default label, not detection. inventory: Fail (1 pass, 2 fail, 1 other).`,
      cite: [],
      ref: "“Lab 1: fixtures, no tenant,” step 1",
    },
    {
      part: "How", title: "Lab 1: where the content is, and the test",
      body: [
        { terminal: "03-4" },
        { cols: [[{ callout: "most of the Social Security numbers are in SharePoint (3,874), so the first auto-labeling batch in Chapter 06 is SharePoint sites.", label: "Where to start: ", icon: "FaRoute", color: "teal" }], [{ terminal: "03-5" }]], split: 0.62 },
      ],
      sources: "Sources: examples/information-protection (inventory.csv; tests/Kit.Tests.ps1). Chapter 03, “Lab 1: fixtures, no tenant,” steps 2 and 3.",
      say: `Step 2 reads where the content is: one row per class, type and workload. Most of the privacy class's Social Security numbers, 3,874 of them, are in SharePoint. That's why the first auto-labeling batch, in Chapter 6, is SharePoint sites. The case records class is the same shape: almost all of it in SharePoint, none in Exchange. Step 3 runs the chapter's test: one passes, none fail. The run's results stay in its own folder; there's nothing to clean up.`,
      detail: `Step 2: Import-Csv "$Run/inventory/inventory.csv" | Format-Table -AutoSize. The first three rows are the CUI-PRIVACY class's type, U.S. Social Security Number (SSN), in EXO (412), ODB (1290) and SharePoint (3874), the same counts INV-01 prints. The chapter: most of that type's matches are in SharePoint (3,874), so the first auto-labeling batch in Chapter 06 is SharePoint sites. Step 3: Invoke-Pester -Path tests/Kit.Tests.ps1 -TagFilter ch03 -Output None -PassThru | Select-Object PassedCount, FailedCount. Expected: 1 passed, 0 failed. After the steps: Get-ChildItem C:\\FMWLabs\\results\\information-protection-03\\lab1 -Name.`,
      cite: [],
      ref: "“Lab 1: fixtures, no tenant,” steps 2 and 3",
    },
    {
      part: "How", title: "Lab 2: count a test tenant",
      body: [
        { steps: [
          { title: "Export with the counts", text: "./Export-IpBaseline.ps1 -SettingsPath <settings-file> -OutputPath <output-folder>/snapshot" },
          { title: "Run the inventory check", text: "./Invoke-IpInventory.ps1 -SettingsPath <settings-file> -SnapshotPath <output-folder>/snapshot -OutputPath <output-folder>/inventory" },
          { title: "Read the rows", text: "Each class's row shows where its content is; a failing row is a register fix (owner, label or type name) for the policy owner" },
          { title: "Back it out", text: "Nothing changed in the tenant: Remove-Item -Recurse -Force <output-folder>, if you don't keep it" },
        ], pt: 13 },
        { callout: "a test tenant, never production, with test content holding a built-in type, such as the Social Security number type (test values your security team keeps for DLP tests, never real numbers); Content Explorer List viewer as well as the read roles; settings with reads.inventory true and inputs.classRegister.", label: "Where: ", icon: "FaTriangleExclamation", color: "red" },
      ],
      sources: "Sources: examples/information-protection (Export-IpBaseline, Invoke-IpInventory). Chapter 03, “Lab 2: a test tenant.”",
      say: `Lab 2 uses a test tenant, never production, with some test content that holds a built-in type, such as the Social Security number type, using test values your security team keeps for D L P tests, never real numbers. The account needs the Content Explorer List viewer role as well as the read roles. Your settings file turns the inventory read on and names your test register. Step 1 exports with the counts. Step 2 runs the inventory check. Each class's row shows where its content is, and a failing row is a register fix for the policy owner: an owner, a label or a type name. Nothing changed in the tenant, so backing out is deleting the folder if you don't keep it.`,
      detail: `Use a test tenant, never production, with some test content containing a built-in type (for example the Social Security number type), using test values your security team keeps for DLP tests, never real numbers. The account needs the Content Explorer List viewer role as well as the read roles. Work in examples/information-protection. Replace <settings-file> (with reads.inventory set to true and inputs.classRegister naming your test register) and <output-folder>. 1 ./Export-IpBaseline.ps1 -SettingsPath <settings-file> -OutputPath <output-folder>/snapshot. 2 ./Invoke-IpInventory.ps1 -SettingsPath <settings-file> -SnapshotPath <output-folder>/snapshot -OutputPath <output-folder>/inventory. 3 Remove-Item -Recurse -Force <output-folder>. To run this read-only assessment against production, see the reference page Assessments you can run against production.`,
      cite: [],
      ref: "“Lab 2: a test tenant”",
    },
    {
      part: "How", title: "The facts the code depends on",
      body: [
        { table: { head: ["Item", "Value"], w: [3.6, 8.55], rows: [
          ["Content explorer and activity explorer in GCC", "Available; Teams data in content explorer in development"],
          ["Content explorer roles", "Content Explorer List viewer and Content viewer, separate from the other Purview roles"],
          ["Counts", "Export-ContentExplorerData returns TotalCount in its first record; one type or label per call"],
        ] }, pt: 14 },
      ],
      sources: "Sources: Learn, Plan for Microsoft Purview solutions – GCC deployments; Get started with Content Explorer; Export-ContentExplorerData. Chapter 03, “Verified facts.”",
      say: `These are the facts the code depends on, all from Microsoft Learn. Content explorer and activity explorer are available in G C C, and Teams data in content explorer is in development. Content explorer has two roles of its own, List viewer and Content viewer, separate from the other Purview roles. And Export Content Explorer Data returns the total count in its first record, one type or label per call, which is why the export makes one call per type and workload.`,
      detail: `Verified facts. Content explorer and activity explorer in GCC: available; Teams data in content explorer in development. Content explorer roles: Content Explorer List viewer and Content viewer, separate from the other Purview roles. Counts: Export-ContentExplorerData returns TotalCount in its first record; one type or label per call.`,
      cite: ["ip03-gcc", "ip03-roles", "ip03-export"],
      ref: "“Verified facts”",
    },
    {
      part: "How", title: "Federal requirements and the evidence",
      body: [
        { table: { head: ["Requirement it supports", "KSI", "What the ISSO keeps"], w: [5.2, 2.2, 4.75], rows: [
          ["RA-2 Security Categorization; CM-12 Information Location; PM-5(1) Inventory of PII", "KSI-PIY-GIV", "inventory.csv with its date, and the class register"],
        ] }, pt: 14 },
        { lead: "The check supports these controls; the agency's assessor decides whether a control is satisfied." },
      ],
      sources: "Sources: NIST SP 800-53 Rev. 5; FedRAMP, Key Security Indicators. Chapter 03, “Federal requirements and evidence.”",
      say: `Here's what the inventory proves, against NIST's control catalog. The dated inventory file and the class register support security categorization, information location, and the inventory of personally identifiable information. The chapter pairs them with one of FedRAMP's Key Security Indicators, and the security officer keeps both files. The check supports these controls; the agency's assessor decides whether a control is satisfied.`,
      detail: `Federal requirements and evidence: RA-2 Security Categorization; CM-12 Information Location; PM-5(1) Inventory of PII; KSI-PIY-GIV; the ISSO keeps inventory.csv with its date, and the class register. The check supports these controls; the agency's assessor decides whether a control is satisfied.`,
      cite: [],
      ref: "“Federal requirements and evidence”",
    },
    {
      part: "How", title: "Dangers, and the guard for each",
      body: [
        { table: { head: ["Danger", "Mitigation"], w: [4.6, 7.55], rows: [
          ["A misspelled type in the register silently finds nothing", "INV fails on a type the catalog doesn't have"],
          ["Counts read as a census", "They're a dated snapshot of what had been classified; say so in the record"],
          ["Content viewer granted to read counts", "Counts need only the List viewer role; Content viewer shows the items themselves"],
        ] }, pt: 14 },
      ],
      sources: "Sources: Learn, Get started with Content Explorer. Chapter 03, “Dangers.”",
      say: `What can go wrong? A misspelled type in the register silently finds nothing. The guard is the inventory row, which fails on a type the catalog doesn't have. Counts read as a census. They're a dated snapshot of what had been classified, so say so in the record. And Content viewer granted just to read counts. Counts need only the List viewer role; Content viewer shows the items themselves.`,
      detail: `Dangers in the inventory. A misspelled type in the register silently finds nothing: INV fails on a type the catalog doesn't have. Counts read as a census: they're a dated snapshot of what had been classified; say so in the record. Content viewer granted to read counts: counts need only the List viewer role; Content viewer shows the items themselves.`,
      cite: ["ip03-roles"],
      ref: "“Dangers”",
    },
    {
      part: "How", title: "Done when: the chapter's checklist",
      body: [
        { bullets: [
          "The class register filled from the book's register, with an owner for every class",
          "Every type the register names is in the tenant's catalog",
          "A dated count per class and workload, filed with the register",
        ], label: "Done when", color: "navy", pt: 15 },
        { callout: "Chapter 04, Labels, Policies and Containers.", label: "Next: ", icon: "FaRoute", color: "amber" },
      ],
      sources: "Sources: Chapter 03, “Checklist”; “Continue the book.”",
      say: `Here's what done looks like. The class register filled from the register in the book Information Protection, with an owner for every class. Every type the register names is in the tenant's catalog. And a dated count per class and workload, filed with the register. Next, Chapter 4 covers labels, policies and containers. Thanks for watching.`,
      detail: `Checklist: The class register filled from Information Protection, Chapter 01's register, with an owner for every class. Every type the register names is in the tenant's catalog. A dated count per class and workload, filed with the register. Next: Chapter 04 — Labels, Policies and Containers.`,
      cite: [],
      ref: "“Checklist”; “Continue the book”",
    },
  ],
});
