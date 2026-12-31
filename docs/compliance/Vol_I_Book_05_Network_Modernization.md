---
title: "Vol I Book 05 — From Mainframe to Application-Aware Modernization"
subtitle: "How Federal Agencies Lost Their Single Source of Truth Across Forty Years — and What Zero Trust, CISA, NIST, and FedRAMP 20x Require to Restore It"
author: "Michael Stratton"
date: "2026-07-18T00:33:00-04:00"
format:
  html:
    css: lz-style.css
    number-sections: true
    toc: true
    toc-depth: 3
    toc-title: "Contents"
  docx:
    reference-doc: assets/reference-mslearn.docx
    number-sections: true
    fig-width: 6.5
fig-align: center
out-width: "100%"

aliases:
 - /customer-documents/federal-aan-series/Vol_I_Book_05_FedAAN_Network_Modernization.html

---

::: {.aan-warning}
## Draft Proposal — Subject to Review

This document is a **draft proposal** developed by the **CSI Team (Cloud Services Infrastructure)**. It is an attempt at a comprehensive {{< meta agency.short >}}-wide technical roadmap and has not been reviewed or approved by the {{< meta agency.short >}} CIO Office, the Office of Information Security (OIS), or organizational leadership. All recommendations, vendor selections, control mappings, and implementation timelines are subject to revision pending formal review by the {{< meta agency.short >}} CIO Office and organizational components.

**Date Code:** 2026-07-29 14:17 ET
:::

::: {.aan-note}
**Relationship to the published whitepaper.** This narrative is also
published, in provenance-anchored form, as the whitepaper
[Book 01, Chapter 01, Why Modernization Is Hard](../books/b01-transformation-arc/01-why-modernization-is-hard.md).
That chapter owns the narrative; this book owns the federal control-closure framing
(NIST 800-53 mappings, FedRAMP 20x KSI alignment, TIC 3.0) and the
Appendix A federal implementation reference.
:::

::: {.exec-summary}
**For decision makers: read this page first.**

This document tells the story of how your agency's IT architecture evolved across forty years — and why the architecture that served you well through 2010 is now working against your mission. The first three acts are history. The fourth act is the path forward.

**The core problem is not a technology shortage.** Your agency has invested heavily in security tools, network capacity, and cloud migration. The problem is that the foundational services beneath those investments — the network, the directory, the address management, the access control model — were designed for a world that no longer exists.

**Five things every decision maker needs to understand:**

1. **High bandwidth does not mean low latency.** Your agency has invested in large private circuits connecting field offices to regional data centers. Those circuits provide guaranteed bandwidth. They do not change the physics of distance.

2. **The federal government is five to ten years behind the commercial sector on this transition.** Major banks, healthcare networks, and manufacturers hit these same breaking points between 2015 and 2020 and modernized. The path is known. The delay has a cost measured in program integrity, not just performance.

3. **Your DNS, DHCP, and IP address management were not designed to be security controls — but they now are.** Every Zero Trust policy references services by name. Every FedRAMP boundary enforcement decision depends on DNS resolution. Every device inventory required by federal compliance mandates depends on IP address management.

4. **VPN is not Zero Trust.** A VPN tunnel extends trust to everyone inside it. A compromised endpoint inside the tunnel has the same access as a trusted administrator. You cannot fully implement Zero Trust while VPN is the primary access mechanism.

5. **The cost of not modernizing is not abstract.** Duplicate payments, records that cannot be reconciled, benefits issued against data that cannot be traced to an authoritative source — these are the downstream consequences of accumulated architectural debt.
:::

::: {.aan-note}
**The one sentence the whole story turns on:** Active Directory conflated **the directory (truth)** with **the domain controller (the in-path enforcer)**. Every act of this story is a consequence of that conflation. NIST SP 800-207 and OMB M-22-09 require agencies to separate these roles: a governance layer holds and reconciles authoritative state; identity providers, network enforcement points, and data platforms remain the runtime data planes beneath it.
:::

# Prologue — The Mainframe Era (1940s–1990s)

Your agency's entire operation ran on mainframes. IBM systems, mostly. One massive computer in a locked room. Everything happened there: all the data, all the logic, all the state.

Users didn't have computers. They had **terminals** — green screens, keyboards. A terminal was a dumb device that sent keystrokes to the mainframe and received screen refreshes back. Text-based, synchronous, simple.

The model was brutally elegant: **one source of truth.** The mainframe *was* the truth. When you asked "how many people received benefits this month," there was one answer, and it came from one place. No ambiguity. No regional variations. No hidden discrepancies.

Security was implicit. If you weren't sitting at a terminal physically connected to that mainframe room, you couldn't access anything. **The network was the security perimeter.** Control physical access, and you controlled everything.

And crucially: the machine that *held* the truth was the same machine that *enforced* access to it. Truth and enforcement lived in one box. Remember that; it is the seed of everything that follows.

# Act 1 — The Great Decentralization (Late 1980s–2000)

By the late 1980s, the entire world was rejecting the mainframe model — not because mainframes stopped working, but because the economics broke and the technology changed.

Minicomputers had already proven you didn't need one godlike machine. Then PCs arrived. Networks got faster. The vision became irresistible: put a SQL Server in every region. Put applications in every office. Spread programming expertise to the edges. Let local teams build solutions for their local problems — because they understood those problems better than Washington ever could.

For your agency, this was revolutionary. Twelve regional offices could each have their own database administrators, their own application developers, their own tools tailored to how their states and territories worked.

**But here is where the architecture broke.**

With the mainframe, there was one source of truth. One database. One version of the record. The moment you put SQL Servers in twelve regions, you lost that. Now California had its own database. Massachusetts had its own. New York had its own. And they didn't always talk to each other — or they did, but inconsistently. Regional systems evolved their own schemas, their own business logic, their own definitions of what a "benefit" even meant.

The vision of distributed intelligence was real and good. But it came at a cost: **distributed truth.** And nobody replaced the single source of truth that the mainframe had given you.

That became the original sin — the moment the architecture started to drift. The regional variations that seemed like flexibility in 1993 would calcify into incompatible silos by 2020.

# Act 2 — When Security Ate the Architecture (2010–2020)

Around 2010, your agency started consolidating compute. Simultaneously — and this is the critical inflection — **cybersecurity became a board-level imperative.** Not just "have a firewall." Defense-in-depth. Layered security. Multiple inspection points.

**But here is the problem:** the tools chosen to enforce security were fundamentally incompatible with the session-based client-server model your entire infrastructure depended on.

Load balancers became inline proxies. Intrusion detection systems were inserted into the traffic path. Multiple NAT sessions. Firewalls stacked on firewalls. Every packet from a field office to a regional data center had to traverse security devices designed to *break* sessions — to inspect, decrypt, re-encrypt, verify, block.

Active Directory Kerberos tickets have a lifespan. They are bound to a specific session. When a packet gets intercepted, decrypted, re-encrypted, and NATted three times, the session breaks. The Kerberos ticket becomes invalid. The application loses trust in where the request came from.

> **The physics that cannot be negotiated:** Portland to Washington is approximately 4,500 km in a straight line. Actual fiber routing adds roughly 20%, bringing the real fiber distance to approximately 5,400 km. At 200,000 km/second — the speed of light through glass fiber — that distance sets an unavoidable propagation floor of 27 ms one-way, 54 ms round-trip minimum, before any queue delay, security inspection, or application processing. Active Directory has **no millisecond latency requirement** — the widely-quoted five-minute Kerberos figure is clock-skew tolerance, not a latency budget — but the DC-dependent operations feel this distance directly: initial TGT acquisition at logon, SYSVOL/GPO retrieval, password changes, and hybrid Entra join registration. **No amount of bandwidth changes this. Bandwidth is volume. Latency is distance. You cannot buy your way out of geography.**

## Asymmetric Routing: The Second Session Killer

Latency kills sessions by exceeding protocol timeouts. A second mechanism, equally destructive and entirely independent of latency, operated simultaneously: **asymmetric routing.**

Asymmetric routing occurs when the outbound path of a session and the return path traverse different physical or logical routes through stateful network devices. A stateful firewall maintains a session table keyed on the five-tuple. When a SYN packet arrives, the device creates an entry expecting the SYN-ACK to return through it. When the SYN-ACK returns via a different path, that second device sees a SYN-ACK with no corresponding session entry — it drops it as unsolicited. The TCP three-way handshake never completes.

> **Asymmetric routing vs. latency: independent killers that compound.** Latency kills sessions by exceeding protocol timeouts. Asymmetric routing kills sessions by preventing TCP from completing its three-way handshake at all — even with perfect, sub-millisecond latency on both paths. In environments where both conditions exist simultaneously — the federal standard — they compound.

