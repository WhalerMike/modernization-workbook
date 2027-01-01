---
title: "Azure Arc Track: Implementation Guide"
description: "The step-by-step implementation of the companion guide's Azure Arc track: bringing servers on premises and in other clouds under Azure Resource Manager with attribute- and tag-driven governance. Prerequisites (the Azure cloud, management group and subscription layout, the Connected Machine agent's network, the coverage matrix and what Microsoft states for commercial Azure), the tag taxonomy with the CMDB as its source and one writer, onboarding at scale with a resource-group-scoped onboarding identity and waves, Azure Policy and machine configuration baselines, Update Manager and SI-2 evidence, access through Azure RBAC and Entra sign-in, the dangers and their mitigations, and operating the estate, with a Validate step at every gate that names the validation kit check that proves it."
doc-type: workbook-guide
audience: [Executive, Technical, Customer]
family: guides
status: baseline
lifecycle: active
tiers_adopted: []
lifecycle_review: 2027-04-01
review-status: approved
reviewed-sha256: 45c1d9e063f3319cbabd43eca4f6af5fda75e2a8c0664c0e676a2eee63d4ef05
last-reviewed: 2027-01-01
---
# Azure Arc Track: Implementation Guide

*Arc gives each server an address in Azure; the work of this track is making sure that what the address says about the server is true, written by one hand, and read by every policy that governs it.*

