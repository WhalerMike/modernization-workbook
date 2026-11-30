# Verification — Chapter 06, gMSAs, dMSAs and the Kerberos Island

New material; it replaces no workbook page. Code: `examples/non-person-identity`: `powershell/NpiKerberosIsland/NpiKerberosIsland.psm1` (new: `Get-NpiKrbCallList`, `Get-NpiKrbRequiredRight`, `New-NpiKrbReader`, `Invoke-NpiKrbAdRead`, `Import-NpiKrbRegister`, `Import-NpiKrbInput`, `Get-NpiKdsRootKeyState`, `Read-NpiKrbDomain`, `Test-NpiKerberosIsland`, `New-NpiKrbWriter`, `Assert-NpiKrbPlannedWrite`, `Invoke-NpiKrbPlan`, `Export-NpiKrbRun`, `New-NpiKrbLiveAdInvoker`, `New-NpiKrbFixtureAdInvoker`), `Invoke-NpiKerberosIsland.ps1`, `Invoke-NpiKerberosIslandAction.ps1`, `config/calls-ch06.json` (the `kerberos-island` and `kerberos-apply` tasks), `tests/fixtures/ch06/` (`ad-kerberos.json`; `inputs/kerberos-dispositions.csv`, `password-retrievers.json`, `end-state.json`), `tests/KerberosIslandSampleHarness.ps1`, `tests/KerberosIslandSamples.Tests.ps1` and `tests/NpiKerberosIsland.Tests.ps1`. NpiCore, `config/calls.json`, the shared fixture and the shared test files are unchanged. Pinned sample: `examples/third_party/windows-server-msa-pages` (new), four Learn page sources from MicrosoftDocs/windowsserverdocs at commit `2205ce8e55001a9b5e8e0de43981baa8ad782562` (October 30, 2026), with the repository's `LICENSE` (CC BY 4.0) and `LICENSE-CODE` (MIT). Every file's git blob hash matched the upstream tree at that commit (`gh api repos/MicrosoftDocs/windowsserverdocs/contents/<path>?ref=<commit>`, recomputed locally from the bytes) before `snapshot.json` was written. Source-watch feeds added: `windows-server-dmsa-setup-page-commits`, `windows-server-dmsa-overview-page-commits`, `windows-server-gmsa-manage-page-commits`, `windows-server-kds-root-key-page-commits` (books `DW`).

Test results on October 30, 2026, Windows 11, PowerShell 7 with Pester 5.5.0: 158 passed across the example; this chapter's are 17 in `KerberosIslandSamples.Tests.ps1` and 44 in `NpiKerberosIsland.Tests.ps1`. `python -m pytest scripts/tests -q`: 87 passed. The pinned procedures ran only against stand-ins; nothing touched a domain, the registry or a service. (Those were the counts on October 30; on November 20, 2026 the example had 549, with 55 in `NpiKerberosIsland.Tests.ps1` and 17 in `KerberosIslandSamples.Tests.ps1`: see the last section.)

**Why these samples.** Searched on October 30, 2026 with the Learn MCP tools. The candidate *Get started with group managed service accounts* now redirects to *Manage group Managed Service Accounts* (upstream `manage-group-managed-service-accounts.md`); it holds the gMSA procedure. *Setting up delegated Managed Service Accounts* holds the only dMSA procedure; the overview holds the limits the code checks, and *Create a KDS root key* the prerequisite. All four are pinned. Learn's Entra page *Secure group managed service accounts* is already pinned for Chapter 01 and is read from there. The cmdlet reference pages (`New-`, `Set-`, `Get-ADServiceAccount`, `Start-` and `Complete-ADServiceAccountMigration`, `Get-KdsRootKey`, `Disable-ADAccount`) and the AD schema pages are cited, not pinned. No `Azure-Samples` or `microsoftgraph` sample covers gMSAs or dMSAs.

