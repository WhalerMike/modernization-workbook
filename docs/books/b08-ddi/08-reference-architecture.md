---
title: "Chapter 08 — Reference Architecture and the Five Critical Decisions"
description: "The end-to-end governed resolution path, the five configuration decisions that carry most of its operational risk and how to check each one, the components of a DDI policy plane, the move from per-cloud syncs to one authoritative state, how the design changes across commercial and federal clouds, and the naming rules that make a subdomain a policy unit, the questions still open with vendors."
doc-type: workbook-chapter
audience: [Executive, Technical, Customer]
family: b08-ddi
book: B08
part: What
series-order: 8
status: baseline
lifecycle: active
tiers_adopted: []
lifecycle_review: 2027-04-01
---

# Chapter 08 — Reference Architecture and the Five Critical Decisions

*The architecture is simple to draw; the risk sits in five settings that are easy to get wrong and hard to see when they are.*

::: {.callout-note}
## In this chapter
The governed resolution path from the branch edge to the per-cloud private zones, and the five configuration decisions that carry most of its operational risk, each with the check to run before the next change. What a DDI policy plane is made of and how it relates to the cloud DNS services it governs. How to structure the namespace so a subdomain stands for one owner, one boundary and one policy set. The target operating model for agencies that already copy records into every cloud, how the design differs between commercial and federal clouds, and the vendor questions that are still open.
:::

