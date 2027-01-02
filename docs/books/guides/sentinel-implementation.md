---
title: "Microsoft Sentinel: An Implementation Guide"
description: "A gated guide for running Microsoft Sentinel in a Microsoft 365 GCC agency at FedRAMP Moderate: eight gates, from the inventory of workspaces, connectors and rules through a source register, connectors that are proven to deliver, retention and data tiers, detection rules deployed as code, cost control, the move from the Azure portal to the Defender portal before March 31, 2027, and monthly evidence. Each gate says when it is done, how to validate it with read-only commands, the federal requirements and KSIs it supports and the evidence the ISSO keeps."
doc-type: workbook-guide
audience: [Technical, Customer]
family: guides
status: draft
lifecycle: active
tiers_adopted: []
lifecycle_review: 2027-04-01
research-status: draft
research-type: implementation guide
research-book: "Book 12"
review-status: approved
reviewed-sha256: 7527530503a85df705a3f1758f9fd22ec969aeefdfd8489dfcf466ec4c8bb2c3
last-reviewed: 2027-01-01
---
# Microsoft Sentinel: An Implementation Guide

*A workspace full of logs proves that the agency can store data. A rule that fired, an incident someone closed and a source that never went quiet prove that someone is watching.*

::: {.callout-note}
## In this guide
How an agency runs Microsoft Sentinel as a working detection service, as eight gates. First, what the books already cover, what is available in GCC, and the order of the gates. Then each gate: what done looks like, the steps, a **Validate** step with the result that passes, the federal requirements and KSIs it supports, and the evidence. Then who does what, the dangers and what couldn't be verified.
:::

