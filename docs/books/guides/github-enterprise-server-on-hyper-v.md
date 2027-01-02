---
title: "GitHub Enterprise Server on Hyper-V: An Implementation Guide"
description: "An implementation guide for the case where the requirement is GitHub, on premises (WD-186): GitHub Enterprise Server as a Hyper-V virtual machine on a Windows Server 2022 host, signed into through Microsoft Entra ID, with GitHub Actions storing its data in an object store inside the boundary and Windows self-hosted runners on their own servers under gMSAs. The access request, the Hyper-V host, the virtual machine, the first configuration, sign-in, Actions storage, the runners and their groups, backup and upgrades, then the federal requirements and KSIs, the RACI, the dangers and what couldn't be verified. Written from GitHub's and Microsoft Learn's documentation; no instance was built for it."
doc-type: workbook-guide
audience: [Technical, Customer]
family: guides
status: draft
lifecycle: active
tiers_adopted: []
lifecycle_review: 2027-05-01
research-status: draft
research-type: implementation guide
research-book: "Book 10"
review-status: approved
reviewed-sha256: 3c2860cb6a46e0e2259b30072dfc74701c43c6845545e8791ea4227b09f941ee
last-reviewed: 2027-01-01
---
# GitHub Enterprise Server on Hyper-V: An Implementation Guide

*When a requirement names GitHub and the repository must stay on premises, the product is GitHub Enterprise Server, and its runners belong on servers of their own.*

::: {.callout-note}
## In this guide
How an agency on Microsoft 365 GCC (Moderate) runs GitHub Enterprise Server on premises when a requirement is GitHub: which Git server WD-186 gives which requirement, the access request, a Windows Server 2022 Hyper-V host, the appliance's virtual machine, its first configuration and sign-in through Microsoft Entra ID, GitHub Actions with an object store inside the boundary, Windows self-hosted runners under gMSAs in restricted runner groups, then backup, upgrades, the federal requirements and KSIs, the RACI, the dangers and what couldn't be verified.
:::