Microsoft Learn pages opened on October 30, 2026 through the Microsoft Learn MCP tools: Setting up delegated Managed Service Accounts; Delegated Managed Service Accounts overview; Delegated Managed Service Accounts FAQ; Manage group Managed Service Accounts; Create a Key Distribution Service (KDS) root key; Get-KdsRootKey; Set-ADServiceAccount; Start-ADServiceAccountMigration (search excerpts); Complete-ADServiceAccountMigration (search excerpts); New-ADServiceAccount (search excerpts); ms-Kds-UseStartTime attribute and ms-Kds-Prov-RootKey class (search excerpts); Secure group managed service accounts and Secure standalone managed service accounts (search excerpts); Group Managed Service Accounts overview (search excerpts); New-ScheduledTaskPrincipal (search excerpts).

## Claims log

| # | Claim (short) | Where | Verdict | Source |
|---|---|---|---|---|
| 1 | gMSA: password managed by DCs, retrieved by hosts; SCM services, IIS application pools and Task Scheduler tasks can use it; failover clusters can't | Context; Verified facts | verified | Learn, Manage group Managed Service Accounts |
| 2 | gMSA prerequisites: Domain Admins or Enterprise Admins; functional level 2012; KDS root key | Verified facts; write task | verified | Learn, Manage group Managed Service Accounts |
| 3 | Use gMSAs unless the service doesn't support them; password changed every 30 days; review privileged membership; the seven-step move ends by deleting the old account | Context; NPI-KRB-08; gap table | verified in the pinned source | Learn, Secure group managed service accounts |
| 4 | Always configure AES for MSAs | Gap table; Verified facts | verified | Learn, Group Managed Service Accounts overview |
| 5 | dMSA: Windows Server 2025; supersedes a traditional account; authentication tied to mapped machines; original disabled | Context | verified | Learn, Delegated Managed Service Accounts overview |
| 6 | No MSA or gMSA to dMSA; two ticket lifetimes (14 days), four (28) recommended; RWDC; unconstrained delegation stops; every machine must support dMSA | Gap table; NPI-KRB-04; Verified facts | verified in the pinned source | Learn, Delegated Managed Service Accounts overview |
| 7 | What Start- and Complete- change; Complete disables the account and moves SPNs, delegation and authentication policy | Plan table; Verified facts | verified in the pinned source | Learn, Delegated Managed Service Accounts overview |
| 8 | At least one Windows Server 2025 DC; one dMSA per service account; keep the service account after migration | NPI-KRB-04; Verified facts | verified | Learn, Delegated Managed Service Accounts FAQ |
| 9 | dMSA procedure: Get-KdsRootKey; New-ADServiceAccount -CreateDelegatedServiceAccount AES256; Set-ADServiceAccount retrievers; state 3 with -Properties; Start; registry; restart services; Complete; never delete; Undo; Reset; events 307 to 309 | Sample section; gap table; Lab 2 | verified in the pinned source and by running each block against stand-ins | pinned set-up page |
| 10 | `Set-ADServiceAccount` has no `-Properties`; `-PrincipalsAllowedToRetrieveManagedPassword` sets `msDS-GroupMSAMembership`; not against an RODC | Gap table; Verified facts | verified | Learn, Set-ADServiceAccount |
| 11 | `Get-KdsRootKey` returns each root key's identifier and value | Gap table; Verified facts | verified | Learn, Get-KdsRootKey |
| 12 | KDS root key: DCs wait up to 10 hours; DA or EA to create; the `CN=Master Root Keys` container; backdating for test environments with one DC | NPI-KRB-01; Verified facts; Lab 2 | verified in the pinned source | Learn, Create a KDS root key |
| 13 | `msKds-ProvRootKey` default security descriptor grants EA, SY and DA; `msKds-UseStartTime` is the time after which the key may be used | Write path; Verified facts | verified | Learn, ms-Kds-Prov-RootKey class; ms-Kds-UseStartTime |
| 14 | `New-ADServiceAccount` creates a gMSA by default; `-CreateDelegatedServiceAccount` for a dMSA; not against an RODC; needs a KDS root key | Verified facts; Which domain | verified | Learn, New-ADServiceAccount |
| 15 | `Start-` and `Complete-ADServiceAccountMigration`: `-Identity` the dMSA, `-SupersededAccount` a distinguished name; not against an RODC | Verified facts; writer guard | verified | Learn, Start-ADServiceAccountMigration; Complete-ADServiceAccountMigration |
| 16 | `Disable-ADAccount` disables a user, computer or service account | Verified facts | verified | Learn, Disable-ADAccount |
| 17 | The matrix's targets for traditional, MSA, IIS application pool and scheduled task identities | Context | carried forward from Book 02, Chapter 09 | Book 02 |
| 18 | 30-day parallel run, then disable the legacy account | Rules; DisableSuperseded | carried forward from Book 02, Chapter 10, Phase 4 | Book 02 |
| 19 | A gMSA works only while AD is authoritative; loses its credential at DC demotion | Context; NPI-KRB-07 | carried forward from the companion guide and the project plan's risk register | guide; project plan |
| 20 | NP3.5, NP3.6, NP7.3, D08, D11, D09, G5, P4.6, the 72-day margin | Goal; reconciliation | restated from the project plan | project plan |
| 21 | Dispositions, reviewed retrievers, end dates within D08 and G5, never delete, 28 days, 10 hours, seven-day plan, person-only writes | Rules; write path; Dangers | restated-as-design (labeled) | — |
| 22 | Lab 1 outputs (17 passed; the cmdlets per task; 9 in scope, 6/1/2, 9 actions and 4 writes, island list 5/3, reconciliation counts, plan hash; findings table; plan table; island and reconciliation tables; dry run; apply; refusal; seven reads; 158 tests) | Lab 1 | verified by running the commands as written | local run, October 30, 2026 |
| 23 | Lab 2 behavior (delegated KDS read; retrievers on a default read; state 0 accepted by Start; completion after 28 days; Undo by hand) | Lab 2 | not run against a domain; rows 51 to 53 | — |
| 24 | Lab 1 rerun after NpiCore's JSON writer switched to LF on every platform: the plan hash | Lab 1 | updated by running the commands as written; the counts and findings didn't change | local run, October 31, 2026 |
| 25 | When domain controllers can use a new KDS root key | Verified facts | corrected wording: Learn says up to 10 hours from the time of creation; the code's 10-hour wait from `msKds-UseStartTime` is unchanged | [^np06-kds], accessed October 31, 2026 |

