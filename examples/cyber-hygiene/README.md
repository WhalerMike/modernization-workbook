# Cyber Hygiene scope attestation

BOD 26-04, required action 4.2 asks every federal civilian agency, once a quarter or when CISA asks, to update and attest its publicly exposed IP addresses and agency-owned domain names through the Cyber Hygiene scope change process, with a list of what was added and removed since the previous quarter. This kit builds that list from the sources each team keeps, checks it, compares it with last quarter's and with the scope CISA scans today, and records it as evidence. It is the code behind the quarterly attestation in [Book 12, Chapter 06](../../docs/books/b12-security-operations/06-vulnerability-management.md#b12-06-cyber-hygiene).

- **Read only, and it sends nothing.** The kit reads CSV files and, if you give it one, the Azure security kit's exposure register. It never connects to a network, a tenant or CISA. The CISO, or the official the CISO names, approves the list, and it goes to CISA through the scope change process. CISA's public pages don't publish that process's steps: get them from `vulnerability@cisa.dhs.gov`.
- **Agency addresses and domains, not the provider's.** An address that a provider shares among many customers (a content delivery network edge, Azure Front Door) is left out, and the agency's domain that points at it is attested instead. That is the workbook's recommendation; CISA's pages don't address it.
- **Illustrative.** Tested against fictional Contoso fixtures (documentation addresses and `.example` names), not against a live estate. It needs PowerShell 7.1 or later and, for the tests, Pester 5. Nothing else.

## Layout

```
Invoke-CyhAttestation.ps1           build one quarter's list: attestation.csv, changes.csv, findings.csv/.json, summary.md, manifest.json
Invoke-CyhEvidence.ps1              record an attestation folder as evidence; -Check verifies the folder and the quarter
config/rules.json                   every finding the kit can report, its severity and its source
config/requirements.json            BOD 26-04 action 4.2, each step's SP 800-53 controls and KSIs, and the quarterly package
powershell/CyberHygiene/            the module
templates/                          the source, change-reasons and CISA-scope files to fill at work
copilot-prompts.md                  prompts for Microsoft 365 Copilot Chat to turn exports into the source files
tests/                              Pester 5
tests/fixtures/q3, q4               two quarters of fictional sources; q4-azure-register.json, a fictional Azure register
tests/fixtures/inputs/              a fictional CISA scope list and change reasons
```

## What the kit reads

Each team fills one copy of [`templates/exposed-scope.template.csv`](templates/exposed-scope.template.csv) from its own system, and every copy goes in one folder:

