# Start Kit: read-only estate assessment

> **Status: illustrative. Unit-tested against fixtures, not proven against a live estate.**
> These scripts are the executable starting point for the read-only assessment in [Book 00, Chapter 08](../../docs/books/b00-orientation/08-pre-flight-and-assessment.md) and the estate discovery in [Book 06, Runbook R02](../../docs/books/b06-data-platform/r02-estate-discovery-and-consolidation-gate.md). They follow the discipline in [Book 01, Chapter 10](../../docs/books/b01-transformation-arc/10-analyzing-the-estate.md): read-only by policy, least privilege in two tiers, provenance on every run. Review every function, sign the modules, and run them first in a test forest. They aren't an endorsement by any agency, and no agency has adopted them.

**Download:** [start-kit.zip](https://whalermike.github.io/modernization-workbook/downloads/start-kit.zip), rebuilt from this folder on every site deploy. **Source:** [examples/start-kit](https://github.com/WhalerMike/modernization-workbook/tree/main/examples/start-kit). The relative links below to the books work in the repository; from the zip, open them on the [workbook site](https://whalermike.github.io/modernization-workbook/). The zip also holds a plain-text copy of every script, module, fixture and test, named with `.txt` added (`Invoke-FMPStartKit.ps1.txt`), for tools such as Microsoft 365 Copilot and mail systems that refuse `.ps1` files. The copies are identical to the originals; run the originals.

## What it counts

One run produces a one-page summary (`Summary/StartKitSummary.md`) with these counts, each traced to the file it came from. A count whose source couldn't be collected says *not collected*, never zero.

| Count | From | Book 00 domain or Book 01 stream |
|---|---|---|
| Domains, domain controllers, sites | `Get-FMPForestTopology` | Forest topology (stream 1) |
| Trusts (unique pairs, and how many are external) | `Get-FMPTrustMap` | Trust relationships (stream 1) |
| Organizational units, and their delegations | `Get-FMPOUHierarchy` | OU hierarchy; ACL and delegation (stream 2) |
| Group Policy Objects, with empty, unlinked and conflicting ones | `Get-FMPGPOInventory` | GPO inventory (stream 7) |
| Users and enabled users; privileged and orphaned `adminCount` accounts | `Get-FMPUserInventory` | User objects (stream 3) |
| Groups, empty groups, circular nesting | `Get-FMPGroupInventory` | Group memberships (stream 6) |
| Computers by operating system, servers, stale computers, delegation | `Get-FMPComputerInventory` | Computer objects (stream 4) |
| Service accounts (users with SPNs, MSAs, gMSAs) | `Get-FMPUserInventory` | Service accounts (stream 5) |
| **Unconstrained Kerberos delegation** on computers (domain controllers excluded) and on user and service accounts; constrained delegation on accounts; privileged users whose credentials can be delegated (neither marked sensitive nor in Protected Users); and the SQL Server instances whose host or service account has unconstrained delegation | `Get-FMPComputerInventory`, `Get-FMPUserInventory`, `Get-FMPStartKitSummary` | Service accounts and delegation (stream 5); Book 02 Chapter 08; Book 06 Runbook R06 |
| Service principal names, duplicates and orphans, forest-wide, each orphan with its reasons: disabled, no recent logon, or a host with no computer object and no DNS record | `Get-FMPKerberosSpnMap` | Kerberos SPN map (stream 11) |
| **Servers and the services on them**: each service's logon account, start mode, state and path, the domain and managed service accounts each server depends on, and the servers that couldn't be read (Tier B, or `-ServerServices`) | `Get-FMPServerServiceInventory` | The server-to-service crosswalk: service accounts (stream 5) |
| LDAP clients binding unsigned or in clear text (Tier B) | `Get-FMPLdapBindingEvent` | LDAP bindings (stream 11) |
| DNS zones, stale records, DC locator records | `Get-FMPDNSAssessment` | DNS infrastructure (stream 8) |
| DHCP servers and scopes, reservations, failover (Tier B) | `Get-FMPDHCPInventory` | DHCP (stream 9) |
| Enterprise CAs, certificate templates, ESC1, ESC2, ESC4 and ESC6 | `Get-FMPPKIAssessment` | PKI and AD CS (stream 10) |
| Each template's starting class (MIGRATE, BRIDGE, RETAIN, RETIRE) from Book 07, Appendix B, for its owner to confirm | `Get-FMPTemplateClassification` | Book 07, Chapter 02 |
| Each enterprise CA's CRL and AIA locations: whether the certificates it issues carry an HTTP location, as Entra certificate-based authentication and a Cloud PKI BYOCA issuing CA need, and its key size and signature hash | `Get-FMPCAPublicationReview` | Book 07, Chapter 04 |
| Strong certificate mapping (KB5014754): each account's `altSecurityIdentities` forms, strong or weak; the KDC's events 39, 40 and 41 on each domain controller (41, 48 and 49 on Windows Server 2008 and 2008 R2); the CAs in the NTAuth store (Tier B for the events) | `Get-FMPCertificateMappingReport` | Book 07, Chapter 06 |
| CRL freshness and size: each downloaded CRL's issuer, next update, hours left and revoked entries, against Entra ID's 20 MB limit for interactive sign-in | `Get-FMPCrlReport` | Book 07, Chapters 07 and 08 |
| What each CA's database still holds, from `certutil -view` exports: unexpired certificates per template, those expiring soon, the last expiry, and whether a retiring CA's final CRL outlasts it | `Get-FMPIssuedCertificateReport` | Book 07, Chapter 08 |
| Schema version and extensions | `Get-FMPSchemaExtensions` | Schema extensions (stream 1) |
| **SQL Server instances and hosts**, by version, edition, domain and authentication mode | `Invoke-FMPSqlEstateDiscovery` | Book 06, Runbooks R02 and R03 |
| **NPS servers, RADIUS clients, network and connection request policies**, the AD groups and certificates each policy authorizes against, and the KB5040268 hardening state | `Invoke-FMPNpsInventory` | RADIUS and NPS inventory (Book 00 Chapter 08, M-009; Book 02 Chapter 04, DM_030; Book 09 Chapter 07) |
| **Transaction profiles**: measured round trips per business transaction for each application proposed to move away from its data, what they cost at the target round-trip time, and which applications clear the separation gate | `Invoke-FMPTransactionProfile` | Transaction profiling (Book 01 Chapter 10; Chapter 07's co-location rule; Chapter 11's gated actuation) |
| **Attribute survey**: users surveyed, the enterprise person key's fill rate, keys held twice, value-quality findings by rule, free extension attribute slots | `Get-FMPAttributeSurvey` | Attribute-Driven Migration, Gates 0 and 1 (A1.1) |
| **Migration waves**: waves, users placed, users and assets left out by reason | `Get-FMPWaveList` | Attribute-Driven Migration, Gate 8 (A8.1) |

### How it counts SQL Server

No single instrument finds every instance ([Runbook R02](../../docs/books/b06-data-platform/r02-estate-discovery-and-consolidation-gate.md#step-1--build-the-estate-inventory-read-only)), so the kit fuses three independent signals and says, for every instance, which ones saw it:

1. **SPN.** Every `MSSQLSvc` service principal name in every domain of the forest. `MSSQLSvc/host:1433` is a TCP registration, `MSSQLSvc/host:SALES` a named instance, `MSSQLSvc/host` the default instance.
2. **Directory.** Computer objects and service accounts whose name or description contains `sql` (change it with `-NameHint`), and the computers allowed to use a SQL-named gMSA. Host-level only: a candidate host no other signal confirms is listed in `CandidateHosts`, not counted.
3. **Network.** With `-ProbeNetwork`, the SQL Server Browser on UDP 1434 of every host the first two signals found plus `-TargetServers`; with `-ProbeAllServers`, every enabled Windows Server computer too. With `-UseDbatools`, dbatools' `Find-DbaInstance` does this instead, if it's installed; it's never required. Neither logs in to SQL Server.

Instances are keyed on host and instance name, so one seen three times counts once. `SourcesAgree` is `Yes` when every signal that ran saw the instance on the same port; `SourceNotes` says what differs (*Not found by Network*, *Port differs*, *Version differs*). An instance found only by the network signal is usually an Express edition an installer dropped; one found only by an SPN is often a decommissioned host.

With `-QueryInstances`, each instance is then read with SELECT-only T-SQL over Windows authentication and `ApplicationIntent=ReadOnly`: version, edition, authentication mode, logins by type (`SQL_LOGIN`, `WINDOWS_LOGIN`, `WINDOWS_GROUP`, external), whether `sa` is enabled, databases, last user access from `sys.dm_db_index_usage_stats` with the engine start time beside it, and linked servers. `Get-FMPSqlQueryCatalog` prints every statement the kit can send. Field names match Runbook R03's audit (`ServerName`, `InstanceName`, `DiscoveryMethod`, `SQLVersion`, `SQLVersionMajor`, `SQLEdition`, `AuthenticationMode`, `SQLLogins`, `WindowsLogins`, `LinkedServers`), and each instance gets Runbook R02's first-pass gate: **retire** when no user database has been touched in `-ZombieThresholdDays` (default 400) *and* the engine has been up that long, otherwise **retain** for SQL Server 2022 or later, **consolidate** for earlier engines, and **review** when the version is unknown. The architects confirm or override every row.

### How it inventories RADIUS and NPS

Book 02 Chapter 04 rates RADIUS and NPS critical (DM_030): if NPS goes before its replacement is validated, nobody connects. Book 09 Chapter 07 explains why: network policies authorize by the AD group membership of the user or computer, and EAP-TLS trusts certificates that map to AD objects. The kit inventories exactly that dependency.

1. **Find the servers.** Every computer in each domain's *RAS and IAS Servers* group (RID 553), where registering NPS in a domain puts it; Routing and Remote Access servers are in the same group, so membership marks a candidate and a readable configuration confirms NPS. Add servers registered nowhere with `-NpsServers`, and configuration exports already on disk with `-NpsConfigPath` (Book 09 keeps paired servers in step by export and import, so they usually exist).
2. **Read each one.** The NPS configuration store, `%windir%\System32\ias\ias.xml`, over the admin share: the store `Export-NpsConfiguration` exports, in the same XML shape. From it: RADIUS clients (address, vendor, enabled, whether Message-Authenticator is required), network policies (order, grant or deny, the group SIDs and NAS port types in their conditions, authentication methods, EAP types), connection request policies (Windows or forwarded, and to which remote RADIUS server group), and the remote RADIUS servers themselves. Then the computer's certificate store, for the certificates the EAP settings name; the System log, for KB5040268 events 4418 to 4421; and `HKLM\SYSTEM\CurrentControlSet\Services\AuthSrv\Parameters`, for extension DLLs such as the Microsoft Entra multifactor authentication NPS extension.
3. **Resolve the groups.** Each group SID is resolved through the domain whose SID prefixes it; one from outside the assessed forest is listed as such. `PolicyGroups.csv` is the map Book 02 Chapter 04 asks for: every NPS policy to the AD groups it depends on.
4. **Flag what Book 09's rules ask for.** Shared secrets under 32 characters (`-SecretMinLength`); one secret used by more than one RADIUS client; clients and remote servers that don't require Message-Authenticator; granting policies that allow PAP, CHAP or MS-CHAP (the Blast-RADIUS exposure); KB5040268 protections reported in Disable or Audit mode by event 4421, and how much traffic events 4419 and 4420 say enforcement would drop; policy certificates expiring within 60 days; fewer than two servers read.

**Shared secrets never leave memory.** `ias.xml` holds them in clear text. The kit replaces each one, as it parses, with its length and an HMAC under a key generated for the run and never written, and writes only the length and a label (`secret-1`, `secret-2`) that shows which clients share one. No secret, and no hash that could be tested against a guess, reaches any file; a test checks every output file for the fixture secrets.

### How it builds transaction profiles

[Book 01, Chapter 07](../../docs/books/b01-transformation-arc/07-compute-transformation.md#where-compute-runs) keeps an application's compute beside its authoritative data until profiling shows its round trips have been reduced: every synchronous call pays the network's propagation delay once, so separating an application from its data multiplies that delay by the number of calls. [Chapter 10](../../docs/books/b01-transformation-arc/10-analyzing-the-estate.md#profiling-transactions-before-separation) makes the profile an assessment job, and [Chapter 11](../../docs/books/b01-transformation-arc/11-analysis-plan-delivery.md) won't approve a separation without it. Nothing in a directory says which applications are chatty, so this part starts from the team's own list rather than from discovery.

1. **List the transactions.** One row per business transaction in `TransactionCatalog.csv`: the application, the transaction, the authoritative store, the round-trip time the application sees today (`CurrentRttMs`), the round-trip time it would see after separation (`TargetRttMs`), and the network wait the transaction can afford (`BudgetMs`). A run without `-TransactionCatalog` writes `transaction-profiles\TransactionCatalog.template.csv` with every column and one example row.
2. **Measure the round trips** while someone runs the transaction, in whichever of three ways fits:
   - **A packet capture**, the most exact. Capture on the application host while the transaction runs (the kit doesn't capture: installing a capture driver or starting a trace is a change on that host, made under the agency's change control), export the packet fields with tshark, and name the export in the catalog's `BaselineCapture` or `ReducedCapture` column with the store's address and port. `ConvertFrom-FMPPacketCapture` counts, per TCP connection, each client request the store answered (a request or response spread over several packets counts once) plus one per new connection for the TCP handshake, and takes today's round-trip time from the handshakes. It works for any protocol: SQL Server, Oracle, LDAP, HTTP.
   - **SQL Server's own counters.** `Measure-FMPSqlRoundTrip` polls `sys.dm_exec_connections` with one SELECT while an operator runs the transaction, and counts the network reads on the application's connections, picked out by host, program, login or client address. No capture, no agent, no change on the server; it needs `VIEW SERVER STATE`.
   - **A figure from a tool you already run**, such as an APM transaction trace, entered in `BaselineRoundTrips` or `ReducedRoundTrips` with the tool named in `DeclaredMethod`. A figure whose method is *Estimate* or blank is ignored and flagged: Book 01 asks for round trips "measured, not estimated".
3. **Reduce, and measure again.** Name the techniques used in `Techniques` (Book 01's six: `Aggregation`, `Asynchronous`, `Caching`, `Batching`, `ConnectionPooling`, `AtomicCalls`) and record the new measurement as the reduced phase.
4. **Apply the gate.** The network wait after separation is the round trips times `TargetRttMs`; the round trips the transaction can afford are `BudgetMs` divided by `TargetRttMs`, rounded down. A transaction passes when its measurement after reduction fits (*Reduced*), or when its baseline already fits and there's nothing to reduce (*WithinBudget*). It's blocked when it has no measured baseline (*NotProfiled*), when it's over budget and not yet reduced (*NotReduced*, with the number of round trips to remove), when it's still over after reduction (*ReducedOverBudget*), or when its catalog row lacks a target or a budget (*Incomplete*). An application clears the gate in `SeparationGate.csv` only when every one of its transactions passes.

The budget and the target round-trip time are the agency's decisions, not the kit's: the budget comes from the application owner's response-time requirement, and the target from where the application would run ([Book 09, Chapter 01](../../docs/books/b09-network/01-why-physics-decides-the-architecture.md) has the physics, [Chapter 13](../../docs/books/b09-network/13-sequencing-cost-and-evidence.md) how to measure it). `Measure-FMPTcpRoundTrip` times TCP connection setup to a port, from wherever it runs; run it from the application host for today's figure and from the target location for the other.

### How it surveys attributes and builds waves

The [Attribute-Driven Migration implementation guide](../../docs/books/guides/attribute-driven-migration-implementation.md) reads the enterprise person key and the coded slots at Gate 0, inventories them at Gate 1 (task A1.1: how fully each attribute is populated, and which `extensionAttribute` slots are free) and writes each wave as an attribute query at Gate 8 (A8.1). `Get-FMPAttributeSurvey` and `Get-FMPWaveList` do the reading and the wave arithmetic. Nothing is written to the directory.

1. **Ask the schema what the Global Catalog holds.** The Global Catalog has every user of every domain tree, but only the attributes in the partial attribute set. Learn's schema reference lists `employeeID`, `employeeType` and `department` as *not* in the Global Catalog by default and `manager` as in it ([Employee-ID](https://learn.microsoft.com/windows/win32/adschema/a-employeeid), [Employee-Type](https://learn.microsoft.com/windows/win32/adschema/a-employeetype), [Department](https://learn.microsoft.com/windows/win32/adschema/a-department), [Manager](https://learn.microsoft.com/windows/win32/adschema/a-manager); read October 31, 2026). Exchange's schema preparation adds attributes, and an agency may have added `employeeID`, so the survey reads `isMemberOfPartialAttributeSet` from the schema at run time instead of assuming. `GcCoverage.csv` records the answer for every attribute.
2. **Read the Global Catalog, then the rest per domain.** One Global Catalog read per domain naming context (port 3268, found with `Get-ADDomainController -Discover -Service GlobalCatalog`, or named with `-GlobalCatalog`), for the attributes it holds. A subtree search of a parent domain on the Global Catalog also returns its child domains' users, so each read keeps only its own domain's. Then one read of each domain from its own domain controllers for the attributes the Global Catalog doesn't hold, joined on `objectGUID`. When no Global Catalog answers, every attribute is read per domain. A domain whose domain controllers refuse the read keeps what the Global Catalog gave, and its other attributes are *not collected*, never empty.
3. **Measure fill and quality.** The population is enabled users that aren't service accounts (no SPN). `FillRate.csv` gives, per domain and for the forest, how many hold each attribute. `ValueQuality.csv` has one row per value that breaks a rule:

   | Rule | Finds |
   |---|---|
   | `DuplicateKey`, `DuplicateUpn`, `DuplicateMail` | A key, UPN or mail address held by more than one account anywhere in the forest, in any state (trimmed and case-folded, as VK-HR-04 compares keys) |
   | `KeyFormat` | A key that doesn't match `-KeyPattern`, such as `'^MP\d{7}$'` |
   | `Whitespace` | Leading or trailing spaces in the key, worker type, department, coded slots, UPN or mail |
   | `CodeNotInList` | A value not on its code list (`-CodeListPath`, a CSV of `Attribute,Code`; the attribute is an export column such as `extensionAttribute10` or `EmployeeType`) |
   | `DisplayStringInCodeSlot` | A coded slot holding text with spaces: a display string where a code belongs ([Book 03, Chapter 06](../../docs/books/b03-hr-identity/06-canonical-attribute-schema.md#design-rules)) |
   | `ManagerNotFound`, `ManagerIsSelf`, `ManagerDisabled`, `ManagerHasNoKey` | A manager that isn't a surveyed user, is the account itself, is disabled, or has no key, so the HR manager link can't be built |
   | `UpnSuffixNotListed` | A UPN suffix outside `-UpnSuffix`, the suffixes routable in the tenant |

4. **Report the slots.** `SlotUsage.csv` marks each of `extensionAttribute1` to `15` *Coded* (named in `-CodedSlots`, by default 10 to 12 as in the program attribute map), *Free* (held by no account) or *InUse* (held by something else, which has to move before the slot can carry a code).
5. **Build the waves.** `Get-FMPWaveList` reads `ad-user-export.csv`. A wave plan (`-WavePlan`: `wave-plan.csv` with `WaveId`, `Attribute`, `Value`; several rows for one wave are alternatives) places each user whose attribute matches. With no plan, each organization code (`-GroupBy`, by default `extensionAttribute10`) is a candidate wave. Devices and servers (`-AssetOwnership`: `asset-ownership.csv` with `AssetName`, `AssetType`, and `OwnerEmployeeId` or `OwnerUserPrincipalName`; build it from Intune's primary user and the asset record) go with their owner. Everything left out goes to `wave-exclusions.csv` with the reason: `Disabled`, `ServiceAccount` (the non-person track moves it), `Privileged` (`adminCount` set, which overstates current privilege, so it's placed by hand; `-IncludePrivileged` keeps them), `DoNotSync`, `NoKey`, `DuplicateKey`, `NoWaveValue`, `NotInPlan` and `MoreThanOneWave`; for assets, `OwnerNotFound`, `OwnerExcluded` and `OwnersInMoreThanOneWave`.

`ad-user-export.csv` is the one AD export the other attribute tools read: the validation kit's VK-SYNC-01 (its `EmployeeId` and slot columns) and VK-SYNC-03, and the [HCM-to-Entra correlation tool](../hcm-entra/README.md). `waves.csv` is what the validation kit reads to run its HR checks on one wave. **The export holds personal data** (names, UPNs, mail, keys): keep the run folder in the access-controlled evidence store, as with `UserInventory.json`.

### How it maps servers to services

The directory says where Kerberos expects a service account (its SPNs) and, for a gMSA, which computers may retrieve its password. It doesn't say which servers actually run a service as an ordinary user account. `Get-FMPServerServiceInventory`, in the `FMPServerService` module, asks each server: `Win32_Service` read over CIM with only the properties it needs (name, display name, logon account, start mode, state, path), by WS-Management first and DCOM when WS-Management doesn't answer, each try limited by `-OperationTimeoutSec` (60). The servers come from `-ServerListPath` (a text file of names, or a CSV with a `ComputerName`, `DNSHostName` or `Name` column), or from the directory: every enabled computer whose operating system names a server.

Each service's logon account is classified (`LocalSystem`, `LocalService`, `NetworkService`, `Virtual` for `NT SERVICE\<name>`, `Local`, `Domain`, or `ManagedServiceAccount` for a domain account ending in `$`), and the domain ones are crosswalked in `ServiceAccountHosts.csv`: one row per account, with its servers and services. A server that answers neither protocol goes to `ServerServiceErrors.csv` with both errors, and the run carries on. The Non-Person Identity kit's register reads `ServerServices.csv` to fill the hosts and services of user accounts used as service accounts (`Invoke-NpiInventory.ps1 -ServiceInventoryPath`). The path of a service can hold arguments its installer put on the command line; the run folder is already handled as sensitive.

### How it assesses a finished run

`Invoke-FMPResultAssessment`, in the `FMPResultAssessment` module, reads a finished run's files, and nothing else, and writes one assessment to a separate folder (never inside the run, whose manifest hashes every file):

- `ResultAssessment.md`: the counts, the top risks (`-Top`, 10: highest severity first, then the rules with the most findings), the changes since an earlier run, where each rule's findings get fixed, and every finding by severity.
- `ResultFindings.csv`: one row per finding, with a stable `Id` (rule and object), the severity, the source file, the NIST SP 800-53 controls and FedRAMP 20x KSI its evidence supports, and its route (`RemediationPage`, `Owner`, `ReadyForClosureEvidence`), for a tracker.
- `ResultAssessment.json`: all of it, for the next tool.
- `ResultDelta.csv`, with `-BaselineRunPath`: each count before and after, and each finding that is new or resolved, matched by `Id`.

The counts are the ones a review asks for first: findings by severity; duplicate SPNs; orphan SPNs in total and by reason (disabled, no recent logon, host not found); service accounts with no host (from the server-service inventory) and with no owner (from the Non-Person Identity kit's `ownership.json`, `-NpiOwnershipPath`); computers with unconstrained delegation; stale computers. A count whose source the run didn't collect reads *not collected*, never zero. `-NpiPath` adds a Non-Person Identity kit inventory's findings. `Get-FMPAssessmentRule` lists every rule with its severity, requirements and route.

Every rule has a route in `config/finding-routes.json`: the workbook page that remediates it (a path in the workbook's repository, `page#section`; on the site, the same path ending in `.html`), more pages to read, the owner, the evidence that shows a finding is ready for closure, and quotes from the cited pages. The fields are the Zero Trust Assessment kit's (`examples/zta-results/config/finding-families.json`). A route marked `low` confidence is the nearest page where none gives exact steps; its note says why. The route says where the work lives; the owner and the assessor decide closure, never the report. `Get-FMPFindingRoute -Rule SPN-DUPLICATE` shows one.

| Rule | Severity | Finds |
|---|---|---|
| `RUN-INCOMPLETE` | High | A collector that failed: the run is partial |
| `RUN-INPUT-CHANGED` | Medium | An input file whose hash changed during the run |
| `SPN-DUPLICATE` | High | An SPN on more than one account |
| `SPN-ORPHAN-HOST` | Medium | An account's SPNs whose host has no computer object and no DNS record |
| `SPN-ORPHAN-ACCOUNT` | Low | SPNs on a disabled account or one with no recent logon |
| `DELEG-UNCONSTRAINED-HOST`, `DELEG-UNCONSTRAINED-ACCOUNT` | High | Unconstrained delegation outside the domain controllers |
| `PRIV-DELEGABLE` | High | A privileged user whose credentials can be delegated |
| `PRIV-ADMINCOUNT-ORPHAN` | Medium | `adminCount` set with no privileged group |
| `SVC-NO-HOST`, `SVC-NO-OWNER` | Medium | A service account no server read runs, or with no valid human owner |
| `SVC-SERVER-UNREACHABLE` | Info | A server whose services couldn't be read |
| `PKI-ESCALATION` | High | An AD CS escalation finding |
| `COMPUTER-STALE`, `GROUP-CIRCULAR` | Low | Stale computer objects (one finding per domain), groups nested in themselves |
| `NPI-FINDING`, `NPI-WARN`, `NPI-INFO` | High, Medium, Info | The Non-Person Identity kit's own findings, carried over |

```powershell
Import-Module .\powershell\FMPResultAssessment
Invoke-FMPResultAssessment -RunPath D:\Assessment\<this run> -BaselineRunPath D:\Assessment\<last run> -OutputPath D:\Reviews\<date>
```

### How it checks DNS readiness

[Book 08, Chapter 10](../../docs/books/b08-ddi/10-migration-sequence.md#where-each-component-goes) sorts every component of Active Directory DNS into a target, an Azure-native equivalent, a method and a risk before anything moves. `Get-FMPDnsDepartureRegister`, in the `FMPDdiReadiness` module, writes that table for one domain from the files `Get-FMPDNSAssessment` already wrote: one row per zone on the PDC emulator's DNS server (AD-integrated internal or external, file-backed, secondary, stub or conditional forwarder, GlobalNames, reverse, signed, the `_msdcs` locator zone), plus one for dynamic registration when any zone takes dynamic updates, in the chapter's words. Each row carries notes from the run: the zone's storage and dynamic-update setting, its stale records, its forwarding targets, and any readable DNS server that lacks an AD-integrated zone. The findings are Phase 1's: locator records that don't resolve, DNS servers that couldn't be read, scavenging off or not read, stale records, duplicate host names among them, and the server-level forwarders to test over DNS. AD can't say which zones the internet also sees, so a zone is internal unless `-ExternalZone` names it.

The module reads files and nothing else, so it runs on a laptop against a copied run or the fixture in `tests/fixtures/ddi`, a fictional domain the [DNS, DHCP and IPAM learning path](../../docs/training/dns-dhcp-ipam/index.md)'s labs read. It decides nothing: the architects confirm or change every row. With `-OutputPath` it writes `<OutputPath>\<domain>\DDI\DepartureRegister.csv` and `DepartureRegister.json`.

`Test-FMPDhcpEdge` applies [Book 08, Chapter 05](../../docs/books/b08-ddi/05-edge-interception-and-bypass.md#dhcp-option-6-and-rogue-dhcp) and Chapter 04's DHCP settings to the run's DHCP file. `Get-FMPDHCPInventory` reads each scope's own options as well as the server's, and each server's DNS registration settings and the name of the account it registers with (`Get-DhcpServerDnsCredential`'s user and domain names; never a password). For each scope the check takes the scope's option, else the server's, as Windows does, and reports resolvers in option 6 that aren't on `-ApprovedResolver`, servers of one scope that hand out different resolvers, an option 15 domain that isn't a zone, option 252 (WPAD), scopes in no failover relationship, servers with no dedicated registration account, failover partners that register with different accounts, and name protection off. With `-ObservedDhcpServerPath` (a CSV with an `Address` column, from DHCP snooping bindings or a discovery scan) it also lists every address seen answering DHCP that isn't an authorized server's.

`Test-FMPAddressPlan` applies [Chapter 07](../../docs/books/b08-ddi/07-cloud-private-endpoints-and-ipam.md#sdnipam-consistency-across-cloud-providers-and-vmware) and [Book 10, Chapter 06](../../docs/books/b10-cloud-boundary/06-ipam-and-network-as-code.md): the IPAM export (`Prefix`, `Name`, `Use` of `On-premises`, `Azure`, `AWS` or `OCI`) is the plan, and the run's DHCP scopes and the JSON of `az network vnet list`, `aws ec2 describe-vpcs` and `oci network vcn list` are the networks that exist. It reports networks no allocation holds, networks inside another platform's allocation, and every pair that overlaps, for IPv4 and IPv6, and places each conditional forwarder's target in the network that holds it. With `-OutputPath` it writes `address-plan\AddressPlan.csv` and `AddressPlanFindings.csv`.

`Test-FMPDdiDecommissionGate` runs [Chapter 10's Phase 5 gates](../../docs/books/b08-ddi/10-migration-sequence.md#phase-5-decommission-ad-dns-and-dhcp), each Pass, Fail or Not evidenced from its own input: the Phase 1 run against a target inventory (`Zone`, `Disposition` of `Moved`, `Retired`, `StaysOnAdDns` or `New`, `Reason`, `ChainValidates`), reconciled both ways, with signed zones held until their chain validates and the `_msdcs` zone kept where domain controllers register; the locator record history for 30 consecutive clean days from every location, restarting after a failure or a gap longer than two intervals (`-IntervalMinutes`, 15); 90 days of parallel operation; a passing failover test for the DNS resolvers and for DHCP; and no direct queries to the legacy servers in the last 7 days. `Test-FMPLocatorResolution` builds that history: it resolves Chapter 04's critical SRV records (and each site's) against each resolver with `Resolve-DnsName -DnsOnly`, read-only, and writes one CSV per check to `srv-checks\`, for a scheduled task every 15 minutes from each location.

`Get-FMPDdiEvidenceIndex` walks an evidence folder and lists every file these checks and the collectors wrote, with its kind of evidence (Book 00, Appendix D), the requirement it supports, its KSI where the workbook has a verified pairing, the Book 08 section that asks for it, its size and its SHA-256; files it doesn't recognize are listed as such, and it lists what [Chapter 11's checklist](../../docs/books/b08-ddi/11-operating-the-control-plane.md#sample-evidence-checklist) asks for that the kit can't produce (the platform's running configuration and logs, the validation matrix, the exceptions, the mapping).

## Pointing the kit at your own forest

Nothing in the kit is tied to a forest name. `contoso.example`, `child.contoso.example` and `partner.example` appear only in the test fixtures (`tests/fixtures/`) and in examples; at run time the kit asks Active Directory which forest it's in and reads every domain of it.

| You want to | Do this |
|---|---|
| Assess the forest the assessment host is joined to | Nothing: run `.\Invoke-FMPStartKit.ps1 -OutputPath <folder>`. The forest comes from `Get-ADForest`, the domains from its `Domains` list. |
| Assess only some domains | `-Domain corp.agency.example, field.corp.agency.example` |
| Assess a different forest that trusts this account | `-Forest other.agency.example` (passed to `Get-ADForest -Server`). Run from a host in that forest if the trust doesn't allow it. |
| Use a particular DNS server or DHCP server | Call the collector directly: `Get-FMPDNSAssessment -DnsServer ...`, `Get-FMPDHCPInventory -DhcpServer ...` |
| Add SQL hosts no signal finds | `-TargetServers (Get-Content .\hosts.txt)` with `-ProbeNetwork` |
| Change what the directory signal looks for | `Invoke-FMPSqlEstateDiscovery -NameHint db` (a substring of names and descriptions) |
| Change staleness and retirement thresholds | `-StaleThresholdDays 90`, `-ZombieThresholdDays 400`; `Get-FMPKerberosSpnMap -OrphanDays 180` |
| Add NPS servers outside the RAS and IAS Servers groups | `-NpsServers nps01.corp.agency.example, nps02.corp.agency.example` |
| Inventory NPS from configuration exports, with no access to the servers | `Invoke-FMPNpsInventory -OutputPath <folder> -NpsConfigPath D:\Exports\nps01.xml -SkipDirectory` (group names stay as SIDs without the directory) |
| Change the shared-secret rule or the certificate warning | `Invoke-FMPNpsInventory -SecretMinLength 32 -CertificateWarningDays 60 -EventDays 30` |
| Profile your own applications | Fill in the catalog template a run writes, with your applications, stores and budgets; keep the capture exports beside it and name them relative to the catalog's folder; run with `-TransactionCatalog` |
| Survey against your own key format, code lists and UPN suffixes | `-KeyPattern '^MP\d{7}$' -CodeListPath D:\Inputs\code-lists.csv -UpnSuffix agency.example` |
| Build waves from your own plan, with devices and servers | `-WavePlan D:\Inputs\wave-plan.csv -AssetOwnership D:\Inputs\asset-ownership.csv`; or `Get-FMPWaveList -GroupBy City` for candidate waves by location |
| Read a particular Global Catalog | `Get-FMPAttributeSurvey -OutputPath <folder> -GlobalCatalog gc01.corp.agency.example` |
| Review AD CS from a snapshot, with no directory or CA | `Get-FMPPKIAssessment -OutputPath <folder> -PkiDataPath <snapshot.json>`, with a snapshot in the shape of `tests/fixtures/pki-contoso.json`: the Public Key Services objects and each CA's `certutil -getreg` output for `policy\EditFlags` and `CA\AuditFilter`. The [PKI and Certificates learning path](../../docs/training/pki/index.md)'s Lab 1 runs it on that fictional fixture |
| Start each template's classification | `Get-FMPTemplateClassification -OutputPath <folder> -Domain <forest root>` after the PKI assessment; it reads `TemplateMatrix.csv` beside the module, Appendix B's rows for the AD CS default templates, and writes `PKI\TemplateClassification.csv` |
| Check CA publication from a snapshot | `Get-FMPCAPublicationReview -OutputPath <folder> -PkiDataPath <snapshot.json>`; the snapshot also holds each CA's `certutil -getreg` output for `CA\CRLPublicationURLs` and `CA\CACertPublicationURLs`, as `tests/fixtures/pki-contoso.json` does. It writes `PKI\CAPublication.json` and `PKI\CAPublicationUrls.csv` |
| Review strong certificate mapping from a snapshot, or a longer event window | `Get-FMPCertificateMappingReport -OutputPath <folder> -MappingDataPath <snapshot.json>`, with a snapshot in the shape of `tests/fixtures/cert-mapping-contoso.json`; against a forest, `-Domain <domain> -Days 90`. It writes `PKI\CertificateMapping.json`, `PKI\AccountMappings.csv` and `PKI\KdcMappingEvents.csv` |
| Read CRLs at a fixed time, or with another warning window | `Get-FMPCrlReport -OutputPath <folder> -Path <folder>\*.crl -AsOf <time> -WarnHours 48`; the files are CRLs you downloaded, DER or PEM. It writes `CRL\CrlReport.json` and `CRL\CrlReport.csv` |
| Check a CA's database before retiring it | Export each CA with `certutil -view -restrict "Disposition=20" -out "RequestID,RequesterName,CertificateTemplate,NotAfter" csv` into one folder, one file named `<CA name>.csv`, then `Get-FMPIssuedCertificateReport -OutputPath <folder> -Domain <domain> -ExportFolder <exports> -FinalCrlPath <the retiring CA's final CRL>`, as `tests/fixtures/issued-certificates` shows. It writes `PKI\IssuedCertificates.json` and `PKI\IssuedCertificatesByTemplate.csv` |
| Recognize your own schema extensions | Add a line to `$script:FMPKnownExtensions` in `FMPADAssessment.psm1` |
| Count a different set of privileged groups | Edit `$script:FMPPrivilegedGroups` in `FMPADAssessment.psm1` |
| Run the tests against your own data shapes | Copy `tests/fixtures/ad-forest.json`, replace the objects with sanitized exports of your own (`Get-ADUser ... \| ConvertTo-Json`), keep the same keys, and adjust the expected counts in `tests/powershell/ADAssessment.Tests.ps1`. Never commit real exports. |

The output folders are named after the real domains (`<run>\corp.agency.example\Objects\...`), so a second run compares file by file with `Compare-FMPAssessments`. Objects compare by key, and AD CS findings by finding and template, so a remediation shows as the findings it removed.

## Prerequisites

- **Windows PowerShell 5.1 or PowerShell 7.** Both are tested.
- **A domain-joined assessment host**: a privileged access workstation or a hardened Windows 11 or Windows Server VM with restricted network access ([Book 00, Chapter 08](../../docs/books/b00-orientation/08-pre-flight-and-assessment.md#five-steps-from-default-read-to-approved-plans)).
- **RSAT modules.** Each collector checks for the module it needs when it runs; a missing module fails that collector alone and the run continues.

| Module | Used by | Windows client (Feature on Demand) | Windows Server |
|---|---|---|---|
| ActiveDirectory | Everything | `Rsat.ActiveDirectory.DS-LDS.Tools~~~~0.0.1.0` | `RSAT-AD-PowerShell` |
| GroupPolicy | GPO inventory | `Rsat.GroupPolicy.Management.Tools~~~~0.0.1.0` | `GPMC` |
| DnsServer | DNS assessment | `Rsat.Dns.Tools~~~~0.0.1.0` | `RSAT-DNS-Server` |
| DhcpServer | DHCP inventory | `Rsat.DHCP.Tools~~~~0.0.1.0` | `RSAT-DHCP` |
| AD CS tools (`certutil`) | CA policy flags (ESC6) | `Rsat.CertificateServices.Tools~~~~0.0.1.0` | AD CS management tools |
| dbatools (optional) | `-UseDbatools` | `Install-Module dbatools -Scope CurrentUser` | Same |

Confirm the exact Windows Server feature names with `Get-WindowsFeature -Name RSAT*` before scripting an install. `Test-FMPPrerequisites` reports what's installed. The kit needs no SqlServer module: the T-SQL pass uses the .NET SqlClient that ships with both PowerShell editions.

**Network paths** from the assessment host: ADWS (TCP 9389) to domain controllers for the ActiveDirectory module, SMB (TCP 445) for SYSVOL, RPC (TCP 135 and the dynamic range) to DNS servers, DHCP servers, CAs and domain controllers' event logs, UDP 1434 to SQL hosts for the Browser probe, the SQL Server TCP ports for the T-SQL pass, and SMB (TCP 445) and RPC to NPS servers for the configuration, certificate store, registry and event log. Tell security operations the window, the account and the expected query pattern first: broad directory enumeration and a UDP sweep both look like reconnaissance.

## Rights each part needs

The assessment never uses Domain Admins, DnsAdmins, the CA administrator role or `sysadmin`. Tier A is a dedicated standard account with no added rights; Tier B adds only the narrow, read-only, time-bound delegations in [Book 02, Chapter 07](../../docs/books/b02-identity/07-read-only-discovery.md#the-delegation-request) and [Chapter 08](../../docs/books/b02-identity/08-assessing-the-forest.md#rights). Run `Test-FMPReadAccess` (the first step of every run) to see what this forest lets a default account read; it writes the gaps as `Preflight/DelegationRequest.md`.

**The discovery identity.** Run the kit as one dedicated account per forest with no other elevated memberships, so its activity can be told apart from normal use. When the kit runs on a schedule, run it as a group managed service account, so no password is stored. Grant the Tier B additions below for the assessment window only, and record each grant and its removal.

**Which SQL Servers aren't in Azure Arc.** `SqlHosts.csv`, and the `Hosts` list in `SqlEstate.json`, give each SQL Server host's computer object: operating system, enabled state, last logon, and a `DirectoryState` of `Active`, `Stale` (disabled, or no logon or machine password change in `-StaleThresholdDays`, default 90), `NoComputerObject` or `Ambiguous`. The Microsoft Automation kit's `sql-inventory --estate SqlEstate.json` compares that file with Azure Arc and lists the hosts that aren't in Arc ([Book 06, Runbook R02](../../docs/books/b06-data-platform/r02-estate-discovery-and-consolidation-gate.md#reconcile-the-forest-with-azure-arc)).

**What the SQL Server pass doesn't read.** The SQL Server pass reads no host: no WMI, no service control manager, no registry. `SqlServiceAccounts.csv` lists the user and managed service accounts whose name or description contains the name hint, and whether each holds an `MSSQLSvc` SPN. It doesn't say which account each SQL Server service actually runs as; the server-service inventory below does, for every service on every server it can read. Confirming that needs local administrator on each host, or a narrower delegation, which [Book 06, Runbook R02](../../docs/books/b06-data-platform/r02-estate-discovery-and-consolidation-gate.md#the-rights-each-depth-of-discovery-needs) describes, and it's the program's audit in [Runbook R03](../../docs/books/b06-data-platform/r03-the-authentication-audit.md) that reads it. Grant the T-SQL pass's login the permissions in the table, or the `##MS_DefinitionReader##` role, not `##MS_SecurityDefinitionReader##`, which also shows SQL login password hashes.

| Part | Tier A (default read) | Tier B (narrow addition) |
|---|---|---|
| Topology, OUs, users, groups, computers, trusts, SPNs, schema | Authenticated user | Read permissions on OUs whose ACLs aren't readable by default |
| Attribute survey and wave lists | Authenticated user, on the Global Catalog and each domain. An attribute the agency has marked confidential reads as empty without a grant, so check `FillRate.csv` against a sample you know | Read on any confidential attribute the survey needs |
| Group Policy | Read on GPOs and SYSVOL, usually default | Read on GPOs that security filtering hides |
| DNS zones and records | Often readable on AD-integrated zones | Read permission on each DNS server object for aging, scavenging and forwarders (never DnsAdmins) |
| AD CS templates and CAs | Read on the Public Key Services container (default) | Read access to each CA for `certutil -getreg`, or an administrator export |
| DHCP | The authorized-server list (default) | Membership of DHCP Users on each DHCP server |
| LDAP binding events | — | Event Log Readers on each domain controller; the directory team sets "16 LDAP Interface Events" to 2 for event 2889 (the kit never changes it) |
| SQL Server SPN and directory signals | Authenticated user | — |
| SQL Server network signal | No account: an unauthenticated UDP query | — |
| NPS server list (RAS and IAS Servers membership) | Authenticated user | — |
| NPS configuration, certificate store, extension DLLs | — | Local administrator on each NPS server: `ias.xml` is read over the admin share and the certificate store and registry remotely (the Remote Registry service must be running). An administrator-run `Export-NpsConfiguration`, handed over through a secure channel, is the alternative; feed it to `-NpsConfigPath` |
| NPS KB5040268 events | — | Event Log Readers on each NPS server |
| Transaction profiles from captures or declared figures | No account: the kit reads files the team supplies | — (the capture itself is taken by the application's administrators, under change control) |
| Transaction profiles from SQL Server counters (`Measure-FMPSqlRoundTrip`) | — | A login with `VIEW SERVER STATE` (2022 and later: `VIEW SERVER PERFORMANCE STATE`) on the application's instance |
| Server-service inventory (`Win32_Service` over CIM) | — | Remote read of WMI's `root\cimv2` namespace on each server: local administrator, or the narrower WMI namespace permissions (Enable Account and Remote Enable) for the assessment account with membership of Remote Management Users for WS-Management or Distributed COM Users for DCOM. Try it on one server first: a server the account can't read is listed in `ServerServiceErrors.csv`, not fatal. Network: WS-Management (TCP 5985) and, for the DCOM fallback, RPC (TCP 135 and the dynamic range) |
| SQL Server T-SQL pass | — | A login on each instance with `VIEW SERVER STATE` (SQL Server 2019 and earlier) or `VIEW SERVER PERFORMANCE STATE` (2022 and later) for the usage DMVs; `VIEW ANY DEFINITION` (2022 and later: `VIEW ANY SECURITY DEFINITION`) to see every login, without which the login list is silently partial; `VIEW SERVER SECURITY STATE` on 2022 and later for `sys.linked_logins` |

Book 06 Runbook R03 names the same T-SQL requirement: confirm the login count against an instance you know. The Tier B items Book 00 lists that the kit doesn't collect (the CA's issued-certificate database, the Deleted Objects container contents, replication health, a native GPO backup) are best taken as administrator-run exports, which Book 02 Chapter 07 prefers to granting a right.

## Run it

```powershell
# Tier A: everything a standard account can read, plus the SPN and directory SQL signals.
.\Invoke-FMPStartKit.ps1 -OutputPath D:\Assessment

# Tier B, with the SQL Browser probe and the read-only T-SQL pass on every instance found.
.\Invoke-FMPStartKit.ps1 -OutputPath D:\Assessment -Tier B -ProbeNetwork -QueryInstances

# Add NPS servers registered nowhere, and an export from a server you can't reach.
.\Invoke-FMPStartKit.ps1 -OutputPath D:\Assessment -Tier B -NpsServers nps-dmz01.corp.agency.example -NpsConfigPath D:\Exports\nps-branch.xml

# Transaction profiles: measure one transaction from SQL Server's counters (three runs,
# a key press after each), then build the profiles and the gate in the next full run.
Import-Module .\powershell\FMPTransactionProfile
Measure-FMPSqlRoundTrip -OutputPath D:\Profiles -ServerName sql01 -InstanceName HR -Application Payroll -Transaction 'Submit timesheet' -HostName APP07
.\Invoke-FMPStartKit.ps1 -OutputPath D:\Assessment -TransactionCatalog D:\Profiles\TransactionCatalog.csv -TransactionMeasurementPath D:\Profiles

# Export a capture's packet fields for the catalog (tab-separated, the tshark default).
tshark -r payroll-submit.pcapng -Y "tcp.port==1433" -T fields -E header=y -e frame.time_epoch -e tcp.stream -e ip.src -e ipv6.src -e tcp.srcport -e ip.dst -e ipv6.dst -e tcp.dstport -e tcp.len -e tcp.flags.syn -e tcp.flags.ack | Out-File -Encoding utf8 D:\Profiles\captures\payroll-submit-baseline.tsv

# Attribute survey with the agency's key format, code lists and UPN suffixes; waves from a plan.
.\Invoke-FMPStartKit.ps1 -OutputPath D:\Assessment -KeyPattern '^MP\d{7}$' -CodeListPath D:\Inputs\code-lists.csv -UpnSuffix agency.example `
    -WavePlan D:\Inputs\wave-plan.csv -AssetOwnership D:\Inputs\asset-ownership.csv

# Only the attribute survey, and candidate waves by organization code.
Import-Module .\powershell\FMPAttributeSurvey
Get-FMPAttributeSurvey -OutputPath D:\Assessment\attributes -KeyPattern '^MP\d{7}$'
Get-FMPWaveList -OutputPath D:\Assessment\attributes

# The DNS departure register for one domain, from a run's files (reads files only).
Import-Module .\powershell\FMPDdiReadiness
Get-FMPDnsDepartureRegister -Path D:\Assessment\<run-id>\agency.example -OutputPath D:\Assessment\ddi

# Only the server-service inventory, for the servers in a list, WS-Management only.
Import-Module .\powershell\FMPServerService
Get-FMPServerServiceInventory -OutputPath D:\Assessment\services -ComputerListPath D:\Inputs\servers.txt -NoDcom

# Only the SQL Server count, sweeping every enabled Windows Server for Express instances.
Import-Module .\powershell\FMPSqlEstate
Invoke-FMPSqlEstateDiscovery -OutputPath D:\Assessment\sql -ProbeAllServers -QueryInstances
```

Every collector is also a function you can run alone, with `-OutputPath` required. Sign the modules and run them under an `AllSigned` or `RemoteSigned` policy rather than bypassing execution policy. A zip downloaded from the internet marks every file as blocked, and `RemoteSigned` then refuses the modules: unblock the folder once after unzipping with `Get-ChildItem -Recurse C:\FMWLabs\start-kit | Unblock-File` (your folder), or sign the modules.

### Pre-flight checks

Before it reads anything, `Invoke-FMPStartKit.ps1` checks the host and stops with what to do when a check fails: the ActiveDirectory module is missing (with the install command for clients and servers), the execution policy will refuse the kit's files (with the `Unblock-File` command), the forest can't be reached, a domain has no domain controller running Active Directory Web Services (TCP 9389), the output folder can't be written, or the account can't read user objects (with the delegation request). It also records the PowerShell edition, the operating system and the display language. Privileged groups are found by well-known SID and retries are decided by error type and LDAP result code, so a renamed group or a non-English domain controller doesn't change the result. The checks go to `Preflight.json` in the run folder; `-PreflightOnly` runs them and the read-access probe, and stops.

### Large directories

Every directory read is built for a forest of any size:

| What | How |
|---|---|
| Paged queries | Every `Get-AD*` search passes `-ResultPageSize` (`-PageSize`, default 256). |
| Only the properties needed | Each collector names its properties; nothing asks for `-Properties *`. `IPv4Address` is left out unless you pass `-ResolveIPv4`, because the ActiveDirectory module resolves it in DNS one computer at a time. |
| Partitions | Each domain is read one partition at a time: the domain head (one level), then each OU or container directly under it (subtree). A smaller search finishes before the ADWS enumeration context expires, and a failure costs one partition, not the domain. |
| Retry with backoff | An ADWS or LDAP timeout, a busy or unavailable server, or an expired enumeration context retries that read after 5, 10, 20 and 40 seconds plus jitter (`-MaxRetries 4`, `-RetryBaseSeconds 5`). Errors are recognized by exception type and LDAP result code (51, 52, 81, 85) first, so the check works on a non-English operating system. Access denied and other permanent errors are not retried. The ActiveDirectory cmdlets take no timeout of their own: the timeouts are ADWS's, and the kit catches them and retries. |
| Streaming to disk | Users, computers, groups and SPNs are written to disk as they arrive, one object per line, and joined into the usual JSON files at the end without being parsed again. Memory grows with the derived rows (stale, delegation, service accounts), not with the domain. The summary reads small `*Counts.json` files instead of the inventories. |
| Checkpoints and `-Resume` | `RunState.json` records every step's outcome, and `_parts\<collector>\<collector>.checkpoint.json` every finished partition of the user, computer and group reads. `-Resume` carries on the newest unfinished run under `-OutputPath` (one with `RunState.json` and no manifest): completed steps and partitions are skipped, and the rest are read again. |
| Run log | `RunLog.txt` at the run root: every step's start and end, every heartbeat and retry, and the pre-flight, with UTC times. |
| Progress | Each long step shows `Write-Progress` with the count, the rate, the partition, a percentage and the time left, and writes a heartbeat line every 30 seconds (`-HeartbeatSeconds`) or 10,000 objects. The percentage comes from the last finished run's counts under the same `-OutputPath` when there is one, and from the partitions finished when there isn't. Each step ends with a summary line: its status, how many objects, how long. |
| Unattended runs | `-Quiet` turns off the progress bar, heartbeats and step lines on the console; the run log still has all of them. |

```powershell
# A large forest, unattended, logging every step; if it stops, run the same line with -Resume.
.\Invoke-FMPStartKit.ps1 -OutputPath D:\Assessment -Quiet
.\Invoke-FMPStartKit.ps1 -OutputPath D:\Assessment -Quiet -Resume

# Follow it from another window.
Get-Content -Wait -Tail 20 (Get-ChildItem D:\Assessment -Directory | Sort-Object Name | Select-Object -Last 1 | ForEach-Object { Join-Path $_.FullName 'RunLog.txt' })
```

`tests/perf/Measure-FMPScale.ps1` times the user, computer, group, OU and SPN collectors against a synthetic domain made in memory as it is read (500,000 users and 50,000 computers by default; nothing is generated on disk but the collectors' own output). The timings measured for this version are under [Scale timings](#scale-timings).

## What a run writes

Everything goes under `<OutputPath>\<run-id>`, where the run identifier is Book 01's `YYYY-MM-DD-HHmm-<host>-tier<A|B>` in UTC:

```text
<run-id>\
├── RunLog.txt                every step, heartbeat, retry and pre-flight check, in UTC
├── RunState.json             each step's status, objects and seconds (what -Resume reads)
├── Preflight.json            the pre-flight checks
├── InputManifest.json        written before any read: every input file (catalogs, measurements,
│                             NPS exports, code lists, wave plans, server lists) and every kit
│                             script and module, each with its size and SHA-256, and the forest,
│                             domains and domain controllers read
├── AssessmentManifest.json   who, when (UTC), host, forest, the DC that served each domain,
│                             tier, parameters, PowerShell and module versions, every step's
│                             status, the size and SHA-256 of every other file, and
│                             InputsChanged: any input file whose hash changed during the run
├── Summary\        StartKitSummary.md, StartKitSummary.json
├── Preflight\      ReadAccess.json, DelegationRequest.md
├── SQL\            SqlEstate.csv, SqlEstate.json, SqlEstateSummary.json, SqlSignals.json,
│                   SqlServiceAccounts.csv, SqlHosts.csv, SqlUnconstrainedDelegation.csv (written by the
│                   summary), and with -QueryInstances SqlLogins.csv,
│                   SqlDatabases.csv, SqlLinkedServers.csv
├── NPS\            NpsServers.csv, RadiusClients.csv, NetworkPolicies.csv, PolicyGroups.csv,
│                   RemoteRadiusServers.csv, NpsCertificates.csv, NpsFindings.csv,
│                   NpsInventory.json (with each policy's raw conditions), NpsSummary.json
├── transaction-profiles\  TransactionProfiles.csv, SeparationGate.csv, Measurements.csv,
│                   TransactionFindings.csv, TransactionProfiles.json, TransactionSummary.json,
│                   applications\<name>.json (one per application, for its plan review),
│                   measurements\ (what each capture showed); with no catalog, only
│                   TransactionCatalog.template.csv and TransactionSummary.json
├── ServerServices\  ServerServices.csv (server, service, display name, logon account and its type,
│                   start mode, state, path, protocol), ServiceAccountHosts.csv (each domain or
│                   managed service account's servers and services), ServerServiceErrors.csv,
│                   ServerServiceSummary.json
├── AttributeSurvey\  ad-user-export.csv (personal data), FillRate.csv, ValueQuality.csv,
│                   SlotUsage.csv, GcCoverage.csv, AttributeSurvey.json
├── Waves\          waves.csv, wave-summary.csv, wave-exclusions.csv, WaveSummary.json
├── <forest root>\  Forest\, Domains\, Schema\, PKI\, Kerberos\, DHCP\  (forest-wide)
└── <each domain>\  OUs\, GPOs\, DNS\, Objects\, ServiceAccounts\, Trusts\, Ldap\
```

`ServiceAccounts\IdentityEvidence.json` holds one directory evidence record per service identity (each user with an SPN or delegation, each MSA and gMSA): the attributes exactly as the collector read them, the query, the domain and the time, and `AttributesSha256`, the SHA-256 of `AttributesJson`, the exact text hashed, so a record can be checked later without the directory. `Objects\` also holds `UserCounts.json`, `ComputerCounts.json` and `GroupCounts.json`, and `Kerberos\` holds `KerberosSpnSummary.json`: the counts without the rows. The `_parts\` folders hold each partition's streamed rows and the checkpoints; the joined files are complete without them, and they can be deleted once the run has its manifest.

The per-domain layout is Book 02 Appendix B's, so its output schema reference applies. Book 00's deliverable names map onto it: `ForestTopology.json`, `OUHierarchy.json`, `GPOInventory.json`, `DNSInventory.json`, `PKIInventory.json`, `ComputerInventory.json`, `UserInventory.json`, `GroupInventory.json`, `ServiceAccounts.csv`, `TrustMap.json`, `OUDelegations.json`, `SchemaExtensions.json` and `AssessmentManifest.json`; `PKISecurityReport.json` holds the escalation findings Book 00 calls `ESCVulnerabilities.csv`. The set is sensitive (privileged accounts, delegation, PKI weaknesses): store it encrypted and handle it under the agency's data classification policy.

## How read-only is enforced

- **No write cmdlets.** `tests/powershell/Safety.Tests.ps1` parses every script and module in the kit and fails on any command with a state-changing verb (`Set-`, `New-`, `Remove-`, `Add-`, `Enable-`, `Disable-`, `Clear-`, `Rename-`, `Move-`, `Copy-`, `Install-`, `Register-`, `Grant-`, `Revoke-`, `Reset-`, `Restore-`, `Backup-`, `Start-`, `Stop-`, `Update-`, `Publish-` and more), on `Out-File`, `Export-Csv`, `Set-Content`, `Invoke-Command`, `Invoke-Expression`, `Invoke-WebRequest` and `Invoke-RestMethod`, on any native program but `certutil.exe -getreg`, and on file redirection. A planted-violation test proves the checks catch each kind.
- **Writes only under `-OutputPath`.** Every file goes through the guarded writers (the run log and the streamed part files through two more) that refuse any path outside a registered output root; the safety test fails if anything else writes, deletes or moves a file.
- **SELECT-only T-SQL.** Every statement lives in one catalog; `Invoke-FMPSqlQuery`, the only place T-SQL is sent, refuses anything but a single SELECT (no DML, DDL, `EXEC`, `SELECT INTO`, procedures, `OPENROWSET` or second statement), and the safety test checks every SQL string in the source and that nothing calls `ExecuteNonQuery`.
- **Transaction measurement reads, never captures.** The kit reads capture exports the team supplies and polls one SQL Server DMV with a SELECT; it installs nothing, starts no trace and changes no setting. It writes only the capture's file name, never the folder it came from.
- **No secrets in the output.** NPS shared secrets are replaced in memory, before anything is kept, by a length and a per-run label; a test reads every file a run writes and fails if any fixture secret, or the word `Fingerprint`, appears.
- **Provenance on every run.** The manifest is written last and hashes every other file.

## Test it

```text
pwsh -NoProfile -Command "Invoke-Pester -Path tests/powershell"
powershell -NoProfile -Command "Import-Module Pester -MinimumVersion 5.5; Invoke-Pester -Path tests/powershell"
```

Pester 5.5 or later. Windows PowerShell ships with Pester 3.4, so install Pester 5 for it (`Install-Module Pester -Scope CurrentUser -SkipPublisherCheck`). The tests mock every RSAT cmdlet, the SQL Browser reply and the T-SQL results from the fixtures, a fictional two-domain forest (`contoso.example`) with five SQL hosts, three NPS candidates (a synchronized pair and one server whose reads are denied), and a transaction catalog of three applications with two capture exports and a SQL Server counter measurement, and fail if any unmocked cmdlet is called. They prove the code does what this README says against the fixtures and on both PowerShell editions. They don't prove that your forest, DNS, DHCP, CAs or SQL Servers return the same shapes.

## What changed from Appendix B

[Book 02, Appendix B](../../docs/books/b02-identity/appendix-b-forest-assessment-module.md) prints the `FMPADAssessment` module this kit packages. Packaging it as tested files changed:

| Area | Appendix B | The kit | Why |
|---|---|---|---|
| PowerShell 5.1 | `Key = if (...) { ... }` with no `else` inside a hashtable | `Key = $(if (...) { ... })` | Windows PowerShell 5.1 can't parse the first form, and the module declares 5.1 |
| Trust attributes | `[ordered]` dictionary indexed with the flag value | Plain hashtable | Indexing an ordered dictionary with an integer reads by position: `0x8` decoded as `UsesAESKeys` |
| GPO conflicts | `$node.Name` | The node's own `<Name>` child | Without one, `$node.Name` is the tag name, so unrelated unnamed settings were reported as conflicts |
| Output path | Default `D:\FMP\Assessment` | `-OutputPath` required, guarded | Write only where the operator says |
| Writes | `New-Item`, `Out-File`, `Export-Csv`, `Get-GPOReport -Path`, `certutil -ca.cert <file>` | Guarded writers; report strings; the CA certificate from the directory's `cACertificate` attribute | One write path that can be checked |
| GPO backup | `Backup-GPO -All` by default | Not in the kit | Needs delegated backup rights; take it as an administrator export |
| Trust verification | `Test-FMPTrust` (`netdom /verify`) | Not in the kit | Needs domain administrator credentials; run it separately under just-in-time elevation |
| Gitea | Push, issues and webhook functions | Not in the kit | They write to a repository; commit the run with your own reviewed process |
| DNS server settings | One failed read stops the collector | Each server setting recorded as `NotReadable` | Scavenging and forwarders are Tier B; zones still get collected at Tier A |
| Required modules | `ActiveDirectory`, `GroupPolicy` in the manifest | Checked per collector | One missing module fails one collector |
| Added | — | `Test-FMPReadAccess`, `Get-FMPSchemaExtensions`, `Get-FMPDHCPInventory`, `Get-FMPKerberosSpnMap`, `Get-FMPLdapBindingEvent`, `Get-FMPStartKitSummary` | Book 00's twelve domains plus DHCP, LDAP bindings and the SPN map |

## Known limits

- **Not proven live.** Property names follow Microsoft's documentation and Appendix B; a module version can differ. Check `Get-GPPermission ... | Get-Member` and `Get-WinEvent` property order on your hosts before relying on those columns.
- **Event 2889 field order** (client address, identity, bind type) is the order these events are commonly parsed in; Microsoft documents the content, not the property index.
- **The SQL Browser probe** misses an instance whose Browser service is stopped, a hidden instance, or a host whose firewall drops UDP 1434. That's why it's one signal of three; `-UseDbatools` adds TCP-port probes.
- **Port-only SPNs.** `MSSQLSvc/host:1433` names no instance. The kit joins it to the instance listening on that port; failing that, it assumes the default instance for 1433 and keeps any other port as `PORT-<n>`.
- **Last-use evidence.** `sys.dm_db_index_usage_stats` is cleared when the engine restarts, so the gate retires an instance only when the uptime covers the threshold; long-horizon evidence comes from login auditing, backup history and the application portfolio (Runbook R02, Lens 1).
- **No failover-cluster detection beyond `IsClustered`.** Microsoft Entra authentication isn't supported on failover cluster instances; flag them from your cluster inventory (Runbook R03).
- **NPS configuration element names.** Microsoft documents the NPS Server Data Objects collections and the profile attributes' names (`msNPAuthenticationType2`, `msNPAllowedEapType`, `msAuthProviderType`, `msAuthProviderName`), not `ias.xml` as a file format. The client, policy-condition and server-group element names the kit reads (`IP_Address`, `Require_Signature`, `msNPConstraint`, `msNPSequence`, `Policy_Enabled`) follow the shape of NPS configuration exports and haven't been checked against a live server. A file in which none of the collections is found is reported as `NoKnownSections` with the element names it did contain, never as an empty server; compare one export by hand before relying on the columns.
- **NPS group conditions.** Group SIDs are read from anywhere in a policy's conditions, and NAS port types from `NAS-Port-Type` matches. Other conditions (time of day, called station, client IP) are kept verbatim in `NpsInventory.json`, not interpreted.
- **NPS certificates** are matched by finding a certificate's thumbprint in the policy's EAP configuration. A policy that names a certificate this server doesn't hold (common after importing another server's configuration) shows no certificate rather than a wrong one. Reading a remote certificate store needs the .NET Framework's remote-store support; if PowerShell 7 can't open it, the server records `CertificateStatus` as not readable and the rest is collected.
- **RADIUS beyond NPS.** Cisco ISE, Aruba ClearPass and other RADIUS servers aren't read; their RADIUS clients appear only where an NPS server forwards to them (`RemoteRadiusServers.csv`). The network team's own device inventory is the cross-check.
- **Round trips from SQL Server counters.** `sys.dm_exec_connections.num_reads` counts network reads (Microsoft's documentation calls them byte reads), so a request larger than the packet size counts more than once, and a connection that closes between two polls loses its last reads. The measurement says when that happened; a packet capture has neither limit. It also counts everything else on the application's connections in the window, so measure when no one else is using the application from that host.
- **Round trips from a capture.** A round trip is counted when the store sends data after the client did. A protocol that streams results without waiting for the client, or pipelines several requests before reading any answer, is counted by its turns, which can undercount its requests; the waits that matter for separation are the turns. A capture with no SYN flags column can't count new connections.
- **The budget is an input.** The kit checks a transaction against the budget and target round-trip time the team enters; it doesn't derive either. Concurrency, server time and bandwidth aren't modeled: the rule is Book 01's round-trip arithmetic, and performance testing after reduction is the proof Chapter 10 asks for.
- **The survey reads values, not writers.** Who wrote an attribute needs the replication metadata or the change audit, which the survey doesn't read; Gate 1's single-writer list comes from the delegation export and the audit log. A confidential attribute read without its grant looks empty, and a manager in another forest shows as `ManagerNotFound`.
- **Waves follow the export.** A wave plan matches exact values, ignoring case, so ranges and prefixes are written out as values. An asset with no ownership row isn't listed at all: check the asset count against the asset record.
- **Not covered:** the plan generators, and ESC patterns beyond ESC1, 2, 4 and 6.

```
examples/start-kit/
  README.md
  Invoke-FMPStartKit.ps1                  the run: pre-flight, assessment, SQL, NPS, transaction profiles, attribute survey, waves, summary, manifest
  powershell/StartKit.Common.ps1          output guard, writers, provenance manifest
  powershell/FMPADAssessment/             Appendix B's module, packaged, plus the added collectors
  powershell/FMPSqlEstate/                SQL Server signals, T-SQL pass, fusion and counts
  powershell/FMPNpsInventory/             NPS servers, RADIUS clients, policies, groups, findings
  powershell/FMPTransactionProfile/       round-trip measurement, profiles, the separation gate
  powershell/FMPAttributeSurvey/          attribute survey through the Global Catalog, wave lists
  powershell/FMPDdiReadiness/             DNS, DHCP and IPAM readiness from a run's files: the departure register, the DHCP edge, the address plan, the decommissioning gates, the evidence index
  tests/fixtures/                         the fictional forest, SQL estate, NPS configuration, transaction catalog, the attribute survey's two-tree forest, a DNS and DHCP run with a DHCP snooping export and IPAM and cloud network exports, and the decommissioning gates' evidence (ddi)
  tests/powershell/                       Pester 5: safety, SQL, AD, NPS, transaction profiles, attribute survey, DNS readiness, end to end
```