## Carry-forward ledger

| Source | Went to | Or why not carried |
|---|---|---|
| Project plan NP3.5, NP3.6, NP7.3, X-D08, X-D11, X-P46, X-G5 and the gMSA risk | Goal; rules; the island list; the reconciliation | Gate 3 and Gate 7 are judged with Chapter 10's evidence |
| Book 02, Chapter 09 (matrix; dMSA row) | Context; dispositions | The matrix as a whole is Chapter 03's |
| Book 02, Chapter 10 (Phase 4 parallel run; what still needs AD) | DisableSuperseded; context | DNS, DHCP and Kerberos-bound applications are tracked in Book 02, Chapter 04 and Book 08 |
| The companion guide (service accounts, MSAs, gMSAs and dMSAs) | Context | — |
| Chapter 01's register, manifest and row 8 (computer accounts) | `Import-NpiKrbRegister`; scope; research gaps, row 58 | Computer accounts stay out of scope pending the owner's decision |
| Chapter 05 (workload identities) | `MovesToWorkloadIdentity` names the reference only | The move, its token exchange test and its parallel run are Chapter 05's |
| Data Platform plan (SQL Server accounts) | `HandedOff` | — |

## Federal requirements and evidence (November 2, 2026)

The chapter's new section has 14 rows: each Lab 1 and Lab 2 step that produces evidence, and each file the kit's code writes for this chapter. Lab steps that only delete `out`, make test objects or rerun earlier chapters have no row, and the section says so.