**How SD-WAN overlay eliminates asymmetric routing:** The SD-WAN overlay tunnel is established between two edge devices as a single logical connection. Inside the tunnel, individual packets may physically traverse any available path. But at the application layer, both directions of every session enter and exit the same SD-WAN edge device. The stateful inspection happens at the tunnel endpoint, which sees both directions. Asymmetric physical routing below the tunnel is structurally removed.

## Where the Inline Tier Went: The Dissolution of the Load Balancer

Before leaving Act 2, follow its signature artifact to its ending. The load balancers that became inline proxies — and the forward proxies, VPN concentrators, and hardware application delivery controllers stacked beside them — do not survive into the modern architecture. But they do not migrate to any single successor either, and that is where modernization plans most often make a category error. The inline tier **dissolves into three separate functional planes**, and each of its legacy functions lands in a different one:

| Legacy function | Dissolves into | Functional plane |
|---|---|---|
| Forward proxy / VPN concentrator / secure web gateway appliance | SASE/SSE — cloud-delivered SWG, CASB, ZTNA | Policy enforcement plane |
| Hardware ADC / reverse proxy / TLS offload | Cloud-native delivery services provisioned in the landing zone (application gateways, cloud load balancers, global front doors) | Application delivery plane — a landing-zone function |
| GSLB / global traffic steering | DNS-based traffic steering — health-checked, policy-weighted authoritative DNS responses | Naming and addressing plane — a DDI control-plane function ([Vol I Book 01](Vol_I_Book_01_Cloud_Landing_Zone_IPAM_FedRAMP.md)) |

: The Dissolution of the Load-Balancer / Proxy Tier {.striped .hover}

The category error this table pre-empts: "SD-WAN replaces the load balancer." It does not, and claiming it does hands skeptics an easy rebuttal. **SD-WAN does not replace the load balancer; it retires the WAN edge. The load-balancer tier dissolves upward into cloud-native delivery services and downward into the DNS control plane.** The remote-access half of the tier — the forward proxies and VPN concentrators that extended per-network trust — dissolves sideways into the SASE/SSE policy enforcement plane described in Act 4. The global-steering half was always a DNS decision executed by an appliance; returned to the naming plane, it inherits the DNSSEC signing, IaC management, and audit logging that plane already carries. Nothing on the list needs a like-for-like appliance replacement, because none of the functions was ever really about the box.

# Act 3 — The Breaking Point (2020–2026)

Then M365 happened. Microsoft forced the issue. Your agency migrated to Microsoft 365 — Exchange Online, Teams, SharePoint. Suddenly your email and collaboration lived in Azure, managed by Microsoft, unreachable by your session-based authentication model.

And here is the critical moment: the agency still had **twelve regional Active Directory domains.** Still had the OU tree structure designed for when compute lived regionally. Still had MPLS circuits connecting field offices to regional data centers that were increasingly just logical boundaries, not physical anchors.

Now a field office in Portland authenticates to a regional DC physically in Washington. An application running on VMware queries a service in AWS. Email lives in Azure. The session-based contract — the assumption that client and server are talking synchronously over a trusted link — is fracturing across three environments and an upcoming fourth.

> **The hard realization.** The bulk of mission compute still runs on VMware on-premises. Red Hat workloads are moving to AWS GovCloud. Email and collaboration are in Azure. OPM HRIT on Oracle OCI is the next boundary arriving. Identity is still in twelve regional AD domains designed for a world where all four of those environments were the same room. The infrastructure could *do* things but could not *verify* them across that boundary. With program integrity now a national imperative, that is no longer acceptable.

Meanwhile, the regional variations that started in Act 1 had calcified into institutional silos. California's benefit calculation differed from Massachusetts's. Regional databases had evolved incompatible schemas. And because single source of truth had never been restored, **nobody could see the discrepancies.** The fragmentation that made the system agile in 1995 had become the hiding place for systemic error — duplicate payments across states, records that should have been closed years ago, reconciliations nobody could complete.

# The Physics Argument Decision Makers Have Not Heard

When a decision maker hears "the MPLS hairpin is causing latency problems," the response is almost always: "add a Direct Internet Access circuit at the branch." DIA eliminates the geographic hairpin. That improvement is real.

And then leadership will conclude that the network problem is solved. **It is not.**

DIA is a pipe. It is a better-positioned pipe than the MPLS circuit it supplements, but it is still a single, unintelligent pipe with no visibility into what is happening on it, no ability to respond when it degrades, and no way to know whether it is actually the best available path to your destination.

> **The three-step every DIA conversation must survive.** (1) *What DIA solves:* exactly one thing — the geographic hairpin. The latency budget is a physics constraint, and local breakout is the only fix. (2) *What DIA satisfies:* none of the protection controls claimed near it. DIA is a pipe; SC-7, SC-8, AC-4, SI-4, and CA-7 are satisfied by the SD-WAN, SASE, and TIC 3.0 stack that governs the pipe, never by the pipe itself — the one closure transport selection provides is CP-8 (Telecommunications Services), through the multi-transport diversity this book's multipath design supplies. (3) *What DIA breaks if deployed bare:* the TIC boundary. A bare DIA circuit is an SC-7 regression against the MPLS/TIC baseline it replaced — from the assessor's chair, it is *worse* than the hairpin it fixed.

## Why Satellite Latency Is No Longer What You Remember

The satellite internet that federal IT professionals evaluated and rejected for decades was geostationary (GEO) — satellites parked at 35,786 km altitude. The physics are unforgiving: approximately 238 ms of one-way propagation delay. No enterprise application tolerates this gracefully. That ruling does not apply to LEO.

Starlink and similar Low Earth Orbit constellations operate at approximately 550 km altitude. Current practical end-to-end latency: **20–40 ms and improving.** That places LEO satellite in the same competitive range as broadband DIA circuits.

> **The vacuum advantage:** Light travels through optical fiber at approximately 200,000 km/second — two-thirds the speed of light in vacuum, due to the refractive index of glass. Light travels through the vacuum of space at 299,792 km/second. For the same physical path length, a signal through space travels **50% faster** than a signal through fiber — it covers the same distance in about one-third less time. This is not a technology gap that better fiber will close. It is physics.

For the longest domestic paths — Pacific Northwest to mid-Atlantic — the terrestrial fiber route may traverse 4,000 km or more of physical cable. The LEO vacuum path traverses 550 km up, geometrically direct inter-satellite laser link hops through space, and 550 km down at propagation speed 50% higher than fiber. **Under the right conditions the satellite path is not a compromise — it is the physics-optimal path.** Two caveats bound the claim: inter-satellite laser routing is not guaranteed on domestic paths (traffic may be bent down to a nearby ground station and ride terrestrial backbone anyway), and satellite-to-satellite handovers introduce jitter that matters for voice — the G.114 jitter-buffer analysis in Vol I Book 06 §2.3 applies. The overlay's continuous per-path measurement is what makes LEO usable despite both: it steers voice off the satellite path when jitter degrades and back when it recovers.

## 5G: Lower Latency Through Architecture, Not Just Physics

5G reduces latency through two distinct mechanisms:

**The radio mechanism:** 5G's shorter radio slot duration reduces the fundamental waiting time — approximately 0.5 ms slots at the mid-band sub-6 GHz numerology (30 kHz subcarrier spacing), shrinking to 0.125 ms at mmWave (120 kHz), versus 1 ms in LTE. Practical mid-band sub-6 GHz 5G achieves 5–10 ms across the air interface.

**The architectural mechanism:** 5G's Control and User Plane Separation (CUPS) and Multi-access Edge Computing (MEC) allow traffic to break out of the carrier's network locally — at the cell tower or a nearby edge node — rather than backhauling to a central core. This is particularly significant for federal field offices in locations where broadband ISP options are limited.

# What Application-Aware Networking Actually Means

The phrase "application-aware networking" appears in policy documents and vendor briefings without ever being explained in plain terms. Here is the plain version.

**Your current network sees a packet.** Specifically, it sees: source IP address, destination IP address, source port, destination port, protocol. It has no idea who sent the packet, what application it belongs to, whether the user is who they claim to be, whether the device is managed and compliant, or whether the data being accessed is the data policy says they should access. It sees a packet. It checks a rule. It allows or denies.

**Application-aware networking sees a transaction.** Specifically, it sees: a specific employee, on a managed government laptop that passed compliance check this morning, running Microsoft Teams, requesting a SharePoint document classified as internal, from an office location that is consistent with their normal work pattern, at a time of day that is expected, to access a file that their role and organizational attributes authorize them to access. The network enforces policy against the full context of the transaction — not against a packet.

> **The policy question that changes everything:** Packet-level enforcement asks: *should this IP address be allowed to reach this port?* Application-aware enforcement asks: *should this user, on this device, from this location, using this application, be allowed to access this specific data right now?* The second question is the one that maps to your mission, your compliance requirements, and your program integrity mandate.

## What SD-WAN Overlay Does With New Transports

The overlay treats 5G and LEO satellite exactly the same way it treats MPLS and broadband DIA: as transports to probe continuously, measure precisely, and steer traffic across based on what is performing best for each application class at each moment.

