# Verification — Appendix B, Applicability

Editor: W5. Source: the series page in place (old 00a, "Applicability and Scope"). All checks October 21, 2026.

## Claims log

| # | Claim (short) | Where | Verdict | Source |
|---|---|---|---|---|
| 1 | "Commercial cloud / GCC-Moderate (FedRAMP Moderate system boundary; underlying Azure commercial services carry FedRAMP High)" | Environment table | verified and made specific: M365 GCC is paired with Entra ID in commercial Azure; its Marketplace listing (MSO365MT) is FedRAMP Certified, Class C (Moderate); Azure holds a FedRAMP High P-ATO in the public cloud | Microsoft Learn, Cloud feature availability for US Government; FedRAMP Marketplace MSO365MT; Microsoft Learn, Configure Entra ID for FedRAMP High |
| 2 | M365 INR not available to GCC Moderate | Environment table | verified via settled book fact (Book 09 Ch 12), linked | Book 09 |
| 6 | Air-gapped: Entra, Intune, Arc unavailable; discipline still applies | Environment table | restated-as-design | — |
| 7 | 802.1X/NPS successor "not designed in the series" | Environment table | updated: Book 09 Ch 07 now covers it | Book 09 |
| 8 | Windows Server 2025 for the platform host; earlier versions for assessment | Platform | kept; added WS2012 ESU end and WS2016 end-of-support dates | Microsoft Learn, Arc licensing page |
| 9 | Windows 11 for Entra join and Autopilot | Platform | kept; added Windows 10 end of support Oct 14, 2025 | Microsoft Learn lifecycle |
| 10 | Entra ID P1 for dynamic groups, dynamic AUs, Conditional Access | Platform | verified and refined (AU administrators need P1; dynamic AU members need P1) | Microsoft Learn, Administrative units; Entra licensing |
| 11 | "Entra ID P2 or Entra ID Governance for PIM, Identity Protection risk policies, access reviews and Lifecycle Workflows" | Platform | corrected: PIM needs P2 or Governance; Identity Protection risk policies need P2; access reviews and Lifecycle Workflows need Governance (or Entra Suite); P2 alone doesn't include Lifecycle Workflows | Microsoft Learn, Entra licensing; ID Governance licensing fundamentals; What are lifecycle workflows |
| 12 | Intune licensing for every managed device user | Platform | restated-as-design (licensing assumption) | — |
| 13 | "Some Arc-enabled capabilities are billed per server" | Platform | corrected: the Arc control plane carries no extra cost; Azure services used on Arc servers are billed at their own rates | Microsoft Learn, Azure Arc overview, Pricing |
| 14 | Framework is a design, not a product; numbers illustrative | What it is | restated-as-design | — |
| 15 | AD DS not deprecated; remains in Windows Server 2025 | What it is | verified (WS2025 added a functional level) | Microsoft Learn, What's new in Windows Server 2025 |
| 16 | "Read this before Chapter 01" | Opening | corrected: the page is now Appendix B; read alongside Chapter 01 | — |
| 17 | Old chapter numbers (01, 02–03, 04–08, 07) | Throughout | corrected to new numbering (03, 10–11, 03–08, 07) | — |
| 18 | Microsoft Learn "Authoritative references" list | End | removed as a list; every entry footnoted | — |
| 19 | Review fix, Oct 21, 2026: new row "Non-Microsoft identity or cloud stack": the method transfers, the product mappings don't | The environment this book assumes | restated-as-design | Program position; no external claim, no note. Links Book 10 Ch10 for one alternative collaboration path. |

## Carry-forward ledger

| Source page § | Went to | Or why not carried |
|---|---|---|
| Title "Applicability and Scope" and bold subtitle | H1 "Appendix B — Applicability"; italic thesis; "In this appendix" callout | — |
| The environment this series assumes (four-row table) | "The environment this book assumes," same four rows, corrected | — |
| Platform assumptions | Same, corrected (claims 8–13) | — |
| What this series is, and isn't | "What this book is, and isn't"; data and encrypted DNS bullet added from Appendix A's old gap list | — |
| Authoritative references | Footnotes | List removed |
| Previous/Next links | "Continue the book" callout (Appendix A; no Next) | — |

## Additions, October 23, 2026 (federal framework crosswalk follow-up)

Every claim was checked against the primary source on October 23, 2026. Sources: research briefs on investment and acquisition, and on service, accessibility and records (program working files).

| # | Claim (short) | Where | Verdict | Source |
|---|---|---|---|---|
| 1 | Scope pointer: workforce identity, not public services or Login.gov | What this book is, and isn't | restated-as-design | B00 Ch02 |

## Corrections, October 23, 2026 (federal-sources inventory)

Found by the workbook-wide sweep of federal citations for the Federal Framework Crosswalk; each was checked against the primary source on October 23, 2026.

| # | Claim (short) | Where | Verdict | Source |
|---|---|---|---|---|
| 1 | Footnote: Azure holds a P-ATO at High | Notes | clarified as Microsoft's pre-2026 term | B10 Ch03 |

## Server standard, November 5, 2026

Tense only; dates carried from row 8. The standard itself is verified in Book 00's Chapter 01 log, rows S1 to S7.

## Re-check, December 10, 2026: the Microsoft 365 GCC package

| Claim | Where | Verdict | Source |
|---|---|---|---|
| Microsoft 365 GCC's FedRAMP package is MSO365MTA, FedRAMP Certified, Class D, certification date October 19, 2026, 99 authorizations; the Class C package MSO365MT is no longer listed | Every sentence and footnote that named MSO365MT at Class C | corrected | FedRAMP Marketplace `products.json`, `last_change` 2026-12-10T05:01:55Z (MSO365MTA record, `event_log` ending "Status changed from FedRAMP In Process to FedRAMP Certified" on 2026-10-19; no MSO365MT record); <https://www.fedramp.gov/marketplace/products/MSO365MT/> returns 404 and <https://www.fedramp.gov/marketplace/products/MSO365MTA/> returns 200; Microsoft Learn, "FedRAMP" (updated Nov 16, 2026): "Microsoft 365 U.S. Government (GCC and GCCH) have FedRAMP Class D Certifications" |