| # | Claim (short) | Where | Verdict | Source |
|---|---|---|---|---|
| F1 | The controls cited (AC-2, AC-2(3) are in the SP 800-53B Moderate baseline | Federal requirements and evidence | verified: each ID checked in the release 5.2.0 OSCAL Moderate profile (287 controls) | [^np06-moderate], read November 2, 2026 |
| F2 | Each KSI named (KSI-CMT-LMC, KSI-CMT-RVP, KSI-CMT-VTD, KSI-IAM-AAM, KSI-IAM-ELP, KSI-IAM-JIT, KSI-IAM-SNU, KSI-MLA-OSM, KSI-PIY-GIV, KSI-SVC-VRI) lists the row's control, or one of its enhancements, among its related SP 800-53 controls | Federal requirements and evidence | verified against FedRAMP's page. Every ID was already cited in the repository (Book 02, Chapter 10; Book 04, Chapter 10; Book 13, Appendix A; Book 14, Chapter 03); none is new | [^np06-ksi], read November 2, 2026 |
| F3 | KSIs are provider-side FedRAMP 20x indicators; the agency doesn't report them | The sentence under the table | carried forward | Book 00, Appendix B |
| F4 | Which output supports which indicator, and how SCuBA or M-25-21 rows map through a control | The KSI column | restated-as-design (labeled) | the program's mapping |

## Held items after the baseline (November 9, 2026)

Two items from the consistency read, held past the baseline edition and done together with Chapter 03. The code change is the kit's: `Import-NpiKrbMatrixRun` and `Get-NpiKrbPath` are new, `Import-NpiKrbInput` now takes Chapter 03's run and the program dates file, `kerberos-dispositions.csv` and `end-state.json` are gone from the fixtures, and `kerberos-replatform.csv` is new. Test results on November 9, 2026, Windows 11, PowerShell 7 with Pester 5.9.0: `python scripts/run_example_tests.py non-person-identity` passed (Pester, the kit: 513, of them 44 in `NpiKerberosIsland.Tests.ps1`; `deploy/tests`: 55; pytest for the kit: 1); the Lab 1 captures were regenerated with `python scripts/kit_captures.py npi`.

| # | Claim (short) | Where | Verdict | Source |
|---|---|---|---|---|
| H1 | Chapter 06 reads the owners' D-NP3 dispositions from Chapter 03's run, in Chapter 03's vocabulary (`Retire`, `Replatform`, `Keep`, `KeepKerberos`), and refuses a `decisions.json` that doesn't match its manifest or was decided on another register | The workbook's recommended rules; the inputs; NPI-KRB-02; Lab 1; Lab 2, step 1 | restated-as-design (labeled): one D-NP3 record for both chapters | Project plan, D-NP3; Chapter 03 |
| H2 | The authorizing official's acceptance of an account kept on Kerberos (`AoAcceptedBy`) is carried from Chapter 03 onto the island list, and a `KeepKerberos` account without it isn't ready for P4.6 | The island list; Lab 1, step 6; the checklist | restated-as-design (labeled) | Project plan, D-NP3 and NP3.6; Chapter 03, NPI-MAT-05 |
| H3 | One program dates file, `program-dates.json`, holds D08, program G5 and D11 for both chapters; Chapter 06 refuses a copy whose SHA-256 isn't the one Chapter 03's run recorded | The inputs; the reconciliation; Lab 2, step 1; research gaps, row 59 | restated-as-design (labeled) | Project plan, D08, D11 and G5 |
| H4 | Lab 1's output (findings, plan, island list, reconciliation, plan hash) | Lab 1, steps 3 to 8 | updated by running the commands as written on the changed fixtures: `svc-webfront` is now kept on Kerberos by Chapter 03's decision, so the dMSA block (NPI-KRB-04) is no longer in Lab 1's output and stays pinned by the tests; `gmsa-ops$` stays on the island, as Chapter 03 keeps it | local run, November 9, 2026 |
| H5 | Lab 2 runs Chapters 02 and 03 over the test accounts before this chapter's check | Lab 2, step 1 | not run against a tenant or a domain; the commands follow Chapters 02 and 03's Lab 2 and the fixtures' formats | — |

## Kit follow-up (November 9, 2026)

The kit now prints the plan's NP IDs, Chapter 06 follows Chapter 03's end-date and SPN-owner rules, and the captures were regenerated with `python scripts/kit_captures.py npi --images`.

| # | Claim (short) | Where | Verdict | Source |
|---|---|---|---|---|
| K1 | An end date's bound follows Chapter 03: D08 only for a `KeepKerberos` account (kept on Kerberos with the authorizing official's acceptance), program G5 for every other account that stays, a kept or planned gMSA or dMSA; the island list records `EndBound` and `WithinBound` | The program's rules; NPI-KRB-06; The island list and the reconciliation; Federal requirements and evidence; Checklist; Lab 2, step 3 | restated-as-design (labeled), matching Chapter 03's NPI-MAT-05 | Chapter 03; project plan, NP3.6 and NP7.3 |
| K2 | An SPN owner is needed only for a `KeepKerberos` account or an account with SPNs; a kept account with no SPNs needs none, as in Chapter 03's NPI-MAT-06. `islandHandoffReady` is true when every row is ready, and a row whose bounding date isn't set isn't | The program's rules; NPI-KRB-05; The island list and the reconciliation | restated-as-design (labeled) | Chapter 03 |
| K3 | Lab 1's output: 5 Finding, 1 Warn, 2 Info; NPI-KRB-05 on `svc-intranet` and `svc-webfront`, NPI-KRB-06 on `svc-intranet` only; four island rows ready for P4.6; plan SHA-256 `e8fb8355…` (the inputs' hashes changed with the NP IDs in `program-dates.json`'s comment) | Lab 1, steps 3, 4, 6 and 8 | updated by running the commands as written | local run and captures 06-4, 06-5, 06-7 and 06-9, November 9, 2026 |