The agency does not need to decide in advance that Starlink is better than DIA for Teams calls. The overlay makes that determination empirically, in real time, and changes it when conditions change.

# SD-WAN Active-Active Multipath

An SD-WAN overlay runs continuous, simultaneous probes on every available transport using sub-second probe intervals. The probes measure three things on each path independently: **latency**, **jitter**, and **packet loss**. When a path degrades, the overlay knows within seconds.

## Forward Error Correction: Recovering Toward the Physics Floor

**Forward Error Correction (FEC)** sends redundant data alongside the primary transmission. The receiver can reconstruct a lost packet from the redundant data without any retransmission. The application experiences only the propagation delay — the physics floor — with no retransmission penalty.

FEC does not make the signal travel faster. It removes the latency tax that lossy paths impose on top of the physics minimum. On a path with consistent packet loss, the benefit scales with loss rate and round-trip time.

## Active-Active vs. Active-Passive: The Failover That Is Not a Failover

Traditional WAN design is **active-passive**: MPLS is the primary circuit, DIA broadband is the standby. During switchover — typically 30–90 seconds — authentication sessions time out. VPN tunnels drop. Users re-authenticate.

**Active-active multipath** carries traffic on all available paths simultaneously, all the time. When a path fails or degrades, the remaining paths absorb its load within milliseconds. The voice session continues from the RTP sequence number where the failed path left off. **The Teams call did not drop. The authentication session did not timeout.**

> Note the mechanism in the figure's right panel: the failure is *KDC unreachability at ticket issuance* and *middlebox session breaks* — not the multipath overlay, which resequences packets and holds the transport session across path switches. [Vol I Book 03](Vol_I_Book_03_Certificates_Tokens_Cryptographic_Identity.md) develops the full corrected argument.

> **Why this matters specifically for Kerberos and session-based authentication:** A Kerberos ticket exchange that is mid-flight when a path fails is retransmitted automatically. Under active-passive failover, the client times out after several seconds — this is the "logon takes 45 seconds" symptom field offices report. Under active-active multipath, the request was already distributed across multiple paths. The user experiences a 50 ms pause rather than a 30-second timeout.

## Why "DIA to M365 Will Solve It" Is Half the Answer

| Capability | DIA Circuit Only | SD-WAN Intelligent Overlay |
|---|---|---|
| Eliminates MPLS geographic hairpin to cloud | ✔ Yes | ✔ Yes |
| Visibility into path quality (latency, jitter, loss) | ✘ None | ✔ Continuous, per-transport |
| Responds to path degradation before users notice | ✘ None | ✔ Sub-second reweighting |
| Splits a single conversation across multiple paths simultaneously | ✘ One path only | ✔ Active-active multipath with resequencing |
| Aggregates bandwidth from all transports | ✘ One path only | ✔ Bonded capacity = sum of all paths |
| Routes audio, video, and data streams of one call to different paths | ✘ None | ✔ Per-stream application steering |
| Fails over within milliseconds without dropping sessions | ✘ 30–90 second switchover | ✔ Seamless — all paths already active |
| Uses 5G local breakout when faster than wireline | ✘ None | ✔ Measured and included in multipath pool |
| Uses LEO satellite vacuum path when faster than fiber | ✘ None | ✔ Measured and included in multipath pool |
| Applies FEC to recover toward physics minimum on lossy paths | ✘ None | ✔ Per-transport FEC |
| Provides audit trail of path decisions (TIC 3.0 / AU-12) | ✘ None | ✔ Every decision is a logged event |

> **Closure Necessity — SC-8 on DIA circuits.** FedRAMP's Rev 5 SC-8 guidance is protocol-agnostic: it requires FIPS 140-validated encryption edge-to-edge, names no protocol, and admits three closure paths — FIPS-validated cryptography of any protocol (TLS included), physical protection under SC-8(5) (a Controlled Access Area / Protected Distribution System), and inheritance for traffic contained within an authorized IaaS/PaaS boundary. So SD-WAN is not the *only* way to close SC-8 in general. But on a **field-office DIA circuit egressing over the public internet**, the SC-8(5) physical path and boundary inheritance do not apply, and application-layer TLS closes SC-8 only for the flows that negotiate it — DNS, legacy protocols, and misconfigured apps ride bare. The mechanism that closes SC-8 for *every* flow on that circuit at once is a network-layer overlay; among overlay classes (site-to-site IPsec, ZTNA tunnels, WireGuard-class), SD-WAN is the one that *also* delivers the SC-5 traffic-class and SI-4 telemetry closures this document bundles with it. The claim is coverage-completeness, not exclusivity.
>
> **Co-located rebuttal (the strongest counter-source).** A reviewer will cite FedRAMP's own post, "The Rev. 5 Approach to SC-8, and Protecting Data-in-Transit" (2023-07-13), which established the protocol-agnostic reading above and moved physical protection to SC-8(5) as a Controlled Access Area. That post does not undercut the necessity argument here — it narrows it. FIPS-validated TLS is a valid SC-8(1) closure per flow; the overlay's contribution is uniform coverage of *all* flows on an ungoverned public-internet circuit, plus the co-delivered SC-5/SI-4 closures. State the FedRAMP guidance up front and claim only what survives it.

## What the Commercial World Figured Out — and When

| Current Federal Practice | When Commercial Moved On | What Replaced It | Why |
|---|---|---|---|
| MPLS for all branch connectivity | 2014–2018 | SD-WAN on broadband + LTE | Cost, flexibility, local breakout |
| Central internet breakout through DC | 2016–2019 | Local internet breakout at branch | Cloud apps do not need to go through DC |
| VPN as primary remote access | 2019–2021 | ZTNA / SASE overlay | Per-app access replaces per-network trust |
| Windows DNS / per-site DNS servers | 2017–2020 | Unified DDI (InfoBlox, BlueCat) | DNS became a security control surface |
| DHCP as invisible per-site utility | 2017–2020 | IPAM as inventory and compliance evidence | Zero Trust requires authoritative device inventory |
| Network-layer firewall as primary security | 2018–2022 | Application-layer enforcement (SASE, ZTNA) | Packets carry no useful identity or intent |
| Session-based application authentication | 2015–2019 | Token-based (OAuth 2.0 / OIDC) | Sessions break across WAN; tokens are stateless |

> **This is not a forecast.** Every item in this table is a completed transition in the commercial sector. The federal government is executing these transitions now, under compliance mandates — Zero Trust Executive Order, TIC 3.0, FedRAMP 20x — that commercial enterprises were not subject to. That makes the federal transition harder, not easier. The path is known. The delay has a cost.

# Why Direct Internet Access Alone Does Not Satisfy NIST Controls

When agencies present DIA as a modernization achievement, they have solved a connectivity problem. They have not solved a compliance problem. DIA is a transit service — a pipe to the internet. It satisfies exactly one federal requirement: it provides network connectivity to internet-hosted services. Every security control governing what traverses that connectivity must be applied by a separate control stack. The pipe itself contributes nothing to compliance.

| NIST Control | What It Requires | What Provides It |
|---|---|---|
| AC-4 Information Flow Enforcement | Application-layer enforcement identifying the destination application, not just the destination IP | CASB in SASE stack |
| SC-7 Boundary Protection | Application-layer inspection; detect C2 on port 443, exfiltration in DNS | SWG / FWaaS in SASE stack |
| SC-8 Transmission Confidentiality and Integrity | Confidentiality and integrity for every flow the circuit carries — per-flow TLS covers only the flows that negotiate it | SD-WAN IPsec tunnel — DIA alone encrypts nothing |
| SI-3 Malicious Code Protection | Inline malware inspection at appropriate locations | SWG with SSL inspection in SASE stack |
| SI-4 System Monitoring | Application-layer telemetry — user, device, app, data, behavioral pattern | AAN application telemetry |
| AU-2 / AU-12 Event Logging / Audit Record Generation | User Z on device D accessed application A, performed action V on data type C — not just IP flows | Application-layer logging via AAN |
| CA-7 Continuous Monitoring | Per-session: identity verified, device posture, access consistent with policy — machine-readable | AAN and SASE stack |

> **Closure Necessity — SI-4 on transport.** SI-4 requires monitoring the system to detect attacks and indicators of potential attacks, including monitoring inbound and outbound communications traffic for unusual or unauthorized activities or conditions. A pipe has no telemetry: a bare DIA circuit reports link state and byte counts, nothing more. Flow records collected off the circuit see five-tuples — IP addresses and ports — not users, devices, applications, or data types, and five-tuples cannot distinguish authorized use from exfiltration on port 443. The only source of application-layer telemetry on the transport is the overlay that classifies it: SD-WAN DPI identifying the application per flow, and the SASE stack recording identity, posture, and action per session. No collector attached to a bare pipe can produce telemetry the pipe does not carry.

