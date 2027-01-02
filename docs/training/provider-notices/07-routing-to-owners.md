---
title: "Module 7: Routing to owners"
description: "Gate G6 and workbook Chapter 06: write and check a routing file of ordered rules, route two weeks of fictional notices from five providers as a dry run, read a Ticket-to-Machine task payload with its severity, response window, the provider's own action date and the five clauses of the request chain, and see why a re-run writes nothing and a provider's closure asks for the re-read instead of closing the task. About 65 minutes, with a lab on fixtures and a ServiceNow developer instance lab."
doc-type: training-module
research-status: draft
research-type: training module
research-book: "Books 13, 15"
series-order: 7
review-status: approved
reviewed-sha256: 59c2c65d2db52e66d3970da0ea946d4a44fe61e2d98754189be6d967bad3e1a1
last-reviewed: 2027-01-01
---
# Module 7: Routing to owners {.unnumbered}

*Part of the [Provider Notices learning path](index.md). Gate G6 Routing. Workbook [Chapter 06](../../project-plans/developer-workbooks/provider-notices/06-routing-to-owners-and-ticket-to-machine-tasks.md). About 65 minutes.*

**Watch:** the narrated deck for this module (about 14 minutes, captions): [▶ Watch](../../presentations/watch.html?v=Training_PN_Module_7_Narrated) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/Training_PN_Module_7_Narrated.mp4) · [Deck source](https://github.com/WhalerMike/modernization-workbook/tree/main/presentations/training-pn-module-7) · [Script](https://github.com/WhalerMike/modernization-workbook/blob/main/presentations/training-pn-module-7/Training_PN_Module_7_Narration_Script.md) · [Captions](https://github.com/WhalerMike/modernization-workbook/blob/main/presentations/training-pn-module-7/Training_PN_Module_7_Narrated.vtt). The deck files join the next edition.

**Also:** the chapter's narrated tour, about 13 minutes: [▶ Watch](../../presentations/watch.html?v=DW_PN_06_Routing_Owners_TTM_Tasks_Narrated).

![The module in one picture.](../../images/diagrams/training/art/tr-pn-07-opening.png){#fig-tr-pn-07-opening fig-alt="Give Each One an Owner: Module 7. The rules go in order. Step 1, A notice comes in: What kind is it? Step 2, Security? Going away? Always a task. Step 3, Does it ask us to act? A task too. Step 4, All the rest: The weekly note. Run it twice: The second time, nothing new should happen."}

## Introduction (3 minutes)

A notice nobody owns is the problem this path started with. Routing is where each notice that needs action gets an owner: a typed task in the service desk's front door, with a severity, a response window and the provider's own date kept beside it. The rest go in the weekly digest. Providers repeat the same notice every week, so the router remembers what it has routed and writes nothing for a notice that hasn't changed. And a provider closing its notice isn't the agency's work being done: a retirement can close on the provider's side while the agency still runs the retired version.

In this module you check the lab's routing, route two fictional weeks from all five providers as a dry run, read one payload in full, and watch a re-run write nothing.

**The federal requirement.** Gate G6 supports SI-5 c and d, CM-3 b and f, CM-4 and CP-2 e. The gate's output is evidence for these controls; your organization still sets their parameters, policy and procedures, and the assessor decides whether each is satisfied. The guide's [Step 6](../../books/guides/provider-notices-implementation.md#step-6-route-notices-to-owners) names them, and the workbook chapter's [Federal requirements and evidence](../../project-plans/developer-workbooks/provider-notices/06-routing-to-owners-and-ticket-to-machine-tasks.md#federal-requirements-and-evidence) table has a row for every lab step.

| Requirement | KSI | Evidence |
|---|---|---|
| CM-3 b (review proposed changes): the routing checked before it runs | KSI-CMT-LMC, KSI-CMT-RVP | `Read-PnRouting` on the agency's routing file |
| SI-5 c and d: disseminate to the people who act, and implement in the established time frames | KSI-SCR-MON | `tasks/`, `tasks.json`, `routing.csv` |
| CM-3 b and f; CM-4 (impact analyses) | KSI-CMT-LMC, KSI-CMT-RVP | The payloads for `change`, `retirement` and `maintenance`, and the change records they open |
| CP-2 e | KSI-RPL-ARP | Payloads with `contingency_review: true` |
| SI-5 d; CM-3 f: routed once, re-runs write nothing, closure asks for the re-read | KSI-SCR-MON, KSI-CMT-LMC | `state.json`, `routing.csv` |

No KSI cites base CM-4; KSI-CMT-LMC and KSI-CMT-VTD cite CM-4(2), as the guide records. KSIs are FedRAMP 20x indicators for cloud service providers. The agency lines this evidence up with what its providers report against them; it doesn't report KSIs itself. Which file supports which indicator is the program's mapping *(design guidance)*. The guide's [Evidence](../../books/guides/provider-notices-implementation.md#evidence) section explains both.

## Learning objectives (1 minute)

After this module, you'll be able to:

- write routing rules in the right order, and say why security advisories and retirements come before the general action-required rule;
- route a collection as a dry run and read what each payload is for: create, update or close;
- read a task payload: severity, priority, response window, the provider's own date, the contingency review flag and the five clauses;
- explain why a re-run writes nothing, and why a provider's closure asks for the re-read instead of closing the task;
- say where the agency's routing is written and kept.

## Prerequisites (1 minute)

- At least one of [Modules 2 to 6](index.md#modules).
- [Book 13, Appendix B](../../books/b13-governance/appendix-b-ticket-to-machine-reference.md): the typed task, its lanes and the five-clause request chain.

## Unit 1: The operating model and the gate (10 minutes)

Read:

- Book 15's [From notice to task to closure](../../books/b15-day2-operations/14-provider-notices.md#from-notice-to-task-to-closure): rules tried in order, a task is a typed task, close on the re-read, changes go through change control.
- The guide's [Step 6](../../books/guides/provider-notices-implementation.md#step-6-route-notices-to-owners): write the routing at work, check it, route as a dry run, and send only once the endpoint exists. Then its Interim path and the Validate (G6) callout: every security advisory and retirement routes to a task, and a second run on the same collection writes no payload.

![The front door the router feeds, from Book 15, Chapter 03: every source of work, machine-raised tickets included, lands in one triage queue and is routed by the authority the task needs.](../../images/diagrams/b15-day2-operations/art/ch03-one-front-door.png){#fig-ch03-one-front-door fig-alt="One Front Door: Every request lands in the same line. The web form: People fill it in. The old mailbox: It feeds the service desk. The machines: Alerts and leftover work. One line, one question: What kind of 'yes' does this need? Not who asked, and not who is shouting. Simple: The help desk does it. Needs an owner: The access team runs it. Not for us: Security or engineering. Simple requests are classes A0 and A1, in the ITSM pipeline. Requests that need an owner are A2 and A3, in the identity governance pipeline. The rest, such as Conditional Access and directory roles, are out of scope for the help desk."}

## Unit 2: The router (12 minutes)

Read the workbook chapter in this order:

- [What the program gives you](../../project-plans/developer-workbooks/provider-notices/06-routing-to-owners-and-ticket-to-machine-tasks.md#what-the-program-gives-you) and [What it leaves to you](../../project-plans/developer-workbooks/provider-notices/06-routing-to-owners-and-ticket-to-machine-tasks.md#what-it-leaves-to-you): the finding contract's severities (P1 immediate, P2 one hour, P3 24 hours, P4 72 hours; program design) and what notices need on top.
- [The routing file](../../project-plans/developer-workbooks/provider-notices/06-routing-to-owners-and-ticket-to-machine-tasks.md#the-routing-file), [The payload](../../project-plans/developer-workbooks/provider-notices/06-routing-to-owners-and-ticket-to-machine-tasks.md#the-payload) and [Runs and state](../../project-plans/developer-workbooks/provider-notices/06-routing-to-owners-and-ticket-to-machine-tasks.md#runs-and-state).
- [Dangers](../../project-plans/developer-workbooks/provider-notices/06-routing-to-owners-and-ticket-to-machine-tasks.md#dangers).
- The kit's [Copilot prompts](https://github.com/WhalerMike/modernization-workbook/blob/main/examples/provider-notices/copilot-prompts.md): how the agency drafts and reviews its own routing at work, in Microsoft 365 Copilot Chat.

![Why a notice needs an owner and not only an email.](../../images/diagrams/guides/art/notices-impl-one-email.png){#fig-notices-impl-one-email fig-alt="One Email to One Person: Is not a plan. Step 1, The provider sends an email: 'This ends in March' Step 2, To one person: Who set it up years ago. Step 3, They changed jobs: Nobody reads it. Step 4, March comes: It stops working. Collect it from the source, and give it to a team: Then it does not matter who left. The dates are made up."}

## Exercise: Lab 1, fixtures, no tenant (25 minutes)

This is the workbook's [Chapter 06, Lab 1](../../project-plans/developer-workbooks/provider-notices/06-routing-to-owners-and-ticket-to-machine-tasks.md#lab-1-fixtures-no-tenant), which explains each result. The teams in the lab's routing are fictional. Step 9 also reads the finding contract in `C:\FMWLabs\provider-notices-code\servicenow-sailpoint`, beside the kit's folder.

<!-- labs:begin lab-1-commands (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-note #lab-1-commands collapse="false" title="Every command in Lab 1"}
Every command in this lab, in order. Each step below says what it does and what to look for.

```powershell
Set-Location C:\FMWLabs\provider-notices-code\provider-notices

$Run = "C:\FMWLabs\results\provider-notices-07-routing-to-owners\lab1\$(Get-Date -AsUTC -Format 'yyyy-MM-ddTHHmmssZ')"
New-Item -ItemType Directory -Path $Run -Force | Out-Null
$Run

# Step 1: Check the lab's routing
Import-Module ./powershell/ProviderNotices/ProviderNotices.psm1
(Read-PnRouting -Path config/routing.json).rules | ForEach-Object { [pscustomobject]@{ id = $_.id; route = $_.route; severity = $_.severity; group = $_.assignmentGroup } } | Format-Table

# Step 2: Try the template as it ships
try { Read-PnRouting -Path templates/routing.template.json } catch { $_.Exception.Message }

# Step 3: Collect every provider from the day-one fixtures
./Invoke-PnCollect.ps1 -SettingsPath tests/fixtures/settings.lab.json -FixturePath tests/fixtures/day1 -AsOf 2026-11-09T12:00:00Z -OutputPath "$Run\day1"

# Step 4: Route them, as a dry run
./Invoke-PnRoute.ps1 -NoticesPath "$Run\day1\notices.json" -RoutingPath config/routing.json -StatePath "$Run\state.json" -OutputPath "$Run\day1-route" -AsOf 2026-11-09T12:00:00Z

# Step 5: Read one payload
$p = Read-PnJson -Path "$Run\day1-route\tasks\create-azure-RT5J-6KL.json"
[pscustomobject]$p | Format-List action, dedupe_key, severity, priority, response_window_seconds, response_due, action_required, action_due, assignment_group, contingency_review, controls, ksis | Out-String -Width 400
[pscustomobject]$p.ticket_to_machine | Format-List lane, c1_origin, c2_approver_role, c3_action, c4_reread_check, c5_evidence_kept | Out-String -Width 400

# Step 6: Route the same collection again, on a copy of the state
Copy-Item "$Run\state.json" "$Run\state-rerun.json"
./Invoke-PnRoute.ps1 -NoticesPath "$Run\day1\notices.json" -RoutingPath config/routing.json -StatePath "$Run\state-rerun.json" -OutputPath "$Run\day1-rerun" -AsOf 2026-11-09T13:00:00Z

# Step 7: Collect and route the second week
./Invoke-PnCollect.ps1 -SettingsPath tests/fixtures/settings.lab.json -FixturePath tests/fixtures/day2 -AsOf 2026-11-16T12:00:00Z -OutputPath "$Run\day2"
./Invoke-PnRoute.ps1 -NoticesPath "$Run\day2\notices.json" -RoutingPath config/routing.json -StatePath "$Run\state.json" -OutputPath "$Run\day2-route" -AsOf 2026-11-16T12:00:00Z

# Step 8: Read what each payload is for
Import-Csv "$Run\day2-route\routing.csv" | Where-Object action | Format-Table change, ruleId, action, severity, noticeId | Out-String -Width 400

# Step 9: Run the router's tests
Invoke-Pester -Path tests/Router.Tests.ps1 -Output None -PassThru | Select-Object PassedCount, FailedCount

# After the steps
Get-ChildItem C:\FMWLabs\results\provider-notices-07-routing-to-owners\lab1 -Name
```

:::

<!-- labs:end -->

<!-- lab-setup:begin lab-1 (generated by scripts/generate_labs.py from data/lab-setup.yml; not part of the reviewed page) -->

Every step runs in PowerShell 7, so you can follow it top to bottom in one window. Open **PowerShell 7** from the Start menu, then go to the kit's folder, where you unzipped it under [Get the code](index.md#get-the-code):

```powershell
Set-Location C:\FMWLabs\provider-notices-code\provider-notices
```

Then make this run's results folder. Its name is the date and time you start, in UTC, so each run keeps its own results and running the lab again never overwrites them:

```powershell
$Run = "C:\FMWLabs\results\provider-notices-07-routing-to-owners\lab1\$(Get-Date -AsUTC -Format 'yyyy-MM-ddTHHmmssZ')"
New-Item -ItemType Directory -Path $Run -Force | Out-Null
$Run
```

Expected output, where `<run>` is your start time, such as `2026-11-25T143005Z`:

```text
C:\FMWLabs\results\provider-notices-07-routing-to-owners\lab1\<run>
```

The run's date is only the folder's name. The data's date is `-AsOf`, which stays the same, so every run's results match this page. The results folder sits outside the kit, so unzipping a newer copy of the kit never touches it.

Prefer Git Bash? Go to the folder with `cd /c/FMWLabs/provider-notices-code/provider-notices`, then type `pwsh` to start PowerShell 7 and make the run folder there, as above: every step is a PowerShell command, and a `$Run` made in Git Bash wouldn't reach PowerShell. In a clone of the repository, use the `examples` folder of the same name.

<!-- lab-setup:end -->

1. **Check the lab's routing:**

    ```powershell
    Import-Module ./powershell/ProviderNotices/ProviderNotices.psm1
    (Read-PnRouting -Path config/routing.json).rules | ForEach-Object { [pscustomobject]@{ id = $_.id; route = $_.route; severity = $_.severity; group = $_.assignmentGroup } } | Format-Table
    ```

    Expected output:

    ```text
    id   route  severity group
    --   -----  -------- -----
    R01  task   P2       Security Operations (example)
    R02  task   P3       Cloud Platform Engineering (example)
    R03  task   P3       Cloud Platform Engineering (example)
    R04  task   P2       Service Desk (example)
    R04b task   P2       Service Desk (example)
    R05  task   P3       Cloud Operations (example)
    R06  ignore
    ```

    Seven rules, in the order they are tried. R04b makes every open Microsoft 365 incident a task: Microsoft 365 service health names no resources, so R04, which needs them, never matches one.

2. **Try the template as it ships:**

    ```powershell
    try { Read-PnRouting -Path templates/routing.template.json } catch { $_.Exception.Message }
    ```

    Expected output, the error's message:

    ```text
    Routing templates/routing.template.json still has a <placeholder>.
    ```

    `try` and `catch` print the message and keep the window going. It runs only once every value is filled in at work.

3. **Collect every provider from the day-one fixtures:**

    ```powershell
    ./Invoke-PnCollect.ps1 -SettingsPath tests/fixtures/settings.lab.json -FixturePath tests/fixtures/day1 -AsOf 2026-11-09T12:00:00Z -OutputPath "$Run\day1"
    ```

    Expected output:

    ```text
    Collected as of 2026-11-09T12:00:00Z (Fixture mode, environment lab)

    Provider Cloud        Notices   Open   Action  By kind
    azure    AzureCloud         5      5        2  advisory 1, incident 1, maintenance 1, retirement 1, security 1
    m365     gcc                6      5        2  advisory 3, change 1, incident 1, retirement 1
    oci      oc1                4      3        1  advisory 1, change 1, incident 1, maintenance 1
    aws      aws                5      4        3  incident 1, maintenance 1, retirement 2, security 1
    google   global             2      1        0  incident 2

    22 notices, each valid against schema/notice.schema.json. Written to C:\FMWLabs\results\provider-notices-07-routing-to-owners\lab1\<run>\day1: notices.json, notices.csv, raw/, manifest.json
    ```

    22 notices from five providers, as in Module 1.

4. **Route them, as a dry run:**

    ```powershell
    ./Invoke-PnRoute.ps1 -NoticesPath "$Run\day1\notices.json" -RoutingPath config/routing.json -StatePath "$Run\state.json" -OutputPath "$Run\day1-route" -AsOf 2026-11-09T12:00:00Z
    ```

    Expected output:

    ```text
    Notices: 22 new, 0 changed, 0 unchanged, 0 no longer listed
    Routes:  13 task, 8 digest only, 1 ignored
    Payloads: 13 create, 0 update, 0 close

    create P3 Cloud Platform Engineering (example) aws:..._INSTANCE_RETIREMENT_SCHEDULED_EXAMPLE01
    create P2 Security Operations (example)        aws:.../AWS_IAM_SECURITY_NOTIFICATION_EXAMPLE04
    create P3 Cloud Platform Engineering (example) aws:.../AWS_RDS_MAINTENANCE_SCHEDULED_EXAMPLE02
    create P3 Cloud Platform Engineering (example) aws:...LAMBDA_PLANNED_LIFECYCLE_EVENT_EXAMPLE03
    create P2 Service Desk (example)               azure:AB1C-2DE
    create P3 Cloud Platform Engineering (example) azure:PM3F-4GH
    create P3 Cloud Platform Engineering (example) azure:RT5J-6KL
    create P2 Security Operations (example)        azure:SA7M-8NP
    create P2 Service Desk (example)               m365:EX900101
    create P3 Cloud Platform Engineering (example) m365:MC900001
    create P3 Cloud Operations (example)           m365:MC900003
    create P3 Cloud Platform Engineering (example) oci:chain-example-01
    create P3 Cloud Operations (example)           oci:chain-example-02

    Dry run: 13 payloads written to C:\FMWLabs\results\provider-notices-07-routing-to-owners\lab1\<run>\day1-route/tasks, nothing sent. State: C:\FMWLabs\results\provider-notices-07-routing-to-owners\lab1\<run>\state.json
    ```

    One line per payload, then the dry run: 13 payloads written to `$Runday1-route	asks`, nothing sent. The open Exchange Online incident is a P2 task for the service desk by R04b. The Microsoft Viva post is ignored by R06; the rest that need no task go to the digest.

5. **Read one payload:**

    ```powershell
    $p = Read-PnJson -Path "$Run\day1-route\tasks\create-azure-RT5J-6KL.json"
    [pscustomobject]$p | Format-List action, dedupe_key, severity, priority, response_window_seconds, response_due, action_required, action_due, assignment_group, contingency_review, controls, ksis | Out-String -Width 400
    [pscustomobject]$p.ticket_to_machine | Format-List lane, c1_origin, c2_approver_role, c3_action, c4_reread_check, c5_evidence_kept | Out-String -Width 400
    ```

    Expected output:

    ```text
    action                  : create
    dedupe_key              : azure|RT5J-6KL
    severity                : P3
    priority                : 3
    response_window_seconds : 86400
    response_due            : 2026-11-10T12:00:00Z
    action_required         : True
    action_due              : 2027-09-30T00:00:00Z
    assignment_group        : Cloud Platform Engineering (example)
    contingency_review      : True
    controls                : {CM-3, CM-4, CP-2, SI-5}
    ksis                    : {KSI-CMT-LMC, KSI-CMT-RVP, KSI-RPL-ARP, KSI-SCR-MON}



    lane             : Human decision
    c1_origin        : Provider notice azure:RT5J-6KL, read by the provider notices kit
    c2_approver_role : System owner
    c3_action        : Plan the change the notice calls for and run it under change control
    c4_reread_check  : The next collection shows the notice closed or no longer listed, or the named resources no longer affected
    c5_evidence_kept : notices.json and this payload from the run, the change or decision record, and the evidence chain
    ```

    The Azure retirement: `severity : P3` with `response_window_seconds : 86400`, so `response_due : 2026-11-10T12:00:00Z`; Microsoft's retirement date kept apart in `action_due : 2027-09-30T00:00:00Z`; `contingency_review : True`; and `lane : Human decision`, with `c4_reread_check : The next collection shows the notice closed or no longer listed, or the named resources no longer affected`.

6. **Route the same collection again, on a copy of the state:**

    ```powershell
    Copy-Item "$Run\state.json" "$Run\state-rerun.json"
    ./Invoke-PnRoute.ps1 -NoticesPath "$Run\day1\notices.json" -RoutingPath config/routing.json -StatePath "$Run\state-rerun.json" -OutputPath "$Run\day1-rerun" -AsOf 2026-11-09T13:00:00Z
    ```

    Expected output:

    ```text
    Notices: 0 new, 0 changed, 22 unchanged, 0 no longer listed
    Routes:  13 task, 8 digest only, 1 ignored
    Payloads: 0 create, 0 update, 0 close

    No payloads: nothing new or changed needs a task.

    Dry run: 0 payloads written to C:\FMWLabs\results\provider-notices-07-routing-to-owners\lab1\<run>\day1-rerun/tasks, nothing sent. State: C:\FMWLabs\results\provider-notices-07-routing-to-owners\lab1\<run>\state-rerun.json
    ```

7. **Collect and route the second week:**

    ```powershell
    ./Invoke-PnCollect.ps1 -SettingsPath tests/fixtures/settings.lab.json -FixturePath tests/fixtures/day2 -AsOf 2026-11-16T12:00:00Z -OutputPath "$Run\day2"
    ./Invoke-PnRoute.ps1 -NoticesPath "$Run\day2\notices.json" -RoutingPath config/routing.json -StatePath "$Run\state.json" -OutputPath "$Run\day2-route" -AsOf 2026-11-16T12:00:00Z
    ```

    Expected output:

    ```text
    Collected as of 2026-11-16T12:00:00Z (Fixture mode, environment lab)

    Provider Cloud        Notices   Open   Action  By kind
    azure    AzureCloud         5      5        2  advisory 1, maintenance 2, retirement 1, security 1
    m365     gcc                7      5        3  advisory 3, change 2, incident 1, retirement 1
    oci      oc1                4      3        1  advisory 1, change 1, incident 1, maintenance 1
    aws      aws                5      3        2  incident 1, maintenance 1, retirement 2, security 1
    google   global             2      0        0  incident 2

    23 notices, each valid against schema/notice.schema.json. Written to C:\FMWLabs\results\provider-notices-07-routing-to-owners\lab1\<run>\day2: notices.json, notices.csv, raw/, manifest.json
    Notices: 2 new, 6 changed, 15 unchanged, 1 no longer listed
    Routes:  12 task, 10 digest only, 1 ignored
    Payloads: 1 create, 4 update, 2 close

    close  P2 Security Operations (example)        aws:.../AWS_IAM_SECURITY_NOTIFICATION_EXAMPLE04
    update P2 Service Desk (example)               azure:AB1C-2DE
    update P3 Cloud Platform Engineering (example) azure:PM3F-4GH
    close  P2 Service Desk (example)               m365:EX900101
    update P3 Cloud Operations (example)           m365:MC900003
    create P3 Cloud Operations (example)           m365:MC900005
    update P3 Cloud Platform Engineering (example) oci:chain-example-01

    Dry run: 7 payloads written to C:\FMWLabs\results\provider-notices-07-routing-to-owners\lab1\<run>\day2-route/tasks, nothing sent. State: C:\FMWLabs\results\provider-notices-07-routing-to-owners\lab1\<run>\state.json
    ```

8. **Read what each payload is for:**

    ```powershell
    Import-Csv "$Run\day2-route\routing.csv" | Where-Object action | Format-Table change, ruleId, action, severity, noticeId | Out-String -Width 400
    ```

    Expected output:

    ```text
    change  ruleId  action severity noticeId
    ------  ------  ------ -------- --------
    changed R01     close  P2       aws:arn:aws:health:us-east-1::event/IAM/AWS_IAM_SECURITY_NOTIFICATION/AWS_IAM_SECURITY_NOTIFICATION_EXAMPLE04
    absent  R04     update P2       azure:AB1C-2DE
    changed R03     update P3       azure:PM3F-4GH
    changed default close           m365:EX900101
    changed R05     update P3       m365:MC900003
    new     R05     create P3       m365:MC900005
    changed R03     update P3       oci:chain-example-01
    ```

    Seven rows. The Azure and OCI rescheduled maintenance windows and the updated Microsoft 365 post are `changed` updates; the Azure incident the provider no longer lists is an `absent` update asking for the re-read; the new Microsoft 365 post `m365:MC900005` is a `new` create; and the AWS security notification AWS closed and the Exchange Online incident Microsoft resolved are each a `close` that also asks for the re-read. The resolved incident shows `ruleId` `default`, since no task rule matches it now; its close payload keeps the task's severity and group.

9. **Run the router's tests,** including the one that reads the finding contract:

    ```powershell
    Invoke-Pester -Path tests/Router.Tests.ps1 -Output None -PassThru | Select-Object PassedCount, FailedCount
    ```

    Expected output:

    ```text
    PassedCount FailedCount
    ----------- -----------
             33           0
    ```

<!-- lab-setup:begin lab-1-close (generated by scripts/generate_labs.py from data/lab-setup.yml; not part of the reviewed page) -->

Nothing to clean up: the kit's folder is as you unzipped it, and this run's results stay in `$Run`. List every run you've made of this lab:

```powershell
Get-ChildItem C:\FMWLabs\results\provider-notices-07-routing-to-owners\lab1 -Name
```

Expected output: one line per run, oldest first, the last one this run:

```text
<run>
```

<!-- lab-setup:end -->

## Exercise: Lab 2, a ServiceNow developer instance (5 minutes to read)

*Not run by the authors.* Follow the workbook's [Chapter 06, Lab 2](../../project-plans/developer-workbooks/provider-notices/06-routing-to-owners-and-ticket-to-machine-tasks.md#lab-2-a-servicenow-developer-instance). It has the exact commands.

<!-- labs:begin module-lab-2-commands (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-note #module-lab-2-commands collapse="false" title="The Lab 2 commands, against your test environment"}
Every command in [Chapter 06, Lab 2](../../project-plans/developer-workbooks/provider-notices/06-routing-to-owners-and-ticket-to-machine-tasks.md#lab-2-a-servicenow-developer-instance), in order, against your test environment, never production.

Replace each `<placeholder>` with your test environment's value.

The chapter's steps say what each command does and what to look for.

```powershell
# Step 1: Put the token in the environment for this session only
$env:PN_SERVICENOW_TOKEN = '<token>'

# Step 2: Send one payload through the kit's sender
Import-Module ./deploy/PnDeploy.psm1 -Force
$send = New-PnServiceNowSender -Settings @{ routing = @{ endpoint = '<endpoint-url>'; tokenVariable = 'PN_SERVICENOW_TOKEN' } }
& $send (Read-PnJson -Path out/day1-route/tasks/create-azure-RT5J-6KL.json)

# Step 3: Back it out
Remove-Item Env:PN_SERVICENOW_TOKEN
Remove-Item -Recurse -Force out
```
:::

<!-- labs:end -->

- **You need:** a ServiceNow Personal Developer Instance or a sub-production instance, never production, with an endpoint you build to accept the payload (its shape is the agency's and not yet specified), and a token for a test integration user; Lab 1's steps 3 and 4 run first.
- **What you do:** put the token in the environment for this session only, never in a file; send one payload through the kit's sender; and check the record's assignment group, priority, description and five clauses in the instance.
- **Back-out:** step 3 deletes the test record in the instance, clears the token and deletes `out`.

## Knowledge check (5 minutes)

1. Why do the security and retirement rules come before the general action-required rule?
    a. Alphabetical order
    b. Rules are tried in order and the first match wins, and a retirement is often also marked action required; the retirement rule carries the contingency review
    c. The router sorts rules by severity
    d. The order doesn't matter
2. A task's `response_due` is tomorrow and its `action_due` is in ten months. Which is right?
    a. One of them is a mistake
    b. Both: the response window says how fast the owner picks the task up; the provider's date says when the work must be done
    c. `action_due` overrides `response_due`
    d. The kit should set both to the provider's date
3. You route the same collection twice. What does the second run write?
    a. The same 13 payloads again
    b. Nothing: the state holds each notice's fingerprint, and unchanged notices write no payload
    c. 13 update payloads
    d. 13 close payloads
4. AWS closes its security notification. What does the router do?
    a. Closes the task
    b. Deletes the task
    c. Writes a `close` payload that asks for the re-read (C4); the task is resolved on the agency's own check
    d. Ignores it
5. Where is the agency's own routing written and kept?
    a. In the public repository, beside the kit
    b. At work, from the kit's template, with the Copilot prompts in Microsoft 365 Copilot Chat if that helps, and kept inside the agency's boundary
    c. In the provider's portal
    d. In the digest

::: {.callout-tip collapse="true"}
## Check your answers
1. **b.** Taught in Book 15's [From notice to task to closure](../../books/b15-day2-operations/14-provider-notices.md#from-notice-to-task-to-closure) and [The routing file](../../project-plans/developer-workbooks/provider-notices/06-routing-to-owners-and-ticket-to-machine-tasks.md#the-routing-file).
2. **b.** Taught in [What it leaves to you](../../project-plans/developer-workbooks/provider-notices/06-routing-to-owners-and-ticket-to-machine-tasks.md#what-it-leaves-to-you) and the chapter's [Dangers](../../project-plans/developer-workbooks/provider-notices/06-routing-to-owners-and-ticket-to-machine-tasks.md#dangers).
3. **b.** Taught in [Runs and state](../../project-plans/developer-workbooks/provider-notices/06-routing-to-owners-and-ticket-to-machine-tasks.md#runs-and-state).
4. **c.** Taught in [What it leaves to you](../../project-plans/developer-workbooks/provider-notices/06-routing-to-owners-and-ticket-to-machine-tasks.md#what-it-leaves-to-you) and the guide's [Step 6](../../books/guides/provider-notices-implementation.md#step-6-route-notices-to-owners).
5. **b.** Taught in the guide's [prerequisites](../../books/guides/provider-notices-implementation.md#prerequisites) and [The routing file](../../project-plans/developer-workbooks/provider-notices/06-routing-to-owners-and-ticket-to-machine-tasks.md#the-routing-file).
:::

## Summary (2 minutes)

You checked seven routing rules, saw the template refused, routed 22 notices into 13 task payloads, read one with both its dates and its five clauses, watched a re-run write nothing, and read the second week's create, updates and closes.

**The evidence an ISSO keeps** for G6 from this module: each routing run's `tasks/`, `tasks.json`, `routing.csv`, `state.json` and manifest, dated; the reviewed routing file's SHA-256; and the change records the payloads open. Before shipping, work through the chapter's [Checklist](../../project-plans/developer-workbooks/provider-notices/06-routing-to-owners-and-ticket-to-machine-tasks.md#checklist).

**Next:** [Module 8: Digest, evidence and go/no-go](08-digest-evidence-and-go-no-go.md).
