# Verification — Microsoft's Security Suite or Specialist Tools (research)

File: `docs/evaluations/microsoft-security-suite-or-specialists.md`
Verified: 2026-12-15

Method:
- FedRAMP counts were computed from `https://www.fedramp.gov/marketplace/products.json` (meta `last_change` 2026-12-15). "Authorizations" is the `authorizations` field, summed across the offerings listed. "Agencies named" is the number of distinct names in `agency_authorizations` across them.
- GAO, ProPublica, CrowdStrike, Microsoft and GSA pages were read on 2026-12-15. The GAO and ProPublica pages were long and read in part; quotes come from text read verbatim.
- Offer dates for Google and Elastic come from the OneGov page text. Palo Alto Networks and Tenable dates come from GSA's releases.

Verdicts: **verified**, **vendor** (a vendor's own statement), **third-party**, **design** (workbook recommendation), **general knowledge** (no primary source), **not verified**.

## Claims log

| # | Claim (short) | Where | Verdict | Source |
|---|---|---|---|---|
| 1 | Microsoft 365 GCC 99 authorizations, 52 names (MSO365MTA); Azure Commercial 89, 42 (F1209051525) | Authorizations | verified (counted) | sts-mkt |
| 2 | Okta 48, 25 (F1512167750, FR2131856836) | Authorizations | verified (counted) | sts-mkt |
| 3 | Zscaler Private Access 42, 21 (FR1719759604, FR2219763604); Internet Access 35, 19 (FR1720454205, FR2227062482) | Authorizations | verified (counted) | sts-mkt |
| 4 | CrowdStrike 37, 20 (FR1807853629A); SentinelOne 8, 4 (FR1919071020A); Trellix 4, 4 (FR1935245314A) | Authorizations | verified (counted) | sts-mkt |
| 5 | Splunk 29, 16 (F1607197917, FR2314156865); Elastic 9, 7 (FR2004446306, FR2523939103); Google 29, 14 (FR1805751477) | Authorizations | verified (counted) | sts-mkt |
| 6 | Palo Alto Networks 28, 17 (FR1913470600, FR2317253567); Wiz 8, 8 (FR2308034636A); Netskope 4, 4 (FR2105946715) | Authorizations | verified (counted) | sts-mkt |
| 7 | Tenable 19, 12 (FR1814276801); Qualys 19, 16 (F1508207205, FR2231052341) | Authorizations | verified (counted) | sts-mkt |
| 8 | RelativityOne 19, 15 (FR2004753002); Varonis 10, 5 (FR2421252636, FR2421252644); BeyondTrust 9, 8 (FR2231070252) | Authorizations | verified (counted) | sts-mkt |
| 9 | Proofpoint 9, 4 (FR1720461312, FR1819168894; Email Archive left out); Armis 7, 6 (FR2031936863); Tanium 5, 3 (FR2110342613) | Authorizations | verified (counted) | sts-mkt |
| 10 | Azure Commercial lists Sentinel; the Google offering lists Google SecOps | Authorizations | verified | sts-mkt |
| 11 | No offering found for Forcepoint, Dragos, Jamf, Semperis or Silverfort; Claroty in process (FR2323961436); Ping (FR2704736027) and Delinea (FR2704861246) in initial implementation | The suite | verified (text search) | sts-mkt |
| 12 | CISA lacks full EDR visibility; CDM "partially supports" EDR | Findings; Why a mix | verified | sts-gao |
| 13 | Free, limited-time G5 security and consultants; salespeople's advice; Microsoft's response | Findings; Why a mix | third-party | sts-propublica |
| 14 | CISA selected CrowdStrike as one of the major EDR platforms, 2021 | Findings | vendor | sts-cs2021 |
| 15 | CrowdStrike SIEM in a CISA-funded shared service; eligibility | Why a mix | vendor | sts-cs2026 |
| 16 | 28.6% of the 2024 market | Why a mix | vendor (IDC report not read) | sts-idc |
| 17 | GCC limits: enterprise IoT security; 90-day lag; per-feature Purview status | GCC limits | verified | sts-xdrgov, sts-mdigov, sts-purviewgcc |
| 18 | Sentinel supported only in the Defender portal after March 31, 2027 | GCC limits | verified | sts-sentinelportal; Book 12 Ch 05 agrees |
| 19 | Security Copilot FAQ makes no GCC statement | GCC limits | verified (absence on that page) | sts-copilot |
| 20 | M-26-14 replaced M-21-31 in May 2026 | How to choose | verified (carried from Book 12) | Book 12 Ch 01, 05 |
| 21 | OneGov dates; the Microsoft offer is still listed with "Dates vary", and no extension notice was found | Buying dates | verified | sts-onegov, sts-onegov-ms, sts-onegov-ten, sts-onegov-pan |
| 22 | Alternatives column; mixed-estate and concentration reasons | The suite; Why a mix | general knowledge | — |
| 23 | Strength table, selection steps, pilot measures | Choosing | design | Extends Book 12 Ch 08 |

## Left out

- A 2024 draft memo on Microsoft 365 E5 at a defense department: the source returned HTTP 403, and the environment is outside the workbook's scope (WD-155).
- Magic Quadrant placements: known only from vendors' own announcements.

## Overlap check against main (2026-12-15)

- Already covered: product categories (Book 14, Appendix B), cloud posture choice (Book 12, Chapter 08), SIEM and XDR (Book 12, Chapter 05), scanners (Book 12, Chapter 06), security service edge (Book 09, Chapter 05), privileged access (CyberArk evaluation), Purview (Book 20).
- New here: authorization counts, the suite-wide comparison, one selection rule across categories, and OneGov dates.
