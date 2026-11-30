# Verification — Guide: Service Accounts, from User Accounts to gMSAs to Microsoft Entra Workload Identities

New guide, first pass of 2026-11-09, at the program owner's request of November 9, 2026 for a comparison and migration guide from service accounts to gMSAs and then to their Microsoft Entra equivalents. No kit change: the scripted versions are the Non-Person Identity kit's Chapters 03, 05, 06 and 07, linked rather than repeated.

Every Microsoft fact and command was read on Microsoft Learn on November 9, 2026, through the Microsoft Learn documentation service (search, fetch and code-sample search). The Windows Server pages were also read from their source in MicrosoftDocs/windowsserverdocs at commit `2205ce8e55001a9b5e8e0de43981baa8ad782562` (the same commit Chapter 06 pins), and every page's `ms.date` was read from its published HTML the same day. Facts the books already verified are cited by link and rely on those pages' own verification logs. No command was run against a domain or a tenant for this guide; Chapter 06's harness runs Learn's gMSA, KDS and dMSA procedures against stand-ins.

## Learn pages read

| Page | URL | ms.date |
|---|---|---|
| Manage group Managed Service Accounts | learn.microsoft.com/windows-server/identity/ad-ds/manage/group-managed-service-accounts/group-managed-service-accounts/manage-group-managed-service-accounts | 2026-04-16 |
| Group Managed Service Accounts overview | …/group-managed-service-accounts-overview | 2025-07-01 |
| Create a Key Distribution Service (KDS) root key | …/create-the-key-distribution-services-kds-root-key | 2025-07-09 |
| Configuring Kerberos delegation for group Managed Service Accounts | …/configure-kerberos-delegation-group-managed-service-accounts | 2025-07-09 |
| Service accounts (AD DS) | learn.microsoft.com/windows-server/identity/ad-ds/manage/understand-service-accounts | 2026-09-14 |
| Delegated Managed Service Accounts overview | …/delegated-managed-service-accounts/delegated-managed-service-accounts-overview | 2025-05-30 |
| Setting up delegated Managed Service Accounts | …/delegated-managed-service-accounts-set-up-dmsa | 2025-05-30 |
| Delegated Managed Service Accounts FAQ | …/delegated-managed-service-accounts-faq | 2024-08-15 |
| Secure group managed service accounts | learn.microsoft.com/entra/architecture/service-accounts-group-managed | 2023-02-09 |
| Securing on-premises service accounts | learn.microsoft.com/entra/architecture/service-accounts-on-premises | 2022-08-26 |
| Secure user-based service accounts in Active Directory | learn.microsoft.com/entra/architecture/service-accounts-user-on-premises | 2023-02-09 |
| Secure standalone managed service accounts | learn.microsoft.com/entra/architecture/service-accounts-standalone-managed | 2023-02-08 |
| Govern on-premises service accounts | learn.microsoft.com/entra/architecture/service-accounts-govern-on-premises | 2023-02-10 |
| Create a gMSA in Microsoft Entra Domain Services | learn.microsoft.com/entra/identity/domain-services/create-gmsa | 2025-01-21 |
| Create gMSAs for Windows containers | learn.microsoft.com/virtualization/windowscontainers/manage-containers/manage-serviceaccounts | 2025-01-23 |
| Troubleshoot gMSAs for Windows containers (scope only) | learn.microsoft.com/virtualization/windowscontainers/manage-containers/gmsa-troubleshooting | 2025-01-23 |
| Prerequisites for Microsoft Entra Cloud Sync | learn.microsoft.com/entra/identity/hybrid/cloud-sync/how-to-prerequisites | 2026-10-22 |
| Group Managed Service Accounts (Cloud Sync) | learn.microsoft.com/entra/identity/hybrid/cloud-sync/gmsa-cloud-sync | 2025-09-29 |
| Microsoft Entra provisioning agent gMSA PowerShell cmdlets | learn.microsoft.com/entra/identity/hybrid/cloud-sync/how-to-gmsa-cmdlets | 2025-04-09 |
| Microsoft Entra Connect: Accounts and permissions | learn.microsoft.com/entra/identity/hybrid/connect/reference-connect-accounts-permissions | 2025-04-09 |
| ADSync service account | learn.microsoft.com/entra/identity/hybrid/connect/concept-adsync-service-account | 2025-04-09 |
| Configure Windows service accounts and permissions (SQL Server) | learn.microsoft.com/sql/database-engine/configure-windows/configure-windows-service-accounts-and-permissions | 2025-10-14 |
| Troubleshoot SQL Server setup, startup, and authentication failures with gMSAs | learn.microsoft.com/troubleshoot/sql/database-engine/startup-shutdown/sql-server-setup-startup-authentication-issues-with-gmsas | 2026-09-29 |
| Troubleshoot SQL Server Kerberos and authentication failures with gMSAs | learn.microsoft.com/troubleshoot/sql/database-engine/startup-shutdown/gmsa-kerberos-authentication-failures | 2026-09-29 |
| AD FS requirements | learn.microsoft.com/windows-server/identity/ad-fs/overview/ad-fs-requirements | 2025-04-08 |
| Configure a federation server (AD FS) | learn.microsoft.com/windows-server/identity/ad-fs/deployment/configure-a-federation-server | 2024-02-13 |
| What are managed identities for Azure resources? | learn.microsoft.com/entra/identity/managed-identities-azure-resources/overview | 2025-08-19 |
| Managed identity and access control (Arc-enabled servers) | learn.microsoft.com/azure/azure-arc/servers/security-identity-authorization | 2025-03-06 |
| Access Azure resources by using managed identity on Arc-enabled servers | learn.microsoft.com/azure/azure-arc/servers/managed-identity-authentication | 2026-02-05 |
| Managed identity for SQL Server enabled by Azure Arc | learn.microsoft.com/sql/sql-server/azure-arc/managed-identity | 2025-11-18 |
| Security best practices for application properties | learn.microsoft.com/entra/identity-platform/security-best-practices-for-app-registration | 2026-10-01 |
| Add and manage application credentials | learn.microsoft.com/entra/identity-platform/how-to-add-credentials | 2025-03-26 |
| Use certificates with Microsoft.Identity.Web | learn.microsoft.com/entra/msidweb/authentication/certificates | 2026-04-19 |
| az ad app; az ad sp (Azure CLI reference) | learn.microsoft.com/cli/azure/ad/app; …/ad/sp | 2026-06-26 |
| Workload identity federation | learn.microsoft.com/entra/workload-id/workload-identity-federation | 2025-04-09 |
| Configure an app to trust an external identity provider | learn.microsoft.com/entra/workload-id/workload-identity-federation-create-trust | 2024-12-13 |
| Agent identities; Agent ID key concepts | learn.microsoft.com/entra/agent-id/agent-identities; …/key-concepts | 2026-03-30; 2026-04-03 |
| Create an Azure Functions app in Azure Container Apps (CLI sample) | learn.microsoft.com/azure/container-apps/functions-container-apps | 2026-03-25 |
| Modify and remove assessment tasks (scheduled task with a gMSA) | learn.microsoft.com/services-hub/microsoft-engage-center/health/modify-and-remove-assessment-tasks | 2026-08-20 |
| PowerShell snap-in: changing application pool settings (IIS) | learn.microsoft.com/iis/manage/powershell/powershell-snap-in-making-simple-configuration-changes-to-web-sites-and-application-pools | 2008-04-14 |
| sc.exe config; ChangeServiceConfigA | learn.microsoft.com/windows-server/administration/windows-commands/sc-config; learn.microsoft.com/windows/win32/api/winsvc/nf-winsvc-changeserviceconfiga | 2018-06-05; 2018-12-05 |
| Set-ADUser | learn.microsoft.com/powershell/module/activedirectory/set-aduser | 2016-12-27 |
| Windows 2012 Active Directory Domain Services Videos (2) (archived blog; linked as background video only, November 10, 2026, at the program owner's request; no fact in the guide rests on it) | learn.microsoft.com/archive/blogs/nepapfe/windows-2012-active-directory-domain-services-videos-2 | posted 2014-02-05 |

## Learn coverage of gMSAs across the workbook (before and after November 9, 2026)

"Before" is origin/main at `253d18eb`; "after" is this change.

| Learn fact or procedure | Workbook home | Before | After |
|---|---|---|---|
| gMSA: password managed by DCs, retrieved by hosts; SCM, IIS, Task Scheduler; not failover clusters | NPI Ch06; Book 10 App. B | covered and cited | unchanged |
| gMSA prerequisites (Domain/Enterprise Admins, functional level 2012, KDS root key) | NPI Ch06 verified facts | covered and cited | unchanged |
| KDS root key: 10-hour wait | NPI guide Step 2; NPI Ch06 | covered and cited | unchanged |
| KDS root key: backdated key only for a single-DC test domain | NPI Ch06 gap table, Lab 2 | covered and cited | cited also from containers, dMSA set-up and AD FS where they differ (Ch06) |
| KDS root key: one per forest; more than one fails gMSAs after rotation | — | missing | NPI guide Step 2; NPI Ch06; this guide A2 |
| KDS root key: re-created key cached, restart the KDC; Event ID 4004 | — | missing | NPI Ch06 verified facts; this guide A2 |
| KDS root key "once per domain" | NPI guide Step 2 | covered, imprecise | corrected to "once for the forest" |
| gMSA names unique in the forest | — | missing | NPI guide Step 2; NPI Ch06; this guide A3 |
| Password interval set only at creation (`ManagedPasswordIntervalInDays`) | NPI guide Step 3; Book 06 Ch01 | covered and cited | also NPI Ch06; this guide A3 |
| Outbound-only gMSA (`-RestrictToOutboundAuthenticationOnly`) | — | missing | NPI Ch06; this guide A3; question for the program owner |
| Delegated right to create `msDS-GroupManagedServiceAccount` objects; Account Operators lack it | NPI Ch06 write task ("a delegated right to create gMSAs") | covered and cited, partly | NPI guide Step 2; NPI Ch06 verified facts; this guide A3; question for the program owner |
| `Test-ADServiceAccount` after `Install-ADServiceAccount` | Book 02 Ch08 (install); NPI Ch11; Book 10 App. B | covered and cited (install; test in Ch11 and App. B) | NPI guide Step 2; NPI Ch06 plan table; this guide A4 |
| Always configure AES | NPI Ch06 | covered and cited | unchanged |
| gMSA in a privileged group is a finding | NPI Ch06 NPI-KRB-08 | covered and cited (kit check exists) | unchanged; no kit change needed |
| Seven-step move to a gMSA; blank password; delete old (differs from dMSA page) | NPI Ch06 | covered and cited | hand procedure with commands in this guide, Migration A |
| Kerberos delegation on a gMSA (`Set-ADAccountControl`) | — | missing | NPI Ch06 verified facts; this guide, special cases |
| dMSA overview, set-up, FAQ, migration limits, events 307–309 | NPI Ch06; Book 02 Ch08/Ch09 | covered and cited | hand procedure in this guide, Migration B |
| Four kinds of on-premises service account (gMSA, sMSA, computer, user); virtual accounts | Book 02 Ch08 (user, sMSA, gMSA, dMSA); Book 06 Ch01 (virtual) | covered, partly | Book 02 Ch08 sentence added; this guide's comparison |
| Find user accounts used as services (SPN, delegation, password never expires) | Book 02 Ch09 discovery script | covered uncited | cited in Book 02 Ch08 and NPI guide Step 1a |
| Govern on-premises service accounts (lifecycle, deprovision) | NPI guide Step 6 | covered in the program's own words | cited in this guide A7 |
| Microsoft Entra Domain Services: custom OU, pre-created KDS root key | — | missing | NPI guide Step 2; this guide, special cases |
| gMSAs for Windows containers (credential spec; per-environment gMSAs; non-domain-joined hosts) | — | missing | this guide, special cases; question for the program owner |
| Cloud Sync agent gMSA (`provAgentgMSA$`, custom gMSA, schema 2012, restricted permissions) | Book 03 Ch05; Book 02 Ch06 verification | covered, partly | Book 03 Ch05 extended; this guide, special cases |
| Entra Connect Sync ADSync account (VSA default, gMSA with remote SQL, set only at install) | — | missing | this guide, special cases |
| SQL Server gMSA support (2014 standalone, 2016 FCI and AG); quick validation checklist | Book 06 Ch01, Ch11 (SPN) | covered, partly | Book 06 Ch01 extended; this guide A1, A4, A5, special cases |
| AD FS farm gMSA (default container, HOST SPN) | — | missing | this guide, special cases |
| Scheduled task with a gMSA (`New-ScheduledTaskPrincipal -LogonType Password`) | Book 02 Ch08; Book 10 App. B | covered (that tasks support gMSAs) | command in this guide A5 |
| Comparison with Entra workload identities; migration to them | Book 02 Ch09 matrix; NPI guide Step 2; NPI Ch05 | covered and cited | one comparison table and Migration C in this guide |

## Claims log

| # | Claim (short) | Where | Verdict | Source |
|---|---|---|---|---|
| 1 | Four kinds of on-premises service account (gMSA, sMSA, computer, user); deprovision order ends in delete after a business-policy wait | Comparison; A7 | verified | `sam-govern` |
| 2 | sMSA, gMSA, dMSA and virtual accounts; who manages each password; gMSA interval set only at creation through `ManagedPasswordIntervalInDays`; dMSA secret derived from the machine account | Comparison; A3 | verified | `sam-understand` |
| 3 | Service accounts shouldn't be in privileged groups; one account per service; computer accounts can't be audited per service; a gMSA can serve one server | Comparison; Rules; Decision path | verified | `sam-onprem` |
| 4 | User accounts used as services: find by delegation, SPN, password never expires (commands); not recommended; consider moving to Azure | A1; Decision path | verified | `sam-user` |
| 5 | sMSA: one server, not across domains; 240-byte password; 30-day default, tuned by machine account password age policy | Comparison | verified | `sam-smsa` |
| 6 | gMSA: 240-byte random, 30-day rotation; use unless unsupported (failover clustering), then sMSA, then user; test before production; privileged groups a security issue; seven-step move ending in delete; blank password | Comparison; Decision path; A5–A7; Rules | verified | `sam-entra-gmsa` |
| 7 | gMSA prerequisites; Event ID 4004; forest-unique names; outbound-only variant; interval only at creation; `Test-ADServiceAccount`; delegated create right; Account Operators lack it by default; install; uninstall; failover clusters | A2–A5; C5; Special cases | verified | `sam-gmsa-manage` |
| 8 | Always configure AES for managed service accounts | A3 | verified | `sam-gmsa-overview` |
| 9 | KDS: up to 10-hour wait; `Add-KdsRootKey -EffectiveImmediately`; re-created key cached, restart KDC; backdated key for single-DC test environments | A2; Dangers | verified | `sam-kds` |
| 10 | One KDS root key per forest, more than one makes gMSAs fail after rotation; backdated key not for production; delegated create right; separate gMSAs per environment; hosts' group; restart for membership; non-domain-joined hosts with `ccg.exe` and a portable user account; credential spec; containers register no SPNs | A2–A4; Special cases; Questions | verified | `sam-containers` |
| 11 | gMSA delegation set with `Set-ADAccountControl` and `msDS-AllowedToDelegateTo`; no Delegation tab | Special cases | verified | `sam-kcd` |
| 12 | dMSA: machine-bound; gMSA password not machine-bound and can be stolen; helps prevent Kerberoasting; limits (no MSA/gMSA; 14/28 days; 10-hour renewal sites; RWDC; unconstrained delegation; every machine must support); what Start- and Complete- change; state 1 and 2 | Comparison; B | verified | `sam-dmsa-overview` |
| 13 | dMSA set-up: Domain or Enterprise Admins or equivalent; create with `-CreateDelegatedServiceAccount` AES256; start; registry value; restart services; complete; never delete; update retrievers by hand for multi-device; undo; reset; events 307–309 | B | verified; the guide restarts only the one service, as Chapter 06 does | `sam-dmsa-setup` |
| 14 | `Set-ADUser` and `Set-ADServiceAccount` `-ServicePrincipalNames` with `@{Add=…}` / `@{Remove=…}` | A5 | verified (cmdlet references) | `sam-set-aduser`, `sam-set-adsa` |
| 15 | `setspn -L DOMAIN\gMSA$`; each SPN one owner | A5 | verified | `sam-sql-spn`; Book 02 Ch11 |
| 16 | SQL quick validation: `sc.exe qc`, `Get-ADServiceAccount -Properties PrincipalsAllowedToRetrieveManagedPassword`, `Test-ADServiceAccount` True, `sc.exe qmanagedaccount` TRUE | A1; A4; A5; Special cases | verified | `sam-sql-gmsa` |
| 17 | `sc.exe config obj= password=`; the API's password must be NULL for a managed service account | A5; What couldn't be verified | verified; the two pages differ, recorded | `sam-sc-config` |
| 18 | Scheduled task principal: `New-ScheduledTaskPrincipal -UserId DOMAIN\gmsa$ -LogonType Password`; `Set-ScheduledTask -Principal` | A5 | verified (Learn sample) | `sam-task` |
| 19 | IIS application pool: `processModel.userName`, `password`, `identityType = 3`, `Set-Item` | A5 | verified (Learn sample, user and password); the gMSA end to end isn't on Learn, recorded | `sam-iis` |
| 20 | Entra DS: custom OU, not AADDC Users/Computers; KDS root key pre-created, can't create or view | Special cases | verified | `sam-aadds` |
| 21 | Cloud Sync agent: `provAgentgMSA$` or custom gMSA; Domain/Enterprise Admin to create; schema 2012; `Set-AADCloudSyncRestrictedPermissions` | Special cases | verified | `sam-cloudsync`, `sam-cloudsync-cmdlets` |
| 22 | Entra Connect: VSA default; gMSA recommended with remote SQL; service account set only at first installation | Special cases | verified | `sam-connect` |
| 23 | SQL Server: gMSA for standalone from 2014; FCI and AG from 2016 | Special cases | verified | `sam-sql-accounts` |
| 24 | AD FS: gMSA supported; default `CN=Managed Service Accounts` container; `HOST/<adfs_service_name>` SPN | Special cases | verified | `sam-adfs` |
| 25 | Managed identities: system- vs user-assigned; lifecycle; no extra cost; MSAL/Azure.Identity; managed identity as a federated credential | Comparison; C1 | verified | `sam-mi-overview` |
| 26 | `az identity create`, `az identity show --query principalId`, `az role assignment create --assignee-object-id --assignee-principal-type ServicePrincipal` | C1 | verified (Learn CLI sample) | `sam-mi-cli` |
| 27 | Arc: system-assigned identity named like the server; 90-day certificate renewed at 45 days; *Hybrid agent extension applications* group; reconnect to replace a compromised identity | Comparison; C2 | verified | `sam-arc-identity` |
| 28 | Graph app role to an Arc host's identity with `New-MgServicePrincipalAppRoleAssignment` | C2 | verified (Learn sample, shortened to one permission) | `sam-arc-graph` |
| 29 | Credential order: managed identity, platform identity, certificate from a trusted CA in a vault; don't use secrets | Comparison; Rules; C | verified | `sam-app-cred` |
| 30 | Certificate in production from a well-known CA, managed in Key Vault; `az ad app credential reset --cert @file --append`; `az ad app create`; `az ad sp create --id` | C3 | verified | `sam-app-cert`, `sam-az-ad` |
| 31 | Federated credential with `az ad app federated-credential create --parameters credential.json`; fields | C4 | verified | `sam-wif-create`; Chapter 05 |
| 32 | Agent identity: special service principal from a blueprint; no credentials of its own | Comparison | verified | `sam-agent` |

## Restated from the books (by link)

| # | Claim | Where | Book |
|---|---|---|---|
| R1 | Server standard: 2016 gone by January 12, 2027, 2019 minimum, as the workbook's planning assumption | How to read | Book 00, Chapter 01 |
| R2 | Two owners, a federal-employee sponsor; 30-day parallel run; disable, then delete through decommission | Rules; A6–A7 | Non-Person Identity guide, Steps 1f, 5 and 6 |
| R3 | Dispositions `Retire`, `Replatform`, `Keep`, `KeepKerberos`; end-date bounds D08 and program G5 | Decision path | Developer workbook, Chapters 03 and 06 |
| R4 | Federated credential and managed identity facts | Comparison; C4 | Developer workbook, Chapter 05 |
| R5 | Workload ID Premium licensing | Comparison; What couldn't be verified | Book 04, Chapter 05 |
| R6 | Agent ID licensing and government clouds | Comparison | Book 17, Chapter 04 |
| R7 | KSI mapping and control rows | Evidence | Non-Person Identity guide, Evidence; Chapter 06 |

## Where Learn's pages differ

- **Deleting the old account.** The Entra page's move to a gMSA ends by deleting it; the dMSA set-up page says never to. The guide disables and leaves deletion to the decommission process (Chapter 06, research gaps row 55).
- **The backdated KDS root key.** The KDS page reserves it for a single-DC test environment and the containers page says not to use it in production, while the dMSA set-up prerequisites and AD FS's *Configure a federation server* offer it without that caveat. The guide never uses it in production.
- **`msDS-DelegatedMSAState` = 3** is set on the dMSA set-up page with a parameter `Set-ADServiceAccount` doesn't have (Chapter 06, research gaps row 51); the migration path doesn't need it.
- **`sc.exe config` password.** The reference says a password is required for accounts other than LocalSystem; the SCM API says it must be NULL for a managed service account. The guide checks the outcome with `sc.exe qmanagedaccount`.

## Review

`review-status: pending`. The guide waits for the owner's review; it isn't approved here.

## Zero Trust closure, Phase 4 (November 11, 2026)

**Follow-up: sending mail from a gMSA workload.** New section `#mail-from-gmsa` (steps M1 to M4), placeholders, an evidence row, two dangers, a checklist line and three items under What couldn't be verified. Every Learn page below was read on November 11, 2026, through the Microsoft Learn documentation service.

| # | Claim (short) | Where | Verdict | Source | Checked |
|---|---|---|---|---|---|
| M-1 | Microsoft Identity Manager with managed accounts asks for a different user for Exchange; LogonUser doesn't work for managed accounts | Intro | verified; the general "a gMSA has no mailbox" is marked *(inference)* | `sam-mim-gmsa` | Nov 11, 2026 |
| M-2 | Basic-auth client SMTP submission scheduled for deprecation, not compatible with security defaults; HVE (internal), ACS Email, or on-premises relay recommended; Graph named as an alternative | Intro; M4 | verified | `sam-mfd` | Nov 11, 2026 |
| M-3 | Graph `sendMail`: `Mail.Send` application permission; global service; `202 Accepted` isn't delivery; `Send-MgUserMail` sample | M3; availability table | verified | `sam-sendmail` | Nov 11, 2026 |
| M-4 | RBAC for Applications: replaces Application Access Policies; Organization Management and Exchange Administrator; `New-ServicePrincipal`, `New-ManagementScope`, `New-ManagementRoleAssignment -App -Role "Application Mail.Send" -CustomResourceScope`, `Test-ServicePrincipalAuthorization`; union with Entra grants; `MemberOfGroup`, nested members out of scope; 30-minute to 2-hour cache; don't use App registrations IDs | M3 | verified; the page states no cloud availability, so GCC is "not yet specified" | `sam-app-rbac` | Nov 11, 2026 |
| M-5 | SMTP relay support in Exchange Online: GCC | Availability table | verified | `sam-exo-gov` | Nov 11, 2026 |
| M-6 | HVE: internal recipients only, 50 recipients a message, OAuth recommended; Microsoft 365 Worldwide only, other clouds under evaluation | Availability table; M4 | verified | `sam-hve` | Nov 11, 2026 |
| M-8 | Receive connector: `Integrated` = NTLM and Kerberos; Client usage type includes it; `ExchangeUsers` = authenticated users with submit and relay | M1 | verified | `sam-rc` | Nov 11, 2026 |
| M-9 | `New-ReceiveConnector -Custom -Bindings -RemoteIPRanges -AuthMechanism -PermissionGroups` | M1 | verified (Learn syntax; values the guide's) | `sam-rc-custom` | Nov 11, 2026 |
| M-10 | Exchange requires Send As to send from a shared mailbox; `Add-ADPermission -ExtendedRights "Send As"`; verify with `Get-ADPermission` | M1 | verified | `sam-sendas-ts`, `sam-sendas` | Nov 11, 2026 |
| M-11 | Anonymous relay: dedicated Front End Transport connector limited to listed hosts; anonymous versus externally secured; commands and verification | M2 | verified; choosing the anonymous method is restated as design (risk-based) | `sam-relay` | Nov 11, 2026 |
| M-12 | `Connect-ExchangeOnline`: no `-ExchangeEnvironmentName` needed for GCC | M3 | verified | `sam-exo-connect` | Nov 11, 2026 |
| M-13 | `Connect-MgGraph -ClientId -TenantId -CertificateThumbprint`; certificate from the user or machine store | M3 | verified | `sam-mg-connect` | Nov 11, 2026 |
| M-14 | Arc: local token endpoint; only Administrators and *Hybrid agent extension applications* | M3 | carried from row 27 | `sam-arc-identity` | Nov 9, 2026 |
| M-15 | A gMSA submitting SMTP over Integrated Windows authentication; `Connect-MgGraph -Identity` on an Arc agent | M1; M3 | unverifiable on the pages read; listed under What couldn't be verified | — | Nov 11, 2026 |

**Conventions (Book 00, Appendix D).** New section `#sam-control-states`: G-01 control states, G-02 How-template coverage (pilot filled as design guidance; emergency access not applicable with the reason), G-07 change safety (rings 0 to 3, backout triggers as design guidance), G-08 assessment mapping. G-06: the evidence checklist ends `#evidence`. G-05: no "must" relabeled; the remaining uses are product constraints (SPN ownership, federated credential matching, AD FS container, a user-assigned identity's deletion) or questions in the decision table. G-03: every product claim already carried a date of Nov 9, 2026; the new mail claims are dated Nov 11, 2026 above.

## Revision 2026-11-13 — dMSA requirements, BadSuccessor and AES keys

Mike's approval, Nov 13, 2026 (Windows Server 2025 retirements research). Sources read Nov 13, 2026.

| # | Claim | Where | Verdict | Source | Checked |
|---|---|---|---|---|---|
| W-01 | At least one discoverable WS2025 DC; schema extension alone isn't enough; Learn names no functional level | Migration B limits | verified (FAQ); "names no functional level" checked against the overview, set-up and FAQ pages | `sam-dmsa-faq` | Nov 13, 2026 |
| W-02 | Credential Guard protecting a dMSA stops unconstrained delegation | Migration B limits | verified | `sam-dmsa-overview` | Nov 13, 2026 |
| W-03 | CVE-2025-53779: WS2025 only; Aug 12, 2025; KB5063878 and hotpatch KB5064010; write access to `msDS-groupMSAMembership` and `msDS-ManagedAccountPrecededByLink`; could gain domain administrator privileges | Who may create a dMSA | verified (MSRC data) | `sam-cve-53779` | Nov 13, 2026 |
| W-04 | BadSuccessor mechanics; any domain with one WS2025 DC exposed; generic create-child also creates a dMSA; 5136/5137 auditing | Who may create a dMSA | non-Microsoft source (Akamai), labeled in the text; Learn has no guidance on the create right | `sam-badsuccessor` | Nov 13, 2026 |
| W-05 | dMSAs created by Domain Admins only; the gMSA delegated create right doesn't extend to dMSAs | Who may create a dMSA | restated-as-design (WD-154, decision 3) | WD-154 | Nov 13, 2026 |
| W-06 | KB5073381 phases; events 202/204/207/209 mean no AES keys | B0 | verified | `sam-kb5073381` | Nov 13, 2026 |
| W-07 | A password change creates AES keys; `List-AccountKeys.ps1`; ticket types 0x11/0x12 AES, 0x17 RC4 | B0 | verified | `sam-rc4-detect` | Nov 13, 2026 |
| W-08 | Learn doesn't say whether a dMSA migration repairs an account without AES keys; don't reset the password during migration | B0 | verified (absence checked on the three dMSA pages; FAQ for the reset rule) | `sam-dmsa-faq` | Nov 13, 2026 |
| W-09 | The `Get-WinEvent` filter (provider name matched as `Kdc` or `Key-Distribution`) | B0 | unverifiable without a domain: KB5073381 names the source "Kdcsvc"; the filter matches either provider name. Test in the test domain | — | Nov 13, 2026 |

## Managed service account standard, 2026-11-20

Added at the program owner's request of November 20, 2026 for a gMSA standardization process using ServiceNow, SailPoint and Microsoft tools, after the Phase 1 comparison of every page that covers managed service accounts. Program rules are decisions WD-159 to WD-170. Every source below was read on November 20, 2026.

| # | Claim (short) | Where | Verdict | Source |
|---|---|---|---|---|
| S1 | `New-ADServiceAccount -Path` takes any OU and defaults to the Managed Service Accounts container; `-ManagedPasswordIntervalInDays` is read-only after creation; `-RestrictToOutboundAuthenticationOnly`; `-KerberosEncryptionType` | Standard settings; A3 | verified | `sam-new-adsa` |
| S2 | The Entra "Secure gMSAs" page says gMSAs must be in the Managed Service Accounts container: differs from S1; the workbook recommends an OU (WD-161) and cites both | Standard settings | verified; the two pages differ, recorded | `sam-entra-gmsa`, `sam-new-adsa` |
| S3 | `Move-ADObject -Identity -TargetPath` | A7 | verified (cmdlet reference) | `sam-move-adobject` |
| S4 | `dsacls /G <principal>:CC;<object type>` grants create child for one object class; Learn gives no gMSA-specific delegation steps, so the combination is design guidance, run in the test domain first | Set it up once | verified (command reference); combination not on Learn, recorded | `sam-dsacls` |
| S5 | Defender for Identity's Service Accounts page discovers gMSA, sMSA and user accounts with an SPN and a password that never expires; Type gMSA, sMSA or User; tags; classification rules | Set it up once; S7 | verified | `sam-mdi-sa` |
| S6 | Defender for Identity posture assessments *Identify service accounts in privileged groups*, *Remove Stale Service Accounts* (90 days), *Unsecure account attributes* | Settings; S7 | verified | `sam-mdi-posture` |
| S7 | *Log on as a service*: minimize the accounts granted it; *Deny log on as a service* wins (archived page); a gMSA must be in the policy where it's configured (Defender for Identity directory service account page) | S5 | verified (archived page and a product page) | `sam-logon-service` |
| S8 | SailPoint's Active Directory connector supports MSA and gMSA objects (aggregate, create, update, delete); reading `msDS-GroupMSAMembership` needs IQService with the AD PowerShell module | Set it up once | verified (vendor documentation) | `sam-sp-ad` |
| S9 | SailPoint Machine Identity Security: owner by attribute mapping; none when several identities match; owners review in certifications; licensing not stated | Set it up once | verified; licensing not yet specified | `sam-sp-mis` |
| S10 | AC-2(1), AC-2(3), AC-2(4), AC-5 and their Moderate baseline | Machines run the steps | verified (OSCAL baseline profiles, release 5.2.0) | `sam-80053` |
| S11 | KSI-IAM-AAM *Automating Account Management* and KSI-SVC-ASM *Automating Secret Management*; each step's indicators from Book 13, Appendix A's rows, re-read the same day | Machines run the steps; the steps | verified | `sam-ksi` |
| S12 | CISA ZTMM v2.0: automation and orchestration is a cross-cutting capability; Identity's optimal stage automates orchestration of all identities | Machines run the steps | verified | `sam-ztmm` |
| S13 | The page counted eleven kinds of service identity; the table has twelve rows (and the deck said twelve) | In this guide | corrected | — |

**Not verified, so not used.** ServiceNow's Microsoft Active Directory spoke actions and a CMDB class for service accounts: ServiceNow's documentation pages couldn't be read on November 20, 2026, and the standard doesn't depend on either. SailPoint's export field names for access requests and certification decisions: not stated on the pages read; the kit's Chapter 12 reads its own import format.

## Journey diagram and decision-path fixes, 2026-11-22

Mike's approval, November 22, 2026: "Yes, add it and fix all seven." Learn pages re-read November 22, 2026: the dMSA overview (updated February 16, 2026), Setting up dMSAs (updated September 15, 2025), Secure standalone managed service accounts (updated February 26, 2026), Manage group Managed Service Accounts (updated April 21, 2026) and Service accounts in Windows Server (updated September 16, 2026).

| # | Fix | Where | Verdict | Source |
|---|---|---|---|---|
| J-00 | The journey diagram (`fig-sam-journey`) added at the end of "How to read this guide"; its source, `service-account-journey.flow.yaml`, matches the fixed decision path and standard | How to read this guide | added; PNG checked by eye after the re-render | — |
| J-01 | Questions 7 to 9 were unreachable under "first yes wins", because question 6 caught every remaining Kerberos workload. The exception checks (already a gMSA or dMSA: `Keep`; no managed account or unconstrained delegation: `KeepKerberos`) now come before the dMSA and gMSA questions (5 and 6, then 7 and 8); question 9, the island, is asked for every target from questions 5 to 8. Dispositions unchanged | The decision path; diagram; Module 12's summary line | corrected (design guidance) | `sam-dmsa-overview` (unconstrained delegation stops after a dMSA migration) |
| J-02 | `KeepKerberos` end date: question 6 said "no later than D08" and the settings table "recorded by D08, never later than G5". Both now follow WD-165: recorded by D08, never later than program G5 or the island's end of life; the settings row notes that Chapter 03's check (NPI-MAT-05) also flags a `KeepKerberos` end date after the legacy-authentication end date D08 sets | The decision path; the standard's settings | corrected to WD-165; the kit's stricter check recorded, not changed | WD-165; program master schedule (D08, G5) |
| J-03 | S10, the rules, the settings' delete row, the evidence table and the checklist now say an account superseded by a dMSA stays disabled and is never deleted; an account a gMSA replaced keeps the 90-day delete | Rules; settings; S10; evidence; checklist | verified: Learn's set-up page warns never to delete the original service account when finalizing the migration | `sam-dmsa-setup` |
| J-04 | Hybrid workloads: question 4 now says a workload that also needs Kerberos takes the Entra identity for cloud calls and goes on to questions 5 to 8 for Kerberos, two dispositions; the paragraph below the table says the same | The decision path | design guidance, consistent with Migration C's opening | — |
| J-05 | New step "An sMSA to a gMSA" in Migration A: Learn has no conversion cmdlet; a gMSA uses the same APIs as an sMSA; a gMSA answers the sMSA's one-server and one-domain limits; an MSA can't be migrated to a dMSA; Learn's find command; `Set-ADServiceAccount` for the SPN move; `Uninstall-ADServiceAccount` on the host | Migration A | verified (each fact); the replacement procedure is design guidance | `sam-smsa`, `sam-gmsa-manage`, `sam-dmsa-overview`, `sam-set-adsa` |
| J-06 | B3 now uses Learn's terms: at least two ticket lifetimes, "equivalent to 14 days", after the security descriptor changes; four ticket lifetimes (28 days) in the start state recommended; the default ticket renewal time of 10 hours. "Four 7-day ticket lifetimes" removed: Learn gives the days, not a 7-day lifetime. The 30 days are stated as the program's choice (WD-124). Chapter 06's same sentence fixed | B3; Chapter 06 | corrected | `sam-dmsa-overview` |
| J-07 | The request step made consistent: S1 in the access management tool, SailPoint approves (S3), ServiceNow holds the change record and never approves. S1 no longer says Chapter 12 checks a request before SailPoint's approvers see it (Chapter 12's code checks approved requests, NPI-STD-01); "an approved change record" in the rules, the pilot row and the change window now reads "a request SailPoint approved, under its ServiceNow change record" | Rules; S1; S3; How-template coverage; change safety | corrected | WD-162; Chapter 12's `NpiGmsaStandard` |

## Figures (November 22, 2026)

| Figure | Where | Verdict | Source |
|---|---|---|---|
| Figure `msa-standard-lifecycle`: steps S1 to S11 and who runs each, as in "Who does what" and "The steps"; colored by whether a person or a machine acts | The managed service account standard, The steps | restated-as-design | This guide's steps table (WD-159 to WD-170); Learn, "Secure group managed service accounts" |

## End dates follow WD-165 in the kit (November 22, 2026)

The owner chose "Rule 1" on November 22, 2026.

| # | Fix | Where | Verdict | Source |
|---|---|---|---|---|
| J-02a | J-02 recorded Chapter 03's stricter `KeepKerberos` check (an end date after D08 flagged). The kit now follows WD-165 (NPI-MAT-05 and NPI-KRB-06 bound every account that stays by program G5, or the island's end of life where D11 keeps one), so the settings row's note on the stricter check is replaced by one naming both checks | The standard's settings, "End date, if kept" | corrected; the rule itself is unchanged | WD-165; owner decision, November 22, 2026 |

## Who creates gMSAs follows WD-163 (November 24, 2026)

| # | Claim (short) | Where | Verdict | Source |
|---|---|---|---|---|
| J-08 | "Questions for the program owner", item 3, still gave the delegated create right to the identity engineers (WD-154). Since WD-163 the pipeline's own gMSA holds it and runs the approved Chapter 06 plan after SailPoint approves; a person runs the dMSA steps, `Uninstall-ADServiceAccount` and every delete | Questions for the program owner | corrected to WD-163; WD-154's history kept | WD-154; WD-163 |

## CyberArk and managed service accounts (November 24, 2026)

Mike asked on November 24, 2026 for CyberArk's part in the gMSA process to be researched and drafted. CyberArk's pages were read in a browser on November 24, 2026; docs.cyberark.com refused the automated fetch.

| # | Claim (short) | Where | Verdict | Source |
|---|---|---|---|---|
| J-09 | The certificate platform (Trust Protection Foundation - Self-Hosted) can use a gMSA for its database owner and operational database accounts, entered as `<domain>\<account>$`, with the password field disabled; the gMSA must be provisioned and replicated first (up to a full business day) | CyberArk and managed service accounts | supported by the source | CyberArk, "Using Group Managed Service Accounts (gMSAs)", 25.3 |
| J-10 | The CPM changes a Windows account's password in every Windows service that uses it, can restart the service, and uses Kerberos for a domain target | CyberArk and managed service accounts | supported by the source | CyberArk, plugins, "Windows Services" |
| J-11 | The Windows service account scan covers Windows services, COM+ applications, IIS anonymous user, scheduled tasks and IIS application pools | CyberArk and managed service accounts | supported by the source | CyberArk, "Automatically manage the full life-cycle of accounts" |
| J-12 | Removing a moved workload's usage, keeping the account vaulted until its delete, never onboarding a managed account, and vaulting a `KeepKerberos` account until its end date | CyberArk and managed service accounts; Who does what | design guidance; CyberArk's pages don't mention managed accounts | the program's PAM book (CyberArk vaults standing service accounts); WD-167 |
| J-13 | The Microsoft Azure Application Keys plugin rotates an Entra app registration's client secret through Graph (`addPassword`, `removePassword`), stores the new value in the vault, signs in as its own app registration with a client secret, and needs `Application.ReadWrite.OwnedBy` with ownership of each target, or `Application.ReadWrite.All`; CyberArk warns that an owner of a privileged app can add credentials to it | CyberArk across the migration (client secrets) | supported by the source | CyberArk, plugins, "Microsoft Azure Application Keys" |
| J-14 | The plugin doesn't fit three program rules: no new client secrets, an owner can act as the app, and an excepted secret is never renewed without its owner's approval; recommendation: excepted secrets stay in Key Vault, the plugin isn't used (open question 4) | CyberArk across the migration; Questions for the program owner | design guidance, consistent with Book 13, Chapter 14 and Book 04, Chapter 05 | Book 13, Chapter 14, "Secrets governance"; Book 04, Chapter 05 |
| J-15 | The strategy table: CyberArk's part for each identity in the guide; a certificate on an app registration belongs to CyberArk Certificate Manager and Key Vault, not the privileged access manager (Book 04, Chapter 05's table); the standard's subsection keeps only the hand-offs, and the dMSA hand-off waits for B3 because an undo puts the workload back on the original account | CyberArk across the migration; CyberArk hand-offs; A5; A7 | design guidance | Book 04, Chapter 05; Learn's dMSA pages (B3) |
| J-16 | New table "Passwords, certificates or neither": an SPN is a name, not a credential, registered on only one account (Learn); an SPN mapped to the wrong account fails, one not found falls back to NTLM (Learn, SQL Server); a SQL Server's TLS certificate belongs to the host, the gMSA gets read access to its key, and the certificate platform installs and renews it (Book 06, Chapter 22); no certificate in the table is held in CyberArk's vault. Learn's pages read don't say how a ticket is encrypted, so the guide doesn't either | Passwords, certificates or neither | supported by the sources; the vault statement is design guidance | Learn, "Service principal names"; Learn, "Register a Service Principal Name for Kerberos Connections"; Book 06, Chapter 22; the hybrid credentials explainer; Book 13, Chapter 14 |

