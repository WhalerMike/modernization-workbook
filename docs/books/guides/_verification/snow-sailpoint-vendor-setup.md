# Verification — Guide: ServiceNow and SailPoint, Click by Click

New page, November 28, 2026. Mike asked: "For the ServiceNow and Sailpoint tasks, please give as much detail as possible from the vendors documents on exactly how to integrate them from end to end. Use as many screenshots and exact verbage as possible." Asked where it should go and what it covers, he chose a companion guide linked from Steps 3–5 of the Ticket-to-Machine guide, covering the Ticket-to-Machine integration and the managed service account flow.

**Copyright limit, told to Mike before writing.** SailPoint's and ServiceNow's documentation isn't openly licensed, so the page copies neither their screenshots nor their prose: it paraphrases, keeps exact UI labels (menu paths, field names, buttons), describes each vendor screenshot and links the page. Microsoft Learn's documentation is CC BY 4.0: three Learn screenshots are reused, pinned with `scripts/learn_images/pin.py` (two new folders; one already pinned). Learn's ServiceNow tutorials were not used, because their screenshots show ServiceNow's own screens.

## What the search of current content found (origin/main, November 28, 2026)

- The Ticket-to-Machine guide (`ttm-servicenow-sailpoint.md`) names each vendor feature per gate, with footnote links, but no screens or fields. This page sits under it and links from Steps 3–5.
- Developer workbook Chapter 02 already covers the ServiceNow integration users and their inbound OAuth client-credentials integrations (Machine Identity Console, the older system property); Chapter 03 the ISC API clients and scopes; the kit README the finding table, the endpoint and the workflow file. This page links to them and doesn't repeat them. No conflict: the scope names (`sp:workflow:read`, `sp:workflow:manage`) and the Machine Identity Console path match.
- Chapter 04's Lab 2 turns on Native Change Detection through the API; this page gives the UI path and links the lab.
- The service accounts guide's enforcement table (rows 1, 2 and 6) and the request pack's "SailPoint calling the same rules" (WD-174) already plan the form rules and the *Access Request Submitted* workflow, and already note that the trigger page doesn't say whether it fires on a machine account request (service accounts guide) and doesn't list form field names (request pack). This page's Part D adds the screens and two findings (below); it doesn't change the recommended design.
- Book 02 lists Account Operators among the privileged groups the forest assessment counts; Part A's note on SailPoint's Account Operators baseline follows it.
- Nothing in the workbook covered the virtual appliance, IQService, SailPoint's three ServiceNow apps, Service Desk status mapping, the Entra spoke's connection screens, change models' mandatory-field transitions, or Parameter Storage.

## New findings raised with Mike

1. **HTTP Request credentials in a FedRAMP tenant.** Since March 2026 new HTTP Request actions take credentials only from Parameter Storage, which a SailPoint Community blog says isn't available in FedRAMP environments; Parameter Storage's help page says it runs only in regions with Nitro Enclaves. The kit's workflow file uses the older inline OAuth fields. Whether a FedRAMP tenant still offers them wasn't found. This affects Gate 4's workflows and WD-174's pre-approval workflow.
2. **The pre-approval trigger's input.** The *Access Request Submitted* trigger's documented input has no form answers, and a machine account creation request is an account request approved through the subtype's Approval Settings. What SailPoint documents the trigger firing on is the request for the creation entitlement. Part D says to rely on the form rules and the pipeline's check until a sandbox test settles it.
3. **SailPoint's AD connector can create a gMSA itself** (object type `msDS-GroupManagedServiceAccount`, through IQService). In the recommended design the pipeline creates it (WD-163); the page names the connector as the alternative.

## Claims and sources