![The guide on one page.](../../images/diagrams/guides/art/sentinel-opening.png){#fig-sentinel-opening fig-alt="Chapter overview. Microsoft Sentinel: Is Anyone Watching? Storing logs is not the same as seeing an attack. Part 1, Know: Gates 1 and 2. What is there now?; One row for each log. Part 2, Collect: Gates 3 and 4. Connect it; Tell me if it goes quiet; Keep it long enough. Part 3, Detect: Gate 5. Keep rules in code; Make each one go off once (As a test). Part 4, Run it: Gates 6 to 8. Know what it costs; Move to the Defender portal; Check each month. One date does not move: March 31, 2027 (Support for Sentinel in the Azure portal ends). A log that no rule reads is just storage."}

## How to read this guide

[Book 12](../b12-security-operations/index.md) owns the design of security operations. This guide puts that design in working order and adds the commands that prove each step. It links to the design rather than repeating it:

| Already covered | Where |
|---|---|
| What a SIEM has to do, and how each source connects | [Chapter 05](../b12-security-operations/05-from-log-warehouse-to-detection.md) |
| Identity logs, and Azure and Microsoft 365 logs | [Chapter 03](../b12-security-operations/03-identity-telemetry.md) and [Chapter 04](../b12-security-operations/04-platform-and-m365-telemetry.md) |
| Who decides what is collected, kept and suppressed | [Chapter 10](../b12-security-operations/10-who-runs-security-operations.md#the-responsibility-matrix) |
| The rule library, the rule lifecycle, playbooks and the response ladder | [Chapter 11](../b12-security-operations/11-detection-engineering-and-response.md) |
| Retention tiers, the metric set and the evidence pipeline | [Chapter 12](../b12-security-operations/12-evidence-metrics-and-continuous-monitoring.md) |
| Identity and application rules, with tests | [Appendix B](../b12-security-operations/appendix-b-identity-and-application-detections.md) |
| Defender's own detections and custom detections | [Defender XDR guide](defender-xdr-implementation.md#step-7-advanced-hunting-and-detections-as-code) |
| Whether Sentinel is the right SIEM | [Security Tool Selection guide](security-tool-selection-implementation.md#siem-tools) |

: What other pages own {.striped .hover}

This guide adds the source register, the check of deployed rules against the library, the cost check, and the move to the Defender portal.

**If another page disagrees.** [Vol III Book 06](https://github.com/WhalerMike/modernization-workbook/blob/main/docs/compliance/Vol_III_Book_06_SIEM_XDR_Detection.md#where-book-12-is-newer) is an older design for the same work. Where it differs, this guide follows Book 12.

**Where the facts come from.** Microsoft product behavior was read on Microsoft Learn on December 16, 2026. The [verification log](https://github.com/WhalerMike/modernization-workbook/blob/main/docs/books/guides/_verification/sentinel-implementation.md) lists each claim. Recommendations carry an authority label ([Book 00, Appendix D](../b00-orientation/appendix-d-control-states-and-evidence.md#authority-labels)). The audience is a civilian agency at FedRAMP Moderate on Microsoft 365 GCC with commercial Azure ([WD-155](../../about/decision-register.md#wd-155)).

**What was run.** The PowerShell logic in Gates 4, 5 and 7 was run on December 16, 2026 against made-up responses. Nothing was run in a tenant, and no KQL query or Bicep file was run.

**The placeholders.** Replace these values once, everywhere:

| Placeholder | What it is |
|---|---|
| `<subscription-id>` | The Azure subscription that holds the workspace |
| `<resource-group>` | The workspace's resource group |
| `<workspace-name>` | The Log Analytics workspace that Sentinel runs on |
| `<rule-file>` | A rule's Bicep file in the agency's repository |
| `<evidence-folder>` | The folder, inside the agency's boundary, where a gate's evidence is written |

: Placeholders used in this guide {.striped .hover}

<!-- labs:begin labs (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-tip}
## Labs for this guide
Every gate's hands-on work is a lab in the developer workbook [*Building Microsoft Sentinel*](../../project-plans/developer-workbooks/microsoft-sentinel/index.md): Lab 1 on a laptop with the kit's fixtures, Lab 2 in a non-production environment. [The Labs page](../../training/labs.md#sen) lists them chapter by chapter, with what each needs and a direct link; each gate below links its own labs.
:::

<!-- labs:end -->

## The pieces {#the-pieces}

An implementation guide is finished when it has its deck series, developer workbook and training path ([CONTRIBUTING](https://github.com/WhalerMike/modernization-workbook/blob/main/CONTRIBUTING.md#an-implementation-guide-is-finished-when-it-has-all-four-pieces)):

| Piece | State |
|---|---|
| This guide | Draft, December 16, 2026; waiting for the editor's review |
| Developer workbook and kit | Draft, December 16, 2026: [*Building Microsoft Sentinel*](../../project-plans/developer-workbooks/microsoft-sentinel/index.md), nine chapters with labs, and the kit [`examples/microsoft-sentinel`](https://github.com/WhalerMike/modernization-workbook/tree/main/examples/microsoft-sentinel) |
| Training path: [Microsoft Sentinel](../../training/microsoft-sentinel/index.md), five modules | Draft, December 16, 2026; waiting for the editor's review |
| Narrated decks | Planned |

: The guide's pieces {.striped .hover}

## The track at a glance

**The goal.** Every log source the agency needs for detection reaches one workspace, stays there long enough, and is read by a tested rule whose incident someone owns *(risk-based recommended)*.

**Done when** *(risk-based recommended)*:

- every required source has an owner, a retention setting and at least one rule, on one register;
- a source that goes quiet raises an alert;
- the rules in the workspace match the rules in the repository;
- the monthly cost is measured, and no one has saved money by blinding a detection;
- analysts work in the Defender portal, and nothing still depends on the Azure portal.

**Control states.** **Designed** is the source register (G2). **Configured** is the connectors, retention and rules (G3 to G5). **Enforced** doesn't apply to collection, which blocks nothing. **Evidenced** is each Validate step. **Operated** is the monthly run (G8). [Book 00, Appendix D](../b00-orientation/appendix-d-control-states-and-evidence.md#control-states) defines the states.

::: {.callout-note appearance="simple"}
## Assessment mapping
- **Microsoft Zero Trust pillar:** SecOps
- **CISA ZTMM:** the Visibility and Analytics and the Automation and Orchestration cross-cutting capabilities
- **Depends on:** logs that are turned on at each source ([Book 12, Chapters 03 and 04](../b12-security-operations/03-identity-telemetry.md)), and privileged roles through PIM ([Book 04](../b04-access/index.md))
- **Attack chain interrupted:** none directly. Detection shortens the time an attacker has at every stage
:::

## Where agencies are {#where-agencies-are}

Three dates shape the work:

| Date | What happens | Source |
|---|---|---|
| December 18, 2026 | OMB M-26-14 logging maturity Level 1 | The workbook's count, not a date OMB published ([Book 00, Chapter 01](../b00-orientation/01-why-modernize-now.md)) |
| February 16, 2027 | M-26-14 Level 2 | Same |
| March 31, 2027 | Microsoft ends support for Sentinel in the Azure portal | Microsoft Learn[^sen-portal] |

: Dates that drive the order of work {.striped .hover}

Many agencies start with a workspace that grew one connector at a time. Retention is whatever the default was, some rules were edited in the portal and never recorded, and nobody has compared the two lists. Gate 1 finds that out.

### GCC availability {#government-cloud-availability}

| What the gates rely on | GCC | If it isn't available |
|---|---|---|
| Sentinel in the Defender portal | Features in general availability are available in GCC[^sen-feat] | — |
| Preview features in the Defender portal | Learn says they are available only in the commercial cloud.[^sen-feat] Today these include Repositories, analytics rule health, ASIM and the MITRE ATT&CK dashboard | Don't depend on one until it is seen working in the agency's own tenant. Gate 5 deploys rules without Repositories |
| One hunting query over both Sentinel and Defender tables | Not supported for GCC Moderate[^sen-gccm] | Query each side separately, or stream the Defender table into the workspace and use a Sentinel rule *(inference; test it)* |
| **Data & connectors** page in the Defender portal | Preview, commercial cloud only[^sen-data] | The **Tables** page, or the commands in Gate 4 |
| Sentinel data lake tier | Learn lists supported US commercial regions[^sen-geo] but doesn't mention GCC | Keep data in the analytics tier, then long-term retention with search jobs |

: Availability of what the gates rely on, December 16, 2026 {.striped .hover}

Learn's availability page also has an *Azure commercial* column, which is the one a GCC workspace reads ([Book 12, Chapter 05](../b12-security-operations/05-from-log-warehouse-to-detection.md#where-sentinel-runs-and-which-clouds-table-to-read)). It marks these previews as available. The two statements meet in March 2027, when the Azure portal route ends, and Learn doesn't say what a GCC agency using a preview should expect then. Ask Microsoft, and get the answer in writing.

## The order of the gates {#the-path-on-one-page}

| Gate | Done when | Validate with |
|---|---|---|
| [G1 Record what exists](#step-1-record-what-exists) | Every workspace, connector, rule and reader is listed | Azure PowerShell exports |
| [G2 Plan each source](#step-2-plan-each-source) | The source register is approved | Register review |
| [G3 Connect sources and prove delivery](#step-3-connect-sources-and-prove-delivery) | Every required source is fresh, and a quiet one raises an alert | Freshness and volume queries |
| [G4 Set retention and tiers](#step-4-set-retention-and-tiers) | Every table matches the register | `Get-AzOperationalInsightsTable` |
| [G5 Deploy rules as code](#step-5-deploy-rules-as-code) | The workspace matches the repository | Alert rules API |
| [G6 Control the cost](#step-6-control-the-cost) | The measured cost has an owner and a budget | `Usage` query |
| [G7 Move to the Defender portal](#step-7-move-to-the-defender-portal) | No person or process depends on the Azure portal | Automation rule export; end-to-end test |
| [G8 Operate and keep evidence](#step-8-operate-and-keep-evidence) | The monthly run is on file | Rule health and change queries |

: The eight gates of Microsoft Sentinel {.striped .hover}

**Start G7 early.** If anyone still works in the Azure portal, begin G7 as soon as G1 is done. It needs no other gate, and its date doesn't move.

## Prerequisites {#prerequisites}

- **People.** The CISO as decision owner, security engineering to run the platform, the SOC lead, the owner of each source, the records officer and the ISSO.
- **Read access.** Microsoft Sentinel Reader for rules and incidents,[^sen-roles] and Log Analytics Reader for table settings.[^sen-ret] Both through PIM.
- **Change access.** Microsoft Sentinel Contributor for rules,[^sen-roles] and Log Analytics Contributor for retention.[^sen-ret] Use a separate deployment identity for Gate 5.
- **PowerShell 7** with the `Az.Accounts`, `Az.OperationalInsights`, `Az.SecurityInsights` and `Az.Resources` modules, and Bicep for Gate 5.
- **A test workspace** with Sentinel enabled.

## Step 1: Record what exists {#step-1-record-what-exists}

1. List every workspace with Sentinel enabled. More than one is normal. Write down why each exists.
2. Export the connectors, rules and automation rules of each.
3. List who can read the data and who can change it. Log data is sensitive, so read access needs a reason too.
4. Record three settings that limit the Defender portal later: private-only query access, customer-managed keys and table-level permissions (G7 explains why).
5. Mark every rule **library**, **template** or **unknown**. An unknown rule was made in the portal by someone.

**Done when.** Each workspace has an owner and a reason, and every rule has a mark.

::: {.callout-important}
## Validate (G1 Record what exists)
- **The workspace is a Sentinel workspace, and its connectors are listed** (PowerShell 7, read-only):[^sen-ps]

    ```powershell
    Connect-AzAccount -Subscription '<subscription-id>'
    Get-AzSentinelOnboardingState -ResourceGroupName '<resource-group>' -WorkspaceName '<workspace-name>'
    Get-AzSentinelDataConnector -ResourceGroupName '<resource-group>' -WorkspaceName '<workspace-name>' |
      Select-Object Kind, Name |
      Export-Csv "<evidence-folder>/connectors.csv" -NoTypeInformation
    ```

    Pass: the first command returns an onboarding state named `default`.
- **Don't rely on the connector list alone.** It may not show sources that arrive through diagnostic settings or data collection rules *(inference; test it)*. This query lists every table that received data:

    ```kusto
    Usage
    | where TimeGenerated > ago(30d)
    | summarize LastRecord = max(TimeGenerated), DataMB = round(sum(Quantity), 1) by DataType
    | sort by DataMB desc
    ```

    Pass: every table in the result is explained by a connector or a named source.
- Gate owner: security engineering.
:::

<!-- labs:begin try-g1 (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-tip}
## Try it: G1 Record what exists
- **On a laptop, no tenant:** [Chapter 01, Lab 1](../../project-plans/developer-workbooks/microsoft-sentinel/01-what-the-workspace-holds.md#lab-1-fixtures-no-tenant) of *What the Workspace Holds*
- **In a test workspace:** [Chapter 01, Lab 2](../../project-plans/developer-workbooks/microsoft-sentinel/01-what-the-workspace-holds.md#lab-2-a-test-workspace)
- **On a laptop, no tenant:** [Chapter 02, Lab 1](../../project-plans/developer-workbooks/microsoft-sentinel/02-the-source-register.md#lab-1-fixtures-no-tenant) of *The Source Register*
- **In your own register:** [Chapter 02, Lab 2](../../project-plans/developer-workbooks/microsoft-sentinel/02-the-source-register.md#lab-2-your-own-register)
- **As training:** [Module 1: What exists, and what should](../../training/microsoft-sentinel/01-what-exists-and-what-should.md), with a knowledge check
:::

<!-- labs:end -->

**Supports** CM-8 and AC-6. **KSIs:** KSI-PIY-GIV (with CM-8) and KSI-IAM-ELP (with AC-6). **Evidence:** the workspace list, `connectors.csv`, the table list, the marked rule list and the access list.

## Step 2: Plan each source {#step-2-plan-each-source}

Write one row per source in a **source register**. It is the working part of the Agency Logging Plan that M-26-14 asks for ([Book 12, Chapter 01](../b12-security-operations/01-you-cant-defend-what-you-cant-see.md#omb-m-26-14-logging-and-network-visibility)), and Gates 3 to 5 read it.

| Column | What goes in it |
|---|---|
| `Source` | The system that sends the log |
| `Table` | The table it lands in |
| `AnalyticsDays` | Days it must stay searchable |
| `TotalDays` | Days it must stay retrievable |
| `MaxSilence` | How long it may be quiet before someone is told |
| `Owner` | The role that fixes it |
| `Rules` | The IDs of the rules that read it |
| `Activities` | The letters of the M-26-14 baseline activities its records show |
| `Evidence` | `yes` if Gate 4 must also copy the table to storage nobody can change |

: The source register's columns {.striped .hover}

![One row in the source register.](../../images/diagrams/guides/art/sentinel-one-row-each.png){#fig-sentinel-one-row-each fig-alt="One Row for Each Log: Can you fill in every box? Where does it come from? Which system sends it. Who fixes it? When it stops. How long can we search it? Six months at least. How long do we keep it? A year at least. How long may it be quiet? Before someone gets a call. Which rule reads it? None? Then say why you keep it. Six months searchable and one year retrievable is the floor in OMB M-26-14; your records schedule may ask for more."}

For example, with illustrative values:

```csv
Source,Table,AnalyticsDays,TotalDays,MaxSilence,Owner,Rules,Activities,Evidence
Entra sign-ins,SigninLogs,183,1095,1h,Identity,FMP-DET-01,a; h,yes
DNS appliances,Syslog,183,1095,30m,Network,FMP-DET-15,b,
Azure activity,AzureActivity,183,1095,4h,Cloud,FMP-DET-23,e,yes
Windows events,SecurityEvent,183,1095,1h,Servers,FMP-DET-19,j,
```

1. Start from the questions the SOC needs to answer, not from the connector catalog.
2. For each source, name the rule that will read it. A source with no rule is an archive. That can be a valid choice, but write it down.
3. Set the days with the records officer. Six months searchable and one year retrievable is M-26-14's floor; the records schedule may ask for more ([Book 12, Chapter 12](../b12-security-operations/12-evidence-metrics-and-continuous-monitoring.md#retention-tiers-and-tamper-protected-copies)). The 1,095 days above is only an example.
4. Do the privacy review before connecting a source, not after ([Book 12, Chapter 10](../b12-security-operations/10-who-runs-security-operations.md)).
5. Save the approved file as `source-register.csv` in the evidence folder.
6. Check the file with the kit: `Invoke-SnRegister` looks at every row and all ten activities ([*Building Microsoft Sentinel*, Chapter 02](../../project-plans/developer-workbooks/microsoft-sentinel/02-the-source-register.md)).

**Done when.** The CISO has approved the register, and every row has an owner.

::: {.callout-important}
## Validate (G2 Plan each source)
- Every row has a value in every column, or a written reason for the gap.
- Pick three of M-26-14's baseline activities. Pass: a source and a rule on the register cover each one.
- Gate owner: the CISO.
:::

<!-- labs:begin try-g2 (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-tip}
## Try it: G2 Plan each source
- **On a laptop, no tenant:** [Chapter 01, Lab 1](../../project-plans/developer-workbooks/microsoft-sentinel/01-what-the-workspace-holds.md#lab-1-fixtures-no-tenant) of *What the Workspace Holds*
- **In a test workspace:** [Chapter 01, Lab 2](../../project-plans/developer-workbooks/microsoft-sentinel/01-what-the-workspace-holds.md#lab-2-a-test-workspace)
- **On a laptop, no tenant:** [Chapter 02, Lab 1](../../project-plans/developer-workbooks/microsoft-sentinel/02-the-source-register.md#lab-1-fixtures-no-tenant) of *The Source Register*
- **In your own register:** [Chapter 02, Lab 2](../../project-plans/developer-workbooks/microsoft-sentinel/02-the-source-register.md#lab-2-your-own-register)
- **As training:** [Module 1: What exists, and what should](../../training/microsoft-sentinel/01-what-exists-and-what-should.md), with a knowledge check
:::

<!-- labs:end -->

**Supports** AU-2 and AU-11. **KSIs:** KSI-MLA-LET (with AU-2) and KSI-MLA-OSM (with AU-11). **Evidence:** the approved register, the privacy review and the records decision.

## Step 3: Connect sources and prove delivery {#step-3-connect-sources-and-prove-delivery}

![Why a quiet source needs an alarm.](../../images/diagrams/guides/art/sentinel-quiet-is-dangerous.png){#fig-sentinel-quiet-is-dangerous fig-alt="The Most Dangerous Alarm Is a Quiet One: Nothing looks broken. Step 1, A log stops coming: Nobody notices. Step 2, The rules still run: But they have nothing to read. Step 3, No alerts: It looks like a calm day. Step 4, It is not: You are blind. So make silence an alarm: Each log has a limit. How long may it be quiet? Test it: Stop one on purpose. Did someone get a call?"}

[Book 12, Chapter 05](../b12-security-operations/05-from-log-warehouse-to-detection.md#microsoft-sentinel-connector-architecture) gives the path for each source: Entra ID, Defender XDR, DNS, secure web gateway, SQL, privileged access and threat intelligence. Work through the register in this order:

1. **Free sources first.** Azure activity, Microsoft 365 audit records (`OfficeActivity`), Defender incidents and alerts, and Sentinel health data carry no Sentinel charge.[^sen-bill] They give the SOC something to work with while the paid sources are planned.
2. **Identity next.** Most attacks on a cloud tenant show up in sign-in and audit logs first *(risk-based recommended)*.
3. **Appliances last.** They need a Linux forwarder running the **Azure Monitor Agent**. If a forwarder still runs the Log Analytics agent, replace it now. Microsoft retired that agent on August 31, 2024, and says its uploads can stop at any time after March 2, 2026.[^sen-ama]
4. **Filter at the source.** For Windows events, use a data collection rule to pick the event IDs the rules read, not all events.[^sen-red]
5. **Turn on health monitoring,** which fills the `SentinelHealth` and `SentinelAudit` tables:[^sen-health] in the Defender portal, **Settings** > **Microsoft Sentinel** > **Auditing and health monitoring**. Gate 8 needs both tables.
6. **Alert on silence.** Schedule the freshness query from [Book 12, Chapter 05](../b12-security-operations/05-from-log-warehouse-to-detection.md#proving-the-connectors-still-deliver) as a rule, with the register's `MaxSilence` values.

**Done when.** Every required source on the register is fresh, and a source stopped on purpose raised an alert.

::: {.callout-important}
## Validate (G3 Connect sources and prove delivery)
- **Every table on the register is fresh.** Run the [freshness query](../b12-security-operations/05-from-log-warehouse-to-detection.md#proving-the-connectors-still-deliver). Pass: every row shows `OK`.
- **No table has dropped without a reason.** A table can be fresh and still have lost most of its senders. This query compares the last day with the same day last week:

    ```kusto
    Usage
    | where TimeGenerated > ago(8d)
    | summarize LastDayMB = sumif(Quantity, TimeGenerated > ago(1d)),
                WeekAgoMB = sumif(Quantity, TimeGenerated < ago(7d)) by DataType
    | where WeekAgoMB > 1
    | extend ChangePercent = round(100.0 * (LastDayMB - WeekAgoMB) / WeekAgoMB, 1)
    | where ChangePercent < -50
    | sort by ChangePercent asc
    ```

    Pass: no rows, or each row has an explanation. The 50 percent mark is a starting point.
- **The alarm works.** Stop one test source for longer than its `MaxSilence`. Pass: an alert arrives and names the table.
- Gate owner: security engineering, with each source's owner.
:::

<!-- labs:begin try-g3 (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-tip}
## Try it: G3 Connect sources and prove delivery
- **On a laptop, no tenant:** [Chapter 03, Lab 1](../../project-plans/developer-workbooks/microsoft-sentinel/03-proving-delivery.md#lab-1-fixtures-no-tenant) of *Proving Delivery*
- **In a test workspace:** [Chapter 03, Lab 2](../../project-plans/developer-workbooks/microsoft-sentinel/03-proving-delivery.md#lab-2-a-test-workspace)
- **On a laptop, no tenant:** [Chapter 04, Lab 1](../../project-plans/developer-workbooks/microsoft-sentinel/04-retention-and-tiers.md#lab-1-fixtures-no-tenant) of *Retention and Tiers*
- **In a test workspace:** [Chapter 04, Lab 2](../../project-plans/developer-workbooks/microsoft-sentinel/04-retention-and-tiers.md#lab-2-a-test-workspace)
- **As training:** [Module 2: Delivery and retention](../../training/microsoft-sentinel/02-delivery-and-retention.md), with a knowledge check
:::

<!-- labs:end -->

**Supports** AU-12, AU-5 and AU-6(3). **KSIs:** KSI-MLA-LET (with AU-12) and KSI-MLA-OSM (with AU-5 and AU-6(3)). **Evidence:** the freshness and volume results, and the record of the silence test.

## Step 4: Set retention and tiers {#step-4-set-retention-and-tiers}

[Book 12, Chapter 12](../b12-security-operations/12-evidence-metrics-and-continuous-monitoring.md#retention-tiers-and-tamper-protected-copies) compares the tiers and gives four design rules. The one that matters most: **a table that a detection reads stays in the analytics tier for at least six months.**

1. Set each table to the register's values. This changes a setting, so run it under a change record (PowerShell 7):[^sen-table]

    ```powershell
    Import-Csv "<evidence-folder>/source-register.csv" | Sort-Object Table -Unique | ForEach-Object {
      Update-AzOperationalInsightsTable -ResourceGroupName '<resource-group>' -WorkspaceName '<workspace-name>' `
        -TableName $_.Table -RetentionInDays ([int]$_.AnalyticsDays) -TotalRetentionInDays ([int]$_.TotalDays) -WhatIf
    }
    ```

    `-WhatIf` shows the changes without making them. Remove it after review. If two sources share a table, give both rows the longer values first.
2. **Never move a detection table to the data lake tier to save money.** Rules can't run on data that is only in the lake, so its detections stop.[^sen-lake]
3. **Check before onboarding to the data lake.** Onboarding attaches every connected workspace in the region. Removing one takes a support request, and search and long-term retention move to lake billing, which can cost more.[^sen-lakeonb] Confirm GCC support first.
4. **Keep a copy nobody can purge.** Export the tables the register marks as evidence to storage with an immutability policy.[^sen-export] [Book 12, Chapter 12](../b12-security-operations/12-evidence-metrics-and-continuous-monitoring.md#retention-tiers-and-tamper-protected-copies) explains why this is separate from retention.

**Rollback.** If total retention was shortened by mistake, restore it quickly. Microsoft waits 30 days before removing the data.[^sen-ret] Nothing brings data back after that.

**Done when.** Every table on the register matches its row.

::: {.callout-important}
## Validate (G4 Set retention and tiers)
- **The workspace matches the register** (PowerShell 7, read-only):[^sen-table]

    ```powershell
    $plan   = Import-Csv "<evidence-folder>/source-register.csv"
    $tables = Get-AzOperationalInsightsTable -ResourceGroupName '<resource-group>' -WorkspaceName '<workspace-name>'
    $report = foreach ($row in $plan) {
      $table = $tables | Where-Object { $_.Name, $_.TableName -contains $row.Table }
      [pscustomobject]@{
        Table         = $row.Table
        Plan          = $table.Plan
        AnalyticsDays = $table.RetentionInDays
        TotalDays     = $table.TotalRetentionInDays
        Result        = if (-not $table) { 'MISSING' }
                        elseif ($table.RetentionInDays -lt [int]$row.AnalyticsDays) { 'ANALYTICS TOO SHORT' }
                        elseif ($table.TotalRetentionInDays -lt [int]$row.TotalDays) { 'TOTAL TOO SHORT' }
                        else { 'OK' }
      }
    }
    $report | Export-Csv "<evidence-folder>/retention.csv" -NoTypeInformation
    $report | Format-Table
    ```

    With the example register and made-up tables, it returned:

    ```text
    Table         Plan      AnalyticsDays TotalDays Result
    -----         ----      ------------- --------- ------
    SigninLogs    Analytics           183      1095 OK
    Syslog        Analytics            90      1095 ANALYTICS TOO SHORT
    AzureActivity Analytics           183       183 TOTAL TOO SHORT
    SecurityEvent                                   MISSING
    ```

    Pass: every row shows `OK`.
- **A setting isn't data.** A table set to one year yesterday holds one day. Check the oldest record in a sample of tables, and write down when each one will hold its full period.
- Gate owner: security engineering. The records officer approves any reduction.
:::

<!-- labs:begin try-g4 (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-tip}
## Try it: G4 Set retention and tiers
- **On a laptop, no tenant:** [Chapter 03, Lab 1](../../project-plans/developer-workbooks/microsoft-sentinel/03-proving-delivery.md#lab-1-fixtures-no-tenant) of *Proving Delivery*
- **In a test workspace:** [Chapter 03, Lab 2](../../project-plans/developer-workbooks/microsoft-sentinel/03-proving-delivery.md#lab-2-a-test-workspace)
- **On a laptop, no tenant:** [Chapter 04, Lab 1](../../project-plans/developer-workbooks/microsoft-sentinel/04-retention-and-tiers.md#lab-1-fixtures-no-tenant) of *Retention and Tiers*
- **In a test workspace:** [Chapter 04, Lab 2](../../project-plans/developer-workbooks/microsoft-sentinel/04-retention-and-tiers.md#lab-2-a-test-workspace)
- **As training:** [Module 2: Delivery and retention](../../training/microsoft-sentinel/02-delivery-and-retention.md), with a knowledge check
:::

<!-- labs:end -->

**Supports** AU-11 and AU-9. **KSI:** KSI-MLA-OSM (with AU-11 and AU-9). **Evidence:** `retention.csv`, the change record, the export rule and the immutability policy.

## Step 5: Deploy rules as code {#step-5-deploy-rules-as-code}

[Book 12, Chapter 11](../b12-security-operations/11-detection-engineering-and-response.md#a-rule-library-as-code) says why the repository, not the portal, holds the rules, and lists the library. This gate deploys them.

**Choose the rule type first.** Microsoft now calls custom detections the best way to create new rules across Sentinel and Defender.[^sen-export-rules] In GCC Moderate, a hunting query can't read both Sentinel and Defender tables.[^sen-gccm] So *(risk-based recommended)*:

| The rule reads | Write it as |
|---|---|
| Defender tables only | A custom detection ([Defender XDR guide, Gate 7](defender-xdr-implementation.md#step-7-advanced-hunting-and-detections-as-code)) |
| Workspace tables only | A Sentinel analytics rule |
| Both | A Sentinel analytics rule, with the Defender table streamed into the workspace |

: Which kind of rule to write {.striped .hover}

![Which kind of rule to write.](../../images/diagrams/guides/art/sentinel-which-kind-of-rule.png){#fig-sentinel-which-kind-of-rule fig-alt="Which Kind of Rule Should I Write? What does it need to read? Only Defender's data: A Defender custom detection. Only Sentinel's data: A Sentinel rule. Both: A Sentinel rule. Send Defender's data to Sentinel first. In GCC, one search cannot read both: As of December 2026."}

**Choose the pipeline.** Sentinel's Repositories feature syncs from GitHub or Azure DevOps, but it is in preview,[^sen-feat] and creating a connection needs the Owner role on the resource group.[^sen-repo] The steps below use the agency's own pipeline and ordinary Azure deployments instead. The same Bicep files work with either.

![The rules in the repository and the rules in the workspace.](../../images/diagrams/guides/art/sentinel-two-lists-of-rules.png){#fig-sentinel-two-lists-of-rules fig-alt="The Rule in the Code. The Rule in the Portal. Are they the same? In the code: What you agreed to. Two people looked at it; You can see who changed it. In the portal: What is really running. Someone turned one off; Someone added one by hand. Compare them each month: Every difference is a change that nobody wrote down."}

1. **Write the rule as a Bicep file.** This one is FMP-DET-23, a deleted diagnostic setting. It reads `AzureActivity`, which is free to ingest:

    ```bicep
    param workspaceName string

    resource workspace 'Microsoft.OperationalInsights/workspaces@2023-09-01' existing = {
      name: workspaceName
    }

    resource rule 'Microsoft.SecurityInsights/alertRules@2025-09-01' = {
      scope: workspace
      name: guid('FMP-DET-23')
      kind: 'Scheduled'
      properties: {
        displayName: 'FMP-DET-23 Diagnostic setting deleted'
        description: 'Someone deleted a diagnostic setting, so a resource may have stopped logging.'
        severity: 'High'
        enabled: true
        query: '''
    AzureActivity
    | where OperationNameValue =~ "Microsoft.Insights/diagnosticSettings/delete"
    | summarize arg_max(TimeGenerated, *) by CorrelationId
    | project TimeGenerated, Caller, CallerIpAddress, ActivityStatusValue, _ResourceId
    '''
        queryFrequency: 'PT1H'
        queryPeriod: 'PT1H'
        triggerOperator: 'GreaterThan'
        triggerThreshold: 0
        suppressionEnabled: false
        suppressionDuration: 'PT1H'
        tactics: [ 'DefenseEvasion' ]
        entityMappings: [
          { entityType: 'IP', fieldMappings: [ { identifier: 'Address', columnName: 'CallerIpAddress' } ] }
        ]
        incidentConfiguration: { createIncident: false }
      }
    }
    ```

2. **Preview, review, deploy.** A second person reviews the change before the last command (PowerShell 7):[^sen-whatif]

    ```powershell
    New-AzResourceGroupDeployment -ResourceGroupName '<resource-group>' -TemplateFile '<rule-file>' `
      -workspaceName '<workspace-name>' -WhatIf
    ```

    ```powershell
    New-AzResourceGroupDeployment -ResourceGroupName '<resource-group>' -TemplateFile '<rule-file>' `
      -workspaceName '<workspace-name>'
    ```

3. **Test it.** Delete a diagnostic setting in the test subscription. A rule that has never fired on a real example isn't finished.
4. **Watch it quietly, then promote it.** `createIncident: false` is Book 12's alert-only stage. **Once the workspace is in the Defender portal, alerts from these rules aren't visible there**,[^sen-move] so analysts need another way to review them. Run this against the workspace each day:

    ```kusto
    SecurityAlert
    | where TimeGenerated > ago(1d)
    | where ProductName == "Azure Sentinel"
    | summarize arg_max(TimeGenerated, *) by SystemAlertId
    | summarize Alerts = count(), Last = max(TimeGenerated) by AlertName, AlertSeverity
    | sort by Alerts desc
    ```

    Confirm in the test workspace that an alert-only rule's alerts appear in this result. If they don't, turn on incidents and tag them as a trial instead. To promote a rule, change `createIncident` to `true` in the file and deploy again.
5. **Delete in both places.** Removing a rule from the repository doesn't remove it from the workspace.[^sen-repo-del] Retire it in both, under one change record.
6. **Freeze the portal.** Only the deployment identity holds Microsoft Sentinel Contributor. Everyone else reads.

**Rollback.** Deploy the previous version of the file. To stop a noisy rule at once, deploy it with `enabled: false`.

**Done when.** Every rule in the workspace is in the repository with the same settings, and each one has fired in a test.

::: {.callout-important}
## Validate (G5 Deploy rules as code)
- **The workspace matches the library** (PowerShell 7, read-only).[^sen-api] The pipeline writes `rule-library.csv` with the columns `name`, `Enabled` and `CreatesIncident`. The `name` is the rule's GUID.

    ```powershell
    $path = '/subscriptions/<subscription-id>/resourceGroups/<resource-group>/providers/Microsoft.OperationalInsights/workspaces/<workspace-name>/providers/Microsoft.SecurityInsights/alertRules?api-version=2025-09-01'
    $deployed = while ($path) {
      $page = (Invoke-AzRestMethod -Method GET -Path $path).Content | ConvertFrom-Json
      $page.value
      $path = if ($page.nextLink) { ([uri]$page.nextLink).PathAndQuery }
    }
    $deployed | Select-Object name, kind,
        @{ n = 'DisplayName'; e = { $_.properties.displayName } },
        @{ n = 'Enabled'; e = { $_.properties.enabled } },
        @{ n = 'CreatesIncident'; e = { $_.properties.incidentConfiguration.createIncident } },
        @{ n = 'LastModified'; e = { $_.properties.lastModifiedUtc } } |
      Export-Csv "<evidence-folder>/deployed-rules.csv" -NoTypeInformation
    $library = Import-Csv "<evidence-folder>/rule-library.csv"
    Compare-Object $library (Import-Csv "<evidence-folder>/deployed-rules.csv") -Property name, Enabled, CreatesIncident |
      Select-Object name, Enabled, CreatesIncident, @{ n = 'Where'; e = { if ($_.SideIndicator -eq '<=') { 'library' } else { 'workspace' } } }
    ```

    On made-up rules, it returned:

    ```text
    name     Enabled CreatesIncident Where
    ----     ------- --------------- -----
    bbbb2222 False   False           workspace
    cccc3333 True    True            workspace
    bbbb2222 True    False           library
    ```

    Here `bbbb2222` is enabled in the library but was turned off in the workspace, and `cccc3333` was made in the portal. Pass: no rows.
- **The query text matches too.** This check compares settings only. Before signing the gate, run the `-WhatIf` deployment for every rule file. Pass: it reports no change.
- Gate owner: the detection engineer.
:::

<!-- labs:begin try-g5 (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-tip}
## Try it: G5 Deploy rules as code
- **On a laptop, no tenant:** [Chapter 05, Lab 1](../../project-plans/developer-workbooks/microsoft-sentinel/05-rules-as-code.md#lab-1-fixtures-no-tenant) of *Rules as Code*
- **In a test workspace:** [Chapter 05, Lab 2](../../project-plans/developer-workbooks/microsoft-sentinel/05-rules-as-code.md#lab-2-a-test-workspace)
- **As training:** [Module 3: Rules as code](../../training/microsoft-sentinel/03-rules-as-code.md), with a knowledge check
:::

<!-- labs:end -->

**Supports** CM-3(2), CM-2 and SI-4. **KSIs:** KSI-CMT-VTD (with CM-3(2)), KSI-MLA-EVC (with CM-2) and KSI-MLA-RVL (with SI-4). **Evidence:** the commit history, review approvals, `deployed-rules.csv`, the empty comparison and each rule's test record.

## Step 6: Control the cost {#step-6-control-the-cost}

Sentinel's bill comes mostly from how much data arrives and how long it stays. Cut the waste, not the coverage.

![What to cut first, and what never to cut.](../../images/diagrams/guides/art/sentinel-cut-this-first.png){#fig-sentinel-cut-this-first fig-alt="Do Not Save Money by Going Blind: What to cut first. 1. Logs that arrive twice: Cut one. 2. Events nobody needs: Stop them at the source. 3. Logs that are not about security: Put them somewhere cheaper. 4. Copies that Defender already has: It keeps 30 days. Never: a log that a rule reads: In cheap storage, the rule cannot read it. After each cut, test the rules again: Do they still go off?"}

1. **Measure.** Run the volume query below for a full month.
2. **Know what is already paid for.** The first 90 days of retention in a Sentinel workspace are included. Longer analytics retention is charged.[^sen-bill] Six months of searchable detection data therefore has a price. Put it in the budget, because it is part of the design.
3. **Cut in this order** *(risk-based recommended)*:
    1. Data that arrives twice, such as one appliance sending both Syslog and CEF.
    2. Events no rule, hunt or record requirement needs, filtered at the source.
    3. Non-security data. Every table in a Sentinel workspace is charged at Sentinel rates, so Microsoft suggests a separate workspace for it.[^sen-red]
    4. Raw Defender tables that no Sentinel rule reads. Defender keeps 30 days of them without ingestion.[^sen-defportal]
    5. High-volume data used only for investigation. Consider the data lake tier, if it is available to the agency.
4. **Then look at price.** Commitment tiers start at 100 GB a day.[^sen-bill] Read the current terms on [Learn's cost page](https://learn.microsoft.com/azure/sentinel/billing-reduce-costs) before choosing one.
5. **Set a budget alert** in Microsoft Cost Management, and give it to a named person.
6. **Put each cut through the register.** If the source has a rule in the `Rules` column, the detection engineer has to agree.

**Done when.** The monthly cost is measured, budgeted and owned, and every reduction has a change record.

::: {.callout-important}
## Validate (G6 Control the cost)
- **The paid volume is known, by table** (KQL):[^sen-usage]

    ```kusto
    Usage
    | where TimeGenerated > ago(32d)
    | where StartTime >= startofday(ago(31d)) and EndTime < startofday(now())
    | where IsBillable == true
    | summarize BillableGB = round(sum(Quantity) / 1000., 2) by DataType
    | sort by BillableGB desc
    ```

    Pass: the five largest tables are all on the source register, each with a rule or a written reason.
- **No cut blinded a rule.** After each reduction, rerun the test for every rule that reads that table. Pass: each one still fires.
- Gate owner: security engineering, with the budget owner.
:::

<!-- labs:begin try-g6 (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-tip}
## Try it: G6 Control the cost
- **On a laptop, no tenant:** [Chapter 06, Lab 1](../../project-plans/developer-workbooks/microsoft-sentinel/06-cost-without-blind-spots.md#lab-1-fixtures-no-tenant) of *Cost Without Blind Spots*
- **In a test workspace:** [Chapter 06, Lab 2](../../project-plans/developer-workbooks/microsoft-sentinel/06-cost-without-blind-spots.md#lab-2-a-test-workspace)
- **On a laptop, no tenant:** [Chapter 07, Lab 1](../../project-plans/developer-workbooks/microsoft-sentinel/07-the-move-to-the-defender-portal.md#lab-1-fixtures-no-tenant) of *The Move to the Defender Portal*
- **In a test workspace:** [Chapter 07, Lab 2](../../project-plans/developer-workbooks/microsoft-sentinel/07-the-move-to-the-defender-portal.md#lab-2-a-test-workspace)
- **As training:** [Module 4: Cost and the portal move](../../training/microsoft-sentinel/04-cost-and-the-portal-move.md), with a knowledge check
:::

<!-- labs:end -->

**Supports** AU-4 (log storage capacity). **KSI:** none claimed. **Evidence:** the monthly volume by table, the budget, and the change record and retest for each cut.

## Step 7: Move to the Defender portal {#step-7-move-to-the-defender-portal}

After **March 31, 2027**, Sentinel is supported only in the Defender portal. The workspace, its data and its billing stay the same.[^sen-portal] What changes is how incidents are made, and that breaks automation that nobody looks at.

![What the move to the Defender portal can break.](../../images/diagrams/guides/art/sentinel-what-breaks.png){#fig-sentinel-what-breaks fig-alt="The Portal Is Moving. What Breaks? Your data stays where it is. The way alerts come in changes. Rules that ask 'who made this?': Now it always says Microsoft XDR. Tickets that copy the description: That part will be blank. Rules that look at the title: Titles can change. Several alerts: May become one. Trial alerts: You cannot see them there. Move the test one first: Follow one real example from alert to closed ticket."}

**Check these first.** Each one can stop the move or surprise the SOC:

| Check | Why |
|---|---|
| **Private-only query access** | If the workspace allows queries only over private endpoints, the Defender portal can't read Sentinel data[^sen-move] |
| **Customer-managed keys** | Logs stay encrypted with the agency's key. Alerts and incidents don't[^sen-move] |
| **Table-level permissions on `IdentityInfo`** | They stop working in the Defender portal[^sen-move] |
| **More than one workspace** | One is the **primary**. Only its alerts are correlated with Defender's. The Defender connectors in the others are disconnected[^sen-multi] |
| **Data handling terms** | Defender XDR's data policies apply in place of Sentinel's.[^sen-move] The ISSO and privacy officer should read both |

: Checks before connecting a workspace {.striped .hover}

**What changes for rules and automation:**[^sen-move]

- Defender makes every incident, and may merge several into one. The Fusion rule and the Microsoft security rules are turned off.
- The incident provider is always *Microsoft XDR*. A condition on the provider no longer separates Sentinel incidents from Defender ones, so the rule can run on both.
- The `SecurityIncident` table loses its `Description` field. Ticketing that copies it will send a blank.
- Incident titles can change. Use the analytics rule's name in conditions, not the title.
- An automation rule can take up to 10 minutes to run after an alert.
- Incidents created by hand or by a playbook in Sentinel don't appear in the Defender portal.

**Steps.**

1. Export the automation rules, and fix the ones the Validate step lists.
2. Update the ticketing integration: use `providerIncidentUrl` for the link,[^sen-move] and stop depending on the description.
3. Connect the **test** workspace: **System** > **Settings** > **Microsoft Sentinel** > **Connect a workspace**. This needs Security Administrator in Entra ID, plus either Owner on the subscription or User Access Administrator with Microsoft Sentinel Contributor.[^sen-onb] Use PIM, and remove the roles afterward.
4. If the SOC relies on today's incident grouping, select **Retain Sentinel incident creation behavior for XDR alerts** during onboarding.[^sen-group]
5. Run one real example from start to finish: test event, alert, incident, automation, ticket, closure.
6. Train the analysts. The single queue mixes endpoint, identity, email and log alerts, so triage by product no longer works.
7. Connect production at a quiet time, with the SOC lead watching. Repeat step 5.
8. Update the incident response plan, runbooks and saved links.

**Rollback.** Disconnect the workspace in the same settings page. That also disconnects the Defender XDR connector, so reconnect it at once or Defender incidents stop arriving.[^sen-onb] After March 31, 2027, this is no longer a way back. Redirection from the Azure portal can be turned off for only two weeks at a time, for one user, until then.[^sen-defportal]

**Done when.** Production is connected, the start-to-finish test passed, and no runbook points to the Azure portal.

::: {.callout-important}
## Validate (G7 Move to the Defender portal)
- **No automation rule depends on a field that changed** (PowerShell 7, read-only):[^sen-autoapi]

    ```powershell
    $path = '/subscriptions/<subscription-id>/resourceGroups/<resource-group>/providers/Microsoft.OperationalInsights/workspaces/<workspace-name>/providers/Microsoft.SecurityInsights/automationRules?api-version=2025-09-01'
    $automation = while ($path) {
      $page = (Invoke-AzRestMethod -Method GET -Path $path).Content | ConvertFrom-Json
      $page.value
      $path = if ($page.nextLink) { ([uri]$page.nextLink).PathAndQuery }
    }
    $automation | ForEach-Object {
      $json = $_ | ConvertTo-Json -Depth 20
      foreach ($field in 'IncidentTitle', 'IncidentDescription', 'IncidentProviderName') {
        if ($json -match $field) { [pscustomobject]@{ Rule = $_.properties.displayName; Uses = $field } }
      }
    } | Export-Csv "<evidence-folder>/automation-to-fix.csv" -NoTypeInformation
    ```

    Pass: the file is empty, or each rule in it has been tested since the move. Playbooks aren't covered: search their definitions for the same fields.
- **Defender is making the incidents** (KQL):

    ```kusto
    SecurityIncident
    | where TimeGenerated > ago(1d)
    | summarize Incidents = dcount(IncidentNumber) by ProviderName
    ```

    Pass: incidents created after the move show `Microsoft XDR`.
- **The whole chain works.** The test event from step 5 has an incident, a ticket with a working link, and a closure.
- Gate owner: the SOC lead.
:::

<!-- labs:begin try-g7 (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-tip}
## Try it: G7 Move to the Defender portal
- **On a laptop, no tenant:** [Chapter 06, Lab 1](../../project-plans/developer-workbooks/microsoft-sentinel/06-cost-without-blind-spots.md#lab-1-fixtures-no-tenant) of *Cost Without Blind Spots*
- **In a test workspace:** [Chapter 06, Lab 2](../../project-plans/developer-workbooks/microsoft-sentinel/06-cost-without-blind-spots.md#lab-2-a-test-workspace)
- **On a laptop, no tenant:** [Chapter 07, Lab 1](../../project-plans/developer-workbooks/microsoft-sentinel/07-the-move-to-the-defender-portal.md#lab-1-fixtures-no-tenant) of *The Move to the Defender Portal*
- **In a test workspace:** [Chapter 07, Lab 2](../../project-plans/developer-workbooks/microsoft-sentinel/07-the-move-to-the-defender-portal.md#lab-2-a-test-workspace)
- **As training:** [Module 4: Cost and the portal move](../../training/microsoft-sentinel/04-cost-and-the-portal-move.md), with a knowledge check
:::

<!-- labs:end -->

**Supports** IR-4, CM-3 and AU-6. **KSIs:** KSI-INR-RIR (with IR-4), KSI-CMT-LMC (with CM-3) and KSI-MLA-RVL (with AU-6). **Evidence:** the completed checks, the fixed automation list, the test's records and the updated response plan.

## Step 8: Operate and keep evidence {#step-8-operate-and-keep-evidence}

Detections decay: sources go quiet, queries break and thresholds stop making sense. These checks catch it.

| How often | Check | Who |
|---|---|---|
| Daily | Stale sources (G3) and alert-only results (G5) | SOC |
| Weekly | Failed and disabled rules | Detection engineer |
| Monthly | Register against workspace (G4), library against workspace (G5), cost (G6), rule changes | Security engineering |
| Quarterly | Each rule reviewed and retested; access reviewed | Detection engineer, ISSO |
| Yearly | The register, with the Agency Logging Plan | CISO |

: The operating rhythm; the frequencies are risk-based recommended {.striped .hover}

![The operating rhythm.](../../images/diagrams/guides/art/sentinel-who-checks-when.png){#fig-sentinel-who-checks-when fig-alt="Who Checks What, and When? Rules wear out. Look after them. Every day: Is any log quiet? Every week: Did any rule fail? Every month: Does it match the plan? What did it cost? Every 3 months: Test each rule again. Every year: Read the whole plan. Write down what you found: That is your proof."}

[Book 12, Chapter 12](../b12-security-operations/12-evidence-metrics-and-continuous-monitoring.md#the-metric-set) defines the metrics to report, and [Chapter 11](../b12-security-operations/11-detection-engineering-and-response.md#rule-lifecycle-and-testing) the rule review.

**Done when.** A month's checks are on file, and each failure has an owner and a fix.

::: {.callout-important}
## Validate (G8 Operate and keep evidence)
- **No rule is failing quietly** (KQL; needs health monitoring from G3):[^sen-rulehealth]

    ```kusto
    _SentinelHealth()
    | where TimeGenerated > ago(7d)
    | where SentinelResourceType == "Analytics Rule"
    | where Status != "Success"
    | summarize Failures = count(), Last = max(TimeGenerated) by SentinelResourceName, Reason
    | sort by Failures desc
    ```

    Pass: no rows, or each has an open ticket. Microsoft turns off a scheduled rule after repeated permanent failures. Find those with the [Book 12 check](../b12-security-operations/11-detection-engineering-and-response.md#rule-lifecycle-and-testing).
- **Only the pipeline changed rules:**[^sen-rulehealth]

    ```kusto
    _SentinelAudit()
    | where TimeGenerated > ago(31d)
    | where SentinelResourceType == "Analytic Rule"
    | extend Caller = tostring(ExtendedProperties.CallerName)
    | summarize Changes = count(), Last = max(TimeGenerated) by Caller, Activity = Description
    ```

    Pass: every caller is the deployment identity. Any other name is an unrecorded change. Learn spells the resource type differently in these two tables, so keep both spellings.
- **If rule health isn't available.** It is in preview,[^sen-feat] so a GCC tenant may not have it. The G5 comparison still finds rules that were turned off.
- Gate owner: security engineering. The ISSO files the evidence.
:::

<!-- labs:begin try-g8 (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-tip}
## Try it: G8 Operate and keep evidence
- **On a laptop, no tenant:** [Chapter 08, Lab 1](../../project-plans/developer-workbooks/microsoft-sentinel/08-operating-and-evidence.md#lab-1-fixtures-no-tenant) of *Operating and Evidence*
- **In a test workspace:** [Chapter 08, Lab 2](../../project-plans/developer-workbooks/microsoft-sentinel/08-operating-and-evidence.md#lab-2-a-test-workspace)
- **On a laptop, no tenant:** [Chapter 09, Lab 1](../../project-plans/developer-workbooks/microsoft-sentinel/09-deploying-to-test-and-production.md#lab-1-fixtures-no-tenant) of *Deploying to Test and Production*
- **In a test workspace:** [Chapter 09, Lab 2](../../project-plans/developer-workbooks/microsoft-sentinel/09-deploying-to-test-and-production.md#lab-2-a-test-workspace)
- **As training:** [Module 5: The monthly run and its evidence](../../training/microsoft-sentinel/05-the-monthly-run-and-its-evidence.md), with a knowledge check
:::

<!-- labs:end -->

**Supports** AU-6, CA-7 and AU-5. **KSIs:** KSI-MLA-RVL (with AU-6), KSI-MLA-EVC (with CA-7) and KSI-MLA-OSM (with AU-5). **Evidence:** the dated results of each check, and the tickets they opened.

## Who does what {#raci}

A = accountable, R = does the work, C = consulted, I = informed *(risk-based recommended)*. The decisions behind these gates are in [Book 12, Chapter 10](../b12-security-operations/10-who-runs-security-operations.md#the-responsibility-matrix).

| Gate | CISO | Security engineering | SOC lead | Source owners | Records and privacy | ISSO |
|---|---|---|---|---|---|---|
| G1 Inventory | I | A, R | C | C | I | C |
| G2 Register | A | R | C | C | C | C |
| G3 Connectors | I | A, R | C | R | I | I |
| G4 Retention | C | A, R | C | I | Approves reductions | C |
| G5 Rules | C | A, R | C | C | I | I |
| G6 Cost | C | A, R | C | C | I | I |
| G7 Portal | C | R | A, R | I | C | C |
| G8 Evidence | I | A, R | R | C | I | R |

: Roles by gate {.striped .hover}

## Requirements and KSIs {#requirements-and-ksis}

The gates support these requirements. They don't decide them: the agency sets the parameters and procedures, and its assessor judges the result. [Book 12, Appendix A](../b12-security-operations/appendix-a-requirements-mapping.md) and the [federal framework crosswalk](../../reference/federal-framework-crosswalk.md) have the full mappings. KSIs are FedRAMP indicators for cloud providers; the agency uses them as a shared vocabulary for its own evidence.

| Gate | Requirement it supports | KSI | What the ISSO keeps |
|---|---|---|---|
| G1 | CM-8, AC-6 | KSI-PIY-GIV, KSI-IAM-ELP | Workspace, connector, rule and access lists |
| G2 | AU-2, AU-11; OMB M-26-14 logging plan | KSI-MLA-LET, KSI-MLA-OSM | Approved source register |
| G3 | AU-12, AU-5, AU-6(3) | KSI-MLA-LET, KSI-MLA-OSM | Freshness results, silence test |
| G4 | AU-11, AU-9; OMB M-26-14 retention | KSI-MLA-OSM | Retention export, immutability policy |
| G5 | CM-3(2), CM-2, SI-4 | KSI-CMT-VTD, KSI-MLA-EVC, KSI-MLA-RVL | Commits, approvals, comparison, test records |
| G6 | AU-4 | — | Volume by table, budget, cuts |
| G7 | IR-4, CM-3, AU-6 | KSI-INR-RIR, KSI-CMT-LMC, KSI-MLA-RVL | Checks, fixed automation, end-to-end test |
| G8 | AU-6, CA-7, AU-5 | KSI-MLA-RVL, KSI-MLA-EVC, KSI-MLA-OSM | Dated check results and tickets |

: Requirements and KSIs by gate {.striped .hover}

## Dangers and how to avoid them {#dangers}

| Danger | What goes wrong | How to avoid it |
|---|---|---|
| **A quiet source** | Every rule that reads it stops working, and nothing looks broken | Alert on silence and on volume drops (G3) |
| **A detection table moved to the lake tier** | The cost falls and the detections stop | Check the register before any tier change (G4, G6) |
| **Retention left at the default** | The evidence is gone before the investigation starts | Compare with the register monthly (G4) |
| **Rules edited in the portal** | The next deployment overwrites the fix, or nobody knows it exists | Read-only portal; monthly comparison (G5) |
| **Alert-only rules after the portal move** | Analysts can't see the alerts, so the trial proves nothing | Query the workspace daily (G5) |
| **Automation that filters on the provider or title** | A playbook runs on the wrong incidents, or on none | Export and fix before the move (G7) |
| **Private-only queries** | The Defender portal shows no Sentinel data | Check before connecting (G7) |
| **Disconnecting to undo a problem** | Defender incidents stop arriving too | Reconnect the Defender XDR connector at once (G7) |
| **A design built on a preview** | The feature isn't there for GCC | Test in the agency's tenant; keep the fallback (G5, G8) |

: Dangers in running Microsoft Sentinel {.striped .hover}

## What couldn't be verified {#what-couldnt-be-verified}

- **Previews in GCC.** Learn says preview features in the Defender portal are commercial only, and also lists several as available in Azure commercial, where GCC workspaces live. No tenant was checked.
- **The data lake in GCC.** Learn gives regions, not Microsoft 365 plans.
- **Cross-table rules in GCC Moderate.** Learn states the limit for hunting queries. That a Sentinel analytics rule over streamed Defender tables avoids it is an inference.
- **Alert-only alerts.** Learn says they aren't visible in the Defender portal. It doesn't say whether they still reach the `SecurityAlert` table, so Gate 5 tests that.
- **Default retention.** One Learn page says Sentinel keeps data 90 days, and the same page also says 30 days by default with 90 free.[^sen-tiers] Set every table explicitly.
- **The KQL and the Bicep file.** They use documented tables, columns and properties, but weren't run or compiled.
- **The 50 percent drop, the check frequencies and the example days.** They are starting points, not federal values.

## Back to the books

[Book 12](../b12-security-operations/index.md): [Chapter 01](../b12-security-operations/01-you-cant-defend-what-you-cant-see.md) (logging requirements) · [Chapter 05](../b12-security-operations/05-from-log-warehouse-to-detection.md) (connectors) · [Chapter 10](../b12-security-operations/10-who-runs-security-operations.md) (roles) · [Chapter 11](../b12-security-operations/11-detection-engineering-and-response.md) (rules and response) · [Chapter 12](../b12-security-operations/12-evidence-metrics-and-continuous-monitoring.md) (retention and metrics). Guides: [Defender XDR](defender-xdr-implementation.md) · [Security Tool Selection](security-tool-selection-implementation.md) · [Daily Checks Dashboard](daily-checks-dashboard-implementation.md).

<!-- revisions:start: generated by scripts/generate_revisions.py from data/editions.yml; edit those, not this section -->

## Version and revision history {#version-history}

This guide has not been published in an edition yet. Each edition is kept, with its Word editions, decks and videos, on the [Archive](../../about/archive.md) page. Every change so far is in the [commit history](https://github.com/WhalerMike/modernization-workbook/commits/main/docs/books/guides/sentinel-implementation.md).

<!-- revisions:end -->

[^sen-portal]: Microsoft Learn, "Microsoft Sentinel in the Microsoft Defender portal" (Azure portal support ends March 31, 2027; redirection doesn't change data, workspaces or billing), <https://learn.microsoft.com/azure/sentinel/microsoft-sentinel-defender-portal> (accessed Dec 16, 2026).
[^sen-defportal]: Microsoft Learn, "Microsoft Sentinel in the Microsoft Defender portal" ("Data and cost"; "Manage redirection to the Defender portal"), <https://learn.microsoft.com/azure/sentinel/microsoft-sentinel-defender-portal> (accessed Dec 16, 2026).
[^sen-feat]: Microsoft Learn, "Microsoft Sentinel feature support for Azure commercial/other clouds" ("Experience in the Defender portal"; "Analytics"; "Content and content management"; "Normalization"), <https://learn.microsoft.com/azure/sentinel/feature-availability> (accessed Dec 16, 2026).
[^sen-gccm]: Microsoft Learn, "Advanced hunting with Microsoft Sentinel data in Microsoft Defender" (GCC-M limitation), <https://learn.microsoft.com/defender-xdr/advanced-hunting-microsoft-defender> (accessed Dec 16, 2026).
[^sen-data]: Microsoft Learn, "Manage data tiers and retention in Microsoft Sentinel" ("Known limitations"), <https://learn.microsoft.com/azure/sentinel/manage-data-overview> (accessed Dec 16, 2026).
[^sen-geo]: Microsoft Learn, "Geographical availability and data residency in Microsoft Sentinel" ("Supported regions"), <https://learn.microsoft.com/azure/sentinel/geographical-availability-data-residency> (accessed Dec 16, 2026).
[^sen-roles]: Microsoft Learn, "Roles and permissions in the Microsoft Sentinel platform," <https://learn.microsoft.com/azure/sentinel/roles> (accessed Dec 16, 2026).
[^sen-ret]: Microsoft Learn, "Manage data retention in a Log Analytics workspace" ("How retention modifications work"; "Permissions required"), <https://learn.microsoft.com/azure/azure-monitor/logs/data-retention-configure> (accessed Dec 16, 2026).
[^sen-ps]: Microsoft Learn, "Get-AzSentinelOnboardingState," <https://learn.microsoft.com/powershell/module/az.securityinsights/get-azsentinelonboardingstate>, and "Get-AzSentinelDataConnector," <https://learn.microsoft.com/powershell/module/az.securityinsights/get-azsentineldataconnector> (accessed Dec 16, 2026).
[^sen-bill]: Microsoft Learn, "Plan costs and understand Microsoft Sentinel pricing and billing" ("Free data sources"; "Interactive and total data retention costs"; "Analytics tier"), <https://learn.microsoft.com/azure/sentinel/billing> (accessed Dec 16, 2026).
[^sen-red]: Microsoft Learn, "Reduce costs for Microsoft Sentinel" ("Separate non-security data in a different workspace"; "Use data collection rules for your Windows Security Events"), <https://learn.microsoft.com/azure/sentinel/billing-reduce-costs> (accessed Dec 16, 2026).
[^sen-ama]: Microsoft Learn, "Migrate to Azure Monitor Agent from Log Analytics agent," <https://learn.microsoft.com/azure/azure-monitor/agents/azure-monitor-agent-migration> (accessed Dec 16, 2026).
[^sen-health]: Microsoft Learn, "Turn on auditing and health monitoring in Microsoft Sentinel," <https://learn.microsoft.com/azure/sentinel/enable-monitoring> (accessed Dec 16, 2026).
[^sen-table]: Microsoft Learn, "Update-AzOperationalInsightsTable," <https://learn.microsoft.com/powershell/module/az.operationalinsights/update-azoperationalinsightstable>, and "Get-AzOperationalInsightsTable," <https://learn.microsoft.com/powershell/module/az.operationalinsights/get-azoperationalinsightstable> (accessed Dec 16, 2026).
[^sen-lake]: Microsoft Learn, "Microsoft Sentinel data lake direct ingestion guidance" ("Analytics rules and custom detections"), <https://learn.microsoft.com/azure/sentinel/datalake/sentinel-lake-log-ingestion-guidance> (accessed Dec 16, 2026).
[^sen-lakeonb]: Microsoft Learn, "Onboard to Microsoft Sentinel data lake and graph" ("Changes that occur when onboarding"; "How onboarding affects existing Microsoft Sentinel workspaces"), <https://learn.microsoft.com/azure/sentinel/datalake/sentinel-lake-onboarding> (accessed Dec 16, 2026). Learn says a newer workspace onboarding, from September 2026, doesn't need these steps.
[^sen-export]: Microsoft Learn, "Log Analytics data export rules in Azure Monitor" ("Overview"), <https://learn.microsoft.com/azure/azure-monitor/logs/logs-data-export> (accessed Dec 16, 2026).
[^sen-export-rules]: Microsoft Learn, "Import and export Microsoft Sentinel analytics rules" (custom detections as the best way to create new rules), <https://learn.microsoft.com/azure/sentinel/import-export-analytics-rules> (accessed Dec 16, 2026).
[^sen-repo]: Microsoft Learn, "Manage content as code with Microsoft Sentinel repositories" ("Plan your repository connection"), <https://learn.microsoft.com/azure/sentinel/ci-cd-custom-content> (accessed Dec 16, 2026).
[^sen-repo-del]: Microsoft Learn, "Deploy custom content from your repository" ("Delete content"), <https://learn.microsoft.com/azure/sentinel/ci-cd> (accessed Dec 16, 2026). An ordinary incremental Azure deployment behaves the same way.
[^sen-whatif]: Microsoft Learn, "Bicep what-if: preview changes before deployment," <https://learn.microsoft.com/azure/azure-resource-manager/bicep/deploy-what-if>, and "Microsoft.SecurityInsights alertRules 2025-09-01" (rule properties), <https://learn.microsoft.com/azure/templates/microsoft.securityinsights/2025-09-01/alertrules> (accessed Dec 16, 2026).
[^sen-move]: Microsoft Learn, "Transition your Microsoft Sentinel environment to the Defender portal," <https://learn.microsoft.com/azure/sentinel/move-to-defender> (accessed Dec 16, 2026).
[^sen-api]: Microsoft Learn, "Alert Rules - List" (API version 2025-09-01), <https://learn.microsoft.com/rest/api/securityinsights/alert-rules/list> (accessed Dec 16, 2026).
[^sen-autoapi]: Microsoft Learn, "Automation Rules - List" (API version 2025-09-01; condition property names), <https://learn.microsoft.com/rest/api/securityinsights/automation-rules/list> (accessed Dec 16, 2026).
[^sen-usage]: Microsoft Learn, "Manage and monitor costs for Microsoft Sentinel" (queries on the `Usage` table), <https://learn.microsoft.com/azure/sentinel/billing-monitor-costs> (accessed Dec 16, 2026).
[^sen-multi]: Microsoft Learn, "Multiple Microsoft Sentinel workspaces in the Defender portal" ("Primary and secondary workspaces"), <https://learn.microsoft.com/azure/sentinel/workspaces-defender-portal> (accessed Dec 16, 2026).
[^sen-onb]: Microsoft Learn, "Connect Microsoft Sentinel to the Microsoft Defender portal" (roles; onboarding and offboarding), <https://learn.microsoft.com/azure/sentinel/microsoft-sentinel-onboard> (accessed Dec 16, 2026).
[^sen-group]: Microsoft Learn, "Migrate Microsoft Sentinel incident creation rules to alert grouping in Microsoft Defender," <https://learn.microsoft.com/azure/sentinel/migrate-sentinel-incident-creation-rules-alert-grouping> (accessed Dec 16, 2026).
[^sen-rulehealth]: Microsoft Learn, "Monitor the health and audit the integrity of your Microsoft Sentinel analytics rules," <https://learn.microsoft.com/azure/sentinel/monitor-analytics-rule-integrity> (accessed Dec 16, 2026).
[^sen-tiers]: Microsoft Learn, "Manage tables, tiers, and retention in Sentinel" ("How data tiers and retention work"; "Compare the analytics and data lake tiers"), <https://learn.microsoft.com/azure/sentinel/manage-table-tiers-retention> (accessed Dec 16, 2026).