## Learn gMSA coverage pass (November 9, 2026)

Every Learn page on gMSAs, dMSAs and the KDS root key was read again on November 9, 2026 through the Microsoft Learn documentation service, and the Windows Server pages from MicrosoftDocs/windowsserverdocs, whose head was still the pinned commit `2205ce8` (so the pinned copies are unchanged). Page text only; no kit change, so the tests and captures are unchanged. The coverage table and every page's `ms.date` are in the [service account guide's verification log](../../../../books/guides/_verification/service-account-migration.md).

| # | Claim (short) | Where | Verdict | Source |
|---|---|---|---|---|
| G1 | gMSA names unique in the forest; interval set only at creation (default 30); outbound-only variant; delegated right to create `msDS-GroupManagedServiceAccount` objects; Account Operators lack it by default; `Test-ADServiceAccount` after install; Event ID 4004 | Context; plan table; Verified facts | verified (ms.date 2026-04-16, unchanged at `2205ce8`) | Learn, Manage group Managed Service Accounts |
| G2 | One KDS root key per forest, more than one fails gMSAs after rotation; backdated key not for production; host restart for group membership | Context; Verified facts; Where Learn's pages differ | verified (ms.date 2025-01-23) | Learn, Create gMSAs for Windows containers |
| G3 | A deleted and re-created KDS root key can stay cached until the KDC restarts on every DC | Verified facts | verified (ms.date 2025-07-09) | Learn, Create a KDS root key |
| G4 | No Delegation tab on MSAs; `Set-ADAccountControl` and `msDS-AllowedToDelegateTo`; never both flags | Verified facts | verified (ms.date 2025-07-09) | Learn, Configuring Kerberos delegation for gMSAs |
| G5 | AD FS's farm wizard offers the backdated key | Where Learn's pages differ | verified (ms.date 2024-02-13) | Learn, Configure a federation server |
| G6 | Links to the new guide for the hand procedure and the Entra comparison | Context; plan table | link added | — |

