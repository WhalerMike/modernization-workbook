# Verification — Chapter 05, ScubaGear and Microsoft's Zero Trust Assessment

Writer W3. All sources opened October 21, 2026. Microsoft Learn pages read with the Microsoft Learn MCP tools. ScubaGear docs and baselines read from GitHub at `v1.8.0` and `main`. Zero Trust Assessment release data read from the GitHub API; the 3.1.0 source tarball was downloaded to a scratch directory and its test definitions counted by attribute (`Pillar`, `RiskLevel`, `Service`, `TestId`, synopsis text). Nothing was executed against a tenant.

## Claims log

| # | Claim (short) | Where | Verdict | Source |
|---|---|---|---|---|
| 1 | ScubaGear = compliance with federal baseline; ZTA = maturity against Microsoft Zero Trust/SFI guidance | Opening; at a glance | verified | SCuBA/ScubaGear README; Learn ZTA overview |
| 2 | ZTA tests drawn from NIST, CISA, CIS, Microsoft internal baselines, customer insight; "hundreds" of items | At a glance; ZTA | verified | Learn ZTA overview |
| 3 | ScubaGear 1.8.0 May 7, 2026; 2.0.0 prerelease | At a glance | verified | PowerShell Gallery; GitHub releases API |
| 4 | ZTA 3.1.0 Oct 20, 2026 | At a glance | verified (new) | GitHub releases API; PowerShell Gallery (3.1.4-preview also listed) |
| 5 | ScubaGear products (incl. Power BI) | At a glance | verified | v1.8.0 README |
| 6 | ZTA scope: Entra, Intune, Azure, Exchange, SharePoint, Purview/AIP | At a glance | corrected | Learn get-started (connects to Graph, Azure, Exchange, SharePoint, AIP); source listed Entra, Intune, Azure, Purview only |
| 7 | ScubaGear: PowerShell queries M365 APIs, OPA/Rego, HTML/JSON/CSV | At a glance | verified | v1.8.0 README |
| 8 | ZTA output: HTML report + local export folder | At a glance | corrected | Learn get-started. Source said "HTML report + JSON, by pillar"; JSON not documented, so not claimed |
| 9 | Policy ID vs numeric TestId; SHALL/SHOULD vs High/Medium/Low | At a glance | verified | `aad.md`; ZTA 3.1.0 `TestId`/`RiskLevel` attributes (215 High, 129 Medium, 20 Low) |
| 10 | Both read-only | At a glance | verified, qualified | Learn get-started ("read-only"); ScubaGear reads settings. Qualified by role requirements (rows 13, 16) |
| 11 | ScubaGear runs in PowerShell 5, `Install-Module`, `Invoke-SCuBA` | ScubaGear | verified | v1.8.0 README |
| 12 | Default ProductNames aad, defender, exo, sharepoint, teams; powerplatform optional; `-M365Environment` commercial/gcc | ScubaGear | verified (new) | v1.8.0 `parameters.md` |
| 13 | Roles: Global Reader for most; Power Platform Administrator + license; Fabric Admin for Power BI; Graph read permissions consent | ScubaGear | verified (new) | `interactive.md` |
| 14 | CISA requires results from most recent tool version (manual reporting) | ScubaGear | verified | Implementation guidance |
| 15 | ZTA module `ZeroTrustAssessment`; open source; part of Zero Trust Workshop | ZTA | verified | Learn overview; Learn Zero Trust Workshop |
| 16 | PowerShell 7 (3.1.0 needs 7.6+); Global Admin for first consent; later runs Global Reader, Security Reader, Exchange Admin, SharePoint Admin vs "Global Reader" on same page | ZTA | verified (inconsistency recorded) | Learn get-started; 3.1.0 release notes |
| 17 | 21 Graph permissions; `Connect-ZtAssessment`, `Invoke-ZtAssessment`, report path; >24 h for large tenants | ZTA | verified | Learn get-started |
| 17a | Rechecked Dec 8, 2026: Learn's Nov 15, 2026 revision supersedes rows 16 and 17 (PowerShell 7.6+; consent administrator, not Global Administrator; Global Reader preferred; no Exchange Administrator; 34 Graph permissions; runtime varies, `-Timeout` default 24 hours). Text corrected, earlier wording kept as history | ZTA | verified | Learn get-started, permissions, run-assessment (updated Nov 15, 2026) |
| 18 | `-Environment` (default `Global` for GCC) in 3.1.0 | ZTA | verified (new) | 3.1.0 `Connect-ZtAssessment.ps1`. Learn doesn't document government clouds; GCC-on-commercial-endpoints stated as guidance to confirm |
| 19 | 3.1.0 has 364 tests: Identity 135, Network 70, SecOps 57, Devices 43; smaller Data, AI, Infrastructure | ZTA | verified (writer's count) | 3.1.0 test definitions (first `Pillar` value per file; some files carry combined values such as Data/AI) |
| 20 | Learn still describes Identity, Devices, Network, Data tabs | ZTA | verified | Learn get-started |
| 21 | SCuBA-only: EXO mail flow (forwarding, SPF, DKIM, DMARC, SMTP AUTH), Teams, SharePoint sharing, Power Platform/BI | Overlap table | verified | v1.8.0 baselines; 3.1.0 tests grep (no SPF, DKIM, forwarding, sharing or Power Platform tests; one DMARC mention inside an anti-phishing test) |
| 22 | Defender for Office 365 has "essentially no" ZTA counterpart | Overlap; inverse gap | corrected | 3.1.0 tests Safe Links, Safe Attachments, anti-phishing, anti-spam, Teams protection, ZAP (SecOps pillar) |
| 23 | ZTA-only: Intune, Azure networking/infrastructure, GSA, Purview, SecOps, AI agents | Overlap table | verified | 3.1.0 tests and release notes |
| 24 | Illustrative split 295 checks, 140 (~47%) / 155 (~53%) | "An older snapshot" callout | unverifiable; kept, labelled as an older snapshot for scale only (January 1, 2027) | Computed in the source from Microsoft's demo report; noted as predating 3.1.0 |
| 25 | Entra baseline "~30 policies at v1.8.0"; 5.5–5.7 and AI-agent policy | Caveats | corrected | v1.8.0 has 30; the additions are on `main` (2.0.0 line), not in v1.8.0 |
| 26 | 20 of 30 Entra policies mandatory; ZTA 135 identity tests | Caveats | verified | Required Configurations page; 3.1.0 tests |
| 27 | 22 of 50 mandatory M365 policies in EXO, Teams, SharePoint, Power Platform | Inverse gap | verified (computed: 10+4+4+4) | Required Configurations page |
| 28 | ZTA isn't a BOD 25-01 tool; directive names SCuBA assessment tools | Inverse gap | verified | BOD 25-01 page |
| 29 | Report and export folder are sensitive; share only with authorized staff; delete local folder | What this means | verified | Learn get-started (Caution) |
| 30 | Reconcile at control level (NIST 800-53 / FedRAMP Moderate) | What this means | restated-as-design | Program recommendation |
| 31 | GCC-Moderate tenant caps ZTMM Identity/Devices/Networks near Initial without agency analytics | — | removed | Internal boundary-model claim; not externally verifiable; boundary questions belong to Book 10 |

## Carry-forward ledger

Source: `docs/whitepapers/zta-scuba-relationship.md`.

| Source page § | Went to | Or why not carried |
|---|---|---|
| Problem, solution, ask box | Ch05 opening and §What this means | `fmp zta overlap` ask moved to Ch09 by reference |
| Executive summary | Ch05 opening; §Where they overlap | Overlap description updated for 3.1.0 (row 22) |
| Callout note (illustrative; output sensitive) | Ch05 ILLUSTRATIVE callout; §What this means | — |
| The two tools at a glance (table) | Ch05 §The two tools at a glance | Rows corrected (rows 6, 8) and versions added |
| Where they overlap (three-column table) | Ch05 §Where they overlap; diagram `ch05-two-tools-overlap` | Defender moved to shared |
| Illustrative split (295 checks) | Ch05 ILLUSTRATIVE callout | — |
| Two caveats | Ch05 numbered caveats | Counts corrected |
| What this means for your agency | Ch05 §What this means | GCC-Moderate maturity-cap caveat removed (row 31) |
| Producing your own figures (`fmp zta overlap`, `fmp zta remediate`) | Ch09 (referenced from the ILLUSTRATIVE callout) | Running and ingesting the tools is Chapter 09's subject; the operational guide that feeds Ch09 carries the `fmp zta` commands |

## Review round 1 (October 21, 2026)

| # | Claim (short) | Where | Verdict | Source |
|---|---|---|---|---|
| R1 | Reconciliation baseline: was "the FedRAMP Moderate baseline" | Where they overlap / reconcile | corrected | CISA ScubaGear v1.8.0 "Mappings": "limited to controls found within the FedRAMP High baseline", https://github.com/cisagov/ScubaGear/blob/v1.8.0/docs/misc/mappings.md (opened Oct 21, 2026); now agrees with Ch09 and Ch10 |

## Source watch, October 26, 2026

Re-checked after the weekly source watch (issue #160) reported a change in a cited source. Checked October 26, 2026; no personal data sent to any site.

| Finding | Change |
|---|---|
| ScubaGear 2.0.0 is current; its release notes list BOD 25-01-relevant changes ahead of CISA's Required Configurations page | table row, "That matters now" sentence and `c05-scubagear-gallery` updated |

## Re-base on ScubaGear 2.0.0, October 26, 2026

Follows the source watch above (issue #160). Sources: ScubaGear tag `v2.0.0` (baselines, docs and `mappings/scuba-baseline-policy-migrations.csv`, raw files from GitHub), the v2.0.0 release notes (`gh release view v2.0.0 --repo cisagov/ScubaGear`), the same files at tag `v1.8.0` for comparison, and CISA's BOD 25-01 Required Configurations page, all read October 26, 2026. Policy counts are distinct `#### MS.<PRODUCT>.n.mvN` headings; indicator counts are policies whose entry carries the "BOD 25-01 Requirement" badge. No personal data was sent to any site; downloads used a generic User-Agent.

| # | Claim (short) | Where | Verdict | Source |
|---|---|---|---|---|
| 1 | Scope: Security Suite replaced Defender in 2.0.0 | Comparison table | verified | v2.0.0 README |
| 2 | Default products aad, securitysuite, exo, sharepoint, teams; Power Platform and Power BI by `-ProductNames` | ScubaGear | verified (Power BI added) | v2.0.0 parameters.md |
| 3 | `-M365Environment` required for interactive GCC; not required with service principal (auto-detected) | ScubaGear | corrected (1.8.0 text said otherwise) | v2.0.0 parameters.md; v2.0.0 release notes |
| 4 | Entra baseline 34 policies at 2.0.0; 20 on CISA's list; 22 marked required | Two caveats | verified | v2.0.0 `aad.md`; Required Configurations page |
| 5 | 22 of 50 listed mandatory policies in EXO, Teams, SharePoint, Power Platform; 26 of 56 marked in 2.0.0 | Two caveats | verified (writer's count) | Required Configurations page; v2.0.0 baselines |
| 6 | Interactive permissions and mappings unchanged in substance at 2.0.0 (Security Suite row replaces Defender; Power BI row added) | Footnotes | verified | v1.8.0 vs v2.0.0 interactive.md and mappings.md diff |

## Moderate-civilian sweep, October 29, 2026

The workbook targets FedRAMP Moderate civilian agencies. Framing that read as High-only was checked.

| # | Claim (short) | Where | Verdict | Source |
|---|---|---|---|---|
| 1 | CISA's SCuBA mapping is limited to FedRAMP High baseline controls; added: the High baseline contains every Moderate control, so the mapping serves a Moderate system too | Mapping sentence | fact unchanged; added sentence is inference (NIST SP 800-53B baselines are cumulative) | ScubaGear v2.0.0 mappings.md; NIST SP 800-53B |

## Decision of Nov 8, 2026

| Before | After | Check |
|---|---|---|
| Link text "Vol VII Book 02 of the Federal Compliance series" | Link text is Book 15 Chapter 08's title; the old label stays in brackets | Decision of Nov 8, 2026; title read from b15-day2-operations/08-control-automation-m365-and-azure.md |

## Required Configurations update, checked December 16, 2026

CISA updated the BOD 25-01 Required Configurations page on December 11, 2026: 56 Microsoft 365 policies, the same IDs ScubaGear 2.0.0 marks as required. The full check is in the [Book 11, Chapter 04 log](04-scuba-and-bod-25-01.md).

Updated: 22 of 34 Entra ID policies on CISA's list (was 20); 26 of 56 mandatory Microsoft 365 policies in Exchange Online, Teams, SharePoint and Power Platform (was 22 of 50; 10+4+8+4); the tool and the list now agree.
