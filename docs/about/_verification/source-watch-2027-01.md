# Source watch review, January 2, 2027

Covers the seven open source watch reports: November 16, 23 and 30, and December 7, 14, 21 and 28, 2026.

## How it was done

- The full list of changed, moved and gone sources was rebuilt from the eleven saved states on the `source-watch-state` branch, because the issues show only part of each report.
- For Microsoft Learn pages built from Microsoft's public repositories (Entra, Graph, Windows Server, Azure, SQL, support articles and a few more), the source text on October 21, 2026 was compared with the text on January 2, 2027. 768 cited addresses had changed. Every direct quote that cited one of them was tested: 2,026 quotes, of which 36 no longer matched. Most of the 36 were page titles. Lines about status, retirement, dates and government clouds were read one by one.
- FedRAMP's rules were compared file to file, from the version of November 2 to CR26.v33 of December 3, 2026.

## What changed in the workbook

| Source change | Correction |
|---|---|
| Lifecycle Workflows: new time-based workflows have no automatic three-day catch-up; existing ones keep it. The trigger now takes exact days or ranges, 0 to 365 days | Books 02 and 03, the three HR guides, three chapters of the HR workbook, its training module and the kit's settings note |
| Microsoft-provided SMS and voice authentication is retired February 1, 2027 (July 1, 2027 for Global Administrators and external users) | Book 02, Chapter 10 |
| `memberOf` preview ended; MemberOf Next is in preview | Books 02, 06 and 19, and the attribute-driven migration guide |
| Azure Migrate renamed Azure Catalyst (November 2026) | Books 02 and 06 |
| Guest lifecycle policies generally available (November 2026) | Book 04, Chapter 09 |
| Cloud firewall for Global Secure Access clients generally available on Windows, iOS and Android | Book 09, the Global Secure Access guide and its workbook |
| HTTP DDoS ruleset no longer labeled preview; DDoS Protection for StandardV2 NAT gateway in preview | Book 10, the Azure security guide, workbook and training |
| Copilot Studio gives new agents an identity automatically | Book 17, Chapters 04 and 05 |
| Purview data governance retired (maintenance mode through November 12, 2027) | Book 14, Chapter 08 (Books 02 and 06 already said so) |
| SMBv1 can't be installed on Windows Server 2028 Preview | Book 02, Chapter 03 |
| FedRAMP CR26.v33: KSI-CNA-EIS and KSI-MLA-EVC are required for Class C | Book 05, Chapter 10; version in Book 10, Chapter 03 |
| FedRAMP rules in effect since January 1, 2027 | Tense in Books 00, 01, 05, 10, 12 and 14 |
| FedRAMP's 20x indicator pages removed; one reference page has all 46 | Every footnote that cited them, and the Source Register |
| CISA's SASE guide file gone; PowerShell source files for Exchange no longer public | Footnotes point to CISA's page and to Microsoft Learn |

## Not changed, and why

- **CyberArk (40 addresses):** docs.cyberark.com has answered every automated check with an error since the first one, so the watcher can't tell whether a page is there. Open them by hand.
- **MSO365MT:** the workbook already records that FedRAMP no longer lists it.
- **Redirects:** about 120 addresses redirect to a new one and still open the right page.
- **The Global Secure Access kit** still records the cloud firewall for clients as preview, as read on November 11, 2026. Its rule holds, because Learn doesn't state GCC availability.
- **Recorded decks** that mention the three-day catch-up, the preview cloud firewall or Azure Migrate: the slide sources and recordings are unchanged. They are in the attribute-driven migration, Book 03, Book 06 and Global Secure Access series.

## Not compared

- 595 cited Learn pages that changed are built from private repositories (Defender, Purview, Intune, Microsoft 365, Windows and others), so their text couldn't be compared. Only the excerpts in the issues were read.
- 391 sources outside Learn changed (AWS, Venafi, SailPoint, Google Cloud, Cisco, CISA, NIST and others). Only the excerpts in the issues were read.
