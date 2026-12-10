# Verification — Chapter 02, Graph Clients for GCC

New material; it replaces no workbook page. Code: `examples/ms-automation` (extended): `graph-calls.json` (new, the call list both clients read), `python/graphkit.py` (Resource Manager endpoints, `endpoints`, `scope_for`, the call list, `token_roles`, `audit_roles`, `preflight`, `try_beta`, `Retry-After` as an HTTP date, batch requests checked one by one), `python/entra_tasks.py` and `python/intune_tasks.py` (task-scoped clients, pre-flight token check, Autopilot through `try_beta`), `powershell/FmwGraph.psm1` (the same: `Assert-FmwGraphCall`, `Get-FmwGraphCall`, `Get-FmwCallPermission`, `Get-FmwBetaCollection`, `Get-FmwTokenRole`, `Test-FmwTokenRole`, Resource Manager endpoints; later `Test-FmwSessionRole` and `Assert-FmwSessionRole` for research gap 16), `tests/fixtures/clouds.json` (new, shared by both suites), three new test files and two new tests in `test_intune_tasks.py`, and the README. Pinned sample: `examples/third_party/msgraph-snippets-python` (new), five files from microsoftgraph/msgraph-snippets-python at commit `3ef43818c946ef595e8d90fa6ec63edec1fb3628` (October 20, 2026; MIT). Every file's git blob hash matched the upstream tree at that commit (checked with `gh api`, recomputed locally) before `snapshot.json` was written. Source-watch feed added: `msgraph-snippets-python-commits` (path `src/snippets`, books `DW`).

Test results on October 30, 2026, Windows 11, Python 3.14.3 with pytest, PowerShell 7.6.9 with Pester 5.5.0: Python 70 passed (35 before this chapter; 9 in `test_learn_sample.py`, 24 in `test_graph_clients.py`, 2 new in `test_intune_tasks.py`); Pester 40 passed (17 before; 23 in `GraphClients.Tests.ps1`). Rerun on October 30, 2026 after closing research gap 16: Pester 44 passed (27 in `GraphClients.Tests.ps1`). `scripts/tests/test_third_party_snapshots.py` covers all four snapshots. The pinned snippets were run only against stand-in modules: no SDK was installed, nothing signed in, and no request left the machine.

**Why this sample.** Learn's national cloud page for the Graph SDKs is the Microsoft page for this task. Its code examples are not in the Learn page source: `microsoft-graph-docs-contrib`'s publish configuration maps `concepts/sdks/snippets/python` to `microsoftgraph/msgraph-snippets-python`, so that repository is the sample Learn renders. Its Python files are the ones that match the example's language. The PowerShell example on the same page is one line inside the page, so the chapter cites it rather than pinning the page.

Microsoft Learn pages opened on October 30, 2026 through the Microsoft Learn MCP tools: Microsoft Graph national cloud deployments; Access national cloud deployments with the Microsoft Graph SDKs; Page through a collection using the Microsoft Graph SDKs; Microsoft Graph throttling guidance; Microsoft Graph service-specific throttling limits; Versioning, support, and breaking change policies for Microsoft Graph; Combine multiple HTTP requests using JSON batching; Overview of Microsoft Graph permissions; Enhance security with the principle of least privilege; Access token claims reference; Microsoft identity platform and the OAuth 2.0 client credentials flow; Scopes and permissions (the `.default` scope); Get-MgEnvironment and Authentication module cmdlets in Microsoft Graph PowerShell; Cloud feature availability for US Government customers; Azure control plane and data plane; Manage Azure Redis with Azure PowerShell (default environment); InteractiveBrowserCredential and DefaultAzureCredential (azure-identity for Python); List windowsAutopilotDeviceIdentities; Windows Autopilot device preparation comparison (context only, not cited); The Retry-After header (Dev Proxy concepts). Added October 30, 2026 for research gap 16: Use app-only authentication with the Microsoft Graph PowerShell SDK; Get-MgContext. One Microsoft Q&A answer about GCC and commercial Azure came up in a search; it isn't cited, because the Learn pages above say the same.