> **The precise relationship: DIA enables compliance; AAN and SASE achieve it.** DIA provides the connectivity that makes cloud-hosted services reachable without the MPLS hairpin. It is necessary. It is not sufficient. When an agency presents "we have DIA" as a compliance achievement, the correct technical response is: **you have the pipe. Where is the control stack?**

TIC 3.0 is the policy frame that turns this from good engineering advice into a compliance requirement. Under TIC 3.0, an agency may move enforcement from the consolidated TIC access point to a **distributed policy enforcement point** — but only if the TIC security capabilities catalog is satisfied *at that PEP*. The SASE stack is that distributed PEP. This is what makes DIA lawful: the pipe is permissible precisely and only when the enforcement point travels with it. A DIA circuit deployed without the distributed PEP has not modernized the TIC boundary — it has deleted it, and deleted boundaries surface as findings. The use-case-by-use-case mapping of the TIC 3.0 catalog onto distributed egress is developed in [Vol I Book 06](Vol_I_Book_06_Federal_Telecommunications_Modernization.md).

# Act 4 — The Way Forward: Application-Aware Modernization

You can't fix this by patching the old model. You can't bolt Zero Trust onto a Kerberos-in-MPLS architecture. You can't add more proxies. The only way forward is to rebuild the foundation around one structural move and four principles that follow from it.

The structural move is the one sentence this whole story turns on. Active Directory conflated **the directory (truth)** with **the domain controller (the in-path enforcer)**. NIST SP 800-207 and OMB M-22-09 require the modern architecture to keep these separate: the governance layer holds and reconciles authoritative state, while identity providers, enforcement points, and data platforms remain the runtime data planes.

## Principle 1 — Restore a Single Source of Truth

Every data type the federal government manages must have **one authoritative source.** Not twelve regional databases with eventual consistency. Not caches that drift. One source, cryptographically verifiable, auditable: you must know where every piece of data came from, who accessed it, when, and why.

For your agency, that means collapsing the twelve regional silos into a unified model — not by erasing regional autonomy, but by making it **transparent.** If California's benefit calculation differs from Massachusetts's, that difference is documented, auditable, and traceable back to policy, not hidden in schema variation.

The **Federal Identity, Credential, and Access Management (FICAM) Architecture** and NIST SP 800-63 require that every governed object carry a complete, authoritative set of identity attributes derived from authoritative sources such as HR systems and device management platforms. The **Evidence Act (2018)** and the **Federal Data Strategy** mandate that those attributes trace back to a single authoritative system of record for each data type, with a documented data lineage from source to decision.

## Principle 2 — Application-Aware Networking and Cybersecurity

You can't enforce security at the network layer anymore. The network is the Internet now. The only way to know whether a transaction is legitimate is to understand what the application is doing: *Is this user authorized to access this data? Is the data being accessed the data policy says they should access? Is the request from a compliant device, from a location that makes sense?*

That is application-aware networking. **NIST SP 800-207's** seven zero trust tenets require exactly this: all communication secured regardless of network location; access determined per-session with least privilege; integrity and behavior monitored continuously. **OMB M-22-09** §4 requires agencies to implement network visibility and traffic inspection that operates at the application layer, not the IP/port layer. **TIC 3.0** publishes four use cases — Traditional TIC, Branch Office (v1.0, April 2021), Remote User (v2.2, July 2025) and Cloud (v1.2, July 2025). The Branch Office and Remote User cases describe application-layer visibility at the policy enforcement point, but TIC 3.0 is guidance rather than a mandate and prescribes no specific product class.

**Application-Aware Networking framework alignment:**

- **SD-WAN is AAN at the transport layer.** SD-WAN achieves application awareness through DPI or FQDN/signature-based identification, then applies per-application path selection dynamically based on real-time path quality measurement. SD-WAN alone does not enforce access control based on user identity or device posture. That requires SASE.
- **SASE is the delivery architecture that completes AAN.** SASE converges SD-WAN with cloud-delivered security services — CASB, FWaaS, ZTNA, SWG — at the network edge. It brings user identity (from the IdP via SAML/OIDC), device posture (from MDM/EDR), application identity (from DPI), and data classification (from CASB) into a single enforcement point distributed geographically near the user.
- **CISA ZTMM maps AAN to the Networks pillar maturity progression.** Traditional: all decisions at IP/port layer, no application visibility. Initial: basic application identification. Advanced: application-aware routing and enforcement — the posture this program targets. Optimal: fully dynamic, identity-driven, application-aware policy with continuous behavioral monitoring.

## Principle 3 — Move From Session-Based to Token-Based Identity

Active Directory Kerberos assumes clients and servers are in the same room. Tokens assume they are strangers on the Internet.

A token is a cryptographically signed assertion: *this user is who they claim to be; this device is compliant; this request is authorized; timestamp now; signature here.* The server doesn't need to trust the network or call back to a domain controller — it just verifies the signature.

Entra ID, Conditional Access, and device-compliance policies are the token-based equivalents of what AD used to do. **BOD 25-01** mandates SCuBA secure configuration baselines for Microsoft 365 that require modern authentication throughout. **OMB M-22-09** requires phishing-resistant MFA government-wide. The **CISA Zero Trust Maturity Model v2.0** Identity pillar at Advanced and Optimal levels requires Certificate-Based Authentication (CBA) as the primary mechanism. NTLM has no zero-trust story: every NTLM event is opaque to telemetry, invisible to audit logs, and must be eliminated.

> **Tokens only work if the authoritative identity model is correct.** If you don't know what a user is actually authorized to do — if that is still encoded in twelve regional OU trees with no authoritative HR-derived source — tokens won't save you. You will just be signing broken authorizations very efficiently. **That is why Principle 3 depends on Principle 1: the token must assert an authorization that is *true* rather than merely *well-formed.***

## FedRAMP 20x Consolidated Rules — What Modernization Must Achieve {#sec-fedramp-20x-mainframe}

FedRAMP published its **Consolidated Rules for 2026** on June 25, 2026, establishing the most significant shift in federal cloud authorization since FedRAMP's inception. The core change: **periodic evidence assembly is replaced by continuously-verified, machine-readable Key Security Indicators (KSIs) enforced by infrastructure-as-code.**

For agencies on the mainframe-to-AAN modernization path, this is not a compliance burden — it is the confirmation that the architectural direction is correct.

| FedRAMP 20x Requirement | What the Modern Architecture Provides |
|---|---|
| Continuous, automated KSI verification | SD-WAN probes every transport every second; SASE logs every session; DDI logs every DNS query |
| Machine-readable evidence format (JSON) | SD-WAN telemetry APIs, SIEM structured exports, InfoBlox WAPI — all native JSON |
| Infrastructure-as-code guardrails | Terraform for DDI, IaC for SASE policy, GitOps for network config — guardrails enforced at commit |
| No manual evidence assembly for assessments | The control plane's continuous observation IS the evidence — not a report prepared for an assessor |
| Automated check: all DNS encrypted or integrity-protected | DNSSEC on all zones; DoH/DoT on Grid Members |
| Automated check: no CIDR overlap between environments | Terraform InfoBlox provider blocks overlapping allocation at request time |
| Automated check: every workload has machine identity | SCEP/EST auto-enrollment triggered at IP provisioning |

: FedRAMP 20x Consolidated Rules Alignment {.striped .hover}

**Key dates all agencies must track:**

- **July 28, 2026:** FedRAMP Ready submissions cease — no new Ready pathway submissions accepted
- **August 3, 2026:** Class A pipeline opens
- **August 31, 2026:** Class B and C pipelines open
- **January 1, 2027:** Consolidated Rules mandatory for all certified systems — the Key Security Indicators bind providers, so the agency's own ConMon evidence is governed by OMB Circular A-130 and CA-7; structuring it on the same machine-readable model is this program's design choice, not a federal deadline
- **June 11, 2027:** No new Rev5 certification applications accepted

::: {.aan-important}
**The precise alignment:** FedRAMP 20x's demand for "continuous, automated, machine-readable evidence" maps exactly to what the drift-reconciliation control plane produces. A governance substrate that holds desired state, observes actual state, classifies drift, and reconciles toward intent — while generating structured JSON records of every observation and action — IS a FedRAMP 20x-compliant ConMon implementation. The architectural transition IS the compliance posture.
:::

## Principle 4 — Govern Actively: The Control Plane Over the Data Plane

A governance substrate that embodies these principles is not a passive registry that records desired state and reports divergence. It is an **active reconciliation control plane**: it holds desired state, observes actual state, classifies drift, and reconciles toward intent — while identity providers, network fabrics, endpoint management platforms, DDI systems, and SIEM platforms remain the **data planes** that authenticate, route, resolve, and store at runtime.

