# Verification — Building Microsoft Sentinel (developer workbook, Chapters 01 to 09)

First pass of 2026-12-16, phase 2 of the Microsoft Sentinel topic. Facts carried from the guide rely on its log (`docs/books/guides/_verification/sentinel-implementation.md`) and are marked "carried".

## Search before writing

Searched `origin/main` on 2026-12-16 for existing Sentinel checks (`SecurityInsights`, `OperationalInsights`, freshness, retention, analytics rule, source register, `FMP-DET-`) across `examples/`, the books, the developer workbooks and `scripts/`.

| Exists | Where | How this workbook uses it |
|---|---|---|
| The freshness query, the rule library, retention tiers and the rule lifecycle | Book 12, Chapters 05, 11, 12 and Appendix B | Linked; four sample rules (01, 11, 15 and 38) copy Book 12's queries |
| The daily screen of security checks | `examples/daily-checks-workbook` | Not repeated: that one is for the SOC each day, this one is the monthly comparison with the register |
| One application credential rule | `examples/third_party/sentinel-app-credential-rule`; Non-Person Identity, Chapter 10 | Not repeated |
| A Defender configuration kit | `examples/defender-xdr` | Not repeated: it doesn't read a Sentinel workspace |
| Hashed, chained evidence with controls and KSIs | `examples/information-protection`, `examples/security-tool-selection` | The same record shape and go/no-go, adapted for this kit |

No existing kit compares a Sentinel workspace with a source register. No conflict found with the guide or Book 12 on any fact this workbook uses.

## Claims log

| # | Claim (short) | Chapter | Verdict | Source | Checked |
|---|---|---|---|---|---|
| 1 | Microsoft Sentinel Reader covers the kit's eight reads and its queries | 01, 09 | verified against the role's listed actions; not run | Azure built-in roles for Security | Dec 16, 2026 |
| 2 | Shapes and API versions of the eight Azure Resource Manager reads | 01, 04, 05, 07 | verified | The Learn page named for each read in `config/calls.json` | Dec 16, 2026 |
| 3 | The daily cap stops billable collection for the rest of a 24-hour period, and isn't meant for saving money | 01, 06 | verified | Set daily cap on Log Analytics workspace | Dec 16, 2026 |
| 4 | Six months searchable, one year retrievable; ten baseline activities | 02 | carried | Book 12, Chapters 01 and 12 | Dec 16, 2026 |
| 5 | `Usage` columns; billable volume query | 03, 06 | verified | Azure Monitor Logs reference; Manage and monitor costs | Dec 16, 2026 |
| 6 | Shortened total retention: data removed after 30 days | 04 | carried | Manage data retention in a Log Analytics workspace | Dec 16, 2026 |
| 7 | Data export: `enable`, about 30 minutes to start, immutable storage | 04 | verified | Log Analytics data export rules | Dec 16, 2026 |
| 8 | `loadJsonContent`, 131,072 characters | 05 | verified | File functions for Bicep | Dec 16, 2026 |
| 9 | `Remove-AzSentinelAlertRule -RuleId` | 05 | verified | Remove-AzSentinelAlertRule | Dec 16, 2026 |
| 10 | Sentinel turns off a failing rule and prefixes its name *AUTO DISABLED* | 05 | carried | Book 12, Chapter 11 | Dec 16, 2026 |
| 11 | Azure portal support ends March 31, 2027 | 07 | carried | Microsoft Sentinel in the Microsoft Defender portal | Dec 16, 2026 |
| 12 | Incident provider always *Microsoft XDR*, provider condition removed, up to 10 minutes' automation delay, private-only queries | 07 | verified | Transition your Microsoft Sentinel environment to the Defender portal | Dec 16, 2026 |
| 13 | `_SentinelHealth()` uses *Analytics Rule*, `_SentinelAudit()` *Analytic Rule*; caller in `ExtendedProperties.CallerName` | 08 | verified (Learn's own samples differ this way) | Monitor the health and audit the integrity of analytics rules | Dec 16, 2026 |
| 14 | `Connect-AzAccount -ServicePrincipal` with a certificate thumbprint | 09 | verified | Connect-AzAccount | Dec 16, 2026 |

## What the workbook adds (program design, not a Learn claim)

- The register's `Activities` and `Evidence` columns, and the file formats for explanations, access, silence tests, rule tests, cuts, changes and the move.
- The 50 percent volume drop, and one year as the life of a test. The floors of 183 and 366 days are Book 12, Chapter 12's count, carried.
- The rule file format, and the version made from a hash of a rule's settings.
- Counting gigabytes rather than dollars.
- The list of what counts as a change, and the rule that a change fails until a record names it.

## Not verified

- Nothing was run in a tenant. The live snapshot, both sign-ins and every Lab 2 step are written from Learn.
- No KQL query was run, and `deploy/rules.bicep` wasn't compiled. Rules 19, 21, 22 and 23 were written for this kit or the guide from Learn's table reference.
- The `BA` check shows that a rule reads a source. It doesn't show that the rule detects the activity.
- The storage account's immutability policy isn't read.
