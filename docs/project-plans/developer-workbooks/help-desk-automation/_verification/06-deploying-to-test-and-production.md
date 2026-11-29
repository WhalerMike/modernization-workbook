# Verification — Chapter 06, Deploying to Test and Production

New material, written November 27, 2026. Code: `deploy/` (both settings templates, `Invoke-HtScheduledRun.ps1`, `Register-HtScheduledJobs.ps1`, `Invoke-HtRequestPipeline.ps1`, `Register-HtRequestPipeline.ps1`, `eventlog-dcr.json`). Learn pages read November 27, 2026 with WebFetch: *New-AzResourceGroupDeployment*, *Remove-AzDataCollectionRuleAssociation*, *Remove-AzDataCollectionRule*, *Update user*. The others are carried from *Building Provider Notices*, Chapter 08 and *Building Non-Person Identity*. This chapter is a runbook with no Lab headings, so `kit_captures.py` doesn't capture it; the "Dry run on the kit's fixtures" outputs were printed by the kit's scripts on November 27, 2026 on Windows 11, PowerShell 7.6, in a scratch copy of the kit. Every live result is labeled **Expected** and has not been seen.

## Claims log

| # | Claim (short) | Where | Verdict | Source |
|---|---|---|---|---|
| 1 | GCC uses `graph.microsoft.com` | Depends on | carried | `ht06-deployments` |
| 2 | `Install-ADServiceAccount`, `Test-ADServiceAccount`; Task Scheduler with a gMSA | Step 1.1 | carried (PN Ch08, Nov 25) | `ht06-gmsa` |
| 3 | `New-ScheduledTaskPrincipal -LogonType` | Step 1.7 | carried (PN Ch08) | `ht06-principal` |
| 4 | `Register-ScheduledTask`, `Unregister-ScheduledTask -Confirm:$false` | Steps 1.7, 1.10 | carried (PN Ch08) | `ht06-tasks` |
| 5 | List a service principal's appRoleAssignments | Step 1.2 | carried (NPI, Oct 30) | `ht06-approles` |
| 6 | App-only password reset needs at least User Administrator | Step 1.2 | verified Nov 27 | `ht06-update` |
| 7 | `New-AzResourceGroupDeployment -TemplateParameterObject`, `-WhatIf` | Step 1.6 | verified Nov 27 | `ht06-deploy` |
| 8 | `Remove-AzDataCollectionRuleAssociation -AssociationName -ResourceUri`; `Remove-AzDataCollectionRule -Name -ResourceGroupName`; Learn's example deletes a rule with no association | Step 1.10 | verified Nov 27 | `ht06-dcr` |
| 9 | `icacls` grants | Step 1.3 | carried; design guidance | `ht06-icacls` |
| 10 | Dry-run outputs | Dry run | printed by the kit Nov 27 | kit |
| 11 | The association's name, `<rule>-association` | Step 1.10 | read in `eventlog-dcr.json` | kit |

## Not yet specified

