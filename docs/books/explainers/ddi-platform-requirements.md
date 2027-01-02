---
title: "What a Federal DDI Platform Must Do"
subtitle: "A 25-minute, vendor-neutral briefing: the requirements behind DNS, DHCP and IPAM, the evidence to check before buying, and how divisions manage their own DDI under central governance"
description: "Research under review: a narrated, vendor-neutral briefing for CIOs, CISOs, network and DDI leads, and acquisition teams on what federal requirements demand of a DNS, DHCP and IPAM platform and how to delegate it to divisions."
research-status: in review
research-type: explainer
research-book: "Book 08"
date-modified: 2026-10-29

last-reviewed: 2026-10-22
aliases:
  - /docs/research/ddi-platform-requirements.html
---

# What a Federal DDI Platform Must Do {.unnumbered}

A companion briefing to [Book 08 — DNS, DHCP & IPAM](../b08-ddi/index.md), for CIOs, CISOs, network and DDI leads, and acquisition teams. It turns the book's argument into a buyer's and an operator's view: which federal requirements land on DNS, DHCP and IPAM, the capabilities a platform must deliver to support them, the evidence to check before buying any product, and how an agency's divisions can manage their own DNS, DHCP and IPAM without breaking central governance. It recommends no product; vendors appear only as examples.

![The page in one picture.](../../images/diagrams/guides/art/exp-ddi-opening.png){#fig-exp-ddi-opening fig-alt="Chapter overview. What Must This Platform Do? DNS, DHCP and the list of addresses. Ask before you buy. Part 1, Why: The rules ask for it. No rule names a product; The rules name what it must do. Part 2, What: Four jobs. Answer names, and sign them; Block bad names; Know every address; Write it all down. Part 3, Proof: Check it yourself. Look it up at the source. Part 4, Who: Share the work. Each team gets its own part. Three short names: DNS (Turns a name into an address); DHCP (Gives each PC an address); IPAM (The list of all addresses). This page does not pick a product. It tells you what to ask."}

## Watch or download

{{< fmw-video B08_DDI_Requirements_Narrated >}}

| Edition | File |
|---|---|
| Deck, presented live (about 25 minutes) | [B08_DDI_Requirements.pptx](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/B08_DDI_Requirements.pptx) |
| Narrated, self-running (about 14 minutes, captions) | [B08_DDI_Requirements_Narrated.pptx](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/B08_DDI_Requirements_Narrated.pptx) |
| Narration script and caption track | [Script](https://github.com/WhalerMike/modernization-workbook/blob/main/presentations/research-ddi-requirements/B08_DDI_Requirements_Narration_Script.md) · [Captions](https://github.com/WhalerMike/modernization-workbook/blob/main/presentations/research-ddi-requirements/B08_DDI_Requirements_Narrated.vtt) |

## What it covers

- **Why:** DNS, DHCP and IPAM now form a control plane; no rule names a vendor, but the rules name capabilities (DNSSEC, encrypted DNS, CISA Protective DNS, address and domain inventory, IPv6, logging, validated cryptography).
- **What:** the capabilities a platform must deliver, each tied to its requirement: authoritative multi-cloud DNS with DNSSEC kept central; DNS security with agency policy first and Protective DNS upstream; IPAM as the address authority and DHCP that stays up; automation and logging that put every change and query on record.
- **Before you buy:** the evidence to check (FedRAMP listing and its scope, impact level, the hardening guidance the agency's CM-6 settings can be written from, such as a CIS Benchmark, a STIG, the vendor's hardening guide or another National Checklist Program checklist, an active FIPS 140-3 certificate, NIAP, the CDM Approved Products List, advisory response, licensing)[^ddireq-cm6][^ddireq-cis][^ddireq-ncp] and a status table for four DDI products as of October 22, 2026, presented as status, not a ranking. There's no CIS Benchmark for Infoblox NIOS, so its STIGs are the only product-specific checklists there.
- **Who:** divisions get a fenced, deny-by-default scope over their own address space, zones and servers; separate views handle overlapping address space; approvals work only if nothing goes around them; four delegation patterns with their trade-offs; a worked four-division example (illustrative design); and who decides, under Book 08's responsibility matrix.

A STIG is one of the common secure configurations a Moderate agency can choose for its CM-6 settings, like a CIS Benchmark, a vendor guide or another documented baseline. It isn't required, and its settings need tailoring and testing first ([Book 12, Chapter 07](../b12-security-operations/07-patch-configuration-and-baselines.md#the-baseline-lifecycle)).

![What to look up before buying.](../../images/diagrams/guides/art/exp-ddi-check-before-you-buy.png){#fig-exp-ddi-check-before-you-buy fig-alt="Do Not Take Their Word for It: Look each one up before you buy. FedRAMP: Is this product on the list? All of it? Locking it down: Is there a guide to set it up safely? Cryptography: Is its certificate still active? CDM list: Is it an approved product? Bad news: How fast do they fix holes? License: What costs extra? Write the date next to each answer: It was true that day. It may change."}

![What a team runs itself, and what stays central.](../../images/diagrams/guides/art/exp-ddi-own-yard.png){#fig-exp-ddi-own-yard fig-alt="Your Own Yard, With a Fence: How teams can run their own part. Inside your fence: Your team can change. Your own addresses; Your own names; Your own servers. Outside your fence: Closed, unless we open it. Other teams' addresses; The signing keys; The rules for everyone. One way in: A yes only counts if nobody can go around it."}

## Status and review

**In review.** Every claim comes from Book 08 or from research checked against primary sources on October 22, 2026; the deck's backup section lists the sources and everything that could not be verified and so is not claimed. Comments and corrections are welcome as [issues on GitHub](https://github.com/WhalerMike/modernization-workbook/issues).

For a product-specific view, see the companion research item [Infoblox DDI for Federal Agencies](../../evaluations/infoblox-ddi-federal.md).

[^ddireq-cm6]: National Institute of Standards and Technology, SP 800-53 Rev. 5, *Security and Privacy Controls for Information Systems and Organizations*, control CM-6 (settings drawn from organization-defined common secure configurations, which product vendors, federal agencies, consortia and others may develop), <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; read from NIST's OSCAL Rev. 5 catalog, <https://github.com/usnistgov/oscal-content/tree/main/nist.gov/SP800-53/rev5> (accessed Oct 29, 2026).
[^ddireq-cis]: Center for Internet Security, "CIS Benchmarks" (benchmark list; no benchmark for Infoblox NIOS, only a CIS-formatted "Infoblox 8.x DNS STIG"), <https://www.cisecurity.org/cis-benchmarks> (accessed Oct 29, 2026).
[^ddireq-ncp]: National Institute of Standards and Technology, SP 800-70 Rev. 5, *National Checklist Program for IT Products: Guidelines for Checklist Users and Developers*, May 2026, <https://csrc.nist.gov/pubs/sp/800/70/r5/final>; and NIST, "National Checklist Program" ("Typically, checklists are created by IT vendors for their own products"), <https://csrc.nist.gov/projects/national-checklist-program> (repository at <https://ncp.nist.gov/>) (accessed Oct 29, 2026).