| CISA ZT Stage | Governance Posture | What This Means in Practice |
|---|---|---|
| Traditional | Record and observe only | Desired state documented; actual state collected manually. No automated detection or correction. |
| Initial | Observe and advise | Automated detection of drift from policy. Corrective actions generated and surfaced to operators. No automated writes. |
| **Advanced** | **Gated actuation** | **Governance framework generates a corrective action; a human approves before it executes. Dry-run required before production. The program's target posture.** |
| Optimal | Autonomous within guardrails | Governance framework closes the loop without human intervention for enumerated low-blast-radius operation classes. High-blast-radius operations remain gated permanently. |

> **What this means for authorizing officials:** Neither FedRAMP continuous monitoring nor OMB M-22-09 requires a particular maturity stage; this program takes Advanced maturity as its target for production. Advanced maturity — gated actuation, where the governance framework generates a corrective action and a human approves before it executes — is the posture an Authorizing Official can sign. High-blast-radius operations — tenant-wide role changes, network policy updates that touch thousands of endpoints — remain gated permanently regardless of overall maturity level.

# Federal Framework Alignment

The following table maps each concept in this narrative to the federal mandate, standard, or policy that requires or validates it.

| Concept / Narrative Claim | Federal Mandate | Standard / Reference |
|---|---|---|
| Separate truth from runtime enforcement | EO 14028 (May 2021), OMB M-22-09 | NIST SP 800-207 §2 (Zero Trust tenets) |
| Single source of truth for identity and data | Evidence Act (2018), Federal Data Strategy | NIST SP 800-53 Rev 5 CM-8, SI-12 |
| Authoritative identity attributes from HR / authoritative sources | FICAM Architecture, OMB M-22-09 | NIST SP 800-63 Digital Identity Guidelines |
| Application-aware networking; per-transaction policy enforcement | OMB M-22-09 §4, EO 14028 | NIST SP 800-207, TIC 3.0 Branch Office and Remote User use cases |
| Phishing-resistant MFA / Certificate-Based Authentication | BOD 25-01, OMB M-22-09 | CISA ZTMM v2.0 Identity pillar (Advanced/Optimal) |
| Eliminate NTLM; move to token-based identity | OMB M-22-09 and Microsoft's NTLM deprecation (BOD 25-01 does not itself mandate NTLM elimination) | CISA ZTMM v2.0 Identity pillar |
| Device compliance as input to access decisions | OMB M-22-09 §3 | CISA ZTMM v2.0 Devices pillar |
| SD-WAN local internet breakout; eliminate MPLS hairpin | TIC 3.0 (Trusted Internet Connections) | CISA ZTMM v2.0 Networks pillar |
| SASE / ZTNA as access model replacing VPN | OMB M-22-09 §4, TIC 3.0 | NIST SP 800-207, CISA ZTMM Networks pillar |
| Unified DNS as security control (DNSSEC, RPZ, threat blocking) | FedRAMP Moderate SC-20/21 | NIST SP 800-53 Rev 5 SC-20, SC-21 |
| IP address inventory as compliance evidence (CM-8) | FedRAMP Moderate | NIST SP 800-53 Rev 5 CM-8 |
| Audit provenance: every transaction traceable to authorized source | FedRAMP Moderate AU-2/12 | NIST SP 800-53 Rev 5 AU-2, AU-12 |
| Continuous monitoring; automated KSI enforcement | FedRAMP 20x Consolidated Rules (Jun 25, 2026); OMB Circular A-130 | NIST SP 800-53 Rev 5 CA-7 (RMF continuous-monitoring step per SP 800-37 Rev 2); FedRAMP 20x KSIs; mandatory Jan 1, 2027 |
| Gated actuation as the program's target governance posture (Advanced maturity) | Program target; OMB M-22-09 requires no particular stage | CISA ZTMM v2.0 Automation and Orchestration pillar |
| Machine-readable KSI evidence; no manual evidence assembly | FedRAMP 20x Consolidated Rules — Class A/B/C pipelines open Aug 3/31, 2026 | FedRAMP 20x JSON evidence format; GitHub-published structured rules |

# Appendix A — Cisco Catalyst SD-WAN and Microsoft 365 Informed Network Routing: Federal Implementation Reference {#appendix-cisco-inr}

::: {.aan-note}
**Canonical split.** The DNS-resolution interaction of this combination — how Cisco Catalyst SD-WAN DNS interception meets the Infoblox DDI resolution chain, and the DNSSEC forwarder-position analysis — is developed canonically in the [Book 08, Chapter 05 — Edge Interception, Encrypted DNS and Rogue DHCP](../books/b08-ddi/05-edge-interception-and-bypass.md); this appendix owns the federal implementation reference (boundary partitioning, KSI evidence contracts, deployment sequence).

**Scope: FedRAMP Moderate civilian agencies using Microsoft 365 GCC.** This appendix is scoped to **FedRAMP Moderate** — civilian federal agencies operating M365 GCC tenants. FedRAMP High authorizations are out of scope. Vol I Book 05's main narrative describes SD-WAN in platform-neutral terms. This appendix addresses the specific combination that most FedRAMP Moderate agencies encounter: **Cisco Catalyst SD-WAN** as the branch transport platform and **Microsoft 365 Informed Network Routing (INR)**, the Microsoft feedback feature that designs often assume and GCC Moderate doesn't have. The build itself is in the [Cisco Catalyst SD-WAN implementation guide](../books/guides/cisco-sdwan-implementation.md); where the two overlap, the guide is the more detailed copy.
:::

::: {.aan-important}
**INR telemetry is a commercial-cloud capability — it is unavailable in this appendix's own scope.** Microsoft 365 Informed Network Routing is not offered in the GCC Moderate cloud. Microsoft Learn states that the feature supports tenants in the worldwide commercial cloud and not in the GCC Moderate cloud, so the design must not assume INR telemetry in a GCC Moderate tenant (design finding FINDING-001). The tenant-specific check is below.

**What this means for the architecture below.** The INR-fed telemetry channel — Microsoft sharing feedback on application experience, per office and internet circuit, with the SD-WAN fabric — is **not** available to a GCC Moderate agency. The rest of the design doesn't depend on it: the branch edge measures each path with its own probes and steers on those measurements. One point is still open. Cisco documents **Cloud OnRamp for SaaS** steering by Microsoft's categories, but doesn't say whether it works against GCC endpoints; ask Cisco and test it in the pilot ([vendor ask 9](../books/guides/cisco-sdwan-implementation.md#vendor-asks)). If it doesn't, application-aware routing on the edge's own path measurements is the fallback. The control table, KSI evidence contracts and TIC alignment rest on that measured steering, not on Microsoft's feedback. Where the sections below reference INR telemetry, read them as the commercial-cloud target state, and steering on the edge's own probes as the GCC Moderate implementation. Cite FINDING-001 in the boundary documentation so an assessor sees the constraint was designed for, not missed.

**Confirming it in your own tenant.** The check is first-party and takes five minutes, and it is worth running before the architecture is drawn rather than after. In the Microsoft 365 admin center, open **Health → Network connectivity → Settings**. A commercial tenant offers an **SD-WAN solution** configuration pane there; a GCC Moderate tenant does not. Absence of that pane is tenant-specific evidence an assessor can act on, which a documentation citation alone is not.
:::

## A.1 — Cisco Catalyst SD-WAN: What It Is and What It Is Not

Cisco Catalyst SD-WAN (formerly the Viptela platform, acquired 2017 and rebranded 2023) is Cisco's enterprise SD-WAN solution. In federal contexts it is typically deployed as one of two configurations: **on-premises managed** (SD-WAN Manager self-hosted in agency data center or GovCloud) or **cloud-delivered** (Cisco SD-WAN Cloud SaaS, which carries its own FedRAMP authorization surface).

The platform has four functional planes:

| Plane | Component | What It Does |
|---|---|---|
| **Management** | SD-WAN Manager (formerly vManage) | Policy authoring, template deployment, telemetry aggregation, audit logging — the authoritative governance surface for all WAN configuration |
| **Control** | SD-WAN Controller (formerly vSmart) | Distributes routing policy and reachability information to all WAN Edge devices; OMP (Overlay Management Protocol) equivalent of BGP for the SD-WAN fabric |
| **Orchestration** | SD-WAN Validator (formerly vBond) | Zero-touch provisioning; authenticates WAN Edge devices before they join the fabric; single network-facing IP that field offices reach to onboard |
| **Data** | WAN Edge (formerly vEdge, or cEdge on IOS XE) | The physical or virtual device at the branch; applies policy, measures paths, performs DPI, steers traffic — the only plane users' packets traverse |

: Cisco Catalyst SD-WAN Functional Planes {.striped .hover}

**The FedRAMP boundary implication:** In the cloud-delivered model, Cisco hosts Manager, Validator and Controller together; its government offering, Cisco Catalyst SD-WAN for Government, runs them in AWS GovCloud (US) under its own FedRAMP certification. Self-hosted, all three are the agency's components. Either way the data plane (the WAN Edge at the branch) is agency hardware inside the agency boundary. See [the hosted or on-premises decision](../books/guides/cisco-sdwan-implementation.md#the-decision-to-make-first-hosted-or-on-premises). This boundary partitioning is the first question an Authorizing Official must document.

