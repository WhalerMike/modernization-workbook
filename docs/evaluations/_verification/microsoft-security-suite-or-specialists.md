# Verification — Microsoft's Security Suite or Specialist Tools (research)

File: `docs/evaluations/microsoft-security-suite-or-specialists.md`
Verified: 2026-12-15

Method:
- FedRAMP counts were computed from `https://www.fedramp.gov/marketplace/products.json` (meta `last_change` 2026-12-15). Each count is the number of distinct civilian agency names in `agency_authorizations`. The `authorizations` total isn't used, because it can't be limited to civilian agencies.
- GAO, ProPublica, CrowdStrike, Microsoft and GSA pages were read on 2026-12-15. The GAO and ProPublica pages were long and read in part; quotes come from text read verbatim.
- Offer dates for Google and Elastic come from the OneGov page text. Palo Alto Networks and Tenable dates come from GSA's releases.

Verdicts: **verified**, **vendor** (a vendor's own statement), **third-party**, **design** (workbook recommendation), **general knowledge** (no primary source), **not verified**.

## Claims log

| # | Claim (short) | Where | Verdict | Source |
|---|---|---|---|---|
| 1 | Microsoft 365 GCC 51 (MSO365MTA); Azure Commercial Cloud 41 (F1209051525); Okta IDaaS Regulated Cloud 24 (F1512167750) | Authorizations | verified (counted) | sts-mkt |
| 2 | CrowdStrike Falcon for Government 19 (FR1807853629A); Palo Alto Networks Government Cloud Services 16 (FR1913470600); Zscaler Internet Access 15 (FR1720454205) | Authorizations | verified (counted) | sts-mkt |
| 3 | RelativityOne Government 15 (FR2004753002); Splunk Cloud Platform 14 (F1607197917); Qualys Cloud Platform 14 (F1508207205) | Authorizations | verified (counted) | sts-mkt |
| 4 | Google Cloud 13 (FR1805751477); Zscaler Private Access 13 (FR2219763604); Tenable Government Solutions 12 (FR1814276801) | Authorizations | verified (counted) | sts-mkt |
| 5 | BeyondTrust 8 (FR2231070252); Wiz for U.S. Government 7 (FR2308034636A); Elastic Cloud 6 (FR2004446306) | Authorizations | verified (counted) | sts-mkt |
| 6 | Armis 6 (FR2031936863); Varonis (two offerings) 5 (FR2421252636, FR2421252644); Proofpoint email security (two offerings) 4 (FR1720461312, FR1819168894) | Authorizations | verified (counted) | sts-mkt |
| 7 | SentinelOne Singularity 4 (FR1919071020A); Netskope NewEdge Government 4 (FR2105946715); Tanium Cloud 3 (FR2110342613) | Authorizations | verified (counted) | sts-mkt |
| 8 | Trellix GovCloud Security Platform 3 (FR1935245314A) | Authorizations | verified (counted) | sts-mkt |
| 9 | Azure Commercial lists Sentinel; the Google offering lists Google SecOps | Authorizations | verified | sts-mkt |
| 10 | No offering found for Forcepoint, Dragos, Jamf, Semperis or Silverfort; Claroty in process (FR2323961436); Ping (FR2704736027) and Delinea (FR2704861246) in initial implementation | The suite | verified (text search) | sts-mkt |
| 11 | CISA lacks full EDR visibility; CDM "partially supports" EDR | Findings; Why a mix | verified | sts-gao |
| 12 | Free, limited-time G5 security and consultants; salespeople's advice; Microsoft's response | Findings; Why a mix | third-party | sts-propublica |
| 13 | CISA selected CrowdStrike as one of the major EDR platforms, 2021 | Findings | vendor | sts-cs2021 |
| 14 | CrowdStrike SIEM in a CISA-funded shared service; eligibility | Why a mix | vendor | sts-cs2026 |
| 15 | 28.6% of the 2024 market | Why a mix | vendor (IDC report not read) | sts-idc |
| 16 | GCC limits: enterprise IoT security; 90-day lag; per-feature Purview status | GCC limits | verified | sts-xdrgov, sts-mdigov, sts-purviewgcc |
| 17 | Sentinel supported only in the Defender portal after March 31, 2027 | GCC limits | verified | sts-sentinelportal; Book 12 Ch 05 agrees |
| 18 | Security Copilot FAQ makes no GCC statement | GCC limits | verified (absence on that page) | sts-copilot |
| 19 | M-26-14 replaced M-21-31 in May 2026 | How to choose | verified (carried from Book 12) | Book 12 Ch 01, 05 |
| 20 | OneGov dates; the Microsoft offer is still listed with "Dates vary", and no extension notice was found | Buying dates | verified | sts-onegov, sts-onegov-ms, sts-onegov-ten, sts-onegov-pan |
| 21 | Alternatives column; mixed-estate and concentration reasons | The suite; Why a mix | general knowledge | — |
| 22 | Strength table, selection steps, pilot measures | Choosing | design | Extends Book 12 Ch 08 |

## Left out

- Offerings certified above Moderate, where the vendor also lists a Moderate one (WD-155). Vendors with one listing above Moderate are kept and marked *single listing*.
- Magic Quadrant placements: known only from vendors' own announcements.

## Overlap check against main (2026-12-15)

- Already covered: product categories (Book 14, Appendix B), cloud posture choice (Book 12, Chapter 08), SIEM and XDR (Book 12, Chapter 05), scanners (Book 12, Chapter 06), security service edge (Book 09, Chapter 05), privileged access (CyberArk evaluation), Purview (Book 20).
- New here: authorization counts, the suite-wide comparison, one selection rule across categories, and OneGov dates.
