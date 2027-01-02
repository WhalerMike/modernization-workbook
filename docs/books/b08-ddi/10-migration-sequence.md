---
title: "Chapter 10 — The Migration Sequence"
description: "The six-phase sequence from AD-integrated DNS and DHCP to a single authoritative policy plane: what to inventory, how coexistence works, how authority moves zone by zone with a rollback point at every step, how clients and DHCP scopes cut over, and the gates that must pass before AD DNS and DHCP are decommissioned."
doc-type: workbook-chapter
audience: [Executive, Technical, Customer]
family: b08-ddi
book: B08
part: How
series-order: 10
status: baseline
lifecycle: active
tiers_adopted: []
lifecycle_review: 2027-04-01
---

# Chapter 10 — The Migration Sequence

*Name resolution has to keep working while its authority moves, so the migration is a series of small, reversible cutovers, each proven from every origin before the next one starts.*

::: {.callout-note}
## In this chapter
The six phases that move an agency from AD-integrated DNS and DHCP, plus independent cloud DNS, to a single authoritative DDI policy plane. For each phase: what it changes, how it is validated, and where its rollback point is. The chapter also maps the detailed operational playbook onto the six phases, gives the per-zone cutover loop and the three cutover patterns, and sets the gates for decommissioning AD DNS and DHCP. Operating the result is [Chapter 11](11-operating-the-control-plane.md).
:::

