---
title: "Create a gMSA and Its Host Group: The Short Version"
subtitle: "A new group managed service account for a new application, in a few pages"
description: "The short version of creating a group managed service account (gMSA) for a new application under the workbook's managed service account standard: the one-time forest checks, the request, the hosts' retriever group, the gMSA, installing and testing it on each host, running the service as it, adding a host later and backing it out. Every value comes from the standard; Word download included."
doc-type: workbook-guide
audience: [Technical, Customer]
family: guides
status: draft
lifecycle: active
tiers_adopted: []
lifecycle_review: 2027-06-01
---

# Create a gMSA and Its Host Group: The Short Version {.unnumbered}

A group managed service account (gMSA) is a service account whose password Active Directory sets and rotates by itself. Only the computers you name can retrieve that password, and you name them through one group. This page is the short path for a **new** application: one group of hosts, one gMSA, the service running as it. Every value on it comes from [the managed service account standard](msa-request-pack.md#msa-standard) and its [table of settings](msa-request-pack.md#msa-standard-settings), which govern; where this page and the standard differ, the standard is right.

Moving an **existing** user account to a gMSA has more steps (its SPNs, its delegation, a 30-day parallel run and disabling the old account): use [the service account guide, Migration A](service-account-migration.md#migration-a). For the same path with labs, see [Module 15: Your first gMSA](../../training/non-person-identity/15-your-first-gmsa.md).

The examples use a fictional application, `timesheet`, on hosts `TIME01` and `TIME02` in `corp.contoso.example`. Replace `<domain-dn>`, `<domain-fqdn>` and `<DOMAIN>` with your domain's distinguished name, DNS name and NetBIOS name.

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

**If the workload needs an SPN** (for example, an IIS site that browsers reach with Kerberos): leave out `-RestrictToOutboundAuthenticationOnly`, record why, and after approval have a person register the SPN with `setspn -S`, which checks for a duplicate first:

```powershell
setspn -S HTTP/visitor.corp.contoso.example <DOMAIN>\gmsa-visitor$
```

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

```powershell
sc.exe config TimesheetSvc obj= "<DOMAIN>\gmsa-timesheet$" password= ""
sc.exe qmanagedaccount TimesheetSvc
```

**Expected:** `qmanagedaccount` reports `TRUE`. The logon rights come from Group Policy on the hosts' OU, never by hand on one host: *Log on as a service* for a service or an IIS application pool, *Log on as a batch job* for a scheduled task, and *Deny log on locally* and *Deny log on through Remote Desktop Services* for every managed service account.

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
| `Test-ADServiceAccount` returns `True` on every host | Step 4 |
| The service runs as `<DOMAIN>\gmsa-<app>$` with a blank password, and its logon rights come from Group Policy | Step 5 |

: What done looks like {.striped .hover}