## Claims log

| # | Claim (short) | Where | Verdict | Source |
|---|---|---|---|---|
| 1 | GCC (Moderate) uses the worldwide endpoints `login.microsoftonline.com` and `graph.microsoft.com` | Which cloud is which; Verified facts | verified | Learn, national cloud deployments (Important box) |
| 3 | Tokens for one cloud aren't interchangeable with another's | Which cloud is which; Lab 2 | verified | Learn, national cloud deployments (Note) |
| 4 | Office 365 GCC is paired with Microsoft Entra ID in Azure | Which cloud is which; Verified facts | verified | Learn, cloud feature availability for US Government customers |
| 5 | GCC uses Microsoft Entra Public | Which cloud is which; Lab 2 | verified | Learn, Cloud feature availability for US Government customers (Microsoft 365 integration) |
| 6 | Resource Manager: `management.azure.com` public | What GCC with commercial Azure means; Verified facts | verified | Learn, control plane and data plane |
| 7 | Graph PowerShell environment Global; Connect-MgGraph defaults to worldwide | Table; Verified facts | verified | Learn, Get-MgEnvironment; authentication module cmdlets |
| 8 | Azure PowerShell default AzureCloud | Table; Verified facts | verified | Learn, Redis PowerShell page |
| 9 | Client-credentials request: all scopes for one resource | What GCC with commercial Azure means; Verified facts | verified | Learn, OAuth 2.0 client credentials flow |
| 10 | National cloud SDK page: authority, service root, scope host; shortened scope names equivalent; app-only `.default` with the cloud's host; app registered in the cloud's admin center | Start with Microsoft's sample; Lab 2 | verified | Learn, access national cloud deployments with the Graph SDKs |
| 11 | The page's C#, Go, Java and TypeScript examples set the authority; Python doesn't | Gap table; Learn differences | verified by reading the page and the pinned file; research-gaps.md row 15 closed for this workbook (our code sets the authority for every cloud); the snippet could still be fixed upstream | Learn page; pinned `national_clouds.py` |
| 12 | azure-identity default authority is the public cloud; managed identities ignore `authority` | Gap table; Verified facts | verified | Learn, InteractiveBrowserCredential; DefaultAzureCredential |
| 13 | Learn's Python examples come from msgraph-snippets-python | The pinned copy | verified in `microsoft-graph-docs-contrib`'s `.openpublishing.publish.config.json` and the `:::code` references in `national-clouds.md` and `choose-authentication-providers.md` (read with `gh api`) | GitHub, microsoftgraph/microsoft-graph-docs-contrib |
| 14 | Snippet behavior: scope, host, no authority, one function, certificate snippet scope, client secret snippet | Gap table | verified by running the pinned files against stand-ins; pinned in `test_learn_sample.py` | local run |
| 15 | SDK page iterator for other languages; headers not carried to later pages; don't use a retry's page token | Gap table; Paging; Verified facts | verified | Learn, page through a collection |
| 16 | SDKs retry on Retry-After or exponential backoff; not inside a batch | Gap table; Throttling | verified | Learn, throttling guidance |
| 17 | Conditional access and identity protection resources return no Retry-After on 429 | Throttling; graph-calls.json note | verified | Learn, service-specific throttling limits |
| 18 | `x-ms-throttle-priority` Low, Normal, High; low throttled first; limits unchanged | Throttling; Verified facts | verified | Learn, service-specific throttling limits |
| 19 | Retry-After may be an HTTP date | Throttling | verified (Learn's Dev Proxy concepts page; Graph's own pages show only seconds) | Learn, the Retry-After header |
| 20 | JSON batch at most 20 requests | Throttling; Verified facts | verified | Learn, JSON batching |
| 21 | Beta subject to change; not supported in production | Beta; Verified facts | verified | Learn, versioning and support |
| 22 | `roles` claim carries application permissions | Least privilege | verified; reading it in a Graph PowerShell session settled October 30, 2026 (claim 31; research-gaps.md row 16) | Learn, access token claims reference |
| 23 | Choose the least-privileged permission per call; unused permissions are a risk | Gap table; Least privilege | verified | Learn, permissions overview; least privilege principle |
| 24 | Autopilot list endpoint: `DeviceManagementServiceConfig.Read.All` | Beta | verified | Learn, list windowsAutopilotDeviceIdentities |
| 26 | Per-call permissions in `graph-calls.json` | Least privilege | carried forward from the README's tables (verified for Modules 1 to 3 on October 25 and 30, 2026); the union test pins them to the code | `examples/ms-automation/README.md` |
| 27 | Explicit cloud names; no defaults; one configuration per tenant; 60-second cap; extra roles warn, missing stop | Which cloud is which; Throttling; Least privilege | restated-as-design (labeled where stated) | — |
| 28 | Existing clients: hcm-entra allow-list; validation-kit clouds, GET only, declared beta list, nextLink host check; dynamic-rules `Get-DrGraphEndpoint` | The clients this chapter is the reference for | verified by reading the code and Chapters 01, 03 and 04 | repository, October 30, 2026 |
| 29 | Lab 1 outputs (5 passed; endpoints and scopes; unknown cloud 'usgov'; three permissions; PermissionError text; PowerShell output; 86 pytest and 52 Pester tests) | Lab 1 | verified by running the commands as written | local run, November 13, 2026 |
| 30 | Lab 2 behavior (warning text, `token lacks` text, wrong cloud fails at sign-in) | Lab 2 | warning and refusal text verified against fakes in the tests; the live sign-in failure follows from rows 3 and 5 and was not run against a tenant | tests; Learn |
| 31 | `Get-MgContext` reports an AppOnly session's application permissions in `Scopes`; the SDK fills `Scopes` from `scp`, else `roles`; `Test-FmwSessionRole` and `Assert-FmwSessionRole` stop a PowerShell task on a missing permission and warn on an extra one | Least privilege; The tests | verified October 30, 2026 (Learn page, and the SDK source read with `gh api` for the mechanism); pinned in `GraphClients.Tests.ps1` (4 tests); closes research-gaps.md row 16 | Learn, Use app-only authentication with the Microsoft Graph PowerShell SDK; msgraph-sdk-powershell `JwtHelpers.cs` at `0fceedb` |
| 32 | Microsoft 365 GCC uses Microsoft Entra Public identities (Learn citation added November 9, 2026) | Which cloud is which | verified | Learn, "Use MSAL in a national cloud environment" (choose the appropriate identities), https://learn.microsoft.com/entra/identity-platform/msal-national-cloud, read November 9, 2026 |