## Revision 2026-11-13 — dMSA requirement wording, CVE-2025-53779 and RC4

Mike's approval, Nov 13, 2026. Sources read Nov 13, 2026. The kit's NPI-KRB-04 doesn't yet check the August 2025 update or AES keys; the new dangers rows say so and leave the check to a person.

| # | Claim | Where | Verdict | Source |
|---|---|---|---|---|
| W1 | dMSA: a discoverable WS2025 DC; schema alone isn't enough; no functional level named | Verified facts | verified | Learn, dMSA FAQ |
| W2 | CVE-2025-53779: WS2025 only; Aug 12, 2025; KB5063878, hotpatch KB5064010; the two attributes; domain administrator privileges | Verified facts | verified | MSRC |
| W3 | KB5073381 AES-only assumed default from Apr 14, 2026; rollback not read from July 2026; events 202/204/207/209; password change creates AES keys; Learn silent on whether migration repairs keys | Verified facts | verified | KB5073381; Learn, Detect and remediate RC4; dMSA FAQ |

## The managed service account standard (November 20, 2026)

The kit's Chapter 06 write path changed with decisions [WD-159 to WD-170](../../../../about/decision-register.md#wd-159): the new reviewed input `ad-standard.json`, three new columns in `kerberos-replatform.csv` (`OutboundOnlyReason`, `RequestId`, `ChangeRecord`), `requests` in `password-retrievers.json`, plan version 2, `runBy`, `controls` and `ksis` per write call in `calls-ch06.json`, the `krb-move-superseded` call (`Move-ADObject`), NPI-KRB-10, a re-read after every write, and a mandatory `-RunAs Pipeline|Person`. The page follows the kit; the kit wasn't changed here. Test results on November 20, 2026, Windows 11, PowerShell 7.6 with Pester 5: `Invoke-Pester -Path tests` 549 passed, 0 failed (`NpiKerberosIsland.Tests.ps1` 55, `KerberosIslandSamples.Tests.ps1` 17, `NpiGmsaStandard.Tests.ps1` 27); `deploy/tests/NpiDeploy.Tests.ps1` 60 passed.