::: {.aan-important}
**What Cisco Catalyst SD-WAN does not provide by itself.** Like all SD-WAN platforms, Cisco Catalyst SD-WAN does not provide user identity awareness, device posture enforcement, or data classification. It provides application identification (via DPI signatures and FQDN matching), path quality measurement, and application-steered routing. The SASE layer — Cisco Secure Access for Government, or another FedRAMP-authorized security service edge — provides the identity and data planes. The two must be present together for the full AAN control stack.
:::

## A.2 — Microsoft 365 Informed Network Routing: What It Is

**Microsoft 365 Informed Network Routing (INR)** is a two-way data exchange between Microsoft and a supported SD-WAN. For each office and internet circuit the agency registers, Microsoft periodically tells the SD-WAN how good the Microsoft 365 experience is on that circuit, and the SD-WAN can use that when it chooses a path.[^apx-inr] INR isn't how Microsoft carries traffic across its own network, and it doesn't choose the path: the agency's edge does.

Two other things shape Microsoft 365 performance, and both apply in GCC Moderate because neither depends on INR. They answer a question federal IT architects regularly get wrong: *where should agency SD-WAN hand Microsoft 365 traffic to Microsoft?*

**Microsoft's global private backbone.** Microsoft operates one of the largest private wide-area networks on Earth — approximately 200,000 km of dedicated fiber connecting Azure regions, edge PoPs, and peering sites globally. When an agency user's Teams call reaches a Microsoft network edge node, it travels the remainder of its journey entirely on Microsoft's private backbone — not the public internet. Microsoft's backbone applies active routing intelligence: if the usual path experiences congestion or latency, traffic is rerouted on the private backbone automatically, in real time, without any action from the agency.

**The front door matters more than the destination.** The single most important routing decision in a Cisco Catalyst SD-WAN + M365 deployment is: *which Microsoft edge node does agency traffic enter through?* Traffic that enters the Microsoft network at the nearest geographically optimal PoP travels the rest of its path on Microsoft's private backbone. Traffic that backhauled to a central agency DC first — and then exits from that DC's internet connection — enters a geographically suboptimal PoP and forfeits the backbone optimization.

> **The physics in one sentence:** A Teams call from a Portland field office that breaks out to the internet locally and reaches Microsoft's Seattle edge PoP will have lower latency than the same call backhauled to a DC-area internet connection and entering Microsoft's Ashburn PoP — even though the Ashburn PoP is geographically closer to Microsoft's Teams infrastructure.

**Microsoft 365 Network Connectivity Principles.** Microsoft has published formal connectivity principles for M365. They're Microsoft's performance guidance, separate from INR and not a federal requirement. The three that drive Cisco Catalyst SD-WAN configuration are:

1. **Local network egress for M365 traffic.** Microsoft recommends that branch offices send M365 traffic to the internet locally rather than haul it to the agency DC first. For a federal branch, only the **Optimize** traffic goes direct, and only under a documented SC-7(4) traffic-flow exception ([Book 09, Chapter 12](../books/b09-network/12-microsoft-365-traffic.md)); everything else leaves through the security service edge. In Cisco Catalyst SD-WAN, a **Cloud OnRamp for SaaS** or application-aware routing policy matches the Optimize endpoints and steers them to a DIA or 5G path.

2. **Avoid network hairpins.** Traffic must not flow through an agency proxy or security stack that introduces geographic detours. FedRAMP-compliant proxy inspection must occur at or very near the local breakout point, not at a central scrubbing center. In Cisco Catalyst SD-WAN, this is typically an automatic IPsec tunnel from the edge to the security service edge. Check where its points of presence are: Cisco Secure Access for Government runs in one region, US (Virginia), so a western office pays that round trip.

3. **Differentiate M365 traffic categories.** Microsoft publishes three endpoint categories — **Optimize** (Exchange Online, SharePoint and OneDrive, Teams media), **Allow** (other M365 endpoints that need connectivity but tolerate more delay), and **Default** (M365 services and dependencies that need no special treatment and can be handled as ordinary internet traffic). Microsoft's guidance is strictest for **Optimize**: no inspection, no proxy, no detour. Cisco Catalyst SD-WAN DPI signatures for the Optimize category steer that traffic directly to the best available local path with maximum priority.

> **Optimize-category bypass and SC-8 — reconciled, not in tension.** The Optimize category's "no inspection, no proxy, no detour" guidance means Teams media steered by Cloud OnRamp may egress outside the IPsec overlay entirely. That is not an SC-8 gap; it is the per-flow treatment the coverage-completeness doctrine already concedes — Teams media is SRTP-encrypted and M365 sessions ride FIPS-validated TLS — while the overlay continues to support SC-8 for every flow that does not carry its own validated encryption. What the WAN Edge adds is that the exemption is **deliberate and attestable**: the DPI classification that steers an Optimize flow around the overlay is itself a logged, per-flow record of which traffic rests on application-layer encryption and which rides the IPsec tunnel — SI-4 telemetry over flows the overlay does not carry. State the split this way in the boundary documentation and Microsoft's connectivity principles and the SC-8 claim never collide. The boundary side of the exemption is a separate decision, recorded as the SC-7(4) exception.

## A.3 — The Integration: How Cisco Catalyst SD-WAN Chooses a Microsoft 365 Path

Path choice is implemented through **Cisco SD-WAN Cloud OnRamp for SaaS**, a native feature of Cisco Catalyst SD-WAN that monitors the quality of multiple paths to SaaS destinations and routes each application to its best-performing path. In the commercial cloud it can also take in INR's feedback. In GCC Moderate it has only its own probes, and its category steering against GCC endpoints is unconfirmed ([vendor ask 9](../books/guides/cisco-sdwan-implementation.md#vendor-asks)). Cisco also says the Microsoft telemetry can't run at sites that use security-service-edge tunnels, so the governed branch pattern would lose it anyway.

**How it works in practice:**

1. **Cloud OnRamp probe architecture.** From each branch WAN Edge, Cloud OnRamp sends periodic HTTP probes to Microsoft's M365 service endpoints using each available transport simultaneously — MPLS, DIA broadband, 5G, LEO satellite. The probes measure round-trip latency and loss to the Microsoft front door specifically (not a synthetic endpoint).

2. **Real-time gateway selection.** For each branch, Cloud OnRamp maintains a per-transport quality score for each M365 service. When a Teams call begins, the WAN Edge steers it to whichever transport is currently delivering the lowest latency to the Microsoft Optimize endpoint — this path selection is re-evaluated continuously, not at session start only.

3. **Azure Peering Service (also called MAPS).** Azure Peering Service is optimized *public* connectivity: a partner internet provider with direct, redundant connections to Microsoft carries the traffic to a nearby Microsoft edge. It isn't a private connection, doesn't bypass the internet, and Microsoft says it doesn't support private connectivity.[^apx-peering] It's a choice of internet provider, separate from INR. It can improve a branch's internet circuit; it doesn't change which traffic may use that circuit without inspection.

4. **Azure Virtual WAN integration.** For agencies using Azure for other workloads, Cisco Catalyst SD-WAN can peer directly with **Azure Virtual WAN hubs**. In this architecture, M365 traffic flows from the branch WAN Edge through an IPsec tunnel to the Azure Virtual WAN hub in the geographically nearest Azure region, then onto Microsoft's backbone to the M365 service. It unifies the WAN topology for agencies already using Azure, but it isn't Microsoft's preferred route for this traffic: Microsoft's guidance for secured virtual hubs recommends sending Microsoft 365 traffic directly from the branch and the rest through Azure.[^apx-vwan]

| Integration Path | What Agency Has | What to Expect, to Be Measured from the Branch |
|---|---|---|
| Cloud OnRamp + DIA local breakout | DIA circuit at branch; any ISP | Short path to a nearby Microsoft front door, if name resolution is local too; public internet hand-off |
| Cloud OnRamp + 5G local breakout | 5G radio at branch | Same front door as DIA; radio delay and loss vary with signal and load; ISP hand-off to Microsoft |
| Cloud OnRamp + MPLS to a hub | MPLS circuit; internet egress at the hub | Distance to the hub is added to every round trip; the fallback path |
| Cloud OnRamp + Azure Peering Service provider | Internet circuit from a Peering Service partner | Direct, redundant provider connections to Microsoft; still public internet |
| Cisco SD-WAN + Azure Virtual WAN (commercial) | Azure commercial presence; FedRAMP Moderate | Traffic on Microsoft's backbone from the hub onward; adds the distance to the hub's Azure region |
| Cisco SD-WAN + Azure Virtual WAN + Azure Peering Service | Both Azure presence and a Peering Service provider | Two independent ways into Microsoft's network, which helps availability |

: Cisco Catalyst SD-WAN Paths to Microsoft 365 — FedRAMP Moderate {.striped .hover}

