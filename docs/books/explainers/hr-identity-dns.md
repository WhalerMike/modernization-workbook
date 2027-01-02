---
title: "DNS for HR-Driven Identity Across Clouds"
subtitle: "A plain-language explainer: what the HR-to-identity pipeline must resolve across Oracle, Azure, AWS, VMware and on-premises, when private DNS and forwarding are needed, and how it breaks"
description: "Research under review: a narrated explainer on DNS for HR-driven identity with Oracle Fusion Cloud HCM, Microsoft Entra ID, AWS (including Amazon Connect), VMware and on-premises: public versus private names, government-cloud endpoints, cloud precedence differences, failure modes and the agency checklist."
research-status: in review
research-type: explainer
research-book: "Books 03, 08"
date-modified: 2026-10-22
last-reviewed: 2026-10-22
aliases:
  - /docs/research/hr-identity-dns.html
---

# DNS for HR-Driven Identity Across Clouds {.unnumbered}

Federal HR 2.0 puts an agency's core HR records in Oracle Fusion Cloud HCM, a SaaS service, and [Book 03](../b03-hr-identity/index.md) builds HR-driven identity on it: middleware reads changes from Oracle and posts them to Microsoft Entra ID's API-driven inbound provisioning, which feeds Entra accounts, Lifecycle Workflows and, while it exists, Active Directory. This explainer asks what that pipeline needs from DNS when the agency also runs Azure, AWS (including the Amazon Connect contact center), VMware and its own data centers, and whether that three- to five-way estate can break it.

![The page in one picture.](../../images/diagrams/guides/art/exp-hrdns-opening.png){#fig-exp-hrdns-opening fig-alt="Chapter overview. Can Five Networks Break the HR Feed? Not if every name has one owner. Part 1, HR: Oracle. Someone is hired; A public name. Part 2, Our code: In the middle. It picks up the change; It looks up both names. Part 3, Microsoft: Entra ID. A public name; The account is made. Our own names are different: Inside names stay inside; One hub sends each question to the right place. Never make your own copy of a name that belongs to Oracle or Microsoft."}

## Watch or download

{{< fmw-video Research_HR_Identity_DNS_Narrated >}}

| Edition | File |
|---|---|
| Deck, presented live (about 17 minutes) | [Research_HR_Identity_DNS.pptx](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/Research_HR_Identity_DNS.pptx) |
| Narrated, self-running (about 9 minutes, captions) | [Research_HR_Identity_DNS_Narrated.pptx](https://github.com/WhalerMike/modernization-workbook/releases/download/edition-2026.12.4/Research_HR_Identity_DNS_Narrated.pptx) |
| Narration script and caption track | [Script](https://github.com/WhalerMike/modernization-workbook/blob/main/presentations/research-hr-identity-dns/Research_HR_Identity_DNS_Narration_Script.md) · [Captions](https://github.com/WhalerMike/modernization-workbook/blob/main/presentations/research-hr-identity-dns/Research_HR_Identity_DNS_Narrated.vtt) |

## The answer in brief

- **Almost every name in the pipeline is public and vendor-owned:** the Oracle Fusion host, Microsoft Graph and Entra sign-in, the provisioning agent's relay names, and Amazon Connect's endpoints. The agency resolves them through public DNS and must never put them in a private zone. Private DNS and forwarding are needed only for the agency's own names (domain controllers, internal APIs, VMware) and for cloud private endpoints.
- **Oracle's "private access" for Fusion is routing, not DNS.** Traffic reaches Oracle's public addresses through a private path; the Fusion name keeps its public answer, so no private zone is built for it. Because the middleware pulls Oracle's change feeds and Oracle may purge feed data, a long DNS or network outage on the middleware can lose HR events; reconcile against full extracts.
- **GCC uses the worldwide names.** Microsoft Graph and sign-in, and the provisioning agent's endpoints, are the commercial ones in GCC, and the agent must not sit behind TLS inspection.
- **The clouds disagree on precedence.** When a private zone and a forwarding rule both cover a name, AWS follows the rule, Azure uses the private zone and ignores the rule, and Oracle checks its private views first. One owner per name, with forwarding to it, is the only design that behaves the same everywhere.
- **Hub, not mesh.** Pairwise forwarding between five environments means up to twenty one-way rule sets; a hub (a DDI grid or one resolver hub) means about five, with one place to log every query. The three- to five-way estate doesn't break HR-driven identity as long as no one shadows a vendor's domain and every private zone has one owner.

![Each cloud settles a conflict between a private zone and a forwarding rule in its own way.](../../images/diagrams/guides/art/exp-hrdns-which-wins.png){#fig-exp-hrdns-which-wins fig-alt="Two Answers. Which One Wins? A private list says one thing. A forwarding rule says another. AWS: The rule wins. The private list is skipped. Azure: The private list wins. The rule is skipped. Oracle: It looks in its private lists first. Then it tries the rules. So never have two: Give each name one owner. Send every question to that owner."}

![A mesh of forwarding rules, and a hub.](../../images/diagrams/guides/art/exp-hrdns-hub-not-web.png){#fig-exp-hrdns-hub-not-web fig-alt="Use a Hub, Not a Web: With five networks. Everyone to everyone: Up to 20 sets of rules. Hard to check; No one place to look. Everyone to one hub: About 5 sets of rules. Easy to check; One place keeps the log. Where does 20 come from? Each of 5 networks points at the other 4."}

## Status and review

**In review.** Every claim was checked against Oracle, Microsoft, AWS, Broadcom and Infoblox documentation and FedRAMP Marketplace data on October 22, 2026; facts taken from Microsoft Learn search excerpts are marked as such. Open checks, including which Oracle environment an agency's Core HCM tenant uses, are listed in the deck's backup section. Comments and corrections are welcome as [issues on GitHub](https://github.com/WhalerMike/modernization-workbook/issues).

Related: [Book 03 — HR-Driven Identity](../b03-hr-identity/index.md), [Book 08 — DNS, DHCP & IPAM](../b08-ddi/index.md), and the research items [Trinzic Alone, or Trinzic Plus Cloud DDI?](../../evaluations/trinzic-multicloud-ddi.md) and [Who Names the Device After AD?](device-naming-after-ad.md).
