# Verification — Guide: Security Tool Selection

New guide, first pass of 2026-12-15, written on the editor's instruction to build out the evaluation *Microsoft's Security Suite or Specialist Tools* as a whole topic. It turns that evaluation's six-step rule into eight gates.

## Search before writing

Searched `origin/main` at 03223536d on 2026-12-15 by topic and key terms (`Sentinel`, `Splunk`, `CrowdStrike`, `SIEM`, `owned-tool-first`, `specialist`, `side-by-side`, `passive mode`, `MEGABYTE`, `software license`) across the books, guides, developer workbooks, training, evaluations, `examples/`, `presentations/` and `data/`.

- **No guide, workbook, kit or training path for choosing a security tool existed.**
- **Existing content, linked and not repeated:** the evaluation (market evidence and the six-step rule); Book 12, Chapter 08 (owned-tool-first rule); Book 14, Appendix B (product questionnaire and FedRAMP scope rule); Book 12, Chapters 02, 10 and 12 (evidence contract, responsibility matrix, metrics); the Defender XDR and Information Protection guides (the builds).
- **New here:** the requirement, gap and selection records, the pilot method, passive-mode and side-by-side steps, transition, retirement, and the license inventory law. The MEGABYTE Act appeared nowhere in the books.
- **No conflicting fact was found.**

## Claims log

| # | Claim (short) | Where | Verdict | Source | Checked |
|---|---|---|---|---|---|
| 1 | MEGABYTE Act: OMB directive requiring a comprehensive license inventory, tracking, and usage analysis "to make cost-effective decisions" | G1 | verified | Public Law 114-210, section 2(b), <https://www.govinfo.gov/content/pkg/PLAW-114publ210/html/PLAW-114publ210.htm> | Dec 15, 2026 |
| 2 | `LicenseAssignment.Read.All` is the least-privileged permission for `Get-MgSubscribedSku` | Prerequisites, G1 | verified | sts-sku | Dec 15, 2026 |
| 3 | `consumedUnits`, `prepaidUnits.enabled`, `capabilityStatus`; `provisioningStatus` `Success` means fully provisioned | G1 | verified | sts-sku, sts-plan; licenseUnitsDetail resource type | Dec 15, 2026 |
| 4 | Marketplace JSON fields, and the two Splunk Cloud rows shown | G3 | verified by running it | sts-mkt | Dec 15, 2026 |
| 5 | Avoid duplicate functions; mutual exclusions | G5 | verified | sts-sxs | Dec 15, 2026 |
| 6 | Passive mode needs Defender for Endpoint onboarding; not automatic on Windows Server; set `ForceDefenderPassiveMode` before onboarding | G5 | verified | sts-avcompat | Dec 15, 2026 |
| 7 | With tamper protection, active to passive is blocked even with the registry value set | G7, dangers | verified | sts-avcompat | Dec 15, 2026 |
| 8 | `AMRunningMode` reads Normal, Passive or EDR Block Mode; another page says "Passive mode" | G5, G8, couldn't verify | verified, sources differ | sts-avcompat, sts-phase3 | Dec 15, 2026 |
| 9 | EDR in block mode needs Plan 2; real-time protection, network protection, ASR rules and indicators don't work in passive mode | G5 | verified | sts-block | Dec 15, 2026 |
| 10 | Sentinel side by side: Method 1 recommended; sending logs to both pays for ingestion twice | G5 | verified | sts-sbs | Dec 15, 2026 |
| 11 | SIEM migration experience: GA in Azure commercial; Splunk and QRadar; requires Security Copilot | GCC table | verified | sts-sent-feat, sts-siem-mig | Dec 15, 2026 |
| 12 | Sentinel GA features are available in GCC in the Defender portal; preview features commercial only | GCC table | verified | sts-sent-feat | Dec 15, 2026 |
| 13 | Security Copilot FAQ doesn't mention government clouds | GCC table, couldn't verify | verified (as an absence) | sts-copilot | Dec 15, 2026 |
| 14 | Don't migrate every Splunk detection blindly; review rules with no alerts for 6 to 12 months | G7 | verified | sts-splunk | Dec 15, 2026 |
| 15 | Billable volume query | G5 | verified, not run | sts-usage | Dec 15, 2026 |
| 16 | Order of a move to Defender for Endpoint | G7 | verified | sts-switch | Dec 15, 2026 |
| 17 | Staged email migration exists | G5 | verified | sts-mdo | Dec 15, 2026 |
| 18 | `DeviceTvmSoftwareInventory` columns | G8 | verified, not run | sts-tvm | Dec 15, 2026 |
| 19 | Coverage comparison output | G5 | verified by running it on made-up names | Run in PowerShell 7.6 | Dec 15, 2026 |
| 20 | Controls and KSI pairings | Each gate | carried | Book 13, Appendix A; SA-4 from NIST SP 800-53 Rev. 5 (no row there, no KSI claimed) | Dec 15, 2026 |

## What the guide adds (program design, not a vendor or federal claim)

- The eight gates, their order and their pass conditions.
- The 30-day minimum pilot, the example pass marks, and choosing on requirements before cost.
- The side-by-side methods for data protection, vulnerability, cloud posture and privileged access tools.
- The four outcomes and the three record templates.