## Carry-forward ledger

| Source | Went to | Or why not carried |
|---|---|---|
| Index outline row 02 | The chapter, with GCC stated as the worldwide service and the target estate's Resource Manager host | — |
| `examples/ms-automation` README (Modules 1 to 3) | The client's existing behavior and permissions, now in `graph-calls.json` | The per-task tables stay in the README; the union test keeps them equal |
| Chapter 01's cloud row and allow-list | The cloud table and the reference table | Chapter 01 is unchanged |
| Chapter 03's data path and declared beta list | The reference table; the beta rule here is the same idea for this example | Chapter 03 is unchanged |
| Chapter 04's finding that Learn's samples default an unknown cloud to worldwide | The "no default" rule | Chapter 04 is unchanged |
| Research Module 1 (Graph and Azure Automation foundations) | Background only | The chapter cites Learn directly |

## Federal requirements and evidence (added November 2, 2026)

New section before Dangers: 13 rows, one per Lab 1 and Lab 2 scripted step or kit output file, plus one row for the FedRAMP Marketplace listings. Which output supports which control is labeled design guidance in the chapter.

| # | Claim (short) | Where | Verdict | Source |
|---|---|---|---|---|
| 1 | Every control cited is in the SP 800-53B Moderate baseline: AC-2, AC-3, AC-6, CA-7, CM-2, CM-6, IA-5, SA-11, SA-9, SR-3 | Federal requirements and evidence | verified | NIST OSCAL `NIST_SP-800-53_rev5_MODERATE-baseline_profile.json`, release 5.2.0, last modified 2026-10-22, downloaded and parsed November 2, 2026 |
| 2 | Every indicator cited exists with the name given: KSI-CMT-VTD, KSI-IAM-ELP, KSI-IAM-SNU, KSI-MLA-EVC, KSI-SCR-MIT, KSI-SVC-ACM | Federal requirements and evidence | verified | fedramp.gov/2026/reference/key-security-indicators, read November 2, 2026 (latest changelog entry 2026-10-13); all were already cited in the repository, none is new |
| 3 | Indicator pairings with controls follow the repository's verified mappings | Federal requirements and evidence | carried from verified sources | Book 04, Chapter 10; Book 02, Chapter 10; Book 05, Chapter 10; Book 13, Appendix A and Chapter 04; Book 14, Chapter 03 |
| 4 | FedRAMP Marketplace listings, status, class and impact level | Federal requirements and evidence | verified | `products.json`, `last_change` 2026-11-01T05:02:56Z, downloaded and parsed November 2, 2026 |
| 5 | KSIs are provider-side; the agency doesn't report them | Under the table | carried from verified source | Book 00, Appendix B |
| 6 | BOD 25-01's required Microsoft Entra ID configurations are assessed against Conditional Access policies | Federal requirements and evidence | carried from verified source | Book 02, Appendix A, and its CISA required-configurations note (read Oct 21 and Oct 26, 2026) |