## SPNs and service accounts (November 24, 2026)

Mike asked on November 24, 2026 how much the guide explains the relationship between SPNs and service accounts, then for an explainer. Learn's pages were read on November 24, 2026.

| # | Claim (short) | Where | Verdict | Source |
|---|---|---|---|---|
| J-17 | An SPN is a unique identifier of a service instance, associated with the account the service signs in as, registered on only one account; a client can request authentication without knowing the account's name | SPNs and service accounts | supported by the source | Learn, "Service principal names" |
| J-18 | The SPN form `<service class>/<host>:<port>/<service name>`, class and host required; the client composes it | SPNs and service accounts | supported by the source | Learn, "How Clients Compose a Service's SPN" |
| J-19 | An SPN on the wrong account fails; one not found falls back to NTLM; "Validated write to service principal name" lets the service register its own | SPNs and service accounts | supported by the source (SQL Server's page) | Learn, "Register a Service Principal Name for Kerberos Connections" |
| J-20 | `setspn -S` verifies no duplicates before adding; `-X` searches for duplicates; `-L`, `-Q` | SPNs and service accounts | supported by the source | Learn, "Setspn" |
| J-21 | Kerberoasting: attackers enumerate SPNs, request service tickets, extract hashes for an offline brute-force attack; Defender for Identity advises long, complex passwords for accounts with SPNs; the dMSA overview names Kerberoasting as common with traditional accounts | SPNs and service accounts | supported by the sources. Learn's pages read don't say how a ticket is encrypted, so the guide doesn't | Learn, Defender for Identity classic alerts (2410); dMSA overview |
| J-22 | The SPN owner's duties (confirm users of each SPN, approve a move, answer when Kerberos breaks, see it removed at retirement); the requirement itself is Chapter 03's NPI-MAT-06 | SPNs and service accounts | design guidance | Chapter 03; Chapter 06 |
| J-23 | A5 said "each SPN must have exactly one owner"; it now says one account, to keep "owner" for the person | A5 | wording corrected | Learn, "Service principal names" |

## One track, two guides (November 24, 2026)

| # | Change | Where | Verdict | Source |
|---|---|---|---|---|
| J-24 | The guide is marked as part of the Non-Person Identity track (a line under the title, a "Which guide?" box, a "Non-Person Identity" group in the site's guide navigation); the rules section says the implementation guide sets them; the checklist is the per-account one. The title is unchanged: three narrated decks and other pages quote it | Top of the guide; the program's rules; Checklist | added | Mike, November 24, 2026 |
| J-25 | A table of common SPN service classes (`MSSQLSvc`, `HTTP`, `HOST` and mapped classes, `ldap`, custom); LocalSystem and NetworkService act as the computer on the network; `ldap/` can be mapped to `host/`; IIS kernel-mode authentication on by default, not to be disabled with Kerberos and a custom pool identity | SPNs and service accounts | supported by the sources; the "where it matters" column is design guidance | Learn, "LocalSystem Account", "NetworkService Account", "SPN-Mappings attribute", IIS "Windows Authentication" |
| J-26 | `useAppPoolCredentials` and which account decrypts an IIS ticket: only in Microsoft's archived 2011 guidance; listed under what couldn't be verified, with a `klist` test after A5 | What couldn't be verified | archived source only | Microsoft archived blog, "Kernel-mode authentication" |
| J-27 | Delegation: `msDS-AllowedToDelegateTo` "contains a list of Service Principal Names"; resource-based delegation is set on the back-end account (`PrincipalsAllowedToDelegateToAccount`); A5 now checks both and carries them to the gMSA (`Set-ADServiceAccount -Add`, `Set-ADAccountControl -TrustedToAuthForDelegation`, `Set-ADComputer -PrincipalsAllowedToDelegateToAccount`); unconstrained delegation stops the move (question 6). Chapter 06's plan writes no delegation, so these are a person's step | SPNs and service accounts; A5; placeholders | supported by the sources; the person's step is design guidance | Learn, "ms-DS-Allowed-To-Delegate-To attribute", "Kerberos Constrained Delegation Overview", "Set-ADServiceAccount", "Set-ADAccountControl" |

## AWS GovCloud (US) and OCI rows (November 24, 2026)

| # | Claim (short) | Where | Verdict | Source |
|---|---|---|---|---|
| J-28 | AWS and OCI rows in "Passwords, certificates or neither" and "CyberArk across the migration" (WD-171) | Both tables | supported by the implementation guide's sources (R-24d to R-24i); the "who manages it" column is design guidance | Implementation guide, 1g and 1h |
| J-29 | CyberArk's AWS access keys plugin verifies and changes keys, "works with standard and government cloud environments", and lists `us-gov-west-1` (not `us-gov-east-1`) among its Region codes; the guide doesn't use it, for the same reasons as the Azure plugin. No OCI key plugin was found in the plugin index | CyberArk across the migration | supported by the source (read in a browser) | CyberArk, plugins, "AWS access keys" |

## Zero Trust, SASE and NTLM (November 24, 2026)

| # | Change | Where | Verdict | Source |
|---|---|---|---|---|
| J-30 | The program's rules add WD-027's NTLM backstop (April 1, 2027) for service accounts; the "Which guide?" box names the third guide | The program's rules; Which guide? | added (Mike chose "Apply WD-027") | WD-027 |
| J-31 | A blank line split the passwords table and the CyberArk table, so their AWS and OCI rows rendered outside the tables; removed | Passwords, certificates or neither; CyberArk across the migration | fixed | — |

## A new gMSA for a new workload (November 24, 2026)

Mike approved adding the section (relayed by the gMSA standardization session, November 24, 2026: "Yes, do both that way"). It restates the guide's own steps and adds no new Learn fact; each footnote is one the guide already carries.

| # | Change | Where | Verdict | Source |
|---|---|---|---|---|
| J-32 | New section: a gMSA for a workload with no old account, S1 to S6 by the standard; A3's outbound-only command with `-Path`, the 30 days and AES256; A4's install and test; A5's workload commands; no delegation, no SPN move, no parallel run, nothing to disable | A new gMSA for a new workload | added | Learn: Manage gMSAs; gMSA overview; KDS root key; gMSAs for Windows containers; sc.exe config; assessment tasks; IIS PowerShell snap-in; Secure gMSAs |
| J-33 | An SPN only when the new workload needs one: the gMSA isn't outbound-only, the reason is recorded, and `setspn -S` registers the SPN after checking for a duplicate; `setspn -L` confirms it | A new gMSA for a new workload, step 5 | added | Learn: Setspn (`-S`, `-L`); Troubleshoot SQL Server Kerberos with gMSAs (`setspn -L`) |
| J-34 | Chapter 06's one-account plan (`New-NpiKrbGmsaPlan`) creates a gMSA that replaces no account; its dry run skips the create with "KDS root key Missing" in a forest with no key, and would send `New-ADServiceAccount` once one exists | A new gMSA for a new workload, step 2 | confirmed by running the kit (`tests-m15/NpiFirstGmsa.Tests.ps1`, 9 passed) | examples/non-person-identity |
| J-35 | Name rules: lowercase letters, digits and hyphens; `<app>` from the system's record, starting with a letter, no hyphen; a role suffix only from the list; 15 characters before the `$`, shortened at `<app>` (WD-173) | The standard's settings; the role list | added | Learn: New-ADServiceAccount (`-SamAccountName`, 15 characters or less for older operating systems); Naming conventions in Active Directory (DNS host names: letters, digits, hyphen) |
| J-36 | The Name row's source no longer says Learn states no maximum length: the cmdlet reference recommends 15 characters or less for `-SamAccountName` | The standard's settings, Name | corrected | Learn: New-ADServiceAccount |
| J-37 | Description `SystemId <system-id>; <request-id>; <change-record>`; owners stay in SailPoint and the register; Chapter 06 doesn't set it yet | The standard's settings, Description | added *(design guidance)*; not yet in the kit | Learn: New-ADServiceAccount (`-Description`); WD-173 |
| J-38 | Logon rights on the hosts: Log on as a service or as a batch job only; deny Remote Desktop and local sign-in to every managed service account, by Group Policy | The standard's settings | added | Learn: Log on as a service; Log on as a batch job (Task Scheduler grants it); Deny log on through Remote Desktop Services (all service accounts); Deny log on locally (console only; the program's addition) |
| J-39 | dMSA rows: Domain Admins only; retrievers are the request's hosts, each added during the migration (Event 308), later hosts by hand on a new request; `DelegatedMSAEnabled` by Group Policy | The standard's settings | added | Learn: Setting up delegated Managed Service Accounts (Domain Admins or Enterprise Admins or equivalent; Event 308; several devices updated manually; the registry value) |
| J-40 | SPNs: only those on the request, `<service-class>/<host>[:<port>]`, `setspn -S` after approval | The standard's settings, SPNs | added | Learn: How Clients Compose a Service's SPN |
| J-41 | How SailPoint and ServiceNow enforce the standard: the request form, an Access Request Submitted workflow before approval, the change record's required fields and a data policy, a catalog regex where a catalog is used, a daily saved search, Chapter 12 as backstop (WD-174) | How SailPoint and ServiceNow enforce it | added *(design guidance)*; product features read Nov 25, 2026 | SailPoint: Forms; Machine account requests; Access Request Submitted trigger (the approval-type condition from the developer forum only); Saved Searches; Active Directory connector (MSA and gMSA, no dMSA named). ServiceNow: Define a regex for variables; catalog UI policy actions; Configure change model states; data policies |
| J-42 | Not verified: whether Access Request Submitted fires for a machine account creation request; a saved search's syntax for a name pattern; SailPoint aggregation of dMSAs | How SailPoint and ServiceNow enforce it | open | — |
| J-43 | Tags row replaces the Description row: seven tags as `key=value` pairs in the description with the request and change numbers; owners in AD as a copy of SailPoint; NPI-STD-30 flags a disagreeing tag (WD-175) | The standard's settings, Tags | changed *(design guidance)*; not yet written by Chapter 06 | WD-175 |
| J-44 | `<app>` is the same short name the system uses in Entra and Azure | The standard's settings, Name | added *(design guidance)* | WD-175; Learn, CAF naming |
| J-45 | Migration C: carry the tags as custom security attributes (and Azure resource tags on a user-assigned managed identity), and name the managed identity `id-<app>-<environment>-<region>-<###>` | Migration C | added | Learn: custom security attributes overview; Azure resource tags; CAF naming and abbreviations |

## Revision 2026-11-25 — custom security attributes in GCC (WD-176)

Mike, November 25, 2026: "Lets say no until we can confirm yes." Sources read November 25, 2026.

| # | Change | Where | Verdict | Source |
|---|---|---|---|---|
| J-46 | The Tags row and Migration C: until a tenant check confirms custom security attributes in GCC, the tags go in the service principal's `tags` and `notes`, or a managed identity's Azure resource tags (on the resource for a system-assigned one); custom security attributes once confirmed. Replaces J-45's custom security attributes | The standard's settings, Tags; Migration C | changed *(design guidance)* | WD-176 |

## Revision 2026-11-29 — the pipeline's change rights (WD-185, option 2)

Mike answered "Approve" to WD-185 on November 28, 2026 (PR #887). Sources read November 29, 2026.

**What the search of current content found (origin/main, November 29, 2026).** The roles table and S12 said a person sends a change request's writes while WD-185 was a draft. Set it up once delegated only `DL-gMSA-Creators`'s create right, with no step for the change rights; no other page gave the delegation, so step 5 is new here and the other pages link to it. Placeholders: the deploy kit's `<gmsa-host-group-ou>` (`ad.gmsaRetrieverGroupPath`) names the OU a smoke-test retriever group is created in; it isn't renamed here, and whether a stage's settings point it at `<retriever-group-ou>` is left to the deployment.

| # | Change | Where | Verdict | Source |
|---|---|---|---|---|
| J-47 | The pipeline sends a gMSA's change writes; a person a dMSA's (roles table, the pipeline's rights, S12) | Who does what; The steps | design guidance (WD-185, WD-163) | decision register |
| J-48 | A third OU, `<retriever-group-ou>`, holds only the `DL-gMSA-<app>-Hosts` groups; a new gMSA's group is created there | Placeholders; Set it up once, step 2; A new gMSA, step 2 | design guidance (WD-185) | decision register |
| J-49 | The schema GUIDs: `member` `bf9679c0-0de6-11d0-a285-00aa003049e2`, `servicePrincipalName` `f3a64788-5306-11d1-a9c5-0000f80367c1`, `description` `bf967950-0de6-11d0-a285-00aa003049e2` (System-Id-Guid); `group` `bf967a9c-0de6-11d0-a285-00aa003049e2` and `msDS-GroupManagedServiceAccount` `7b8b558a-93a5-4af7-adca-c017e67f1057` (Schema-Id-Guid) | Set it up once, step 5 | supported by the source | `sam-schema-guids` |
| J-50 | `ActiveDirectoryAccessRule`'s object type is the schema GUID the rule applies to, its inherited object type the child class that can inherit it; `Descendents` covers the children and their descendants, not the object itself | Set it up once, step 5 | supported by the source | `sam-ad-ace` |
| J-51 | The SPN right is the property write, because the validated write permits only SPNs compliant with the DNS host name | Set it up once, step 5 | supported by the source; that a service SPN falls outside it is the program's reading (as in the request pack's MR-17) | `sam-validated-spn` |
| J-52 | The step 5 commands and their expected read-back | Set it up once, step 5 | not run: no test domain yet; *design guidance: run it in the test domain first* | — |

## Revision 2026-11-29 — the pipeline's own account in a Tier 0 OU (WD-187)

Mike chose "Paper + fix repo (Recommended)" on November 29, 2026 (WD-187). Sources read November 29, 2026.

**What the search of current content found (origin/main, November 29, 2026).** Who does what said `gmsa-msapipe` "is itself a gMSA in the service-account OU"; Set it up once, step 4 created `DL-gMSA-msapipe-Hosts` without an OU, and step 5 moved every `DL-gMSA-*-Hosts` group from `<groups-ou>` into `<retriever-group-ou>`, the pipeline's own included. Book 02, Chapter 08 created `gmsa-fmpassess` in `<service-account-ou>` and its group in `<groups-ou>`; Module 15's Lab 2 created the pipeline's gMSA in the service-account OU. No page named a Tier 0 OU for service accounts, so `<tier0-service-account-ou>` is new here and the other pages link to WD-187. No page contradicts it beyond those placements, which this revision moves.

| # | Change | Where | Verdict | Source |
|---|---|---|---|---|
| J-53 | The pipeline's gMSA, the assessment gMSA and their two host groups sit in `<tier0-service-account-ou>`, with no pipeline entry; a Tier 0 administrator changes them by hand | Placeholders; Who does what; Set it up once, steps 2, 4 and 5 | design guidance (WD-187) | decision register |
| J-54 | The enterprise access model enforces the hierarchy "to prevent control of higher planes from lower planes", and Tier 0 becomes the control plane | Who does what | supported by the source | `sam-eam` |
| J-55 | Step 5 moves only the applications' retriever groups, and the new read-back expects no pipeline entry in the Tier 0 OU and the four objects inside it | Set it up once, step 5 | not run: no test domain yet; *design guidance: run it in the test domain first* | — |

## Revision 2026-11-29 — the help desk request pipeline's gMSA joins the Tier 0 OU (WD-188)

Mike answered "Do all recommended" on November 29, 2026 (WD-188, amending WD-187). No new source was read; the enterprise access model citation is J-54's.

**What the search of current content found (origin/main and the WD-187 branch, November 29, 2026).** No page put `gmsa-fmphelpdesk` or `DL-gMSA-fmphelpdesk-Hosts` in an OU. The help desk developer workbook's Chapter 06, Step 1.1 said the program's pipeline created both help desk gMSAs, and the help desk kit's README said the pipeline's own gMSA is requested and approved like any other; both now say a Tier 0 administrator creates them (WD-187, WD-188).

| # | Change | Where | Verdict | Source |
|---|---|---|---|---|
| J-56 | The help desk request pipeline's gMSA and its group are the fifth and sixth Tier 0 objects; step 5 leaves the group out of the move, and the read-back expects six rows | Placeholders; Who does what; Set it up once, steps 2, 4 and 5 | design guidance (WD-188) | decision register |
| J-57 | Step 5's move and read-back with six objects | Set it up once, step 5 | not run: no test domain yet; *design guidance: run it in the test domain first* | — |

## Revision 2026-11-29 — the help desk gMSA's name fits the standard (WD-189)

Mike chose "Rename to gmsa-fmphelpdsk (Recommended)" on November 29, 2026 (WD-189, amending WD-182, WD-184 and WD-188): `gmsa-fmphelpdesk` was 16 characters before the `$`, over the standard's 15 (WD-159, WD-173), and the Non-Person Identity kit's name check refused it. The account is now `gmsa-fmphelpdsk` (15) and its group `DL-gMSA-fmphelpdsk-Hosts`. Search before the change (origin/main, November 29, 2026, `git grep -i fmphelpdesk` and `fmphelpdsk`): 31 files used the old name, none the new one; no deck source, narration or slide named either. Every current use was renamed; the earlier revision notes above keep the old name, because they record what was searched and decided then, as do WD-182, WD-184 and WD-188.

| # | Change | Where | Verdict | Source |
|---|---|---|---|---|
| J-58 | The help desk request pipeline's gMSA and group are `gmsa-fmphelpdsk` and `DL-gMSA-fmphelpdsk-Hosts` in step 5's move and read-back | Set it up once, step 5 | design guidance (WD-189) | decision register |

## Revision 2026-11-30 — the standard moves to its own page

Mike approved the gMSA documentation audit's recommendations on November 30, 2026 ("Proceed with all your recommendations"). The managed service account standard (who does what, CyberArk hand-offs, the settings, enforcement, set it up once, the steps S1 to S12 and a new gMSA for a new workload) moved, word for word, to [The Managed Service Account Standard](../msa-request-pack.md#msa-standard), the widened request pack page, with the same anchors and footnotes. The claims in this log for those sections keep their numbers and verdicts and now describe text on that page. This guide keeps a short section that links each part, and every link in the workbook to `service-account-migration.md#msa-standard…` now points at the new page. The opening's "Which guide?" and "In this guide" boxes became one box, and the placeholder table moved, grouped by migration, to a Placeholders section at the end. No fact changed; footnotes the guide no longer uses were removed from it, and the same footnotes are on the new page.

## Revision 2026-11-30 — A3's create commands carry every setting

A new test, `scripts/tests/test_gmsa_commands.py`, reads every PowerShell block in the workbook and fails on a gMSA create without `-Path`, `-KerberosEncryptionType AES256`, `-ManagedPasswordIntervalInDays 30` or a retriever group. It found A3's two commands without `-Path "<service-account-ou>"`, though A3's own list puts the account in that OU, so both would have created it in the Managed Service Accounts container, the cmdlet's default (`sam-new-adsa`). The SPN variant also left the 30-day interval unstated, which the standard's settings recommend stating at creation. Both now carry `-Path`, and the SPN variant states the interval. The settings are WD-161's OU and the standard's interval; nothing else changed.
