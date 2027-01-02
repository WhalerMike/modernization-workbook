---
title: "Module 4: DLP, auto-labeling and AI"
description: "Guide Steps 8, 9 and 11: DLP designed from data outcomes, simulation as the pilot and enforcement ring by ring, with exceptions that stay narrow and expire; custom sensitive information types kept as code and service-side auto-labeling that moves from simulation to labeling only with the policy owner's approval; and Microsoft 365 Copilot, which honors the labels and permissions already built, with a DLP policy that keeps named labels out of Copilot. Lab 1 finds a retired policy back in simulation, an expired exception and an auto-labeling policy that turned itself on; Lab 2 reads each policy's mode in a test tenant."
doc-type: training-module
research-status: draft
research-type: training module
research-book: "Book 20"
series-order: 4
review-status: approved
reviewed-sha256: c006e2de80a9cda18eb6bf55d87c2d821a9ab3c7a811a77b1d590effd14cc9d8
last-reviewed: 2027-01-01
---
# Module 4: DLP, auto-labeling and AI {.unnumbered}

*Part of the [Information Protection learning path](index.md). Guide [Step 8](../../books/guides/information-protection-implementation.md#step-8-dlp-and-endpoint-dlp), [Step 9](../../books/guides/information-protection-implementation.md#step-9-auto-labeling-and-sensitive-information-types) and [Step 11](../../books/guides/information-protection-implementation.md#step-11-ai-data-security). About 45 minutes, plus Lab 1 and Lab 2.*

![The module in one picture.](../../images/diagrams/training/art/tr-ip-04-opening.png){#fig-tr-ip-04-opening fig-alt="It Found a Card Number. Now What? Module 4. Two tools look for what people miss. Stop it from leaving: Data loss prevention. Email to the outside; A USB stick; An AI site we do not allow. Give it a label: Auto-labeling. It reads the file; It finds a number; It adds the label. Copilot can only see what you can see: So if you can see too much, it can too."}

## Introduction (3 minutes) {#ip-m4-introduction}

Labels protect what people label. DLP stops labeled and sensitive content leaving by the paths the agency cares about; auto-labeling finds what people didn't label; and AI assistants see only what their users can see, so the same controls govern them. Each of these acts on content at scale, so each moves from simulation to enforcement only by a recorded decision, and the export has to show which stage every policy is in.

## Learning objectives (1 minute) {#ip-m4-objectives}

By the end of this module, you'll be able to:

- design a DLP policy from a data outcome and run simulation as its pilot;
- keep exceptions narrow, in one register, with an approver and an expiry;
- test a custom sensitive information type and move an auto-labeling policy to labeling only with approval;
- explain how Copilot honors labels and usage rights, and keep named labels out of Copilot with DLP.

## Prerequisites (1 minute) {#ip-m4-prerequisites}

[Module 3](03-encryption-and-recovery.md).

## Unit 1: DLP from outcomes (10 minutes) {#ip-m4-unit-1}

Read [Book 20, Chapter 08](../../books/b20-information-protection/08-dlp-and-endpoint-controls.md): [design from data outcomes](../../books/b20-information-protection/08-dlp-and-endpoint-controls.md#design-from-data-outcomes), [simulation is the pilot](../../books/b20-information-protection/08-dlp-and-endpoint-controls.md#simulation-is-the-pilot), [exceptions without holes](../../books/b20-information-protection/08-dlp-and-endpoint-controls.md#exceptions-without-holes) and [endpoint DLP on Windows](../../books/b20-information-protection/08-dlp-and-endpoint-controls.md#endpoint-dlp-on-windows). DLP for SharePoint, OneDrive, email, Teams and endpoints is available in GCC; the simulation-mode dashboard isn't listed, so the workbook recommends the `TestWithoutNotifications` mode as the pilot either way.

![How a DLP policy moves from simulation to enforcement.](../../images/diagrams/guides/art/ipimpl-watch-then-block.png){#fig-ipimpl-watch-then-block fig-alt="Watch First. Then Block. How every rule goes live. Step 1, Test: Pretend to block. See what it catches. Step 2, Fix: Too many false alarms? Change it. Step 3, A few people: Now it is real. Step 4, Everyone: With a short list of exceptions. Each exception has an end date: Or it stays forever. This is the path for data loss prevention policies. Auto-labeling policies run in simulation first, too."}

## Unit 2: Auto-labeling (10 minutes) {#ip-m4-unit-2}

Read [Book 20, Chapter 09](../../books/b20-information-protection/09-auto-labeling-and-sensitive-information-types.md): [the classifier ladder](../../books/b20-information-protection/09-auto-labeling-and-sensitive-information-types.md#the-classifier-ladder), [custom types as code](../../books/b20-information-protection/09-auto-labeling-and-sensitive-information-types.md#custom-types-as-code) and [service-side auto-labeling](../../books/b20-information-protection/09-auto-labeling-and-sensitive-information-types.md#how-service-side-auto-labeling-from-simulation-to-rollout). Two warnings matter: a simulation's "Not available" isn't zero matches, and the portal can turn a policy on by itself seven days after simulation if nobody edits it. The program leaves that option unselected.

## Unit 3: AI data security (8 minutes) {#ip-m4-unit-3}

Read [Book 20, Chapter 11](../../books/b20-information-protection/11-ai-data-security.md): [the AI data decisions](../../books/b20-information-protection/11-ai-data-security.md#the-ai-data-decisions) and [governing sensitive data in AI interactions](../../books/b20-information-protection/11-ai-data-security.md#how-govern-sensitive-data-in-ai-interactions). In GCC, DSPM for AI sees only Microsoft Copilot and supported AI sites and can't create the "browse to URL" policy, so endpoint DLP carries unapproved AI sites. The developer workbook's [Chapter 06](../../project-plans/developer-workbooks/information-protection/06-dlp-and-auto-labeling.md) holds every DLP and auto-labeling policy, including the Copilot one, to its planned stage.

## Exercise: Lab 1, fixtures, no tenant (20 minutes) {#ip-m4-lab-1}

Run the developer workbook's [Chapter 06 Lab 1](../../project-plans/developer-workbooks/information-protection/06-dlp-and-auto-labeling.md#lab-1-fixtures-no-tenant). It has the exact commands and what each printed, and the commands are also listed below.

<!-- labs:begin module-lab-1-commands (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-note #module-lab-1-commands collapse="false" title="The Lab 1 commands, on the fixtures"}
Every command in [Chapter 06 Lab 1](../../project-plans/developer-workbooks/information-protection/06-dlp-and-auto-labeling.md#lab-1-fixtures-no-tenant), in order, on the kit's fixtures, with no tenant.

The chapter's steps say what each command does and what to look for.

```powershell
Set-Location C:\FMWLabs\information-protection-code\information-protection

$Run = "C:\FMWLabs\results\information-protection-06\lab1\$(Get-Date -AsUTC -Format 'yyyy-MM-ddTHHmmssZ')"
New-Item -ItemType Directory -Path $Run -Force | Out-Null
$Run

# Step 1: Run the DLP check
./Invoke-IpDlp.ps1 -SettingsPath tests/fixtures/settings.lab.json -SnapshotPath tests/fixtures/snapshots/2026-11-24 -OutputPath "$Run/dlp" -AsOf 2026-11-24T12:00:00Z

# Step 2: Read the exceptions the export holds
Import-Csv "$Run/dlp/exceptions.csv" | Format-Table -AutoSize

# Step 3: Run the auto-labeling check
./Invoke-IpAutoLabel.ps1 -SettingsPath tests/fixtures/settings.lab.json -SnapshotPath tests/fixtures/snapshots/2026-11-24 -OutputPath "$Run/autolabel" -AsOf 2026-11-24T12:00:00Z

# Step 4: Run the chapter's tests
Invoke-Pester -Path tests/Kit.Tests.ps1 -TagFilter ch06 -Output None -PassThru | Select-Object PassedCount, FailedCount

# After the steps
Get-ChildItem C:\FMWLabs\results\information-protection-06\lab1 -Name
```
:::

<!-- labs:end -->

- **What you'll see:** a retired DLP ring policy back in simulation; a partner domain still excepted after its register entry expired; an auto-labeling policy labeling while the plan has it in simulation.
- **What to look for:** the message says which way each policy moved: enforcing early, or enforcement off.
- **Back-out:** nothing to delete. The lab leaves the kit's folder as you unzipped it and keeps its results in a dated run folder under `C:\FMWLabs\results`, so you can run it again and compare.

## Exercise: Lab 2, a test tenant {#ip-m4-lab-2}
*Not timed. Not run by the authors. Never production.*

<!-- labs:begin lab-2-commands (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-note #lab-2-commands collapse="false" title="Every command in Lab 2"}
Every command in this lab, in order. Each step below says what it does and what to look for.

```powershell
# Step 1: Connect to Security & Compliance PowerShell
Connect-IPPSSession -UserPrincipalName <admin-upn>

# Step 2: Read the DLP policies and rules
Get-DlpCompliancePolicy | Format-Table Name, Mode, Enabled, Workload
Get-DlpComplianceRule | Format-Table Name, Policy, Disabled

# Step 3: Read the auto-labeling policies
Get-AutoSensitivityLabelPolicy | Format-List Name,Mode,Enabled,SharePointLocation

# Step 4: Back it out
Disconnect-ExchangeOnline -Confirm:$false
```

:::

<!-- labs:end -->

You read each DLP and auto-labeling policy's mode, as the guide's G8, G9 and G11 Validate steps do. Every step reads.

- **You need:** a test tenant with at least one DLP policy and one auto-labeling policy created in simulation, as Book 20's Chapters 08 and 09 show.
- **You'll replace:** `<admin-upn>`.

1. **Connect to Security & Compliance PowerShell.**

    ```powershell
    Connect-IPPSSession -UserPrincipalName <admin-upn>
    ```

2. **Read the DLP policies and rules.**

    ```powershell
    Get-DlpCompliancePolicy | Format-Table Name, Mode, Enabled, Workload
    Get-DlpComplianceRule | Format-Table Name, Policy, Disabled
    ```

    Expected result, as the guide states it: each production policy is `Enable`, retired ring policies are `Disable`, and nothing is in a test mode the rollout plan doesn't put there.

3. **Read the auto-labeling policies.**

    ```powershell
    Get-AutoSensitivityLabelPolicy | Format-List Name,Mode,Enabled,SharePointLocation
    ```

    Expected result: a policy still in simulation says `TestWithoutNotifications` or `TestWithNotifications`; none says `Enable` without an approval in the change record.

4. **Back it out.** Nothing changed in the tenant. Disconnect:

    ```powershell
    Disconnect-ExchangeOnline -Confirm:$false
    ```

To run this read-only assessment for real, outside the lab, see [Assessments you can run against production](../../reference/permissions-by-run.md#production-assessments).

## Knowledge check (5 minutes) {#ip-m4-knowledge-check}

1. Where does a DLP policy start?
    a. From a Microsoft template, enforced for everyone.
    b. From a data outcome, in simulation for a pilot group.
    c. From the last incident.

2. A partner agreement ended last month, but the domain is still an exception in the production rule. What finds it?
    a. Nothing, until someone notices.
    b. The exception register's expiry, checked against the exceptions in the export.
    c. The DLP alert queue.

3. An auto-labeling policy is in `Enable` though nobody approved it. What is a likely cause?
    a. The portal's option to turn it on seven days after simulation was left selected.
    b. Simulation always ends in `Enable`.
    c. GCC turns policies on by default.

4. How does Microsoft 365 Copilot treat a file labeled CUI Specified that the user can't open?
    a. It summarizes it anyway.
    b. It works in the user's security context and honors labels and their usage rights, so it can't use content the user can't.
    c. It needs a separate permission set.

::: {.callout-tip collapse="true"}
## Check your answers
1. **b.** [Book 20, Chapter 08](../../books/b20-information-protection/08-dlp-and-endpoint-controls.md#design-from-data-outcomes).
2. **b.** [Chapter 06 of the developer workbook](../../project-plans/developer-workbooks/information-protection/06-dlp-and-auto-labeling.md#the-code).
3. **a.** [Book 20, Chapter 09](../../books/b20-information-protection/09-auto-labeling-and-sensitive-information-types.md#how-service-side-auto-labeling-from-simulation-to-rollout).
4. **b.** [Book 20, Chapter 11](../../books/b20-information-protection/11-ai-data-security.md#why-ai-changes-the-problem-not-the-controls).
:::

## Summary (2 minutes) {#ip-m4-summary}

DLP from outcomes, simulation as the pilot, and exceptions that expire; auto-labeling that labels only with approval; and AI governed by the labels and DLP already built. **Federal requirements:** G8, G9 and G11 support AC-4, MP-7, SI-4, IR-4, AC-16, CM-12 and AC-6, with KSI-MLA-RVL for G8, as the guide's [Requirements and KSIs](../../books/guides/information-protection-implementation.md#requirements-and-ksis) table sets out; G9 and G11 name no KSI; the agency's assessor decides whether a control is satisfied.

## Continue the path

[← Previous: Module 3 — Encryption and recovery](03-encryption-and-recovery.md) · [Path index](index.md) · [Next: Module 5 — Audit, drift and evidence →](05-audit-drift-and-evidence.md)
