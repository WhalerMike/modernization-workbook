# Verification — Guide: GitHub Enterprise Server on Hyper-V

New guide, written November 28, 2026, with WD-186, after the workbook owner's "Portal - Git Server" request: "The requirement is GitHub and on-premises: use GitHub Enterprise Server (GHES) on Hyper-V, with Windows self-hosted runners." Shown a comparison and five open choices, he answered "Go with your recommendations, draft WD-184" (numbered WD-186 because WD-184 and WD-185 were taken).

## Search before writing (origin/main, November 27 and 28, 2026)

Searched `docs/`, `presentations/`, `examples/` and `data/` (archive excluded) for *GitHub Enterprise Server*, *GHES*, *self-hosted runner*, *Hyper-V*, *Git server*, *act_runner*, *Gitea Actions* and *GitHub Enterprise Cloud*. Found: WD-177 and Book 10, Appendix B's "Other repository options" name GitHub Enterprise Server only as an option not chosen for the authoritative repository; Book 10, Chapter 07 sets a self-hosted runner inside the boundary as the default and left its placement undecided; the NPI developer workbook, Chapter 11, uses a runner label. No page covers GitHub Enterprise Server, Windows runners, a Hyper-V host build, Gitea Actions or Gitea's runner.

**Conflicts found and settled by WD-186.** WD-177's rationale rules out GitHub Enterprise Server for the authoritative repository; WD-186 leaves that in place and gives the product to a requirement that names GitHub. Book 10, Chapter 07's open runner placement is now WD-186's (its own server, never the platform host). GitHub's host and runner lists stop at Windows Server 2022; the guide uses 2022 instead of the workbook's usual 2025 for new servers.

## The build

None. No GitHub Enterprise Server instance, Hyper-V host or runner was built; every step is marked *not run*.

## Claims log

| # | Claim (short) | Where | Verdict | Source |
|---|---|---|---|---|
| 1 | Hyper-V host versions "Windows Server 2008 through Windows Server 2022"; Generation 1 VM from the VHD; the hardware table; about 200 GB of the root usable at boot; the five commands | How to read, at a glance, Step 2 | verified | `ghes-hyperv` |
| 2 | Runner hosts: Windows 10/11, Windows Server 2016, 2019, 2022 (no 2025); outbound to the instance; no github.com needed without GitHub Connect; `--ephemeral`; no clean-VM guarantee | How to read, Step 6, GCC fit | verified | `ghes-runners-ref` |
| 3 | 3.22.6 latest (November 22, 2026); 3.23 a release candidate; at least four most recent feature releases supported; 3.22 released September 8, 2026, closing September 8, 2027 | At a glance, upgrades | verified | `ghes-releases` |
| 4 | Actions: external blob storage (Azure Blob, Amazon S3, Google Cloud Storage, MinIO); no GitHub-hosted runners; HTTP proxies only; at least 8 vCPU and 64 GB; at least 25 percent more | Step 5, at a glance | verified | `ghes-actions`, `ghes-hyperv` |
| 5 | Oracle Cloud Object Storage isn't on GitHub's list | Step 5; WD-186 | verified (absence on the list) | `ghes-actions` |
| 6 | MinIO page: bucket, access key with listed S3 permissions, TLS; no OIDC for MinIO | Step 5 | verified | `ghes-minio` |
| 7 | Entra ID officially supported and internally tested for SAML; Entra ID a SCIM partner; SCIM steps for 3.14 and later | Step 4 | verified; SCIM GA release not found | `ghes-saml`, `ghes-scim` |
| 8 | Learn tutorial "Configure GitHub Enterprise Server for Single Sign-on with Microsoft Entra ID" | Step 4 | verified | `ghes-learn-sso` |
| 9 | `Get-MgApplicationTemplate`, `Invoke-MgInstantiateApplicationTemplate`; the gallery name | Step 4 | cmdlets verified; the template's exact display name checked on first use | `ghes-apptemplate` |
| 10 | One license per unique user; GitHub Enterprise covers Cloud and Server; license file; 45-day trial | At a glance, Step 3 | verified | `ghes-license` |
| 11 | Ports 443, 22, 80 (redirect), 9418; 8443, 8080, 122 | Step 3 | verified | `ghes-ports` |
| 12 | Hyper-V host requirements (SLAT required, VM Monitor Mode, virtualization and DEP in firmware, 4 GB) | Step 1 | verified | `ghes-hv-hw` |
| 13 | `Win32_Processor` properties `VirtualizationFirmwareEnabled`, `SecondLevelAddressTranslationExtensions`, `VMMonitorModeExtensions` | Step 1 | verified | `ghes-win32proc` |
| 14 | `Install-WindowsFeature -Name Hyper-V -IncludeManagementTools -Restart` | Step 1 | verified | `ghes-hv-install` |
| 15 | `New-VMSwitch -NetAdapterName -AllowManagementOS`; `New-VM -SwitchName`; `Set-VMProcessor -Count` | Steps 1, 2 | verified | `ghes-vmswitch`, `ghes-newvm` |
| 16 | Runner groups limited to repositories or organizations; private repositories only by default; REST create with `visibility`, `selected_repository_ids`, `allows_public_repositories`; organization registration-token endpoint; server `/api/v3` | Step 6 | verified (docs and GitHub's OpenAPI description for 3.22) | `ghes-runner-groups`, `ghes-runner-groups-api` |
| 17 | Registration token expires after one hour; the Windows service prompt | Step 6 | verified | `ghes-add-runners` |
| 18 | `config.cmd` options `--unattended`, `--url`, `--token`, `--name`, `--runnergroup`, `--labels`, `--runasservice`; Network Service by default; a password checked for any other non-built-in account | Step 6 | verified in the runner's source (GitHub's docs don't list the options) | `ghes-runner-src` |
| 19 | Runner release v2.338.2 (October 26, 2026), asset `actions-runner-win-x64-2.338.2.zip` | Step 6 | verified (release assets through the GitHub API) | `ghes-runner-src` |
| 20 | Service name pattern `actions.runner.*` | Step 6 | verified | GitHub Docs, "Configuring the self-hosted runner application as a service" |
| 21 | `sc.exe config obj= password= ''` for a gMSA | Step 6 | common practice, as the platform host guide; not on Learn or GitHub; not run | platform host guide claim 14 |
| 22 | Backup service in the Management Console; no separate host; a dedicated storage volume | Backup | verified | `ghes-backup` |
| 23 | Recommend self-hosted runners only with private repositories | Dangers | verified | `ghes-add-runners` |
| 24 | Control-to-KSI pairs | Requirements | reused from the platform host guide's table | `docs/books/guides/platform-host-implementation.md#requirements` |
| 25 | Size of 10 vCPU and 64 GB for up to 1,000 users with Actions | At a glance | derived (8 and 48 plus 25 percent, raised to Actions' 64 GB floor) | claims 1 and 4 |