| # | Claim (short) | Where | Verdict | Source |
|---|---|---|---|---|
| S1 | New accounts follow `ad-standard.json`: `gmsa-<app>`/`dmsa-<app>`, 15 characters or fewer (NPI-KRB-04); `-Path` the service-account OU; `-ManagedPasswordIntervalInDays 30`; outbound-only when the old account has no SPNs and no `OutboundOnlyReason` | The program's rules; the inputs; the rules and actions tables; Lab 1, step 5 | restated-as-design (labeled): WD-154, WD-159, WD-161 | decision register; the kit |
| S2 | A gMSA's reviewed retriever is exactly one `DL-gMSA-<app>-Hosts` group, never a computer; a dMSA is exempt (NPI-KRB-03) | The program's rules; the inputs; NPI-KRB-03; Lab 1, step 4; Lab 2, step 1 | restated-as-design (labeled): WD-160 | decision register; the kit |
| S3 | Every write carries its SailPoint request and ServiceNow change, or is `Blocked` (NPI-KRB-10) | Rules table; write path; Federal requirements | restated-as-design (labeled): WD-162 | decision register; the kit |
| S4 | `runBy` per call: pipeline for `krb-new-gmsa`, `krb-set-retrievers`, `krb-disable-superseded`, `krb-move-superseded`; person for `krb-new-dmsa`, `krb-start-migration`, `krb-complete-migration`; the pipeline's identity `gmsa-msapipe$` with only delegated rights; `-TestDomain` for a person sending a pipeline step | The write path; Lab 1, steps 7 and 8; Lab 2, step 4; Dangers; Checklist | restated-as-design (labeled): WD-163 | `config/calls-ch06.json` |
| S5 | Controls and KSIs per write call, as the page's table gives them | The write path | copied from the kit's `calls-ch06.json` (the kit's mapping). Note: the kit pairs IA-5 with KSI-IAM-SNU on the dMSA calls; Book 13, Appendix A gives KSI-IAM-APM as IA-5's only exact indicator, so the page's evidence table adds KSI-IAM-APM to its IA-5 rows | `config/calls-ch06.json`; Book 13, Appendix A |
| S6 | `DisableSuperseded` is planned with `MoveSuperseded` to the holding OU; deletion only by a person through the decommission ticket after 90 days | The program's rules; actions table; Checklist | restated-as-design (labeled): WD-167, WD-168 | decision register; the kit |
| S7 | `Move-ADObject` moves an object to another container or OU, takes a DN or objectGUID and a target container or OU, doesn't work against a read-only DC, names no minimum right | Verified facts | verified | Learn, Move-ADObject, read Nov 20, 2026 |
| S8 | `New-ADServiceAccount -Path` defaults to the domain's managed service accounts container; `-ManagedPasswordIntervalInDays` only at creation; `-RestrictToOutboundAuthenticationOnly` makes inbound authentication fail and sits in its own parameter set on the reference page | Verified facts | verified; whether a live DC takes `-RestrictToOutboundAuthenticationOnly` together with the retriever and interval parameters the plan sends is open for Lab 2 | Learn, New-ADServiceAccount, read Nov 20, 2026 |
| S9 | Lab 1's output: `kerberos-apply` adds `Move-ADObject`; 6 Finding, 1 Warn, 2 Info (NPI-KRB-03 on `gmsa-ops$` and `gmsa-web$`); 10 actions, 5 writes; `Run by: 1 person, 4 pipeline`; plan SHA-256 `74c66192…`; `DryRun as Pipeline: 1 Refused, 4 WouldSend`; `Apply as Pipeline: 1 Refused, 4 Sent`; `Apply as Person: 4 Refused, 1 Sent`; five AD reads in the read manifest | Lab 1, steps 2 to 9 | updated by running every Lab 1 command as written | local run, November 20, 2026; captures regenerated |
| S10 | Lab 2's end date: no later than the test program G5, as WD-165 bounds it (the placeholder list said D08) | Lab 2 | corrected to match WD-165 and step 1 | WD-165 |
| S11 | Lab 2's new steps (the domain local group, `ad-standard.json`, `-RunAs Person -TestDomain`) | Lab 2, steps 1 and 4 to 6 | not run against a domain; the input-file commands were checked locally for the CSV's twelve columns and the JSON's integer interval | — |


## End dates follow WD-165 (November 22, 2026)

The owner chose "Rule 1" on November 22, 2026: every end date follows WD-165. An account that stays on Kerberos has an end date the authorizing official accepts, recorded by D08, and no later than program G5, or the island's end of life where D11 keeps a Kerberos island; D08 is no longer a ceiling on any end date. Tests on November 22, 2026, PowerShell 7 with Pester 5: `NpiMatrix.Tests.ps1` and `NpiKerberosIsland.Tests.ps1` 98 passed; the Lab 1 captures were regenerated with `python scripts/kit_captures.py npi`.

| # | Claim (short) | Where | Verdict | Source |
|---|---|---|---|---|
| W1 | NPI-KRB-06 bounds every account that stays by the island's end of life where D11 keeps a Kerberos island, program G5 otherwise; the island list's `EndBound` is `IslandEOL` or `G5`, never `D08`. Before, a `KeepKerberos` account was bounded by D08 | The context the code depends on; the checks (NPI-KRB-06); Lab 1, step 4; Checklist | corrected to WD-165; Lab 1's findings are unchanged | WD-165; owner decision, November 22, 2026 |
| W2 | Lab 1's plan SHA-256 is now `35c1efff…`: the fixture's `program-dates.json` comment changed, and the plan carries that file's hash. S9's other values are unchanged | Lab 1, steps 4 and 9; Module 8 and Module 12's pages | updated by running the commands as written | local run and captures 06-4 and 06-9, November 22, 2026 |
| W3 | `gmsa-web$` (August 31, 2027) is after D08 and within the island's end of life (June 30, 2028), its bound where D11 keeps an island; `svc-intranet`'s planned gMSA (December 31, 2028) is after both | Lab 1, step 4 | updated from the fixture and the tests | `program-dates.json`, `kerberos-replatform.csv` |
| W4 | The island list's description of `EndBound` and the requirements table's NPI-KRB-06 row still named D08 after W1; both now give the WD-165 bound (program G5, or the island's end of life). The chapter's tour (dw-npi-06) shows the same rule and Lab 1's new plan SHA-256 | The island list and the reconciliation; Federal requirements and evidence | corrected to WD-165 on November 23, 2026 | WD-165; the kit's `NpiKerberosIsland.psm1` |
| W5 | `RequestId` is the SailPoint request that approved a write; `ChangeRecord` is the ServiceNow change that records it. ServiceNow never approves (WD-162). Two places said the change "approved" the write | The inputs table (`kerberos-replatform.csv`); Federal requirements and evidence | corrected to WD-162 on November 23, 2026 | WD-162 |
| W6 | A new gMSA or dMSA carries the program's tags as its AD description: `kerberos-replatform.csv` has a `Tags` column (Chapter 12 writes it), `CreateGmsa` and `CreateDmsa` pass it as `-Description`, and NPI-KRB-10 blocks a create whose tags are missing a key or name another request or change. Lab 1's plan SHA-256 is now `40212250…` (with the input manifest #798 added); the kit has 564 tests, 56 of them in `NpiKerberosIsland.Tests.ps1`. Lab 2's rows take `<dmsa-tags>` and `<gmsa-tags>` | The inputs table; the checks (NPI-KRB-10); the actions table; Lab 1, steps 8 and 9; Lab 2, step 1; Federal requirements and evidence | updated by running the commands as written | WD-175; local run and captures 06-4, 06-9 and 06-10, November 25, 2026 |

## The pipeline sends a gMSA's change writes (WD-185, November 29, 2026)

Mike answered "Approve" to WD-185 on November 28, 2026 (PR #887), choosing option 2. The entries above are left as they were.

| # | Change | Where | Verdict | Source |
|---|---|---|---|---|
| W7 | `krb-set-retriever-hosts`, `krb-add-spn`, `krb-remove-spn` and `krb-set-tags` are `runBy` `pipeline`, for a gMSA only; new calls `krb-add-dmsa-spn`, `krb-remove-dmsa-spn` and `krb-set-dmsa-tags` keep a dMSA's SPN and tag changes with a person, and the writer refuses a gMSA call aimed at a dMSA, or the reverse | Who sends each write; A change to an existing account | confirmed by running the tests (`tests/NpiKerberosIsland.Tests.ps1` with the rest of `tests`, 567 passed; `tests-msa-change/NpiMsaChange.Tests.ps1`, 23 passed) | `config/calls-ch06.json` |
| W8 | The pipeline's rights: write of `member` on the groups in the retriever-group OU, and of `servicePrincipalName` and `description` on the gMSAs in the service-account OU, delegated by the service accounts guide's Set it up once, step 5 | The separate write path | design guidance (WD-185) | decision register; the guide's `sam-schema-guids`, `sam-ad-ace` |
| W9 | The change example runs as the pipeline and prints `Apply as Pipeline: 1 Sent` | A change to an existing account | confirmed by the entry-script test | `tests-msa-change/NpiMsaChange.Tests.ps1` |