None of these paths carries an INR quality rating in GCC Moderate, because INR isn't available there. The last column is what the design should lead you to expect; the edge's probes and a measurement from the branch decide.

::: {.aan-important}
**The failure mode that looks like success: resolution that is not local to the egress.** Cloud OnRamp measures the path to whichever front door the branch actually resolves. Microsoft's connectivity principles require name resolution to occur **close to the network egress**, and name remote lookups as a cause of network hairpin — the Distributed Service Front Door steers on where the *resolver* appears to be, not where the client is. A branch that egresses locally but resolves through a datacenter resolver is therefore given a datacenter-proximate front door, and then reaches it across the local circuit.

That defeats the local-breakout benefit while leaving every indicator green. The probes report the path healthy because it *is* healthy; it is simply the wrong front door, and no SD-WAN telemetry says so. The per-location network scores that would expose it are part of the admin-center layer GCC does not have.

Two consequences for the build. First, A.4.2's DNS arrangement supports SC-20/SC-21 and the TIC DNS capability, but the geographic question is a separate one and has to be answered on its own terms: confirm that the resolver a branch actually uses yields a front door near that branch, measured **from the branch** rather than inferred from configuration. Second, audit conditional forwarders — a rule returning Microsoft 365 queries to a core resolver reintroduces the hairpin however the branch is otherwise built.
:::

## A.4 — FedRAMP-Specific Considerations

The Cisco Catalyst SD-WAN + Microsoft INR architecture introduces four categories of FedRAMP-specific compliance questions that do not arise in the platform-neutral SD-WAN narrative.

### A.4.1 — Boundary Documentation

FedRAMP requires that the **authorization boundary** be precisely documented: every component that processes, transmits, or stores federal data must be identified, and components outside the boundary must be documented as external services with appropriate data flow diagrams.

In a Cisco Catalyst SD-WAN + Microsoft INR deployment, the boundary documentation must account for:

| Component | Inside or Outside FedRAMP Boundary | Documentation Required |
|---|---|---|
| Branch WAN Edge | **Inside** | Component inventory; CM-8 entry |
| SD-WAN Manager (self-hosted GovCloud) | **Inside** | Full FedRAMP control inheritance |
| SD-WAN Manager (Cisco cloud SaaS) | **Outside** — external service | Interconnection Security Agreement (ISA); verify Cisco SD-WAN Manager FedRAMP authorization status |
| SD-WAN Controller and Validator (self-hosted) | **Inside** | Component inventory |
| SD-WAN Controller and Validator (Cisco-hosted) | **Outside** — external service | Covered with Manager by Cisco's FedRAMP package; verify on the Marketplace |
| Microsoft M365 GCC | **Outside** — FedRAMP-authorized external service | Microsoft CSP ISA; FedRAMP Moderate package reference (M365 GCC) |
| Azure Virtual WAN hub (commercial) | **Outside** — FedRAMP-authorized external service | Azure FedRAMP Moderate package reference; data flow to/from |
| Azure Peering Service provider | **Outside** — carrier service | Service agreement; public internet transit; no federal data at rest at carrier POP |
| Cloud OnRamp probes to M365 | Telemetry only; no federal data in probe | Document as monitoring telemetry; not a data flow |
| Cisco ThousandEyes for Government, where the the program decision rebuild path is adopted | **Outside** — FedRAMP-authorized external service | ThousandEyes for Government package reference; evidence that agents registered to the government instance and not the commercial platform |

: Cisco Catalyst SD-WAN + INR — FedRAMP Boundary Component Classification {.striped .hover}

::: {.aan-important}
**The most common boundary documentation error.** Agencies document the WAN Edge hardware and stop. They do not document the SD-WAN management plane (SD-WAN Manager) as a separate component with its own authorization surface. If SD-WAN Manager is cloud-hosted by Cisco, it must either be covered by a FedRAMP-authorized Cisco offering or excluded from the boundary with an ISA documenting what data crosses to it — typically configuration and telemetry, not federal mission data. Check Cisco's current FedRAMP authorization status with the FedRAMP Marketplace before designing the boundary.
:::

::: {.aan-important}
**A ThousandEyes agent registers to the commercial platform unless it is told not to.** Where the program decision's rebuild path puts Cisco ThousandEyes in the architecture, note that **ThousandEyes for Government is a separate platform instance**, not a setting inside the commercial one. Agents have to be directed to it: for a Linux-package agent that means adding the `-m advanced` option to the installation script with the value set to `FEDRAMP`. Docker installs carry their own government-instance prerequisites, taken from the ThousandEyes for Government documentation rather than the general installation pages.

An agent installed without that step registers to the **commercial** platform, placing agency branch-path telemetry outside the authorized boundary. That is a data-placement incident rather than a configuration defect, and a component inventory will not catch it — the agent is present, healthy and reporting, just to the wrong platform. Make registration an explicit build step with a post-install check that each agent appears in the government console and nowhere else.
:::

### A.4.2 — TIC 3.0 Alignment

CISA's TIC 3.0 **Branch Office** and **Remote User** use cases describe how SD-WAN local breakout interacts with federal security expectations ([Book 09, Chapter 3](../books/b09-network/03-what-tic-3-requires.md)). The Cisco Catalyst SD-WAN + Microsoft INR local breakout architecture is **aligned with the TIC 3.0 Branch Office use case** — but only if the following conditions are met:

1. **TICAP or MSSP security stack is present at or near the local breakout point.** TIC 3.0 allows local breakout (eliminating the backhaul through a TICAP) for agencies that implement a **branch-based security stack** that provides equivalent inspection — typically a FedRAMP-authorized security service edge reached by an automatic IPsec tunnel from the branch edge, such as Cisco Secure Access for Government. Without an inspection point of this kind, local breakout doesn't align with the use case. The use case doesn't name a product, and Umbrella isn't required.

2. **Optimize-category M365 traffic is the only traffic exempted from proxy inspection.** Microsoft's connectivity guidance for the Optimize category says proxy inspection degrades Teams media quality and asks for it to be bypassed; TLS and SRTP protect the traffic in transit. TIC 3.0 doesn't name the Optimize category or grant an exemption. It permits direct access to sanctioned cloud services where policy enforcement parity is kept, so the exemption is the agency's own decision: an SC-7(4) exception the authorizing official approves, limited to Microsoft's published Optimize endpoints ([Book 09, Chapter 12](../books/b09-network/12-microsoft-365-traffic.md)). All other traffic must pass through the inspection stack.

3. **Audit telemetry from the local breakout is forwarded to the agency SIEM.** TIC 3.0 expects the security posture of local breakout paths to stay observable. In Cisco Catalyst SD-WAN, the path decision log (which transport was selected for which flow, at what quality) and the DNS query log must be exported to Sentinel or equivalent. This is the AU-12 evidence contract for the SD-WAN layer.

### A.4.3 — NIST Controls Supported

