# Verification — Chapter 01, The HR-to-Entra Middleware

New material; it replaces no workbook page. Code: `examples/hcm-entra`, extended in this change with a provenance manifest (`provenance.json`) in both clients, three new tests per language and a shared fixture hash (`tests/fixtures/expected_provenance_sha256.txt`). Test results on October 30, 2026: pytest 48 passed (Python 3.14.3); Pester 5.5.0 41 passed (PowerShell 7). A dry run of both clients on the sample extract gave the same counts (9 ready, 9 quarantined, 1 superseded), the same batch hash (`ab8f211e…`) and the same provenance batches and file hashes.

Microsoft Learn pages opened on October 30, 2026 through the Microsoft Learn MCP tools: Perform bulkUpload; API-driven inbound provisioning concepts; Troubleshoot inbound provisioning API issues; Microsoft Entra ID Governance licensing fundamentals; Microsoft Entra feature availability; List provisioningObjectSummary; Microsoft Graph national cloud deployments; Microsoft Graph throttling guidance.

## Claims log

| # | Claim (short) | Where | Verdict | Source |
|---|---|---|---|---|
| 1 | `/bulkUpload` is asynchronous: `202 Accepted` means staged; `Location` points at the provisioning logs | Where the middleware sits | verified | Learn, Perform bulkUpload (Response table) |
| 2 | Up to 50 operations per request | Order, batch and hold; Verified facts | verified | Learn, Perform bulkUpload |
| 3 | Send the complete record every time; clear attribute values is preview and can clear on null, empty or omitted | Send the complete record | verified | Learn, inbound provisioning concepts, items 5–6 |
| 4 | 40 calls within any 5-second window | Pace, retry and stop | verified | Learn, concepts item 7.1; troubleshooting page |
| 5 | API reference says 40 requests per second | Pace, retry and stop; Verified facts | verified (pages conflict; code uses the stricter) | Learn, Perform bulkUpload, opening paragraph |
| 6 | 2,000 calls / 24 h with P1 or P2; 6,000 with ID Governance | Order, batch and hold | verified | Learn, concepts item 7.2 |
| 7 | 100,000 and 300,000 records a day | Order, batch and hold | verified | Learn, licensing fundamentals, API-driven provisioning |
| 8 | Bucket-full `500` during initial or full loads; ingestion queue per job | Pace, retry and stop | verified | Learn, troubleshooting page, "Bucket full 500" |
| 9 | Don't retry bucket-full in a loop | Pace, retry and stop | restated-as-design (labeled) | — |
| 10 | On 429 wait `Retry-After`; back off exponentially without it | Pace, retry and stop | verified | Learn, throttling guidance |
| 11 | Least privilege: application `SynchronizationData-User.Upload.OwnedBy`; delegated `SynchronizationData-User.Upload` with User Administrator | Lab 2; Verified facts | verified | Learn, Perform bulkUpload, Permissions and note |
| 12 | API-driven inbound provisioning available in GCC (worldwide service) | Verified facts | verified | Learn, national cloud deployments |
| 13 | Provisioning logs: `AuditLog.Read.All` and `Directory.Read.All`; roles; available on the worldwide service GCC uses | Verified facts | verified | Learn, List provisioningObjectSummary |
| 14 | Concepts page names `ProvisioningLog.Read.All` for API clients | Verified facts | verified (conflicts with #13; chapter says to test the narrower one first) | Learn, concepts item 2 |
| 15 | Worldwide and GCC Graph host and token authority | Verified facts | verified | Learn, national cloud deployments |
| 16 | Feature needs Entra ID P1, P2 or ID Governance | Lab 2 | verified | Learn, concepts, license requirements |
| 17 | Refuse-by-default for new validation rules | Validate and fail closed | restated-as-design (labeled) | — |
| 18 | Provenance pattern from Book 13, Chapter 04 | Provenance manifest | workbook cross-reference | Book 13, Chapter 04 |
| 19 | Lifecycle rules, quarantine contract, pause switch | throughout | workbook cross-reference | Book 03, Chapters 05–06, Appendices A–B |
| 20 | Lab steps and outputs (exit codes, counts, hashes) | Lab 1 | verified by running the code | local run, October 30, 2026 |

## Carry-forward ledger

| Source | Went to | Or why not carried |
|---|---|---|
| `examples/hcm-entra/README.md` (what it does, mapping, rules, run, test, limits) | The code; Validate and fail closed; Order, batch and hold; Pace, retry and stop | The attribute map table stays in the README; the chapter links it rather than copying it |
| README "Known limits: doesn't write provenance" | The provenance manifest (new) | Limit narrowed: the README now says the client writes `provenance.json` but doesn't ship it to an evidence store |
| Research page `hcm-entra-implementation.md` | Linked from Goal and audience | Its product background (the HR system) is out of scope for a developer chapter |

## Rework, October 30, 2026: start from Microsoft's CSV2SCIM sample

The owner asked that Microsoft migration material use as much Microsoft Learn content as possible, and that Microsoft's own sample be assessed as a replacement for the example. Learn's tutorial "API-driven inbound provisioning with PowerShell script" (read October 30, 2026) documents CSV2SCIM. The sample was copied unmodified from AzureAD/entra-id-inbound-provisioning at commit `f2e8c59f0af497b066c3484fc36a4197c2b37711` (March 2, 2026; MIT) into `examples/third_party/csv2scim`, with `snapshot.json` (hashes) and `SNAPSHOT.md`; `scripts/tests/test_third_party_snapshots.py` checks the hashes, and the `csv2scim-commits` feed watches upstream. Before running it, its payload-generation path was read: `Import-Csv | ConvertTo-ScimBulkPayload`, no sign-in and no network. It was then run offline on this book's fixture.

Assessment: it can't replace the example for a federal deployment (gaps below), so the chapter starts from it and keeps the example only for the gaps.

| # | Claim (short) | Where | Verdict | Source |
|---|---|---|---|---|
| 21 | CSV2SCIM modes: validate mapping, generate payload, send, UpdateSchema, GetPreviousCycleLogs; 50 operations per request; mapping values are column names or script blocks | Start with Microsoft's sample | verified | Learn tutorial (Appendix and sections); pinned script |
| 22 | The mapping is CSV to SCIM only; app mappings stay in the provisioning app | What it does | verified | Learn tutorial, note in Appendix |
| 23 | Provided "as-is" for implementation reference; questions and enhancements through GitHub | What it does | verified | Learn tutorial, note |
| 24 | Learn lists custom validation as a customization to add | What it leaves to you | verified (quoted, 12 words) | Learn tutorial, task table row 2 |
| 25 | Client shouldn't implement comparison logic; the service applies IT rules | Where the middleware sits | verified (paraphrased) | Learn tutorial, implementation requirement |
| 26 | Sends all 19 fixture rows; pending and unknown worker types active; duplicate twice; empty `externalId`; file order; future hire active | What it leaves to you; Lab 1 | verified by running the pinned sample; pinned in `Csv2ScimBaseline.Tests.ps1` | local run, October 30, 2026 |
| 27 | `bulkId` is a new GUID per operation | What it leaves to you | verified | pinned script, `ConvertTo-ScimBulkPayload` (`New-Guid`); test |
| 28 | `/bulkUpload` and schema PUT hard-coded to `https://graph.microsoft.com/beta`; `Connect-MgGraph` called without an environment | What it leaves to you | verified | pinned script, `Invoke-AzureADBulkScimRequest`, `Set-AzureADProvisioningAppSchema`, sign-in block |
| 29 | Delegated scopes `Application.ReadWrite.All`, `AuditLog.Read.All`, `SynchronizationData-User.Upload` | What it leaves to you | verified | pinned script, sign-in block |
| 30 | No pacing of its own; relies on SDK retry | What it leaves to you | verified (no sleep or 429 handling in the script); SDK behavior per Learn throttling guidance | pinned script; Learn throttling guidance |
| 31 | Certificate flow adds `Application.Read.All` and `Synchronization.Read.All` | Lab 2; Verified facts | verified | Learn tutorial, certificate section step 6 |
| 32 | GCC uses the worldwide Graph endpoint | What it leaves to you | verified | Learn, national cloud deployments |
| 33 | Use the sample for mapping, schema and logs in worldwide or GCC tenants; the hardened client for production | What it leaves to you | restated-as-design (labeled) | — |
| 34 | Pin, hash and watch every sample you run | The pinned copy | restated-as-design (labeled) | — |

Tests after the rework, October 30, 2026: pytest 48 passed; Pester 48 passed (41 plus 7 baseline comparison tests); `scripts/tests` 84 passed.

## Federal requirements and evidence (added November 2, 2026)

New section before Dangers: 14 rows, one per Lab 1 and Lab 2 scripted step or kit output file, plus one row for the FedRAMP Marketplace listings. Which output supports which control is labeled design guidance in the chapter.

| # | Claim (short) | Where | Verdict | Source |
|---|---|---|---|---|
| 1 | Every control cited is in the SP 800-53B Moderate baseline: AC-2, AC-2(3), AC-6, AU-3, AU-6, CM-3, IA-4, IA-5, PS-4, PS-5, SA-11, SA-9, SI-10, SR-3 | Federal requirements and evidence | verified | NIST OSCAL `NIST_SP-800-53_rev5_MODERATE-baseline_profile.json`, release 5.2.0, last modified 2026-10-22, downloaded and parsed November 2, 2026 |
| 2 | Every indicator cited exists with the name given: KSI-CMT-LMC, KSI-CMT-VTD, KSI-IAM-AAM, KSI-IAM-ELP, KSI-IAM-SNU, KSI-MLA-RVL, KSI-SCR-MIT | Federal requirements and evidence | verified | fedramp.gov/2026/reference/key-security-indicators, read November 2, 2026 (latest changelog entry 2026-10-13); all were already cited in the repository, none is new |
| 3 | Indicator pairings with controls follow the repository's verified mappings | Federal requirements and evidence | carried from verified sources | Book 04, Chapter 10; Book 02, Chapter 10; Book 05, Chapter 10; Book 13, Appendix A and Chapter 04; Book 14, Chapter 03 |
| 4 | FedRAMP Marketplace listings, status, class and impact level | Federal requirements and evidence | verified | `products.json`, `last_change` 2026-11-01T05:02:56Z, downloaded and parsed November 2, 2026 |
| 5 | KSIs are provider-side; the agency doesn't report them | Under the table | carried from verified source | Book 00, Appendix B |
| 6 | M-22-09 statement cited in the section intro | Federal requirements and evidence | verified | M-22-09 PDF text extracted and read November 2, 2026 |

## Lab 2 commands for the portal steps, November 27, 2026

Each Lab 2 step that was done only in a portal or by hand now has a command block, with the portal path kept as the alternative. Learn pages opened on November 27, 2026 with the web fetch tool (the Microsoft Learn MCP tools weren't available in this session). Nothing was run against a tenant or subscription: the commands are checked against the pages, not executed, except the validation kit catalog call in Chapter 09, which was run on the kit's own files.

| # | Claim (short) | Where | Verdict | Source |
|---|---|---|---|---|
| 1 | The gallery app "API-driven provisioning to Microsoft Entra ID"; **Automatic** and **Save** create the job; a job started without a notification email quarantines; **Start provisioning** is listen mode | Lab 2, steps 1 and 4 | verified | Learn, Configure API-driven inbound provisioning app |
| 2 | Graph sequence: find the application template, instantiate it, list the service principal's synchronization templates, create the job (starts disabled), start it | Lab 2, step 1 | verified (Learn shows it on beta with Graph Explorer and says v1.0 has the same calls; the commands use v1.0) | Learn, Configure provisioning using Microsoft Graph APIs |
| 3 | API-driven job IDs start `API2AAD.` | Lab 2, step 1 | verified from the `Location` examples; the job template's ID isn't hard-coded, the commands read it | Learn, Perform bulkUpload |
| 4 | Service principal owners can be service principals; `Application.ReadWrite.All` and `Directory.Read.All`; `New-MgServicePrincipalOwnerByRef` | Lab 2, step 3 | verified | Learn, servicePrincipal: Add owner |
| 5 | Owning the provisioning service principal is what lets `SynchronizationData-User.Upload.OwnedBy` cover it | Lab 2, step 3 | inference: Learn says the `.OwnedBy` pair limits an ISV to the app it creates and the chapter already reads it as ownership; not tested | Learn, Grant access to inbound provisioning API; Perform bulkUpload |
| 6 | App role assignment with `New-MgServicePrincipalAppRoleAssignment` grants the permission without the consent prompt | Lab 2, step 3 | verified | Learn, Grant access to inbound provisioning API (managed identity script); Grant or revoke API permissions programmatically |
| 7 | `SyncNotificationSettings` secret with `Enabled`, `Recipients`, `DeleteThresholdEnabled`, `DeleteThresholdValue`; PUT replaces all secrets; GET reads them | Lab 2, step 4 | verified on the cloud sync page; its use on an API-driven app is an inference, stated in the step | Learn, How to programmatically configure cloud sync using MS Graph API |

## Re-check, December 10, 2026: the Microsoft 365 GCC package

| Claim | Where | Verdict | Source |
|---|---|---|---|
| Microsoft 365 GCC's FedRAMP package is MSO365MTA, FedRAMP Certified, Class D, certification date October 19, 2026, 99 authorizations; the Class C package MSO365MT is no longer listed | Every sentence and footnote that named MSO365MT at Class C | corrected | FedRAMP Marketplace `products.json`, `last_change` 2026-12-10T05:01:55Z (MSO365MTA record, `event_log` ending "Status changed from FedRAMP In Process to FedRAMP Certified" on 2026-10-19; no MSO365MT record); <https://www.fedramp.gov/marketplace/products/MSO365MT/> returns 404 and <https://www.fedramp.gov/marketplace/products/MSO365MTA/> returns 200; Microsoft Learn, "FedRAMP" (updated Nov 16, 2026): "Microsoft 365 U.S. Government (GCC and GCCH) have FedRAMP Class D Certifications" |
