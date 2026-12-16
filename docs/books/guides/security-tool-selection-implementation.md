---
title: "Security Tool Selection: An Implementation Guide"
description: "A gated guide for choosing between the security tools an agency already owns and a specialist product, and for proving the choice: eight gates, from the inventory of tools and unused licenses through the written requirement, the shortlist and FedRAMP check, the pilot plan, the side-by-side run, the gap record and decision, the transition, and retiring the overlap. Each gate says when it is done, how to validate it with read-only commands, the federal requirements and KSIs it supports and the evidence the ISSO keeps. It covers endpoint detection, SIEM, email, data, identity and vulnerability tools for a Microsoft 365 GCC agency at FedRAMP Moderate."
doc-type: workbook-guide
audience: [Technical, Customer]
family: guides
status: draft
lifecycle: active
tiers_adopted: []
lifecycle_review: 2027-06-01
research-status: draft
research-type: implementation guide
research-book: "Book 12"
review-status: pending
last-reviewed: 2026-12-15
---
# Security Tool Selection: An Implementation Guide

*A feature comparison says what two products could do. A pilot on the agency's own devices and logs says what they did.*

::: {.callout-note}
## In this guide
How an agency decides whether a security tool it already owns is good enough, or whether it needs a specialist, as eight gates run in order. First, how this guide divides the work with the books, what is available in GCC, and the order of the gates. Then each gate: what done looks like, the steps, a **Validate** step with the result that passes, the federal requirements and KSIs it supports, and the evidence. Then the record templates, who decides what, the dangers and what couldn't be verified.
:::

## How to read this guide

