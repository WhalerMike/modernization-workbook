# Verification — Building Security Tool Selection (developer workbook, Chapters 01 to 09)

First pass of 2026-12-15, phase 2 of the Security Tool Selection topic. Facts carried from the guide rely on its log (`docs/books/guides/_verification/security-tool-selection-implementation.md`) and are marked "carried".

## Search before writing

Searched `origin/main` on 2026-12-15 for existing kits that compare security tools (`subscribedSku`, FedRAMP Marketplace, pilot, coverage comparison, decision record, tool overlap) across `examples/`, the developer workbooks and `scripts/`.

| Exists | Where | How this workbook uses it |
|---|---|---|
| The product inventory questionnaire and scope rule | Book 14, Appendix B | The register's source; Chapter 03 links the scope rule |
| The owned-tool-first rule | Book 12, Chapter 08 | Linked from the guide; the kit tests the owned tool with the others |
| A Defender configuration kit with hunting queries | `examples/defender-xdr` | Not repeated: that kit checks how Defender is configured, this one compares tools before and after a choice |
| Hashed, chained evidence with controls and KSIs | `examples/information-protection`, `examples/defender-xdr` | The same record shape and go/no-go, adapted for this kit |
| An application retirement kit | `examples/app-retirement` | Not repeated: it covers business applications; Chapter 07 covers a security agent's leftovers |

No existing kit compares two security tools. No conflict found with the guide, Book 12 or Book 14 on any fact this workbook uses.

## Claims log

| # | Claim (short) | Chapter | Verdict | Source | Checked |
|---|---|---|---|---|---|
| 1 | Listing `subscribedSkus`: `LicenseAssignment.Read.All` is least privileged, delegated and application | 01, 09 | verified | List subscribedSkus | Dec 15, 2026 |
| 2 | Service plan names and IDs for ten functions, GCC and commercial | 01 | verified | Product names and service plan identifiers for licensing | Dec 15, 2026 |
| 3 | `Success` means provisioned | 01 | carried | servicePlanInfo resource type | Dec 15, 2026 |
| 4 | GCC uses the Graph global service | 01, 04, 07, 08, 09 | carried | `examples/defender-xdr`; Connect-MgGraph | Dec 15, 2026 |
| 5 | Marketplace fields, statuses, 836 products; Microsoft 365 GCC and Azure Commercial Cloud listed as Class D | 03, 08 | verified | FedRAMP Marketplace product data | Dec 15, 2026 |
| 6 | `DeviceInfo` columns `DeviceName`, `OnboardingStatus`, `Timestamp` | 04 | verified | DeviceInfo table | Dec 15, 2026 |
| 7 | `runHuntingQuery`: POST, `ThreatHunting.Read.All`, 30-day default, results in `results` | 04, 07 | verified | security: runHuntingQuery | Dec 15, 2026 |
| 8 | `AMRunningMode`; two products on one device; what passive mode turns off | 05 | carried | Defender Antivirus compatibility; side by side; EDR in block mode | Dec 15, 2026 |
| 9 | `DeviceTvmSoftwareInventory` columns | 07 | carried | DeviceTvmSoftwareInventory | Dec 15, 2026 |
| 10 | Order of a move to Defender for Endpoint; reviewing rules with no alerts in 6 to 12 months | 07 | carried | Migrate to Defender for Endpoint; Migrate Splunk detection rules | Dec 15, 2026 |
| 11 | `Connect-MgGraph` with `-ClientId`, `-TenantId`, `-CertificateThumbprint` | 09 | verified | Connect-MgGraph | Dec 15, 2026 |

## What the workbook adds (program design, not a Learn claim)

- The register, requirement, plan, gap, decision, change, retirement and trigger file formats.
- The default of seven days before a device counts as stale, and 180 days' warning before a notice date.
- The mapping of service plans to ten security functions.
- The hash that ties the pilot plan to the signed requirement record.
- The list of triggers, and the rule that a trigger fails until a record handles it.

## Not verified

- Nothing was run in a tenant. The live snapshot, both hunting queries and app-only sign-in are written from Learn.
- The `OnboardingStatus` value `Onboarded` used in Chapter 04's query isn't listed in the column's description on Learn. Check it in the tenant.