| Column | What goes in it |
|---|---|
| `type` | `ip` (an address or a CIDR range, IPv4 or IPv6), `domain` (an agency-owned registered domain) or `hostname` (a name the kit checks is under a listed domain; it isn't attested itself) |
| `value` | The address, range, domain or host name |
| `owner` | The team that answers for it |
| `source` | Where the row came from: the edge firewall, IPAM, the registrar, a cloud inventory |
| `hosting` | `agency` (the default), `provider-shared` (left out; its domain is attested) or `third-party` (a contractor or provider hosts it for the agency) |
| `system`, `notes` | Optional |

Book 12, Chapter 06 names the [sources and their owners](../../docs/books/b12-security-operations/06-vulnerability-management.md#the-quarterly-attestation). Three other files are optional:

- `-AzureRegisterPath`: the Azure security kit's `exposure/register.json` ([Building Azure Security](../azure-security/README.md)). Its public IPs become `ip` rows; its Front Door and application gateway names become `hostname` rows, Front Door as provider-shared.
- `-CisaScopePath`: a CSV with one `value` column, copied from the Attachment section of the latest weekly Cyber Hygiene report, which lists the addresses CISA most recently had attested ([`templates/cisa-scope.template.csv`](templates/cisa-scope.template.csv)).
- `-ChangeReasonsPath`: why each addition or removal happened, with its change ticket ([`templates/change-reasons.template.csv`](templates/change-reasons.template.csv)).

## Findings

| Rule | Severity | What it means |
|---|---|---|
| CYH-01 | Fail | A row has no owner |
| CYH-02 | Fail | A value isn't a valid address, range, domain or host name for its type |
| CYH-03 | Fail | The same value comes from two sources with different owners |
| CYH-04 | Fail | A private, shared or reserved address is in the list |
| CYH-05 | Info | A provider-shared address is left out; the agency's domain is attested instead |
| CYH-06 | Fail | A host name isn't under any agency-owned domain in the list |
| CYH-07 | Warn | CISA scans it today, but no source lists it and no removal is recorded |
| CYH-08 | Info | In the list but not in CISA's scope: this update adds it |
| CYH-09 | Warn | An addition or removal has no recorded reason |
| CYH-10 | Warn | A third party hosts it: confirm the provider reports vulnerability status to the agency |

A Fail means the list isn't ready to approve: the script exits with code 1 and the evidence step records the run as Fail. Explain each Warn in the cover note, `summary.md`, which also carries the approval lines a person fills in. Domains are compared with CISA's scope only when the scope file lists domains.

## Lab 1: fixtures, no network

From `examples/cyber-hygiene`, in PowerShell 7 with Pester 5. Run the tests:

```powershell
Invoke-Pester -Path tests
```

Expected output ends with:

```
Tests Passed: 34, Failed: 0, Skipped: 0, Inconclusive: 0, NotRun: 0
```

Build last quarter's list:

```powershell
./Invoke-CyhAttestation.ps1 -SourcePath tests/fixtures/q3 -Quarter 2026-Q3 -OutputPath out/q3 -AsOf 2026-09-21T15:00:00Z
```

Expected output:

```
2026-Q3: 6 addresses and ranges, 3 domains (0 host names checked, 0 left out)
Findings: 0 Fail, 0 Warn, 0 Info
Result: Pass. Written to out/q3: attestation.csv, changes.csv, findings.csv, findings.json, summary.md, manifest.json
The list is a map of the attack surface: keep it inside the boundary, never in a public repository.
```

Build this quarter's, with the Azure register, last quarter's list, CISA's scope and the change reasons:

```powershell
./Invoke-CyhAttestation.ps1 -SourcePath tests/fixtures/q4 -AzureRegisterPath tests/fixtures/q4-azure-register.json -Quarter 2026-Q4 -OutputPath out/q4 -PreviousPath out/q3/attestation.csv -CisaScopePath tests/fixtures/inputs/cisa-scope.csv -ChangeReasonsPath tests/fixtures/inputs/change-reasons.csv -AsOf 2026-12-18T15:00:00Z
```

Expected output:

```
2026-Q4: 7 addresses and ranges, 3 domains (3 host names checked, 1 left out)
Since the previous quarter: 3 added, 2 removed
Findings: 0 Fail, 2 Warn, 4 Info
  CYH-09 Warn 198.51.100.64: Added since the previous quarter with no reason in the change-reasons file
  CYH-10 Warn 198.51.100.64: hosted by a third party (Benefits enrollment (contractor-hosted)): confirm in its contract that the provider reports vulnerability status to the agency
Result: Pass. Written to out/q4: attestation.csv, changes.csv, findings.csv, findings.json, summary.md, manifest.json
The list is a map of the attack surface: keep it inside the boundary, never in a public repository.
```

The mail gateway's address left the list with a recorded reason, so it isn't flagged although CISA still scans it; the update removes it. The content delivery network address is left out (CYH-05), and the three host names are under listed domains. Record both quarters and check the evidence:

```powershell
./Invoke-CyhEvidence.ps1 -EvidencePath out/evidence -RunPath out/q3 -AsOf 2026-09-22T15:00:00Z
./Invoke-CyhEvidence.ps1 -EvidencePath out/evidence -RunPath out/q4 -AsOf 2026-12-19T15:00:00Z
./Invoke-CyhEvidence.ps1 -EvidencePath out/evidence -Check -Package quarterly -Quarter 2026-Q4
```

Expected output of the check:

```
SUMS         Pass  15 files match SHA256SUMS
CHAIN        Pass  2 records, chain unbroken
STEP-ATTEST  Pass  a passing record covers it for 2026-Q4
```

## Lab 2: your own quarter, at work

`<sources-folder>` holds the filled source files, `<last-quarter>` is last quarter's output folder, and `<evidence-folder>` is a protected folder inside the boundary. Keep every one of them on agency storage, outside any repository:

```powershell
./Invoke-CyhAttestation.ps1 -SourcePath <sources-folder> -Quarter <yyyy-Qn> -OutputPath <output-folder> -PreviousPath <last-quarter>/attestation.csv -CisaScopePath <cisa-scope-file> -ChangeReasonsPath <change-reasons-file>
./Invoke-CyhEvidence.ps1 -EvidencePath <evidence-folder> -RunPath <output-folder>
./Invoke-CyhEvidence.ps1 -EvidencePath <evidence-folder> -Check -Package quarterly -Quarter <yyyy-Qn>
```

Add `-AzureRegisterPath <register.json>` if the Azure security kit runs at the agency. The first quarter has no `-PreviousPath`; its list is the baseline the next quarter's changes are counted from.

## Federal requirements and evidence

| Step | Directive | NIST SP 800-53 Rev. 5 | KSIs | What the ISSO keeps |
|---|---|---|---|---|
| Attest | BOD 26-04, action 4.2 | CM-8, RA-5, SC-7, CA-7 | KSI-PIY-GIV, KSI-SCR-MON, KSI-CNA-ULN, KSI-SVC-EIS, KSI-MLA-EVC | `attestation.csv`, `changes.csv`, `findings.csv`, the approved `summary.md`, CISA's acknowledgment |
| Evidence | | AU-9, CA-7 | KSI-MLA-OSM, KSI-MLA-EVC | `records/`, `records.csv`, `SHA256SUMS` |

The KSIs are those [Book 13, Appendix A](../../docs/books/b13-governance/appendix-a-requirements-mapping.md) lists for each control. KSIs are FedRAMP 20x indicators for cloud service providers; the agency lines its own evidence up with them and doesn't report them. The kit's output supports the directive action and these controls; the agency attests to CISA, and its assessor decides whether a control is satisfied.

## Your estate stays at work

The kit ships fictional fixtures and neutral templates. Your source files, lists and evidence are a map of the agency's internet-facing attack surface: run the kit at work, keep its output on agency storage, and never put it in a public or personal repository. [`copilot-prompts.md`](copilot-prompts.md) has prompts for Microsoft 365 Copilot Chat to help turn each team's export into a source file there.