::: {.callout-note}
## In this guide
The [Azure Arc track](attribute-driven-migration.md#arc-track) of the Attribute-Driven Migration guide, done step by step. Eight steps, each ending in a gate: the prerequisites (the Azure cloud, the management group and subscription layout, the agent's network, the coverage matrix, and commercial Azure availability as Microsoft states it), the tag taxonomy and resource groups, onboarding at scale in waves, Azure Policy and machine configuration, Update Manager and patch evidence, access, the dangers and how to avoid them, and operating the estate with its evidence for CM-2, CM-6, CM-8, SI-2 and AU. Every gate has a **Validate** step that names the read-only validation kit check (`VK-ARC-*`) that proves it. The depth is in [Book 05, Chapter 09](../b05-devices/09-servers-under-azure-arc.md) and [Book 06, Runbook R04](../b06-data-platform/r04-arc-deployment-and-managed-identity.md); this guide links to them rather than repeating them.
:::

![The guide on one page.](../../images/diagrams/guides/art/arc-track-opening.png){#fig-arc-track-opening fig-alt="Chapter overview. Give Every Server an Address in Azure: Then you can see it, and check it, like a cloud server. Part 1, Ready: Steps 1 and 2. Which cloud?; What tags does each one need? Part 2, Connect: Step 3. In waves; Use the key, then throw it away. Part 3, Check: Steps 4 and 5. Is it set up right?; Is it patched? Part 4, Run: Steps 6 to 8. Who may touch it?; Did a tag change? Some servers cannot connect: Mainframes, network gear, sealed boxes (Use their own tool. Send the results here.). The server stays where it is. Only its record moves."}

## How to use this guide

[Book 05, Chapter 09](../b05-devices/09-servers-under-azure-arc.md) is the server how-to. [Book 06, Runbook R04](../b06-data-platform/r04-arc-deployment-and-managed-identity.md) applies it to SQL Server hosts and adds the cloud decision for a GCC-Moderate tenant, the resource providers and the proxy paths. The [Ansible guide](ansible-configuration-automation.md#arc-onboarding-at-scale) covers onboarding through Ansible and the tier-2 populations. This guide puts them in order, adds the tag and inventory discipline that makes the track attribute-driven, and gives each step a gate.

Conventions, as in the rest of the series:

- **Design guidance** marks the program's recommendations. Everything else is cited: to a chapter section, or to a primary source footnoted with the date it was checked. Microsoft Learn pages new to this guide were opened on October 29, 2026.
- **Preview** features carry their stage. Anything that couldn't be verified says so.
- **Validate** steps name checks from the program's read-only validation kit (`VK-<TRACK>-NN`), which read Azure Resource Manager, Resource Graph or a CMDB export fixture and change nothing.
- **Commands** are illustrative, not tested against a production estate; run each first in a test scope.

The audience is a civilian agency at FedRAMP Moderate. The agency chooses its baselines from CIS Benchmarks, STIGs, the National Checklist Program, vendor guides or another documented source ([Book 12, Chapter 07](../b12-security-operations/07-patch-configuration-and-baselines.md#the-baseline-lifecycle)).

## The gates at a glance

| Step | Gate: done when | Validate |
|---|---|---|
| [1. Prerequisites](#step-1-prerequisites) | Cloud chosen; management groups, subscriptions and resource providers in place; network check passes at each site; every server in the CMDB assigned to Arc or to a tier 2–4 | `azcmagent check` per site; **VK-ARC-04** |
| [2. Tag taxonomy](#step-2-the-tag-taxonomy-and-resource-groups) | Taxonomy signed with its CMDB source per tag and one writer; resource groups per owning team; tag policies assigned in evaluation mode | **VK-ARC-01** against the pilot set |
| [3. Onboarding](#step-3-onboarding-at-scale) | Each wave connected with its tags, its credential removed, its rollback tested | **VK-ARC-02**, **VK-ARC-01**, **VK-ARC-04**; **VK-NPI-01**, **VK-NPI-02**, **VK-NPI-07** |
| [4. Policy and configuration](#step-4-policy-and-configuration) | Baseline assigned and evaluated on every connected server; Defender for Servers on | **VK-ARC-03** |
| [5. Update Manager](#step-5-update-manager-and-patch-evidence) | Every server periodically assessed and on a schedule | **VK-ARC-05** |
| [6. Access](#step-6-access) | Roles at resource-group scope, held through PIM; sign-in roles only where Entra sign-in is used | **VK-ARC-06** |
| [7. Dangers](#step-7-dangers-and-mitigations) | Each mitigation in place | The checks named per danger |
| [8. Operating it](#step-8-operating-it) | Checks scheduled; evidence exported and retained | All `VK-ARC-*` on the ConMon cadence |

: The Arc track's gates and the checks that prove them {.striped .hover}

![What the track builds, from Book 05, Chapter 09: the Connected Machine agent gives each server an Azure resource and a managed identity, and Gates 4 to 6 attach policy, patching, Defender and sign-in to that resource.](../../images/diagrams/b05-devices/art/ch09-arc-management-plane.png){#fig-arc-management-plane fig-alt="Left to right. A gray card for the on-premises or other-cloud server running the Connected Machine agent, still domain joined until a separate decision. An arrow labeled outbound TCP 443 leads to a blue card for the Azure Arc machine resource, Microsoft.HybridCompute/machines, holding resource ID, tags, Azure RBAC and extensions. Below it, a blue card for the system-assigned managed identity in Microsoft Entra ID, connected by a dashed line. From the resource, three arrows lead to three cards on the right: a purple card, Govern, Azure Policy and machine configuration audit the security baseline; a green card, Patch, Azure Update Manager and Extended Security Updates; and a purple card, Protect and sign in, Defender for Servers onboards Defender for Endpoint, and the Entra ID sign-in extension on Windows Server 2025."}

## Step 1: Prerequisites {#step-1-prerequisites}

### 1.1 Choose the Azure cloud

Decide this first, because every endpoint, region and feature below depends on it.

- **A GCC-Moderate tenant uses a commercial Azure subscription.** Microsoft 365 GCC uses Entra ID in the commercial cloud, so the Arc resources live in a commercial subscription in the same tenant and the agent connects with `--cloud AzureCloud` ([Book 06, R04](../b06-data-platform/r04-arc-deployment-and-managed-identity.md#the-right-azure-cloud)). Book 05 makes the same assumption ([Chapter 09](../b05-devices/09-servers-under-azure-arc.md#network)).
- **Record it.** The cloud, and the features the estate needs from it ([availability table](#commercial-availability)), are recorded in the authorization package ([Book 14, Chapter 03](../b14-compliance/03-the-baseline-and-the-crosswalk.md#two-facts-not-one)).

### 1.2 Lay out management groups, subscriptions and resource groups

An Arc server is organized by management group, subscription and resource group like an Azure VM, and policies, role assignments and tags apply to it the same way.[^arc-cloud-native] The layout is therefore the governance design. *(Design guidance:)*

| Level | What it holds | What attaches there |
|---|---|---|
| Platform management group | The subscriptions holding Arc servers and native Azure workloads | The baseline, tag policies, Defender for Servers and periodic assessment, so no subscription opts out |
| Subscription per environment | Arc resource groups for that environment | Exemptions, each with a reason and an expiry |
| Resource group per owning team, per environment (`rg-arc-<team>-<env>`) | That team's Arc servers | The onboarding role for the wave; the team's operator roles; Update Manager schedules |

Book 05 sets the resource-group rule: a dedicated group for Arc servers, or one per owning team, so RBAC and policy can be scoped without touching other resources ([Chapter 09](../b05-devices/09-servers-under-azure-arc.md#resource-groups-and-tags)). It matters because a resource group is a role-assignment scope and a tag isn't ([Step 6](#step-6-access)).

Register the resource providers in each subscription before the first wave: `Microsoft.HybridCompute`, `Microsoft.GuestConfiguration`, `Microsoft.HybridConnectivity` and, for SQL Server hosts, `Microsoft.AzureArcData` ([Book 06, R04](../b06-data-platform/r04-arc-deployment-and-managed-identity.md#roles-and-permissions)). Update Manager's periodic assessment on Arc servers also needs the subscription registered to `Microsoft.Compute`.[^arc-aum-assess]

### 1.3 Open the agent's network

The Connected Machine agent talks outbound over TCP 443 and needs no inbound rule. Book 05 lists the service tags, including `AzureFrontDoor.Frontend` from April 2026, and the `azcmagent check` pre-flight ([Chapter 09](../b05-devices/09-servers-under-azure-arc.md#network)). What this step adds:

![Inside the Connected Machine agent, and where each part connects in Azure. Image: Microsoft Learn, [Overview of the Azure Connected Machine agent](https://learn.microsoft.com/azure/azure-arc/servers/agent-overview), CC BY 4.0.](../../images/learn/azure-arc-servers-agent-overview/connected-machine-agent.png){#fig-learn-connected-machine-agent fig-alt="Diagram of Azure Connected Machine agent architectural overview, titled Arc-enabled servers – Connected Machine agent architecture. On the left, a box for the Azure Arc Connected Machine Agent lists the configuration passed to the agent: subscription and resource group, Azure region to store metadata, network options (direct, proxy or private link), and the credential to onboard (device login, AAD token or SPN). Inside it are three components: Hybrid Instance Metadata Service (HIMDS), which handles managed identity and metadata sync (heartbeats); Guest Configuration, which provides in-guest policy and guest configuration functionality such as assessing whether the machine complies with required policies; and Extension Manager, which manages VM extensions including install, uninstall and upgrade, with three example extensions: Custom Script, Microsoft Defender for Endpoint (MDE) and Azure Monitor Agent (AMA). Lines from each component cross a dashed column labeled HTTPS 443 to the Azure side on the right: Microsoft Entra ID, and inside Azure Resource Manager (ARM) the Hybrid Compute, Hybrid Connectivity, Guest Configuration and Azure Monitor resource providers. An ITOps person at the top reaches the Azure portal, Azure CLI or PowerShell, Azure SDK and REST API through the Azure management interface, and ARM handles authentication and authorization."}

| Item | Commercial Azure |
|---|---|
| Entra ID | `login.microsoftonline.com`, regional `*.login.microsoft.com`, `pas.windows.net` |
| Resource Manager (connect and disconnect only) | `management.azure.com` |
| Metadata and hybrid identity (private-link capable) | `*.his.arc.azure.com` |
| Extensions and machine configuration (private-link capable) | `*.guestconfiguration.azure.com` |
| Service tags | The list in Book 05 |
| Arc gateway (fewer endpoints) | Documented for the public cloud |

: Connected Machine agent endpoints in commercial Azure[^arc-network] {.striped .hover}

From the same page: allow the whole `AzureArcInfrastructure` tag, not one region's ranges, which lack the global components; allow the regional Entra endpoints even though the agent can fall back to the global one; and with a private link scope, the endpoints marked public must still be reachable.[^arc-network] The private link scope is what keeps the agent's own traffic off public networks; a proxy adds no security because the traffic is already encrypted ([Book 05](../b05-devices/09-servers-under-azure-arc.md#network)). Set a proxy with `azcmagent config set proxy.url`, because `azcmagent connect` has no proxy flag, and on SQL Server hosts mind the engine's separate path to Entra ID ([Book 06, R04](../b06-data-platform/r04-arc-deployment-and-managed-identity.md#network)). A private link scope is limited to 800 instances per resource group.[^arc-overview]

### 1.4 Read the coverage matrix and place every server

![The four places a server can go.](../../images/diagrams/guides/art/arc-track-four-homes.png){#fig-arc-track-four-homes fig-alt="Four Homes for a Server: Every server gets one. 1. Azure Arc runs it: Windows Server, most Linux. 2. Its own tool runs it: Mainframe, VMware host. Send us the results. 3. We only watch it: We cannot change it. 4. Put it behind a wall: And set an end date. No server is left off the list: If it has no home, that is a finding."}

The full matrix, with what Microsoft documents and what is the program's reading, is in the companion guide ([Which servers Arc covers](attribute-driven-migration.md#arc-coverage)) and at working level in [Book 05](../b05-devices/09-servers-under-azure-arc.md#which-servers-arc-reaches). The decisions it drives:

| Population | Arc coverage | Implementation decision |
|---|---|---|
| Windows Server 2016, 2019, 2022, 2025 (Desktop and Core) | Supported; 2016 gets new agent versions until February 2030 | Tier 1. Windows Server 2016's end of support is January 12, 2027: any host that remains is an exception under the workbook's recommended [server standard](../b00-orientation/01-why-modernize-now.md#the-workbooks-server-standard), enrolled in ESUs through Arc ([Book 05](../b05-devices/09-servers-under-azure-arc.md#extended-security-updates)) |
| Windows Server 2012 and 2012 R2 | Windows Server 2012 got its last new agent version, 1.69, in October 2026, serviced for 12 months after its release; 2012 R2 is still listed for new agent versions. ESUs for both ended October 13, 2026, and Arc support doesn't extend them | Tier 4: migrate, upgrade or isolate with a recorded risk acceptance. Arc still gives inventory, not patches |
| Linux: RHEL 7–10, Rocky and AlmaLinux 8–9, Oracle Linux 7–10, SLES 12 SP5 and 15, Ubuntu 18.04–26.04, Debian 11–13, Amazon Linux 2 and 2023, Azure Linux 3.0 | Supported. Several releases got their last new agent version, 1.69, in October 2026 (RHEL 7, Oracle Linux 7, Amazon Linux 2, Debian 11 and 12, SLES 12 SP5 and 15 SP3–SP6, Ubuntu 18.04 and 20.04); Azure Linux 3.0 gets none after February 2027; not tested on CIS-hardened systems | Tier 1, with a pilot on hardened builds. Releases past their agent end date go on a retirement date or to tier 2 under [Ansible](ansible-configuration-automation.md#linux-and-unix) |
| VMware vSphere VMs | Arc-enabled VMware vSphere through the resource bridge, then guest management (the agent) | Tier 1 for the guests; ESXi hosts are tier 2 under vCenter ([Ansible guide](ansible-configuration-automation.md#vmware)) |
| SCVMM-managed VMs | Retiring: no new onboardings from October 2026, service ends September 2029 | Onboard as Arc-enabled servers with the agent, not through SCVMM |
| AWS EC2 and Google Cloud VMs | Agent per VM, or the multicloud connector (AWS; Google Cloud in preview) | Connector in commercial Azure; the agent per VM otherwise. Instances also stay governed in their own cloud ([Ansible guide](ansible-configuration-automation.md#cloud-vms)) |
| Azure VMs | Not Arc; native resources | Same policies and tags, assigned at the same management group |
| AIX, Solaris, HP-UX, mainframe, network devices, sealed appliances | Not supported | Tiers 2–4 |

: Coverage decisions (Arc facts as of October 29, 2026, from the companion guide's sources) {.striped .hover}

The four tiers are the companion guide's ([What neither tool reaches](attribute-driven-migration.md#what-neither-tool-reaches)): 1, managed by Arc; 2, managed by the platform's own tool with an evidence feed to the CMDB; 3, discovered and monitored only; 4, segmented and isolated, or retired. Every server the CMDB lists gets a tier before onboarding starts, because a server in no tier is a CM-8 finding ([Book 05, Chapter 03](../b05-devices/03-where-device-and-server-data-lives.md#what-intune-and-arc-dont-reach-design-guidance)).

### 1.5 Commercial availability {#commercial-availability}

What Microsoft Learn states for each capability this track uses in commercial Azure, as of October 29, 2026. Check the product-by-region page for a region before relying on it.

| Capability | Commercial Azure | Source |
|---|---|---|
| Arc-enabled servers (the agent, `--cloud AzureCloud`) | Available | [^arc-network] |
| Private link scope | Available | [^arc-network] |
| Arc gateway | Documented for the public cloud | [^arc-network] |
| Automatic agent upgrade | Available on agent 1.67 and later | [^arc-autoupgrade] |
| Machine configuration | Available, with regional service endpoints | [^arc-mc-network] |
| Customizable security baselines and the built-in CIS baselines | Public preview, all public regions | [^arc-baselines] |
| Update Manager for Arc servers | The listed regions | [^arc-aum-regions] |
| Windows Server Management enabled by Azure Arc (the Software Assurance benefit) | Activation available | [^arc-wsm] |
| Defender for Servers | Supported on Arc-enabled servers | [^arc-dfs-support] |
| Entra ID sign-in (Windows Server 2025; Linux SSH) | Available | [Book 05](../b05-devices/09-servers-under-azure-arc.md#microsoft-entra-id-sign-in) |
| Extended Security Updates through Arc | Available, with an ESU-only endpoint subset | [^arc-network] |
| Arc-enabled VMware vSphere | Available; the VMware page defers to the product-by-region page for regions | [^arc-vmware-regions] |
| Arc-enabled SCVMM | Retiring | [Book 05](../b05-devices/09-servers-under-azure-arc.md#which-servers-arc-reaches) |
| Multicloud connector (AWS, Google Cloud) | Listed regions | [^arc-mcc] |
| SQL Server enabled by Azure Arc | Full feature set | [Book 06, R04](../b06-data-platform/r04-arc-deployment-and-managed-identity.md#the-right-azure-cloud) |

: Commercial Azure availability for this track (Microsoft Learn, October 29, 2026) {.striped .hover}

### 1.6 Assign the setup roles

Book 05 names the roles: Azure Connected Machine Onboarding for the onboarding identity only, Azure Connected Machine Resource Administrator for the server operations team, and the two Virtual Machine login roles for Entra sign-in, with the warning that any Contributor on an Arc resource is an indirect administrator of the server ([Chapter 09](../b05-devices/09-servers-under-azure-arc.md#roles)). Creating the onboarding service principal needs application registration rights, and assigning its role needs Owner or User Access Administrator on the scope ([same chapter](../b05-devices/09-servers-under-azure-arc.md#create-the-onboarding-service-principal)). Hold the last two through PIM and record the setup as a change. Who owns which role is mapped in [Book 05, Chapter 06](../b05-devices/06-who-owns-the-endpoint.md).

::: {.callout-tip}
## Validate: Gate 1
- **Network.** `azcmagent check --location <region>` (add `--extensions sql` on SQL Server hosts) passes from a representative server at every site ([Book 05](../b05-devices/09-servers-under-azure-arc.md#network)). File the output with the change.
- **Coverage.** **VK-ARC-04** runs against the CMDB export fixture before any server is connected. Every in-scope server is either planned for an Arc wave or assigned a tier 2–4 with its owner. The count it reports is the denominator every later gate closes against.
:::

## Step 2: The tag taxonomy and resource groups {#step-2-the-tag-taxonomy-and-resource-groups}

On this track the tags are the attributes. They're applied at connection with `azcmagent connect --tags`, read by Azure Policy, Update Manager's dynamic scoping, Resource Graph and cost reporting, and kept afterward by the CMDB reconciliation, with Azure Policy filling only derivable values ([companion guide](attribute-driven-migration.md#arc-track); [Book 05](../b05-devices/09-servers-under-azure-arc.md#resource-groups-and-tags)).

### 2.1 Which attributes become tags

Book 05 sets the program's taxonomy. This guide adds the CMDB column, which says where each value comes from, and two optional tags that tie the resource back to its record.

| Tag | Example | Source in the CMDB *(design guidance)* | What reads it |
|---|---|---|---|
| `Environment` | `Production` | The configuration item's environment | Policy assignment scope through resource groups and subscriptions; queries |
| `Workload` | `FileServices` | The business service the item supports | Inventory; cost |
| `Criticality` | `High` | The service's criticality rating | Patch schedule choice; alert severity |
| `Owner` | `infra-team` | The owning team (a team, never a person's name) | Ownership follow-up; access reviews |
| `CostCenter` | `CC1234` | The item's funding line | Cost reporting |
| `PatchGroup` | `Wave2` | The maintenance window assigned in change management | Update Manager dynamic scope |
| `ArcOnboardedDate` | `2026-10-20` | Written by the onboarding run, not the CMDB | Wave tracking |
| `CmdbId` *(optional, design guidance)* | `CI0012345` | The configuration item number | Maps to the `asset_id` that is the join key in Book 12's evidence contract; the CMDB is a projection of that identity ([Chapter 07](../b12-security-operations/07-patch-configuration-and-baselines.md#cm-8-is-the-precondition-for-si-2-at-scale)) |
| `ConfigOwner` *(optional, design guidance)* | `ArcMachineConfiguration` | The CMDB's `config_owner` ([Ansible guide](ansible-configuration-automation.md#one-owning-tool-per-setting)) | The two-tools check in [Step 7](#step-7-dangers-and-mitigations) |
| `PatchOwner` *(optional, design guidance)* | `UpdateManager` | The CMDB's patch owner: Update Manager, or the tool that already patches the fleet, such as Ansible ([Book 05, Chapter 09](../b05-devices/09-servers-under-azure-arc.md#azure-update-manager)) | Scoping: only `UpdateManager` servers get a scheduled patching configuration; the rest are assessed only |
| `ArcSQLServerExtensionDeployment` | `Disabled` | Set only where SQL Server must not be auto-connected | The Arc SQL Server auto-onboarding ([Book 05](../b05-devices/09-servers-under-azure-arc.md#resource-groups-and-tags)) |

: The tag taxonomy and its source {.striped .hover}

Values are coded, from controlled lists the CMDB owns, as on the HR track ([companion guide](attribute-driven-migration.md#stage-1-source-the-attributes)). A free-text value breaks every policy and schedule that matches on it.

### 2.2 One writer per tag

![Who writes a tag, and when.](../../images/diagrams/guides/art/arc-track-who-writes-the-tag.png){#fig-arc-track-who-writes-the-tag fig-alt="Who Writes the Tag? Three writers, in order. Step 1, The asset list: It decides what is true. Step 2, The first time: The connect step copies it. Step 3, After that: One job keeps it the same. Someone changes it by hand? The job puts it back, and tells you. The asset list is the CMDB."}

*(Design guidance.)* The CMDB is the source; the onboarding run is the first writer; a scheduled reconciliation is the only writer after that. The CMDB already owns the business facts for servers and imports the technical states from Arc and Defender rather than deciding them ([Book 05, Chapter 03](../b05-devices/03-where-device-and-server-data-lives.md#the-procurement-record-and-the-cmdb)). So:

- **Onboarding writes the tags** from the CMDB record on the same change that connects the server, which is why Ansible's CMDB-generated inventory suits it ([Ansible guide](ansible-configuration-automation.md#arc-onboarding-at-scale)).
- **Reconciliation keeps them.** A scheduled job, running as its own non-person identity with a tag-writing role on the Arc resource groups, compares each server's tags with its CMDB record and writes the CMDB value. Nobody edits a tag in the portal; a wrong tag is fixed in the CMDB.
- **Policy fills only what's derivable.** *Inherit a tag from the resource group if missing* (modify effect) copies a resource group's tag onto new or updated resources and, with a remediation task, existing ones; if the tag exists with a different value, it isn't changed.[^arc-tag-policies] Use it for values that truly belong to the group, such as `Environment` where groups are per environment. Don't use the "add or replace" variants for anything the CMDB owns, or Policy becomes a second writer.

### 2.3 Tags are non-security metadata

![Tags sort resources. They do not protect them.](../../images/diagrams/guides/art/arc-track-sticky-note.png){#fig-arc-track-sticky-note fig-alt="A Tag Is a Sticky Note, Not a Lock: Anyone who can edit the server can change it. Use tags to: Sort things. Who owns it; When to patch it; What it is for. Do not use tags to: Keep people out. Use roles for that; Never write a secret in one. But a wrong tag still hurts: Change 'patch group', and the server may never be patched."}

Treat every tag as descriptive, never as an access control:

- **Anyone with write access can change them.** Tag Contributor can tag a resource without any access to the resource itself, and Contributor on the resource can too.[^arc-tags] That's the population Book 05 already treats as indirect administrators.
- **They're plain text.** Don't put sensitive information in them ([Book 05](../b05-devices/09-servers-under-azure-arc.md#resource-groups-and-tags)).
- **They aren't a role-assignment scope.** Azure RBAC scopes are management groups, subscriptions, resource groups and resources, and lower levels inherit from higher ones;[^arc-rbac-scope] access follows the resource group, not the tag ([Step 6](#step-6-access)).
- **They aren't inherited.** Resources don't inherit tags from their resource group or subscription; only a tag policy copies them.[^arc-tags]

Tags do steer operations, though: a changed `PatchGroup` moves a server to another maintenance window or out of every schedule. That's why tag drift is a danger in [Step 7](#step-7-dangers-and-mitigations), not a cosmetic issue.

### 2.4 Assign the tag policies in evaluation mode first

The built-in *Require a tag on resources* and *Require a tag and its value on resources* use the deny effect.[^arc-tag-policies] Assign them at the platform management group with `enforcementMode` set to `DoNotEnforce`, which evaluates compliance without enforcing the effect or writing deny entries; Microsoft recommends that mode for testing a new assignment before enforcement.[^arc-enforcement] Switch to `Default` after the pilot wave shows no false positives, so later connects without the required tags fail at the source.

```powershell
# Illustrative. Require the PatchGroup tag on resources under the platform management group,
# evaluated but not enforced until the pilot wave proves it. 871b6d14-... is the built-in
# "Require a tag on resources" definition.
az policy assignment create `
    --name "require-tag-patchgroup" `
    --policy "871b6d14-10aa-478d-b590-94f262ecfa99" `
    --scope "/providers/Microsoft.Management/managementGroups/<platform-mg>" `
    --params '{\"tagName\": {\"value\": \"PatchGroup\"}}' `
    --enforcement-mode DoNotEnforce
```

::: {.callout-tip}
## Validate: Gate 2
- The taxonomy table is signed by the CMDB owner and the server platform owner, with one writer named per tag.
- Resource groups exist per owning team and environment, each with its owner recorded.
- **VK-ARC-01** runs with the taxonomy as its input against the pilot servers after Gate 3's first wave, and reports none missing a required tag. Before that, read the tag policies' compliance results in `DoNotEnforce` mode directly in Azure Policy to see what enforcement would deny; VK-ARC-01 reads the servers and the taxonomy, not policy results.
:::

## Step 3: Onboarding at scale {#step-3-onboarding-at-scale}

### 3.1 The onboarding identity

![The onboarding credential is short-lived.](../../images/diagrams/guides/art/arc-track-use-the-key-once.png){#fig-arc-track-use-the-key-once fig-alt="Use the Key Once: It only opens the front door. Step 1, Make a key: For one wave of servers. Step 2, Connect them: It can do nothing else. Step 3, Take the key away: The servers stay connected. Never leave it in a startup script: Anyone who reads the script has the key."}

The onboarding identity exists only to connect machines, and the credential is needed only while `azcmagent connect` runs; if it expires afterward, the server stays connected ([Book 05](../b05-devices/09-servers-under-azure-arc.md#create-the-onboarding-service-principal)). Choose by where the automation runs, as the [Ansible guide](ansible-configuration-automation.md#arc-onboarding-at-scale) does: the managed identity where it runs on an Azure VM or an Arc-enabled server, and the certificate service principal everywhere else:

1. **A service principal with a certificate**, holding *Azure Connected Machine Onboarding* on the target resource group and nothing else, created per wave and removed when the wave closes. Book 05 has the `az ad sp create-for-rbac --create-cert` command and the reasons: a certificate can be controlled with Conditional Access, and a stolen onboarding credential lets an attacker connect outside servers into the subscription ([same section](../b05-devices/09-servers-under-azure-arc.md#create-the-onboarding-service-principal)).
2. **A managed identity, where the automation runs on an Azure VM or an Arc-enabled server.** Microsoft's Ansible role recommends the control node's managed identity for production because it removes stored secrets; it has no Azure permissions until granted the same onboarding role ([Ansible guide](ansible-configuration-automation.md#arc-onboarding-at-scale)). The managed identity removes the secret, not the scope rule: grant it on the wave's resource group, and remove the grant when the wave closes.
3. **Interactive sign-in**, for a pilot of a handful of servers only.

Never a client secret in a startup script ([Book 05](../b05-devices/09-servers-under-azure-arc.md#protect-the-credential-in-the-deployment)). The onboarding service principal is a non-person identity like any other, with two human owners and a recorded expiry ([companion guide](attribute-driven-migration.md#service-principals-managed-identities-and-workload-identities)).

### 3.2 Pick the method per population

Microsoft's methods, and which tool fits which part of the estate, are tabled in [Book 05](../b05-devices/09-servers-under-azure-arc.md#choose-a-method). The workbook recommends a certificate-based service principal deployed through the tool the server team already runs ([same section](../b05-devices/09-servers-under-azure-arc.md#choose-a-method)). In practice *(design guidance)*:

| Population | Method | Notes |
|---|---|---|
| Windows Server under Configuration Manager | Script or custom task sequence | Collections scoped to the wave |
| Domain-joined Windows Server without Configuration Manager | Microsoft's Group Policy onboarding method | Encrypted configuration on a share; scope the GPO to the wave's OU, rotate the credential after the wave, disable the GPO once connected ([Book 05](../b05-devices/09-servers-under-azure-arc.md#protect-the-credential-in-the-deployment)) |
| Linux, and Windows where Ansible is the automation | Microsoft's `azure.azcollection.azure_arc` role, inventory generated from the CMDB | The [Ansible guide's Arc section](ansible-configuration-automation.md#arc-onboarding-at-scale) and its gated example `02_arc_onboarding.yml` |
| Any OS, scripted batches | `azcmagent connect --config`, keeping the credential off the command line | [Ansible guide](ansible-configuration-automation.md#arc-onboarding-at-scale) |
| VMware vSphere VMs | Arc-enabled VMware vSphere guest management at scale | Needs VMware Tools; the resource bridge comes first |
| AWS (and Google Cloud, in preview) | The multicloud connector | Or the agent per VM |
| SQL Server hosts | As above, then [Book 06, R04](../b06-data-platform/r04-arc-deployment-and-managed-identity.md#step-1-enroll-the-host) | Decide `ArcSQLServerExtensionDeployment` before the connect |

: Onboarding method by population {.striped .hover}

Whatever the method, the connect carries the full tag set from the CMDB, the resource group from the server's owning team, and the cloud from [1.1](#choose-the-azure-cloud). Settle resource names first: the name defaults to the host name and can't be changed without disconnecting ([Book 05](../b05-devices/09-servers-under-azure-arc.md#connect)). Agents in golden images are installed, never connected ([Book 05](../b05-devices/09-servers-under-azure-arc.md#images-and-cloning)). In commercial Azure, add `--enable-automatic-upgrade` to the connect on agent 1.67 or later if the program has chosen automatic upgrades ([Step 8](#step-8-operating-it)).[^arc-autoupgrade]

### 3.3 Run it in waves

Each wave follows Book 05's five steps: prepare, connect, attest and baseline, verify, close ([Chapter 09](../b05-devices/09-servers-under-azure-arc.md#onboarding)). The wave plan *(design guidance)*:

| Wave | Population | Why in this order |
|---|---|---|
| 0, pilot | 10 to 20 non-production servers per OS family, including one CIS-hardened Linux build and one SQL Server host | Proves the network, the tags, the policies in `DoNotEnforce`, the hardened-build behavior and the rollback |
| 1 | Non-production, all OS families | Turns tag enforcement on; first Update Manager schedules |
| 2 | Production servers of low criticality | Production change control, maintenance windows |
| 3 | Production, high criticality; sensitive servers with local agent lockdown | Extension allowlists and `incomingconnections.enabled false` decided per server class first ([Book 05](../b05-devices/09-servers-under-azure-arc.md#lock-down-what-the-agent-will-accept)) |
| 4 | Windows Server 2016 host expected to remain past January 12, 2027, connected and enrolled before that date | Exception: ESU enrollment, a signed risk acceptance and a retirement date in the same change ([Book 05](../b05-devices/09-servers-under-azure-arc.md#extended-security-updates)) |
| Other clouds and VMware | In parallel, by their own owners | Connector or bridge prerequisites |

: Onboarding waves {.striped .hover}

Three things happen on the same change as each connect: the license attestation for the Windows Server Management benefit where it applies ([Book 05](../b05-devices/09-servers-under-azure-arc.md#plan-cost-by-service-not-by-connection)), the day-one baseline from [Step 4](#step-4-policy-and-configuration), and the CMDB update that records the server as Arc-managed. The wave closes by deleting certificate files from the servers, removing the onboarding credential or its role grant, and disabling any onboarding GPO.

<!-- pair:begin fig-learn-arc-for-servers-successful-onboard (generated by scripts/portal_script_pairs.py from data/portal-script-pairs.yml) -->

::: {.panel-tabset group="portal-script"}

#### Portal

![After a wave, each server should show Connected in the Azure Arc Machines list. Image: Microsoft Learn, [Connect hybrid machines to Azure at scale](https://learn.microsoft.com/azure/azure-arc/servers/onboard-service-principal), CC BY 4.0.](../../images/learn/azure-arc-servers-onboard-service-principal/arc-for-servers-successful-onboard.png){#fig-learn-arc-for-servers-successful-onboard fig-alt="Screenshot showing a successful server connection in the Azure portal. The Azure Arc | Machines page with the toolbar Add/Create, Manage view, Refresh, Export to CSV, Open query and Assign tags, filters Subscription equals all and Resource group equals all, and the text Showing 1 to 12 of 12 records. The table columns are Name, Arc agent status, Resource group and Subscription. The row northserver3 has Arc agent status Connected, highlighted with a red box, resource group northrisk and subscription Arc enabled Infrastructure - Demo."}

#### Windows PowerShell 5.1

*Related script.* VK-ARC-02 reads the same agent status the Machines list shows and flags servers that are Disconnected or Expired.

```powershell
Import-Module ./powershell/ValidationKit/ValidationKit.psd1
$ctx = Get-VkRunContext -FixturePath .\tests\fixtures\fail -AsOf '2026-10-29T00:00:00Z' -Option @{ MinSupportedAgentVersion = '1.58' }
Invoke-VkArc02 -Context $ctx | Select-Object -ExpandProperty Details | Format-List Severity, Object, Issue
```

![What it prints, run on the kit's fixtures](captures/arc-track-implementation--fig-learn-arc-for-servers-successful-onboard.png){.lightbox fig-alt="Terminal window showing Import-Module ./powershell/ValidationKit/ValidationKit.psd1 and what it printed"}

Run from `examples/validation-kit` on the kit's own fixtures ([the same output as text](https://github.com/WhalerMike/modernization-workbook/blob/main/data/kit-captures/guides/arc-track-implementation--fig-learn-arc-for-servers-successful-onboard.txt)).

**Evidence this step supports:** NIST SP 800-53 Rev. 5 CM-4(2), CA-7; FedRAMP 20x KSIs KSI-CMT-LMC, KSI-CMT-VTD, KSI-MLA-EVC (step `R-SM-1` in [requirements.json](https://github.com/WhalerMike/modernization-workbook/blob/main/examples/drift-pipeline/deploy/requirements.json)).

:::

<!-- pair:end -->

**Rollback** follows Book 05's order: remove the extensions, then `azcmagent disconnect` with the Resource Administrator role (the onboarding role can't delete), then uninstall the agent ([Chapter 09](../b05-devices/09-servers-under-azure-arc.md#rollback)). Disconnecting deletes the machine's managed identity, so anything granted to it, such as Graph permissions or Key Vault access for SQL Server, must be granted again after a reconnect ([Book 06, R04](../b06-data-platform/r04-arc-deployment-and-managed-identity.md#rollback)). Test the rollback on the pilot wave.

::: {.callout-tip}
## Validate: Gate 3 (each wave)
- **VK-ARC-02** reports every server in the wave **Connected**, none disconnected or expired, and every agent on a version within Microsoft's one-year support window.
- **VK-ARC-01** reports no server in the wave missing a required tag, and every tag value is one the taxonomy allows. The kit checks the taxonomy only; no check compares tag values with the CMDB, so review that comparison in the reconciliation report ([2.2](#one-writer-per-tag)).
- **VK-ARC-04** shows the wave's servers moved from "not Arc-enabled" to Arc, and no server left without a tier.
- **VK-NPI-02** shows the wave's onboarding credential removed or expired; **VK-NPI-01** shows it had two owners while it existed; **VK-NPI-07** lists each new machine's system-assigned managed identity for the inventory.
- On SQL Server hosts, R04's managed-identity token test passes ([Step 2 of R04](../b06-data-platform/r04-arc-deployment-and-managed-identity.md#step-2-validate-the-managed-identity-token)).
- The rollback was exercised on the pilot wave and its record filed.
:::

## Step 4: Policy and configuration {#step-4-policy-and-configuration}

A connected server is addressable, not governed, until its baseline is attached and evaluated ([Book 05](../b05-devices/09-servers-under-azure-arc.md#the-day-one-baseline)). This step attaches it at scale, by scope rather than by OU.

### 4.1 The assignments

*(Design guidance.)* Assign at the platform management group so new subscriptions and resource groups inherit them, with exemptions only as dated records.

| Assignment | Effect | Scope |
|---|---|---|
| Machine configuration prerequisite initiative | Deploys what guest assignments need | Platform management group, first ([Book 05](../b05-devices/09-servers-under-azure-arc.md#azure-policy-and-machine-configuration)) |
| Windows and Linux security baselines ([4.2](#the-baselines)) | Audit | Platform management group |
| Agency CM-6 settings as custom machine configuration packages | Audit or `ApplyAndMonitor` | The resource groups whose servers machine configuration owns |
| Tag policies, including tag inheritance for derivable values ([2.2](#one-writer-per-tag)) | Deny, after `DoNotEnforce`; modify for derivable tags | Platform management group |
| *Configure periodic checking for missing system updates on azure Arc-enabled servers* | Modify | Platform management group ([Step 5](#step-5-update-manager-and-patch-evidence)) |
| Defender for Servers Plan 2 | DeployIfNotExists, or the plan set on the subscription | Each subscription holding Arc servers |
| *Configure Azure Arc-enabled Servers to enable automatic upgrades* | Enables the agent setting | Commercial Azure only, if chosen[^arc-autoupgrade] |

: Policy assignments for the Arc estate {.striped .hover}

### 4.2 The baselines {#the-baselines}

- **Microsoft's built-in Azure compute security baselines** for Windows and Linux are the starting point on Azure and Arc ([Book 05](../b05-devices/09-servers-under-azure-arc.md#azure-policy-and-machine-configuration); [Book 12, Chapter 07](../b12-security-operations/07-patch-configuration-and-baselines.md#the-baseline-lifecycle)).
- **CIS-aligned content is in preview.** The customizable security baselines, which let you enable, exclude or adjust rules and download the result as a JSON file for policy-as-code, are a public preview; they cover the official CIS Benchmarks for Linux and the Azure compute baselines for Windows and Linux, and they support all public regions.[^arc-baselines] CIS Benchmarks for Windows Server are a separate preview: Windows Server 2025 only, Level 1 member server and domain controller profiles, audit only, with 2022 and 2019 "coming soon."[^arc-cis-win] Microsoft also states the agent isn't tested on CIS-hardened systems ([companion guide](attribute-driven-migration.md#arc-coverage)), which is why the pilot includes a hardened build.
- **Agency CM-6 settings** are what the agency's configuration management plan requires beyond those, built as custom machine configuration packages and versioned in the governance repository, with their source (CIS Benchmark, STIG, the National Checklist Program or a vendor guide) recorded per setting ([Book 12, Chapter 07](../b12-security-operations/07-patch-configuration-and-baselines.md#the-baseline-lifecycle)).
- **STIGs are an agency choice.** A Moderate agency can choose a STIG as its baseline for a product, after tailoring and testing it. Where systems in the estate use different baselines, keep each as its own assignment. The [Ansible guide's baseline content section](ansible-configuration-automation.md#baseline-content) covers the CIS and agency CM-6 sources; Broadcom's STIG content is in the [Ansible guide's VMware section](ansible-configuration-automation.md#vmware).

Treat a preview baseline as an assessment aid, not as the CM-2 baseline of record, until it's generally available or the authorizing official accepts it *(design guidance)*.

![Upload the baseline JSON on the Parameters tab and keep the effect at AuditIfNotExists. Image: Microsoft Learn, [Deploy A Baseline Policy Assignment](https://learn.microsoft.com/azure/governance/machine-configuration/how-to/assign-security-baselines/deploy-a-baseline-policy-assignment), CC BY 4.0.](../../images/learn/how-to-assign-security-baselines-deploy-a-baseline-policy-assignment/baseline-settings-parameter-configuration.png){#fig-learn-baseline-settings-parameter-configuration fig-alt="Screenshot of Baseline Settings parameter configuration in the Azure portal. The breadcrumb reads Home > Policy | Machine Configuration > Modify settings, and the page is titled Assign policy. The tabs are Basics, Parameters (selected), Remediation, Non-compliance messages and Review + create. A search box reads Search by parameter name, and the checkbox Only show parameters that need input or review is checked. Three parameters are shown: Include Arc connected servers (required) set to false; Baseline Settings, an empty text box with a blue browse button; and Effect (required) set to AuditIfNotExists."}

### 4.3 Assignment types and remediation

Machine configuration has three assignment types, `Audit`, `ApplyAndMonitor` and `ApplyAndAutoCorrect`, and no "audit then remediate" mode; auto-correct repairs drift without recording that it happened ([Book 12, Chapter 07](../b12-security-operations/07-patch-configuration-and-baselines.md#azure-machine-configuration-and-the-drift-export)). The workbook recommends Book 12's rule: `Audit` or `ApplyAndMonitor` for every setting whose drift must be evidenced, `ApplyAndAutoCorrect` only for idempotent, low-risk settings, and the choice written in the baseline file. Remediation of `modify` and `deployIfNotExists` assignments on existing servers runs as a remediation task, which can be started even while the assignment is in `DoNotEnforce`.[^arc-enforcement] Treat noncompliance as a finding with an owner, not a failed deployment ([Book 05](../b05-devices/09-servers-under-azure-arc.md#azure-policy-and-machine-configuration)).

A server disconnected for more than 14 days loses its guest assignments locally and isn't reassigned ([Book 05](../b05-devices/09-servers-under-azure-arc.md#azure-policy-and-machine-configuration)), so the connection check in [Step 8](#step-8-operating-it) is part of the baseline's evidence.

### 4.4 Defender for Servers

Book 05 sets Plan 2 for the program's Moderate scope, explains why servers onboard through Arc rather than a direct Defender for Endpoint install, and records the security-settings-management limits ([Chapter 09](../b05-devices/09-servers-under-azure-arc.md#defender-for-servers)). On Arc-enabled servers, Defender's security misconfigurations assessment, endpoint protection assessment and missing OS patches assessment require Defender for Servers, and system updates and patches require Plan 2.[^arc-dfs-support]

::: {.callout-tip}
## Validate: Gate 4
- **VK-ARC-03** reports, per server, a compliance state for the baseline assignment: every connected server evaluated, none "not started" more than a day after its wave, and every noncompliant result assigned to an owner or covered by a dated exemption.
- The baseline JSON, its version and its source per setting are committed, and the assignment type per setting is recorded.
- Defender for Cloud shows each wave's servers covered by Plan 2.
:::

## Step 5: Update Manager and patch evidence {#step-5-update-manager-and-patch-evidence}

Update Manager assesses and deploys OS updates for Arc servers, supports maintenance windows, and groups machines by subscription, location, resource group or tags through dynamic scoping; its billing exemptions (ESUs through Arc, Defender for Servers Plan 2, Software Assurance or pay-as-you-go licensing) are in [Book 05](../b05-devices/09-servers-under-azure-arc.md#azure-update-manager). The steps:

![Update Manager uses the machine's own update source and writes results to Resource Graph. Image: Microsoft Learn, [Azure Update Manager Operations](https://learn.microsoft.com/azure/update-manager/workflow-update-manager), CC BY 4.0.](../../images/learn/azure-update-manager-workflow-update-manager/update-manager-overview.png){#fig-learn-update-manager-overview fig-alt="Diagram of the Update Manager workflow in two panels. Top panel, Azure/Microsoft: Azure Update Manager (a) triggers an operation on a virtual machine; (b) the VM Guest agent installs the Azure Update Manager VM extension; (c) the extension calls the Windows Update client or Linux package manager; (d) that client searches, downloads and installs updates from Windows Update, Microsoft Update, WSUS or a public or private Linux repository; (e) assessment and deployment compliance data goes to Azure Update Manager; and (f) it is stored in Azure Resource Graph. Bottom panel: the same flow for an Azure Arc-enabled server in an on-premises network or other cloud, connected over VPN, ExpressRoute or the public network through a firewall, where the Azure Arc connected machine agent installs the Update Manager VM extension, and the update sources are Windows Update, Microsoft Update, a public Linux repository, or a private Linux repository and WSUS on premises. A legend on the right explains steps a to f."}

1. **Turn on periodic assessment everywhere.** Assign *Configure periodic checking for missing system updates on azure Arc-enabled servers*, a modify policy that sets assessment every 24 hours and can be scoped by subscription, resource group, location or tag.[^arc-aum-policy] Run a remediation task for servers connected before the assignment.
2. **Schedule by `PatchGroup`.** One maintenance configuration per patch group, attached by a dynamic scope or the *Schedule recurring updates using Azure Update Manager* policy filtered on the tag.[^arc-aum-scheduled] The ring logic (test first, then broad, with deferrals) follows the agency's SI-2 parameter, as the workstation rings do ([Book 05, Chapter 10](../b05-devices/10-operating-and-evidencing-the-fleet.md#reporting-and-the-evidence-an-assessor-reads)).
3. **Check the region.** Update Manager supports Arc servers in the listed commercial regions ([availability](#commercial-availability)).[^arc-aum-regions]
4. **Export the results.** Update Manager stores pending updates in Resource Graph's `patchassessmentresources` table for 7 days and installation results in `patchinstallationresources` for 30 days.[^arc-aum-workflow] That's shorter than any assessment cycle, so a scheduled job exports both tables to the evidence store *(design guidance)*.
5. **Know what it sees.** Update Manager finds only what the machine's own update source offers: a Windows server pointed at WSUS reports WSUS's view, and a Linux server reports its configured repository.[^arc-aum-workflow] Record each server's update source with its patch group.

SI-2 applies to every layer the agency operates; for an on-premises or IaaS server that is the whole guest ([Book 12, Chapter 07](../b12-security-operations/07-patch-configuration-and-baselines.md#the-shared-responsibility-line-is-the-si-2-scoping-rule)).

<!-- pair:begin fig-learn-periodic-assessment-inline (generated by scripts/portal_script_pairs.py from data/portal-script-pairs.yml) -->

::: {.panel-tabset group="portal-script"}

#### Portal

![The Machines page shows which servers have periodic assessment on and which have no update data. Image: Microsoft Learn, [Assessment options in Update Manager](https://learn.microsoft.com/azure/update-manager/assessment-options), CC BY 4.0.](../../images/learn/azure-update-manager-assessment-options/periodic-assessment-inline.png){#fig-learn-periodic-assessment-inline fig-alt="Screenshot showing periodic assessment option. The Azure Update Manager | Machines page, with Machines selected in the left menu and highlighted. The toolbar has Edit columns, Refresh, Check for updates, One-time update, Schedule updates, Settings, Maintenance configurations, Export to CSV and Feedback. A banner says 7 out of 19 machines don't have update data and to enable periodic assessment using Azure Policy or Update settings, with an Enable now link. Filters for subscription, resource group, resource type, workloads, location, OS, update classifications, patch orchestration, periodic assessment, status and tags. Tiles read Total machines 19, No updates data 7, No pending updates 1, Pending updates 11, Pending reboot 1 and Unsupported 0. The table lists four machines with columns Name, Update status, Operating system, Resource type, Patch orchestration, Periodic assessment (highlighted), Associated schedules and Status: Test-123, an Azure virtual machine with no pending updates and periodic assessment No; Test-456, a Windows Arc-enabled server with 1 pending update and periodic assessment Yes; Test-abc-123, a Linux Arc-enabled server with no updates data and periodic assessment No; and Test-abc-456, a Linux Arc-enabled server with 66 pending updates and periodic assessment Yes."}

#### Windows PowerShell 5.1

*Related script.* VK-ARC-05 finds servers with no recent patch assessment data and servers no schedule covers; it doesn't read the periodic assessment setting itself.

```powershell
Import-Module ./powershell/ValidationKit/ValidationKit.psd1
$ctx = Get-VkRunContext -FixturePath .\tests\fixtures\fail -AsOf '2026-10-29T00:00:00Z'
Invoke-VkArc05 -Context $ctx | Select-Object -ExpandProperty Details | Format-List Severity, Object, Issue
```

![What it prints, run on the kit's fixtures](captures/arc-track-implementation--fig-learn-periodic-assessment-inline.png){.lightbox fig-alt="Terminal window showing Import-Module ./powershell/ValidationKit/ValidationKit.psd1 and what it printed"}

Run from `examples/validation-kit` on the kit's own fixtures ([the same output as text](https://github.com/WhalerMike/modernization-workbook/blob/main/data/kit-captures/guides/arc-track-implementation--fig-learn-periodic-assessment-inline.txt)).

**Evidence this step supports:** NIST SP 800-53 Rev. 5 CM-4(2), CA-7; FedRAMP 20x KSIs KSI-CMT-LMC, KSI-CMT-VTD, KSI-MLA-EVC (step `R-SM-1` in [requirements.json](https://github.com/WhalerMike/modernization-workbook/blob/main/examples/drift-pipeline/deploy/requirements.json)).

:::

<!-- pair:end -->

::: {.callout-tip}
## Validate: Gate 5
- **VK-ARC-05** reports every connected server within an Update Manager schedule's scope (none with an empty or unknown `PatchGroup`) and none without a patch assessment in the last *N* days, where *N* is the agency's parameter (two days is a reasonable start against a 24-hour cycle, *design guidance*).
- The export job has run at least once and the evidence store holds both tables.
:::

## Step 6: Access {#step-6-access}

### 6.1 Azure RBAC at scope

| Role | Holder | Scope *(design guidance)* | How held |
|---|---|---|---|
| Azure Connected Machine Onboarding | The wave's onboarding identity | The wave's resource group | Granted at wave start, removed at close |
| Azure Connected Machine Resource Administrator | The owning team's server operators | Their team's resource groups | PIM-eligible |
| Virtual Machine Administrator Login; Virtual Machine User Login | People who sign in with Entra ID | Resource group or higher, to stay under assignment limits ([Book 05](../b05-devices/09-servers-under-azure-arc.md#linux)) | PIM-eligible, through groups |
| Reader | Auditors, the CMDB reconciliation reader | Platform management group | Standing |
| A tag-writing role for the reconciliation identity | The CMDB reconciliation job | Arc resource groups | Standing, non-person identity with owners |
| Contributor, Owner | Nobody, on Arc scopes, beyond break-glass | — | — |

: Roles on the Arc estate {.striped .hover}

Contributor, Owner and Resource Administrator can push extensions that run as Local System or root, so they're effectively server administrator rights ([Book 05](../b05-devices/09-servers-under-azure-arc.md#roles)). Keep them off subscription scope, and remember that the resource group is the boundary: a team that shares a group with another team shares that power over its servers.

### 6.2 Entra sign-in where supported

Entra ID sign-in is available on Arc-enabled Windows Server 2025 with Desktop Experience (and Windows 11 24H2) through the `AADLoginForWindows` extension, which Entra-joins the server, and on supported Linux distributions through `AADSSHLoginForLinux`. Windows Server 2019 and 2022 aren't supported. Conditional Access isn't supported with the Entra join extension on Arc servers, so the control is RBAC on the login roles plus PIM ([Book 05](../b05-devices/09-servers-under-azure-arc.md#microsoft-entra-id-sign-in)). Because the Windows extension Entra-joins the machine, install it only on servers that won't stay domain-joined; that's a per-workload decision sequenced after the authentication work ([Book 05](../b05-devices/09-servers-under-azure-arc.md#what-arc-changes-and-what-it-doesnt)).

### 6.3 Why tag-based ABAC isn't the access model

Granting access by tag ("operators of `Workload=FileServices`") isn't supported for Arc. Azure ABAC conditions can currently be added only to role assignments with blob storage or queue storage data actions, and Microsoft documents no ABAC conditions for managing Arc-enabled servers ([companion guide](attribute-driven-migration.md#arc-track)).[^arc-abac] Access is therefore structural: the resource group per owning team is the attribute that access follows, and the tags stay descriptive ([2.3](#tags-are-non-security-metadata)). That's also safer: a tag that Tag Contributor can change would be a poor access boundary.

::: {.callout-tip}
## Validate: Gate 6
- **VK-ARC-06** lists role assignments on the Arc management group, subscriptions and resource groups: no Owner or Contributor outside break-glass, Resource Administrator and the login roles eligible rather than active, the onboarding role present only on a resource group with an open wave, and every assignee a group or a non-person identity with owners.
- On Windows Server 2025 servers with Entra sign-in, `dsregcmd /status` shows `AzureAdJoined : YES`, and a test member of the login group signs in ([Book 05](../b05-devices/09-servers-under-azure-arc.md#windows-server-2025)).
:::

## Step 7: Dangers and mitigations {#step-7-dangers-and-mitigations}

| Danger | How it fails | Mitigation | Validate |
|---|---|---|---|
| **Onboarding credential sprawl** | Each team creates its own onboarding service principal with a year-long secret and subscription scope; the secrets end up in scripts, GPO shares and wikis, and any one of them lets an attacker register outside servers into the subscription | One onboarding identity per wave, certificate or managed identity, scoped to the wave's resource group, removed at close ([Step 3](#step-3-onboarding-at-scale)); application management policies that block new password secrets ([companion guide](attribute-driven-migration.md#service-principals-managed-identities-and-workload-identities)); a private link scope so a stolen credential can't be used from outside ([Book 05](../b05-devices/09-servers-under-azure-arc.md#create-the-onboarding-service-principal)) | **VK-NPI-02**, **VK-NPI-03**, **VK-NPI-01**; **VK-ARC-06** for stray onboarding grants |
| **Tag drift** | Someone edits a tag in the portal; a server leaves its patch group or gets the wrong environment, and nothing in Azure flags it because the new value is valid | One writer, the CMDB reconciliation ([2.2](#one-writer-per-tag)); deny policies for required tags; Contributor and Tag Contributor kept off Arc scopes; the Activity log's tag writes reviewed ([Step 8](#step-8-operating-it)) | **VK-ARC-01**, which reports values the taxonomy doesn't allow as well as values missing (it doesn't compare with the CMDB, so the reconciliation report carries that check) |
| **Two tools on one setting** | Ansible, Configuration Manager or a leftover GPO sets a value that machine configuration also sets; under auto-correct the two flip it back and forth while both report success | One owning tool per setting as the CMDB's `config_owner` ([Ansible guide](ansible-configuration-automation.md#one-owning-tool-per-setting)), mirrored in the `ConfigOwner` tag; `ApplyAnd*` assignments only on resource groups whose servers machine configuration owns; computer-side GPO links disabled as servers move ([companion guide](attribute-driven-migration.md#arc-track)) | **VK-ARC-07**: servers whose `ConfigOwner` isn't machine configuration but that carry an `ApplyAndMonitor` or `ApplyAndAutoCorrect` assignment |
| **Silent baseline loss** | A server stays disconnected past 14 days and loses its guest assignments; compliance reports stop including it rather than reporting it noncompliant | Disconnection alerts and the Advisor 30-day recommendation ([Step 8](#step-8-operating-it)) | **VK-ARC-02** |
| **Wrong cloud** | Servers registered to a subscription outside the GCC-Moderate tenant's commercial Azure, so a needed feature or sign-in isn't there | The cloud decision recorded before Gate 1 ([1.1](#choose-the-azure-cloud)) | Gate 1 record |

: Dangers on the Arc track and their mitigations {.striped .hover}

## Step 8: Operating it {#step-8-operating-it}

### 8.1 Disconnected agents

The agent heartbeats every five minutes; a server shows **Disconnected** within 15 to 30 minutes and can become **Expired** after 45 days, after which it must be disconnected and reconnected ([Book 05](../b05-devices/09-servers-under-azure-arc.md#what-arc-changes-and-what-it-doesnt)). Operate it in three layers:

- **Alert.** A Resource Health alert on Azure Arc-enabled servers, with current status *Unavailable* and previous status *Available*, notifies on disconnection.[^arc-connectivity]
- **Escalate.** Azure Advisor raises a recommendation for a server disconnected 30 to 44 days, warning that its managed identity credential may expire. The fix is `azcmagent show`, `azcmagent check`, the network and proxy checks, and `azcmagent logs --full` if that fails.[^arc-advisor]
- **Close.** A server disconnected because it was retired is disconnected in Azure and closed in the CMDB the same week, so it doesn't count twice *(design guidance)*.

### 8.2 Agent upgrades

Microsoft supports only Connected Machine agent versions released within the last year; version 1.69 is the October 2026 release.[^arc-release-notes] In commercial Azure, automatic agent upgrade (agent 1.67 or later, PowerShell execution policy RemoteSigned on Windows, cron on Linux) can be enabled at connect, per server or by policy, and blocked locally on a server with `azcmagent config set automaticupgrade.blocklocally true`.[^arc-autoupgrade] Microsoft's agent overview still labels automatic upgrade a preview, while its own page carries no preview notice; treat it as preview until the two agree.[^arc-agent-overview] Where the program doesn't choose it, agent upgrades go through the deployment tool on the same rings as patches *(design guidance)*.

### 8.3 Resource Graph inventory

Resource Graph is where the estate is counted. Microsoft publishes sample queries for the `microsoft.hybridcompute/machines` type, including one that lists servers not on the latest agent and excludes expired ones by `properties.status`.[^arc-arg-samples] The checks are read-only queries of the same shape:

```kusto
// Illustrative, read-only. Arc servers with their status, agent version and the tags
// the taxonomy requires; VK-ARC-01 and VK-ARC-02 read the same columns.
resources
| where type =~ 'microsoft.hybridcompute/machines'
| extend status = tostring(properties.status),
         agentVersion = tostring(properties.agentVersion),
         owner = tostring(tags['Owner']),
         patchGroup = tostring(tags['PatchGroup']),
         cmdbId = tostring(tags['CmdbId'])
| project name, resourceGroup, subscriptionId, status, agentVersion, owner, patchGroup, cmdbId
| order by status asc, name asc
```

The `agentVersion` property name is taken from Microsoft's Arc Jumpstart inventory example rather than a Learn page; check it against the kit's fixtures. **VK-ARC-04** joins the CMDB export (`cmdb.csv`) to the Arc machines on short host name, matching the CMDB `Name` column to the machine name, and the correlation keys between Arc, Entra ID and Defender are in [Book 05, Chapter 03](../b05-devices/03-where-device-and-server-data-lives.md#how-the-records-correlate).

### 8.4 Evidence

The control wording is from SP 800-53 Rev. 5 as [Book 05, Chapter 10](../b05-devices/10-operating-and-evidencing-the-fleet.md#reporting-and-the-evidence-an-assessor-reads) quotes it. The mapping is the program's: the architecture contributes evidence, and the assessor decides ([companion guide](attribute-driven-migration.md#federal-requirements)).

| Control | Evidence the Arc track hands over | Produced by |
|---|---|---|
| CM-2 Baseline Configuration | The baseline JSON and custom packages, versioned with review history; the assignment list exported from Azure Policy | Governance repository; Policy export |
| CM-6 Configuration Settings | Per-server, per-setting machine configuration results; exemptions with approvals and expiries; the assignment type per setting | **VK-ARC-03**; Resource Graph `guestconfigurationresources` ([Book 12](../b12-security-operations/07-patch-configuration-and-baselines.md#azure-machine-configuration-and-the-drift-export)) |
| CM-8 System Component Inventory | Arc inventory reconciled with the CMDB and the tiers, with findings and their closure; tag completeness | **VK-ARC-04**, **VK-ARC-01**, **VK-ARC-02** |
| SI-2 Flaw Remediation | Periodic assessment coverage, schedules per patch group, installation results exported past Resource Graph's 7- and 30-day windows, ESU coverage | **VK-ARC-05**; the export job |
| AU-2, AU-6, AU-12 | The Activity log for every Arc resource, policy and role change, routed out of Azure | Diagnostic settings to the SIEM ([Book 12, Appendix A](../b12-security-operations/appendix-a-requirements-mapping.md#audit-and-accountability-au)) |
| AC-6, AC-6(5) (supporting) | Role assignments at Arc scopes; PIM activations | **VK-ARC-06** |

: Evidence for the Arc track {.striped .hover}

On AU: the Activity log records control-plane operations, keeps them for 90 days, and is the only record of who created a resource, so Microsoft says to export it to keep it longer.[^arc-activity-log] Route it from each subscription before the pilot wave, so every connect and tag change is on record *(design guidance)*. The FedRAMP 20x indicators the same evidence supports are mapped for the fleet in [Book 05, Chapter 10](../b05-devices/10-operating-and-evidencing-the-fleet.md#fedramp-20x-key-security-indicators).

::: {.callout-tip}
## Validate: Gate 8 (standing)
All `VK-ARC-*` checks scheduled on the continuous monitoring cadence, with results filed: **VK-ARC-01** and **VK-ARC-02** daily, **VK-ARC-03** and **VK-ARC-05** weekly, **VK-ARC-04** with the CMDB's weekly reconciliation, **VK-ARC-06** and **VK-ARC-07** monthly *(design guidance)*. The Activity log export is confirmed in the SIEM, and the Resource Graph exports are present for the period.
:::

**Evidence checklist**

- [ ] **Configuration:** the signed tag taxonomy; the policy assignment export with each assignment's `enforcementMode`; the baseline JSON and custom packages with their commits; the Update Manager maintenance configurations; the role assignments at Arc scopes ([8.4](#step-8-operating-it))
- [ ] **Operational:** the scheduled `VK-ARC-*` results; the Activity log in the SIEM; the `patchassessmentresources` and `patchinstallationresources` exports; disconnection alerts and Advisor recommendations, kept past their 7-, 30- and 90-day windows
- [ ] **Test:** each wave's Gate 3 record, the pilot wave's rollback exercise, and the SQL Server hosts' managed-identity token test, with date and tester
- [ ] **Exception:** dated policy exemptions with approver and expiry; Windows Server 2016 risk acceptances with retirement dates (wave 4); break-glass role holders on Arc scopes
- [ ] **Assessor-ready artifact:** the period's evidence package for CM-2, CM-6, CM-8, SI-2 and AU, traceable to the four above ([Book 05, Chapter 10](../b05-devices/10-operating-and-evidencing-the-fleet.md#reporting-and-the-evidence-an-assessor-reads))

## Control states, change safety and assessment mapping {#arc-control-states}

The workbook's conventions for implementation procedures are in [Book 00, Appendix D](../b00-orientation/appendix-d-control-states-and-evidence.md); this section applies them to the Arc track.

**Control states.** <!-- Book 00, Appendix D: Designed, Configured, Enforced, Evidenced, Operated -->

| State | This page | Evidence |
|---|---|---|
| Designed | [Step 1](#step-1-prerequisites) (cloud, layout, coverage matrix) and [Step 2](#step-2-the-tag-taxonomy-and-resource-groups) (taxonomy, one writer per tag) | The cloud decision record; the signed taxonomy; the coverage matrix |
| Configured | [Steps 3 to 6](#step-3-onboarding-at-scale): servers connected, baselines assigned in `Audit`, tag policies in `DoNotEnforce`, schedules and roles set | Policy assignment export; baseline JSON with its commit; role assignments |
| Enforced | Tag policies switched to `Default` after the pilot ([2.4](#assign-the-tag-policies-in-evaluation-mode-first)); `ApplyAndMonitor` or `ApplyAndAutoCorrect` where machine configuration owns the setting ([4.3](#assignment-types-and-remediation)); patch schedules running ([Step 5](#step-5-update-manager-and-patch-evidence)) | `enforcementMode` `Default` in the export; assignment type per setting; the exemption register |
| Evidenced | Each gate's **Validate** step | `VK-ARC-*` results, the rollback exercise record and the token test, each dated |
| Operated | [Step 8](#step-8-operating-it) | The check schedule, disconnection alerts, the agent upgrade rings, the Activity log and Resource Graph exports |

A finding this page addresses is ready for closure when every applicable state has evidence; the authorizing official or assessor decides.

**How-template coverage.** Where the guide carries each part of the [How-section template](../b00-orientation/appendix-d-control-states-and-evidence.md#how-section-template):

| Subsection | Where |
|---|---|
| Prerequisites | [Step 1](#step-1-prerequisites), with [commercial availability](#commercial-availability) |
| Pilot | Wave 0 in [3.3](#run-it-in-waves) |
| Report-only or audit phase | Tag policies in `DoNotEnforce` ([2.4](#assign-the-tag-policies-in-evaluation-mode-first)); baselines in `Audit` ([4.1](#the-assignments)); preview baselines kept as an assessment aid ([4.2](#the-baselines)) |
| Enforcement | Waves 1 to 4 in [3.3](#run-it-in-waves); the switch to `Default` after the pilot wave |
| Rollback | [3.3](#run-it-in-waves) (extensions, disconnect, uninstall); for a policy, set `enforcementMode` back to `DoNotEnforce`[^arc-enforcement] |
| Exclusions | Dated policy exemptions ([4.1](#the-assignments)); servers outside Arc by tier ([1.4](#read-the-coverage-matrix-and-place-every-server)); break-glass on Arc scopes ([Step 6](#step-6-access)). Emergency access accounts: not applicable to sign-in here, because no step blocks an Entra sign-in; Conditional Access isn't supported with the Entra join extension on Arc servers ([6.2](#entra-sign-in-where-supported)) |
| Telemetry | [8.1](#disconnected-agents) and [8.3](#resource-graph-inventory); the Activity log ([8.4](#step-8-operating-it)) |
| Evidence | [8.4](#step-8-operating-it) and the evidence checklist above |
| Day-two ownership | [Step 8](#step-8-operating-it): the server platform owner runs the checks; the CMDB owner owns the reconciliation ([2.2](#one-writer-per-tag)) |

: How-section template, mapped to the Arc track {.striped .hover}

**Change safety**

| Ring | Scope | Exit criteria |
|---|---|---|
| 0 | Wave 0: 10 to 20 non-production servers per OS family, one hardened build and one SQL Server host | Gate 3 passes; tag policies show no false positives in `DoNotEnforce`; rollback exercised |
| 1 | Wave 1: non-production, all OS families | Tag policies in `Default` with no blocked legitimate connect; first schedules ran |
| 2 | Wave 2: low-criticality production | Gate 3 and Gate 4 pass under production change control |
| 3 | Wave 3: high-criticality and sensitive production | Extension allowlists and local lockdown decided per server class; Gate 3 to Gate 5 pass |

- **Emergency access:** not applicable to Entra sign-in (no step blocks one). The break-glass holders of Owner or Contributor on Arc scopes ([6.1](#azure-rbac-at-scope)) are the way back for a policy or role change, and are tested before wave 1 *(design guidance)*.
- **Change window:** each wave and each switch of a policy to `Default` is its own change record, in the owning team's maintenance window, with the server platform owner on hand *(design guidance)*.
- **Backout triggers:** set before the change, for example a legitimate connect denied by a tag policy, a service failure on a hardened build after a baseline assignment, or servers disconnected in the wave *(the workbook's recommendation, [WD-150](../../about/decision-register.md#wd-150), so each change has a way back when something fails)*.
- **Post-change validation:** the gate's **Validate** step for the wave, run after each ring.

::: {.callout-note appearance="simple"}
## Assessment mapping
- **Microsoft Zero Trust pillar:** Infrastructure
- **CISA ZTMM pillar:** Devices (servers as assets), with Applications and Workloads for the workloads they host
- **Depends on:** Identity (the onboarding identity as a non-person identity, [Non-Person Identity guide](non-person-identity-implementation.md); PIM-eligible roles, [Privileged Access guide](privileged-access-implementation.md)); SecOps (the Activity log and Defender for Servers in [Book 12](../b12-security-operations/index.md)); the CMDB as the inventory of record ([Book 05, Chapter 03](../b05-devices/03-where-device-and-server-data-lives.md))
- **Attack chain interrupted:** Initial Access (servers unpatched or unknown to the inventory); Persistence and Defense Evasion (configuration drift away from the baseline); Privilege Escalation (standing rights to push extensions that run as Local System)
:::

::: {.callout-tip}
## Back to the books
[Book 05, Chapter 09 — Servers Under Azure Arc](../b05-devices/09-servers-under-azure-arc.md) · [Book 05, Chapter 03 — Where Device and Server Data Lives](../b05-devices/03-where-device-and-server-data-lives.md) · [Book 05, Chapter 10 — Operating and Evidencing the Fleet](../b05-devices/10-operating-and-evidencing-the-fleet.md) · [Book 06, Runbook R04 — Arc Deployment & the Managed Identity](../b06-data-platform/r04-arc-deployment-and-managed-identity.md) · [Book 12, Chapter 07 — Patch, Configuration and Hardening Baselines](../b12-security-operations/07-patch-configuration-and-baselines.md) · [Attribute-Driven Migration: the Arc track](attribute-driven-migration.md#arc-track) · [Ansible for Configuration Automation](ansible-configuration-automation.md#arc-onboarding-at-scale)
:::

<!-- revisions:start: generated by scripts/generate_revisions.py from data/editions.yml; edit those, not this section -->

## Version and revision history {#version-history}

**Version 2.5**, in [edition 2026.12.4](../../about/archive.md#edition-2026-12-4) (December 10, 2026). Every edition is kept on the [Archive](../../about/archive.md) page; every change between editions is in the [commit history](https://github.com/WhalerMike/modernization-workbook/commits/main/docs/books/guides/arc-track-implementation.md).

| Version | Edition | Date | Changes |
|---|---|---|---|
| 2.5 | [2026.12.4](../../about/archive.md#edition-2026-12-4) | 2026-12-10 | Record edition 2026.12.3: ZTA and Book 11 decks re-recorded, zta-results -Detail ([#1004](https://github.com/WhalerMike/modernization-workbook/pull/1004)) |
| 2.4 | [2026.12.3](../../about/archive.md#edition-2026-12-3) | 2026-12-10 | Record edition 2026.12.2: the 8 re-recorded decks ([#988](https://github.com/WhalerMike/modernization-workbook/pull/988)) |
| 2.3 | [2026.12.2](../../about/archive.md#edition-2026-12-2) | 2026-12-06 | Record edition 2026.12.1: every deck with a video, and the narration audio on a companion Release ([#986](https://github.com/WhalerMike/modernization-workbook/pull/986)) |
| 2.2 | [2026.12.1](../../about/archive.md#edition-2026-12-1) | 2026-12-06 | Record edition 2026.12: 42 re-recorded decks, every published deck and the Word editions ([#983](https://github.com/WhalerMike/modernization-workbook/pull/983)) |
| 2.1 | [2026.12](../../about/archive.md#edition-2026-12) | 2026-12-05 | Record Release 2.0 (edition 2026.11.5, the baseline) ([#494](https://github.com/WhalerMike/modernization-workbook/pull/494)); Source watch follow-ups: IR 8547 final dates, Arc agent end dates, Ansible doc links ([#511](https://github.com/WhalerMike/modernization-workbook/pull/511)); Approve 43 gated pages (Nov 9, after the held items and Source watch) ([#514](https://github.com/WhalerMike/modernization-workbook/pull/514)); ZTA closure, Phase 4: implementation guides carry control states, change safety and evidence ([#571](https://github.com/WhalerMike/modernization-workbook/pull/571)); Decisions of November 11, 2026: record and apply ([#584](https://github.com/WhalerMike/modernization-workbook/pull/584)); GCC Moderate only: remove GCC High and DoD (guides-training) ([#617](https://github.com/WhalerMike/modernization-workbook/pull/617)); Commercial Azure and PIV only: remove Azure Government and CAC (rest) ([#625](https://github.com/WhalerMike/modernization-workbook/pull/625)); Approve all waiting pages (Nov 18) and the accepted decisions ([#653](https://github.com/WhalerMike/modernization-workbook/pull/653)); and 9 more ([all changes](https://github.com/WhalerMike/modernization-workbook/compare/edition-2026.11.5...edition-2026.12)) |
| 2.0 | [2026.11.5](../../about/archive.md#edition-2026-11-5) | 2026-11-08 | Release 2.0, the baseline: checked against every other book; Draft becomes Baseline; Edition 2026.11.4: record the edition and point deck links at it ([#362](https://github.com/WhalerMike/modernization-workbook/pull/362)); Guides A: fix confirmed crosswalk errors (book count, PS-7 row, Chapter 03 absorbed findings, slots 4-6, VK-ARC-01 and 04 descriptions) ([#411](https://github.com/WhalerMike/modernization-workbook/pull/411)); Guides A: fix 14 inconsistency findings ([#441](https://github.com/WhalerMike/modernization-workbook/pull/441)); Approve 116 gated pages (Nov 7); fix RMF map stale-review test ([#457](https://github.com/WhalerMike/modernization-workbook/pull/457)); Release 2.0: Draft becomes Baseline ([#491](https://github.com/WhalerMike/modernization-workbook/pull/491)) |
| 1.4 | [2026.11.4](../../about/archive.md#edition-2026-11-4) | 2026-11-05 | Deck and audio links point at edition 2026.11.4 |
| 1.3 | [2026.11.3](../../about/archive.md#edition-2026-11-3) | 2026-11-05 | Review gate: Mike's approval of the 15 implementation guides gated on November 3 ([#348](https://github.com/WhalerMike/modernization-workbook/pull/348)); Windows Server standard across the books, guide, Arc policy and endpoint plan ([#353](https://github.com/WhalerMike/modernization-workbook/pull/353)); Approve the Arc track guide on Mike's word ([#358](https://github.com/WhalerMike/modernization-workbook/pull/358)) |
| 1.2 | [2026.11.1](../../about/archive.md#edition-2026-11-1) | 2026-11-01 | Edition 2026.11: record the edition, and publish the four gate-level decks and videos ([#282](https://github.com/WhalerMike/modernization-workbook/pull/282)) |
| 1.1 | [2026.11](../../about/archive.md#edition-2026-11) | 2026-11-01 | Move the decks and narration audio out of git, onto edition 2026.10 ([#260](https://github.com/WhalerMike/modernization-workbook/pull/260)) |
| 1.0 | [2026.10](../../about/archive.md#edition-2026-10) | 2026-10-31 | First edition (3 merged changes since the guide began) |

: Versions of this guide, newest first {.striped .hover}

<!-- revisions:end -->

[^arc-cloud-native]: Microsoft Learn, "Cloud-native server management with Azure Arc-enabled servers" (connected machines are organized by management group, subscription and resource group and governed like Azure VMs), <https://learn.microsoft.com/azure/azure-arc/servers/cloud-native/overview> (accessed Oct 29, 2026).
[^arc-aum-assess]: Microsoft Learn, "Assessment options in Update Manager," Periodic assessment (the Arc server's subscription must be registered to `Microsoft.Compute`), <https://learn.microsoft.com/azure/update-manager/assessment-options> (accessed Oct 29, 2026).
[^arc-network]: Microsoft Learn, "Connected Machine agent network requirements," Service tags, URLs (Azure cloud tab, private-link column), the Arc gateway tip for the Azure public cloud, and "Subset of endpoints for ESU only," <https://learn.microsoft.com/azure/azure-arc/servers/network-requirements> (accessed Oct 29, 2026).
[^arc-overview]: Microsoft Learn, "What is Azure Arc-enabled servers?," Service limits (the 800-instance per resource group limit applies to the Azure Arc Private Link Scope resource type), <https://learn.microsoft.com/azure/azure-arc/servers/overview> (accessed Oct 29, 2026).
[^arc-autoupgrade]: Microsoft Learn, "Automatically upgrade the Azure Connected Machine agent" (available on Azure public cloud; agent 1.67 or later; RemoteSigned execution policy on Windows; cron on Linux; `--enable-automatic-upgrade`; the *Configure Azure Arc-enabled Servers to enable automatic upgrades* policy; `automaticupgrade.blocklocally`), <https://learn.microsoft.com/azure/azure-arc/servers/automatic-agent-upgrade> (accessed Oct 29, 2026).
[^arc-mc-network]: Microsoft Learn, "Azure Machine Configuration network requirements" (regional service endpoints), <https://learn.microsoft.com/azure/governance/machine-configuration/overview/03-network-requirements> (accessed Oct 29, 2026).
[^arc-baselines]: Microsoft Learn, "Security Baselines Overview" (customizable audit baselines; CIS Linux Benchmarks and the Azure compute security baselines; JSON export; all public Azure regions), <https://learn.microsoft.com/azure/governance/machine-configuration/how-to/assign-security-baselines/overview-page>; and "Deploy a Security Baseline Policy Assignment" (*[Preview] Official CIS Security Benchmarks for Linux Workloads*), <https://learn.microsoft.com/azure/governance/machine-configuration/how-to/assign-security-baselines/deploy-a-baseline-policy-assignment> (both accessed Oct 29, 2026).
[^arc-cis-win]: Microsoft Learn, "CIS Security Benchmarks for Windows Server (Preview)," Supported benchmarks and versions (Windows Server 2025, benchmark 1.0.0, L1 Member Server and L1 Domain Controller, audit only; 2022 and 2019 coming soon), <https://learn.microsoft.com/azure/osconfig/overview-cis-benchmarks-windows-server> (accessed Oct 29, 2026).
[^arc-aum-regions]: Microsoft Learn, "Supported regions for Azure Update Manager" (Azure public cloud regions for Azure VMs and Arc-enabled servers), <https://learn.microsoft.com/azure/update-manager/supported-regions> (accessed Oct 29, 2026).
[^arc-wsm]: Microsoft Learn, "Windows Server Management enabled by Azure Arc," Requirements (activation in the public regions with Arc-enabled servers availability), <https://learn.microsoft.com/azure/azure-arc/servers/windows-server-management-overview> (accessed Oct 29, 2026).
[^arc-vmware-regions]: Microsoft Learn, "What is Azure Arc-enabled VMware vSphere?," Supported regions (refers to Azure Products by Region), <https://learn.microsoft.com/azure/azure-arc/vmware-vsphere/overview> (accessed Oct 29, 2026).
[^arc-mcc]: Microsoft Learn, "What is Multicloud connector enabled by Azure Arc?," Supported regions (the listed public Azure regions), <https://learn.microsoft.com/azure/azure-arc/multicloud-connector/overview> (accessed Oct 29, 2026).
[^arc-tag-policies]: Microsoft Learn, "Assign policy definitions for tag compliance" (*Inherit a tag from the resource group if missing*, modify, leaves a different existing value unchanged; *Require a tag on resources* and *Require a tag and its value on resources*, deny; remediation tasks for existing resources), <https://learn.microsoft.com/azure/azure-resource-manager/management/tag-policies> (accessed Oct 29, 2026).
[^arc-tags]: Microsoft Learn, "Use tags to organize your Azure resources and management hierarchy," Required access (Tag Contributor can tag any resource without access to the resource; Contributor can tag) and Inherit tags (resources don't inherit tags from resource groups or subscriptions), <https://learn.microsoft.com/azure/azure-resource-manager/management/tag-resources> (accessed Oct 29, 2026).
[^arc-enforcement]: Microsoft Learn, "Azure Policy assignment structure," Enforcement mode (`DoNotEnforce` evaluates without enforcing the effect or writing Activity log entries; recommended for testing a new assignment; remediation tasks can start for deployIfNotExists policies in `DoNotEnforce`), <https://learn.microsoft.com/azure/governance/policy/concepts/assignment-structure> (accessed Oct 29, 2026).
[^arc-dfs-support]: Microsoft Learn, "Defender for Servers support," Windows machine support and Linux machine support (Azure Arc-enabled columns: security misconfigurations, endpoint protection and missing OS patches assessments require Defender for Servers; system updates and patches require Plan 2), <https://learn.microsoft.com/azure/defender-for-cloud/support-matrix-defender-for-servers> (accessed Oct 29, 2026).
[^arc-aum-policy]: Microsoft Learn, "Azure Policy built-in policy definitions," Azure Update Manager (*Configure periodic checking for missing system updates on azure Arc-enabled servers*: every 24 hours, scope by subscription, resource group, location or tag, modify), <https://learn.microsoft.com/azure/governance/policy/samples/built-in-policies> (accessed Oct 29, 2026).
[^arc-aum-scheduled]: Microsoft Learn, "Tutorial: Enable periodic assessment and scheduled patching on Azure VMs by using a policy" (applies to Arc-enabled servers; *Schedule recurring updates using Azure Update Manager* with tag and tag-operator parameters), <https://learn.microsoft.com/azure/update-manager/tutorial-assessment-deployment-using-policy>; and "Azure Update Manager frequently asked questions," Fundamentals (dynamic scoping by subscription, location, resource group and tags), <https://learn.microsoft.com/azure/update-manager/update-manager-faq> (both accessed Oct 29, 2026).
[^arc-aum-workflow]: Microsoft Learn, "How Update Manager works," Update process (reports what the configured update source offers, including WSUS and local Linux repositories) and Update-related data stored in Azure Resource Graph (`patchassessmentresources` 7 days; `patchinstallationresources` 30 days), <https://learn.microsoft.com/azure/update-manager/workflow-update-manager> (accessed Oct 29, 2026).
[^arc-rbac-scope]: Microsoft Learn, "Understand scope for Azure RBAC," Scope levels (four levels: management group, subscription, resource group and resource; lower levels inherit role permissions from higher levels), <https://learn.microsoft.com/azure/role-based-access-control/scope-overview> (accessed Oct 29, 2026).
[^arc-abac]: Microsoft Learn, "What is Azure attribute-based access control (Azure ABAC)?," Where can conditions be added? (role assignments with blob storage or queue storage data actions), <https://learn.microsoft.com/azure/role-based-access-control/conditions-overview> (accessed Oct 29, 2026).
[^arc-connectivity]: Microsoft Learn, "Troubleshoot Azure Arc-enabled servers in disconnected scenarios," Disconnected server alerts (Resource Health alert: resource type Azure Arc-enabled servers, current status Unavailable, previous status Available), <https://learn.microsoft.com/azure/azure-arc/servers/troubleshoot-connectivity> (accessed Oct 29, 2026).
[^arc-advisor]: Microsoft Learn, "Resolve Azure Advisor recommendations for Azure Arc-enabled servers," Restore connectivity for 30+ day disconnected Arc-enabled server (30 through 44 days; managed identity credential may expire; `azcmagent show`, `azcmagent check`, `azcmagent logs --full`), <https://learn.microsoft.com/azure/azure-arc/servers/resolve-azure-advisor-recommendations> (accessed Oct 29, 2026).
[^arc-release-notes]: Microsoft Learn, "What's new with Azure Connected Machine agent" (only versions released within the last year are officially supported; version 1.69, October 2026), <https://learn.microsoft.com/azure/azure-arc/servers/agent-release-notes> (accessed Oct 29, 2026).
[^arc-agent-overview]: Microsoft Learn, "Overview of Azure Connected Machine agent" (the one-year support warning links "enable automatic agent upgrades (preview)"), <https://learn.microsoft.com/azure/azure-arc/servers/agent-overview> (accessed Oct 29, 2026).
[^arc-arg-samples]: Microsoft Learn, "Azure Resource Graph sample queries for Azure Arc-enabled servers" (queries on `microsoft.hybridcompute/machines`; the outdated-agent query excludes `properties.status` Expired; Azure portal links), <https://learn.microsoft.com/azure/azure-arc/servers/resource-graph-samples> (accessed Oct 29, 2026).
[^arc-activity-log]: Microsoft Learn, "Activity log in Azure Monitor" (control-plane operations; 90-day retention; the only place that stores a resource's creator; export through a diagnostic setting to a Log Analytics workspace, storage or Event Hubs), <https://learn.microsoft.com/azure/azure-monitor/fundamentals/activity-log> (accessed Oct 29, 2026).