N1 how to set an environment variable visible only to a gMSA (WD-182 says the secrets are environment variables "for its gMSA"; a gMSA never signs in interactively, and a machine-level variable is readable by every process); N2 *Log on as a batch job* for the gMSAs; N3 registering a task under a gMSA with `-LogonType Password` (carried from PN Ch08's same gap); N4 the Azure role for the rule's deployment; N5 the SailPoint token question (Chapter 05).

## Gaps reported to the owner

- Book 10, Appendix B lists the estate inventory's identities but not yet the help desk jobs, the pipeline, `gmsa-fmphelpdesk$` or the two apps, which WD-181 and WD-182 require before the first run. The runbook makes it an approval before Step 1.7; it doesn't edit Appendix B.
- N1 above may need a decision: a machine-level variable, a DPAPI-protected file only the gMSA can read, or a vault.

## Overlap search (origin/main, November 27, 2026)

Searched for "platform host", "gmsa-fmpassess", "gmsa-fmphelpdesk", "Register-ScheduledTask", "credential folder", "WD-181", "WD-182", "WD-183". Found: the platform host guide (the host itself; linked), Book 10, Appendix B (the host's interfaces; linked; see the gap above), *Building Provider Notices*, Chapter 08 (the same scheduled-task pattern; facts carried), the estate inventory's README (the same assessment gMSA; consistent). No conflicting fact.

## WD-184 amendment (November 28, 2026)

N1 is answered by WD-184, drafted for the workbook owner's approval: DPAPI-protected files only the pipeline's gMSA can decrypt (Step 1.4). Not machine variables, because every process gets the Machine scope; and not Azure Key Vault behind the host's Arc managed identity, because Learn says Arc-enabled servers use a system-assigned identity by default and any member of Administrators or Hybrid Agent Extension Applications can get its token, and the platform host guide puts the Gitea service account in that group. Step 1.8 registers the pipeline with `-PipelineDryRun` first, so the SailPoint token is proved as the gMSA; a 403 leads to the dedicated identity's personal access token. The Appendix B gap is closed: Book 10, Appendix B, D.7 (with B.4, B.6, E.4 and the egress allowlist) lists the jobs, the pipeline, both gMSAs, both apps and their paths, and the approvals table no longer has a step for a missing entry.

## WD-187 and WD-188: the two gMSAs are Tier 0 (November 29, 2026)

Mike answered "Do all recommended" on November 29, 2026 (WD-188, amending WD-187). Step 1.1 said both gMSAs were "requested through the agency's system access management tool and approved in SailPoint, and the program's pipeline created them with the host in each retriever group (WD-163, WD-183)". WD-187 put `gmsa-fmpassess` and its group in the Tier 0 OU, and WD-188 adds `gmsa-fmphelpdesk` and `DL-gMSA-fmphelpdesk-Hosts`: a Tier 0 administrator creates both by hand, and the program's pipeline has no permission there. Step 1.1, the decisions table, the approvals table, Evidence the ISSO keeps and the go/no-go checklist now say so.

Search before the change (origin/main and the WD-187 branch, November 29, 2026), for "fmpassess", "fmphelpdesk", "pipeline creat", "approved in SailPoint" and "DL-gMSA-fmphelpdesk-Hosts": the same claim was in this chapter only; the kit's README said the assessment gMSA is created by the pipeline and the pipeline's own gMSA is "requested and approved like any managed service account". Book 10, Appendix B, B.4 already named `DL-gMSA-fmphelpdesk-Hosts`, the only place that named the group. Training Module 06 didn't repeat the claim; it now says who creates the gMSAs.

| # | Claim | Where | Verdict | Source |
|---|---|---|---|---|
| 12 | A Tier 0 administrator creates both gMSAs and their groups by hand in the Tier 0 OU, where the program's pipeline has no permission | Step 1.1; decisions, approvals, evidence and checklist | design guidance (WD-187, WD-188) | decision register |
| 13 | `gmsa-fmphelpdesk` is 16 characters before the `$`, over the standard's 15 (WD-159, WD-173) | the example name, used throughout | reported to the owner; not changed | `Test-NpiKrbNameStandard` |

## WD-189: the pipeline's gMSA renamed (November 29, 2026)

Mike chose "Rename to gmsa-fmphelpdsk (Recommended)" on November 29, 2026 (WD-189, amending WD-182, WD-184 and WD-188): `gmsa-fmphelpdesk` was 16 characters before the `$`, over the standard's 15 (WD-159, WD-173), and the Non-Person Identity kit's name check refused it. The account is now `gmsa-fmphelpdsk` (15) and its group `DL-gMSA-fmphelpdsk-Hosts`. Search before the change (origin/main, November 29, 2026, `git grep -i fmphelpdesk` and `fmphelpdsk`): 31 files used the old name, none the new one; no deck source, narration or slide named either. Every current use was renamed; the earlier revision notes above keep the old name, because they record what was searched and decided then, as do WD-182, WD-184 and WD-188.

| # | Claim | Where | Verdict | Source |
|---|---|---|---|---|
| 14 | The pipeline's gMSA is `gmsa-fmphelpdsk`, 15 characters before the `$`, with `DL-gMSA-fmphelpdsk-Hosts`; row 13 is settled by the rename | The dry run; Steps 1.1, 1.3, 1.4 and 1.8 | design guidance (WD-189) | decision register; `Test-NpiKrbNameStandard` (tests-msa-change) |