The evaluation [*Microsoft's Security Suite or Specialist Tools*](../../evaluations/microsoft-security-suite-or-specialists.md) gives the market evidence: what agencies have authorized, where Microsoft's suite is strong, and a six-step rule for choosing. This guide turns that rule into work an agency can run and prove. It doesn't repeat the evaluation's product tables, and it doesn't pick a winner.

Other pages already own parts of this work, and the gates link to them:

| Already covered | Where |
|---|---|
| The owned-tool-first rule | [Book 12, Chapter 08](../b12-security-operations/08-cloud-native-posture.md#the-owned-tool-first-decision-across-a-multi-cloud-estate) |
| The questionnaire for recording every product in use, and the scope rule for cloud dependencies | [Book 14, Appendix B](../b14-compliance/appendix-b-product-inventory-questionnaire.md) |
| The evidence contract every tool's output has to fit | [Book 12, Chapter 02](../b12-security-operations/02-the-evidence-contract.md) |
| The metric set | [Book 12, Chapter 12](../b12-security-operations/12-evidence-metrics-and-continuous-monitoring.md#the-metric-set) |
| Building Microsoft Defender XDR | [Defender XDR guide](defender-xdr-implementation.md) |
| Building Microsoft Purview | [Information Protection guide](information-protection-implementation.md) |

: What other pages own {.striped .hover}

This guide adds the steps between them: a requirement written before the product is named, a pilot both tools run at the same time, a gap record, and a safe way to move from one tool to another.

**Where the facts come from.** Microsoft product behavior was read on Microsoft Learn on December 15, 2026. Federal requirements come from the law, the memorandum or NIST. The [verification log](https://github.com/WhalerMike/modernization-workbook/blob/main/docs/books/guides/_verification/security-tool-selection-implementation.md) lists each claim. Recommendations carry an authority label ([Book 00, Appendix D](../b00-orientation/appendix-d-control-states-and-evidence.md#authority-labels)). Most are *(risk-based recommended)*: the workbook's own, not a vendor's or OMB's. The audience is a civilian agency at FedRAMP Moderate on Microsoft 365 GCC with commercial Azure ([WD-155](../../about/decision-register.md#wd-155)).

**What was run.** The FedRAMP Marketplace query (Gate 3) and the coverage comparison (Gate 5) were run on December 15, 2026, the second on made-up device names. Nothing was run in a tenant. Product names are examples, not endorsements.

**The placeholders.** Replace these values once, everywhere:

| Placeholder | What it is |
|---|---|
| `<evidence-folder>` | The folder, inside the agency's boundary, where a gate's evidence is written |
| `<offering-name>` | Part of a cloud offering's name as the FedRAMP Marketplace lists it, such as `Splunk Cloud` |
| `<retired-vendor>` | The vendor name of the product being retired, as Defender Vulnerability Management reports it |

: Placeholders used in this guide {.striped .hover}

## The pieces {#the-pieces}

An implementation guide is finished when it has its deck series, developer workbook and training path ([CONTRIBUTING](https://github.com/WhalerMike/modernization-workbook/blob/main/CONTRIBUTING.md#an-implementation-guide-is-finished-when-it-has-all-four-pieces)):

| Piece | State |
|---|---|
| This guide | Draft, December 15, 2026; waiting for the editor's review |
| Developer workbook and kit | Planned: compare two tools' exports for coverage, detection, effort and cost, with Lab 1 on fixtures |
| Training path | Planned |
| Narrated deck and video | Planned |

: The guide's pieces {.striped .hover}

## The track at a glance

**The goal.** For each security function, the agency can show which tool is primary, which requirement it was chosen against, how it performed on the agency's own estate, which gaps were accepted and by whom, and when any overlapping tool retires *(risk-based recommended)*.

**Done when** *(risk-based recommended)*:

- every security function in scope has one primary tool and a named owner;
- each choice has a signed decision record that cites pilot results, not a feature list;
- every accepted gap has an approver and a review date;
- every overlapping tool has either a retirement date or a written reason to stay.

**Control states.** **Designed** is the requirement record (G2) and the pilot plan (G4). **Configured** is the pilot (G5). **Enforced** is the chosen tool covering everything in scope (G7). **Evidenced** is the pilot results and the decision record (G5 and G6). **Operated** is the yearly reassessment (G8). [Book 00, Appendix D](../b00-orientation/appendix-d-control-states-and-evidence.md#control-states) defines the states.

::: {.callout-note appearance="simple"}
## Assessment mapping
- **Microsoft Zero Trust pillar:** SecOps
- **CISA ZTMM:** the Visibility and Analytics and Governance cross-cutting capabilities
- **Depends on:** an authoritative device inventory ([Book 12, Chapter 02](../b12-security-operations/02-the-evidence-contract.md)) and the product inventory ([Book 14, Appendix B](../b14-compliance/appendix-b-product-inventory-questionnaire.md))
- **Attack chain interrupted:** none directly. The gates find coverage and detection gaps that an attacker could use at any stage
:::

## Where agencies are {#where-agencies-are}

The guide assumes a common starting point: Microsoft 365 GCC licenses that include security features nobody has turned on, at least one specialist tool that analysts know well, and no single list of either. Overlap is normal at the start. The aim is to make each overlap deliberate.

### GCC availability {#government-cloud-availability}

| What the gates rely on | GCC | If it isn't available |
|---|---|---|
| License list through Microsoft Graph | GCC uses the worldwide Graph endpoints | The Microsoft 365 admin center's license page |
| Defender for Endpoint | Offered for GCC, with differences from commercial[^sts-mde-gov] | Check each feature in the [Defender XDR guide](defender-xdr-implementation.md) before making it a requirement |
| Sentinel | In the Defender portal, features in general availability are available in GCC; preview features are commercial only[^sts-sent-feat] | Don't write a requirement that only a preview feature supports |
| Sentinel's SIEM migration tool for Splunk and QRadar rules | Generally available in commercial Azure,[^sts-sent-feat] but it needs Security Copilot turned on in the tenant.[^sts-siem-mig] Microsoft's Security Copilot FAQ doesn't mention GCC[^sts-copilot] | Translate rules by hand, using Learn's Splunk guidance[^sts-splunk] |
| Specialist products | Each has its own FedRAMP listing | Gate 3 checks it |

: Availability of what the gates rely on, December 15, 2026 {.striped .hover}

## The order of the gates {#the-path-on-one-page}

| Gate | Done when | Validate with |
|---|---|---|
| [G1 Record what the agency owns](#step-1-record-what-the-agency-owns) | Every security tool and unused license is on one list | `Get-MgSubscribedSku` |
| [G2 Write the requirement](#step-2-write-the-requirement) | Each function has a signed requirement that names no product | Requirement record review |
| [G3 Shortlist and check authorization](#step-3-shortlist-and-check-authorization) | Two or three candidates, each with a dated FedRAMP status | FedRAMP Marketplace data |
| [G4 Plan the pilot](#step-4-plan-the-pilot) | Scope, tests and pass marks are approved before anything is installed | Pilot plan review |
| [G5 Run the tools side by side](#step-5-run-the-tools-side-by-side) | Both tools saw the same devices, data and tests | `Get-MpComputerStatus`; coverage comparison; `Usage` query |
| [G6 Record the gaps and decide](#step-6-record-the-gaps-and-decide) | The decision record is signed | Decision record review |
| [G7 Make the change safely](#step-7-make-the-change-safely) | The chosen tool covers the full scope with no break in monitoring | Coverage comparison at full scope |
| [G8 Retire the overlap and reassess](#step-8-retire-the-overlap-and-reassess) | The old tool is gone, or its reason to stay is signed | Software inventory query |

: The eight gates of security tool selection {.striped .hover}

Run the gates once per function, such as endpoint detection or SIEM. G1 covers every function and is done once. Start with the function whose contract renews first *(risk-based recommended)*: the renewal date limits how long a pilot can run.

**When to stop early.** If G1 shows that one working tool already covers a function, and nothing else the agency pays for overlaps with it, write that down and move on. Not every function needs a pilot.

## Prerequisites {#prerequisites}

- **People.** A decision owner (the CISO), a pilot lead, the platform owner, two analysts, the contracting officer's representative and the ISSO.
- **Read access.** `LicenseAssignment.Read.All` in Microsoft Graph for the license list.[^sts-sku] Read access to each tool's console. Both through PIM where the tool supports it ([Book 04](../b04-access/index.md)).
- **An authoritative device list.** Coverage means nothing without a denominator.
- **PowerShell 7** for every command except the one in Gate 5 that reads Defender Antivirus status on a pilot device.
- **Contract dates.** Renewal and notice dates for each tool in scope.

## Step 1: Record what the agency owns {#step-1-record-what-the-agency-owns}

Agencies are already expected to know this. The MEGABYTE Act of 2016 had OMB direct each CIO to keep a comprehensive inventory of software licenses, track them, and analyze usage "to make cost-effective decisions."[^sts-megabyte]

1. Fill in the **Security operations** tables of [Book 14, Appendix B](../b14-compliance/appendix-b-product-inventory-questionnaire.md#security-operations), and the identity and device tables that apply.
2. Export the Microsoft 365 licenses, including the service plans inside each one.
3. For each tool, add four facts: the function it serves, its owner, its renewal date, and the share of the estate it covers today.
4. Mark each function: **one tool**, **overlap**, **owned but off**, or **nothing**.

**Done when.** Every function has a mark, and every tool has an owner and a renewal date.

::: {.callout-important}
## Validate (G1 Record what the agency owns)
- **The license list is complete** (PowerShell 7, read-only):[^sts-sku]

    ```powershell
    Connect-MgGraph -Scopes 'LicenseAssignment.Read.All'
    Get-MgSubscribedSku -All |
      Select-Object SkuPartNumber, CapabilityStatus, ConsumedUnits,
        @{ n = 'Enabled'; e = { $_.PrepaidUnits.Enabled } },
        @{ n = 'Unassigned'; e = { $_.PrepaidUnits.Enabled - $_.ConsumedUnits } } |
      Export-Csv "<evidence-folder>/licenses.csv" -NoTypeInformation
    ```

- **The service plans inside each license are listed:**

    ```powershell
    Get-MgSubscribedSku -All | ForEach-Object {
      $sku = $_.SkuPartNumber
      $_.ServicePlans | Select-Object @{ n = 'Sku'; e = { $sku } }, ServicePlanName, ProvisioningStatus
    } | Export-Csv "<evidence-folder>/service-plans.csv" -NoTypeInformation
    ```

    Pass: every security service plan in the file appears in the questionnaire, in use or not.
- **Read it carefully.** A `ProvisioningStatus` of `Success` means the service is provisioned.[^sts-plan] It doesn't mean anyone configured it or that it covers a single device.
- Gate owner: the CISO's office, with the license manager.
:::

**Supports** CM-8, and the MEGABYTE Act's license inventory. **KSI:** KSI-PIY-GIV. **Evidence:** the questionnaire, `licenses.csv`, `service-plans.csv`, and the function list with its marks.

## Step 2: Write the requirement {#step-2-write-the-requirement}

Write what the function must do before anyone names a product. A requirement copied from a product's data sheet will always select that product.

1. Use the [requirement record](#requirement-record). One record per function.
2. Give each requirement an ID, a source, a way to test it and a pass mark.
3. Mark each one **must** or **should**. A *must* needs a federal source or a risk the CISO has signed.
4. List the platforms to cover, with device counts: Windows, Linux, macOS, each cloud, network equipment and OT.
5. State the evidence the tool has to produce, using the [evidence contract](../b12-security-operations/02-the-evidence-contract.md#the-contract-one-record-every-source).
6. State the exit: which data and rules the agency must be able to export, and in what format.

An example for endpoint detection, with illustrative pass marks:

| ID | Requirement | Type | Source | Test | Pass mark |
|---|---|---|---|---|---|
| EDR-1 | Report from every in-scope server and workstation | Must | SI-4; OMB M-22-09 | Coverage comparison | 95% of the inventory |
| EDR-2 | Alert on each agreed test technique | Must | SI-4 | Test run | Every technique on the *must* list |
| EDR-3 | Isolate a device on an analyst's order | Must | IR-4 | Timed drill | Within 15 minutes |
| EDR-4 | Send alerts to the SIEM | Must | AU-6 | Follow one test alert | Arrives with its device ID |
| EDR-5 | Cover Linux servers with the same console | Should | Agency risk | Coverage by platform | Agency sets it |

: Example requirements for endpoint detection; the agency sets its own pass marks {.striped .hover}

**For a SIEM,** start from OMB M-26-14's minimum baseline and maturity levels. [Book 12, Chapter 01](../b12-security-operations/01-you-cant-defend-what-you-cant-see.md#omb-m-26-14-logging-and-network-visibility) explains the memorandum, and [Chapter 12](../b12-security-operations/12-evidence-metrics-and-continuous-monitoring.md#the-metric-set) lists the levels. M-26-14 names no product.

**Done when.** The CISO and the platform owner have signed the record, and no product or vendor is named in it.

::: {.callout-important}
## Validate (G2 Write the requirement)
- Ask someone outside the project to read the record. Pass: they can't tell which product the team prefers.
- Every *must* has a source, a test and a pass mark.
- Gate owner: the CISO.
:::

**Supports** SA-4 (acquisition process). **KSI:** none claimed. **Evidence:** the signed requirement record, with its date.

## Step 3: Shortlist and check authorization {#step-3-shortlist-and-check-authorization}

1. Put the tool the agency **owns** and the tool it **runs today** on the list. They may be the same.
2. Add no more than one or two others. The evaluation's [category table](../../evaluations/microsoft-security-suite-or-specialists.md#the-suite) gives examples to start a market survey.
3. Look up each cloud offering on the FedRAMP Marketplace. Record its ID, status, class and the date.
4. Apply the [scope rule in Book 14, Appendix B](../b14-compliance/appendix-b-product-inventory-questionnaire.md#the-scope-rule-for-cloud-dependencies). Class C is Moderate. An offering certified only at Class D can serve a Moderate system when the boundary treatment is documented.
5. Drop any candidate that can't support a *must*, and write down why.

Software the agency runs on its own servers has no FedRAMP listing. It is assessed inside the agency's own authorization.

**Done when.** Two or three candidates remain, each with a dated authorization record.

::: {.callout-important}
## Validate (G3 Shortlist and check authorization)
- **The status comes from the Marketplace, not the vendor** (PowerShell 7; public data, no sign-in):[^sts-mkt]

    ```powershell
    $marketplace = Invoke-RestMethod -Uri 'https://www.fedramp.gov/marketplace/products.json'
    $marketplace.data.Products |
      Where-Object cloud_service_offering -match '<offering-name>' |
      Select-Object fedramp_id, cloud_service_offering, status, cert_class,
        @{ n = 'DataChanged'; e = { $marketplace.meta.last_change } } |
      Export-Csv "<evidence-folder>/fedramp-status.csv" -NoTypeInformation
    Import-Csv "<evidence-folder>/fedramp-status.csv" | Format-List
    ```

    With `Splunk Cloud` on December 15, 2026, this returned:

    ```text
    fedramp_id             : F1607197917
    cloud_service_offering : Splunk Cloud Platform for FedRAMP Moderate
    status                 : FedRAMP Certified
    cert_class             : Class C
    DataChanged            : 12/15/2026 6:53:42 PM

    fedramp_id             : FR2314156865
    cloud_service_offering : Splunk Cloud Platform for FedRAMP High
    status                 : FedRAMP Certified
    cert_class             : Class D
    DataChanged            : 12/15/2026 6:53:42 PM
    ```

    Pass: the exact offering the agency would buy is listed as `FedRAMP Certified`, or its different status is on the flag list for the authorizing official.
- **Check the edition.** Vendors often list several offerings with similar names. Match the ID to the quote.
- Gate owner: the ISSO.
:::

**Supports** SA-9 and SR-3. **KSIs:** KSI-SCR-MIT and KSI-SCR-MON. **Evidence:** `fedramp-status.csv`, the shortlist, and the reason each other candidate was dropped.

## Step 4: Plan the pilot {#step-4-plan-the-pilot}

Set the rules before either tool runs. A pass mark chosen after the results are in isn't a test.

1. **Scope.** Choose devices and log sources that look like the estate: servers and workstations, each operating system, a remote site, and one difficult application. Both tools get the same ones.
2. **Length.** Long enough to include a patch cycle and a month-end *(risk-based recommended: at least 30 days)*.
3. **Tests.** Agree on a short list of attack techniques, each tied to a requirement ID. Use safe simulations in an approved window, and tell the SOC lead.
4. **Pass marks.** Copy them from the requirement record. Don't change them during the pilot.
5. **Cost model.** List what counts: licenses, log ingestion and retention, servers, training, staff hours and the cost of leaving.
6. **Same analysts.** Have the same people work both consoles, and swap who goes first. Expect the familiar tool to look better at the start.
7. **Backout triggers.** Write down the conditions that stop the pilot, such as a crashed production application.
8. **Vendor help.** Give each vendor the same help and the same limits. Record any tuning a vendor does.

**Compare on requirements first.** A tool that misses a *must* has a gap, however cheap or easy it is. Use effort and cost to choose between tools that support every *must*. Avoid a single weighted score: it lets a low price hide an uncovered server *(risk-based recommended)*.

**Done when.** The CISO, the platform owner and the pilot lead have signed the plan.

::: {.callout-important}
## Validate (G4 Plan the pilot)
- Every *must* in the requirement record has a test in the plan.
- The plan's signature date is earlier than the first agent install or log connection.
- Gate owner: the pilot lead.
:::

**Supports** CA-2 and CM-3(2). **KSI:** KSI-PIY-RIS (with CA-2). **Evidence:** the signed pilot plan, the test list and the change record.

## Step 5: Run the tools side by side {#step-5-run-the-tools-side-by-side}

How two tools share an estate depends on the function.

### Endpoint tools {#endpoint-tools}

Microsoft advises against running two products that do the same job on one device, because they can conflict and slow it down. Where both must run, it recommends turning off duplicate functions and setting mutual exclusions.[^sts-sxs] So in a pilot, one product protects and the other watches:

1. Keep today's product as the active antivirus.
2. Run Microsoft Defender Antivirus in **passive mode** on the pilot devices. The device must be onboarded to Defender for Endpoint.[^sts-avcompat]
3. On **Windows Server**, passive mode isn't automatic. Set the `ForceDefenderPassiveMode` registry value *before* onboarding the server.[^sts-avcompat]
4. Add each product to the other's exclusion list. Keep the exclusions as narrow as the vendors allow.[^sts-sxs]
5. Decide on **EDR in block mode**. It lets Defender remediate what the other product missed, and needs Defender for Endpoint Plan 2.[^sts-block] For a detection-only comparison, leave it off and record that.

**Know what passive mode can't show.** Real-time protection, network protection, attack surface reduction rules and custom indicators don't work in passive mode.[^sts-block] A passive pilot compares detection, not prevention. To compare prevention, give each product its own group of matching devices.

### SIEM {#siem-tools}

Microsoft describes two methods for running Sentinel beside another SIEM. It recommends sending the older SIEM's alerts to Sentinel, rather than copying all logs to both, which pays for ingestion twice.[^sts-sbs]

A pilot is the exception. To compare detections, both tools need the same events, so copy a **limited** set of sources for a limited time *(risk-based recommended)*:

1. Choose three to five log sources that the test list needs.
2. Send each to both tools at the same time.
3. Measure the daily volume in the first week and project the full cost.
4. End the duplicate feed on the date in the pilot plan.

### Other functions {#other-tools}

| Function | Fair side-by-side method |
|---|---|
| Email security | Leave mail flow as it is and pilot with a small group. Microsoft publishes a staged migration to Defender for Office 365 for agencies that decide to move[^sts-mdo] |
| Data protection | Run the same sensitive-data samples through both in audit or simulation mode. Never use real sensitive data |
| Vulnerability management | Scan the same devices in the same week, then compare findings by CVE |
| Cloud posture | Connect both, read-only, to the same test subscription or account |
| Privileged access | Compare on a test system. Two tools shouldn't rotate the same password |

: Side-by-side methods for other functions; all but the email source are the workbook's recommendations {.striped .hover}

### Record the results

For every test, record the technique, the time, whether each tool raised an alert, how long it took and what the analyst had to do. Record misses as carefully as hits. Log analyst hours each day: nobody remembers them accurately a month later.

**Done when.** Every test in the plan has a result for every tool, and coverage, effort and cost are filled in.

::: {.callout-important}
## Validate (G5 Run the tools side by side)
- **Defender Antivirus is passive on the pilot devices** (on the device, read-only):[^sts-avcompat]

    ```powershell
    Get-MpComputerStatus | Select-Object AMRunningMode, RealTimeProtectionEnabled
    ```

    Pass: `AMRunningMode` shows passive, or EDR block mode if the plan turned that on. `Normal` means two active products: stop and fix it.
- **Coverage is measured against the inventory, not the console** (PowerShell 7). Save three CSV files with a `DeviceName` column: `inventory.csv`, `current.csv` and `candidate.csv`.

    ```powershell
    Set-Location "<evidence-folder>"
    function Get-ShortName ($file) {
      (Import-Csv $file).DeviceName | ForEach-Object { $_.Split('.')[0].ToLower() } | Sort-Object -Unique
    }
    $inventory = Get-ShortName 'inventory.csv'
    foreach ($tool in 'current', 'candidate') {
      $seen = Get-ShortName "$tool.csv"
      $covered = @($inventory | Where-Object { $_ -in $seen })
      [pscustomobject]@{
        Tool           = $tool
        Inventory      = $inventory.Count
        Covered        = $covered.Count
        Percent        = [math]::Round(100 * $covered.Count / $inventory.Count, 1)
        Missing        = ($inventory | Where-Object { $_ -notin $seen }) -join ' '
        NotInInventory = ($seen | Where-Object { $_ -notin $inventory }) -join ' '
      }
    }
    ```

    On made-up files with four devices, it returned:

    ```text
    Tool           : current
    Inventory      : 4
    Covered        : 3
    Percent        : 75
    Missing        : ws-003
    NotInInventory :

    Tool           : candidate
    Inventory      : 4
    Covered        : 2
    Percent        : 50
    Missing        : srv-01 ws-002
    NotInInventory : old-9
    ```

    Pass: every missing device has an explanation. A name under `NotInInventory` is an inventory problem to fix, not extra coverage. The script matches short names because some tools report full domain names. If two domains reuse a name, match on a shared device ID instead.
- **Sentinel's billable volume is known** (KQL, in the pilot workspace):[^sts-usage]

    ```kusto
    Usage
    | where TimeGenerated > ago(32d)
    | where StartTime >= startofday(ago(31d)) and EndTime < startofday(now())
    | where IsBillable == true
    | summarize BillableDataGB = sum(Quantity) / 1000. by Solution, DataType
    | sort by Solution asc, DataType asc
    ```

    Pass: the cost model uses this measured volume, not a vendor's estimate. Take the other SIEM's figure from its own license report.
- Gate owner: the pilot lead.
:::

**Supports** SI-4, AU-6 and CA-2. **KSIs:** KSI-MLA-RVL (with SI-4 and AU-6) and KSI-PIY-RIS (with CA-2). **Evidence:** the test results, the three device lists, the coverage output, the volume export, the analyst hours and the exclusion list.

## Step 6: Record the gaps and decide {#step-6-record-the-gaps-and-decide}

1. List every *must* each tool missed, using the [gap record](#gap-record).
2. For each gap, try the cheap fixes first: configuration, a feature already licensed, or a process change. Retest.
3. Choose one of four outcomes for the function:

| Outcome | When |
|---|---|
| **Use the owned tool** | It supported every *must* |
| **Keep the specialist** | It supports a *must* the owned tool missed, or moving costs more than it saves |
| **Use both, divided** | Each covers something the other can't, such as separate platforms. Write down the boundary between them |
| **Neither** | Both missed a *must*. Return to G3 |

: The four outcomes {.striped .hover}

4. Complete the [selection decision record](#selection-decision-record). State the losing option's best argument.
5. Send any remaining gap in a *must* to the authorizing official, with the compensating control and a review date.

**A license already paid for is a reason to test a tool first, not a reason to choose it.** Equally, a familiar console is a reason to count retraining as a cost, not a reason to skip the pilot.

**Done when.** The CISO has signed the decision, and the authorizing official has decided each remaining gap.

::: {.callout-important}
## Validate (G6 Record the gaps and decide)
- Pick two results in the decision record and trace each to its raw evidence file. Pass: both can be found, and both match.
- Every unsupported *must* has a gap record with an owner, an approver and a review date.
- Gate owner: the CISO.
:::

**Supports** RA-3, CA-5 and CA-6. **KSI:** KSI-SCR-MIT (with RA-3). **Evidence:** the gap records, the signed decision record, and any plan of action and milestones entry.

## Step 7: Make the change safely {#step-7-make-the-change-safely}

If G6 kept today's tool, skip to G8. Otherwise the main risk is a period when neither tool is watching.

1. **Move in rings,** each with exit criteria ([change safety](../b00-orientation/appendix-d-control-states-and-evidence.md#change-safety)).
2. **Overlap, then remove.** The new tool must report from a device before the old one is removed.
3. **Move the detections, not only the agents.** List the old tool's enabled rules. Keep the ones that earned their place, and test each one after translation. For Splunk rules, Microsoft advises against moving every detection blindly, and suggests reviewing rules with no alerts in the past 6 to 12 months.[^sts-splunk]
4. **Keep the old logs.** Check the retention period before turning off a SIEM. Records that still have to be kept need a home the agency can search ([Book 12, Chapter 12](../b12-security-operations/12-evidence-metrics-and-continuous-monitoring.md#retention-tiers-and-tamper-protected-copies)).
5. **Update the paperwork.** Change the Agency Logging Plan, the system security plans, the incident response plan and the on-call guide before the cutover, not after.

**For a move to Defender for Endpoint,** Microsoft's order is prepare, set up with Defender Antivirus in passive mode, onboard, confirm, then uninstall the other product.[^sts-switch] The [Defender XDR guide](defender-xdr-implementation.md#step-2-endpoint-onboarding) carries the build.

**Rollback.** Keep the old tool's license, console and installer until the last ring has passed. One limit to plan for: on a server with tamper protection on, Defender Antivirus can switch from passive to active mode but **not back to passive**, even with the registry value set.[^sts-avcompat] Test the return path on one server before the first production ring.

**Done when.** The chosen tool covers the full scope at the requirement's pass mark, and detections and log retention have moved.

::: {.callout-important}
## Validate (G7 Make the change safely)
- Rerun the [G5 coverage comparison](#step-5-run-the-tools-side-by-side) against the full inventory. Pass: coverage is at or above the pass mark on every platform G2 listed.
- Rerun the pilot's test list in production, in an approved window. Pass: the results match the pilot, or each difference is explained.
- Check for a gap in time. Pass: no device has a day when neither tool reported.
- Gate owner: the platform owner.
:::

**Supports** CM-3, SI-4 and AU-11. **KSIs:** KSI-CMT-LMC (with CM-3), KSI-MLA-RVL (with SI-4) and KSI-MLA-OSM (with AU-11). **Evidence:** the ring records, the full coverage output, the rule list showing kept, changed and dropped, and the retention record.

## Step 8: Retire the overlap and reassess {#step-8-retire-the-overlap-and-reassess}

An old agent left running is still software with high privileges, still a cost, and no longer anyone's job.

1. Uninstall the old tool everywhere. Remove the exclusions made for it.
2. Remove its service accounts, API keys, firewall rules and SIEM connectors.
3. Get the agency's data back in the format the requirement record named. Then get the vendor's written confirmation that its copy was deleted.
4. Cancel or reduce the contract before the renewal notice date.
5. If both tools stay, record why, who owns each, and when that will be reviewed.
6. Reassess yearly, and whenever a trigger occurs: a renewal, a change in FedRAMP status, a new federal requirement, a major incident or a price change.

**Done when.** No device runs the old tool, its access is gone and the contract has changed, or the reason to keep it is signed.

::: {.callout-important}
## Validate (G8 Retire the overlap and reassess)
- **No device still reports the old product** (Defender advanced hunting; needs Defender Vulnerability Management data):[^sts-tvm]

    ```kusto
    DeviceTvmSoftwareInventory
    | where SoftwareVendor has "<retired-vendor>"
    | summarize Devices = dcount(DeviceId) by SoftwareVendor, SoftwareName, SoftwareVersion
    ```

    Pass: no rows. First run it before the retirement and confirm that it finds the product, or an empty result proves nothing.
- If the agency moved to Defender Antivirus, `Get-MpComputerStatus` shows `AMRunningMode` as `Normal` on a sample of devices from each ring.[^sts-avcompat]
- The old tool's accounts and keys are disabled.
- Gate owner: the platform owner, with the contracting officer's representative.
:::

**Supports** CM-8, AC-2 and MP-6. **KSIs:** KSI-PIY-GIV (with CM-8) and KSI-IAM-APM (with AC-2). **Evidence:** the empty software query with its earlier non-empty run, the removed accounts, the deletion confirmation, the contract change and the next review date.

## Record templates {#record-templates}

Copy these into the agency's own document repository. Filled copies show where the agency is weak, so keep them inside its boundary.

### Requirement record {#requirement-record}

```markdown
# Requirement record: <function>

| Field | Entry |
|---|---|
| Owner | <role> |
| Platforms and device counts | <Windows, Linux, macOS, clouds, network, OT> |
| Evidence the tool must produce | <fields, format, destination> |
| Exit | <data and rules the agency must be able to export, and the format> |
| Contract renewal and notice dates | <dates> |

| ID | Requirement | Must or should | Source | Test | Pass mark |
|---|---|---|---|---|---|
| <ID> | <what it must do, with no product name> | <must/should> | <control, memo or signed risk> | <test> | <value> |

Signed: <CISO>, <platform owner>, <date>
```

### Gap record {#gap-record}

```markdown
# Gap record: <gap ID>

| Field | Entry |
|---|---|
| Requirement missed | <requirement ID> |
| Tool and version | <product, version, configuration> |
| What happened | <expected result, observed result, evidence file> |
| Fixes tried | <configuration, licensed feature or process change, and the retest result> |
| Compensating control | <what reduces the risk meanwhile> |
| Disposition | <add a specialist / accept / wait for a dated feature> |
| Owner, approver, review date | <roles and date> |
```

### Selection decision record {#selection-decision-record}

```markdown
# Selection decision record: <function>

| Field | Entry |
|---|---|
| Decision | <primary tool, and the boundary if two tools stay> |
| Requirement record and pilot plan | <links and signature dates> |
| Options compared | <tools, versions and FedRAMP IDs, with the date checked> |
| Coverage | <percent by tool and platform> |
| Detection | <techniques passed, by tool> |
| Effort | <analyst hours by tool> |
| Cost | <full cost by tool over the same number of years, including the renewal price> |
| Open gaps | <gap record IDs> |
| Best argument for the other option | <one honest paragraph> |
| Overlap retires on | <date, or the reason it stays> |
| Next review | <date and triggers> |

Signed: <CISO>, <date>. Gaps accepted by: <authorizing official>, <date>
```

## Who does what {#raci}

A = accountable, R = does the work, C = consulted, I = informed *(risk-based recommended)*. The program-wide matrix is in [Book 12, Chapter 10](../b12-security-operations/10-who-runs-security-operations.md#the-responsibility-matrix).

| Gate | CISO | Authorizing official | Platform owner | SOC analysts | ISSO | Contracting |
|---|---|---|---|---|---|---|
| G1 Inventory | A | I | R | C | C | R |
| G2 Requirement | A | C | R | C | R | I |
| G3 Shortlist | A | I | C | C | R | C |
| G4 Pilot plan | A | I | R | R | C | I |
| G5 Pilot | A | I | R | R | C | I |
| G6 Decision | A | Decides accepted gaps | C | C | R | C |
| G7 Change | I | I | A, R | R | C | C |
| G8 Retirement | A | I | R | C | C | R |

: Roles by gate {.striped .hover}

## Requirements and KSIs {#requirements-and-ksis}

The gates support these requirements. They don't decide them: the agency sets the parameters and procedures, and its assessor judges the result. [Book 12, Appendix A](../b12-security-operations/appendix-a-requirements-mapping.md) and the [federal framework crosswalk](../../reference/federal-framework-crosswalk.md) have the full mappings. KSIs are FedRAMP indicators for cloud providers; the agency uses them as a shared vocabulary for its own evidence.

| Gate | Requirement it supports | KSI | What the ISSO keeps |
|---|---|---|---|
| G1 | CM-8; MEGABYTE Act license inventory | KSI-PIY-GIV | Questionnaire, license exports |
| G2 | SA-4 | — | Signed requirement record |
| G3 | SA-9, SR-3 | KSI-SCR-MIT, KSI-SCR-MON | Dated FedRAMP status, shortlist |
| G4 | CA-2, CM-3(2) | KSI-PIY-RIS | Signed pilot plan |
| G5 | SI-4, AU-6, CA-2 | KSI-MLA-RVL, KSI-PIY-RIS | Test results, coverage, volume and hours |
| G6 | RA-3, CA-5, CA-6 | KSI-SCR-MIT | Gap records, decision record |
| G7 | CM-3, SI-4, AU-11 | KSI-CMT-LMC, KSI-MLA-RVL, KSI-MLA-OSM | Ring records, full coverage, rule and retention records |
| G8 | CM-8, AC-2, MP-6 | KSI-PIY-GIV, KSI-IAM-APM | Software query, access removal, deletion confirmation |

: Requirements and KSIs by gate {.striped .hover}

## Dangers and how to avoid them {#dangers}

| Danger | What goes wrong | How to avoid it |
|---|---|---|
| **The requirement describes a product** | The pilot can only end one way | Have an outsider review it (G2) |
| **Two active antivirus products** | Slow or unstable devices, and unreliable results | One active, one passive; check `AMRunningMode` (G5) |
| **A passive pilot judged on prevention** | Defender looks weak because half of it was off | Compare prevention on separate, matching groups (G5) |
| **Coverage read from the console** | The console can't show devices it never saw | Compare with the inventory (G5) |
| **The duplicate log feed is never turned off** | The agency pays for ingestion twice | An end date in the pilot plan (G4) |
| **The first-year discount used as the price** | The renewal breaks the budget | Compare full cost over the same years, with the renewal price (G6) |
| **The old SIEM is turned off with its logs** | Records needed for an investigation or a retention rule are lost | Settle retention first (G7) |
| **A server can't go back to passive mode** | Rollback leaves two active products | Test the return path on one server (G7) |
| **Old exclusions left in place** | An attacker can hide in a path nobody scans | Remove them with the old tool (G8) |

: Dangers in choosing and changing security tools {.striped .hover}

## What couldn't be verified {#what-couldnt-be-verified}

- **Security Copilot in GCC.** Microsoft's FAQ doesn't mention it, so this guide doesn't rely on the SIEM migration tool.
- **The exact text for passive mode.** One Learn page gives the value as *Passive* and another as *Passive mode*.[^sts-avcompat][^sts-phase3] Accept either.
- **OMB's current software license directive.** The law was read. The OMB documents that carry it out were not.
- **How other vendors' products behave side by side.** Check each vendor's own documentation and support terms before the pilot.
- **The example pass marks and the 30-day minimum.** They are starting points, not federal values.
- **Tenant behavior.** Nothing here was run in a tenant.

## Back to the books

[Book 12](../b12-security-operations/index.md): [Chapter 01](../b12-security-operations/01-you-cant-defend-what-you-cant-see.md) (logging requirements) · [Chapter 02](../b12-security-operations/02-the-evidence-contract.md) (evidence contract) · [Chapter 05](../b12-security-operations/05-from-log-warehouse-to-detection.md) (SIEM and XDR) · [Chapter 08](../b12-security-operations/08-cloud-native-posture.md) (owned-tool-first) · [Chapter 10](../b12-security-operations/10-who-runs-security-operations.md) (roles) · [Chapter 12](../b12-security-operations/12-evidence-metrics-and-continuous-monitoring.md) (metrics). [Book 14, Appendix B](../b14-compliance/appendix-b-product-inventory-questionnaire.md): the product inventory.

<!-- revisions:start: generated by scripts/generate_revisions.py from data/editions.yml; edit those, not this section -->

## Version and revision history {#version-history}

This guide has not been published in an edition yet. Each edition is kept, with its Word editions, decks and videos, on the [Archive](../../about/archive.md) page. Every change so far is in the [commit history](https://github.com/WhalerMike/modernization-workbook/commits/main/docs/books/guides/security-tool-selection-implementation.md).

<!-- revisions:end -->

[^sts-megabyte]: MEGABYTE Act of 2016, Public Law 114-210, section 2(b), July 29, 2016, <https://www.govinfo.gov/content/pkg/PLAW-114publ210/html/PLAW-114publ210.htm> (accessed Dec 15, 2026).
[^sts-mkt]: FedRAMP Marketplace product data, <https://www.fedramp.gov/marketplace/products.json> (fields `fedramp_id`, `cloud_service_offering`, `status`, `cert_class`; accessed Dec 15, 2026).
[^sts-sku]: Microsoft Learn, "Get-MgSubscribedSku" (least-privileged permission `LicenseAssignment.Read.All`), <https://learn.microsoft.com/powershell/module/microsoft.graph.identity.directorymanagement/get-mgsubscribedsku>, and "subscribedSku resource type" (`consumedUnits`, `prepaidUnits`, `capabilityStatus`), <https://learn.microsoft.com/graph/api/resources/subscribedsku> (accessed Dec 15, 2026).
[^sts-plan]: Microsoft Learn, "servicePlanInfo resource type" (`provisioningStatus` values), <https://learn.microsoft.com/graph/api/resources/serviceplaninfo> (accessed Dec 15, 2026).
[^sts-mde-gov]: Microsoft Learn, "Microsoft Defender for Endpoint for US Government customers," <https://learn.microsoft.com/defender-endpoint/gov> (accessed Dec 15, 2026).
[^sts-sxs]: Microsoft Learn, "Microsoft Defender for Endpoint alongside other security solutions" (avoid duplication; mutual exclusions; support), <https://learn.microsoft.com/defender-endpoint/mde-side-by-side> (accessed Dec 15, 2026).
[^sts-avcompat]: Microsoft Learn, "Microsoft Defender Antivirus compatibility with other security products" (states by scenario; passive mode requirements; `ForceDefenderPassiveMode`; tamper protection; `AMRunningMode` values), <https://learn.microsoft.com/defender-endpoint/microsoft-defender-antivirus-compatibility> (accessed Dec 15, 2026).
[^sts-block]: Microsoft Learn, "Endpoint detection and response in block mode" (Plan 2; features unavailable in passive mode), <https://learn.microsoft.com/defender-endpoint/edr-in-block-mode> (accessed Dec 15, 2026).
[^sts-switch]: Microsoft Learn, "Migrate to Microsoft Defender for Endpoint from non-Microsoft endpoint protection," <https://learn.microsoft.com/defender-endpoint/switch-to-mde-overview> (accessed Dec 15, 2026).
[^sts-phase3]: Microsoft Learn, "Migrate to Microsoft Defender for Endpoint - Onboard" (Step 3, confirm passive mode), <https://learn.microsoft.com/defender-endpoint/switch-to-mde-phase-3> (accessed Dec 15, 2026).
[^sts-sbs]: Microsoft Learn, "Deploying Microsoft Sentinel side-by-side to an existing SIEM" (Method 1, recommended; methods not recommended), <https://learn.microsoft.com/azure/sentinel/deploy-side-by-side> (accessed Dec 15, 2026).
[^sts-siem-mig]: Microsoft Learn, "Use the SIEM Migration Experience" (Splunk and QRadar; prerequisites), <https://learn.microsoft.com/azure/sentinel/siem-migration> (accessed Dec 15, 2026).
[^sts-sent-feat]: Microsoft Learn, "Microsoft Sentinel feature support for Azure commercial/other clouds" ("Experience in the Defender portal"; "Managing Microsoft Sentinel"), <https://learn.microsoft.com/azure/sentinel/feature-availability> (accessed Dec 15, 2026).
[^sts-copilot]: Microsoft Learn, "Microsoft Security Copilot frequently asked questions," <https://learn.microsoft.com/copilot/security/faq-security-copilot> (accessed Dec 15, 2026).
[^sts-splunk]: Microsoft Learn, "Migrate Splunk detection rules to Microsoft Sentinel" ("Audit rules"; "Rule migration steps"), <https://learn.microsoft.com/azure/sentinel/migration-splunk-detection-rules> (accessed Dec 15, 2026).
[^sts-usage]: Microsoft Learn, "Manage and Monitor Costs for Microsoft Sentinel" (query for ingestion volume by solution and data type), <https://learn.microsoft.com/azure/sentinel/billing-monitor-costs> (accessed Dec 15, 2026).
[^sts-mdo]: Microsoft Learn, "Migrate from a non-Microsoft protection service to Microsoft Defender for Office 365," <https://learn.microsoft.com/defender-office-365/migrate-to-defender-for-office-365> (accessed Dec 15, 2026).
[^sts-tvm]: Microsoft Learn, "DeviceTvmSoftwareInventory" (`DeviceId`, `SoftwareVendor`, `SoftwareName`, `SoftwareVersion`), <https://learn.microsoft.com/defender-xdr/advanced-hunting-devicetvmsoftwareinventory-table> (accessed Dec 15, 2026).