| NIST SP 800-53 Rev 5 Control | What It Requires | How the Cisco Catalyst SD-WAN Build Supports It |
|---|---|---|
| **SC-8** Transmission Confidentiality and Integrity | Encrypt all WAN traffic | IPsec tunnels between all WAN Edges, including over DIA and 5G paths, for user traffic, with BFD measuring each tunnel; DTLS or TLS for the connections to Manager, Validator and Controller; cipher suite is configurable to FIPS 140-3 validated AES-256-GCM |
| **SC-20 / SC-21** Secure DNS | DNS responses integrity-protected | The edge's DNS security policy redirects branch queries to the agency's validating resolver, which stays the first hop, with CISA's Protective DNS upstream; a vendor resolver such as Umbrella never takes CISA's place ([DNS in the Cisco guide](../books/guides/cisco-sdwan-implementation.md#dns)) |
| **AC-4** Information Flow Enforcement | Application-layer flow control | DPI-based application identification classifies each flow by application ID (Teams, SharePoint, O365, etc.); Cloud OnRamp policy applies per-application path selection; the security service edge applies CASB and DLP policy per application to the traffic it inspects |
| **AU-2 / AU-12** Event Logging / Audit Record Generation | Every flow traceable to source, destination, application, policy decision | SD-WAN Manager retains full flow telemetry: WAN Edge ID, source/destination IP, application ID, path selected, policy applied, timestamp; exported via syslog or streaming telemetry to SIEM |
| **CA-7** Continuous Monitoring | Real-time observation of security posture | Cloud OnRamp path-quality metrics (per-transport latency, jitter, loss) exported continuously; DNS security events from the agency resolver and Protective DNS; deviation from desired path policy triggers alert in SD-WAN Manager |
| **SI-4** System Monitoring | Detect anomalies in communications | Cisco SD-WAN integrates with Cisco Cyber Vision and Cisco XDR for behavioral anomaly detection; the security service edge adds CASB and threat intelligence |
| **CM-7** Least Functionality | Disable unused services on branch devices | WAN Edge configuration templates in SD-WAN Manager enforce device hardening baseline (no unused services, no local management plane access); template drift is detected and alerted by SD-WAN Manager |
| **CM-2** Baseline Configuration | Maintain authorized baseline | SD-WAN Manager configuration templates ARE the authoritative baseline — every device must conform to the template; configuration drift triggers an automated alert and corrective action |
| **IR-4** Incident Handling | Contain and isolate during incident | SD-WAN Manager policy can be pushed to isolate a branch or device within seconds — change the data-plane policy to block all traffic except OOB management; no physical access to branch required |

: Cisco Catalyst SD-WAN — NIST SP 800-53 Rev 5 Controls Supported {.striped .hover}

Each row says what the build contributes and what evidence it leaves. The agency still sets the control's parameters, policy and procedures, and the assessor decides whether the control is satisfied.

### A.4.4 — Branch Egress Ranges and the Scope of the Optimize Exemption

A.4.2's second condition exempts the Optimize category from proxy inspection. That exemption has a scope, and the scope is a list of circuits — which makes the per-circuit public egress range a boundary artifact rather than a network-engineering detail. Record one row per **circuit**, not per site: a site with two internet circuits occupies two rows, because attribution and steering both operate per circuit.

Five rules govern the range column. Each describes an error that yields a fabric which looks correctly configured while attributing traffic to the wrong place:

1. **Record the post-NAT public address the branch presents to the internet** — not the WAN interface address, and not the inside pool. The address Microsoft and the probe endpoints observe is the one that identifies the circuit.

2. **Give each circuit a unique range.** Where two circuits at a site share a NAT pool, per-circuit attribution is not possible. Fix the NAT design before listing the site, or record why path comparison at that site is not meaningful.

3. **Ranges must be static and assigned to the agency** for the life of the exemption. A dynamically assigned or ISP-rotated address moves a site outside the approved scope without anyone deciding to move it.

4. **Verify from the branch, then reconcile to IPAM** — not the reverse. The site is authoritative and the record is not; a register built from IPAM alone inherits whatever has drifted.

5. **List the IPv6 range wherever the circuit is dual-stacked.** An IPv6-capable client egressing on an unlisted range sits outside the recorded scope even though its site is listed.

Completed, this register is a map of branch egress — public addressing, circuit topology, and which sites carry reduced inline inspection. Mark and handle it under the agency's own rules for network architecture information.

## A.5 — FedRAMP 20x KSI Evidence Contracts

The following table maps the Compliance evidence layer to FedRAMP 20x KSI themes for the Cisco Catalyst SD-WAN + Microsoft INR configuration.

| FedRAMP 20x KSI Theme | CR26 Control | What Cisco Catalyst SD-WAN Produces | Evidence Format |
|---|---|---|---|
| **KSI-CNA** (Cloud Native Architecture) | KSI-CNA-EIS | Cloud OnRamp SaaS policy defines authorized M365 egress paths; deviation from policy is a logged event | SD-WAN Manager audit log (JSON) |
| **KSI-MLA** (Monitoring, Logging, Alerting) | KSI-MLA-OSM | Per-flow telemetry: every WAN Edge flow with application ID, path selected, policy applied, timestamp | Streaming telemetry to SIEM (structured JSON or syslog) |
| **KSI-MLA** | KSI-MLA-OSM | SD-WAN Manager alert correlation: path quality degradation + flow reroute event = correlated security event | Cisco XDR or SIEM correlation rule |
| **KSI-SVC** (Service Configuration) | KSI-SVC-VRI | WAN Edge device configuration must match SD-WAN Manager template; any drift is detected and logged | Configuration compliance report (SD-WAN Manager REST API export) |
| **KSI-CMT** (Change Management) | KSI-CMT-LMC | Every policy change in SD-WAN Manager is a timestamped audit log entry: who changed what, when, from what prior state | SD-WAN Manager change audit log (JSON) |
| **KSI-CMT** | KSI-CMT-VTD | Policy template validation runs in dry-run mode before commit; template is version-controlled in Git | SD-WAN Manager template commit log + Git SHA reference |

: Cisco Catalyst SD-WAN + Microsoft INR — FedRAMP 20x KSI Evidence Contracts {.striped .hover}

::: {.aan-note}
**The Compliance slot binding for this appendix.** The evidence contracts in the table above are produced under Compliance slot 03 (network control plane), which binds to Vol I Book 05 (SD-WAN/SASE/UC) in the Conformance Adapter. The Cisco Catalyst SD-WAN + Microsoft INR configuration is a specific implementation of the generic SD-WAN evidence described in slot 03. No additional slot binding is required — the slot-03 controls (KSI-CNA, KSI-MLA, KSI-SVC, KSI-CMT) are already covered by the platform-specific configuration in this appendix. That is evidence for an assessor, not a finding that the KSIs are met.
:::

## A.6 — Implementation Sequence for a Greenfield FedRAMP Moderate Deployment

The following sequence reflects what a Cisco Catalyst SD-WAN + Microsoft INR deployment looks like in a FedRAMP Moderate civilian environment, from authorization to production.

**Step 1 — Boundary documentation.** Classify every SD-WAN component against the FedRAMP Moderate boundary table in §A.4.1. Determine whether SD-WAN Manager will be self-hosted or cloud-delivered (Cisco SaaS); verify that the cloud-delivered option holds a current FedRAMP Moderate authorization on the FedRAMP Marketplace before including it in the authorization boundary. Draft ISAs for all external service connections (Microsoft M365 GCC, Azure Virtual WAN if used).

**Step 2 — Baseline template development.** Build WAN Edge configuration templates in SD-WAN Manager for each branch archetype (small office, large office, high-availability site). Templates should enforce: FIPS mode, no local management plane, DNS redirect to the agency resolver, minimum cipher suite (AES-256-GCM), NTP synchronized to agency time sources, SNMP disabled in favor of streaming telemetry.

**Step 3 — Cloud OnRamp policy for M365.** Approve the SC-7(4) exception first. Then configure Cloud OnRamp for SaaS for Microsoft's published Optimize endpoints (the Worldwide instance, which covers GCC), and confirm in the pilot that category steering works against them; if it doesn't, use application-aware routing on the edge's own measurements. Allow and Default traffic stays on the inspected path. Validate that Teams media (Optimize category) is steered to the best-measured DIA/5G path, not through a proxy. Configure the fallback policy for when all local paths degrade below threshold — fail to the MPLS circuit with minimal additional latency rather than dropping sessions.

**Step 4 — DNS and security service edge.** Point the edge's DNS security policy at the agency resolver, with CISA's Protective DNS upstream. Verify that all branch DNS queries reach that resolver, that known-malicious domains are blocked there, and that the answers give a Microsoft front door near the branch. Bring up the tunnels to the security service edge and apply its CASB policy. Set Microsoft 365 tenant restriction (preventing personal tenant use on government devices) as [Book 09, Chapter 12](../books/b09-network/12-microsoft-365-traffic.md) describes, because Optimize traffic no longer passes the proxy that used to add it.

**Step 5 — SIEM telemetry wiring.** Configure SD-WAN Manager streaming telemetry export to the agency SIEM (Sentinel or equivalent). Verify receipt of: flow event records, policy change audit log, path quality metrics, device compliance state. Confirm AU-12 evidence is being generated for every flow.

**Step 6 — FedRAMP 20x KSI evidence validation.** Using the evidence contracts in §A.5, verify that SIEM receives the required structured events for each KSI. Confirm the evidence passes the format and completeness requirements of the governance engine's OSCAL assessment-results generator (any engine satisfying the series evidence contract).

::: {.aan-note}
**This appendix does not substitute for Cisco professional services or a system integrator.** The implementation sequence above is a decision-maker-level orientation, not an engineering runbook. Every agency deployment requires site surveys, carrier qualification, and Cisco SD-WAN Manager template development that must be executed by certified Cisco Catalyst SD-WAN engineers. What this appendix provides is the compliance framing and boundary documentation structure that should govern that engagement from the start — not the configuration commands.
:::

[^apx-inr]: Microsoft Learn, "Microsoft 365 informed network routing" (a bi-directional data sharing channel; feedback per office location and internet circuit; supports worldwide commercial tenants, not GCC Moderate), <https://learn.microsoft.com/en-us/microsoft-365/enterprise/office-365-network-mac-perf-cpe> (accessed Dec 31, 2026).

[^apx-peering]: Microsoft Learn, "Azure Peering Service overview," <https://learn.microsoft.com/en-us/azure/peering-service/about>, and "Azure Peering Service FAQ" (optimized public connectivity; no private connectivity), <https://learn.microsoft.com/en-us/azure/peering-service/faq> (accessed Dec 31, 2026).

[^apx-vwan]: Microsoft Learn, "What are security partner providers?", section "Handling Microsoft 365 traffic," <https://learn.microsoft.com/en-us/azure/firewall-manager/trusted-security-partners> (accessed Dec 31, 2026).