| # | Claim (short) | Where | Verdict | Source |
|---|---|---|---|---|
| VS-01 | Only Privileged Role Administrator can consent to Microsoft Graph application permissions | A2 | supported by the source (conflicts with the permissions quickstart's sign-in role; listed under disagreements) | Learn, "Grant tenant-wide admin consent" |
| VS-02 | Entra connector Graph permissions by feature; JWT certificate credentials recommended; default endpoints worldwide | A2, A3 | supported by the source | SailPoint, Entra SaaS "Prerequisites" |
| VS-03 | GCC uses the worldwide Graph endpoints | A3, C1 | supported by the source | Learn, "Microsoft Graph national cloud deployments" |
| VS-04 | VA sizing, ports, FedRAMP allow-list, `-t govcloud` bootstrap, pairing within 4 hours, FIPS irreversible | A4 | supported by the source (screenshot shows `-t dev`; listed under disagreements) | SailPoint, VA requirements and deployment |
| VS-05 | IQService TLS-only install, client authentication, gMSA can't be the client-authentication user | A5 | supported by the source (service name differs between pages) | SailPoint, IQService pages |
| VS-06 | AD connector gMSA as its own account: SASL only, port 389 non-TLS, port 88 | A6 | supported by the source | SailPoint, "Using a gMSA Account" |
| VS-07 | No built-in `employeeId` identity attribute; `identificationNumber` is the employee number | A7 | supported by the source | SailPoint, identity profiles and search attributes |
| VS-08 | Native Change Detection finds changes only on aggregation; Admin user level per the API spec | A8 | supported by the source (UI checkbox labels not confirmed) | SailPoint help; API spec |
| VS-09 | Government Store apps aren't accredited; customer security review; two business days after licence | B1 | supported by the source | ServiceNow regulated-environment pages |
| VS-10 | Whether SailPoint's apps are on the government Store | B1 | open: the Store renders with JavaScript | — |
| VS-11 | Service Catalog 5.4 status by five ISC event subscriptions to `isc_event_processor` | B5 | supported by the source | SailPoint, Service Catalog connection parameters |
| VS-12 | Service Desk: Service Request and Incident only; 1.0.8 for request items; status mapping to Committed, Queued, Failed | B6 | supported by the source (request-item state numbers unnamed) | SailPoint, Service Desk pages |
| VS-13 | New HTTP Request actions use Parameter Storage; not available in FedRAMP | B4 | supported by a SailPoint Community blog, not documentation; open for the inline form | SailPoint Community; Parameter Storage help |
| VS-14 | Workflows are created disabled and tested only while disabled | B4 | supported by the source | SailPoint API specification |
| VS-15 | Entra spoke actions' Graph permissions; Reset Password not for federated users; **AzureAD** alias at graph.microsoft.com | C1 | supported by the source (client-credentials switch in KB0993701, not read) | ServiceNow, Entra ID spoke pages |
| VS-16 | A change model transition can require mandatory fields | D4 | supported by the source (no Implement example) | ServiceNow, "Configure change model states" |
| VS-17 | Validation Regex only on Single Line Text variables | D4 | supported by the source | ServiceNow, Service Catalog variable page |
| VS-18 | Access Request Submitted: 10-second sync, async deadline default 1 hour, one subscription; input without form answers | D3 | supported by the source | SailPoint Developer trigger pages; "Using Event Triggers" |
| VS-19 | Account Operators can't create gMSAs by default; KDS root key wait up to 10 hours | D5 | supported by the source | Learn, gMSA pages |
| VS-20 | SailPoint's AD connector creates `msDS-GroupManagedServiceAccount` objects | D5 | supported by the source | SailPoint, AD provisioning and machine account attributes |

Not run: there's no test tenant. Every step is from the vendor pages, read November 28, 2026.

## Revision 2026-11-30 — D5's create matches the recommended standard

The new gMSA command test (`scripts/tests/test_gmsa_commands.py`) found D5's `New-ADServiceAccount` without the standard's OU, AES256 and 30-day interval: it was Learn's minimal form, with its own placeholder names, though the text says the pipeline runs it. D5 now shows the standard's create for an account with no SPN, with the service accounts guide's placeholders, and links the one-time KDS setup instead of repeating `Add-KdsRootKey`. Claim VS-19 (Account Operators and the 10-hour wait) is unchanged.
