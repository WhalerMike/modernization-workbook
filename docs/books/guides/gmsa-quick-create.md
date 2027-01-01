---
title: "Create a gMSA and Its Host Group: The Short Version"
subtitle: "A new group managed service account for a new application, in a few pages"
description: "The short version of creating a group managed service account (gMSA) for a new application under the workbook's managed service account standard: the one-time forest checks, the request, the hosts' retriever group, the gMSA, installing and testing it on each host, running the service as it (with a SQL Server example and its SPN), why no CyberArk certificate is needed, adding a host later and backing it out. Every value comes from the standard; Word download included."
doc-type: workbook-guide
audience: [Technical, Customer]
family: guides
status: draft
lifecycle: active
tiers_adopted: []
lifecycle_review: 2027-06-01
review-status: approved
reviewed-sha256: 5ddabc010e2e728e8f047ef0e8aa962294d4bc7019016da847bfced22cbe7ed6
last-reviewed: 2027-01-01
---
# Create a gMSA and Its Host Group: The Short Version {.unnumbered}

A group managed service account (gMSA) is a service account whose password Active Directory sets and rotates by itself. Only the computers you name can retrieve that password, and you name them through one group. This page is the short path for a **new** application: one group of hosts, one gMSA, the service running as it, with no certificate or vault entry from CyberArk. Every value on it comes from [the managed service account standard](msa-request-pack.md#msa-standard) and its [table of settings](msa-request-pack.md#msa-standard-settings), which govern; where this page and the standard differ, the standard is right.

Moving an **existing** user account to a gMSA has more steps (its SPNs, its delegation, a 30-day parallel run and disabling the old account): use [the service account guide, Migration A](service-account-migration.md#migration-a). For the same path with labs, see [Module 15: Your first gMSA](../../training/non-person-identity/15-your-first-gmsa.md).

The examples use a fictional application, `timesheet`, on hosts `TIME01` and `TIME02` in `corp.contoso.example`. Replace `<domain-dn>`, `<domain-fqdn>` and `<DOMAIN>` with your domain's distinguished name, DNS name and NetBIOS name.

![The five steps.](../../images/diagrams/guides/art/gmsa-quick-opening.png){#fig-gmsa-quick-opening fig-alt="Chapter overview. Make a gMSA in Five Steps: For a new app. The password takes care of itself. Part 1, Make a group: Step 1. Put the servers in it (Not people). Part 2, Make the gMSA: Step 2. Tie it to that group; New password every 30 days. Part 3, Check it: Step 3. Read it back. Part 4, Test each server: Step 4. Restart it first; It must say True. Part 5, Run the service: Step 5. Leave the password blank. Before you start: The forest key is 10 hours old; SailPoint said yes; ServiceNow has the record. In production, the pipeline does Steps 1 to 3. Do them by hand only in a test domain."}

## Who runs what

- **In production, a machine creates it.** The pipeline account, `gmsa-msapipe`, creates the group and the gMSA from the approved request; people request, approve and test. Run Steps 1 to 3 below by hand only in a test domain, or to see exactly what the pipeline does ([who writes Active Directory](msa-request-pack.md#msa-standard-settings)).
- **SailPoint approves** every request. **ServiceNow records** the change and never approves.
- **A person** registers any SPN, after approval, and runs anything that deletes.

## Before you start: once per forest

These are set up once, by a Domain Admin, before the first gMSA ([set it up once](msa-request-pack.md#msa-standard-setup)). Check them; don't redo them.

```powershell
# One KDS root key per forest. It must exist, and be at least 10 hours old.
Get-KdsRootKey | Select-Object KeyId, EffectiveTime, CreationTime
```

- **No key?** A Domain Admin creates it on a domain controller with `Add-KdsRootKey -EffectiveImmediately`, then waits 10 hours before creating any gMSA. Create only one. The backdated key (`-EffectiveTime ((Get-Date).AddHours(-10))`) is for a one-domain-controller test domain only, never production.
- **The OUs exist:** `Service Accounts` (the gMSAs), `gMSA Retriever Groups` (the host groups and nothing else) and `Disabled Service Accounts`.
- **The creators' group exists:** `DL-gMSA-Creators`, delegated the right to create gMSAs on the `Service Accounts` OU, with `gmsa-msapipe` as its only member.

## The request

The application's owner asks in SailPoint. The request carries:

| Field | The standard | Example |
|---|---|---|
| Name | `gmsa-<app>`: lowercase letters, digits and hyphens, 15 characters or fewer before the `$`, unique in the forest | `gmsa-timesheet` |
| Hosts | The computers that run the workload | `TIME01`, `TIME02` |
| SPNs | Only the ones the workload needs; none when nothing authenticates to the service with Kerberos | None |
| People | Two named technical owners and a federal-employee sponsor | Two owners, one sponsor |
| Tags | `SystemId`, `Owner1`, `Owner2`, `Sponsor`, `Environment`, `Tier`, `EntraTarget`, with the request and change numbers | Written into the description at creation |

: What a new gMSA request carries {.striped .hover}

## Step 1: Create the hosts' group

One domain local group per application, `DL-gMSA-<app>-Hosts`, in the retriever-group OU. Its members are the hosts' computer accounts, each ending in `$`.

```powershell
New-ADGroup -Name "DL-gMSA-timesheet-Hosts" `
    -SamAccountName "DL-gMSA-timesheet-Hosts" `
    -GroupScope DomainLocal `
    -Path "OU=gMSA Retriever Groups,<domain-dn>"
Add-ADGroupMember -Identity "DL-gMSA-timesheet-Hosts" `
    -Members "TIME01$", "TIME02$"
```

## Step 2: Create the gMSA

AES256 only, a 30-day password interval stated at creation, the hosts' group as the only retriever, and the tags in the description. With no SPN, it is outbound-only:

```powershell
New-ADServiceAccount -Name gmsa-timesheet `
    -DNSHostName gmsa-timesheet.<domain-fqdn> `
    -Path "OU=Service Accounts,<domain-dn>" `
    -RestrictToOutboundAuthenticationOnly `
    -ManagedPasswordIntervalInDays 30 `
    -PrincipalsAllowedToRetrieveManagedPassword "DL-gMSA-timesheet-Hosts" `
    -KerberosEncryptionType AES256 `
    -Description "<tags>"
```

**If the workload needs an SPN**, because clients reach it with Kerberos (SQL Server, or an IIS site): leave out `-RestrictToOutboundAuthenticationOnly`, record why, and after approval have a person register only the SPNs the request names, with `setspn -S`, which checks for a duplicate first.

### Example: SQL Server, with its SPN

The standard's own SQL Server example: application `hrdb`, role `sql`, one host, `HRSQL01`, listening on TCP 1433 ([suggest the names](msa-request-pack.md#names-suggester)). Its group is `DL-gMSA-hrdb-Hosts`, created as in Step 1 with `HRSQL01$` as its member.

```powershell
New-ADServiceAccount -Name gmsa-hrdb-sql `
    -DNSHostName gmsa-hrdb-sql.<domain-fqdn> `
    -Path "OU=Service Accounts,<domain-dn>" `
    -ManagedPasswordIntervalInDays 30 `
    -PrincipalsAllowedToRetrieveManagedPassword "DL-gMSA-hrdb-Hosts" `
    -KerberosEncryptionType AES256 `
    -Description "<tags>"

# After approval, a person registers the SPN: MSSQLSvc/<host FQDN>:<port>
$acct = '<DOMAIN>\gmsa-hrdb-sql$'
setspn -S MSSQLSvc/hrsql01.corp.contoso.example:1433 $acct
setspn -L $acct
```

No `-RestrictToOutboundAuthenticationOnly`: clients sign in to SQL Server with Kerberos, so the account needs its SPN. The form is `MSSQLSvc/<FQDN>:<port>`; a named instance uses its own port. Register the short-name form (`MSSQLSvc/hrsql01:1433`) only if clients connect by short name ([Book 06, Runbook R06](../b06-data-platform/r06-ntlm-detection-and-remediation.md#register-a-missing-mssqlsvc-spn)). Steps 3 and 4 are the same, with `gmsa-hrdb-sql`; Step 5 is different for SQL Server.

## Step 3: Check it

```powershell
$props = 'PrincipalsAllowedToRetrieveManagedPassword',
         'KerberosEncryptionType',
         'msDS-ManagedPasswordInterval',
         'Description'
Get-ADServiceAccount -Identity gmsa-timesheet -Properties $props |
    Select-Object (@('Name', 'ObjectClass') + $props)
```

**Expected:** `ObjectClass` is `msDS-GroupManagedServiceAccount`, the retriever is `DL-gMSA-timesheet-Hosts`, the encryption is `AES256`, the interval is `30`, and the description holds the tags.

## Step 4: Install and test it on each host

Restart each host first, so its computer account picks up the new group membership. Then, in an elevated PowerShell session on the host, with the Active Directory module (RSAT):

```powershell
Install-ADServiceAccount -Identity gmsa-timesheet
Test-ADServiceAccount -Identity gmsa-timesheet
```

**Expected:** `True` on every host. `False` means the host isn't in the group yet, hasn't restarted since it was added, or doesn't support AES256: fix that before going on.

## Step 5: Run the service as it

Set the service's logon to the gMSA, with the `$` and a **blank** password. Active Directory supplies the password.

![Why the password is left blank.](../../images/diagrams/guides/art/gmsa-blank-password.png){#fig-gmsa-blank-password fig-alt="Leave the Password Blank: It feels wrong. It is right. The service needs to start: It asks Windows for the password. Is this server in the group? Windows checks. Yes: Windows fills in the password. No: The service does not start. Put a $ after the name: Like this: gmsa-timesheet$. For SQL Server, use SQL Server Configuration Manager."}

```powershell
sc.exe config TimesheetSvc obj= "<DOMAIN>\gmsa-timesheet$" password= ""
sc.exe qmanagedaccount TimesheetSvc
```

**Expected:** `qmanagedaccount` reports `TRUE`.

**For SQL Server, use SQL Server Configuration Manager, not `sc.exe` or the Services console.** In *SQL Server Services*, open the instance's *SQL Server* service, set *Account Name* to `<DOMAIN>\gmsa-hrdb-sql$` with a blank password, and restart the service. Microsoft says to "always use SQL Server tools such as SQL Server Configuration Manager to change the account", because other tools don't change all the required settings.[^gqc-sql-account] Then, from a client, confirm the connection uses Kerberos: `SELECT auth_scheme FROM sys.dm_exec_connections WHERE session_id = @@SPID;` returns `KERBEROS` ([Runbook R06](../b06-data-platform/r06-ntlm-detection-and-remediation.md#verification-and-rollback)).

The logon rights come from Group Policy on the hosts' OU, never by hand on one host: *Log on as a service* for a service or an IIS application pool, *Log on as a batch job* for a scheduled task, and *Deny log on locally* and *Deny log on through Remote Desktop Services* for every managed service account.

## No CyberArk certificate is needed

Creating and running a gMSA needs no certificate from CyberArk, and nothing else from CyberArk either ([the service accounts guide](service-account-migration.md#credentials)):

- **There's no secret to vault.** A gMSA's password is generated and rotated by Active Directory, and only the hosts in its group can retrieve it; no person ever knows it. CyberArk's vault exists for passwords a person could otherwise know, so a gMSA is never onboarded in CyberArk. If CyberArk's discovery scan lists the gMSA as the account a service runs as, leave it out ([CyberArk across the migration](service-account-migration.md#cyberark)).
- **Kerberos needs no certificate.** An SPN is a name, not a credential: a SQL Server that runs as a gMSA needs its SPN on the gMSA and nothing else for Kerberos.
- **A TLS certificate is a separate request.** If SQL Server or an IIS site also encrypts its connections, its server certificate comes from CyberArk Certificate Manager through its own request, as for any server, whatever account the service runs as. The gMSA then only gets read access to that certificate's private key ([Book 06, Chapter 22](../b06-data-platform/22-where-sql-server-touches-adcs.md#certificates-and-the-clm-platform)).

CyberArk has a part only when a gMSA **replaces** a vaulted account (Migration A): that account comes off its vault usages at the switch, and its vault entry goes when it's deleted ([CyberArk hand-offs](msa-request-pack.md#msa-standard-cyberark)). A new application has no such account.

![What a new gMSA needs from CyberArk.](../../images/diagrams/guides/art/gmsa-nothing-from-cyberark.png){#fig-gmsa-nothing-from-cyberark fig-alt="Do I Need Something From CyberArk? For a new gMSA, no. A place in the vault? No. Nobody knows the password. A certificate for sign-in? No. Kerberos does not use one. A certificate for encryption? Only if the service needs TLS. That is its own request. Are you replacing an old account? Then tell CyberArk. It holds the old password."}

## Later: add or remove a host

A new host is a change request, approved in SailPoint like the first one. The pipeline adds the host's computer account to the group; then the host restarts, installs and tests the gMSA as in Step 4.

```powershell
Add-ADGroupMember -Identity "DL-gMSA-timesheet-Hosts" -Members "TIME03$"
```

Removing a host is the same request in reverse (`Remove-ADGroupMember`), after its service no longer runs as the gMSA.

## Back it out (test domain)

On the host, then on a domain controller:

```powershell
# On the host
sc.exe delete TimesheetSvc
Uninstall-ADServiceAccount -Identity gmsa-timesheet

# On a domain controller
Remove-ADServiceAccount -Identity gmsa-timesheet -Confirm:$false
Remove-ADGroup -Identity "DL-gMSA-timesheet-Hosts" -Confirm:$false
```

Keep the KDS root key, the OUs and `DL-gMSA-Creators`: they're the forest's one-time setup.

## Checklist

| Done when | Where |
|---|---|
| The KDS root key exists and is at least 10 hours old | Before you start |
| SailPoint approved the request; ServiceNow has the change record | The request |
| `DL-gMSA-<app>-Hosts` holds exactly the workload's hosts | Step 1 |
| The gMSA is AES256, 30 days, retrieved only by that group, with its tags; outbound-only unless an SPN is recorded | Steps 2 and 3 |
| An SPN gMSA (SQL Server): only the requested SPNs, registered with `setspn -S`; connections report `KERBEROS` | Step 2, Step 5 |
| `Test-ADServiceAccount` returns `True` on every host | Step 4 |
| The service runs as `<DOMAIN>\gmsa-<app>$` with a blank password, and its logon rights come from Group Policy | Step 5 |
| Nothing was requested from CyberArk for the gMSA: no vault entry, no certificate | No CyberArk certificate is needed |

: What done looks like {.striped .hover}

<!-- revisions:start: generated by scripts/generate_revisions.py from data/editions.yml; edit those, not this section -->

## Version and revision history {#version-history}

**Version 1.4**, in [edition 2026.12.4](../../about/archive.md#edition-2026-12-4) (December 10, 2026). Every edition is kept on the [Archive](../../about/archive.md) page; every change between editions is in the [commit history](https://github.com/WhalerMike/modernization-workbook/commits/main/docs/books/guides/gmsa-quick-create.md).

| Version | Edition | Date | Changes |
|---|---|---|---|
| 1.4 | [2026.12.4](../../about/archive.md#edition-2026-12-4) | 2026-12-10 | Record edition 2026.12.3: ZTA and Book 11 decks re-recorded, zta-results -Detail ([#1004](https://github.com/WhalerMike/modernization-workbook/pull/1004)) |
| 1.3 | [2026.12.3](../../about/archive.md#edition-2026-12-3) | 2026-12-10 | Record edition 2026.12.2: the 8 re-recorded decks ([#988](https://github.com/WhalerMike/modernization-workbook/pull/988)) |
| 1.2 | [2026.12.2](../../about/archive.md#edition-2026-12-2) | 2026-12-06 | Record edition 2026.12.1: every deck with a video, and the narration audio on a companion Release ([#986](https://github.com/WhalerMike/modernization-workbook/pull/986)) |
| 1.1 | [2026.12.1](../../about/archive.md#edition-2026-12-1) | 2026-12-06 | Record edition 2026.12: 42 re-recorded decks, every published deck and the Word editions ([#983](https://github.com/WhalerMike/modernization-workbook/pull/983)) |
| 1.0 | [2026.12](../../about/archive.md#edition-2026-12) | 2026-12-05 | Guide: create a gMSA and its host group, the short version ([#949](https://github.com/WhalerMike/modernization-workbook/pull/949)); Approve all 293 waiting pages (Mike: "Approve all") ([#965](https://github.com/WhalerMike/modernization-workbook/pull/965)) |

: Versions of this guide, newest first {.striped .hover}

<!-- revisions:end -->

[^gqc-sql-account]: Microsoft Learn, "Configure Windows service accounts and permissions," sections "Change account properties" and "Group-managed service accounts," <https://learn.microsoft.com/sql/database-engine/configure-windows/configure-windows-service-accounts-and-permissions>. The same page says SQL Server supports gMSAs for standalone instances, and from SQL Server 2016 for failover cluster instances and availability groups.
