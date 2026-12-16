# Verification — Guide: Microsoft Sentinel

New guide, first pass of 2026-12-16, written on the editor's instruction to make Microsoft Sentinel its own topic after Security Tool Selection. It puts Book 12's design in order as eight gates.

## Search before writing

Searched `origin/main` at 9491ff955 on 2026-12-16 by topic and key terms (`Sentinel`, `Log Analytics`, `analytics rule`, `RetentionInDays`, `commitment tier`, `data lake`, `Defender portal`, `March 31, 2027`, `Repositories`) across the books, guides, compliance volumes, developer workbooks, training, `examples/`, `presentations/` and `data/`.

- **No Sentinel guide, workbook, kit or training path existed.**
- **Existing content, linked and not repeated:** Book 12, Chapters 01, 03, 04, 05, 10, 11 and 12 and Appendix B; the Defender XDR, Security Tool Selection and Daily Checks Dashboard guides.
- **New here:** the source register, the volume-drop query, the rule comparison, the cost gate, and the move to the Defender portal with its automation check.
- **Conflict found and decided.** `docs/compliance/Vol_III_Book_06_SIEM_XDR_Detection.md` disagreed with Book 12 on the forwarder agent and on 90-day searchable retention. The editor decided on 2026-12-16 that Book 12 wins. Vol III now carries correction notes, and none of its text was removed. Its notes also cover five points that Book 12 had already corrected: the Defender table names, the threat intelligence table, `MfaDetail`, the SQL audit path and the FedRAMP 20x claim.

## Claims log

Sources are the guide's footnotes.

| # | Claim (short) | Where | Verdict | Source | Checked |
|---|---|---|---|---|---|
| 1 | Azure portal support for Sentinel ends March 31, 2027 | G7 | verified | sen-portal | Dec 16, 2026 |
| 2 | GA features are in GCC in the Defender portal; preview features are commercial only | GCC table | verified | sen-feat | Dec 16, 2026 |
| 3 | GCC Moderate: one hunting query can't reference both Sentinel and Defender tables | GCC table, G5 | verified | sen-gccm | Dec 16, 2026 |
| 4 | A Sentinel rule over streamed Defender tables avoids that limit | GCC table, G5 | inference, marked | none | Dec 16, 2026 |
| 5 | Data lake regions are listed; GCC isn't mentioned | GCC table | verified (as an absence) | sen-geo | Dec 16, 2026 |
| 6 | Log Analytics agent retired Aug 31, 2024; uploads can stop after Mar 2, 2026 | G3, Vol III | verified | sen-ama | Dec 16, 2026 |
| 7 | Free data sources, including `SentinelHealth` | G3 | verified | sen-bill | Dec 16, 2026 |
| 8 | Health monitoring setting and functions | G3, G8 | verified, not run | sen-health, sen-rulehealth | Dec 16, 2026 |
| 9 | `Update-AzOperationalInsightsTable` sets retention; `Set-AzOperationalInsightsTable` isn't in the reference | G4, Vol III | verified | sen-table | Dec 16, 2026 |
| 10 | Shortened total retention waits 30 days before removal | G4 | verified | sen-ret | Dec 16, 2026 |
| 11 | Rules can't run on lake-only data | G4 | verified | sen-lake | Dec 16, 2026 |
| 12 | Lake onboarding attaches connected workspaces in the region; offboarding needs a support request | G4 | verified | sen-lakeonb | Dec 16, 2026 |
| 13 | Custom detections are the best way to create new rules | G5 | verified | sen-export-rules | Dec 16, 2026 |
| 14 | Repositories: preview; Owner needed; deletion isn't carried over | G5 | verified | sen-feat, sen-repo, sen-repo-del | Dec 16, 2026 |
| 15 | Bicep rule properties | G5 | verified against the reference, not compiled | sen-whatif | Dec 16, 2026 |
| 16 | Alerts from rules without incident creation aren't visible in the Defender portal | G5 | verified | sen-move | Dec 16, 2026 |
| 17 | 90 days of retention included; commitment tiers from 100 GB a day | G6 | verified | sen-bill | Dec 16, 2026 |
| 18 | Incident provider, `Description`, 10-minute automation delay, `providerIncidentUrl`, Fusion, customer-managed keys, private queries, `IdentityInfo` | G7 | verified | sen-move | Dec 16, 2026 |
| 19 | Primary workspace behavior | G7 | verified | sen-multi | Dec 16, 2026 |
| 20 | Onboarding roles; offboarding disconnects the Defender XDR connector | G7 | verified | sen-onb | Dec 16, 2026 |
| 21 | Option to retain Sentinel incident creation behavior | G7 | verified | sen-group | Dec 16, 2026 |
| 9a | A table object's name property is `Name` in Learn's API reference and the module's source; one printed example on Learn shows `TableName`. The G4 check had used `TableName` alone and now accepts either | G4 | corrected | PSTable class (Learn .NET reference; Azure/azure-powershell) | Dec 16, 2026 |
| 22 | Retention check, rule comparison and automation check | G4, G5, G7 | logic run on made-up responses in PowerShell 7.6; no tenant | Local run | Dec 16, 2026 |
| 23 | M-26-14 dates and the six-month, one-year floor | Where agencies are, G2 | carried | Book 00, Chapter 01; Book 12, Chapters 01 and 12 | Dec 16, 2026 |
| 24 | Control and KSI pairings | Each gate | carried | Book 13, Appendix A; AU-4 has no row there, so no KSI is claimed | Dec 16, 2026 |

## What the guide adds (program design, not a vendor or federal claim)

- The eight gates, their order and their pass conditions.
- The source register's columns and example values.
- The 50 percent volume-drop mark, the check frequencies and the order of cost cuts.
- The rule-type table for GCC Moderate.