## Lab 2 commands for the portal steps, November 27, 2026

Each Lab 2 step that was done only in a portal or by hand now has a command block, with the portal path kept as the alternative. Learn pages opened on November 27, 2026 with the web fetch tool (the Microsoft Learn MCP tools weren't available in this session). Nothing was run against a tenant or subscription: the commands are checked against the pages, not executed, except the validation kit catalog call in Chapter 09, which was run on the kit's own files.

| # | Claim (short) | Where | Verdict | Source |
|---|---|---|---|---|
| 1 | `az ad sp create-for-rbac --create-cert` prints `fileWithCertAndPrivateKey`; without a role and scope the service principal has no access; it can modify an app with the same display name | Lab 2, step 1 | verified | Learn, Use an Azure service principal with certificate-based authentication; Create Azure service principals using the Azure CLI |
| 2 | PEM to certificate store: the PowerShell lines are the ones verified locally for *Microsoft Automation, Module 4* (Unit 9 step 4) | Lab 2, step 1 | carried from verified source | `docs/training/_verification/ms-automation-arc.md`, claim 65 |
| 3 | Graph PowerShell app-only sign-in by thumbprint, certificate in the user's store | Lab 2, step 1 | verified | Learn, Use app-only authentication with the Microsoft Graph PowerShell SDK |
| 4 | An app role assignment grants an application permission; `Application.Read.All` and `AppRoleAssignment.ReadWrite.All`; not reviewed, effective immediately | Lab 2, step 2 | verified | Learn, Grant or revoke API permissions programmatically |

## Re-check, December 10, 2026: the Microsoft 365 GCC package

| Claim | Where | Verdict | Source |
|---|---|---|---|
| Microsoft 365 GCC's FedRAMP package is MSO365MTA, FedRAMP Certified, Class D, certification date October 19, 2026, 99 authorizations; the Class C package MSO365MT is no longer listed | Every sentence and footnote that named MSO365MT at Class C | corrected | FedRAMP Marketplace `products.json`, `last_change` 2026-12-10T05:01:55Z (MSO365MTA record, `event_log` ending "Status changed from FedRAMP In Process to FedRAMP Certified" on 2026-10-19; no MSO365MT record); <https://www.fedramp.gov/marketplace/products/MSO365MT/> returns 404 and <https://www.fedramp.gov/marketplace/products/MSO365MTA/> returns 200; Microsoft Learn, "FedRAMP" (updated Nov 16, 2026): "Microsoft 365 U.S. Government (GCC and GCCH) have FedRAMP Class D Certifications" |
