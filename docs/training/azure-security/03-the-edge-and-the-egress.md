---
title: "Module 3: The edge and the egress"
description: "Guide Steps 5 and 6: choosing Front Door Premium, Application Gateway WAF_v2 or both; locking the origin so nothing reaches it around the edge, with Private Link or the service tag and the X-Azure-FDID header together; TLS 1.2 or later, health probes and failover; then Azure Firewall as the inspection point for egress and east-west traffic, with workload default routes to it, threat intelligence and IDPS moved from alert to deny through a reviewed draft, logs, TLS inspection and segmentation. Where agencies are: Front Door Private Link regions and Firewall Premium regions. The lab runs the guide's Validate checks in a test subscription, with a failover test that stops and restarts one test origin. About 55 minutes, plus the lab, with a knowledge check."
doc-type: training-module
research-status: draft
research-type: training module
research-book: "Book 10"
series-order: 3
review-status: approved
reviewed-sha256: 33a5880043200c51f5e7dd7206ae706eef0d9473f74f5772a57615658cd43d21
last-reviewed: 2027-01-01
---
# Module 3: The edge and the egress {.unnumbered}

*Part of the [Azure Security Engineering learning path](index.md). Guide [Step 5](../../books/guides/azure-security-implementation.md#step-5-front-door-and-application-gateway) and [Step 6](../../books/guides/azure-security-implementation.md#step-6-firewall-and-segmentation). About 55 minutes, plus the lab.*

**Watch:** the narrated deck for this module (about 13 minutes, captions): [▶ Watch](../../presentations/watch.html?v=Training_AZS_Module_3_Narrated) · [MP4](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/Training_AZS_Module_3_Narrated.mp4) · [Deck source](https://github.com/WhalerMike/modernization-workbook/tree/main/presentations/training-azs-module-3) · [Script](https://github.com/WhalerMike/modernization-workbook/blob/main/presentations/training-azs-module-3/Training_AZS_Module_3_Narration_Script.md) · [Captions](https://github.com/WhalerMike/modernization-workbook/blob/main/presentations/training-azs-module-3/Training_AZS_Module_3_Narrated.vtt). The deck files join the next edition.

![The module in one picture.](../../images/diagrams/training/art/tr-azsec-03-opening.png){#fig-tr-azsec-03-opening fig-alt="One Way In, One Way Out: Module 3. Nothing goes around. Step 1, Someone comes in: From the internet. Step 2, The front door: Checks them. Step 3, Your app: Answers only the front door. Step 4, The way out: One firewall checks it. Trusting the front door's address is not enough: Every customer shares those addresses. Check the ID too. The ID is the X-Azure-FDID header, checked together with the AzureFrontDoor.Backend service tag where Private Link is not supported."}

## Introduction (3 minutes) {#azs-m3-introduction}

A WAF in prevention mode protects nothing if an attacker can call the origin directly. And a workload whose traffic leaves Azure without inspection can reach a command-and-control server unseen. This module covers both directions: traffic in, through an edge nothing can go around, and traffic out, through Azure Firewall with threat intelligence and IDPS denying.

**The federal requirement.** The full table is the guide's [Federal requirements and KSIs](../../books/guides/azure-security-implementation.md#requirements).

| Requirement | KSI | Evidence |
|---|---|---|
| Step 5: SC-7 (boundary protection), SC-8 (transmission confidentiality and integrity), CP-2 (contingency plan) | KSI-CNA-MAT (cites SC-8), KSI-SVC-SIN (cites SC-8) | The origin lock-down test, the TLS policy, the failover test |
| Step 6: SC-7, SC-7(5) (deny by default), SI-4 (system monitoring) | KSI-CNA-RNT (cites SC-7(5)), KSI-CNA-ULN (cites SC-7) | The firewall policy, the routes, the denied test request |

KSIs are FedRAMP 20x indicators written for cloud service providers; the agency lines its own evidence up with them. The steps *support* these controls, and the assessor decides whether each is satisfied.

## Learning objectives (1 minute) {#azs-m3-objectives}

After this module, you'll be able to:

- choose Front Door Premium, Application Gateway WAF_v2 or both for an application, and say why;
- lock an origin to the edge, and explain why the `AzureFrontDoor.Backend` service tag alone isn't enough;
- check TLS, health probes and failover;
- route a workload subnet's default route to Azure Firewall, and check it with the effective routes;
- move threat intelligence and IDPS from alert to deny through a draft, and say what deploying a draft replaces.

## Prerequisites (1 minute) {#azs-m3-prerequisites}

- [Module 2](02-ddos-protection-and-the-waf.md): the WAF the edge carries.
- [Book 09](../../books/b09-network/index.md), for the agency's own edge and TIC, which the guide leaves to it. Skim its index.

## Unit 1: Front Door, Application Gateway and the origin (14 minutes) {#azs-m3-unit-1}

Read the guide's [Step 5](../../books/guides/azure-security-implementation.md#step-5-front-door-and-application-gateway). Points to take away:

- **Selection** *(design guidance)*. Front Door Premium for internet-facing applications that need global reach, Private Link origins or managed WAF rules; Application Gateway WAF_v2 for regional applications or traffic that must enter through the agency's own virtual network; both, with Front Door reaching Application Gateway over Private Link, where the application needs regional inspection too. Migrate any classic Front Door before March 31, 2027.
- **Lock the origin.** Private Link where the origin type supports it, with the private endpoint connection approved and no public and private origins mixed in one origin group. Where it doesn't, the `AzureFrontDoor.Backend` service tag *and* the `X-Azure-FDID` header, because the tag's addresses are shared by every Front Door customer.
- **TLS** 1.2 or 1.3 only, with a predefined policy on Application Gateway. Front Door Standard and Premium require HTTPS on every custom domain.
- **Probes and failover.** An origin group with health probes and two origins in different regions; stopping one should leave the application available through the other.

## Unit 2: Azure Firewall and segmentation (14 minutes) {#azs-m3-unit-2}

Read the guide's [Step 6](../../books/guides/azure-security-implementation.md#step-6-firewall-and-segmentation). Points to take away:

- **What the Zero Trust recommendations check:** outbound traffic from virtual network workloads routed through the firewall, threat intelligence and IDPS in alert and deny mode, outbound TLS inspected, diagnostic logs on.
- **SKUs.** Threat intelligence deny needs Standard or Premium; IDPS, TLS inspection and full URL filtering need Premium; Standard upgrades to Premium without redeployment.
- **Alert first, then deny through a draft.** Two weeks in alert, reading the threat intelligence and IDPS logs for hits on legitimate traffic, then one reviewed draft deployed in a change window. Deploying a draft replaces the whole applied policy: changes made to the live policy after the draft was created are lost unless they're in the draft too.
- **TLS inspection** needs an intermediate CA certificate in Key Vault that clients trust; it doesn't decrypt the Education, Finance, Government and Health categories.
- **East-west** *(design guidance)*: spoke-to-spoke traffic through the hub firewall, not direct peering, and NSGs that deny by default in each spoke.

![The guide's reference architecture: three trust boundaries and the control planes, with the edge in front of the workloads and the firewall on the way out.](../../images/diagrams/guides/art/azure-security-reference-architecture.png){#fig-azure-security-reference-architecture fig-alt="The Way In, and the Way Out: Every request crosses a line you can guard. Step 1, The internet: Anyone. Step 2, The edge: Floods and bad requests stop here. Step 3, Your app: It trusts only the edge. Step 4, Its data: No public door. And what goes out? It all passes one firewall, which checks where it is going. All of it is logged: In one place. The edge is Azure Front Door or Application Gateway, with a web application firewall and DDoS protection. The firewall for outbound traffic is Azure Firewall. Data services are reached through Private Link."}

## Unit 3: Where agencies are (5 minutes) {#azs-m3-unit-3}

Read the Front Door, Private Link and Azure Firewall rows of the guide's [availability table](../../books/guides/azure-security-implementation.md#gov-availability), and [what couldn't be verified](../../books/guides/azure-security-implementation.md#what-couldnt-be-verified). In commercial Azure, which a GCC tenant uses, both steps run as written.

On other clouds, the guide's [comparison](../../books/guides/azure-security-implementation.md#other-clouds) names OCI Network Firewall, built on Palo Alto Networks, with IDPS, TLS inspection and URL filtering, reached through VCN route tables; AWS Network Firewall and Google Cloud NGFW aren't compared there.

**Watch.** The guide's narrated deck covers this module in slides 11 and 12, *an origin nothing can reach around the edge* and *egress through Azure Firewall, then deny*. [▶ Watch the guide's video](../../presentations/watch.html?v=Guide_Azure_Security_Narrated), or read  in the [script](https://github.com/WhalerMike/modernization-workbook/blob/main/presentations/guide-azure-security/Guide_Azure_Security_Narration_Script.md).

![Traffic that goes around the front door.](../../images/diagrams/guides/art/azsec-back-door.png){#fig-azsec-back-door fig-alt="Did You Leave the Back Door Open? A guard at the front does not help, then. A visitor: Two ways to your app. Through the front door: Checked: Floods and bad requests stop there. Straight to the app: Not checked: If it answers, you have a problem. Try it yourself: Go straight to the app's own address. It should say no."}

## Exercise: Lab 1, fixtures, no subscription {#azs-m3-lab-1}

Run the Lab 1 of these chapters of [*Building Azure Security*](../../project-plans/developer-workbooks/azure-security/index.md), in order. Each is a list of exact commands, run from `examples/azure-security` in PowerShell 7 with Pester 5, against a fictional estate with no subscription, with the output each step prints. Their commands are listed below.

<!-- labs:begin module-lab-1-commands (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-note #module-lab-1-commands collapse="false" title="The Lab 1 commands, on the fixtures"}
Every command in the 2 chapters' labs, chapter by chapter, in order, on the kit's fixtures, with no tenant.

The chapter's steps say what each command does and what to look for.

**[Chapter 05, Front Door, Application Gateway and the origin: Lab 1](../../project-plans/developer-workbooks/azure-security/05-front-door-application-gateway-and-the-origin.md#lab-1-fixtures-no-subscription)**

```powershell
Set-Location C:\FMWLabs\azure-security-code\azure-security

$Run = "C:\FMWLabs\results\azure-security-05\lab1\$(Get-Date -AsUTC -Format 'yyyy-MM-ddTHHmmssZ')"
New-Item -ItemType Directory -Path $Run -Force | Out-Null
$Run

# Step 1: Run the edge check
./Invoke-AzsCheck.ps1 -Area edge -SettingsPath tests/fixtures/settings.lab.json -FixturePath tests/fixtures/week1 -AsOf 2026-11-09T12:00:00Z -OutputPath "$Run/week1/edge"

# Step 2: Read each origin's lock-down
Import-Module ./powershell/AzureSecurity/AzureSecurity.psm1
(Read-AzsJson -Path "$Run/week1/edge/edge.json") | Where-Object kind -EQ origin | ForEach-Object { "{0,-12} {1,-11} {2,-15} {3,-16} {4}" -f $_.profile, $_.originGroup, $_.name, $_.lockdown, $_.hostName }

# Step 3: Read the findings
Import-Csv "$Run/week1/edge/findings.csv" | ForEach-Object { "{0} {1,-7} {2}: {3}" -f $_.rule, $_.severity, $_.name, $_.detail }

# Step 4: Run this chapter's tests
Invoke-Pester -Path tests/Areas.Tests.ps1 -FullNameFilter 'Edge*' -Output None -PassThru | Select-Object PassedCount, FailedCount

# After the steps
Get-ChildItem C:\FMWLabs\results\azure-security-05\lab1 -Name
```

**[Chapter 06, Azure Firewall and egress: Lab 1](../../project-plans/developer-workbooks/azure-security/06-azure-firewall-and-egress.md#lab-1-fixtures-no-subscription)**

```powershell
Set-Location C:\FMWLabs\azure-security-code\azure-security

$Run = "C:\FMWLabs\results\azure-security-06\lab1\$(Get-Date -AsUTC -Format 'yyyy-MM-ddTHHmmssZ')"
New-Item -ItemType Directory -Path $Run -Force | Out-Null
$Run

# Step 1: Run the firewall check
./Invoke-AzsCheck.ps1 -Area firewall -SettingsPath tests/fixtures/settings.lab.json -FixturePath tests/fixtures/week1 -AsOf 2026-11-09T12:00:00Z -OutputPath "$Run/week1/firewall"

# Step 2: Read each workload subnet's default route
Import-Module ./powershell/AzureSecurity/AzureSecurity.psm1
(Read-AzsJson -Path "$Run/week1/firewall/firewall.json") | Where-Object kind -EQ subnet | ForEach-Object { "{0,-24} {1,-13} {2,-15} {3}" -f $_.name, $_.routeTable, $_.defaultRoute, $_.detail }

# Step 3: Read the findings
Import-Csv "$Run/week1/firewall/findings.csv" | ForEach-Object { "{0} {1,-7} {2}: {3}" -f $_.rule, $_.severity, $_.name, $_.detail }

# Step 4: Read the plan the kit wrote and didn't run
Get-Content "$Run/week1/firewall/plan-deny.txt"

# Step 5: Run this chapter's tests
Invoke-Pester -Path tests/Areas.Tests.ps1 -FullNameFilter 'Firewall*' -Output None -PassThru | Select-Object PassedCount, FailedCount

# After the steps
Get-ChildItem C:\FMWLabs\results\azure-security-06\lab1 -Name
```
:::

<!-- labs:end -->

- [Chapter 05, Front Door, Application Gateway and the origin: Lab 1](../../project-plans/developer-workbooks/azure-security/05-front-door-application-gateway-and-the-origin.md#lab-1-fixtures-no-subscription): each origin's lock-down, failover and TLS.
- [Chapter 06, Azure Firewall and egress: Lab 1](../../project-plans/developer-workbooks/azure-security/06-azure-firewall-and-egress.md#lab-1-fixtures-no-subscription): the policy's modes, every workload subnet's default route, and the draft to Deny.

Then come back for the Lab 2, which runs the guide's own checks in a test subscription; each chapter's Lab 2 runs the kit there too.

## Exercise: Lab 2, a test subscription {#azs-m3-lab-2}
*Not timed. Not run by the authors. Never production.*

<!-- labs:begin lab-2-commands (generated by scripts/generate_labs.py; not part of the reviewed page) -->

::: {.callout-note #lab-2-commands collapse="false" title="Every command in Lab 2"}
Every command in this lab, in order. Each step below says what it does and what to look for.

```powershell
# Step 1: Call the origin directly, then through Front Door
curl.exe -s -o NUL -w "%{http_code}`n" "https://<origin-host>/"
curl.exe -s -o NUL -w "%{http_code}`n" "https://<afd-endpoint-host>/"

# Step 2: Export the origin's access restriction
az webapp config access-restriction show --resource-group <rg> --name <app-name>

# Step 3: Check the application gateway's TLS policy
Connect-AzAccount -Environment AzureCloud
Get-AzApplicationGatewaySslPolicy -ApplicationGateway (Get-AzApplicationGateway -Name <appgw> -ResourceGroupName <rg>)

# Step 4: Test failover: stop the second origin, and call Front Door
az webapp stop --name <app-name-2> --resource-group <rg>
curl.exe -s -o NUL -w "%{http_code}`n" "https://<afd-endpoint-host>/"

# Step 5: Start the second origin again
az webapp start --name <app-name-2> --resource-group <rg>

# Step 6: Check the test VM's effective routes
az network nic show-effective-route-table --resource-group <rg> --name <nic> -o table

# Step 7: Check the firewall policy's modes
az network firewall policy show --name <fw-policy> --resource-group <rg> --query "{ti:threatIntelMode, idps:intrusionDetection.mode}"

# Step 8: From the test VM, request the threat intelligence test domain
curl.exe -s -o NUL -w "%{http_code}`n" --max-time 15 "https://<ti-test-fqdn>/"

# Step 9: Find the denied request in the threat intelligence log
az extension add --name log-analytics
az monitor log-analytics query --workspace <workspace-guid> --analytics-query "AZFWThreatIntel | where TimeGenerated > ago(1h) | take 20" -o table

# Step 10: Back it out
az webapp show --name <app-name-2> --resource-group <rg> --query state
```

:::

<!-- labs:end -->

You run the guide's Step 5 and Step 6 checks in a test subscription where someone has applied those steps to a test application and a pilot spoke. One step writes: the failover test stops one test origin, and the next step starts it again.

- **You need:** a test subscription, never production, with a Front Door Premium profile in front of two App Service origins in different regions, each locked to Front Door with the access restriction of the guide's Step 5; an application gateway with a TLS policy; Azure Firewall Premium with its policy in `Deny`, and a pilot spoke subnet routed to it, holding a Windows test VM; Reader on the subscription, Website Contributor on the second test origin for the failover test, and Log Analytics Reader on the workspace; Azure CLI and the Az PowerShell module on a Windows machine with PowerShell 7, signed in as Module 1's step 1 shows.
- **You'll replace:** `<rg>`, `<app-name>` and `<app-name-2>` (the two test origins), `<origin-host>` (the first origin's own host name), `<afd-endpoint-host>` (the Front Door endpoint's host name), `<appgw>`, `<nic>` (the test VM's network interface), `<fw-policy>`, `<ti-test-fqdn>` (a test domain your security monitor confirms is on the threat intelligence feed) and `<workspace-guid>` (the workspace's *Workspace ID*).
- **Not run by the authors.** The expected results are the ones the guide's **Validate** steps state.

1. **Call the origin directly, then through Front Door.** The requests are the path's.

    ```powershell
    curl.exe -s -o NUL -w "%{http_code}`n" "https://<origin-host>/"
    curl.exe -s -o NUL -w "%{http_code}`n" "https://<afd-endpoint-host>/"
    ```

    Expected result, from the guide's Validate: the direct request is refused (403, or no route); the same request through Front Door succeeds.

2. **Export the origin's access restriction.**

    ```powershell
    az webapp config access-restriction show --resource-group <rg> --name <app-name>
    ```

    Look for the rule with the `AzureFrontDoor.Backend` service tag and the `x-azure-fdid` header together.

3. **Check the application gateway's TLS policy.**

    ```powershell
    Connect-AzAccount -Environment AzureCloud
    Get-AzApplicationGatewaySslPolicy -ApplicationGateway (Get-AzApplicationGateway -Name <appgw> -ResourceGroupName <rg>)
    ```

    Look for the predefined policy the guide's Step 5 sets, `AppGwSslPolicy20220101S`.

4. **Test failover: stop the second origin, and call Front Door.** This writes. Use only the test application.

    ```powershell
    az webapp stop --name <app-name-2> --resource-group <rg>
    curl.exe -s -o NUL -w "%{http_code}`n" "https://<afd-endpoint-host>/"
    ```

    Expected result, from the guide's Validate: the application stays available through the other origin.

5. **Start the second origin again.**

    ```powershell
    az webapp start --name <app-name-2> --resource-group <rg>
    ```

6. **Check the test VM's effective routes.**

    ```powershell
    az network nic show-effective-route-table --resource-group <rg> --name <nic> -o table
    ```

    Expected result, from the guide's Validate: `0.0.0.0/0` to the firewall's private IP.

7. **Check the firewall policy's modes.**

    ```powershell
    az network firewall policy show --name <fw-policy> --resource-group <rg> --query "{ti:threatIntelMode, idps:intrusionDetection.mode}"
    ```

    Expected result, from the guide's Validate: `Deny` and `Deny`.

8. **From the test VM, request the threat intelligence test domain.** Sign in to the test VM and run this in its PowerShell.

    ```powershell
    curl.exe -s -o NUL -w "%{http_code}`n" --max-time 15 "https://<ti-test-fqdn>/"
    ```

    Expected result, from the guide's Validate: the request is denied. curl prints `000` when the connection is refused or reset.

9. **Find the denied request in the threat intelligence log.** Back on your machine. The guide's Step 6 sends the firewall's logs to resource-specific tables, which Learn's [Azure Firewall monitoring data reference](https://learn.microsoft.com/azure/firewall/monitor-firewall-reference) names; threat intelligence events are in `AZFWThreatIntel`.

    ```powershell
    az extension add --name log-analytics
    az monitor log-analytics query --workspace <workspace-guid> --analytics-query "AZFWThreatIntel | where TimeGenerated > ago(1h) | take 20" -o table
    ```

    Expected result, from the guide's Validate: the denied request is logged.

10. **Back it out.** Step 5 started the origin step 4 stopped; check it answers through Front Door again. Nothing else changed.

    ```powershell
    az webapp show --name <app-name-2> --resource-group <rg> --query state
    ```

    Expected result: `Running`.

To run this read-only assessment for real, outside the lab, see [Assessments you can run against production](../../reference/permissions-by-run.md#production-assessments).

## Knowledge check (5 minutes) {#azs-m3-check}

1. An App Service origin allows traffic from the `AzureFrontDoor.Backend` service tag only. Is it locked to the agency's Front Door?
    a. Yes: the tag lists only the agency's Front Door addresses.
    b. No: the tag's addresses are shared by every Front Door customer, so the `X-Azure-FDID` header must be checked too, or Private Link used.
    c. Yes, if TLS 1.2 is required.

2. Which application gets Front Door Premium and Application Gateway together, by the guide's selection?
    a. Every application.
    b. One that needs global reach and regional inspection too, with Front Door reaching Application Gateway over Private Link.
    c. None; the two can't be combined.

3. Someone changed the live firewall policy after a draft was created. What happens when the draft is deployed?
    a. The two are merged.
    b. The draft replaces the whole applied policy, and the live change is lost unless it's in the draft too.
    c. The deployment fails.

4. Which firewall SKU is needed for IDPS and TLS inspection?
    a. Standard.
    b. Premium.
    c. Basic.

5. How do you prove a workload's egress goes through the firewall?
    a. The firewall's metrics show traffic.
    b. The effective route table on the workload's network interface shows `0.0.0.0/0` to the firewall's private IP.
    c. The NSG allows outbound traffic.

::: {.callout-tip collapse="true"}
## Check your answers
1. **b.** See Unit 1 and the guide's [Step 5](../../books/guides/azure-security-implementation.md#step-5-front-door-and-application-gateway).
2. **b.** See Unit 1.
3. **b.** See Unit 2 and the guide's [Step 6](../../books/guides/azure-security-implementation.md#step-6-firewall-and-segmentation).
4. **b.** See Unit 2.
5. **b.** See the guide's [Validate (Step 6)](../../books/guides/azure-security-implementation.md#step-6-firewall-and-segmentation).
:::

## Summary (2 minutes) {#azs-m3-summary}

You proved the origin refuses a direct request, checked TLS and failover, and checked that the pilot subnet's egress goes through a firewall denying on threat intelligence and IDPS. **Evidence an ISSO keeps from this module:** the profile, origin group, route and access-restriction exports; the TLS policy; the refused direct request and the failover test; the firewall policy export and route tables; the denied request and its log row; and the bypass and allow-list register.

::: {.callout-tip}
## Continue the path
[← Previous: Module 2](02-ddos-protection-and-the-waf.md) · [Learning path](index.md) · [Next: Module 4, Private Link, DNS and Key Vault →](04-private-link-dns-and-key-vault.md)
:::