![The guide on one page.](../../images/diagrams/guides/art/ghes-opening.png){#fig-ghes-opening fig-alt="Chapter overview. GitHub on Your Own Servers: For when a rule says 'GitHub' and the code must stay in your building. Part 1, First: Ask why. Does a rule name GitHub? (If not, use Gitea); Get the license (One for each person). Part 2, The server: Hyper-V. Windows Server 2022 (The newest one GitHub lists); GitHub's own image; Only the ports you use. Part 3, Sign-in: Entra ID. Only people you choose; With MFA. Part 4, The workers: Runners. On their own servers; Only for named projects. Keep it alive: Back it up (And test a restore); Upgrade on time (Each release has an end date). We wrote these steps from GitHub's and Microsoft's pages. We have not run them yet."}

::: {.callout-tip}
## Code, labs and training
This guide has no kit, labs, learning path or deck yet, and no GitHub Enterprise Server instance was built for it: every step is written from GitHub's documentation and Microsoft Learn and marked *not run*. The [Platform Host topic](../../topics/platform-host.md) lists it with the platform host guide.
:::

## How to read this guide {#how-to-read}

**Which Git server, for which requirement.** [WD-186](../../about/decision-register.md#wd-186) sets it:

| The requirement | The Git server | The guide |
|---|---|---|
| GitHub, on premises (GitHub's API, its Actions workflows, its pull request and review model) | GitHub Enterprise Server on Hyper-V, with Windows self-hosted runners on their own servers | This guide |
| A small internal Git service | Gitea behind IIS on Windows Server 2025, another instance of WD-177's design | [The Platform Host: An Implementation Guide](platform-host-implementation.md) |
| The program's authoritative repository | Gitea behind IIS on Windows Server 2025 (WD-177, unchanged) | [The Platform Host: An Implementation Guide](platform-host-implementation.md) |

![Which Git server each requirement calls for.](../../images/diagrams/guides/art/ghes-which-git-server.png){#fig-ghes-which-git-server fig-alt="Which Git Server Do You Need? Start with the rule, not the product. The rule says 'GitHub', on your own servers: GitHub Enterprise Server. You need a small Git service: Gitea. It is the program's main record: Gitea, on the platform host. Want to move the main record to GitHub? That is a new decision. Write it down first."}

GitHub Enterprise Server isn't the platform host. The platform host keeps its closed interface list ([Book 10, Appendix B](../b10-cloud-boundary/appendix-b-platform-host-interfaces.md)), and moving the authoritative repository to GitHub Enterprise Server is a recorded decision that supersedes WD-177.

**Why Windows Server 2022.** GitHub's Hyper-V page lists host versions "Windows Server 2008 through Windows Server 2022", and its runner reference lists Windows Server 2016, 2019 and 2022 as runner hosts; neither lists Windows Server 2025 for release 3.22.[^ghes-hyperv][^ghes-runners-ref] So the Hyper-V host and the runner servers are Windows Server 2022, which is inside the workbook's server baseline, until GitHub lists 2025. Check both lists at each feature release.

**Which shell.** Windows PowerShell 5.1 for the Hyper-V, Windows feature, firewall, gMSA and service steps; PowerShell 7.6 for Microsoft Graph and GitHub's REST API. Each command block names its shell.

**Where the facts come from.** GitHub Docs for Enterprise Server 3.22, Microsoft Learn, and the runner's own source where GitHub's documentation is silent, all read on November 28, 2026, with the date in each note. The [verification log](https://github.com/WhalerMike/modernization-workbook/blob/main/docs/books/guides/_verification/github-enterprise-server-on-hyper-v.md) lists each claim. The program's own positions are labeled *Design guidance*.

**The starting state the guide assumes.** As the platform host guide: a civilian agency at FedRAMP Moderate on Microsoft 365 GCC (Moderate), whose Entra ID tenant runs in Azure public; an Active Directory forest with an enterprise certification authority; the managed service account standard (WD-159, WD-173 to WD-176) in use; the egress allowlist owned by the proxy and firewall team. A requirement that names GitHub has been recorded. Names use the fictional `contoso`.

## The instance at a glance {#at-a-glance}

| Part | Value | Source |
|---|---|---|
| Release | GitHub Enterprise Server 3.22, the latest generally available feature release on November 28, 2026; GitHub supports at least the four most recent feature releases | [^ghes-releases] |
| Hyper-V host | Windows Server 2022 Datacenter, domain-joined, Hyper-V role | WD-186; [^ghes-hyperv] |
| Appliance | Generation 1 virtual machine from GitHub's Hyper-V image (VHD), with a separate data disk; host name `github.fmp.corp.contoso.com` | [^ghes-hyperv] |
| Size (up to 1,000 users, with Actions) | 10 vCPU, 64 GB of memory, the 400 GB root disk, a 500 GB data disk | GitHub's table (8 vCPU, 48 GB) plus 25 percent, and Actions' floor of 8 vCPU and 64 GB[^ghes-hyperv][^ghes-actions] |
| Sign-in | SAML single sign-on with Microsoft Entra ID; accounts provisioned by SCIM; MFA from Conditional Access | [^ghes-saml][^ghes-scim][^ghes-learn-sso] |
| Actions storage | An S3-compatible object store inside the boundary (GitHub documents MinIO) | WD-186; [^ghes-minio] |
| Runners | Windows Server 2022 virtual machines, one runner service each, under gMSA `CORP\gmsa-ghesrunner$`, retriever group `DL-gMSA-ghesrunner-Hosts` | WD-186; the managed service account standard |
| License | GitHub Enterprise, one license per unique user, license file uploaded to the instance | [^ghes-license] |

## GCC Moderate fit {#gcc-fit}

The instance, its object store and its runners are on premises, inside the agency's authorization boundary, so none of them is a cloud service with a GCC listing. Sign-in uses the Entra ID tenant the agency's Microsoft 365 GCC (Moderate) subscription is paired with, which runs in Azure public, as the platform host's Entra sign-in does. *Design guidance:* leave GitHub Connect off, so the instance doesn't reach github.com; a runner then needs no github.com access either.[^ghes-runners-ref] Azure Blob storage for Actions is in commercial Azure and is allowed only as a documented exception ([Book 10, Chapter 09](../b10-cloud-boundary/09-equivalents-and-exceptions.md)).

## Prerequisites: the access request {#prerequisites}

**Owner:** the infrastructure lead. **Authority:** *Design guidance*, built on the sources in each step.

| # | Item | From | For | Step |
|---|---|---|---|---|
| 1 | The requirement that names GitHub, recorded with WD-186 | Program steward | The decision to build | Before Step 1 |
| 2 | The GitHub Enterprise license file, sized to the unique users | Procurement, with GitHub | The instance | Step 3 |
| 3 | A Windows Server 2022 Datacenter host with the hardware Hyper-V needs (Step 1), in its own OU | Infrastructure | The host | Step 1 |
| 4 | Address, DNS name `github.fmp.corp.contoso.com` and a TLS certificate for it from the enterprise CA | Network; PKI ([Book 07](../b07-pki/index.md)) | The instance | Steps 2, 3 |
| 5 | An Entra enterprise application from the gallery, SCIM provisioning, and a Conditional Access policy requiring MFA for it | Identity (Cloud Application Administrator; Conditional Access Administrator) | Sign-in | Step 4 |
| 6 | An S3-compatible bucket and an access key, over TLS, inside the boundary | Storage | Actions | Step 5 |
| 7 | Windows Server 2022 runner servers, the gMSA `gmsa-ghesrunner`, requested through SailPoint and created by the pipeline, with the runner servers in `DL-gMSA-ghesrunner-Hosts` | Infrastructure; identity (WD-159, WD-173, WD-174) | Runners | Step 6 |
| 8 | The runner package's URL and SHA-256 in the release manifest | Infrastructure | Runners | Step 6 |

## Step 1: The Hyper-V host {#step-1}

**Owner:** infrastructure lead. **Authority:** *Microsoft-documented*. *Not run.*

1. **Check the processor.** Hyper-V on Windows Server needs second-level address translation (now required, not recommended), VM Monitor Mode extensions, hardware-assisted virtualization and hardware-enforced Data Execution Prevention turned on in the firmware, and at least 4 GB of memory.[^ghes-hv-hw] In Windows PowerShell 5.1 on the host, before the role is installed:[^ghes-win32proc]

   ```powershell
   Get-CimInstance -ClassName Win32_Processor | Select-Object Name, VirtualizationFirmwareEnabled, SecondLevelAddressTranslationExtensions, VMMonitorModeExtensions
   ```

   Each of the three properties prints `True` on a host that can run Hyper-V.
2. **Install the role.** Learn's command for Windows Server:[^ghes-hv-install]

   ```powershell
   Install-WindowsFeature -Name Hyper-V -IncludeManagementTools -Restart
   ```

3. **Create the external switch** the appliance and the runners connect through, on the adapter the network team names:[^ghes-vmswitch]

   ```powershell
   Get-NetAdapter | Select-Object Name, InterfaceDescription, Status
   New-VMSwitch -Name 'vs-ghes' -NetAdapterName 'Ethernet' -AllowManagementOS $true
   ```

**Validate.** `Get-VMHost` answers, and `Get-VMSwitch -Name vs-ghes` shows the switch as `External`.

## Step 2: The appliance's virtual machine {#step-2}

**Owner:** infrastructure lead. **Authority:** *GitHub-documented* for the commands; *Design guidance* for the values. *Not run.*

1. **Download the image.** From GitHub's Enterprise Server releases page, choose *Hyper-V (VHD)*.[^ghes-hyperv] Record its SHA-256 in the release manifest, as the platform host guide does for each binary, and check it before use:

   ```powershell
   (Get-FileHash -Algorithm SHA256 -LiteralPath 'D:\Images\github-enterprise-3.22.6.vhd').Hash.ToLower()
   ```

2. **Create the machine, its data disk and its processors.** GitHub's commands, with the values from [the table above](#at-a-glance); `New-VM`'s `-SwitchName` and `Set-VMProcessor` are Learn's:[^ghes-hyperv][^ghes-newvm]

   ```powershell
   New-VM -Generation 1 -Name 'FMP-GHES01' -MemoryStartupBytes 64GB -BootDevice VHD -VHDPath 'D:\Hyper-V\FMP-GHES01\github-enterprise-3.22.6.vhd' -SwitchName 'vs-ghes'
   Set-VMProcessor -VMName 'FMP-GHES01' -Count 10
   New-VHD -Path 'D:\Hyper-V\FMP-GHES01\data.vhdx' -SizeBytes 500GB
   Add-VMHardDiskDrive -VMName 'FMP-GHES01' -Path 'D:\Hyper-V\FMP-GHES01\data.vhdx'
   Start-VM -Name 'FMP-GHES01'
   (Get-VMNetworkAdapter -VMName 'FMP-GHES01').IpAddresses
   ```

   About 200 GB of the root disk is usable at boot; the rest is held for upgrades.[^ghes-hyperv]

**Validate.** The last command prints the appliance's address, and `https://<address>:8443` shows the Management Console's first page.

## Step 3: First configuration, network and certificate {#step-3}

**Owner:** infrastructure lead. **Authority:** *GitHub-documented*. *Not run.*

1. **Upload the license and set the Management Console's password** on `https://<address>:8443`, then set the host name `github.fmp.corp.contoso.com` and install the enterprise CA's certificate for it.[^ghes-license]
2. **Allow only the ports the agency uses.** GitHub's network ports page lists the application ports (443 HTTPS; 22 for Git over SSH; 80, which redirects to HTTPS once TLS is set; 9418 for unencrypted Git on public repositories) and the administrative ones (8443 for the Management Console; 122 for the appliance's administrative shell; 8080 only when TLS is off).[^ghes-ports] *Design guidance:* publish 443 and 22 to the agency network, 8443 and 122 to the Tier 0 admin subnet only, and nothing on 9418. The appliance is a Linux image with no Windows Firewall, so the network team sets the rules on the segment.

**Validate.** `https://github.fmp.corp.contoso.com` shows the enterprise certificate, and 8443 doesn't answer from a workstation outside the admin subnet:

```powershell
Test-NetConnection -ComputerName github.fmp.corp.contoso.com -Port 443
Test-NetConnection -ComputerName github.fmp.corp.contoso.com -Port 8443
```

## Step 4: Sign-in through Microsoft Entra ID {#step-4}

**Owner:** identity lead. **Authority:** *GitHub-documented* and *Microsoft-documented*. *Not run.*

1. **The enterprise application.** GitHub lists Microsoft Entra ID among the identity providers it "officially supports and internally tests" for SAML, and Learn documents the setup in "Configure GitHub Enterprise Server for Single Sign-on with Microsoft Entra ID".[^ghes-saml][^ghes-learn-sso] Create the application from the gallery in PowerShell 7.6, then finish the SAML settings (the instance's URLs, the signing certificate) as the Learn tutorial shows:[^ghes-apptemplate]

   ```powershell
   Connect-MgGraph -Scopes 'Application.ReadWrite.All' -NoWelcome
   $t = Get-MgApplicationTemplate -Filter "displayName eq 'GitHub Enterprise Server'"
   $t | Select-Object Id, DisplayName
   Invoke-MgInstantiateApplicationTemplate -ApplicationTemplateId $t.Id -DisplayName 'GitHub Enterprise Server (FMP)'
   ```

   The filter's name is the gallery name Learn's tutorial uses; if it returns nothing, list the templates whose name starts with `GitHub` and pick the Enterprise Server one.
2. **Provisioning.** GitHub names Entra ID a partner identity provider for SCIM on Enterprise Server, and its SCIM configuration applies to version 3.14 and later.[^ghes-scim] Turn on SAML in the Management Console, then SCIM, then provisioning in the Entra application, assigning only the groups that should have accounts.
3. **MFA.** A Conditional Access policy requiring MFA, narrowed to this application, from the program's policy set in [Book 04](../b04-access/index.md), as the platform host guide's Step 4 does.

**Validate.** A user assigned to the application signs in through Entra ID and is prompted for MFA; a user who isn't assigned is refused; SCIM creates an account for a newly assigned user.

## Step 5: GitHub Actions and its object store {#step-5}

**Owner:** infrastructure lead; the storage team for the bucket. **Authority:** *GitHub-documented*; WD-186 for the store's location. *Not run.*

GitHub Actions on Enterprise Server needs external blob storage, has no GitHub-hosted runners, and works only through an HTTP proxy (not SOCKS5 or HTTPS proxies).[^ghes-actions] GitHub lists Azure Blob storage, Amazon S3, Google Cloud Storage and an S3-compatible MinIO cluster; Oracle Cloud Object Storage isn't on the list. WD-186 puts the store inside the boundary, so the store is an S3-compatible cluster on premises.

1. **The bucket.** GitHub's page "Enabling GitHub Actions with MinIO storage" asks for a bucket, an access key with the S3 permissions it lists, and TLS; MinIO can't use OpenID Connect, so the key is a stored credential.[^ghes-minio]
2. **Turn on Actions** in the Management Console with the bucket's endpoint, name and key, then let the console test the connection before saving.
3. **Size for Actions:** GitHub requires at least 8 vCPU and 64 GB of memory with Actions on, which the machine from Step 2 has.[^ghes-actions]

**Validate.** The console's storage test passes, and a workflow on a test repository runs on a runner from Step 6.

## Step 6: Windows self-hosted runners {#step-6}

**Owner:** infrastructure lead; the program steward for the runner groups. **Authority:** *GitHub-documented* for registration and groups; the runner's source for the service account; *Design guidance* for the gMSA. *Not run.*

![Runners belong on servers of their own.](../../images/diagrams/guides/art/ghes-runner-on-its-own.png){#fig-ghes-runner-on-its-own fig-alt="Do Not Run Jobs on the Main Server: A job can run any code. Give it its own place. On the GitHub server: Do not. A bad job sits next to your code; It may reach everything there. On a server of its own: Do this. A bad job finds very little; It runs as a gMSA, not a person; Only named projects can use it. Best: a fresh start each time: The worker does one job and then signs off. The workers are self-hosted runners. An ephemeral runner takes one job and then unregisters."}

1. **A runner server, not the appliance.** A Windows Server 2022 virtual machine on the host from Step 1, domain-joined, in the runner OU, with the runner servers in `DL-gMSA-ghesrunner-Hosts`. Install and test the gMSA, as the platform host guide's Step 1 does:[^ghes-gmsa]

   ```powershell
   Install-WindowsFeature -Name RSAT-AD-Tools -IncludeAllSubFeature
   Install-ADServiceAccount -Identity 'gmsa-ghesrunner$'
   Test-ADServiceAccount -Identity 'gmsa-ghesrunner$'
   ```

2. **A runner group limited to named repositories.** Runner groups can be limited to a list of repositories (an organization's group) or organizations (an enterprise's group), and by default only private repositories can use them.[^ghes-runner-groups] In PowerShell 7.6, with an organization owner's token, through the instance's REST API:[^ghes-runner-groups-api]

   ```powershell
   $api = 'https://github.fmp.corp.contoso.com/api/v3'
   $h = @{ Authorization = "Bearer $(Get-Secret -Name 'fmp-ghes-org-admin' -AsPlainText)"; Accept = 'application/vnd.github+json' }
   $repo = Invoke-RestMethod -Uri "$api/repos/fmp/build-tools" -Headers $h
   Invoke-RestMethod -Method Post -Uri "$api/orgs/fmp/actions/runner-groups" -Headers $h -ContentType 'application/json' -Body (@{ name = 'windows-build'; visibility = 'selected'; selected_repository_ids = @($repo.id); allows_public_repositories = $false } | ConvertTo-Json)
   ```

3. **Register the runner.** A registration token expires after one hour.[^ghes-add-runners] Get one through the REST API, in PowerShell 7.6 with the token from item 2, and pass it to the runner server's session:[^ghes-runner-groups-api]

   ```powershell
   (Invoke-RestMethod -Method Post -Uri "$api/orgs/fmp/actions/runners/registration-token" -Headers $h).token
   ```

   Then on the runner server, as an administrator in Windows PowerShell 5.1: check the package (`actions-runner-win-x64-2.338.2.zip`, from the runner's release) against the manifest, unpack it to `C:\actions-runner`, and configure it. `--runasservice` installs the service; with no logon account it runs as Network Service:[^ghes-runner-src]

   ```powershell
   (Get-FileHash -Algorithm SHA256 -LiteralPath 'D:\Downloads\actions-runner-win-x64-2.338.2.zip').Hash.ToLower()
   Expand-Archive -LiteralPath 'D:\Downloads\actions-runner-win-x64-2.338.2.zip' -DestinationPath 'C:\actions-runner'
   Set-Location C:\actions-runner
   .\config.cmd --unattended --url https://github.fmp.corp.contoso.com/fmp --token '<registration token>' --name $env:COMPUTERNAME --runnergroup windows-build --labels windows-2022 --runasservice
   ```

4. **Move the service to the gMSA.** The configuration script checks a password for any account other than Network Service or a built-in account, and a gMSA has none, so the service is changed after it's created.[^ghes-runner-src] Give the gMSA the runner's folder, then set the account:

   ```powershell
   icacls C:\actions-runner /grant 'CORP\gmsa-ghesrunner$:(OI)(CI)M'
   $svc = (Get-Service -Name 'actions.runner.*').Name
   sc.exe config $svc obj= 'CORP\gmsa-ghesrunner$' password= ''
   Restart-Service -Name $svc
   Get-CimInstance -ClassName Win32_Service -Filter "Name='$svc'" | Select-Object Name, StartName, State
   ```

   The empty `password=` for a gMSA isn't on Learn or GitHub; it's the form the platform host guide uses for Gitea, and the test stage proves it.
5. **Ephemeral runners.** A runner configured with `--ephemeral` takes one job and then unregisters, which is the clean state GitHub's hardening guidance asks for, since a persistent runner doesn't run in a clean virtual machine.[^ghes-runners-ref][^ghes-hardening] An ephemeral runner needs automation that registers a new one after each job; until the agency has that, a persistent runner serves trusted private repositories only.

**Validate.** The runner shows as *Idle* in the organization's runner settings, the service runs as `CORP\gmsa-ghesrunner$`, and a workflow from a repository outside the group can't use it.

## Backup and upgrades {#backup-and-upgrades}

**Owner:** infrastructure lead. **Authority:** *GitHub-documented*. *Not run.*

- **Backup.** GitHub Enterprise Server's backup service is configured from the Management Console, runs on a schedule, needs no separate host for backup software, and stores backups on a dedicated storage volume the instance can reach directly.[^ghes-backup] Add that volume to the access request, copy the backups to the agency's off-site target, and restore one to a test instance at least once a year and before each feature release upgrade.
- **Upgrades.** GitHub supports at least the four most recent feature releases; 3.22 was released on September 8, 2026, and closes down on September 8, 2027.[^ghes-releases] Upgrade within that window, record each new image's hash in the manifest, and recheck the Hyper-V host and runner support lists ([How to read](#how-to-read)) at each feature release.

## Federal requirements and KSIs {#requirements}

Each control-to-KSI pair is one the platform host guide's requirements table already uses.

| Step | What the evidence shows | NIST SP 800-53 Rev 5 | KSIs |
|---|---|---|---|
| 3 | Only the agency's published ports answer; administrative ports from the admin subnet only | SC-7, SC-7(5), CM-7 | KSI-CNA-MAT, KSI-CNA-RNT (SC-7(5)) |
| 3 | The enterprise certificate on 443 | SC-8, SC-12 | KSI-SVC-SIN, KSI-SVC-ASM |
| 2, 6 | The image and the runner package match the manifest's hashes | CM-2, SI-7 | KSI-SVC-ACM, KSI-SVC-VRI |
| 4 | Sign-in only through Entra ID, for assigned users, with MFA | AC-3, IA-2 | KSI-IAM-ELP |
| 6 | Each runner service runs as a gMSA, not a person; runner groups limited to named repositories | AC-6, IA-5 | KSI-IAM-ELP, KSI-IAM-SNU |
| Backup | A scheduled backup and a timed test restore | CP-9, CP-10 | KSI-RPL-ABO |

The records support these controls; the agency's assessor decides whether a control is satisfied. KSIs are FedRAMP 20x indicators for cloud service providers: the agency lines its own evidence up with what its providers report against them and doesn't report KSIs itself.

## RACI {#raci}

R = does it; A = accountable; C = consulted; I = informed.

| Activity | Infrastructure lead | Identity lead | Program steward | Storage team | ISSO |
|---|---|---|---|---|---|
| Access request, license and manifest | A, R | C | C | C | I |
| Hyper-V host, virtual machine, first configuration | A, R | I | I | I | I |
| Entra sign-in, SCIM and MFA | C | A, R | I | I | I |
| Actions and its object store | A, R | I | C | R | I |
| Runner servers, gMSA and runner groups | A, R | R (gMSA) | R (groups) | I | I |
| Backup, restore test and upgrades | A, R | I | I | C | C |

## Dangers and how to avoid them {#dangers}

| Danger | What happens | The guard |
|---|---|---|
| A host or runner version GitHub doesn't list | GitHub's support declines the case | Windows Server 2022 until GitHub lists 2025; recheck at each feature release |
| A runner on the appliance or the platform host | A job runs with the host's rights, next to the authoritative record | Runners on their own servers (WD-186) |
| A runner open to every repository, or to public ones | Code from any repository runs on the agency's server | Runner groups limited to named repositories; `allows_public_repositories` false |
| A persistent runner keeps state between jobs | One job reads or plants files for the next | Ephemeral runners once re-registration is automated; trusted private repositories until then |
| The runner service under a person's account | The account's password expires or leaves with the person | The gMSA (Step 6) |
| The Actions store outside the boundary | Logs, artifacts and caches leave the agency | An on-premises S3-compatible store; Azure Blob only as a documented exception |
| GitHub Connect turned on unreviewed | The instance exchanges data with github.com | Off by default; a change record to turn it on |
| A release past its close-down date | No fixes, no support | Upgrade within the window ([Backup and upgrades](#backup-and-upgrades)) |

## Implementation checklist {#checklist}

- [ ] A requirement that names GitHub is recorded, and WD-186 is cited in the change record.
- [ ] The license covers the unique users who will sign in.
- [ ] The Hyper-V host is Windows Server 2022, and the processor check prints `True` three times.
- [ ] The image's and the runner package's hashes are in the manifest and match the downloads.
- [ ] The appliance has 10 vCPU, 64 GB and a 500 GB data disk; only 443 and 22 are published to the agency network.
- [ ] Sign-in is through Entra ID only, with SCIM and MFA, for assigned groups.
- [ ] Actions stores its data in the on-premises object store, and the console's test passes.
- [ ] Each runner is on its own Windows Server 2022 server, runs as `gmsa-ghesrunner$`, and is in a runner group limited to named repositories.
- [ ] The backup service runs, and a restore has been tested.

## What couldn't be verified {#what-couldnt-be-verified}

- **The whole build.** No GitHub Enterprise Server instance, Hyper-V host or runner was built for this guide; every step is written from GitHub's documentation and Learn.
- **A runner service under a gMSA.** Neither GitHub nor Learn documents it; the runner's source shows why the configuration script can't take a gMSA, and the change afterward with an empty password is common practice, proved in a test stage.
- **Windows Server 2025** as a Hyper-V host for the appliance or as a runner host: not on GitHub's lists for 3.22.
- **The gallery template's exact name** in Microsoft Graph: Learn's tutorial names the application; the filter is checked on first use.
- **A hash for the image:** GitHub's Hyper-V page doesn't say it publishes one, so the manifest records the hash of the agency's own verified download.
- **The SCIM release that made it generally available:** GitHub's configuration page says the steps apply to 3.14 and later.

## Back to the books

- [Book 10, Chapter 07: The Front Door](../b10-cloud-boundary/07-the-front-door.md), where the runner, its state and the repository sit inside the boundary
- [Book 10, Appendix B: Platform Host Interface Reference](../b10-cloud-boundary/appendix-b-platform-host-interfaces.md#other-repository-options)
- [The Platform Host: An Implementation Guide](platform-host-implementation.md)
- [Book 01, Chapter 03: The Platform Foundation](../b01-transformation-arc/03-platform-foundation.md)

<!-- revisions:start: generated by scripts/generate_revisions.py from data/editions.yml; edit those, not this section -->

## Version and revision history {#version-history}

**Version 1.4**, in [edition 2026.12.4](../../about/archive.md#edition-2026-12-4) (December 10, 2026). Every edition is kept on the [Archive](../../about/archive.md) page; every change between editions is in the [commit history](https://github.com/WhalerMike/modernization-workbook/commits/main/docs/books/guides/github-enterprise-server-on-hyper-v.md).

| Version | Edition | Date | Changes |
|---|---|---|---|
| 1.4 | [2026.12.4](../../about/archive.md#edition-2026-12-4) | 2026-12-10 | Record edition 2026.12.3: ZTA and Book 11 decks re-recorded, zta-results -Detail ([#1004](https://github.com/WhalerMike/modernization-workbook/pull/1004)) |
| 1.3 | [2026.12.3](../../about/archive.md#edition-2026-12-3) | 2026-12-10 | Record edition 2026.12.2: the 8 re-recorded decks ([#988](https://github.com/WhalerMike/modernization-workbook/pull/988)) |
| 1.2 | [2026.12.2](../../about/archive.md#edition-2026-12-2) | 2026-12-06 | Record edition 2026.12.1: every deck with a video, and the narration audio on a companion Release ([#986](https://github.com/WhalerMike/modernization-workbook/pull/986)) |
| 1.1 | [2026.12.1](../../about/archive.md#edition-2026-12-1) | 2026-12-06 | Record edition 2026.12: 42 re-recorded decks, every published deck and the Word editions ([#983](https://github.com/WhalerMike/modernization-workbook/pull/983)) |
| 1.0 | [2026.12](../../about/archive.md#edition-2026-12) | 2026-12-05 | WD-186: which Git server for which requirement, and GitHub Enterprise Server on Hyper-V (draft for Mike's approval) ([#883](https://github.com/WhalerMike/modernization-workbook/pull/883)); Approve: 131 waiting pages, WD-184, WD-185 (option 2) and WD-186 ([#887](https://github.com/WhalerMike/modernization-workbook/pull/887)); KSI baseline emptied: each held pairing names the control its indicator cites, or drops the KSI ([#888](https://github.com/WhalerMike/modernization-workbook/pull/888)); Approve all 293 waiting pages (Mike: "Approve all") ([#965](https://github.com/WhalerMike/modernization-workbook/pull/965)) |

: Versions of this guide, newest first {.striped .hover}

<!-- revisions:end -->

[^ghes-hyperv]: GitHub Docs (Enterprise Server 3.22), "Installing GitHub Enterprise Server on Hyper-V" (host versions, hardware table, Generation 1 VM, commands), <https://docs.github.com/en/enterprise-server@3.22/admin/installing-your-enterprise-server/setting-up-a-github-enterprise-server-instance/installing-github-enterprise-server-on-hyper-v> (accessed Nov 28, 2026).
[^ghes-runners-ref]: GitHub Docs (Enterprise Server 3.22), "Self-hosted runners" reference (supported Windows versions, connectivity, `--ephemeral`, clean virtual machines), <https://docs.github.com/en/enterprise-server@3.22/actions/reference/runners/self-hosted-runners> (accessed Nov 28, 2026).
[^ghes-releases]: GitHub Docs, "GitHub Enterprise Server releases" (at least the four most recent feature releases; 3.22 released September 8, 2026, closing down September 8, 2027), <https://docs.github.com/en/enterprise-server@3.22/admin/all-releases>, and the 3.22 release notes (3.22.6, November 22, 2026), <https://docs.github.com/en/enterprise-server@3.22/admin/release-notes> (both accessed Nov 28, 2026).
[^ghes-actions]: GitHub Docs (Enterprise Server 3.22), "Getting started with GitHub Actions for GitHub Enterprise Server" (external storage providers, 8 vCPU and 64 GB, HTTP proxies only, no GitHub-hosted runners), <https://docs.github.com/en/enterprise-server@3.22/admin/managing-github-actions-for-your-enterprise/getting-started-with-github-actions-for-your-enterprise/getting-started-with-github-actions-for-github-enterprise-server> (accessed Nov 28, 2026).
[^ghes-saml]: GitHub Docs (Enterprise Server 3.22), "Configuring SAML single sign-on for your enterprise," <https://docs.github.com/en/enterprise-server@3.22/admin/managing-iam/using-saml-for-enterprise-iam/configuring-saml-single-sign-on-for-your-enterprise> (accessed Nov 28, 2026).
[^ghes-scim]: GitHub Docs (Enterprise Server 3.22), "User provisioning with SCIM on GitHub Enterprise Server" (partner identity providers), <https://docs.github.com/en/enterprise-server@3.22/admin/managing-iam/provisioning-user-accounts-with-scim/user-provisioning-with-scim-on-ghes>, and "Configuring SCIM provisioning for users" (3.14 and later), <https://docs.github.com/en/enterprise-server@3.22/admin/managing-iam/provisioning-user-accounts-with-scim/configuring-scim-provisioning-for-users> (both accessed Nov 28, 2026).
[^ghes-learn-sso]: Microsoft Learn, "Configure GitHub Enterprise Server for Single Sign-on with Microsoft Entra ID," <https://learn.microsoft.com/entra/identity/saas-apps/github-enterprise-server-tutorial> (accessed Nov 28, 2026).
[^ghes-minio]: GitHub Docs (Enterprise Server 3.22), "Enabling GitHub Actions with MinIO storage," <https://docs.github.com/en/enterprise-server@3.22/admin/managing-github-actions-for-your-enterprise/enabling-github-actions-for-github-enterprise-server/enabling-github-actions-with-minio-storage> (accessed Nov 28, 2026).
[^ghes-license]: GitHub Docs (Enterprise Server 3.22), "About licenses for GitHub Enterprise" (one license per unique user; the license file), <https://docs.github.com/en/enterprise-server@3.22/billing/managing-your-license-for-github-enterprise/about-licenses-for-github-enterprise> (accessed Nov 28, 2026).
[^ghes-hv-hw]: Microsoft Learn, "System requirements for Hyper-V on Windows Server," <https://learn.microsoft.com/windows-server/virtualization/hyper-v/host-hardware-requirements> (accessed Nov 28, 2026).
[^ghes-win32proc]: Microsoft Learn, "Win32_Processor class" (`VirtualizationFirmwareEnabled`, `SecondLevelAddressTranslationExtensions`, `VMMonitorModeExtensions`), <https://learn.microsoft.com/windows/win32/cimwin32prov/win32-processor> (accessed Nov 28, 2026).
[^ghes-hv-install]: Microsoft Learn, "Install Hyper-V," <https://learn.microsoft.com/windows-server/virtualization/hyper-v/get-started/install-hyper-v> (accessed Nov 28, 2026).
[^ghes-vmswitch]: Microsoft Learn, "New-VMSwitch," <https://learn.microsoft.com/powershell/module/hyper-v/new-vmswitch> (accessed Nov 28, 2026).
[^ghes-newvm]: Microsoft Learn, "New-VM" and "Set-VMProcessor," <https://learn.microsoft.com/powershell/module/hyper-v/new-vm> and <https://learn.microsoft.com/powershell/module/hyper-v/set-vmprocessor> (both accessed Nov 28, 2026).
[^ghes-ports]: GitHub Docs (Enterprise Server 3.22), "Network ports," <https://docs.github.com/en/enterprise-server@3.22/admin/configuring-settings/configuring-network-settings/network-ports> (accessed Nov 28, 2026).
[^ghes-apptemplate]: Microsoft Learn, "Invoke-MgInstantiateApplicationTemplate" and "Get-MgApplicationTemplate," <https://learn.microsoft.com/powershell/module/microsoft.graph.applications/invoke-mginstantiateapplicationtemplate> and <https://learn.microsoft.com/powershell/module/microsoft.graph.applications/get-mgapplicationtemplate> (both accessed Nov 28, 2026).
[^ghes-gmsa]: Microsoft Learn, "Manage group Managed Service Accounts," <https://learn.microsoft.com/windows-server/identity/ad-ds/manage/group-managed-service-accounts/group-managed-service-accounts/manage-group-managed-service-accounts> (accessed Nov 28, 2026).
[^ghes-runner-groups]: GitHub Docs (Enterprise Server 3.22), "Managing access to self-hosted runners using groups," <https://docs.github.com/en/enterprise-server@3.22/actions/how-tos/manage-runners/self-hosted-runners/manage-access> (accessed Nov 28, 2026).
[^ghes-runner-groups-api]: GitHub Docs (Enterprise Server 3.22), "REST API endpoints for self-hosted runner groups" (create a self-hosted runner group for an organization: `name`, `visibility` of `selected`, `all` or `private`, `selected_repository_ids`, `allows_public_repositories`, default false) and "REST API endpoints for self-hosted runners" (create a registration token for an organization), <https://docs.github.com/en/enterprise-server@3.22/rest/actions/self-hosted-runner-groups> and <https://docs.github.com/en/enterprise-server@3.22/rest/actions/self-hosted-runners>; checked against GitHub's OpenAPI description for 3.22, `github/rest-api-description`, `descriptions/ghes-3.22/ghes-3.22.json` (server `{protocol}://{hostname}/api/v3`) (accessed Nov 28, 2026).
[^ghes-add-runners]: GitHub Docs (Enterprise Server 3.22), "Adding self-hosted runners" (the token expires after one hour; the Windows service prompt), <https://docs.github.com/en/enterprise-server@3.22/actions/how-tos/manage-runners/self-hosted-runners/add-runners> (accessed Nov 28, 2026).
[^ghes-runner-src]: GitHub, `actions/runner` source at release v2.338.2 (October 26, 2026): `src/Runner.Common/Constants.cs` (`unattended`, `runasservice`, `runnergroup`, `labels`, `windowslogonaccount`, `ephemeral`) and `src/Runner.Listener/Configuration/WindowsServiceControlManager.cs` (Network Service as the default account; a password checked for any other account that isn't built in), <https://github.com/actions/runner/tree/main/src> (accessed Nov 28, 2026).
[^ghes-hardening]: GitHub Docs (Enterprise Server 3.22), "Secure use reference," section "Hardening for self-hosted runners," <https://docs.github.com/en/enterprise-server@3.22/actions/reference/security/secure-use> (accessed Nov 28, 2026).
[^ghes-backup]: GitHub Docs (Enterprise Server 3.22), "About the backup service for GitHub Enterprise Server," <https://docs.github.com/en/enterprise-server@3.22/admin/backing-up-and-restoring-your-instance/configuring-backups-on-your-instance> (accessed Nov 28, 2026).
