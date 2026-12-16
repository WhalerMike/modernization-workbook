# Verification — Learning path: Microsoft Sentinel

Files: `docs/training/microsoft-sentinel/index.md` and its five modules.
Verified: 2026-12-16, phase 3 of the Microsoft Sentinel topic.

- **No new facts.** Every fact is carried by link from the Microsoft Sentinel guide, the developer workbook or Book 12, whose verification logs hold the sources.
- **Knowledge checks.** Each answer links the section that teaches it, and was checked against that section's text.
- **Lab 1** in every module links the developer workbook's chapter labs, which were run as printed on the kit's fixtures (`data/kit-captures/sen/`).
- **Lab 2** uses the guide's Validate commands, sent through `Invoke-AzOperationalInsightsQuery` where the guide gives only the query. Every step reads. None was run by the authors in a tenant, and the pages say so.
- **Object properties** used in the Lab 2s were read in the source of the Azure PowerShell module on 2026-12-16: a table's `Name`, `Plan`, `RetentionInDays` and `TotalRetentionInDays`, and a workspace's `CustomerId`. Learn's API reference also gives `Name`, but one printed example on Learn shows `TableName`. The guide's G4 check had used `TableName` alone; it now accepts either.
- **Times** are planning figures, not measurements.
- **Search before writing.** No learning path on Microsoft Sentinel existed on `origin/main` on 2026-12-16. The Defender XDR path teaches Defender's own incidents and detections, the Daily Checks Dashboard path teaches the SOC's daily screen, and the Security Tool Selection path teaches how to choose a SIEM. They are linked or left as they are, not repeated.