![The chapter on one page.](../../images/diagrams/b08-ddi/art/ch10-opening.png){#fig-ch10-opening fig-alt="Chapter overview. The Migration Sequence: Many small moves. You can go back after each one. Part 1, Look: Phase 1. Every zone and record. Part 2, Run both: Phase 2. New beside the old; Each one asks the other. Part 3, Move: Phases 3 and 4. One zone at a time; Devices in waves; Connect the clouds. Part 4, Finish: Phases 5 and 6. Turn off the old (After five gates); Keep running it. Each move has the same steps: Shorten the timer (TTL); Copy; Check from everywhere; Switch; Watch. If a check fails, go back. The old server was never changed."}

This is the book's canonical sequence (Inventory → Coexist → Migrate authority → Federate clouds → Decommission AD DNS and DHCP → Harden and evidence), applied to the move from AD-integrated DNS and DHCP plus independent cloud DNS to a unified DDI plane while keeping services running. The people who approve and run each phase are set out in [Chapter 09](09-who-owns-dns.md); the architecture the sequence builds is [Chapter 08](08-reference-architecture.md).

![Six-phase migration sequence.](../../images/diagrams/b08-ddi/art/ch10-migration-phases.png){#fig-ch10-migration-phases fig-alt="Six phases from AD DNS to one policy plane. One, inventory every zone, record, forwarder and DHCP scope. Two, coexist: new resolvers run beside the old and forward both ways. Three, move authority zone by zone and scope by scope, then devices in waves. Four, connect the clouds, so private names work from every place. Five, retire AD DNS and DHCP only after the gates pass; SRV and _msdcs records stay until the last domain controller. Six, harden with encryption, DNSSEC, monitoring and evidence. A phase ends when its checks pass, not on a date. The old servers keep answering until the new ones are proven."}

## The six phases

- **Phase 1 — Inventory and baseline.** Export every AD DNS zone, SRV record, conditional forwarder and DHCP scope. Document current resolution paths, including SD-WAN redirect-dns targets, and the OCSP and CRL endpoints in use.
- **Phase 2 — Deploy coexistence.** Stand up the DDI platform's resolvers and its Microsoft DNS and DHCP synchronization. Establish conditional forwarding so that both systems can answer during the transition. Every new resolver forwards its egress resolution through Protective DNS from the day it is deployed.
- **Phase 3 — Migrate authority.** Move authoritative zones and DHCP scopes to the DDI platform, zone by zone, and move clients onto the governed resolvers in waves. Retarget SD-WAN redirect-dns to network-addressable agency resolvers ([Chapter 08](08-reference-architecture.md), Decision 1).
- **Phase 4 — Cloud federation.** Enable cloud discovery and IPAM federation with AWS, Azure and Google Cloud, and VMware where it applies. Validate private endpoint resolution end to end from every origin, including Oracle Cloud Infrastructure private endpoints (such as `<prefix>.adb.<region>.oraclecloud.com`) where the agency holds its own Oracle tenancy and VCN ([Chapter 07](07-cloud-private-endpoints-and-ipam.md#what-this-means-for-the-agencys-estate)).
- **Phase 5 — Decommission AD DNS and DHCP.** Only after full inventory reconciliation and successful failover testing. Preserve the SRV and `_msdcs` records that remaining domain controllers and domain-joined systems still need.
- **Phase 6 — Policy and compliance hardening.** Check that Protective DNS forwarding holds on every resolver, and enable encrypted DNS, DNSSEC signing and validation where required, and continuous monitoring dashboards, and assemble the evidence in [Chapter 11](11-operating-the-control-plane.md).

Each phase ends with a rollback point and a resolution-path consistency test (the success measure defined in [Chapter 12](12-selection-cost-and-residual-risk.md)), not with a calendar date. A phase is finished when its validation criteria pass and its evidence is filed; the next phase does not start before then.

## How the operational playbook maps to the six phases

The program's operational DNS playbook breaks the same work into eleven smaller steps, written for the common case of an Azure-heavy estate. The table maps them onto the six phases so that a team working from the playbook and a program office tracking the phases see the same progress. It also maps each step onto the six canon phases every adapter reports against (Discover, Normalize, Map, Migrate, Validate and Decommission, in [Book 02, Chapter 04](../b02-identity/04-the-hidden-migration-surface.md#canon-phase-mapping)), so a DNS migration can be read on the same scale as the other adapters. Most steps fall in canon Migrate, because that is where the DNS-specific execution happens; the playbook's own mapping assigns no step to Normalize. The durations are the program's planning estimates for a single forest and a hub-and-spoke Azure footprint; they are not commitments, and the gates, not the estimates, decide when a step ends. The step numbers are the playbook's own labels, not the execution order: the phase column sets the order, and a step in a later phase doesn't start before the earlier phase is finished.

| Playbook step | Book phase | Canon phase ([Book 02](../b02-identity/04-the-hidden-migration-surface.md#canon-phase-mapping)) | Validation that closes it | Planning estimate |
|---|---|---|---|---|
| 0 — Assessment | 1 Inventory | 1 Discover | Every DNS server queried without error; complete zone, forwarder and SRV inventory; health findings reviewed | 1–2 days |
| 1 — Deploy cloud private resolver | 2 Coexist | 4 Migrate (infrastructure prerequisite) | Resolver provisioned; inbound endpoint address recorded; outbound endpoint and ruleset in place | 1 day |
| 2 — Create private zones; import non-AD zones | 3 Migrate authority | 3 Map, 4 Migrate | Record counts match source and target; answers correct from cloud workloads | 2–3 days |
| 3 — Configure forwarding rulesets | 2 Coexist | 3 Map, 4 Migrate | Resolution works in both directions: cloud to on-premises and on-premises to cloud | 1–2 days |
| 4 — Migrate conditional forwarders | 3 Migrate authority | 4 Migrate | Every previously forwarded namespace resolves from the cloud | 1 day |
| 5 — Migrate GlobalNames zone | 3 Migrate authority | 4 Migrate | Single-label names resolve through the DNS suffix search list | 1 day |
| 6 — Private endpoint DNS zones | 4 Federate clouds | 4 Migrate | Private endpoint names resolve to private addresses from on-premises and every cloud | 2 days |
| 7 — Migrate reverse lookup zones | 3 Migrate authority | 4 Migrate | Reverse lookups return the right names; zones align with IPAM | 1–2 days |
| 8 — Move clients in waves | 3 Migrate authority | 4 Migrate, 5 Validate | No resolution, authentication or application failures in each wave | 1–2 weeks |
| 9 — SRV validation and monitoring | 5 Decommission (gate) | 5 Validate | Every critical SRV record resolves from every location for 30 consecutive days | 30 days |
| 10 — Decommission legacy DNS servers | 5 Decommission | 6 Decommission | No client impact after a 7-day burn-in; no queries reach the old servers | 1–2 weeks |

Phase 6 (harden and evidence) has no playbook step of its own because its work runs through every step: logging is enabled in step 1, evidence is filed at the close of each step, and the hardening controls in [Chapter 05](05-edge-interception-and-bypass.md) and [Chapter 06](06-dns-identity-and-dnssec.md) are switched on once authority has moved, except Protective DNS forwarding, which every new resolver has from Phase 2 and which Phase 6 checks.

## The cutover loop every phase repeats

Every change that moves authority, whether one zone, one forwarder, one DHCP scope or one wave of clients, runs the same loop. The old authority keeps answering until the new one has been proven, so each step has a cheap way back.

![The per-zone cutover loop and its rollback point.](../../images/diagrams/b08-ddi/art/ch10-cutover-loop.png){#fig-ch10-cutover-loop fig-alt="The same six steps for every move: one zone, one scope or one group of devices at a time. One, lower the TTL and write down the old value. Two, copy the records, as a dry run first. Three, check from everywhere, forward and reverse. Four, switch one thing at a time. Five, watch logs, drift and SRV checks. Six, restore the TTL and close the change. If step 3 or step 5 fails, go back to the old server: it was never changed, so it can still answer."}

1. **Lower the TTL ahead of the change.** Cached answers outlive the change by up to the old TTL, so reduce TTLs on the records that will move (the workbook recommends 300 seconds, set at least 48 hours before cutover) and record the original values so they can be restored.
2. **Export, transform and import, dry run first.** Never migrate the SOA or apex NS records; the target platform creates its own. Leave Active Directory locator records (SRV and `_msdcs`) where domain controllers can still register them (see Phase 5).
3. **Validate from every origin.** Query the moved names, forward and reverse, from on-premises, each cloud, and the branch path. A name that resolves only from where it was tested has not been validated.
4. **Switch authority.** Change the delegation, the forwarders or the clients' resolver settings, one at a time.
5. **Hold and observe.** Watch query logs, drift reports and SRV checks ([Chapter 11](11-operating-the-control-plane.md)) and confirm that no client still queries the old server directly.
6. **Restore the TTL and close the change,** with its evidence filed. Retire the old copy only at decommissioning.

![When to lower the TTL, and when to restore it.](../../images/diagrams/b08-ddi/art/ch10-ttl-timeline.png){#fig-ch10-ttl-timeline fig-alt="Until the old TTL runs out, devices keep the old answer. 48 hours before the change, set the TTL to 300 seconds and note the old value. In between, old answers run out, and every cache now checks often. At the switch, devices follow in 5 minutes instead of hours or days. After, put the old value back when nothing has gone wrong."}

A failed check at step 3 or step 5 sends the change back to the rollback point: revert the switch and the old authority, still intact, answers again.

## Phase 1 — Inventory and baseline

The inventory is read-only, so it carries no rollback risk, and it is the step whose omission cannot be repaired later: records maintained by AD DNS cannot be recovered from a decommissioned domain controller ([Chapter 04](04-active-directory-dns-departure.md); [Book 02, Chapter 04](../b02-identity/04-the-hidden-migration-surface.md) covers DNS, DHCP and IPAM as AD dependencies). The program's assessment collects the following and commits the output, as JSON, to the program's assessment repository:

| What to collect | Why it matters |
|---|---|
| Every zone on every DNS server: type, AD integration and replication scope, dynamic-update setting, signing state, record count, notify and secondary servers | Decides the target and method for each zone |
| Every record in every zone, with type, TTL and timestamp | The source for import and for reconciliation after cutover |
| Zone health: aging and scavenging state, stale records, duplicate host names, reverse records with no matching forward record | Clean up before migrating, not after; stale records migrate as faithfully as good ones |
| The critical AD locator records, resolved from every DNS server and every site | The baseline the Phase 5 gate is measured against |
| Conditional and server-level forwarders, with a reachability test of each target over DNS, not just ICMP | Forwarders that point at retired servers are common and must not be carried forward |
| DNSSEC state: signed zones, key master, keys and rollover schedule, trust anchors | Signed zones move in Phase 3 by their own sequence ([Chapter 06](06-dns-identity-and-dnssec.md)) and must validate on the new platform before the Phase 5 gate |
| DHCP: scopes, exclusions, reservations, options (especially option 6, the DNS servers), failover relationships, dynamic-update credentials | Scopes move with their options, or clients land on the wrong resolver |
| Resolution paths: client resolver settings, VNet and VPC DNS settings, SD-WAN redirect-dns targets, forwarding chains | The paths [Chapter 08](08-reference-architecture.md)'s decisions govern |
| OCSP and CRL endpoints, and where each resolves | Decision 5: they must resolve from every origin |

::: {.callout-warning}
## Illustrative commands, not tested
The commands in this chapter are short illustrations of the cmdlets and CLI commands involved, checked against Microsoft Learn for name and parameter syntax. They have not been tested against a production forest or tenant. Review, adapt and test them before running them anywhere that matters.
:::

The DnsServer, DhcpServer and DnsClient modules cover the collection on Windows:[^c10-dnsserver-module][^c10-get-rr][^c10-resolve]

```powershell
# Zones and their properties on one DNS server
Get-DnsServerZone -ComputerName dc01.corp.example.gov |
    Select-Object ZoneName, ZoneType, IsDsIntegrated, IsReverseLookupZone, IsSigned

# Every record in one zone, with TTL and timestamp
Get-DnsServerResourceRecord -ZoneName corp.example.gov -ComputerName dc01.corp.example.gov

# Server-level forwarders
Get-DnsServerForwarder -ComputerName dc01.corp.example.gov

# A critical locator record, resolved against a specific server
Resolve-DnsName -Name _ldap._tcp.dc._msdcs.corp.example.gov -Type SRV -Server 10.1.0.10

# DHCP configuration, scopes and leases, to an XML file
Export-DhcpServer -ComputerName dhcp01.corp.example.gov -File C:\assess\dhcp01.xml -Leases
```

`Export-DhcpServer` writes the server configuration, every DHCPv4 and DHCPv6 scope and, with `-Leases`, the lease data.[^c10-dhcp-export] For AD-integrated zones, `Export-DnsServerZone` writes a file to the DNS directory, but Microsoft documents it as a troubleshooting export that is not in zone-file format, so the record-level export is the better source for an import.[^c10-export-zone]

### Where each component goes

The inventory sorts every component into a target and a method. The target is the DDI policy plane; where the agency uses Azure's own DNS services under that plane, the Azure-native equivalent is shown too.

| AD DNS component | Target under the policy plane | Azure-native equivalent | Method | Risk |
|---|---|---|---|---|
| AD-integrated zone, internal | Authoritative zone on the DDI platform | Azure Private DNS zone linked to the VNets | Export records, create zone, import, validate | Medium |
| AD-integrated zone, external | Public authoritative zone | Azure DNS public zone | Export, import, then change NS delegation at the registrar | High |
| File-backed primary | Authoritative zone | Public or private zone | Export, transform, import; check who consumes its secondaries | Low |
| Secondary zone | Retired once its primary has moved | Retired | Confirm no client uses the secondary server as its resolver | Low |
| Stub zone or conditional forwarder | Forwarding rule in the policy plane | DNS forwarding ruleset rule on the Private Resolver | Recreate the rule; test the targets from the new resolver | Low |
| GlobalNames zone | Zone of CNAMEs plus a DNS suffix search list | Private zone plus suffix search list | Import CNAMEs; push the search list through policy | Medium |
| AD locator records (SRV, `_msdcs`) | Stay with a service that accepts domain controller registration until the last DC goes | None (see below) | Forward the AD namespaces to the domain controllers; monitor | High |
| Dynamic registration | DHCP-driven DDNS on the DDI platform | Autoregistration for VMs only | Re-establish per client population | Medium |
| Reverse lookup zones | Reverse zones aligned to IPAM | Private `in-addr.arpa` zones | Create per reverse zone, import PTRs | Medium |
| DNSSEC-signed zones | Signed authoritative zone ([Chapter 06](06-dns-identity-and-dnssec.md)) | Public zones only; Azure Private DNS does not sign (Chapter 06) | Move in Phase 3 by the signed-zone sequence: the old signing stays until the new chain validates, which must happen before the Phase 5 gate | High |

Two Azure behaviors drive the "None" and "VMs only" entries. Azure Private DNS populates autoregistered records from the Azure DHCP service and ignores client registration messages, so domain controllers cannot register their own locator records there; statically imported SRV records would go stale the first time a domain controller changes.[^c10-pdns-faq] And autoregistration creates A records for a VM's primary NIC only: it does not create PTR records, and it does not cover load balancers or other resources.[^c10-autoreg] Reverse zones and non-VM records therefore need IPAM-driven or automated record management.

## Phase 2 — Deploy coexistence

Coexistence puts the new resolvers in place and makes both systems able to answer for each other's namespaces, without moving any authority yet. Its rollback is simply removing what was added; existing DNS is untouched.

- **Synchronize before you migrate.** Enterprise DDI platforms commonly read Microsoft DNS and DHCP servers into their own database, so the inventory stays current while authority moves. Infoblox NIOS, for example, manages Microsoft Windows DNS and DHCP servers from Grid Manager and synchronizes their data into the Grid.[^c10-nios-ms] Start read-only; write access comes zone by zone in Phase 3.
- **Forward in both directions.** On-premises resolvers forward the cloud namespaces, and the public zone of every Azure service reached through a private endpoint (for example `blob.core.windows.net`, not `privatelink.blob.core.windows.net`; see [Chapter 07](07-cloud-private-endpoints-and-ipam.md)), to the cloud resolver's inbound address; the cloud resolver forwards the on-premises and AD namespaces back. The Azure DNS Private Resolver mechanics (dedicated subnets of at least /28 delegated to `Microsoft.Network/dnsResolvers`, inbound and outbound endpoints, and forwarding rulesets of up to 1,000 rules) are in [Chapter 07](07-cloud-private-endpoints-and-ipam.md).[^c10-pr-overview]
- **Give every namespace exactly one authoritative path.** If the cloud forwards a namespace on-premises and on-premises forwards it back, queries loop and never resolve. Document every forwarding path and review it for loops at every step.
- **Check the transport.** UDP and TCP port 53 must be open from the resolver subnets to the targets across ExpressRoute or VPN, and network security groups on the resolver subnets must allow it.[^c10-vnet-names]

![Give every namespace one authoritative path.](../../images/diagrams/b08-ddi/art/ch10-forwarding-loop.png){#fig-ch10-forwarding-loop fig-alt="Two forwarders can chase each other forever. In a loop, the cloud asks on premises and on premises asks the cloud. With one clear path, the cloud asks on premises, which has the answer. Give every name exactly one place that knows the answer. Write down every forwarding path and look for circles, and do it again each time a rule changes."}

On a Windows DNS server, an AD-integrated conditional forwarder to the cloud resolver's inbound endpoint, replicated forest-wide, looks like this:[^c10-cf-cmdlet]

```powershell
Add-DnsServerConditionalForwarderZone -Name "blob.core.windows.net" `
    -MasterServers 10.0.4.4 -ReplicationScope "Forest"
```

And the reverse rule in an Azure DNS forwarding ruleset, sending the AD namespace to two domain controllers (the domain name takes a trailing dot):[^c10-az-fwdrule][^c10-pr-quickstart]

```bash
az dns-resolver forwarding-rule create \
  --resource-group rg-hub-networking \
  --ruleset-name fwdrs-hub-001 \
  --name rule-corp \
  --domain-name "corp.example.gov." \
  --forwarding-rule-state Enabled \
  --target-dns-servers '[{ip-address:"10.1.0.10",port:53},{ip-address:"10.1.0.11",port:53}]'
```

The `az dns-resolver` commands come from an Azure CLI extension, which installs itself the first time one is run.[^c10-az-fwdrule]

Two configuration errors cause most coexistence failures. First, an on-premises conditional forwarder that targets `168.63.129.16`: that address is reachable only from inside an Azure VNet, so the query silently falls back to public resolution and private endpoints resolve to public addresses; target the Private Resolver's inbound endpoint instead.[^c10-pr-troubleshoot] Second, Windows DNS forwarders with a timeout of three seconds or less: when they forward to Azure, Microsoft recommends a forwarding timeout above four seconds so Azure recursion can complete, or Private DNS records can come back with public addresses.[^c10-vnet-names]

## Phase 3 — Migrate authority

This is where zones, forwarders, DHCP scopes and clients move. Each move is one pass through the cutover loop, and each has its own rollback point.

### Zones and records

The record migration follows the loop: export each zone's records to structured output, transform them to the target's record format (record sets grouped by name and type, TTLs carried across), import with a dry run first, validate from every vantage point, then switch the delegation or forwarders and observe for at least 30 days. The old copy stays in place, unchanged, as the rollback point until decommissioning in Phase 5. Signed zones run the same loop with the added steps in [Chapter 06](06-dns-identity-and-dnssec.md)'s signed-zone sequence: finish any key rollover first, and keep the old signing until the new chain of trust validates. To lower a record's TTL ahead of cutover on a Windows DNS server, copy the record object, change its TTL and write it back:[^c10-set-rr]

```powershell
$old = Get-DnsServerResourceRecord -ZoneName corp.example.gov -Name app01 -RRType A
$new = [ciminstance]::new($old)
$new.TimeToLive = [System.TimeSpan]::FromSeconds(300)
Set-DnsServerResourceRecord -ZoneName corp.example.gov -OldInputObject $old -NewInputObject $new
```

Check record types the target handles differently before the import, not after it. The record-type catalog and each platform's support for types such as DNAME and apex aliases are in [Appendix A](appendix-a-dns-record-types.md). For TXT records, re-test SPF, DKIM and DMARC after the move; for MX, coordinate with the messaging team.

### Three cutover patterns

Three patterns cover almost every zone. Each has a defined rollback.

| Pattern | When to use it | Configuration | Rollback |
|---|---|---|---|
| Split horizon (same name, different answers) | A name must return a private address inside and a public one outside ([Chapter 02](02-split-brain-dns.md)) | A public zone and a private zone of the same name with different record sets; the private zone visible only to the governed resolvers | Withdraw the private view; internal clients fall through to the public answer |
| Subdomain delegation | A new namespace, such as a cloud subdomain, moves while the parent stays put | NS records (and glue where needed) for the child in the parent zone, pointing at the new authority; a private view of the child for internal resolution | Remove the delegation records from the parent and the child zone from the target |
| Progressive migration with conditional forwarding | Whole zones move one at a time | Bidirectional forwarding from Phase 2; export, import and validate each zone, then remove the forwarder that pointed at its old home | Point the forwarders back at the old copy, which stays in place until Phase 5 |

![Three cutover patterns and the way back from each.](../../images/diagrams/b08-ddi/art/ch10-three-patterns.png){#fig-ch10-three-patterns fig-alt="Three ways to move a name, chosen by what has to stay where it is. Split horizon: one name with two answers, private inside and public outside; the way back is to remove the private one. Delegate: a new branch of the tree, where the child moves and the parent stays; the way back is to remove the delegation. Forward and move: whole zones, one by one, forwarding first and then copying and switching; the way back is to point the forwarders back."}

::: {.callout-important}
## Rollback can delete records in Azure Private DNS
Removing a VNet link from an Azure Private DNS zone removes the VM records autoregistered through it, and disabling autoregistration on an existing link deletes all of that link's autoregistered records immediately.[^c10-pdns-faq] Microsoft states that deleted autoregistered records cannot be restored.[^c10-dns-faq] Rolling back by unlinking is safe only for zones with no autoregistration; plan the rollback for the others before the change.
:::

![Removing a virtual network link deletes its autoregistered records.](../../images/diagrams/b08-ddi/art/ch10-unlink-warning.png){#fig-ch10-unlink-warning fig-alt="In Azure, undoing a link can erase records. While a network link is on with autoregistration, Azure writes a record for each VM. When you remove the link to undo a change, the records vanish, and Microsoft says they cannot be restored. Only undo it this way if Azure did not write the records. For the rest, decide before the change how you will bring them back."}

### GlobalNames and reverse zones

The GlobalNames zone (single-label names, the WINS replacement described in [Chapter 04](04-active-directory-dns-departure.md)) moves as a zone of CNAME records. Single-label resolution against it then depends on each client's DNS suffix search list, pushed through Group Policy or Intune, so the change is validated per client population and rolled back by reverting the search list. Reverse lookup zones move per zone, but only after their boundaries are reconciled with IPAM; a reverse zone that disagrees with the address plan is a source of orphaned PTR records.

### DHCP scopes

DHCP moves scope by scope, with its options. On Windows, `Export-DhcpServer` and `Import-DhcpServer` carry the configuration, scopes and leases between servers; the import requires a backup path, because it backs up the target server's DHCP database before changing it.[^c10-dhcp-export][^c10-dhcp-import] Moving to a DDI platform uses the platform's own import or synchronization, but the order is the same: move the scope, confirm the options, then bring the new server into service. On Windows targets that includes authorizing the new DHCP server in Active Directory; leave the old server authorized until its de-authorization in Phase 5, so the rollback survives.

Three points decide whether a DHCP cutover is quiet:

- **Option 6 moves with the scope.** The DNS-server option is what moves clients onto the governed resolvers, so it is set deliberately, per scope, and checked after import. A scope that keeps the old value keeps its clients on the old resolver. The governance of option 6 against rogue DHCP is in [Chapter 05](05-edge-interception-and-bypass.md).
- **Keep failover through the move.** Windows Server DHCP failover runs two servers in hot standby (an active server with a standby that holds a reserve, 5% by default) or load balance (both servers answering, 50:50 by default).[^c10-dhcp-failover] Move both partners of a relationship together, or re-create the relationship on the target, so a scope never runs on one server by accident. For sites with an unreliable WAN, enterprise DDI platforms also offer split-scope designs in which each site serves part of the pool locally.
- **Re-establish dynamic DNS registration.** Lease events must keep creating and removing A and PTR records on the new platform, or DNS becomes a map of where devices used to be. The procedure is in [Replace what domain join did for DNS](#replace-domain-join-dns).

![DHCP option 6 decides which resolver the clients use.](../../images/diagrams/b08-ddi/art/ch10-option-six.png){#fig-ch10-option-six fig-alt="DHCP option 6 tells each device which DNS server to use. When it is updated, devices use the new resolver at their next lease, and their queries are filtered and logged as planned. When it is forgotten, the scope moved but the devices stay on the old resolver, and they fail when it is switched off, when the cause is hard to see. Check it on every scope after the import. Keep failover through the move by moving both partners together."}

Three target states are common, and most agencies end with a mix: cloud-native DHCP with autoregistration for cloud VMs; on-premises DHCP for physical and legacy devices with forwarding for cross-environment resolution; and a centralized DDI platform that manages DHCP, DNS records and IPAM across both through one API.

### Replace what domain join did for DNS {#replace-domain-join-dns}

A domain-joined PC writes its own DNS record: it has a computer account, signs the update with Kerberos, and the secure zone accepts it. A PC that is joined only to Microsoft Entra ID has no such account, so a secure-only zone refuses it. Entra ID, Intune and Azure Arc don't write the record either ([Chapter 04](04-active-directory-dns-departure.md#what-entra-id-does-not-carry)). This procedure gives the job a new owner.

Microsoft documents each part but not the whole. Its guide to moving from AD DS to Entra ID doesn't mention DNS, DHCP or device names,[^c10-roadcloud] and its dynamic update page doesn't mention Entra joined devices.[^c10-dynupdate] The sequence below is the workbook's recommended design, assembled from those parts.

**Authority:** Risk-based recommended, for the risk of devices that can't be found by name and of zones opened to unsigned updates to work around it. **Applies:** Environment-dependent: on-premises networks where a DHCP server the agency runs hands out the addresses.

There are two stages, because the Windows method depends on AD DS itself. Microsoft states that secure dynamic update is available only for Active Directory-integrated zones, and that Windows DNS clients and servers can use only Kerberos for it.[^c10-dynupdate] The workbook's conclusion, which Microsoft doesn't state outright, is that when the last domain controller goes, the secure zone and the DHCP server's signing account go with it.

| | Stage 1: domain controllers remain | Stage 2: after the last domain controller |
|---|---|---|
| Who writes client records | Windows DHCP, with a dedicated AD account | The DDI platform's DHCP service |
| How the update is signed | Kerberos (GSS-TSIG) | A shared key (TSIG), held only by the DHCP and DNS services |
| Where client records live | A new AD-integrated zone, such as `clients.int.agency.example` | The same zone name on the DDI platform ([Chapter 08](08-reference-architecture.md)) |
| Who writes server records | The build pipeline or IPAM | The build pipeline or IPAM |

: Who registers device records in each stage {.striped .hover}

An agency whose DDI platform already runs DHCP and DNS can go straight to Stage 2.

![Who writes the DNS record before, during and after Active Directory.](../../images/diagrams/b08-ddi/art/ch10-replace-domain-join.png){#fig-ch10-replace-domain-join fig-alt="Chapter overview. Replace what domain join did for DNS: the PC used to write its own record, and now something else has to. Part 1, before, the PC is in the domain: it has a domain account, it signs its own update with Kerberos, and the zone accepts it and the PC owns its name. Part 2, while you still have domain controllers, Windows DHCP can do it: make a new zone for clients and leave the old one alone; DHCP writes every record with its own account; sort by name, so names in the old domain go to the old zone and all others go to the new zone; and stop PCs from trying by turning it off in Intune. Part 3, after the last domain controller is gone, Windows can no longer do it safely: move to a DNS and DHCP platform that does not need Active Directory, sign with a shared key, called TSIG, accept only that key and refuse everyone else, and for servers use the pipeline to add and remove the record. Test before you move anyone: does a new PC's name work both ways, is a renamed PC's old name gone, is the record gone when a lease ends, and is an unsigned update refused? Watch out for these: many VPN clients, which do not register; IPv6 addresses a PC makes itself, which DHCP never sees; and names written by the old DHCP server, which the new one may not own. Never open the zone to unsigned updates to make it work."}

#### Prerequisites

- The Phase 1 inventory, including each DHCP server's registration settings, credentials and name protection ([Chapter 04](04-active-directory-dns-departure.md#secure-dynamic-updates-and-the-dhcp-server)).
- One owner for device names on each platform, and names that are unique.
- Reverse lookup zones for every client subnet.
- For Stage 1, a dedicated standard user account for DHCP registration, used for nothing else and not a member of DnsUpdateProxy. Both servers of a failover pair use it.
- For Stage 2, a DDI platform that signs updates with TSIG. Ask for HMAC-SHA-256 or stronger from a FIPS-validated module, and don't accept HMAC-MD5.

::: {.callout-warning}
## Not run against a production network
These commands were checked against Microsoft Learn for cmdlet and parameter names. The sequence as a whole hasn't been run in a lab. Test it on one scope before you use it.
:::

#### Stage 1: Windows DHCP registers the record

Replace `<dns-server>`, `<dhcp-server>`, `<scope-id>` and the example domain names with your own. Run these in Windows PowerShell 5.1 on a management host with the DNS and DHCP tools installed.

**Step 1. Create the client zone.** The old AD zone stays as it is, for the PCs still in the domain.

```powershell
Add-DnsServerPrimaryZone -ComputerName <dns-server> -Name "clients.int.agency.example" -ReplicationScope Domain -DynamicUpdate Secure
```

**Step 2. Give the DHCP server its own account.** Repeat on each failover partner with the same account.

```powershell
$cred = Get-Credential -Message "Dedicated DHCP registration account"
Set-DhcpServerDnsCredential -ComputerName <dhcp-server> -Credential $cred
```

**Step 3. Have DHCP register every client on the pilot scope, and clean up afterward.** The last setting covers devices that don't ask for an update, such as many printers.

```powershell
Set-DhcpServerv4DnsSetting -ComputerName <dhcp-server> -ScopeId <scope-id> -DynamicUpdates Always -DeleteDnsRROnLeaseExpiry $true -UpdateDnsRRForOlderClients $true
```

**Step 4. Send devices outside the old domain to the new zone.** Microsoft's own example uses a policy this way for devices that aren't domain members.[^c10-dhcp-policy][^c10-dhcp-dnsset]

```powershell
Add-DhcpServerv4Policy -ComputerName <dhcp-server> -ScopeId <scope-id> -Name "NotInOldDomain" -Condition OR -Fqdn NE,*.corp.agency.example
Set-DhcpServerv4DnsSetting -ComputerName <dhcp-server> -ScopeId <scope-id> -PolicyName "NotInOldDomain" -DnsSuffix "clients.int.agency.example" -DynamicUpdates Always -DeleteDnsRROnLeaseExpiry $true
```

**Step 5. Set two policies in Intune** for Entra joined Windows PCs, in the settings catalog under **Administrative Templates > Network > DNS Client**:[^c10-dnsclient]

- **Primary DNS suffix:** Enabled, `clients.int.agency.example`. Windows must restart before it applies.
- **Dynamic update:** Disabled, so the PC stops sending updates the zone will refuse.

Don't assign either policy to hybrid-joined or domain-joined PCs: they still register themselves.

#### Stage 2: the DDI platform registers the record

The field names differ by product. These are Infoblox NIOS's, given as an example and not an endorsement; confirm them for your release.

1. **Turn on registration.** Enable DDNS updates on the DHCP service, set the DDNS domain name to the client zone, turn on Option 81 support and choose the setting in which the DHCP server always updates DNS.[^c10-nios-ddns]
2. **Close the zone.** NIOS refuses dynamic updates by default.[^c10-nios-allow] Allow them only from the DHCP service's TSIG key, never from a client network.
3. **Settle who owns the old names first.** NIOS records ownership beside each name, in one of two formats, Interim (the default) or Standard.[^c10-nios-ddns] Names that Microsoft DHCP wrote don't carry the ownership record it expects, so updates to them can fail after the move. Remove the old client records scope by scope as leases renew, or start with an empty client zone.
4. **Keep the same zone name** as Stage 1, so nothing changes for the PCs.

#### Servers, including Azure Arc

A server has a fixed address, so DHCP isn't involved. The pipeline that builds the server adds its A and PTR records, and the one that retires it removes them. Azure Arc keeps the name the server already has and reports it; it doesn't register it. For a Windows DNS zone:

```powershell
Add-DnsServerResourceRecordA -ComputerName <dns-server> -ZoneName "<platform-zone>" -Name "<host>" -IPv4Address "<address>" -CreatePtr
```

On a DDI platform, the pipeline makes the same change through the platform's API, with a key that can write only to that zone. In Azure, autoregistration can do this for virtual machines, within the limits in [Chapter 07](07-cloud-private-endpoints-and-ipam.md).

#### Pilot and audit

Start with one scope in one building, with Entra joined PCs whose owners will report problems. Run Stage 1 for two lease periods. All four tests must pass before the next scope:

| Test | How | Expected |
|---|---|---|
| A new PC | Join, restart, renew the lease, then look up its name and its address | Both lookups succeed, and the record's owner is the DHCP account |
| A renamed PC | Rename in Intune, restart, renew | The new name resolves; the old one doesn't |
| A lease that ended | Release the lease, or wait for it to expire | Both records are gone |
| An unsigned update | Send one from a test machine with no key | The server refuses it |

: The four tests for each scope {.striped .hover}

On the PC, for the first test:

```powershell
ipconfig /renew
Resolve-DnsName -Name "$env:COMPUTERNAME.clients.int.agency.example" -Server <dns-server> -DnsOnly
```

From a Linux test machine, for the last:

```bash
nsupdate <<'EOF'
server <dns-server>
zone clients.int.agency.example
update add unsigned-test.clients.int.agency.example 300 A 192.0.2.10
send
EOF
```

The expected answer is `update failed: REFUSED`. If the update succeeds, stop: anyone on the network can write to the zone.

#### Enforcement

Add scopes in waves, with the client waves below. A scope is done when its four tests pass and no device in it still registers itself. Turn on scavenging for the client zone only after two quiet lease periods, with intervals longer than the lease.

#### Rollback

Remove the DHCP policy and restore the scope's earlier DNS settings from the Phase 1 export, then unassign the two Intune policies and restart the PCs. Records already written stay until their leases end. The DHCP administrator can do this for one scope in minutes; the PCs follow at their next restart. **Opening the zone to unsigned updates is never the rollback.**

#### Exclusions

Domain-joined and hybrid-joined PCs, domain controllers and the locator zones keep their own registration until they leave the domain. Three groups still won't have records, by design or by limitation:

- **VPN and remote clients.** Microsoft states that remote access clients don't attempt dynamic update by default.[^c10-dynupdate] Find them by device name in Intune, not through DNS.
- **IPv6 addresses a device assigns itself.** The DHCP server never sees them, so it can't register them.
- **Devices on networks whose DHCP the agency doesn't run.**

#### Telemetry

DNS audit events for the client zone, DHCP server logs for failed registrations, and a weekly comparison of active leases with client records. For Arc servers, compare the name Arc reports with DNS, in PowerShell 7:

```powershell
$q = "resources | where type =~ 'microsoft.hybridcompute/machines' | project name, fqdn = tostring(properties.dnsFqdn)"
Search-AzGraph -Query $q -First 1000 | Where-Object fqdn | ForEach-Object {
    if (-not (Resolve-DnsName -Name $_.fqdn -DnsOnly -ErrorAction SilentlyContinue)) { "No DNS record: $($_.fqdn)" }
}
```

#### Evidence

**Evidence checklist**

- [ ] **Configuration:** the DHCP DNS settings, the policy, the zone's update setting and the two Intune policies, exported before and after
- [ ] **Operational:** the weekly lease-to-record comparison and the DNS audit events
- [ ] **Test:** the four tests for each scope, with expected and observed results, date and tester
- [ ] **Exception:** the device groups with no record, with an owner and a review date
- [ ] **Assessor-ready artifact:** the change record for each scope, pointing to the four above, in support of CM-2, CM-3 and SC-20

#### Day-two ownership

The DNS/DDI team owns the zone, the registration account or key and the weekly comparison; the endpoint team owns device names and the Intune policies. Change the account's password or the TSIG key on the agency's schedule, and set the credential again after any DHCP database restore, because it isn't backed up with the database.[^c10-dynupdate] The drift signals are a record the DHCP service didn't write, a lease with no record, and any change to the zone's update setting.

### Moving clients in waves

Clients move last within the phase, in waves (pilot, then a department, then the whole organization), by changing DHCP option 6 on-premises and the custom DNS settings on cloud networks. Two details matter on Azure. The DNS server list on a VNet is not a dependable primary-and-fallback chain: clients that use it in order stay on the first reachable server even when it is answering badly, and some clients pick among the listed servers ([Chapter 07](07-cloud-private-endpoints-and-ipam.md)). Either way, do not pad the list with a resolver that has a different view (such as Azure-provided DNS behind a custom resolver) as a "fallback".[^c10-vnet-manage] And VMs keep their old DNS settings until they are restarted or renew their DHCP lease.[^c10-vnet-manage][^c10-vnet-faq] Roll a wave back by reverting option 6 or the VNet setting and renewing leases.

### Retargeting the edge

At the branch, SD-WAN redirect-dns moves to network-addressable agency resolvers, and any SASE resolver becomes a forwarding target of the agency resolver rather than the redirect target ([Chapter 08](08-reference-architecture.md), Decisions 1 and 2; the mechanics are in [Chapter 05](05-edge-interception-and-bypass.md)). Verify the order in the running configuration, not the design document.

## Phase 4 — Cloud federation

Federation brings each cloud's DNS and address data under the policy plane: cloud discovery and IPAM federation, private endpoint zones published once and consumed everywhere, and the per-cloud forwarding rules held in one place (Decision 3). The design is [Chapter 07](07-cloud-private-endpoints-and-ipam.md); this phase's contribution is the validation matrix. Before the phase closes, every class of name resolves correctly from every origin:

| Name tested | On-premises | Each cloud | Branch (through redirect-dns) |
|---|---|---|---|
| On-premises host names | Native | Through the outbound forwarding rule | Through the agency resolver |
| Cloud host names | Through the inbound endpoint | Native | Through the agency resolver |
| Private endpoint (`privatelink`) names | Private address, not public | Private address | Private address |
| AD locator records | Native | Through the forwarding rule to the DCs | Through the agency resolver |
| OCSP and CRL endpoints | Resolves | Resolves | Resolves |

A private endpoint name that returns a public address from any origin is a failed test, even if the application appears to work.

## Phase 5 — Decommission AD DNS and DHCP

Decommissioning is the one step whose mistakes cannot be rolled back cheaply, so it is gated rather than scheduled. While any domain controller remains, its domain's zones (including `_msdcs`) must be hosted by a DNS service that accepts secure dynamic registration from domain controllers: AD DNS itself, or a DDI platform that supports it. That is why the locator records stay on AD DNS through the hybrid period, reached by forwarding, and why they are the last thing to move.

The gates, all of which must pass:

1. **The inventory reconciles.** Every zone, record, forwarder and scope from Phase 1 is accounted for in the target or deliberately retired, in both directions: nothing missing from the target and nothing unexplained in it. A signed zone counts as moved only when its new chain of trust validates and the old signing has stopped; a signed zone still in transfer holds the gate.
2. **SRV resolution holds.** Every critical locator record resolves from every VNet and every on-premises site, checked every 15 minutes, with 100% success for 30 consecutive days and no open alerts ([Chapter 11](11-operating-the-control-plane.md) has the monitoring).
3. **Parallel operation has run its course.** The program's gate (Risk-based recommended, for the risk of losing records nobody inventoried) is 90 days of parallel operation with no critical alerts and no unresolved drift.
4. **Failover has been tested** on the new resolvers and DHCP servers, not assumed.
5. **The old servers are idle.** A final query-log review shows no direct queries reaching the legacy DNS servers that no longer host locator zones. Domain controllers keep the DNS role, and the locator zones on them keep receiving registrations, until the last domain controller is retired.

![The five gates before AD DNS is decommissioned.](../../images/diagrams/b08-ddi/art/ch10-decommission-gates.png){#fig-ch10-decommission-gates fig-alt="Five gates must all pass before the old servers go. One, nothing is missing: old and new lists match, both ways. Two, SRV never fails: checked every 15 minutes for 30 days. Three, 90 days side by side with no critical alert and no open drift. Four, failover works: tested, not assumed. Five, nobody asks: the old servers are idle. Going too early means no sign-in and no domain join across the whole forest, and it is hard to trace under pressure."}

Then decommission in this order: remove the legacy DNS addresses from DHCP options, Group Policy and VNet settings; remove the on-premises conditional forwarders for zones that have moved; archive the final zone and DHCP exports; de-authorize the old DHCP servers in Active Directory;[^c10-dhcp-indc] and only then remove the DNS and DHCP server roles from servers that no longer host locator zones (the DNS role stays on domain controllers until the last one is retired). The archived exports and the old servers' DNS and DHCP logs are federal records: cybersecurity event logs fall under NARA's General Records Schedule 3.2 item 036, kept 30 months (NARA is revising items 035 and 036, which still cite the rescinded M-21-31, so check the current transmittal), and configuration and change records under GRS 3.1 item 030, so the agency records officer confirms their disposition before anything is destroyed ([Book 00, Chapter 10](../b00-orientation/10-retirement-steady-state-and-success.md#records-before-hardware-the-decommissioning-checklist)).[^c10-grs] Allow a 7-day burn-in with no client impact before the phase closes. The rollback during burn-in is to reinstall the role from the archived exports and put the addresses back into DHCP and Group Policy, which is why the exports are archived before anything is removed.

::: {.callout-warning}
## Do not decommission early
Do not remove legacy DNS servers until the parallel-operation period has passed with no critical alerts. Losing the locator records through a premature decommission causes forest-wide authentication and domain-join failures that are hard to diagnose under pressure.
:::

## Phase 6 — Policy and compliance hardening

With authority moved, the controls that depend on a single governed path can be switched on everywhere: encrypted DNS ([Chapter 05](05-edge-interception-and-bypass.md)), the check that every resolver forwards egress through Protective DNS (required since Phase 2), DNSSEC signing and validation where required ([Chapter 06](06-dns-identity-and-dnssec.md)): signing zones that weren't signed before and turning validation on at every resolver. Zones that were already signed don't wait for this phase; they moved in Phase 3 under the program's signed-zone rule (finish any key rollover in progress before a signed zone moves, start no new rollover while zones are moving, and keep the old signing in place until the new chain of trust validates) and had to validate before the Phase 5 gate, and the monitoring and evidence in [Chapter 11](11-operating-the-control-plane.md). The phase closes when the evidence checklist in Chapter 11 is complete.

## What success looks like

The migration is finished when four things are true and the query logs prove them:

- The same query returns the intended answer, private or public, from every governed origin.
- Private endpoint traffic stays on the private path.
- Nothing depends on a decommissioned DNS server.
- Query logging confirms resolution-path consistency.

The four risks that most often stop it are the ones this chapter's gates exist for: split-brain from missing or stale forwarding rules, private endpoints falling back to public addresses, orphaned SRV records when domain controllers are retired before their records are inventoried, and OCSP or CRL endpoints that resolve from some locations and not others.

Before the next SD-WAN or DDI change, whatever phase the program is in: audit every branch's redirect-dns target; verify the forwarding chain order in the running configuration; complete the AD DNS inventory before touching a domain controller; confirm the sovereign-cloud limits on Microsoft 365 telemetry with the program office if any part of the estate is in GCC Moderate ([Appendix C](appendix-c-applicability.md)); and take open questions to the vendors rather than working around unconfirmed behavior.

## The migration against the workbook's conventions {#b08-10-conventions}

The six phases already carry most of [Book 00, Appendix D](../b00-orientation/appendix-d-control-states-and-evidence.md)'s How template; this table says where each part is, and names the two the phases leave implicit.

**Authority:** Risk-based recommended: the phases, gates and durations are the workbook's position, for the risk of a forest-wide outage from lost locator records; the controls they put in place carry their own authority ([Chapter 03](03-federal-requirements.md)). **Applies:** Environment-dependent: Azure Private DNS behaviors (autoregistration, no signing) shape the rollback and the signed-zone rule, and the GCC Moderate limits are in [Appendix C](appendix-c-applicability.md).

| How template | Where the migration carries it |
|---|---|
| Prerequisites | Phase 1's inventory, committed before anything moves |
| Pilot | Phase 3's first client wave, and the first zone through the cutover loop |
| Report-only or audit phase | Phase 2's read-only synchronization and coexistence, in which the new resolvers answer while authority hasn't moved |
| Enforcement | Each pass through the cutover loop's switch step, then Phase 5's gated decommission |
| Rollback | The cutover loop's rollback point, the three cutover patterns' rollbacks, the wave rollback (revert option 6 or the VNet setting), and the burn-in rollback from archived exports; the Azure Private DNS warning above applies |
| Exclusions | The AD locator zones, which stay with the domain controllers until the last one goes; any zone or scope deliberately retired, recorded in the reconciliation |
| Telemetry | Query logs, drift reports and SRV checks ([Chapter 11](11-operating-the-control-plane.md)) |
| Evidence | The checklist below, and [Chapter 11's sample checklist](11-operating-the-control-plane.md#sample-evidence-checklist) for the finished state |
| Day-two ownership | The DNS service owner and the roles in [Chapter 09](09-who-owns-dns.md) |

: The migration against the How template {.striped .hover}

**Change safety**

| Ring | Scope | Exit criteria |
|---|---|---|
| 0 | One test zone and the DNS team's clients | The cutover loop run end to end, including a rehearsed rollback |
| 1 | The pilot client wave and its zones | No resolution, authentication or application failures for the wave |
| 2 | One department per wave | The same, per wave, with SRV checks passing |
| 3 | The whole organization, then Phase 5 | The Phase 5 gates |

- **Emergency access:** the domain controllers' own DNS and the archived exports stay available until the burn-in ends, so sign-in and domain join never depend on a resolver that is mid-change.
- **Change window:** each switch of authority is a normal change approved by the DNS service owner, made after the TTL was lowered at least 48 hours earlier, with the resolver and directory teams on hand.
- **Backout triggers:** a failed validation at step 3 or step 5 of the cutover loop, any SRV check failure, or a private endpoint name resolving to a public address.
- **Post-change validation:** the cutover loop's validation from every origin, and Phase 4's matrix.

**Control states.** <!-- Book 00, Appendix D: Designed, Configured, Enforced, Evidenced, Operated -->

| State | This page | Evidence |
|---|---|---|
| Designed | [Chapter 08](08-reference-architecture.md)'s five decisions and Phase 1's sorting of every component | The decision record and the "where each component goes" table, filled in |
| Configured | Phase 2 coexistence | Resolver and forwarding-rule exports |
| Enforced | Phases 3 and 5: authority moved and the old servers removed | Delegation and forwarder exports; DHCP option 6 per scope; decommission record |
| Evidenced | Phase 4's matrix and the Phase 5 gates | Validation results from every origin; 30 days of SRV check history |
| Operated | [Chapter 11](11-operating-the-control-plane.md) | Drift reports, anomaly reports and record-hygiene history |

A finding this page addresses is ready for closure when every applicable state has evidence; the authorizing official or assessor decides.

**Evidence checklist**

- [ ] **Configuration:** the Phase 1 inventory JSON and the target configuration exports, in the program's assessment repository
- [ ] **Operational:** query logs, drift reports and SRV check history through parallel operation, at M-26-14 retention
- [ ] **Test:** the cutover loop's validation per zone and wave, the Phase 4 matrix and the failover test (date, tester)
- [ ] **Exception:** zones and scopes retired rather than moved, and internal zones left unsigned, each with its approver
- [ ] **Assessor-ready artifact:** the reconciliation report and the decommission record, traceable to the four above

::: {.callout-note}
## Key takeaways {#what-this-chapter-establishes}
1. The migration runs in six phases: inventory, coexistence, authority, cloud federation, AD DNS and DHCP decommissioning, hardening.
2. Every move of authority is one pass through the same cutover loop, validated from every origin, with a rollback point where the old authority still answers.
3. AD locator records stay where domain controllers can register them until the last domain controller goes; AD DNS and DHCP are decommissioned only through gates, never on a date.
:::

::: {.callout-tip}
## Continue the book
[← Previous: Chapter 09 — Who Owns DNS, DHCP and IPAM](09-who-owns-dns.md) · [Book index](index.md) · [Next: Chapter 11 — Operating the Control Plane: Delegation, Automation and Evidence →](11-operating-the-control-plane.md)
:::

[^c10-dnsserver-module]: Microsoft Learn, "DnsServer Module," <https://learn.microsoft.com/powershell/module/dnsserver/> (accessed Oct 20, 2026).
[^c10-get-rr]: Microsoft Learn, "Get-DnsServerResourceRecord," <https://learn.microsoft.com/powershell/module/dnsserver/get-dnsserverresourcerecord?view=windowsserver2025-ps> (accessed Oct 20, 2026).
[^c10-resolve]: Microsoft Learn, "Resolve-DnsName," <https://learn.microsoft.com/powershell/module/dnsclient/resolve-dnsname?view=windowsserver2025-ps> (accessed Oct 20, 2026).
[^c10-dhcp-export]: Microsoft Learn, "Export-DhcpServer," <https://learn.microsoft.com/powershell/module/dhcpserver/export-dhcpserver?view=windowsserver2025-ps> (accessed Oct 20, 2026).
[^c10-export-zone]: Microsoft Learn, "Export-DnsServerZone," <https://learn.microsoft.com/powershell/module/dnsserver/export-dnsserverzone?view=windowsserver2025-ps> (accessed Oct 20, 2026).
[^c10-pdns-faq]: Microsoft Learn, "Azure Private DNS FAQ," <https://learn.microsoft.com/azure/dns/dns-faq-private> (accessed Oct 20, 2026).
[^c10-autoreg]: Microsoft Learn, "What is the autoregistration feature in Azure DNS private zones?," <https://learn.microsoft.com/azure/dns/private-dns-autoregistration> (accessed Oct 20, 2026).
[^c10-nios-ms]: Infoblox, NIOS 8.5 documentation, introduction to managing Microsoft Windows DNS and DHCP servers from Grid Manager, <https://docs.infoblox.com/space/nios85/35480435> (accessed Oct 20, 2026).
[^c10-pr-overview]: Microsoft Learn, "What is Azure DNS Private Resolver?," <https://learn.microsoft.com/azure/dns/dns-private-resolver-overview> (accessed Oct 20, 2026).
[^c10-vnet-names]: Microsoft Learn, "Configure DNS name resolution for Azure virtual networks," <https://learn.microsoft.com/azure/virtual-network/virtual-networks-name-resolution-for-vms-and-role-instances> (accessed Oct 20, 2026).
[^c10-cf-cmdlet]: Microsoft Learn, "Add-DnsServerConditionalForwarderZone," <https://learn.microsoft.com/powershell/module/dnsserver/add-dnsserverconditionalforwarderzone?view=windowsserver2025-ps> (accessed Oct 20, 2026).
[^c10-az-fwdrule]: Microsoft Learn, "az dns-resolver forwarding-rule," <https://learn.microsoft.com/cli/azure/dns-resolver/forwarding-rule?view=azure-cli-latest> (accessed Oct 20, 2026).
[^c10-pr-quickstart]: Microsoft Learn, "Quickstart: Create an Azure DNS Private Resolver using Azure PowerShell," <https://learn.microsoft.com/azure/dns/dns-private-resolver-get-started-powershell> (accessed Oct 20, 2026).
[^c10-pr-troubleshoot]: Microsoft Learn, "Troubleshoot hybrid DNS resolution failures with Azure DNS Private Resolver," <https://learn.microsoft.com/troubleshoot/azure/dns/troubleshoot-azure-dns-private-resolver-hybrid-resolution-failure> (accessed Oct 20, 2026).
[^c10-set-rr]: Microsoft Learn, "Set-DnsServerResourceRecord," <https://learn.microsoft.com/powershell/module/dnsserver/set-dnsserverresourcerecord?view=windowsserver2025-ps> (accessed Oct 20, 2026).
[^c10-dns-faq]: Microsoft Learn, "Azure DNS FAQ," <https://learn.microsoft.com/azure/dns/dns-faq> (accessed Oct 20, 2026).
[^c10-dhcp-import]: Microsoft Learn, "Import-DhcpServer," <https://learn.microsoft.com/powershell/module/dhcpserver/import-dhcpserver?view=windowsserver2025-ps> (accessed Oct 20, 2026).
[^c10-dhcp-failover]: Microsoft Learn, "DHCP failover overview," <https://learn.microsoft.com/windows-server/networking/technologies/dhcp/dhcp-failover> (accessed Oct 20, 2026).
[^c10-vnet-manage]: Microsoft Learn, "Create, change, or delete a virtual network" (Change DNS servers), <https://learn.microsoft.com/azure/virtual-network/manage-virtual-network> (accessed Oct 20, 2026).
[^c10-vnet-faq]: Microsoft Learn, "Azure Virtual Network frequently asked questions (FAQ)" (Name resolution), <https://learn.microsoft.com/azure/virtual-network/virtual-networks-faq> (accessed Oct 20, 2026).
[^c10-dhcp-indc]: Microsoft Learn, "Remove-DhcpServerInDC," <https://learn.microsoft.com/powershell/module/dhcpserver/remove-dhcpserverindc?view=windowsserver2025-ps> (accessed Oct 20, 2026).
[^c10-roadcloud]: Microsoft Learn, "Transition to the cloud" (Road to the cloud), <https://learn.microsoft.com/en-us/entra/architecture/road-to-the-cloud-migrate> (accessed Jan 1, 2027; copy retrieved Nov 2, 2026). No mention of DNS, DHCP or device name registration.
[^c10-dynupdate]: Microsoft Learn, "Dynamic update" (Windows Server DNS), <https://learn.microsoft.com/en-us/windows-server/networking/dns/dynamic-update> (accessed Jan 1, 2027; copy retrieved Dec 4, 2026). Secure update only in AD-integrated zones and only with Kerberos; dedicated account for DHCP; credentials not backed up; remote access clients don't attempt dynamic update by default.
[^c10-dhcp-policy]: Microsoft Learn, "Add-DhcpServerv4Policy," `-Fqdn` and Example 11, <https://learn.microsoft.com/en-us/powershell/module/dhcpserver/add-dhcpserverv4policy?view=windowsserver2025-ps> (accessed Jan 1, 2027).
[^c10-dhcp-dnsset]: Microsoft Learn, "Set-DhcpServerv4DnsSetting," parameters and Example 5, <https://learn.microsoft.com/en-us/powershell/module/dhcpserver/set-dhcpserverv4dnssetting?view=windowsserver2025-ps> (accessed Jan 1, 2027).
[^c10-dnsclient]: Microsoft Learn, "Policy CSP - ADMX_DnsClient," `DNS_PrimaryDnsSuffix` and `DNS_RegistrationEnabled`, <https://learn.microsoft.com/en-us/windows/client-management/mdm/policy-csp-admx-dnsclient> (accessed Jan 1, 2027). The page doesn't describe devices that aren't domain joined.
[^c10-nios-ddns]: Infoblox, NIOS documentation, "Configuring DHCP for DDNS," <https://docs.infoblox.com/exportword?pageId=3245983> (search excerpt read Jan 1, 2027; the full page couldn't be opened). Enable DDNS Updates, Option 81 support, Interim and Standard update methods.
[^c10-nios-allow]: Infoblox, NIOS 9.0 documentation, "Configuring DNS Servers for DDNS," <https://docs.infoblox.com/space/nios90/280272279/Configuring+DNS+Servers+for+DDNS> (search excerpt read Jan 1, 2027). Updates are refused by default; TSIG authenticates them.
[^c10-grs]: National Archives, General Records Schedule 3.2, *Information Systems Security Records* (Transmittal 33, January 2023), item 036, <https://www.archives.gov/files/records-mgmt/grs/grs03-2.pdf>; General Records Schedule 3.1, *General Technology Management Records* (Transmittal 30, November 2019), item 030, <https://www.archives.gov/files/records-mgmt/grs/grs03-1.pdf> (both accessed Oct 23, 2026).
