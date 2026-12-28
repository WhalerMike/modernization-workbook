---
title: "Downloads"
subtitle: "Every file the workbook publishes: the kits, the Ansible examples, a reference implementation, the twenty topic books, Book 19, nine other developer workbooks, the guides and the training paths as Word documents, and the narrated videos"
description: "One place for every Federal Modernization Workbook download: the read-only Start Kit assessment scripts, the read-only validation kit for the track implementation guides, the Copilot agent pack for in-house automation, the Help Desk / Cloud Services Entra ID Operations Kit, the Ansible example playbooks, the application modernization reference implementation, each book as a Word document, and the narrated presentation videos."
doc-type: section-landing
---

# Downloads {.unnumbered}

Everything here is free to download. The kits rebuilt on every site deploy and the Word editions are built from the same sources as the site, so those downloads match the page you read. The Help Desk kit is a pinned release asset with a fixed hash, so it changes only when a new release is cut.

## Kits

Every command in these kits is listed, with what it does and the pages that teach it, in the [Command Reference](reference/commands.md). The labs that use them, chapter by chapter, are on the [Labs](training/labs.md) page.

| Kit | What's in it | Download |
|---|---|---|
| **Every kit in one zip** | Every folder under [`examples`](https://github.com/WhalerMike/modernization-workbook/tree/main/examples), once each, under its own name: all the kits below, the shared folders the developer workbooks build on (the drift pipeline, the validation kit, dynamic rules, the Lifecycle Workflows extensions and others) and the Microsoft samples pinned unmodified with their licenses under `third_party`. About 6.5 MB. The kit zips below are each built from some of these folders, so a kit's own zip has the same files laid out for that kit alone. Every script also comes as a `.txt` copy. The Help Desk kit is a separate release asset and isn't in it. To unzip it, and any other kit you downloaded, use [the command below the table](#unzip-kits). | [fmw-all-kits.zip](../downloads/fmw-all-kits.zip), rebuilt on every site deploy |
| **Start Kit** — read-only estate assessment | PowerShell scripts that count the forest, the SQL Server estate, and RADIUS and NPS, with a one-page summary traced to its sources. Read-only by policy; unit-tested against fixtures, not proven against a live estate. Every script also comes as a `.txt` copy for Copilot and mail systems that block `.ps1` files. See [Book 00, Chapter 08](books/b00-orientation/08-pre-flight-and-assessment.md). | [start-kit.zip](../downloads/start-kit.zip), rebuilt on every site deploy from [`examples/start-kit`](https://github.com/WhalerMike/modernization-workbook/tree/main/examples/start-kit) |
| **Validation kit** — read-only checks for the track implementation guides | PowerShell checks for the **Validate** steps in the [Attribute-Driven Migration](books/guides/attribute-driven-migration-implementation.md), [Intune](books/guides/intune-track-implementation.md), [Azure Arc](books/guides/arc-track-implementation.md) and [non-person identity](books/guides/non-person-identity-implementation.md) implementation guides, plus the HR and dynamic-group checks from the [Attribute-Driven Migration guide](books/guides/attribute-driven-migration.md). They read Microsoft Graph, Azure Resource Graph and, optionally, Active Directory, and each returns a status with its evidence. Illustrative, fixture-tested, read-only; 42 checks. Not proven against a live tenant: run each check first in a test tenant. Every script also comes as a `.txt` copy for mail systems that block `.ps1` files. | [validation-kit.zip](../downloads/validation-kit.zip), rebuilt on every site deploy from [`examples/validation-kit`](https://github.com/WhalerMike/modernization-workbook/tree/main/examples/validation-kit) |
| **Attribute-Driven Migration code** — the code behind Book 19 | Every `examples` folder the nine code chapters of [Book 19, Building the Attribute-Driven Migration](books/b19-developer-workbook/index.md) build on: the HR-to-Entra middleware, the Graph client patterns, the validation kit, dynamic rules as code, the Lifecycle Workflows extensions, Group Policy and machine configuration as code, the Ansible examples and the drift pipeline, with the Microsoft samples each chapter starts from, pinned unmodified with their licenses. Illustrative and fixture-tested; not proven against a live tenant. Every script also comes as a `.txt` copy for mail systems that block scripts. | [attribute-driven-migration-code.zip](../downloads/attribute-driven-migration-code.zip) |
| **Ticket-to-Machine code** — the code behind *Building Ticket-to-Machine* | `examples/servicenow-sailpoint`: the ServiceNow and SailPoint ISC clients, the typed-finding contract, drift reconciliation, the re-read rule, the evidence export and the one-writer check, with the ServiceNow scripts and SailPoint workflows they mirror. Illustrative and fixture-tested; not proven against a live instance or tenant. See [Building Ticket-to-Machine](project-plans/developer-workbooks/ticket-to-machine/index.md) and its [learning path](training/ticket-to-machine/index.md). | [ticket-to-machine-code.zip](../downloads/ticket-to-machine-code.zip) |
| **Ticket-to-Machine task catalog** — list your agency's own tasks | A macro-free Excel workbook and CSV template for your agency's day-to-day Ticket-to-Machine tasks: one row per task with its lane, trigger, drift class, severity, the five request-chain clauses, controls, KSIs and owner. Seven formula checks, 25 fictional worked examples, a Copilot prompt sheet, and `check_catalog.py`, which applies the same checks to a CSV export and writes a sample ticket contract for each row (it reads its vocabulary from the integration kit's `finding_contract.py`, included). Download it at work; nothing comes back. See [Building an internal Ticket-to-Machine task catalog](books/guides/ttm-task-catalog.md). | [ticket-to-machine-task-catalog.zip](../downloads/ticket-to-machine-task-catalog.zip) |
| **Managed service account request pack** — ask for a gMSA or dMSA | Seven Word forms (a new account, a migration, an owner change, a retirement, the SailPoint approver checklist, the ServiceNow change template and a change to an existing account), a CSV template with twelve fictional worked examples, two stand-alone decision papers for the working group (the forest before the first gMSA, and who changes an account), a Copilot prompt sheet, `Get-MsaNameSuggestion.ps1`, which builds every name the standard sets from a system's fields, and `Test-MsaRequest.ps1`, which runs the Non-Person Identity kit's Chapter 12 request check before submission (the module is included) and writes each account's AD tags and its Entra tags, both as the service principal's tags and notes and as custom security attributes for when a tenant check confirms them in GCC ([recommendation WD-176](about/decision-register.md#wd-176)). Download it at work; nothing comes back. See [Requesting a Managed Service Account](books/guides/msa-request-pack.md). | [msa-request-pack.zip](../downloads/msa-request-pack.zip) |
| **HR-Driven Identity code** — the code behind *Building HR-Driven Identity* | `examples/hr-lifecycle` with the folders its seven chapters build on: the HR-to-Entra middleware (`hcm-entra`), Lifecycle Workflows extensions, dynamic rules, the drift pipeline and the validation kit, with the Microsoft samples they start from, pinned unmodified with their licenses. Read and plan only; fixture-tested, not proven against a live tenant. See [Building HR-Driven Identity](project-plans/developer-workbooks/hr-driven-identity/index.md) and its [learning path](training/hr-driven-identity/index.md). | [hr-driven-identity-code.zip](../downloads/hr-driven-identity-code.zip) |
| **Privileged Access code** — the code behind *Building Privileged Access* | `examples/privileged-access`: the privileged inventory, emergency access, Conditional Access for administrators, PIM for Entra roles, groups and Azure resources, access reviews and the evidence run, with the drift pipeline, the validation kit and the Learn pages and samples the chapters start from, pinned unmodified. Read-only unless a step says `-Apply` against a fixture; not proven against a production tenant. See [Building Privileged Access](project-plans/developer-workbooks/privileged-access/index.md) and its [learning path](training/privileged-access/index.md). | [privileged-access-code.zip](../downloads/privileged-access-code.zip) |
| **Non-Person Identity code** — the code behind *Building Non-Person Identity* | `examples/non-person-identity`: the register, ownership and the orphan rule, the migration path matrix, app management policies and rotation, workload identity federation, gMSAs and the Kerberos island, least privilege, Conditional Access for workload identities, AI agent identities and drift, with the drift pipeline, the validation kit and the Learn pages and samples the chapters start from, pinned unmodified. Changes only through reviewed plans; fixture-tested, not proven against a production tenant. See [Building Non-Person Identity](project-plans/developer-workbooks/non-person-identity/index.md). | [non-person-identity-code.zip](../downloads/non-person-identity-code.zip) |
| **Microsoft Automation code** — the code behind the Microsoft Automation learning path | `examples/ms-automation`: a Graph client for the commercial and government clouds, and equivalent Python and PowerShell read-only checks for Entra ID and Intune, each tied to the policy it evidences, with Microsoft's Graph snippets pinned unmodified. Fixture-tested, not proven against live tenants. See the [learning path](training/index.md), starting with [Module 1](training/ms-automation-foundations.md). | [microsoft-automation-code.zip](../downloads/microsoft-automation-code.zip) |
| **Cisco Catalyst SD-WAN evidence collector** | `examples/cisco-sdwan`: one Python script that signs in to SD-WAN Manager, makes only `GET` requests, and writes the ED 26-03 release gate and an evidence file; `--replay` evaluates saved Manager responses with no sign-in, which the fictional fixtures use to run Lab 1. Tested against mocked responses, not proven against a live fabric; not an endorsement of the product. See the [Cisco SD-WAN implementation guide](books/guides/cisco-sdwan-implementation.md), [Book 09](books/b09-network/index.md) and the [SD-WAN governor learning path](training/network-sd-wan/index.md). | [cisco-sdwan.zip](../downloads/cisco-sdwan.zip) |
| **Distribution point consolidation kit** | `examples/dp-consolidation`: PowerShell scripts for each step of the [implementation guide](books/guides/dp-consolidation-implementation.md): a read-only inventory of distribution points, boundary groups, site roles, clients and packaging that writes hashed evidence tagged with controls and KSIs; a sizing calculator against 4,000 clients per distribution point; dry-run-by-default change scripts for the hub tier, boundary groups, peer cache and office retirement; and the five retirement gates. Fixture data for a fictional estate runs Lab 1 with no hierarchy. Fixture-tested, not run against a live hierarchy. Every script also comes as a `.txt` copy. | [dp-consolidation.zip](../downloads/dp-consolidation.zip) |
| **Provider notices code** — the code behind the [Provider Notices implementation guide](books/guides/provider-notices-implementation.md) | `examples/provider-notices`: read-only collectors for Azure Service Health, Microsoft 365 Message center and service health, Oracle Cloud Infrastructure Announcements, AWS Health and Google Cloud Personalized Service Health, one normalized notice record, a router that turns notices needing action into Ticket-to-Machine typed tasks (dry run by default), a weekly digest, and hashed evidence tagged with controls and KSIs; the deployment runbook's scripts; neutral routing templates and Copilot prompts to fill at work; and the Ticket-to-Machine finding contract the router mirrors. Fictional fixtures run Lab 1 with no tenant. Fixture-tested, not run against a live tenant. Every script also comes as a `.txt` copy. | [provider-notices-code.zip](../downloads/provider-notices-code.zip) |
| **Zero Trust Assessment results kit** — the code behind the [Zero Trust Assessment implementation guide](books/guides/zero-trust-assessment-implementation.md) | `examples/zta-results`: reads the JSON export Microsoft's Zero Trust Assessment writes (release 3.1.0), without connecting to a tenant; normalizes every result to Book 11's seven results, with skipped tests counted apart from failures; writes the closure register, one entry per finding with its finding family, remediation page and ready-for-closure evidence; compares two runs (new, fixed, regressed, still open, no longer evaluated); and records each step as hashed, chained evidence tagged with controls and KSIs. Neutral review and exception templates and Copilot prompts to fill at work. Fictional Contoso fixtures run Lab 1 with no tenant. Fixture-tested, not run against a live tenant. Every script also comes as a `.txt` copy. | [zta-results.zip](../downloads/zta-results.zip) |
| **Cyber Hygiene scope attestation kit** — the quarterly attestation in [Book 12, Chapter 06](books/b12-security-operations/06-vulnerability-management.md#b12-06-cyber-hygiene) | `examples/cyber-hygiene`: builds the quarter's list of publicly exposed addresses and agency-owned domains that BOD 26-04 action 4.2 asks for, from each team's CSV and the Azure security kit's exposure register; checks owners, values, private space and host names against the domains; leaves provider-shared addresses out; lists the additions and removals since last quarter; compares with the scope CISA scans today; writes the cover note for the CISO's approval and hashed, chained evidence. Reads files only and sends nothing. Fictional fixtures, Pester tests, neutral templates and Copilot prompts. PowerShell 7.1 | [cyber-hygiene.zip](../downloads/cyber-hygiene.zip) |
| **Defender XDR code** — the code behind the [Defender XDR implementation guide](books/guides/defender-xdr-implementation.md) and the developer workbook [*Building Defender XDR*](project-plans/developer-workbooks/defender-xdr/index.md) | `examples/defender-xdr`: read-only checks through the Microsoft Graph security API (incidents, advanced hunting, custom detection rules) and the Windows Defender cmdlets, for the guide's ten gates: unified RBAC roles against the design, onboarding coverage against the inventory and the exception register, prevention settings against each ring's stage, Attack Surface Reduction through audit, warn and block with the OMA-URI value for each ring, exposure owners and the Security Exposure Management disposition for GCC, incidents against the severity table, detections as code with validation windows and a deployment plan, identity signals, automation levels against the response ladder, the guide's metrics, and hashed evidence tagged with controls and KSIs; the deployment runbook's scripts, where publishing custom detections through Graph is the only write and needs the plan's approved SHA-256; neutral templates and Copilot prompts to fill at work; and the Zero Trust Assessment results kit's configuration its exposure check reads. Fictional fixtures run Lab 1 with no tenant. Fixture-tested, not run against a live tenant. Every script also comes as a `.txt` copy. | [defender-xdr-code.zip](../downloads/defender-xdr-code.zip) |
| **Information Protection code** — the code behind the [information protection implementation guide](books/guides/information-protection-implementation.md) and the developer workbook [*Building Information Protection*](project-plans/developer-workbooks/information-protection/index.md) | `examples/information-protection`: read-only checks of Microsoft Purview in PowerShell 7, through Security & Compliance PowerShell, Exchange Online PowerShell and the AIPService module: the configuration baseline export of Book 20, Chapter 12 with a tenant check; the Purview role groups against the role register; the class register against the tenant's sensitive information types; labels, label policies and container labels against the plan; Rights Management with the super user feature off, message encryption and mail flow rules; DLP and auto-labeling by stage with the exception register; audit and the synthetic events; drift between two exports explained or not by a change ticket; the metrics; hashed evidence tagged with controls and KSIs; and the deployment runbook. It writes nothing to the tenant. Neutral templates and Copilot prompts to fill at work. Fictional fixtures run Lab 1 with no tenant. Fixture-tested, not run against a live tenant. Every script also comes as a `.txt` copy. | [information-protection-code.zip](../downloads/information-protection-code.zip) |
| **Security Tool Selection code** — the code behind the [security tool selection guide](books/guides/security-tool-selection-implementation.md) and the developer workbook [*Building Security Tool Selection*](project-plans/developer-workbooks/security-tool-selection/index.md) | `examples/security-tool-selection`: read-only checks for choosing between an owned security tool and a specialist. The tool register against the tenant's licenses, the requirement record and pilot plan, FedRAMP status, coverage, test results, effort and cost, the gap and decision records, the change and the retirement; a fictional case, agency templates, the runbook and Pester tests | [security-tool-selection-code.zip](../downloads/security-tool-selection-code.zip) |
| **Microsoft Sentinel code** — the code behind the [Microsoft Sentinel guide](books/guides/sentinel-implementation.md) and the developer workbook [*Building Microsoft Sentinel*](project-plans/developer-workbooks/microsoft-sentinel/index.md) | `examples/microsoft-sentinel`: read-only checks of one Sentinel workspace against the source register and the rule library. What it holds, delivery, retention, rules, cost, the move to the Defender portal and monthly changes; eight sample rules with a Bicep template, a fictional workspace, agency templates, the runbook and Pester tests | [microsoft-sentinel-code.zip](../downloads/microsoft-sentinel-code.zip) |
| **Global Secure Access code** — the code behind *[Building Global Secure Access](project-plans/developer-workbooks/global-secure-access/index.md)* and the [Global Secure Access implementation guide](books/guides/global-secure-access-implementation.md) | `examples/global-secure-access`: read-only collectors for the Global Secure Access configuration through Microsoft Graph (mostly the beta network access API), the Entra diagnostic setting and the guide's Log Analytics queries; checks for each of the guide's twelve steps, with the GCC availability table and an interim path for each preview feature; plans for a ring's changes as a file approved by its SHA-256 (new Conditional Access policies report-only, the emergency access group always excluded); the guide's metrics and ring exit criteria; a rollback plan in the guide's order; hashed evidence tagged with controls and KSIs; neutral templates and Copilot prompts to fill at work. Fictional Contoso fixtures run Lab 1 with no tenant. Fixture-tested, not run against a live tenant. Every script also comes as a `.txt` copy. | [global-secure-access-code.zip](../downloads/global-secure-access-code.zip) |
| **Azure Security code** — the code behind *Building Azure Security* and the [Azure Security Engineering implementation guide](books/guides/azure-security-implementation.md) | `examples/azure-security`: read-only checks for the guide's ten steps through Azure Resource Graph and Resource Manager GETs (the landing-zone baseline, the public exposure register, DDoS protection, the web application firewall, Front Door and Application Gateway origins, Azure Firewall and egress, Private Link, DNS and Key Vault, and Azure Policy with its exemptions); plans for fixes that it never runs; a comparison of two weekly runs, the guide's metrics, and hashed, chained evidence tagged with controls and KSIs; the deployment runbook's scripts, whose one write (the security initiative in audit) applies only with its approved hash; neutral templates and Copilot prompts to fill at work. Commercial Azure only. Fictional fixtures run Lab 1 with no subscription. Fixture-tested, not run against a live subscription. Every script also comes as a `.txt` copy. See [Building Azure Security](project-plans/developer-workbooks/azure-security/index.md). | [azure-security-code.zip](../downloads/azure-security-code.zip) |
| **Daily checks workbook code** — the code behind *[Building the Daily Checks Workbook](project-plans/developer-workbooks/daily-checks/index.md)* and the [Daily Checks Dashboard implementation guide](books/guides/daily-checks-dashboard-implementation.md) | `examples/daily-checks-workbook`: one Azure Monitor workbook with a tab per daily check of the operator runbook, kept as a gallery template built from a manifest and one KQL file per query; a validator for it or any copy exported from the portal (tabs, tables, look-backs, the workspace parameter, the not-evidence banner, link-outs, and no IDs or secrets); a renderer that shows what each tab would display from saved query results, where a stale source never shows clear; a read-only reachability check; an ARM template (with its Bicep source) deployed only after what-if and with the plan's approved SHA-256; a rollback plan; and hashed evidence tagged with controls and KSIs, which refuses a rendered view. Commercial Azure only. Fictional fixtures run Lab 1 with no tenant. Fixture-tested, not deployed to a live subscription. Every script also comes as a `.txt` copy. | [daily-checks-workbook-code.zip](../downloads/daily-checks-workbook-code.zip) |
| **Platform host code** — the code behind [The Platform Host: An Implementation Guide](books/guides/platform-host-implementation.md) | `examples/platform-host`: a read-only interface check for the platform host (Gitea behind IIS on Windows Server 2025): a Windows collector in Windows PowerShell 5.1 (listeners, firewall, the 443 certificate and TLS protocols, the reverse proxy and its log, `app.ini` with secrets reduced to `<set>`, the service, folder ACLs, hashes, the newest backup, the Arc agent), a Gitea REST collector in PowerShell 7.6 (GETs only), twelve checks against Book 10, Appendix B's closed list, and hashed, chained evidence with SP 800-53 controls and KSIs; the release manifest with pinned hashes; and a script that builds a disposable lab host. Tested on a Windows Server 2025 lab host; not run against a production host. | [platform-host-code.zip](../downloads/platform-host-code.zip) |
| **SQL Server identity code** — the code behind *[Building SQL Server Identity](project-plans/developer-workbooks/sql-server-identity/index.md)* and [Book 06](books/b06-data-platform/index.md)'s runbooks | `examples/sql-server-identity`: a classifier for the retain, consolidate or retire gate; a login census and authentication audit with severities; the Arc-eligibility check (commercial Azure only); dry-run T-SQL for Entra logins and database users, the cutover that disables and the rollback that re-enables; the parallel run's judge; the four group patterns; SPN, linked-server and client NTLM findings with `setspn` fixes for review; a connection-string scan that masks passwords and places each string on the database axis; AD CS certificate dependencies; the five-condition closure record and drift; read-only exporters for a test instance and Resource Graph; and a runbook that changes nothing without `-Apply` and the approved hash, with hashed evidence tagged with controls and KSIs. Fictional fixtures run Lab 1 with no instance. Fixture-tested, not run against a live instance. Every script also comes as a `.txt` copy. | [sql-server-identity-code.zip](../downloads/sql-server-identity-code.zip) |
| **Estate inventory code** — one unattended inventory of an AD forest and its Entra ID tenant and Azure estate | `examples/estate-inventory`: one scheduled, read-only run of four kits, each running its own script unchanged: the Start Kit for the whole forest (in Windows PowerShell 5.1), the non-person identity inventory once per domain, the privileged access inventory and the validation kit's checks (each in PowerShell 7, signed in app-only with a certificate or a managed identity, never a secret). One dated run folder holds what each kit wrote, with a manifest that records each step's status, the controls and KSIs it supports and each kit's own manifest, and `SHA256SUMS` over every file; a step that fails is recorded and the others still run. With the four kits beside it. Lab 1 runs every kit on its fixtures with no forest or tenant. Tested on fixtures and a stand-in Start Kit, not run against a live forest or tenant. Every script also comes as a `.txt` copy. See its [README](https://github.com/WhalerMike/modernization-workbook/tree/main/examples/estate-inventory). | [estate-inventory-code.zip](../downloads/estate-inventory-code.zip) |
| **Help desk automation** — the everyday help desk and audit tasks of [Book 15, Chapter 12](books/b15-day2-operations/12-the-day-two-runbook.md), scripted | `examples/help-desk-automation`: a typed change to one user, planned from a request that carries only a change id, a user and a value (never a command), refused for a user synchronized from on-premises, and applied only with `-Apply` and the approved plan's SHA-256, with the value before and after as evidence; and a read-only review of pending admin consent requests that flags old requests and broad permissions for the identity governance approver. Every Graph call is declared with its least privilege, and the module refuses any other. It also holds the four scheduled read-only checks and the request pipeline of [WD-181](about/decision-register.md#wd-181) and [WD-182](about/decision-register.md#wd-182); [*Building Help Desk Automation*](project-plans/developer-workbooks/help-desk-automation/index.md) and its [learning path](training/help-desk-automation/index.md) teach it. Fictional fixtures; tested on them, not run against a live tenant. Every script also comes as a `.txt` copy. | [help-desk-automation.zip](../downloads/help-desk-automation.zip) |
| **AD retirement evidence** — the packet for gate G5, *AD Retired* | `examples/ad-retirement-evidence`: a read-only check of what still runs and what still authenticates against the island register (the documented Kerberos island, or none for full retirement): domain controllers not decommissioned or listed, leftover NTDS Settings objects and DC locator records, trusts, SPNs, authentication still reaching the domain controllers from the SIEM, and computers still signing in to the domain; it writes the G5 evidence packet with each file's SHA-256. Windows PowerShell 5.1 or PowerShell 7; tested on fictional fixtures, not run against a live forest. See [Book 00, Chapter 10](books/b00-orientation/10-retirement-steady-state-and-success.md#phase-5-ad-ds-retirement). | [ad-retirement-evidence.zip](../downloads/ad-retirement-evidence.zip) |
| **Application retirement** — the decommission plan for a retired or replaced application | `examples/app-retirement`: reads an application's footprint (its decision, records disposition, schedule, DNS records, certificates, accounts, Entra app registrations, firewall rules, monitoring sources, licenses and the systems that call it), checks the six shutdown gates of [Book 18, Appendix B](books/b18-application-modernization/appendix-b-shutting-down-a-retired-application.md), and writes the plan with the commands for the owning teams, from Microsoft Learn's syntax, and a manifest of SHA-256 hashes. Read only; tested on a fictional application, not run against a live tenant. | [app-retirement.zip](../downloads/app-retirement.zip) |
| **Copilot agent pack** — Day-Two Automation Builder | Instructions, starter prompts and optional knowledge files that set up Microsoft 365 Copilot as a drafting and review assistant for in-house day-two automation, with a 17-test acceptance test to run before anyone relies on it. The agent drafts; people review, test and approve. Checked against Microsoft's Agent Builder limits, not yet built in a live tenant. See [Book 15, Chapter 13](books/b15-day2-operations/13-building-day-two-automation-in-house.md#when-the-approved-assistant-is-microsoft-365-copilot). | [copilot-agent-pack.zip](../downloads/copilot-agent-pack.zip), rebuilt on every site deploy from [`examples/copilot-agent-pack`](https://github.com/WhalerMike/modernization-workbook/tree/main/examples/copilot-agent-pack) |
| **Help Desk / Cloud Services Entra ID Operations Kit v1.6.2** | Five Word documents (intake and routing flow, administrative responsibilities, application access governance, governance structure brief, and the implementation path and run guide for the scripts), the routing matrix as a PowerShell module, the scripts with plain-text copies for mail systems that block `.ps1` files, and Pester tests that need no tenant. Its read-only app inventory also flags apps consented to act as every user, the Entra ID counterpart of the Start Kit's unconstrained-delegation check. Applies the help-desk model in [Book 15](books/b15-day2-operations/index.md). Not tenant-tested: run every change script with `-WhatIf` first. | [helpdesk-entra-operations-kit.zip](https://github.com/WhalerMike/modernization-workbook/releases/download/helpdesk-entra-kit-v1.6.2/helpdesk-entra-operations-kit.zip) · [release notes](https://github.com/WhalerMike/modernization-workbook/releases/tag/helpdesk-entra-kit-v1.6.2)<br>SHA-256 `5d00dce2008ba01d73cbe15c782153d7d0c8c786ce6c81ccd474220035181676` |
| **Ansible examples** — CMDB-driven inventory, assessment, Arc onboarding and drift | A dynamic inventory that reads a CMDB export and groups hosts by coverage tier, platform and configuration owner, and six small playbooks: the CM-8 inventory feed with Azure Arc agent status, Arc onboarding gated by check mode and an explicit `confirm_change=true`, a Linux baseline drift check pinned to check mode, read-only Cisco IOS and Infoblox NIOS facts, an Arc wave plan, and the same onboarding waves through Microsoft's own Arc role. Clean under `ansible-lint` (production profile) and `yamllint`, with tests that fail on any ungated write; run against a test control node, not proven against a live estate. See the companion guide [Ansible for Configuration Automation](books/guides/ansible-configuration-automation.md). | [ansible-examples.zip](../downloads/ansible-examples.zip), rebuilt on every site deploy from [`examples/ansible`](https://github.com/WhalerMike/modernization-workbook/tree/main/examples/ansible), with a `.txt` copy of every playbook and script |
| **Application modernization reference implementation** | A Spring Boot REST service over PostgreSQL with its OpenAPI contract, a React front end, a Db2/Oracle to PostgreSQL migration tool that proves the move with row counts, checksums and aggregate reconciliation, and an agentic AI pattern with a provider-neutral interface and a stub model, so no API key is needed. Tests run against a real embedded PostgreSQL engine; docker-compose runs the whole stack. Illustrative, not production code. See [Book 18, Chapter 08](books/b18-application-modernization/08-the-reference-implementation.md). | [app-modernization.zip](../downloads/app-modernization.zip), rebuilt on every site deploy from [`examples/app-modernization`](https://github.com/WhalerMike/modernization-workbook/tree/main/examples/app-modernization), with a `.txt` copy of every source file |

### Unzip the kits you downloaded {#unzip-kits}

Every lab starts in `C:\FMWLabs\<zip name>`, at the folder its first step names, such as `C:\FMWLabs\defender-xdr-code\defender-xdr`, and its scripts find their other folders from there. This command gives you that layout whether you downloaded the zip with every kit or each kit's own zip. Download the zips you want to your **Downloads** folder, open PowerShell (Windows PowerShell 5.1 or PowerShell 7), and paste this:

```powershell
$Downloads = "$HOME\Downloads"
$Labs = 'C:\FMWLabs'
$Kits = 'fmw-all-kits', 'start-kit', 'validation-kit', 'attribute-driven-migration-code', 'ticket-to-machine-code',
    'ticket-to-machine-task-catalog', 'msa-request-pack', 'hr-driven-identity-code', 'privileged-access-code',
    'non-person-identity-code', 'microsoft-automation-code', 'cisco-sdwan', 'dp-consolidation', 'provider-notices-code',
    'zta-results', 'defender-xdr-code', 'information-protection-code', 'security-tool-selection-code', 'microsoft-sentinel-code', 'global-secure-access-code', 'azure-security-code',
    'daily-checks-workbook-code', 'platform-host-code', 'sql-server-identity-code', 'copilot-agent-pack',
    'helpdesk-entra-operations-kit', 'ansible-examples', 'app-modernization', 'estate-inventory-code'
$Tmp = Join-Path $Labs '.unzip'
$Count = 0
$FromBundle = @()
$Bundle = Join-Path $Downloads 'fmw-all-kits.zip'
function Copy-Kit($From, $Dest) {
    New-Item -ItemType Directory -Force -Path $Dest | Out-Null
    Copy-Item -Path "$From\*" -Destination $Dest -Recurse -Force
}
function Show-Leftover($Name, $Own) {
    $Nested = Join-Path (Join-Path $Labs $Name) $Name
    if ((Test-Path $Nested) -and -not $Own) {
        "  $Nested is left over from an older zip. To delete it: Remove-Item -Recurse -Force $Nested"
    }
}
foreach ($Kit in $Kits) {
    $Zip = Join-Path $Downloads "$Kit.zip"
    if (-not (Test-Path $Zip)) { continue }
    if ($Kit -in $FromBundle -and (Get-Item $Zip).LastWriteTime -lt (Get-Item $Bundle).LastWriteTime) {
        "Skipped $Kit.zip: it's older than fmw-all-kits.zip, which already unzipped this kit. Delete it, or download it again."
        continue
    }
    if (Test-Path $Tmp) { Remove-Item -Recurse -Force $Tmp }
    Expand-Archive -Path $Zip -DestinationPath $Tmp
    Get-ChildItem $Tmp -Recurse -File | Unblock-File
    $Layout = Join-Path $Tmp 'fmw-kit-layout.json'
    if ($Kit -eq 'fmw-all-kits' -and (Test-Path $Layout)) {
        # The zip with every kit: give each kit the folder its own zip would.
        $Map = Get-Content -Raw $Layout | ConvertFrom-Json
        foreach ($Name in $Map.PSObject.Properties.Name) {
            $Spec = $Map.$Name
            $Dest = Join-Path $Labs $Name
            if ($Spec.contents) {
                Copy-Kit (Join-Path $Tmp $Spec.contents) $Dest
                $Own = Test-Path (Join-Path (Join-Path $Tmp $Spec.contents) $Name)
            } else {
                foreach ($F in $Spec.folders) { Copy-Kit (Join-Path $Tmp $F) (Join-Path $Dest $F) }
                $Own = $Spec.folders -contains $Name
            }
            "Unzipped $Name from $Kit.zip to $Dest"
            Show-Leftover $Name $Own
            $FromBundle += $Name
        }
        if (Test-Path (Join-Path $Labs $Kit)) {
            "  $(Join-Path $Labs $Kit) is from an earlier unzip; the labs don't use it. To delete it: Remove-Item -Recurse -Force $(Join-Path $Labs $Kit)"
        }
    } elseif ($Kit -eq 'fmw-all-kits') {
        "$Kit.zip is an older download that can't lay out each kit's folder. Download it again, then run this again."
        Remove-Item -Recurse -Force $Tmp
        continue
    } else {
        $From = $Tmp
        $Top = @(Get-ChildItem $Tmp -Force)
        if ($Top.Count -eq 1 -and $Top[0].PSIsContainer -and $Top[0].Name -eq $Kit) {
            $From = $Top[0].FullName
            "$Kit.zip is an older download with an extra $Kit folder inside; unzipping without it"
        }
        $Dest = Join-Path $Labs $Kit
        Copy-Kit $From $Dest
        "Unzipped $Kit.zip to $Dest"
        Show-Leftover $Kit (Test-Path (Join-Path $From $Kit))
    }
    Remove-Item -Recurse -Force $Tmp
    $Count++
}
"$Count zip(s) unzipped from $Downloads"
```

What it does:

- **Each kit's own zip** unzips into `C:\FMWLabs\<zip name>`.
- **The zip with every kit** (`fmw-all-kits.zip`) unzips into the same folders: one `C:\FMWLabs\<zip name>` for each kit zip on this page, with the same files that kit's zip holds. A file inside it, `fmw-kit-layout.json`, lists which folders make up each kit. The Help Desk kit isn't in it.
- **Zips you haven't downloaded** are skipped. Downloading both the zip with every kit and a kit's own zip does no harm: the files are the same. A kit's own zip that's older than the zip with every kit is skipped, with a line saying so, so an old download can't put back files the newer zip replaced; delete it, or download it again.
- **Unblocking:** it unblocks the files, so Windows lets the scripts run.
- **Running it again** overwrites each file with the zip's copy. It doesn't touch what the labs wrote under `C:\FMWLabs\results`.
- **Older downloads:** a kit zip downloaded on or before November 25, 2026 may have an extra folder inside with the zip's name, so it unzipped to `C:\FMWLabs\start-kit\start-kit`, for example. The command unzips it without that folder and says so. A `fmw-all-kits.zip` downloaded before this command was added can't lay out the kits' folders: the command says so and skips it; download it again. If an earlier unzip left a doubled folder or a `C:\FMWLabs\fmw-all-kits` folder behind, it prints the `Remove-Item` command that deletes it. It doesn't delete anything itself.

It prints a line for each kit's folder and a count of zips. With only the zip with every kit in Downloads, it prints 25 lines, from `ansible-examples` to `zta-results`, and then the count:

```text
Unzipped ansible-examples from fmw-all-kits.zip to C:\FMWLabs\ansible-examples
Unzipped app-modernization from fmw-all-kits.zip to C:\FMWLabs\app-modernization
...
Unzipped zta-results from fmw-all-kits.zip to C:\FMWLabs\zta-results
1 zip(s) unzipped from C:\Users\<you>\Downloads
```

If the count is 0, the zips aren't in your Downloads folder, or the browser renamed one (for example `start-kit (1).zip`); move or rename it and run the command again.

## Meeting templates

| Template | Word form |
|---|---|
| [The One-Page Ask](books/guides/one-page-ask.md): the page to bring to the meeting that approves the pre-flight | [The_One_Page_Ask.docx](books/guides/files/The_One_Page_Ask.docx) |
| [Charter Sign-Off Sheet](books/guides/charter-sign-off-sheet.md): names for the charter roles and the six gates | [Charter_Sign_Off_Sheet.docx](books/guides/files/Charter_Sign_Off_Sheet.docx) |
| [For the CIO](books/guides/brief-cio.md): the clocks and the cost, on one page | [Brief_for_the_CIO.docx](books/guides/files/Brief_for_the_CIO.docx) |
| [For the CISO](books/guides/brief-ciso.md): leavers and account findings, on one page | [Brief_for_the_CISO.docx](books/guides/files/Brief_for_the_CISO.docx) |
| [For the CHCO](books/guides/brief-chco.md): Federal HR 2.0 and the contractor source, on one page | [Brief_for_the_CHCO.docx](books/guides/files/Brief_for_the_CHCO.docx) |
| [For the Authorizing Official](books/guides/brief-authorizing-official.md): evidence over attestation, on one page | [Brief_for_the_Authorizing_Official.docx](books/guides/files/Brief_for_the_Authorizing_Official.docx) |
| [Forest readiness decision paper](books/guides/msa-request-pack.md#decision-paper): before the first gMSA, eight decisions for the Active Directory forest, with read-only readiness checks and a record to fill in for each | [Forest_Readiness_Decision_Paper.docx](books/guides/files/Forest_Readiness_Decision_Paper.docx) |
| [MSA change decision paper](books/guides/msa-request-pack.md#decision-paper): six decisions on who changes a managed service account, stand-alone for a working group that hasn't read the workbook, with a record to fill in for each | [MSA_Change_Decision_Paper.docx](books/guides/files/MSA_Change_Decision_Paper.docx) |

## Books as Word documents

Each book downloads as one Word document with its chapters in reading order, its notes and its diagrams. The [books page](books/index.md) lists each book's chapter and page counts.

To get one chapter, open it and choose **Download (Word): this page** under its title (or **Other Formats > MS Word** under **On this page**). The chapter file is built the same way as the book: a title page, a table of contents, the diagrams and their captions, and the chapter's notes at the end.

| Book | Word edition |
|---|---|
| [Book 00 — Orientation & Program](books/b00-orientation/index.md) | [b00-orientation-bundle.docx](../downloads/b00-orientation-bundle.docx) |
| [Book 01 — The Transformation Arc](books/b01-transformation-arc/index.md) | [b01-transformation-arc-bundle.docx](../downloads/b01-transformation-arc-bundle.docx) |
| [Book 02 — Identity & Directory](books/b02-identity/index.md) | [b02-identity-bundle.docx](../downloads/b02-identity-bundle.docx) |
| [Book 03 — HR-Driven Identity](books/b03-hr-identity/index.md) | [b03-hr-identity-bundle.docx](../downloads/b03-hr-identity-bundle.docx) |
| [Book 04 — Access & Privilege](books/b04-access/index.md) | [b04-access-bundle.docx](../downloads/b04-access-bundle.docx) |
| [Book 05 — Devices & Endpoints](books/b05-devices/index.md) | [b05-devices-bundle.docx](../downloads/b05-devices-bundle.docx) |
| [Book 06 — Data Platform: SQL Server Identity](books/b06-data-platform/index.md) | [b06-data-platform-bundle.docx](../downloads/b06-data-platform-bundle.docx) |
| [Book 07 — PKI & Certificates](books/b07-pki/index.md) | [b07-pki-bundle.docx](../downloads/b07-pki-bundle.docx) |
| [Book 08 — DNS, DHCP & IPAM](books/b08-ddi/index.md) | [b08-ddi-bundle.docx](../downloads/b08-ddi-bundle.docx) |
| [Book 09 — Network & Transport](books/b09-network/index.md) | [b09-network-bundle.docx](../downloads/b09-network-bundle.docx) |
| [Book 10 — Cloud Boundary & Landing Zone](books/b10-cloud-boundary/index.md) | [b10-cloud-boundary-bundle.docx](../downloads/b10-cloud-boundary-bundle.docx) |
| [Book 11 — Zero Trust & Assessment](books/b11-zero-trust/index.md) | [b11-zero-trust-bundle.docx](../downloads/b11-zero-trust-bundle.docx) |
| [Book 12 — Security Operations & Telemetry](books/b12-security-operations/index.md) | [b12-security-operations-bundle.docx](../downloads/b12-security-operations-bundle.docx) |
| [Book 13 — Governance, Drift & Evidence](books/b13-governance/index.md) | [b13-governance-bundle.docx](../downloads/b13-governance-bundle.docx) |
| [Book 14 — Federal Compliance & Authorization](books/b14-compliance/index.md) | [b14-compliance-bundle.docx](../downloads/b14-compliance-bundle.docx) |
| [Book 15 — Compliance Automation & Day-2 Operations](books/b15-day2-operations/index.md) | [b15-day2-operations-bundle.docx](../downloads/b15-day2-operations-bundle.docx) |
| [Book 16 — People: Training & Education](books/b16-people/index.md) | [b16-people-bundle.docx](../downloads/b16-people-bundle.docx) |
| [Book 17 — AI Identity Governance](books/b17-ai-identity/index.md) | [b17-ai-identity-bundle.docx](../downloads/b17-ai-identity-bundle.docx) |
| [Book 18 — Application Modernization](books/b18-application-modernization/index.md) | [b18-application-modernization-bundle.docx](../downloads/b18-application-modernization-bundle.docx) |
| [Book 19 — Building the Attribute-Driven Migration](books/b19-developer-workbook/index.md) | [b19-developer-workbook-bundle.docx](../downloads/b19-developer-workbook-bundle.docx) |
| [Book 20 — Information Protection & Microsoft Purview](books/b20-information-protection/index.md) | [b20-information-protection-bundle.docx](../downloads/b20-information-protection-bundle.docx) |

## Companion guides as Word documents

| Guide | Word edition |
|---|---|
| [Attribute-Driven Migration from Active Directory to Microsoft Entra ID](books/guides/attribute-driven-migration.md) | [attribute-driven-migration-guide.docx](../downloads/attribute-driven-migration-guide.docx) |
| [Attribute-Driven Migration: An Implementation Guide](books/guides/attribute-driven-migration-implementation.md) | [attribute-driven-migration-implementation-guide.docx](../downloads/attribute-driven-migration-implementation-guide.docx) |
| [Intune Track Implementation: Attribute-Driven Management of End-User Devices](books/guides/intune-track-implementation.md) | [intune-track-implementation-guide.docx](../downloads/intune-track-implementation-guide.docx) |
| [Azure Arc Track: Implementation Guide](books/guides/arc-track-implementation.md) | [arc-track-implementation-guide.docx](../downloads/arc-track-implementation-guide.docx) |
| [Non-Person Identity: An Implementation Guide](books/guides/non-person-identity-implementation.md) | [non-person-identity-implementation-guide.docx](../downloads/non-person-identity-implementation-guide.docx) |
| [Distribution Point Consolidation: A Decision Guide Before You Fund a Refresh](books/guides/dp-consolidation.md) | [dp-consolidation-guide.docx](../downloads/dp-consolidation-guide.docx) |
| [Distribution Point Consolidation: An Implementation Guide](books/guides/dp-consolidation-implementation.md) | [dp-consolidation-implementation-guide.docx](../downloads/dp-consolidation-implementation-guide.docx) |
| [Network Path Diagnostics: Evidence Before Cause](books/guides/network-diagnostics.md) | [network-diagnostics-guide.docx](../downloads/network-diagnostics-guide.docx) |
| [Ansible for Configuration Automation](books/guides/ansible-configuration-automation.md) | [ansible-configuration-automation-guide.docx](../downloads/ansible-configuration-automation-guide.docx) |
| [Azure Security Engineering](books/guides/azure-security-implementation.md) | [azure-security-implementation-guide.docx](../downloads/azure-security-implementation-guide.docx) |
| [Building Book 09's SD-WAN Design on Cisco Catalyst SD-WAN](books/guides/cisco-sdwan-implementation.md) | [cisco-sdwan-implementation-guide.docx](../downloads/cisco-sdwan-implementation-guide.docx) |
| [Certificate Lifecycle on CyberArk Certificate Manager](books/guides/cyberark-certificate-lifecycle.md) | [cyberark-certificate-lifecycle-guide.docx](../downloads/cyberark-certificate-lifecycle-guide.docx) |
| [The Daily Checks on One Dashboard: An Implementation Guide](books/guides/daily-checks-dashboard-implementation.md) | [daily-checks-dashboard-implementation-guide.docx](../downloads/daily-checks-dashboard-implementation-guide.docx) |
| [Microsoft Sentinel: An Implementation Guide](books/guides/sentinel-implementation.md) | [sentinel-implementation-guide.docx](../downloads/sentinel-implementation-guide.docx) |
| [Security Tool Selection: An Implementation Guide](books/guides/security-tool-selection-implementation.md) | [security-tool-selection-implementation-guide.docx](../downloads/security-tool-selection-implementation-guide.docx) |
| [Defender XDR Engineering & Operations: An Implementation Guide](books/guides/defender-xdr-implementation.md) | [defender-xdr-implementation-guide.docx](../downloads/defender-xdr-implementation-guide.docx) |
| [Global Secure Access & Zero Trust Network Engineering: An Implementation Guide](books/guides/global-secure-access-implementation.md) | [global-secure-access-implementation-guide.docx](../downloads/global-secure-access-implementation-guide.docx) |
| [Building Book 03's HR Pipeline: Oracle Fusion Cloud HCM to Microsoft Entra ID](books/guides/hcm-entra-implementation.md) | [hcm-entra-implementation-guide.docx](../downloads/hcm-entra-implementation-guide.docx) |
| [HR-Driven Identity: An Implementation Guide](books/guides/hr-driven-identity-implementation.md) | [hr-driven-identity-implementation-guide.docx](../downloads/hr-driven-identity-implementation-guide.docx) |
| [Implementing Book 08 on Infoblox NIOS](books/guides/infoblox-nios-implementation.md) | [infoblox-nios-implementation-guide.docx](../downloads/infoblox-nios-implementation-guide.docx) |
| [Information Protection with Microsoft Purview: An Implementation Guide](books/guides/information-protection-implementation.md) | [information-protection-implementation-guide.docx](../downloads/information-protection-implementation-guide.docx) |
| [The Platform Host: An Implementation Guide](books/guides/platform-host-implementation.md) | [platform-host-implementation-guide.docx](../downloads/platform-host-implementation-guide.docx) |
| [GitHub Enterprise Server on Hyper-V: An Implementation Guide](books/guides/github-enterprise-server-on-hyper-v.md) | [github-enterprise-server-on-hyper-v-guide.docx](../downloads/github-enterprise-server-on-hyper-v-guide.docx) |
| [Privileged Access: An Implementation Guide](books/guides/privileged-access-implementation.md) | [privileged-access-implementation-guide.docx](../downloads/privileged-access-implementation-guide.docx) |
| [Provider Notices: An Implementation Guide](books/guides/provider-notices-implementation.md) | [provider-notices-implementation-guide.docx](../downloads/provider-notices-implementation-guide.docx) |
| [Requesting a Managed Service Account](books/guides/msa-request-pack.md) | [msa-request-pack-guide.docx](../downloads/msa-request-pack-guide.docx) |
| [Service Accounts: From User Accounts to gMSAs to Microsoft Entra Workload Identities](books/guides/service-account-migration.md) | [service-account-migration-guide.docx](../downloads/service-account-migration-guide.docx) |
| [Integrating ServiceNow and SailPoint: An Implementation Example (Pass 1)](books/guides/snow-sailpoint-integration-kit.md) | [snow-sailpoint-integration-kit-guide.docx](../downloads/snow-sailpoint-integration-kit-guide.docx) |
| [Ticket-to-Machine on ServiceNow and SailPoint: An Example Implementation Guide](books/guides/ttm-servicenow-sailpoint.md) | [ttm-servicenow-sailpoint-guide.docx](../downloads/ttm-servicenow-sailpoint-guide.docx) |
| [Building an internal Ticket-to-Machine task catalog](books/guides/ttm-task-catalog.md) | [ttm-task-catalog-guide.docx](../downloads/ttm-task-catalog-guide.docx) |
| [Zero Trust Assessment: An Implementation Guide](books/guides/zero-trust-assessment-implementation.md) | [zero-trust-assessment-implementation-guide.docx](../downloads/zero-trust-assessment-implementation-guide.docx) |
| [Meeting Templates and Leadership Briefs](books/guides/one-page-ask.md) | [meeting-templates-and-briefs.docx](../downloads/meeting-templates-and-briefs.docx) |

## Reference pages as Word documents

The [reference pages](reference/index.md), one Word document each, and all six together in the Reference Set.

| Reference page | Word edition |
|---|---|
| Reference Set: all six pages below | [reference-set.docx](../downloads/reference-set.docx) |
| [Command Reference](reference/commands.md) | [reference-commands.docx](../downloads/reference-commands.docx) |
| [Federal Framework Crosswalk](reference/federal-framework-crosswalk.md) | [reference-federal-framework-crosswalk.docx](../downloads/reference-federal-framework-crosswalk.docx) |
| [Source Register](reference/source-register.md) | [reference-source-register.docx](../downloads/reference-source-register.docx) |
| [RMF Map](reference/rmf-map.md) | [reference-rmf-map.docx](../downloads/reference-rmf-map.docx) |
| [M-19-17 and FICAM Crosswalk](reference/m-19-17-ficam-crosswalk.md) | [reference-m-19-17-ficam-crosswalk.docx](../downloads/reference-m-19-17-ficam-crosswalk.docx) |
| [Microsoft Practice Crosswalk](reference/graph-practice-crosswalk.md) | [reference-graph-practice-crosswalk.docx](../downloads/reference-graph-practice-crosswalk.docx) |
| [Zero Trust Closure Coverage](reference/zta-closure-coverage.md) | [reference-zta-closure-coverage.docx](../downloads/reference-zta-closure-coverage.docx) |

## Developer workbooks as Word documents

Approved: the owner reviewed and approved every page of the first four workbooks below; each other workbook's pages show their own review status. An approved page that changes goes back on the weekly source watch issue's list for review. See [Developer Workbooks](project-plans/developer-workbooks/index.md).

| Developer workbook | Word edition |
|---|---|
| [Building Privileged Access](project-plans/developer-workbooks/privileged-access/index.md) | [building-privileged-access-bundle.docx](../downloads/building-privileged-access-bundle.docx) |
| [Building Non-Person Identity](project-plans/developer-workbooks/non-person-identity/index.md) | [building-non-person-identity-bundle.docx](../downloads/building-non-person-identity-bundle.docx) |
| [Building Ticket-to-Machine](project-plans/developer-workbooks/ticket-to-machine/index.md) | [building-ticket-to-machine-bundle.docx](../downloads/building-ticket-to-machine-bundle.docx) |
| [Building HR-Driven Identity](project-plans/developer-workbooks/hr-driven-identity/index.md) | [building-hr-driven-identity-bundle.docx](../downloads/building-hr-driven-identity-bundle.docx) |
| [Building Azure Security](project-plans/developer-workbooks/azure-security/index.md) | [building-azure-security-bundle.docx](../downloads/building-azure-security-bundle.docx) |
| [Building the Daily Checks Workbook](project-plans/developer-workbooks/daily-checks/index.md) | [building-daily-checks-bundle.docx](../downloads/building-daily-checks-bundle.docx) |
| [Building SQL Server Identity](project-plans/developer-workbooks/sql-server-identity/index.md) | [building-sql-server-identity-bundle.docx](../downloads/building-sql-server-identity-bundle.docx) |
| [Building Defender XDR](project-plans/developer-workbooks/defender-xdr/index.md) | [building-defender-xdr-bundle.docx](../downloads/building-defender-xdr-bundle.docx) |
| [Building Information Protection](project-plans/developer-workbooks/information-protection/index.md) | [building-information-protection-bundle.docx](../downloads/building-information-protection-bundle.docx) |
| [Building Security Tool Selection](project-plans/developer-workbooks/security-tool-selection/index.md) | [building-security-tool-selection-bundle.docx](../downloads/building-security-tool-selection-bundle.docx) |
| [Building Microsoft Sentinel](project-plans/developer-workbooks/microsoft-sentinel/index.md) | [building-microsoft-sentinel-bundle.docx](../downloads/building-microsoft-sentinel-bundle.docx) |
| [Building Global Secure Access](project-plans/developer-workbooks/global-secure-access/index.md) | [building-global-secure-access-bundle.docx](../downloads/building-global-secure-access-bundle.docx) |
| [Building Provider Notices](project-plans/developer-workbooks/provider-notices/index.md) | [building-provider-notices-bundle.docx](../downloads/building-provider-notices-bundle.docx) |
| [Building Help Desk Automation](project-plans/developer-workbooks/help-desk-automation/index.md) | [building-help-desk-automation-bundle.docx](../downloads/building-help-desk-automation-bundle.docx) |

## Training paths as Word documents

Each learning path downloads as one Word document: its overview and every module, with the labs' commands, the diagrams and the notes. Each module also has its own Word file: **Download (Word): this page** under its title.

| Learning path | Word edition |
|---|---|
| [Building the Attribute-Driven Migration](training/attribute-driven-migration/index.md) | [training-attribute-driven-migration-bundle.docx](../downloads/training-attribute-driven-migration-bundle.docx) |
| [Azure Security Engineering](training/azure-security/index.md) | [training-azure-security-bundle.docx](../downloads/training-azure-security-bundle.docx) |
| [The Daily Checks on One Dashboard](training/daily-checks-dashboard/index.md) | [training-daily-checks-dashboard-bundle.docx](../downloads/training-daily-checks-dashboard-bundle.docx) |
| [Defender XDR Engineering and Operations](training/defender-xdr/index.md) | [training-defender-xdr-bundle.docx](../downloads/training-defender-xdr-bundle.docx) |
| [Information Protection with Microsoft Purview](training/information-protection/index.md) | [training-information-protection-bundle.docx](../downloads/training-information-protection-bundle.docx) |
| [Security Tool Selection](training/security-tool-selection/index.md) | [training-security-tool-selection-bundle.docx](../downloads/training-security-tool-selection-bundle.docx) |
| [Microsoft Sentinel](training/microsoft-sentinel/index.md) | [training-microsoft-sentinel-bundle.docx](../downloads/training-microsoft-sentinel-bundle.docx) |
| [DNS, DHCP and IPAM](training/dns-dhcp-ipam/index.md) | [training-dns-dhcp-ipam-bundle.docx](../downloads/training-dns-dhcp-ipam-bundle.docx) |
| [Global Secure Access as the Identity-Aware Network](training/global-secure-access/index.md) | [training-global-secure-access-bundle.docx](../downloads/training-global-secure-access-bundle.docx) |
| [HR-Driven Identity in Microsoft Entra ID](training/hr-driven-identity/index.md) | [training-hr-driven-identity-bundle.docx](../downloads/training-hr-driven-identity-bundle.docx) |
| [Non-Person Identity in Microsoft Entra ID](training/non-person-identity/index.md) | [training-non-person-identity-bundle.docx](../downloads/training-non-person-identity-bundle.docx) |
| [Privileged Access in Microsoft Entra ID and Azure](training/privileged-access/index.md) | [training-privileged-access-bundle.docx](../downloads/training-privileged-access-bundle.docx) |
| [Provider Notices](training/provider-notices/index.md) | [training-provider-notices-bundle.docx](../downloads/training-provider-notices-bundle.docx) |
| [Help Desk Automation](training/help-desk-automation/index.md) | [training-help-desk-automation-bundle.docx](../downloads/training-help-desk-automation-bundle.docx) |
| [The SD-WAN Governor and Its Evidence](training/network-sd-wan/index.md) | [training-network-sd-wan-bundle.docx](../downloads/training-network-sd-wan-bundle.docx) |
| [The Platform Host, Built and Proved](training/platform-host/index.md) | [training-platform-host-bundle.docx](../downloads/training-platform-host-bundle.docx) |
| [Ticket-to-Machine on ServiceNow and SailPoint](training/ticket-to-machine/index.md) | [training-ticket-to-machine-bundle.docx](../downloads/training-ticket-to-machine-bundle.docx) |
| [The Zero Trust Assessment as Evidence](training/zero-trust-assessment/index.md) | [training-zero-trust-assessment-bundle.docx](../downloads/training-zero-trust-assessment-bundle.docx) |
| [Microsoft Automation: Graph, Entra ID, Intune and Azure Arc](training/ms-automation-foundations.md) | [training-microsoft-automation-bundle.docx](../downloads/training-microsoft-automation-bundle.docx) |
| [Infoblox Training and Learning Paths](training/infoblox-training.md) | [training-infoblox.docx](../downloads/training-infoblox.docx) |

## Project plans, explainers, evaluations and About pages as Word documents

| Pages | Word edition |
|---|---|
| [Projects](project-plans/index.md) | [project-plans-bundle.docx](../downloads/project-plans-bundle.docx) |
| [Explainers](books/explainers/index.md) | [explainers-bundle.docx](../downloads/explainers-bundle.docx) |
| [Evaluations](evaluations/index.md) | [evaluations-bundle.docx](../downloads/evaluations-bundle.docx) |
| [About the Workbook](about/sources-and-verification.md) | [about-the-workbook.docx](../downloads/about-the-workbook.docx) |
| [Inspiration](inspiration/index.md) | [inspiration.docx](../downloads/inspiration.docx) |

Every other page of the workbook also has its own Word file, built the same way: **Download (Word): this page** under its title. Navigation pages (the home page, section landing pages, the Labs and Videos lists, the topic hubs, the Archive and this page) and the Learn Coverage Map's generated tables are web only.

## For AI tools

The workbook as plain text, for an AI tool your organization already approves: Microsoft 365 Copilot, or any other. Nothing is sent anywhere; your tool reads the files. Each page's text starts with its address, so answers can point back to the page. All of it is rebuilt from the site's sources on every deploy. Start with [Using FMW with AI](../using-fmw-with-ai.qmd): how an AI tool should reason with the workbook, where each kind of question starts, prompts to start with and a reasoning test. llms.txt names it first, and the knowledge pack carries it as `AI-GUIDE.md`.

| What | Use it for | Download |
|---|---|---|
| **Knowledge pack** | Each book, the implementation guides, the training paths, the developer workbooks and the reference pages as plain-text files, with a README on loading them. Each book is one file. A section larger than about 150,000 tokens, such as the training paths, is in numbered parts, split between pages, so an AI tool can read each part whole. In a GCC tenant, a Copilot agent reads them from OneDrive or SharePoint; the [Copilot agent pack](https://github.com/WhalerMike/modernization-workbook/tree/main/examples/copilot-agent-pack#option-b-agent-with-knowledge-files-microsoft-365-copilot-license) README has the steps. | [fmw-knowledge-pack.zip](../downloads/fmw-knowledge-pack.zip) |
| **Page index** | [llms.txt](https://whalermike.github.io/modernization-workbook/llms.txt) lists every page in the [llms.txt](https://llmstxt.org/) format. Every page also has a Markdown copy at its own address with `.md` in place of `.html`. | Linked from the index |

Use any AI tool only under your organization's AI policy. The content license still applies: share the text unchanged and credit it ([License](https://github.com/WhalerMike/modernization-workbook/blob/main/LICENSE.md)).

## Videos and presentations

- **Narrated presentation videos:** watch them on the [Videos](presentations/watch.md) page, or download the MP4s from the [October 23, 2026 video release](https://github.com/WhalerMike/modernization-workbook/releases/tag/videos-2026-10-23).
- **HR-driven identity interview videos:** the [October 20, 2026 release](https://github.com/WhalerMike/modernization-workbook/releases/tag/hr-identity-interview-2026-10-20).
- **Earlier editions:** every edition of the workbook, with its Word editions, decks, narration audio and videos, is kept on the [Archive](about/archive.md) page.
- **Decks** (PowerPoint, with and without narration), scripts and captions: the [Presentations](presentations/index.md) page.
