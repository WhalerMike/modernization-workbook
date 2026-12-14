# Verification — Chapter 08, Reference Architecture and the Five Critical Decisions

Checked 2026-10-20 against CISA, Microsoft Learn (Learn MCP), AWS documentation, Infoblox documentation and press material, and the FedRAMP Marketplace dataset (`products.json`, last change 2026-10-20).

## 1. Claims log

| # | Claim (short) | Where | Verdict | Source |
|---|---|---|---|---|
| 1 | Internet-bound recursion through CISA Protective DNS | Flow | verified (re-opened); added: required for FCEB agencies, blocks/redirects/sinkholes matching queries | c08-cisapdns |
| 2 | Five decisions carry almost all operational risk; each fails silently | Flow | restated-as-design | — |
| 3 | WP 10.2 Decision 1 "redirect-dns must designate the local BloxOne Endpoint" | Decision 1 | corrected (series already had): a loopback agent cannot be a network redirect target; network-addressable agency resolver required | c08-ibxendpoint |
| 4 | Infoblox Endpoint listens on 127.0.0.1:53 (127.0.0.2 on macOS) and forwards over DoT on TCP 443 | Decision 1, vendor questions | verified | c08-ibxendpoint |
| 5 | WP Decision 2 "Umbrella downstream of BloxOne DDI"; chain order | Decision 2 | restated vendor-neutrally (SASE DNS service) as program design | — |
| 6 | Per-cloud forwarding targets: Azure public service zones to Private Resolver inbound | Decision 3 table | verified | c08-azpe |
| 7 | Route 53 private hosted zones forwarded to VPC Resolver inbound endpoints | Decision 3 table | verified | c08-r53 |
| 8 | Google Cloud private zones via inbound server policy entry points | Decision 3 table | verified in Ch07 (c07-gcpserver); cross-referenced | Ch07 |
| 9 | WP 7.2 example "queries for `*.compute.internal` to the GCP Cloud DNS resolver" | — | removed: misattributed example namespace, not needed | — |
| 10 | WP Decision 3 "rules maintained only in NIOS leave BloxOne Endpoint branches without private resolution" | Decision 3 | restated vendor-neutrally as design | — |
| 11 | Decision 4 irreversible to skip | Decision 4 | restated-as-design (logical consequence) | Ch04 |
| 12 | Decision 5 OCSP/CRL names private-only in AD DNS must be published in the policy plane | Decision 5 | restated-as-design | Ch06 |
| 13 | "How to check" items for each decision | Decisions 1–5 | restated-as-design (from WP Call to Action) | — |
| 14 | WP 7.2 NIOS grid: authoritative and recursive, RPZ, DNSSEC, members serve from local copy | Policy-plane components | restated generically as design | — |
| 15 | WP 7.2 propagation physics "about 5 ms per 1,000 km; 25–30 ms coast to coast; changes propagate within seconds" | Policy-plane components | restated-as-design without figures (not re-verified; vendor convergence claim unsourced) | — |
| 16 | WP 7.4 overlay management: Universal DDI does not replace per-CSP DNS | Policy-plane components | restated-as-design (architecture characterization) | — |
| 17 | Universal DDI formerly BloxOne DDI; manages records in Route 53, Azure DNS, Google Cloud DNS; Windows Server DNS and DHCP; Cloudflare and Akamai | Policy-plane components | verified (vendor) | c08-ibxrelease |
| 18 | WP 7.4 table "Microsoft Windows Server DNS: agent-based"; April 2026 release items (SASE integration, split ranges, Trinzic X6) | — | removed: integration type and April 2026 items not re-verified; not needed for the argument | — |
| 19 | Infoblox Government Cloud: FedRAMP Certified, Moderate, FR2017257053, since 2022-12-15, AWS GovCloud (US); listed scope includes Universal DDI and Universal Asset Insights | Policy-plane components, comparison table | verified (Marketplace dataset) | c08-fedramp |
| 20 | July 22, 2026 announcement adding Universal DDI Management, NIOS-X Servers, Universal Asset Insights to the authorized offering | Policy-plane components | verified (vendor press release) | c08-ibxpr |
| 21 | WP 7.8 "On 2026-07-22 Infoblox Government Cloud achieved FedRAMP Moderate certification" | Policy-plane components | corrected: the offering has been authorized since Dec 2022; July 2026 added services | c08-fedramp, c08-ibxpr |
| 22 | On-premises NIOS is not a FedRAMP cloud service; sits inside agency boundary | Policy-plane components | restated-as-design (consistent with Ch03, Book 02 Ch04) | Ch03 |
| 23 | Target operating model; expected improvements | Unified control plane | restated-as-design (series text kept) | — |
| 24 | WP 10.3 "Infoblox Universal DDI: Full" in the High column | Comparison table | corrected: Moderate authorization does not cover High; use a High-authorized service or keep the plane in the agency boundary | c08-fedramp, Appendix C |
| 26 | AWS VPC IPAM external IPAM not in GovCloud | Comparison table | verified (added) | c08-awsipam |
| 27 | INR Worldwide commercial only; not GCC-Moderate | Comparison table | verified (WP 10.3 column header grouped GCC-Moderate with the federal clouds correctly for INR; table re-cut by authorization level) | c08-inr |
| 28 | WP 9.2 M365 optimization via direct breakout and application-aware routing | Comparison table | cross-referenced to Ch05, not re-stated | Ch05 |
| 29 | WP Appendix B open questions Q1–Q6 | Questions to settle with vendors | carried, vendor-neutral; Q1 status updated with verified Endpoint behavior; Q2 status updated (limits published, private-endpoint effect not) | c08-ibxendpoint, Ch07 |
| 30 | Subdomain as a policy unit (one owner, boundary, policy set) | Subdomains as a policy unit | restated-as-design (editor's decision, Dec 13, 2026) | — |
| 31 | FPKI CP v2.13 §3.1.1.2: wildcard within one application, cloud service or system accreditation boundary; not across distinct application platforms; evidence of scope; third-level wildcard allowed for a name dedicated to one application; §3.2.3.2 no wildcard directly left of an agency name | Subdomains as a policy unit; certificate table | verified 2026-12-14 (text extracted from the idmanagement.gov PDF); corrects the draft's "third-level wildcards prohibited" | c08-fpki |
| 32 | Federal Public Trust TLS CP v1.3 §3.2.2.6 refuses `*.gov`; §4.2.1 CAA checked before .gov issuance | Subdomains as a policy unit; certificate table | verified 2026-12-14 (devicepki URL redirects to idmanagement.gov) | c08-fptls |
| 33 | SP 800-81r3: internal/external separation and names (§5.3), dynamic updates (§3.3), transfers (§3.1.1), SRV as reconnaissance (§3.5.1), delegation and dangling (§3.2.1, §3.6) | Subdomains as a policy unit | carried from the Dec 4 subdomain research; section numbers not re-opened on Dec 14 | c08-nist81 |
| 34 | Microsoft AD naming: registered name with AD as a subdomain | Label rules | carried from the Dec 4 research | c08-adname |
| 35 | HSTS preload of .gov with includeSubDomains forces valid HTTPS on internal names under the apex | Label rules | inference, labeled as such in the text | — |
| 36 | NSA ALPACA CSI: key storage secured to all covered applications' requirements; per-application certificates, wildcard acceptable on a routing proxy; SNI filtering at gateway or WAF | Certificate table | verified 2026-12-14 against a copy carrying NSA's document number U/OO/190416-21; media.defense.gov and nsa.gov refused automated reads, so not confirmed at the publisher | c08-alpaca |
| 37 | RFC 8659 issuewild with no issuer forbids wildcard issuance | Certificate table | verified by inference (§4.2, §4.3) | Appendix A |
| 38 | ACM and Application Gateway: `*.zone` doesn't cover the apex | Certificate table | verified 2026-12-14 (Application Gateway page speaks to listener host names) | c08-acm; c08-appgw |
| 39 | Infoblox RPZs ordered per view; rules per name | Firewall table | verified 2026-12-13 | c08-ibxrpz |
| 40 | Azure DNS resolver policy: priority order, parent covers subdomains, same-region links, one policy per VNet | Firewall table | verified 2026-12-14 | c08-azrp |
| 41 | Route 53 DNS Firewall wildcards and redirection-chain inspection; VPC ID absent from logs only through Profiles | Firewall table | verified 2026-12-14; corrects the draft's "a shared rule group doesn't log which VPC asked" | c08-r53fw; c08-r53ql |
| 42 | Azure Firewall application rules: Host for HTTP, SNI only for HTTPS; `*.contoso.com` doesn't match `contoso.com` | Firewall table | verified 2026-12-14; the draft's "SNI is unverified without TLS inspection" isn't stated by Learn and was dropped | c08-azfwrules; c08-azfwfaq |
| 43 | Azure Firewall network-rule FQDNs need DNS proxy; wildcards only in West Central US, East Asia, UK South | Firewall table | verified 2026-12-14 | c08-azfwfqdn |
| 44 | AWS Network Firewall `.example.com` semantics, SNI/Host, resolved-domain target, HOME_NET, manipulation warning | Firewall table | verified 2026-12-14; "HTTP/S only" qualified | c08-anfw |
| 45 | PAN-OS `*` and `^`; FQDN objects take no wildcards | Firewall table | verified 2026-12-14 (FQDN point from the vendor KB, not the admin guide) | c08-panurl; c08-panfqdn |
| 46 | Route 53 Profiles share zones, rules, firewall groups; 300 VPCs per zone; first matching Profile wins, then most specific against VPC settings | Private DNS by cloud | verified 2026-12-14; corrects the draft | c08-r53profiles |
| 47 | No fallback to parent zone; Route 53 public fallback per private zone; Azure fallback only on privatelink zones | Private DNS by cloud | verified 2026-12-14; corrects the draft's "no fallback" | c08-r53pvt; c08-aznx |
| 48 | Universal DDI can't create private zones; simple-routing records only; Split View/Consolidate fixed after discovery | Private DNS by cloud | verified 2026-12-14 | c08-ibxsync |
| 49 | `DnsAvoidRegisterRecords` by per-DC registry value, not the Group Policy setting, because of the documented defect | Where service records live | verified 2026-12-14 (KB 2985877 Cause 3); the Dec 4 draft cited KB 267855 and KB 198767 for this, and neither carries the warning; recommended position is the editor's decision, Dec 14, 2026 | c08-dnsmissing |

## 2. Carry-forward ledger

| Source page § | Went to | Or why not carried |
|---|---|---|
| Series Ch08 — The End-to-End Resolution Flow and Five Decisions | The end-to-end resolution flow and five decisions | Each decision now its own subsection with a check |
| Series Ch08 — Moving from Per-Cloud Local Syncs (intro) | Moving from per-cloud local syncs | — |
| Series Ch08 — Target Operating Model | Target operating model | Book 02 link added |
| Series Ch08 — Expected Improvements | Expected improvements | — |
| Series Ch08 — What this chapter establishes | Callout | Items 2–3 extended; item 4 added |
| Series Ch08 — Download callout, Previous/Next lines | — | Removed per brief; Continue the book callout points to Ch09 |
| WP Part 7.1 — What DDI is | — | Duplicate of Ch01 (Hybrid cloud IPAM and DHCP) |
| WP Part 7.2 — Infoblox NIOS: on-premises DDI | What a DDI policy plane is made of | Generalized; physics figures and `*.compute.internal` example dropped (rows 9, 15) |
| WP Part 7.3 — DHCP: the full governance surface | — | Ch05 (rogue DHCP) and Ch11 scope |
| WP Part 7.4 — Universal DDI: the SaaS management plane | What a DDI policy plane is made of | Integration table reduced to verified items (rows 17–18); Azure limits in Ch07; BloxOne Endpoint and CSP console material not carried (endpoint behavior in Decision 1; delegation in Ch11) |
| WP Part 7.5 — Platform services and ecosystem | — | Appendix A (ecosystem integrations) and Ch11 (automation) |
| WP Part 7.6 — Threat Defense | — | Ch05 and Ch11 scope |
| WP Part 7.8 — Why agencies need to get ahead now | Authorization paragraph only | Drivers are in Ch01 and Ch03; authorization date corrected (row 21) |
| WP Part 9.1–9.2 — Sovereign cloud gap | Comparison table (INR, M365 optimization rows) | Detail in Ch05 and Appendix C |
| WP Part 10.1 — End-to-end resolution flow | Flow section | — |
| WP Part 10.2 — Five critical configuration decisions | Decisions 1–5 | Vendor-specific targets corrected or generalized (rows 3, 5, 10) |
| WP Part 10.3 — Deployment comparison | Commercial and federal clouds compared | Corrected (row 24); rows added (25, 26) |
| WP Appendix A — Source inventory | Footnotes | Sources re-opened individually where used |
| WP Appendix B — Open questions for vendor engagement | Questions to settle with vendors | Carried (row 29) |
| WP Document status | — | Draft status note; not carried per brief |
| WP Call to Action / Five steps | "Check" bullet under each decision | Merged into decisions |
| Short twin `whitepapers/next-generation-dns.md` — One policy plane; Five configuration decisions | Policy-plane components; decisions | Duplicates; nothing additional |
| Diagram `ch08-reference-architecture` | Kept unchanged | Facts and chapter numbers current |

## Cross-chapter consistency pass (October 21, 2026)

| # | Claim (short) | Where | Verdict | Source |
|---|---|---|---|---|
| CP-1 | July 2026 Infoblox release: restated as describing the offering's components; no longer says they "had been added"; footnote explains the date difference | Infoblox example paragraph; c08-ibxpr | corrected | Infoblox press release, July 22, 2026 (opened Oct 21, 2026): headline announces Moderate certification; lists Universal DDI Management, NIOS-X Servers, Universal Asset Insights; gives no certification date, no prior authorization, no Rev5/20x mention. FedRAMP `products.json` (fetched Oct 21, 2026, last_change 2026-10-22T00:15Z), FR2017257053: event log 2020-09-24 Agency In Process, 2022-07-01 FedRAMP In Process, 2022-12-15 FedRAMP Certified; no later status change; cert_class Class C, Moderate |

## Moderate-civilian sweep (October 29, 2026)

The workbook targets FedRAMP Moderate civilian agencies. Configuration authority is the agency's CM-6 settings drawn from civilian sources; FedRAMP High material survives only as an optional reference labelled *High only*; AWS GovCloud (US) is treated as a valid Moderate location. Facts from the coordinator's verified fact pack (read 2026-10-29) or re-read by this writer on 2026-10-29 as noted.

| # | Claim (short) | Where | Verdict | Source |
|---|---|---|---|---|
| MS-1 | AWS US East/West FedRAMP Certified Class C (formerly Moderate); GovCloud (US) Class D (formerly High); scope per service and per Region | Commercial and federal clouds compared, intro | verified 2026-10-29 (fact pack) | c08-aws-fedramp: AWS FedRAMP; Services in Scope |
| MS-2 | Table restructured: Moderate commercial; Moderate GovCloud; FedRAMP High (High only). Previously GovCloud sat in the High column | Comparison table | reframed; every cell's fact unchanged and carried from existing footnotes | c08-fedramp, c08-azpezones, c08-awsipam, c08-inr |
| MS-3 | Infoblox Government Cloud is hosted in AWS GovCloud (US) at Moderate | Comparison table | verified (existing footnote, Oct 20, 2026) | c08-fedramp |
| MS-4 | High only explanation line added | Before the table | label per brief | — |

## AWS GovCloud restored (November 16, 2026)

Under WD-157 the program's AWS workloads run in AWS GovCloud (US). The AWS GovCloud changes made on November 15, 2026 under WD-156 (PR #627) were reversed on this page: its GovCloud claims, footnotes and wording are back as verified before that date, and the rest of this record stands.

## Correction, December 14, 2026: internal names and HSTS preload

| Claim | Where | Verdict | Source |
|---|---|---|---|
| Claim 35 said .gov domains are HSTS-preloaded with includeSubDomains "under M-22-09", forcing valid HTTPS on internal names, as an inference | Label rules | corrected: M-22-09 requires agencies to submit their .gov domains; DotGov has auto-preloaded new .gov domains since 2020; the .gov TLD itself isn't preloaded (hstspreload.org status "unknown", checked Dec 14); the subdomain rule is stated by hstspreload.org, not inferred; it binds browsers, not directory protocols | c08-m2209; c08-hsts |
| Claim 33's §5.3 reading ("different names for internal and external zones") | Label rules; principle paragraph | corrected: §5.3 says "ideally" different names, in the context of mobile hosts validating DNSSEC; reworded to that scope | c08-nist81 (PDF read via doi.org; csrc returned 503) |
| Claim 34: Microsoft's AD naming guidance | Label rules | re-sourced to "Selecting the Forest Root Domain" (registered name, new prefix under a registered suffix) and KB 254680 (separate domain or subdomain; no overlap) | c08-adname; c08-dnsns |

## Added December 14, 2026: where each kind of identity lives

| # | Claim (short) | Where | Verdict | Source |
|---|---|---|---|---|
| I1 | Org structure stays out of DNS; host names follow the platform, service names follow the system | Where each kind of identity lives | restated-as-design (Book 03 Ch05 structure-as-attributes; editor's decision, Dec 14, 2026) | — |
| I2 | One internal label under the existing registered domain rather than a separate registered name; Microsoft supports either if namespaces don't overlap; a new .gov registration is auto-preloaded too | Where each kind of identity lives | verified (KB 254680; M-22-09 automatic preloading since 2020); recommended position is the editor's decision, Dec 14, 2026; corrects the draft's reason (a separate name doesn't escape preloading) | c08-dnsns; c08-m2209 |
| I3 | Entra joined device: no AD computer account; clients try nonsecure update first; a secure-only zone refuses it; secure update is Kerberos-only; DHCP registers on the client's behalf | Identity table, Clients | verified 2026-12-14; corrects the draft's "doesn't register itself because Entra ID doesn't run DNS" (sourced to a Q&A answer). No Learn page addresses Entra joined devices directly; the conclusion follows from the Dynamic update page | c08-dynupdate |
| I4 | Primary DNS suffix through the ADMX_DnsClient `DNS_PrimaryDnsSuffix` policy | Identity table, Clients | verified 2026-12-14 (device scope; Pro, Enterprise, Education). Settings catalog availability not checked; the text says only "through Intune", which the ADMX-backed CSP supports as a custom setting | c08-dnsclient |
| I5 | A virtual network can autoregister into one private zone only | Identity table, Servers | verified 2026-12-14; carried from Ch07 | Ch07 c07-azautoreg |
| I6 | UPN suffix must be a verified domain | Identity table, People | linked to Book 02 Ch09, not restated | Book 02 Ch09 |
| I7 | Management interfaces in `mgmt.int`, internal only; Intune enrollment needs only the `enterpriseenrollment` record at the apex; Vol I Book 01 moved to match | Identity table, Infrastructure; Vol I Book 01 namespace tree | restated-as-design (editor's decision, Dec 14, 2026); the enrollment record verified in Appendix A | Appendix A |