![The chapter on one page.](../../images/diagrams/b08-ddi/art/ch08-opening.png){#fig-ch08-opening fig-alt="Chapter overview. Reference Architecture and the Five Decisions: It is easy to draw. Five settings are easy to get wrong. Part 1, Someone asks: At any office. A laptop; A server. Part 2, Your resolver first: Always. It uses your rules; It writes it down. Part 3, Then the right place: It sends it on. A cloud's private zone; Protective DNS (For the internet). Part 4, The answer: The same everywhere. From each office and cloud. Five decisions to check: Where does the router send it?; Who is asked first?; Who owns each cloud's rules?; Did you list AD's records?; Can all read the CRL? Check what is running, not what the drawing says."}

## The end-to-end resolution flow and five decisions

![Reference architecture: a single authoritative DDI policy plane and the five decisions.](../../images/diagrams/b08-ddi/art/ch08-reference-architecture.png){#fig-ch08-reference-architecture fig-alt="The path every query should take. A device at a branch asks; decision 1 is where the edge sends it. The agency resolver is the first stop; decision 2 is that it is always asked first. The DDI policy plane holds the rules; decision 3 is forwarding for every cloud. Private zones in Azure, AWS and the other clouds give the answer. Everything bound for the internet goes through CISA Protective DNS. Decision 4: list AD DNS before you retire it, because what is lost with the last server cannot be recovered. Decision 5: revocation addresses work from on premises, every cloud and every branch."}

The end-to-end resolution flow runs from the SD-WAN branch edge, through a network-addressable agency-controlled resolver, into the DDI policy plane (policy, response policy zones, DNSSEC, IPAM) and on to per-cloud private zones and authoritative services. Internet-bound recursion leaves through CISA's Protective DNS Resolver, which federal civilian executive branch agencies are required to use and which blocks, redirects or sinkholes queries that match threat indicators before they reach a malicious destination.[^c08-cisapdns] The same path covers on-premises clients, which reach the agency resolver directly, and cloud workloads, which reach the policy plane through the per-cloud forwarding in Chapter 07.

Five decisions carry most of the operational risk. Each one fails silently: the query still resolves, just outside policy or to the wrong address. Each therefore comes with a check to run in the live configuration, not the design document, before the next SD-WAN or DDI change.

### Decision 1 — the redirect-dns destination

The SD-WAN redirect-dns target (Chapter 05) must be a network-addressable resolver under agency control: a DDI resolver or forwarding proxy at the branch or in a regional hub. It must never be a client-side loopback stub, because the edge redirects to an IP address on the network and cannot reach an agent listening on the client itself. Endpoint DNS agents commonly work that way; Infoblox Endpoint, for example, listens on port 53 on the device's loopback address (127.0.0.1, or 127.0.0.2 on macOS) and forwards over DNS over TLS on TCP 443.[^c08-ibxendpoint] An endpoint agent protects the roaming device; it does not replace the branch resolver.

- **Check:** read the redirect-dns target from every branch's running data policy and confirm each is an agency resolver address. Any other target bypasses the policy plane for every query from that branch, and nothing alerts on it.

### Decision 2 — forwarding chain order

Any additional resolver, such as a SASE provider's DNS service, must be a forwarding target of the agency-controlled resolver, never the redirect-dns target. The agency resolver is always the first hop under agency policy control, so its response policy zones, DNSSEC validation and logging apply before anything else sees the query. The correct order is: branch or on-premises client → agency resolver → DDI policy plane → optional SASE DNS → CISA Protective DNS. [Appendix C](appendix-c-applicability.md) covers the environments where Protective DNS doesn't apply.

- **Check:** trace the order in the running configuration, not just the presence of each element. A chain with every component present but the SASE service first is the common failure.

![The agency resolver comes before any other DNS service.](../../images/diagrams/b08-ddi/art/ch08-forwarding-order.png){#fig-ch08-forwarding-order fig-alt="The agency resolver goes first. Right order: device, agency resolver, SASE DNS if used, Protective DNS. Wrong order: device, SASE DNS, agency resolver, Protective DNS. In the wrong order, block lists, DNSSEC checks and logs no longer come first."}

### Decision 3 — per-cloud conditional forwarding

The policy plane holds the authoritative forwarding rules for every private namespace across every cloud and VMware environment, and pushes the same rules to every resolver that clients use, branch resolvers included. Rules kept in only one place (for example on the data center grid but not on branch resolvers) leave the other origins without private resolution. The targets differ by platform (Chapter 07):

| Namespace | Forward to |
|---|---|
| Azure services behind private endpoints | Azure DNS Private Resolver inbound endpoints, for each service's public zone (for example `database.windows.net`), not the `privatelink` zone[^c08-azpe] |
| Azure private zones for agency namespaces | Azure DNS Private Resolver inbound endpoints |
| Route 53 private hosted zones | Route 53 VPC Resolver inbound endpoints[^c08-r53] |
| Google Cloud private zones | Cloud DNS inbound server policy entry points |
| Oracle Cloud Infrastructure private views | The VCN resolver's listening endpoint |
| On-premises namespaces, from each cloud | The agency resolvers, through each cloud's outbound path (Resolver rules, forwarding rulesets, forwarding zones, OCI forwarding endpoint and resolver rules, NSX FQDN zones) |

- **Check:** for one representative name in each private namespace, resolve it from on-premises, from each cloud and from a branch, and compare the answers. Any origin that returns a public address or NXDOMAIN has a missing or stale rule.

### Decision 4 — AD DNS inventory before retirement

SRV records, conditional forwarders and namespace delegations held in AD DNS are all inventoried before any domain controller is decommissioned, and everything except the locator records is reprovisioned in the policy plane by then (Chapter 04). The locator records move last, or lapse, because they stay where domain controllers can register them. Skipping the inventory cannot be undone: once the last domain controller holding a zone is gone, its records cannot be recovered from it.

- **Check:** the inventory export exists, is dated, and has been reconciled against the policy plane before a decommissioning change is approved.

### Decision 5 — OCSP and CRL reachability from every origin

PKI validation endpoints must resolve consistently from on-premises, every cloud and every branch (Chapter 06). OCSP and CRL names that exist only in AD DNS today must be published in the policy plane with forwarding that makes them reachable from cloud-originated queries; otherwise certificate validation fails in the cloud while it succeeds on premises, and the failure looks like a certificate problem.

- **Check:** resolve every OCSP responder and CRL distribution point named in the agency's issuing CA certificates from each origin, and fetch one response from each.

![One check for each of the five decisions.](../../images/diagrams/b08-ddi/art/ch08-five-checks.png){#fig-ch08-five-checks fig-alt="Five checks to run before the next change, on what is running and not on what the design says. One, where the edge sends DNS: read the target on every branch and confirm each one is an agency resolver. Two, forwarding order: trace a query step by step and confirm the agency resolver is first. Three, cloud forwarding: ask for one name from everywhere and compare the answers. Four, the AD inventory: find the export and confirm it is dated and matches. Five, revocation addresses: fetch one answer from each place and confirm every one replies."}

## Subdomains as a policy unit

The five decisions govern how a query travels. This section governs what the names mean, because every control that is written against a name inherits the structure of the namespace. The workbook's recommended position is **one subdomain for one owner, one authorization boundary and one policy set.** A subdomain isn't a security boundary by itself. It becomes one only where a control is bound to it: a certificate whose scope stops at that subdomain, a response policy rule, a Layer 7 firewall rule, a DNS view, or a dynamic-update and zone-transfer permission. When the namespace lines up with boundaries that already exist (authorization boundaries, environments, clouds), each of those controls can be written once, against a name. The agency decides how far to apply it.

The federal anchor is the Federal PKI Common Policy, which already ties certificate scope to the system boundary. A wildcard may cover only subdomains within one application, cloud service or system accreditation boundary, and must not be used in subdomains that host more than one distinct application platform. The agency must show evidence of that scope before requesting one, and a wildcard can't sit directly to the left of an agency's own name, so `*.[agency].gov` isn't allowed; a third-level wildcard for a name dedicated to one application, such as `*.[application].gov`, can be.[^c08-fpki] The Federal Public Trust TLS policy has its CAs refuse `*.gov` outright and check CAA records before issuing for any .gov name.[^c08-fptls] NIST SP 800-81r3 supplies the DNS hygiene around the names: separate internal and external servers, restricted dynamic updates and transfers, delegation checks and dangling-record cleanup, and, for mobile hosts that validate DNSSEC, different names for internal and external zones.[^c08-nist81] Neither source prescribes subdomains as a policy unit; that is the workbook's design built on them.

### Order the labels by what controls bind to

| Axis | Where the label goes | Why there | Example |
|---|---|---|---|
| **System** (authorization boundary) | First label under the apex | Certificate scope, ownership, change approval and delegation all follow the boundary | `grants.agency.example` |
| **Environment** | Under the system | Production and non-production are usually separate boundaries with separate policies | `test.grants.agency.example` |
| **Platform** (cloud) | Internal namespace only | Resolution authority has to follow the platform that answers ([Chapter 07](07-cloud-private-endpoints-and-ipam.md)) | `grants.azure.int.agency.example` |
| **Geography** | Only where a region carries its own certificate, policy or routing | A region label is a residency or containment scope, and every extra label adds split-brain exposure ([Chapter 06](06-dns-identity-and-dnssec.md#geographic-scoping-wildcards-sans-and-name-constraints)) | `app.eastus.agency.example` |
| **Function** (`api`, `auth`, `vc`, `mgmt`) | Only where one platform serves the whole function | A function label spans many systems unless one gateway or proxy terminates it | `vc.agency.example` for one conferencing platform |

![What each label in a name stands for.](../../images/diagrams/b08-ddi/art/ch08-name-anatomy.png){#fig-ch08-name-anatomy fig-alt="How to read the name test.grants.agency.example. The label test is the environment: production or not. The label grants is the system: one owner, one boundary and one set of rules. The label agency.example is the agency's registered domain. Add cloud and region labels only where something depends on them. Leave the org chart out of DNS, because departments change and names should not."}

- **Keep the apex minimal and signed.** The public apex holds only what must be public: web, mail, domain-verification TXT records and the Microsoft 365 records.
- **Use a distinct internal name.** Microsoft recommends a registered name for Active Directory, typically a new prefix under a domain the agency already owns, such as `corp.agency.example`, and advises against internal and external namespaces that overlap.[^c08-adname][^c08-dnsns] SP 800-81r3 adds that different internal and external names spare mobile hosts from reconfiguring DNSSEC validation as they move.[^c08-nist81] Under a .gov domain, HTTPS still applies inside: M-22-09 requires agencies to work with CISA to preload their .gov domains in browsers as HTTPS-only, the DotGov program has preloaded every newly registered .gov domain automatically since 2020, and a preload entry covers every subdomain, internal ones included.[^c08-m2209][^c08-hsts] Browsers therefore reach any web service under a preloaded domain only over HTTPS with a certificate they trust, such as one from the agency's own CA, and can't click through a certificate error. The rule binds web browsers, not LDAP, Kerberos or other directory protocols.
- **Keep depth shallow.** A certificate wildcard matches exactly one label ([Chapter 06](06-dns-identity-and-dnssec.md#geographic-scoping-wildcards-sans-and-name-constraints)), so three or four labels below the apex keep wildcards usable.

### Where service records live

SRV, MX, TXT and TLSA records map an estate for anyone who can read them; SP 800-81r3 treats them as reconnaissance data.[^c08-nist81] Segregate them by who may see them, who may write them and where they resolve.

| Record set | Where it lives | Who writes it | Who can see it |
|---|---|---|---|
| **AD locator** (`_msdcs`, `_sites`, `_tcp`, `_udp`, `DomainDnsZones`, `ForestDnsZones`) | Internal namespace only, under the AD domain; [Chapter 04](04-active-directory-dns-departure.md) has the two ways to host them | Domain controllers only, by secure dynamic update (GSS-TSIG) | Internal view only; transfers only to named secondaries |
| **Microsoft 365** (verification, autodiscover, MX, SPF, DKIM, DMARC, Teams federation) | Public apex | Change-controlled, static | External view: they are meant to be public |
| **Unified communications** (SIP, H.323, conferencing SRV) | Its own subdomain, such as `vc.agency.example` | Change-controlled, static | Public SRV only for federation and interoperability; internal SRV in the internal view |
| **Workload service discovery** (SRV per application) | Under the system's subdomain | The system's pipeline, with a TSIG key scoped to that subdomain | Internal view |

Following SP 800-81r3,[^c08-nist81] zones that accept dynamic updates are kept apart from static zones on dedicated hidden primaries; each dynamic subdomain names its allowed update senders (domain controller accounts for AD, the DHCP server's dedicated credentials for client records as in [Chapter 04](04-active-directory-dns-departure.md#secure-dynamic-updates-and-the-dhcp-server), one pipeline TSIG key per system); domain controllers that must stay out of some locator records, such as branch domain controllers kept out of the site-less records, get the `DnsAvoidRegisterRecords` registry value on each of them rather than the Group Policy setting, because Microsoft documents a defect in which SRV exclusions applied through the policy make records disappear and reappear ([Book 02, Chapter 08](../b02-identity/08-assessing-the-forest.md) has the commands);[^c08-dnsmissing] and zone transfers are limited by access list to named secondaries, authenticated with TSIG or carried over TLS.

### Certificates by subdomain

| Rule | Source |
|---|---|
| No apex wildcard. For .gov it isn't allowed at all | Federal PKI Common Policy;[^c08-fpki] Federal Public Trust TLS policy[^c08-fptls] |
| A wildcard covers one system boundary, and every place its private key is stored is secured to the level all the applications it covers require | Federal PKI Common Policy;[^c08-fpki] NSA[^c08-alpaca] |
| Prefer one certificate per application. A wildcard is acceptable on a gateway or proxy that routes for the applications behind it | NSA[^c08-alpaca] |
| Turn on SNI filtering at the application gateway or web application firewall in front of servers that share a certificate | NSA[^c08-alpaca] |
| Publish CAA per zone, and `issuewild ";"` on zones that must never receive a wildcard | RFC 8659 ([Appendix A](appendix-a-dns-record-types.md)) |
| ACME `dns-01` makes the zone the issuance gate, so only the system's pipeline may write `_acme-challenge` in its subdomain | [Chapter 06](06-dns-identity-and-dnssec.md) |
| `*.zone` never covers the apex. Request both names when both are needed | AWS Certificate Manager;[^c08-acm] Application Gateway host names[^c08-appgw] |

### Firewall and filter rules by subdomain

A subdomain is a reliable selector at the DNS layer and at Layer 7. It is a weak one at Layers 3 and 4, where a name becomes IP addresses that other names may share.

| Device or service | How it matches a subdomain | Limits |
|---|---|---|
| **DDI response policy zones** | Rules per name; RPZs are assigned and ordered per DNS view[^c08-ibxrpz] | Apply only at the resolver that answers, so clients must not bypass it ([Chapter 02](02-split-brain-dns.md), [Chapter 05](05-edge-interception-and-bypass.md)) |
| **Azure DNS resolver policy** | Domain lists in priority order; a rule on a parent domain applies to its subdomains[^c08-azrp] | Links only to virtual networks in its own region, one policy per network |
| **Route 53 Resolver DNS Firewall** | Domain lists with `*.example.com` entries, listed beside `example.com`; inspects the whole CNAME chain by default[^c08-r53fw] | Query logs carry the VPC ID, except when logging is applied through a Route 53 Profile[^c08-r53ql] |
| **Azure Firewall application rules** | Host header for HTTP, SNI only for HTTPS; wildcards allowed[^c08-azfwrules] | `*.contoso.com` doesn't match `contoso.com`[^c08-azfwfaq] |
| **Azure Firewall network rules** | FQDNs resolved to addresses; needs the firewall's DNS proxy[^c08-azfwfqdn] | Wildcard FQDNs work only in West Central US, East Asia and UK South, so use application rules in US regions[^c08-azfwfqdn] |
| **AWS Network Firewall** | `.example.com` matches the name and all its subdomains, by SNI for HTTPS and Host for HTTP; a resolved-domain target covers other protocols[^c08-anfw] | AWS warns that SNI and Host values can be manipulated; a central firewall's `HOME_NET` must include the spoke ranges[^c08-anfw] |
| **Palo Alto Networks firewalls** | Custom URL categories: `*` matches one or more labels, `^` exactly one[^c08-panurl] | `*.example.com` doesn't match `example.com`; FQDN address objects take no wildcards[^c08-panfqdn] |

- **Write policy at the DNS layer first.** It is the one place every protocol passes through. Add Layer 7 rules for HTTP and HTTPS on top.
- **List the apex explicitly.** Most products' `*.zone` excludes it.
- **Resolve through the agency resolver and the right view.** An FQDN object enforces whatever answer the firewall itself receives.
- **Keep segmentation and identity as the actual boundary.** The subdomain is how that boundary gets a name, not a substitute for it.

### Private DNS by cloud

- **The agency's own names get one child zone per cloud,** such as `azure.int.agency.example` and `aws.int.agency.example`, each authoritative in its cloud, with the DDI platform holding the parent and the internal view. The parent forwards to each cloud's inbound resolver endpoint, never delegates to it (Decision 3; [Chapter 07](07-cloud-private-endpoints-and-ipam.md)).
- **Route 53 Profiles** share private hosted zones, Resolver rules and DNS Firewall rule groups across many VPCs; a single private hosted zone is limited to 300 VPC associations. When Profiles overlap, the first Profile in priority order that matches wins even if a later one is more specific, and that answer is then compared with the VPC's own settings, where the most specific name wins.[^c08-r53profiles]
- **A missing record in the most specific private zone is NXDOMAIN.** Route 53 doesn't fall back to the parent zone unless public fallback is turned on for that private zone, and Azure offers fallback only on `privatelink` zones.[^c08-r53pvt][^c08-aznx] [Chapter 06](06-dns-identity-and-dnssec.md) calls this geographic split-brain; monitor for NXDOMAIN, not only wrong answers.
- **DDI cloud sync has limits.** Infoblox's Universal DDI, for example, can't create Azure or Route 53 private zones, syncs only simple-routing records, and the Split View or Consolidate choice can't be changed after discovery is configured.[^c08-ibxsync] Create the zones in code and let the DDI platform import them.
- **Provider service names aren't split by cloud; they're centralized.** `privatelink` zones are Microsoft's names, not the agency's, and are held once in the connectivity subscription ([Chapter 09](09-who-owns-dns.md)).

The subdomain's owner is the system owner, and high-impact changes (NS and DS, SRV and `_msdcs`, wildcards, response policy) go to the DNS service owner ([Chapter 09](09-who-owns-dns.md)). Retiring a system removes its delegation and zone data together, and stale and dangling records are cleaned up as [Chapter 11](11-operating-the-control-plane.md#record-hygiene) describes.

### Where each kind of identity lives

Active Directory carried organizational structure in its OU tree. Microsoft Entra ID has no OUs, so structure becomes attributes ([Book 03, Chapter 05](../b03-hr-identity/05-the-provisioning-pipeline.md)), and the same rule applies to DNS: the org chart doesn't go into the namespace. Names follow two things only. **Host names follow the platform:** where something runs, and so who answers for it. **Service names follow the system:** what it is, and so its owner, boundary and certificate.

The workbook's recommended position is one internal label under the agency's existing registered domain, such as `int.agency.example`, rather than a separately registered internal name. Microsoft supports either, provided the internal and external namespaces don't overlap;[^c08-dnsns] a newly registered .gov domain would be preloaded for HTTPS just the same ([above](#order-the-labels-by-what-controls-bind-to)); and one registered domain means one set of DNSSEC signing, CAA records and domain monitoring to keep. The agency decides.

| Was in an AD OU | DNS home | Who registers the record | View and policy |
|---|---|---|---|
| **People** | No host records. Their DNS presence is the UPN and mail suffix, which must be a verified domain ([Book 02, Chapter 09](../b02-identity/09-building-the-entra-target.md#upn-suffixes-and-alternate-login-id)) | Not applicable | No per-department subdomains; department is an attribute |
| **Clients** (PCs and laptops) | One dynamic zone, such as `clients.int.agency.example`, or one per site where sites need separate scavenging and ownership | The DHCP server on the client's behalf, with its dedicated credentials ([Chapter 04](04-active-directory-dns-departure.md#secure-dynamic-updates-and-the-dhcp-server)). A Microsoft Entra joined device has no AD computer account, so a secure-only zone refuses its own updates, which can use only Kerberos.[^c08-dynupdate] Set its primary DNS suffix through Intune with the `DNS_PrimaryDnsSuffix` policy[^c08-dnsclient] | Internal view only; a dynamic zone on a dedicated hidden primary, with scavenging on. No certificates or firewall rules are written against client names: client policy keys on address and identity |
| **Servers** (hosts) | The platform zone: `azure.int.agency.example`, `aws.int.agency.example`, or a per-site on-premises zone | IaC or IPAM, static. Azure autoregistration only where it fits, because a virtual network can autoregister into one zone only ([Chapter 07](07-cloud-private-endpoints-and-ipam.md)) | Internal view; host names are infrastructure, owned by the platform team |
| **Domain-joined machines, until AD retires** | The AD domain zone as it is today, such as `corp.agency.example` | Netlogon and the DNS client, by secure dynamic update | Nothing new goes into this zone. Each machine moves to its platform or client zone when it leaves the domain |
| **Infrastructure management interfaces** (switches, routers, firewalls, BMCs, hypervisors, storage controllers) | `mgmt.int.agency.example`, internal only | IPAM or IaC, static | Internal view only, with its own response policy allow-list, reachable only from privileged access paths. Intune enrollment needs no management subdomain, only the `enterpriseenrollment` record at the public apex ([Appendix A](appendix-a-dns-record-types.md#the-microsoft-365-public-record-set)) |
| **Applications and services** | The system's subdomain: `grants.agency.example` for public names, `grants.int.agency.example` for internal ones. Each service name is a CNAME or alias to its gateway, load balancer or host | The system's pipeline, with a TSIG key scoped to that subdomain | Certificates, CAA, DNS firewall and Layer 7 rules are written per system subdomain (above) |
| **Non-person identities** (service accounts, service principals, managed identities) | No DNS records of their own: they authenticate to service names; they aren't endpoints | Not applicable | Their trust ties to the application's names through Kerberos SPNs ([Chapter 04](04-active-directory-dns-departure.md)) and redirect URIs ([Chapter 06](06-dns-identity-and-dnssec.md#redirect-uris-and-dns-ownership)) |
| **AD locator and service records** | The AD domain's underscore zones (above; [Chapter 04](04-active-directory-dns-departure.md)) | Domain controllers | Internal view only, until the last domain controller is gone |

Splitting host names from service names is what keeps a subdomain standing for one authorization boundary. A server can move from on premises to Azure, and one system can span two clouds: the host name changes with the platform, but the service name, its certificate and its firewall rules stay with the system. In the OU world one object carried both meanings, and every move renamed something that policy depended on.

![Host names follow the platform; service names follow the system.](../../images/diagrams/b08-ddi/art/ch08-host-and-service.png){#fig-ch08-host-and-service fig-alt="Two names for two different things. The host name follows where it runs: srv1.azure.int.agency.example before a move becomes srv1.aws.int.agency.example after it. The service name follows what it is: grants.agency.example stays the same before and after. Users, certificates and firewall rules follow the service name, so a move does not break them."}

## What a DDI policy plane is made of

The policy plane is not one box. It has three parts, and products package them differently:

- **An authoritative and recursive DNS and DHCP layer** on premises: appliances or virtual appliances that host internal zones (replacing AD DNS), act as the recursive resolvers clients use, and apply response policy zones and DNSSEC. In a replicated grid each member answers from its local copy of the database, so a change made at the primary reaches remote members after a replication delay that grows with distance. The workbook's recommended position is that grid changes converge in seconds, not milliseconds, and that time-critical security changes (an emergency block, for example) must be verified on the members that serve the affected clients.
- **A management and policy plane**, increasingly delivered as a cloud service, that holds the system of record for zones, forwarding rules, IPAM data and security policy and pushes them to every managed surface.
- **Local resolvers and agents** at branches, in cloud networks and on roaming endpoints, which keep resolving from local state if the management plane is unreachable (Chapter 12).

The relationship to cloud DNS is overlay management, not replacement. Route 53 still serves Route 53 zones and Azure Private DNS still serves Azure private zones; the policy plane holds one policy object, propagates it to every managed surface, and shows the state of all of them in one place.

![The three parts of a DDI policy plane.](../../images/diagrams/b08-ddi/art/ch08-policy-plane-parts.png){#fig-ch08-policy-plane-parts fig-alt="The policy plane is not one box and does not replace cloud DNS. On premises, DNS and DHCP servers hold internal zones, answer clients and apply the block lists. Management is the system of record: rules, zones and addresses, pushed out from one place. At the edges, local resolvers and agents keep answering if management is down. Azure still serves Azure names and AWS still serves AWS names; the policy plane keeps one set of rules across all of them."}

Infoblox is one example. Its on-premises grid is NIOS (with NIOS-X as the newer server form), and its cloud-delivered management plane is Universal DDI, formerly BloxOne DDI, whose management now covers DNS records in Amazon Route 53, Azure DNS and Google Cloud DNS, Windows Server DNS and DHCP configuration, and external authoritative DNS providers such as Cloudflare and Akamai.[^c08-ibxrelease] Its documented Azure DNS limits are in Chapter 07. On authorization, the FedRAMP-listed offering is **Infoblox Government Cloud**, a SaaS service in AWS GovCloud (US) that is FedRAMP Certified at Moderate (package FR2017257053) and whose listed scope includes Universal DDI and Universal Asset Insights.[^c08-fedramp] A July 2026 Infoblox press release describes that offering as including Universal DDI Management, NIOS-X Servers and Universal Asset Insights; the release doesn't date the certification, which the Marketplace records as December 2022.[^c08-ibxpr] On-premises NIOS appliances are not a FedRAMP cloud service; they sit inside the agency's own authorization boundary (Chapter 03). Other enterprise DDI platforms, and cloud-native resolvers managed as code, are evaluated against the same requirements in Chapter 12.

## Moving from per-cloud local syncs to a unified control plane

Agencies that already copy DNS records into each cloud provider should change the operating model from "author copies in every silo" to "one authoritative policy and state plane that the silos consume."

### Target operating model

- The DDI policy plane holds the system of record for zones, forwarding rules, IPAM data and security policy.
- Cloud DNS services (Route 53, Azure Private DNS, Google Cloud DNS and others) become synchronized targets or forwarding destinations rather than independently authored sources. Self-managed DNS servers in a cloud, such as BIND, are held to the same rule; the evaluation [Cloud DNS on AWS, Azure and Oracle Cloud](../../evaluations/cloud-dns-resolvers-infoblox-bind.md) (in review) gives an alignment checklist.
- SD-WAN redirect-dns and other edge interceptors point at network-addressable resolvers inside the governed path.
- AD DNS is inventoried and either coexists during the transition or is migrated; Entra ID does not inherit SRV, LDAP or Kerberos records (Chapter 04 and Book 02's [hidden migration surface](../b02-identity/04-the-hidden-migration-surface.md)).

### Expected improvements

- Far less unintentional split-brain for private endpoints and SaaS resolution.
- Faster, safer change: a new private endpoint or application namespace is published once.
- Uniform Protective DNS, logging and, where required, DNSSEC validation for the queries that matter.
- One hybrid inventory instead of islands of address and name data.
- A cleaner AD retirement path and fewer "works in one cloud but not another" incidents.

## Commercial and federal clouds compared

The architecture is the same in every environment; authorization and a few integrations change. A Moderate system can run in commercial regions or in a government region such as AWS GovCloud (US); AWS publishes FedRAMP scope per service and per Region,[^c08-aws-fedramp] so the government regions appear here as a Moderate location, not only a High one. The [Applicability](appendix-c-applicability.md) page explains each environment, and the table summarizes what changes for this chapter's components.

*High only* marks material that applies to FedRAMP High environments, not to the Moderate civilian baseline this workbook targets. It's kept as an optional reference.

| Component | Moderate: commercial regions (including Microsoft 365 GCC Moderate) | Moderate: AWS GovCloud (US) | FedRAMP High (High only) |
|---|---|---|---|
| Cloud-delivered DDI management plane | Must hold a FedRAMP certification at Moderate or higher; the agency authorizes its own DDI system that uses it; Infoblox Government Cloud is listed at Moderate[^c08-fedramp] | Same as commercial; Infoblox Government Cloud is itself hosted in AWS GovCloud (US)[^c08-fedramp] | A Moderate certification does not cover High; use a service certified at the required level or keep the policy plane inside the agency's boundary |
| On-premises and in-tenant resolvers and grid | Inside the agency boundary | Inside the agency boundary | Inside the agency boundary |
| SD-WAN redirect-dns to agency resolvers (Decisions 1 and 2) | Applies | Applies | Applies |
| Response policy zones, DNSSEC, Protective DNS forwarding | Applies | Applies | Applies (air-gapped enclaves differ; see Applicability) |
| AD DNS inventory before retirement (Decision 4) | Required | Required | Required |
| OCSP and CRL reachability (Decision 5) | Required | Required | Required |
| Azure private endpoint zones | Commercial zone names (`privatelink.*.windows.net` and similar); Chapter 07[^c08-azpezones] | Commercial zone names; Azure workloads run in commercial Azure | Commercial zone names, as in the commercial column |
| AWS VPC IPAM allocation from an external IPAM | Available in commercial Regions | Not available in AWS GovCloud (US); use reservation and reconciliation[^c08-awsipam] | Not available in AWS GovCloud (US) |
| Microsoft 365 informed network routing | Worldwide commercial tenants only; not GCC Moderate[^c08-inr] | Not in GCC Moderate; the cloud region doesn't change the Microsoft 365 tenant | Not available[^c08-inr] |
| Microsoft 365 optimization | Local breakout and application-aware routing (Chapter 05) | Same | Same |

## Questions to settle with vendors

Some behaviors that the five decisions depend on are not documented by any vendor. Take these to the vendors directly rather than designing around assumptions:

1. **Endpoint agents and redirect-dns.** Can the DDI vendor's endpoint agent act as a network-addressable proxy that redirect-dns can target, or only as a loopback stub? Infoblox's documentation describes a loopback listener,[^c08-ibxendpoint] which is why Decision 1 requires a branch resolver; confirm with each vendor.
2. **Cloud DNS synchronization and private endpoints.** Do the vendor's documented Azure DNS synchronization limits affect private endpoint zones or conditional forwarding for Azure-managed namespaces? The limits are published; their effect on private endpoints is not (Chapter 07).
3. **Namespace tracking.** Does the vendor's IPAM track wildcard records and subdomain occupancy, or only host-level A and AAAA records?
4. **Source address under redirect-dns.** When the SD-WAN edge redirects a query, does the resolver see the client's address or the edge router's? The answer decides whether per-client policy and logging work at the branch.
5. **Telemetry in government clouds.** Is there a roadmap for informed network routing, or an equivalent telemetry mechanism, in GCC Moderate?
6. **Migration guidance.** Is there a published path from AD DNS to the vendor's grid and management plane for agencies part-way through AD retirement?

::: {.callout-note}
## Key takeaways {#what-this-chapter-establishes}
1. The governed path is SD-WAN edge, agency resolver, DDI policy plane, per-cloud private zones, with egress through Protective DNS.
2. Five decisions carry most of the operational risk; each fails silently and needs a check in the running configuration.
3. Cloud DNS services become consumers of one authoritative state, not independently authored sources; the policy plane overlays them rather than replacing them.
4. Authorization, not architecture, is what changes between commercial and federal clouds.
5. A subdomain is a policy unit only where controls are bound to it: one owner, one authorization boundary and one policy set per subdomain lets certificates, DNS and Layer 7 rules be written once against a name. Host names follow the platform, service names follow the system, and the org chart stays out of DNS.
:::

::: {.callout-tip}
## Continue the book
[← Previous: Chapter 07 — Cloud Private Endpoints, SDN and IPAM Consistency](07-cloud-private-endpoints-and-ipam.md) · [Book index](index.md) · [Next: Chapter 09 — Who Owns DNS, DHCP and IPAM →](09-who-owns-dns.md)
:::

[^c08-cisapdns]: Cybersecurity and Infrastructure Security Agency, "Protective Domain Name System (DNS) Resolver," <https://www.cisa.gov/resources-tools/services/protective-domain-name-system-dns-resolver> (accessed Oct 20, 2026).
[^c08-ibxendpoint]: **Third-party source (vendor).** Infoblox documentation, "Managing Endpoint," <https://docs.infoblox.com/space/BloxOneThreatDefense/35374260/Managing+Endpoint> (accessed Oct 20, 2026).
[^c08-azpe]: Microsoft Learn, "Azure Private Endpoint DNS integration scenarios," <https://learn.microsoft.com/azure/private-link/private-endpoint-dns-integration> (accessed Oct 20, 2026).
[^c08-r53]: AWS, *Amazon Route 53 Developer Guide*, "What is Route 53 VPC Resolver?," <https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resolver.html> (accessed Oct 20, 2026).
[^c08-ibxrelease]: **Third-party source (vendor blog).** Infoblox, "November 2025 – January 2026 Innovations: What's New in Infoblox DDI," <https://www.infoblox.com/blog/company/november-2025-january-2026-innovations-whats-new-in-infoblox-ddi/> (accessed Oct 20, 2026).
[^c08-aws-fedramp]: Amazon Web Services, "FedRAMP" (US East/West "FedRAMP Certified Class C (formerly Moderate baseline)"; GovCloud (US) "FedRAMP Certified Class D (formerly High baseline)"), <https://aws.amazon.com/compliance/fedramp/>; and "FedRAMP — Services in Scope" (per-service, per-Region columns), <https://aws.amazon.com/compliance/services-in-scope/FedRAMP/> (accessed Oct 29, 2026).
[^c08-fedramp]: FedRAMP, Marketplace product data (entry FR2017257053, Infoblox Government Cloud: FedRAMP Certified, Moderate, since December 15, 2022; AWS GovCloud (US)), <https://www.fedramp.gov/marketplace/products.json> (accessed Oct 20, 2026).
[^c08-ibxpr]: **Third-party source (vendor).** Infoblox, "Infoblox Government Cloud Achieves FedRAMP Moderate Certification, Bringing Modern DDI and Asset Visibility to Federal Agencies," press release, July 22, 2026, <https://www.infoblox.com/news/press-releases/infoblox-government-cloud-achieves-fedramp-moderate-certification-bringing-modern-ddi-and-asset-visibility-to-federal-agencies> (accessed Nov 9, 2026). Why the dates differ: the release headlines the Moderate certification as 2026 news and lists the offering as including Universal DDI Management, NIOS-X Servers and Universal Asset Insights, but it gives no certification date, mentions no earlier authorization and does not say whether its product list is new. The FedRAMP Marketplace record dates the certification to December 15, 2022 and shows no later status change. This book takes the certification date from the Marketplace and cites the release only as the vendor's description of what the offering includes.
[^c08-azpezones]: Microsoft Learn, "Azure Private Endpoint private DNS zone values," <https://learn.microsoft.com/azure/private-link/private-endpoint-dns> (accessed Oct 20, 2026).
[^c08-awsipam]: AWS, "Amazon VPC IPAM automates IP assignments from Infoblox IPAM," What's New, November 17, 2025, <https://aws.amazon.com/about-aws/whats-new/2025/11/amazon-vpc-ipam-automates-ip-from-infoblox/> (accessed Oct 20, 2026).
[^c08-inr]: Microsoft Learn, "Microsoft 365 informed network routing," <https://learn.microsoft.com/microsoft-365/enterprise/office-365-network-mac-perf-cpe> (accessed Oct 20, 2026).
[^c08-fpki]: Federal PKI, *X.509 Certificate Policy for the U.S. Federal PKI Common Policy Framework*, v2.13, December 16, 2025, §3.1.1.2 (wildcards in subject alternative names) and §3.2.3.2, <https://www.idmanagement.gov/docs/fpki-x509-cert-policy-common.pdf> (accessed Dec 14, 2026).
[^c08-fptls]: Federal PKI, *U.S. Federal Public Trust TLS PKI Certificate Policy*, v1.3, May 18, 2026, §3.2.2.6 (wildcard domain validation; `*.gov` refused) and §4.2.1 (CAA checked before issuance for .gov), <https://www.idmanagement.gov/docs/us-federal-public-trust-tls-cp.pdf> (accessed Dec 14, 2026).
[^c08-nist81]: NIST SP 800-81r3, *Secure Domain Name System (DNS) Deployment Guide*, March 2026, §3.1.1 (zone transfers), §3.2.1 and §3.6 (delegation checks, dangling records), §3.3 (dynamic updates), §3.5.1 (service records as reconnaissance data), §5.3 (different internal and external names for mobile hosts that validate DNSSEC), <https://csrc.nist.gov/pubs/sp/800/81/r3/final> (accessed Dec 14, 2026).
[^c08-adname]: Microsoft Learn, "Selecting the Forest Root Domain" (registered DNS names; a new prefix under a registered suffix), <https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/selecting-the-forest-root-domain> (accessed Dec 14, 2026).
[^c08-dnsns]: Microsoft Learn, "DNS namespace planning" (KB 254680; an internal name can be a separate domain or a subdomain of the external one; overlapping internal and external namespaces aren't recommended), <https://learn.microsoft.com/en-us/troubleshoot/windows-server/networking/dns-namespace-design> (accessed Dec 14, 2026).
[^c08-m2209]: Office of Management and Budget, M-22-09, *Moving the U.S. Government Toward Zero Trust Cybersecurity Principles*, January 26, 2022 (preloading .gov domains as HTTPS-only; automatic preloading of new .gov domains since 2020), <https://www.whitehouse.gov/wp-content/uploads/2022/01/M-22-09.pdf> (accessed Dec 14, 2026).
[^c08-hsts]: HSTS Preload List Submission, <https://hstspreload.org/> (preloading applies to all subdomains, including internal ones that aren't publicly accessible), and CISA DotGov, "Security," <https://get.gov/domains/security/> (both accessed Dec 14, 2026).
[^c08-dnsmissing]: Microsoft Learn, "DNS records not shown in DNS zones" (KB 2985877), Cause 3, <https://learn.microsoft.com/en-us/troubleshoot/windows-server/networking/dns-records-not-present> (accessed Dec 14, 2026).
[^c08-dynupdate]: Microsoft Learn, "Dynamic DNS Update in Windows and Windows Server" (clients try nonsecure update first; a secure-only zone refuses it; secure update uses only Kerberos; the DHCP server can register on a client's behalf), <https://learn.microsoft.com/en-us/windows-server/networking/dns/dynamic-update> (accessed Dec 14, 2026).
[^c08-dnsclient]: Microsoft Learn, "ADMX_DnsClient Policy CSP," `DNS_PrimaryDnsSuffix`, <https://learn.microsoft.com/en-us/windows/client-management/mdm/policy-csp-admx-dnsclient> (accessed Dec 14, 2026).
[^c08-alpaca]: National Security Agency, Cybersecurity Information Sheet "Avoid Dangers of Wildcard TLS Certificates and the ALPACA Technique," U/OO/190416-21, October 2021, <https://media.defense.gov/2021/Oct/07/2002869955/-1/-1/0/CSI_AVOID%20DANGERS%20OF%20WILDCARD%20TLS%20CERTIFICATES%20AND%20THE%20ALPACA%20TECHNIQUE_211007.PDF> (accessed Dec 14, 2026).
[^c08-acm]: AWS, *AWS Certificate Manager User Guide*, "AWS Certificate Manager public certificate characteristics and limitations" (a wildcard protects only subdomains, not the apex), <https://docs.aws.amazon.com/acm/latest/userguide/acm-certificate.html> (accessed Dec 14, 2026).
[^c08-appgw]: Microsoft Learn, "Hosting multiple sites on Azure Application Gateway" (`*.contoso.com` doesn't match `contoso.com`), <https://learn.microsoft.com/en-us/azure/application-gateway/multiple-site-overview> (accessed Dec 14, 2026).
[^c08-ibxrpz]: **Third-party source (vendor).** Infoblox NIOS 9.0 documentation, "Managing RPZs" (order of RPZs in each view) and "Configuring Rules for RPZs" (each rule matches a host name, domain name or IP address), <https://docs.infoblox.com/space/nios90/280402532> and <https://docs.infoblox.com/space/nios90/280269891> (accessed Dec 14, 2026).
[^c08-azrp]: Microsoft Learn, "DNS resolver policy," <https://learn.microsoft.com/en-us/azure/dns/dns-security-policy> (accessed Dec 14, 2026).
[^c08-r53fw]: AWS, *Amazon Route 53 Developer Guide*, "Managing your own domain lists" and "Rule settings in DNS Firewall" (redirection chain inspection), <https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resolver-dns-firewall-user-managed-domain-lists.html> and <https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resolver-dns-firewall-rule-settings.html> (accessed Dec 14, 2026).
[^c08-r53ql]: AWS, *Amazon Route 53 Developer Guide*, "Values that appear in VPC Resolver query logs," <https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resolver-query-logs-format.html> (accessed Dec 14, 2026).
[^c08-azfwrules]: Microsoft Learn, "Azure Firewall rule processing logic," <https://learn.microsoft.com/en-us/azure/firewall/rule-processing> (accessed Dec 14, 2026).
[^c08-azfwfaq]: Microsoft Learn, "Azure Firewall FAQ," <https://learn.microsoft.com/en-us/azure/firewall/firewall-faq> (accessed Dec 14, 2026).
[^c08-azfwfqdn]: Microsoft Learn, "Azure Firewall FQDN filtering in network rules," <https://learn.microsoft.com/en-us/azure/firewall/fqdn-filtering-network-rules> (accessed Dec 14, 2026).
[^c08-anfw]: AWS, *AWS Network Firewall Developer Guide*, "Stateful domain list rule groups in AWS Network Firewall," <https://docs.aws.amazon.com/network-firewall/latest/developerguide/stateful-rule-groups-domain-names.html> (accessed Dec 14, 2026).
[^c08-panurl]: **Third-party source (vendor).** Palo Alto Networks, "Guidelines for URL Category Exceptions," <https://docs.paloaltonetworks.com/advanced-url-filtering/administration/configuring-url-filtering/url-category-exceptions/guidelines-for-url-category-exceptions> (accessed Dec 14, 2026).
[^c08-panfqdn]: **Third-party source (vendor knowledge base).** Palo Alto Networks, "DotW: FQDN Policy," <https://knowledgebase.paloaltonetworks.com/KCSArticleDetail?id=kA10g000000ClRfCAK> (accessed Dec 14, 2026).
[^c08-r53profiles]: AWS, *Amazon Route 53 Developer Guide*, "What are Amazon Route 53 Profiles?" and "Quotas" (300 VPC associations per private hosted zone), <https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/profiles.html> and <https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/DNSLimitations.html> (accessed Dec 14, 2026).
[^c08-r53pvt]: AWS, *Amazon Route 53 Developer Guide*, "Considerations when working with a private hosted zone," <https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/hosted-zone-private-considerations.html> (accessed Dec 14, 2026).
[^c08-aznx]: Microsoft Learn, "Troubleshoot NXDOMAIN from a Private DNS zone" (fallback to internet resolution on `privatelink` zones), <https://learn.microsoft.com/en-us/troubleshoot/azure/dns/troubleshoot-private-dns-zone-override-nxdomain> (accessed Dec 14, 2026).
[^c08-ibxsync]: **Third-party source (vendor).** Infoblox Universal DDI documentation, "Amazon Web Services Integration," "Microsoft Azure Integration" and "Enabling Split View," <https://infoblox-docs.atlassian.net/wiki/spaces/BloxOneDDI/pages/186400623>, <https://docs.infoblox.com/space/BloxOneDDI/365429893> and <https://infoblox-docs.atlassian.net/wiki/spaces/BloxOneDDI/pages/444039264/Enabling+Split+View> (accessed Dec 14, 2026).
