---
title: "Network Path Diagnostics: Evidence Before Cause"
subtitle: "Testing a site's path to Microsoft 365 Copilot, and saying only what the results show"
description: "How to diagnose a network path with evidence: run Microsoft's connectivity test and four path checks (who issued the TLS certificate, when a streamed response starts, how the TLS handshake is timed, and where each DNS resolver sends the client), compare the PAC file with Microsoft's endpoint list and with the routes clients take, keep each result as a hashed record, write findings with a confidence level, and have a person review them. Starts with Microsoft 365 Copilot, with a simulated worked example."
doc-type: workbook-guide
audience: [Technical, Customer]
family: guides
status: draft
lifecycle: active
tiers_adopted: []
lifecycle_review: 2027-06-01
research-status: draft
research-type: implementation guide
research-book: "Books 08, 09"
review-status: approved
reviewed-sha256: 6c4b8ed29b075caf70bfb78cd82c6813cfce508ad6293581a975e149fa93eb24
last-reviewed: 2027-01-01
---
# Network Path Diagnostics: Evidence Before Cause {.unnumbered}

When Copilot is slow at one site, the firewall gets blamed first. Sometimes that's right. This guide gives a network team a way to test the path, keep what it measured, and say no more than the measurements support.

::: {.callout-note}
## In this guide
Four steps: scope the case, collect evidence, write findings, and review them. The [network diagnostics kit](https://github.com/WhalerMike/modernization-workbook/tree/main/examples/network-diagnostics) does the collecting and checking. Its first workload profile is Microsoft 365 Copilot. The kit has been run against a simulated network and its own tests, not against a live tenant or an agency's network.
:::

![The guide on one page.](../../images/diagrams/guides/art/netdiag-opening.png){#fig-netdiag-opening fig-alt="Chapter overview. Is It the Network? Prove It. Copilot is slow at one site. Everyone blames the firewall. Look first. Part 1, Ask: Step 1. Which site?; When?; Who said we may test? Part 2, Measure: Step 2. Run Microsoft's test; Run our kit; Try another path, too. Part 3, Write: Step 3. What happened; Why, if you can prove it. Part 4, Check: Step 4. Someone else reads it; Then change one thing. Be honest about what you know: It is possible; It looks right; It is proved. Say what you saw. Do not say more."}

This guide builds on three chapters and doesn't repeat them. [Book 09, Chapter 12](../b09-network/12-microsoft-365-traffic.md) explains why Microsoft's bypass guidance collides with an inspect-everything boundary, and how a documented exception resolves it. [Book 08, Chapter 02](../b08-ddi/02-split-brain-dns.md) covers resolvers that give different answers. [Book 10, Chapter 09](../b10-cloud-boundary/09-equivalents-and-exceptions.md) sets the rule for substitute signals: label them derived. What those chapters don't give is the step-by-step test that shows which condition a site is in.

## What each check can and can't show

| Check | What it shows | What it can't show |
|---|---|---|
| Microsoft 365 connectivity test | Copilot HTTP, WebSocket and latency results, and certificates Microsoft didn't issue[^nd-tool] | Which device caused a failure |
| `TLS-ISSUER` | Whether TLS was re-signed on the way | Which product did it |
| `STREAM-FIRST-BYTE` | Whether a streamed response was held back | Why, unless the same request also runs on a direct path |
| `TLS-HANDSHAKE-GAP` | That something other than the server may be answering | Proof of inspection; a slow server looks the same |
| `DNS-RESOLVER-SPREAD` | That two resolvers lead to addresses at different distances | Which answer the service intended |
| `TCP-CONNECT` | Time to whatever answers TCP | Time to the service, if a proxy is answering |
| `PAC-COVERAGE` | Whether the PAC file still matches the endpoint list | What any client did |
| `PAC-ROUTE` | Whether connections followed the PAC file | Whether the PAC file is right |
| `ENDPOINT-ROUTE` | Whether connections went where the endpoint list asks | Whether anything on a direct route decrypted them |

: The checks and their limits {.striped .hover}

**A low TCP time can be bad news.** An inspecting proxy completes the TCP connection itself, so the number improves while the user's experience gets worse. In the worked example below, TCP connect time fell from 21 ms to 3 ms on the path that delayed the response by two seconds. Read `TLS-ISSUER` before any latency figure.

![A fast connect time can hide a slow answer (simulated network).](../../images/diagrams/guides/art/netdiag-fast-but-wrong.png){#fig-netdiag-fast-but-wrong fig-alt="The Number Got Better. The User Did Not. A fast answer may come from the wrong place. This is a lab example. Straight to the service: No box in the middle. Connect: 21 ms; First words: 85 ms. Through an inspecting box: It answers for the service. Connect: 3 ms. Looks great!; First words: 2,090 ms. Do not trust 'connect' alone: Look at who signed the certificate, and when the first words arrive. These numbers come from a simulated network, not from any product or agency."}

**A capture alone won't settle inspection.** TLS 1.3 encrypts the server's certificate,[^nd-rfc] so a packet capture no longer shows who issued it. The kit's probe makes its own connection and reads the issuer directly.

## Step 1: Scope the case

Record the symptom, the site in neutral terms, the time window, who authorized the test, and how long results are kept. Microsoft doesn't support decrypting Microsoft 365 traffic,[^nd-tls] but check for exceptions your agency made on purpose. [Decrypting sign-in addresses to insert tenant restriction headers](../b09-network/12-microsoft-365-traffic.md#tenant-restrictions-the-case-an-assessor-will-build) is one.

Capture packets only if the other checks leave a question open, and only with authorization. The kit reads five handshake fields, exported on the machine that holds the capture, so payloads never leave it.

## Step 2: Collect evidence

Run Microsoft's test first, then the probe, from an affected client. The [kit's README](https://github.com/WhalerMike/modernization-workbook/blob/main/examples/network-diagnostics/README.md) has the exact commands.

1. Run the [Microsoft 365 network connectivity test](https://connectivity.m365.cloud.microsoft) in a browser, and keep its report. The published test list for its command-line version names no Copilot tests.[^nd-tool] Microsoft says average latency above 250 ms may mean a slower Copilot experience.[^nd-tool] Store the report with the kit's `record` command.

   **Decide about sign-in first.** When the tester is signed in, the report goes to the tenant's administrators, and Microsoft employees can see it, without personal identification, unless an administrator turns that sharing off.[^nd-tool]
2. Run the kit's `probe` command against the same service.
3. If you can, repeat both on a path you know isn't inspected. Without that comparison, a cause stays a hypothesis.

### If clients use a PAC file {#nd-pac}

A proxy automatic configuration (PAC) file tells a browser which addresses go direct and which go to the proxy. Three things can disagree: Microsoft's endpoint list, the PAC file, and what clients do. The kit's `pac` command compares all three.

1. Save the current endpoint list and its version from [Microsoft's web service](https://learn.microsoft.com/microsoft-365/enterprise/microsoft-365-ip-web-service). GCC uses the Worldwide list ([Book 09, Chapter 12](../b09-network/12-microsoft-365-traffic.md#microsofts-endpoint-categories)).
2. Save the PAC file the clients use. Microsoft's `Get-PacFile` script writes a sample: type 1 sends Optimize addresses direct, and type 2 sends Optimize and Allow.[^nd-pac] Use the type your exception covers. Both are narrower than Microsoft's current advice, which is to bypass proxies for every required endpoint.[^nd-principles]
3. Run the comparison. Add an authorized capture's connection fields to check the routes too.

Read the two route checks together. If `PAC-ROUTE` passes and `ENDPOINT-ROUTE` fails, clients are obeying a PAC file that's wrong. If both fail, something isn't following the file.

![The endpoint list, the PAC file and what clients did.](../../images/diagrams/guides/art/netdiag-three-lists.png){#fig-netdiag-three-lists fig-alt="Three Lists That Should Agree: When they do not, find out which one is wrong. Microsoft's list: Where traffic should go. Your PAC file: Where you told the PCs to go. What the PCs did: Where it really went. The PCs follow the file, but it is the wrong place: Fix the file. The PCs do not follow the file: Something else is steering. Microsoft's list is the boss: Do not build your own from what you captured."}

**Route and decryption are separate questions.** Microsoft treats bypassing a proxy and bypassing decryption as separate decisions: a proxy can stay in the path without decrypting.[^nd-tls] A failed route check doesn't show that traffic was inspected, and a passed one doesn't show that it wasn't. `TLS-ISSUER` answers that.

The list is the authority, not the capture. Microsoft says not to build Microsoft 365 definitions, such as URLs and domains, from network traces.[^nd-tls] A PAC file also can't steer Teams media, which has no names; check that against routes and firewall rules.

Each result becomes one evidence record: what was expected, what was observed, the source of the requirement, the original file's SHA-256, and at least one limitation.

## Step 3: Write findings

Keep what happened apart from why. A finding is either an **observation** or a **cause**, and carries one of four confidence levels.

![An observation is not a cause.](../../images/diagrams/guides/art/netdiag-what-and-why.png){#fig-netdiag-what-and-why fig-alt="'What Happened?' Is Not 'Why?': Write them down apart. What happened: You saw it. The test failed; At this site, at this time. Why: Did you prove it?. Change one thing; Test again; Did the problem go away? Two results from one report count as one: They can share the same mistake."}

| Level | Meaning | What the validator requires |
|---|---|---|
| C0: Insufficient evidence | No defensible conclusion | Nothing |
| C1: Possible | Limited evidence suggests a plausible explanation | One evidence record |
| C2: Supported | Several meaningful observations agree; uncertainty remains | Records from two separate artifacts |
| C3: Confirmed | Direct evidence or a controlled test establishes the narrow statement | One conclusive record; for a cause, the controlled change that isolated it |

: Confidence levels {.striped .hover}

Confidence isn't a count of tools. Two results from one report share its errors, so the validator treats them as one source.

| Observation | Defensible finding | Still unproven |
|---|---|---|
| The WebSocket test fails | WebSocket connections failed for this client at this time (C3) | What caused it (C0) |
| The HTTP test fails | The tested endpoint couldn't be reached | Whether all of Copilot is affected |
| Latency is above 250 ms | The measurement is above Microsoft's stated concern level | That latency is the only cause of the user's experience |
| Every test passes | These paths worked at this time | Licensing, authorization, service health and other paths |

: What a result does and doesn't support {.striped .hover}

An AI assistant may draft findings and suggest further tests. It works from the evidence records, cites them by ID, and never supplies a measurement. The validator rejects a finding that cites a record that isn't there.

## Step 4: Review and act

A person who didn't write the finding accepts, revises or rejects it, and the record keeps their name and the time. The kit never changes a firewall, proxy, VPN or DNS setting. Any change goes through the agency's change control, starts with a pilot at one site, and is backed out if the same checks don't improve.

**Validate.** The kit's `validate` command reports no problems, and an engineer who hasn't seen the findings reaches the same ones from the evidence.

## Between tests: continuous monitoring {#nd-continuous}

This kit tests a path when someone runs it. It doesn't watch the path overnight. Azure's Connection Monitor does: sources you choose test destinations at a set interval, and the results are kept for alerts and history.[^nd-cm]

![Connection Monitor's parts: sources on the left, destinations above and below, stored results on the right. The label under Non-Azure Hosts is out of date: on-premises sources now need Azure Arc, and the Log Analytics agent is no longer supported. Image: Microsoft Learn, [Connection monitor overview](https://learn.microsoft.com/azure/network-watcher/connection-monitor-overview), CC BY 4.0.](../../images/learn/azure-network-watcher-connection-monitor-overview/connection-monitor-diagram.png){#fig-learn-connection-monitor-diagram fig-alt="Architecture diagram. Azure VMs and VM scale sets with the Network Watcher extension, and non-Azure hosts with a monitoring agent, both send tests through Connection Monitor in the center. Connection Monitor tests two kinds of destination: endpoints such as Microsoft 365 services and web addresses, and Azure VMs or VM scale sets. Its data is stored in Azure Monitor metrics and alerts, and in an Azure Monitor Log Analytics workspace."}

| Concept | What it means | What to plan for |
|---|---|---|
| Source | An Azure VM, a scale set, or an on-premises machine connected through Azure Arc | One Arc-connected machine at each office you want to watch |
| Destination | A URL, name, IP address, Azure VM or on-premises machine | Destinations need no agent |
| Test configuration | Protocol (HTTP, TCP or ICMP), port, frequency and thresholds | Set thresholds yourself; the default latency warning for TCP and ICMP is 750 ms |
| Test group | Sources, destinations and configurations combined into tests | 3 sources, 2 destinations and 2 configurations make 12 tests |
| Result | Percentage of failed checks and round-trip time; Pass, Warning, Fail or Indeterminate | No data shows as Indeterminate, which isn't a pass |
| Storage | Azure Monitor metrics, 30 days by default; Log Analytics, for as long as you choose | Decide the history you need before you start |

: Connection Monitor's concepts, and what each one means for a rollout {.striped .hover}

![A test on demand, and monitoring between tests.](../../images/diagrams/guides/art/netdiag-photo-and-camera.png){#fig-netdiag-photo-and-camera fig-alt="A Test Is a Photo. Monitoring Is a Camera. You need both. This kit: A photo. You run it; It looks at one path, now; It can help prove a cause. Connection Monitor: A camera. It runs day and night; It tells you when something changed; It cannot say why. No data is not good news: It shows as 'Indeterminate'. That is not a pass."}

**It has the same blind spot as any TCP test.** Its round-trip time is the time to whatever answers, so an inspecting proxy can make a path look faster. It also can't name the hop at fault on an on-premises network, and it doesn't check a PAC file. *Design guidance:* let Connection Monitor show when a path changed, then run this kit to find out what changed.

**Check the scale first.** A monitor allows 100 sources and destinations, and a subscription allows 100 monitors in each region.[^nd-cm] An agency with 1,500 offices needs at least 15 monitors to cover them all, and more if the limit counts sources and destinations together. Microsoft lists government clouds as supported; confirm it in your own tenant.

To use a Connection Monitor result as evidence, export it and keep the file with the kit's `record` command.

**If you already run Cisco ThousandEyes,** use its results instead of testing the same paths twice. The kit's [reader script](https://github.com/WhalerMike/modernization-workbook/tree/main/examples/network-diagnostics#use-thousandeyes-results) records the certificate issuer each agent saw, and flags one that isn't on Microsoft's published list.[^nd-te] It hasn't been run against a live account. An agent shows a user's path only if it uses the same network, proxy and PAC file.

**To see this kit's results beside your other monitoring,** its [sender script](https://github.com/WhalerMike/modernization-workbook/tree/main/examples/network-diagnostics#send-results-to-a-monitoring-tool) hands evidence records to PRTG, Splunk or a Log Analytics workspace. It hasn't been run against a live one. The saved record stays the source of truth. Findings aren't sent: a person reviews them, and the report goes where people read it.

## Worked example: a simulated site

A test client reached the same streaming service twice across a simulated 20 ms network: once directly, and once through a TLS inspection proxy that buffers responses. **This is a lab result. It shows the method, not the performance of any product or agency network.**

| Check | Direct | Inspected |
|---|---|---|
| `TLS-ISSUER` | Pass: the lab's public CA | Fail: the lab's inspection CA |
| `TCP-CONNECT` | 21 ms | 3 ms |
| `STREAM-FIRST-BYTE` | Pass: 85 ms of 2,094 ms | Warning: 2,090 ms of 2,090 ms |
| `TLS-HANDSHAKE-GAP` | Pass: 0.7 ms | Warning: 47.9 ms |
| `DNS-RESOLVER-SPREAD` | Warning: 20 ms and 61 ms | Warning: 2 ms and 60 ms |

: The same service over two simulated paths {.striped .hover}

In this first case, the evidence supports a C3 cause: the inspected path held back the response, because the direct run changed only that. Which product did it stays at C0. The [sample case](https://github.com/WhalerMike/modernization-workbook/tree/main/examples/network-diagnostics/sample-case) holds the evidence, the four findings and the generated report. No one has reviewed them, and they say so.

**A second case tests the PAC checks.** A real browser ran two PAC files in the same kind of simulated network, and a separate tool ignored the file.

| Run | `PAC-COVERAGE` | `PAC-ROUTE` | `ENDPOINT-ROUTE` |
|---|---|---|---|
| Correct PAC file | Pass | Pass | Pass |
| PAC file missing one Optimize address | Fail: names that address | Pass: the browser obeyed the file | Fail: names that address |
| A tool that ignores the PAC file | Pass | Fail | Fail |

: Three simulated runs of the PAC checks {.striped .hover}

The names and the endpoint list in it are fictional ([sample case](https://github.com/WhalerMike/modernization-workbook/tree/main/examples/network-diagnostics/sample-case-pac)).

## Federal requirements and evidence

The records can support an assessment. The assessor or authorizing official decides.

| Requirement | What the evidence offers the ISSO |
|---|---|
| NIST SP 800-53 SC-7(4), External Telecommunications Services | Dated evidence of whether a site's documented traffic-flow exception is in effect, for the exception's periodic review |
| NIST SP 800-53 CA-7, Continuous Monitoring | Repeatable, hashed path measurements on a schedule the agency sets |

: Requirements this evidence can support {.striped .hover}

[Book 09, Appendix B](../b09-network/appendix-b-requirements-mapping.md) and [Book 08, Appendix B](../b08-ddi/appendix-b-requirements-mapping.md) hold the full mappings.

## Government cloud availability and interim path

Microsoft lists its connectivity test as available to US Government (GCC), including the Copilot tests, with public report sharing turned off.[^nd-tool] The per-location assessments in the Microsoft 365 admin center aren't available to GCC Moderate tenants ([Book 10, Chapter 09](../b10-cloud-boundary/09-equivalents-and-exceptions.md)). The interim path is to run the test at each site and mark those records `derived`. The command-line version can run on a schedule; the Copilot tests need someone to run them in a browser.

## What DNS evidence can and can't justify

These checks can show that clients at a site are sent to a distant address. That supports fixing resolution. It doesn't by itself justify a new DNS, DHCP and IPAM platform. Sort each finding into *fixable by configuration*, such as a forwarder that points to the wrong region, or *needs one managed plane across platforms*, which is the case [Book 08, Chapter 01](../b08-ddi/01-dns-is-the-control-plane.md) makes.

## Roadmap

| Phase | Work | Exit gate | State |
|---|---|---|---|
| 1 | Governance and architecture | Requirements, observations, findings and actions kept apart; handling policy documented | Method written; each agency writes its handling policy |
| 2 | Collection interfaces | At least two collectors produce compatible records | Built: probe, handshake, PAC and record |
| 3 | Evidence normalization | Provenance, times, artifacts, limitations and integrity kept | Built |
| 4 | AI-assisted investigation | Findings link to evidence; unsupported claims stay hypotheses | Validator built; no AI integration |
| 5 | Workload profiles | Copilot first; later profiles validated one at a time | Copilot profile drafted, not proven on a live service |
| 6 | Operational validation | Positive, negative and insufficient-evidence cases reviewed and reproducible | Simulated only |

: Phases and where each one stands {.striped .hover}

Teams, Exchange Online, SharePoint Online, OneDrive, Entra ID, Intune and Defender are candidates for later profiles. Each needs its own sources and its own tests.

| Piece of a finished guide | State |
|---|---|
| Guide | This draft |
| Narrated deck | Planned |
| Developer workbook | Planned |
| Training path | Planned |

: What this guide still needs {.striped .hover}

<!-- revisions:start: generated by scripts/generate_revisions.py from data/editions.yml; edit those, not this section -->

## Version and revision history {#version-history}

This guide has not been published in an edition yet. Each edition is kept, with its Word editions, decks and videos, on the [Archive](../../about/archive.md) page. Every change so far is in the [commit history](https://github.com/WhalerMike/modernization-workbook/commits/main/docs/books/guides/network-diagnostics.md).

<!-- revisions:end -->

[^nd-tool]: Microsoft Learn, "Microsoft 365 network connectivity test tool," Copilot tests, TLS inspection result and cloud support table, <https://learn.microsoft.com/microsoft-365/enterprise/office-365-network-mac-perf-onboarding-tool?view=o365-worldwide> (accessed Dec 24, 2026).
[^nd-tls]: Microsoft Learn, "Bypass TLS decryption for Microsoft 365 and Microsoft Copilot," <https://learn.microsoft.com/microsoft-365/networking/network-intermediation?view=o365-worldwide> (accessed Dec 24, 2026).
[^nd-pac]: Microsoft Learn, "Managing Microsoft 365 endpoints," section "Use a PAC file for direct routing," <https://learn.microsoft.com/microsoft-365/enterprise/managing-office-365-endpoints?view=o365-worldwide> (accessed Dec 24, 2026).
[^nd-principles]: Microsoft Learn, "Microsoft 365 network connectivity principles," section "Optimizing connectivity to Microsoft 365 services," <https://learn.microsoft.com/microsoft-365/enterprise/microsoft-365-network-connectivity-principles?view=o365-worldwide> (accessed Dec 24, 2026).
[^nd-cm]: Microsoft Learn, "Connection monitor overview," <https://learn.microsoft.com/azure/network-watcher/connection-monitor-overview> (accessed Dec 24, 2026; last updated Nov 17, 2026).

[^nd-te]: Cisco DevNet, "Get HTTP server test results," <https://developer.cisco.com/docs/thousandeyes/get-http-server-test-results/>, for the result fields; Microsoft Learn, "Azure Certificate Authority details," <https://learn.microsoft.com/azure/security/fundamentals/azure-certificate-authority-details>, for the issuer names (both accessed Dec 24, 2026).
[^nd-rfc]: IETF, RFC 8446, *The Transport Layer Security (TLS) Protocol Version 1.3*, section 1.2, <https://www.rfc-editor.org/rfc/rfc8446> (accessed Dec 24, 2026).
