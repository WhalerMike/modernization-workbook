# Verification — CyberArk Privileged Access Manager for Federal Agencies (research)

File: `docs/evaluations/cyberark-pam-federal.md`
Verified: 2026-12-02

Method:
- CyberArk's documentation (docs.cyberark.com, now branded Idira Docs) was read on 2026-12-02 by direct HTTP request; the generic fetch tool got HTTP 404. "Latest" in each URL resolved to release 15.2. cyberark.com product pages redirect to Palo Alto Networks and were not used. The CyberArk Marketplace serves no readable static content and was not used.
- FedRAMP facts come from the FedRAMP Marketplace data repository (`FedRAMP/marketplace-fedramp-gov-data`: `data.json`, `fedramp-frc-cso-pkg.json`, `fedramp-status-changelog.json`), read 2026-12-02. The older GSA repository is marked deprecated.
- The CDM Approved Products List was downloaded (`April_2025_APL_4.23.25.xlsx`) and its Product List sheet counted by manufacturer and capability tag.
- OMB memoranda, the CISA Logging Reference Architecture, the CDM Data Model 6.0.1 PDF, the ZTMM, the ESF guidance and the NIST OSCAL Moderate profile were read in the downloaded document.
- Microsoft's Sentinel connector reference was read on 2026-12-02; the absence of a syslog or CEF connector for the self-hosted vault rests on that page and the tables reference, read in part.

Verdicts: **verified** (the source says it); **inference** (labelled on the page); **design** (labelled *(design guidance)*); **not verified** (listed under "What couldn't be verified" and not stated as fact).

## Claims log

| # | Claim (short) | Where | Verdict | Source |
|---|---|---|---|---|
| 1 | 15.2 is "the first Idira rebranding"; product named Idira Privileged Access Manager - Self-Hosted | Findings | verified | cpam-rn152 |
| 2 | Palo Alto Networks completed the acquisition on February 11, 2026 | Findings | verified (carried from Book 07, Chapter 04, footnote c04-pan) | Book 07 |
| 3 | Both CyberArk Marketplace packages list Palo Alto Networks as provider | Findings | verified | cpam-mkt |
| 4 | Software installed and run on agency systems is "entirely outside the scope of FedRAMP" | Findings; Part 3 | verified | cpam-frscope |
| 5 | FR2001619337: High, agency, Rev5, Authorized 2024-03-14; description names "Privileged Access Manager SaaS for Government" | Findings; Part 3 | verified | cpam-mkt |
| 6 | APL: 352 CyberArk rows; families 339/9/4; most tagged CRED; 15 tagged PRIV incl. PAS-USER, PSM-TARGET, PTA-TARGET | Findings; Part 4 | verified (counted) | cpam-apl |
| 7 | APL "is not accepting new submissions for the indefinite future"; vendors self-attest | Findings; Part 4 | verified | cpam-apl |
| 8 | Data Model 6.0 deprecates MUR and ACCOUNT, BEHAVE, CRED, PRIV, TRUST, User modeling; privileged users per system boundary remain inventory metadata | Findings; Part 4 | verified | cpam-cdmdm |
| 9 | Detailed vault and session records belong in the SIEM and package, not the dashboard | Findings; Part 4 | inference | — |
| 10 | M-26-14 rescinded M-21-31 on May 22, 2026 | Findings; Part 5 | verified | cpam-m2614 |
| 11 | LRA §6.2.4 asks for actor, action, target, time, outcome | Findings; Part 5 | verified | cpam-lra |
| 12 | 15.2 LTS supported to July 2029; 14.4 support ends December 2026; 14.0 January 2027; 14.2 June 2027; LTS-to-LTS upgrades | Findings; Part 6 | verified | cpam-eol |
| 13 | Tier mapping of PIM versus vault | Part 1 | design | — |
| 14 | MS.AAD.7.4 and 7.5 (BOD 25-01); baseline allows equivalent third-party PAM | Part 1; Part 5 | verified | cpam-scuba |
| 15 | M-22-09: PAM with ephemeral single-factor credentials not an MFA substitute; "an important tool" | Part 1; Part 5 | verified | cpam-m2209 |
| 16 | Safes carry access control, dual control, time and network-area restrictions, versioning, activity log; recordings stored in vault | Part 2 | verified | cpam-intro |
| 17 | AES-256 per object; Server Key on HSM; Recovery Private Key in a physical safe | Part 2 | verified | cpam-dvsec |
| 18 | Vault server: dedicated physical machine, original media, no third-party software, not domain-joined, CIS-based hardening, firewall allows only TCP 1858 | Part 2 | verified | cpam-dvsec |
| 19 | Vault outbound: syslog, LDAP, RADIUS, SMTP, HTTPS | Part 2 | verified | cpam-ports |
| 20 | DR Vault standby and failover; PVWA failover | Part 2 | verified | cpam-dr |
| 21 | FIPS 140-3 module across Vault, PVWA, CPM, PSM, PSM for SSH; modes Unrestricted/Compliant/Enforced; Windows Server 2025 FIPS mode; exclusions; upgrade starts Unrestricted | Part 2 | verified | cpam-fips |
| 22 | PVWA methods: LDAP, RADIUS, SAML 2.0, OIDC, PKI personal certificate | Part 2 | verified | cpam-pvwaauth, cpam-pki, cpam-fips |
| 23 | 15.2 REST API OAuth 2.0 with Entra ID as IdP | Part 2 | verified | cpam-rn152 |
| 24 | SAML page uses AD FS examples; PKI pages don't name PIV | Part 2; unverified list | verified (absence, pages read) | cpam-saml, cpam-pki |
| 25 | CPM change, verify, reconcile; dependent accounts (services, tasks, IIS pools, COM+, config files); discovery | Part 2 | verified | cpam-cpm, cpam-dep, cpam-disc |
| 26 | PSM proxies sessions; credentials never exposed; video default; text and keystroke audit; live monitor, take over, terminate | Part 2 | verified | cpam-psm, cpam-rec, cpam-live |
| 27 | PSM for Windows accepts mstsc; PSM for SSH native SSH/SFTP/SCP with command recording and restriction | Part 2 | verified | cpam-psmp, cpam-intro |
| 28 | Connection components: defaults and WinSCP, VSPHERE, SSMS; web apps via Chrome/Edge | Part 2 | verified | cpam-cc, cpam-rn150, cpam-web |
| 29 | Platform as the place to choose components | Part 2 | inference | — |
| 30 | HTML5 Gateway: browser only; WebSocket 443; RDP 3389 to PSM; Linux; Apache Guacamole; JWT validation with PVWA; no smart card or printer redirection | Part 2 | verified | cpam-html5, cpam-html5inst |
| 31 | PIV inside target sessions needs PSM for Windows | Part 2 | inference | — |
| 32 | PTA part of self-hosted, administered in PVWA; CEF or LEEF to SIEM | Part 2 | verified | cpam-pta, cpam-ptasiem |
| 33 | Vault syslog with XSLT translators and a code filter | Part 2 | verified | cpam-siem |
| 34 | Sentinel lists Idira Audit and Idira EPM over REST; no self-hosted vault syslog/CEF connector found | Part 2; unverified list | verified (reference read in part) | cpam-sentinel |
| 35 | ServiceNow ticket validation: format, state, approval, time window, requester | Part 2 | verified | cpam-snow |
| 36 | Privilege Cloud architecture: SaaS vault, PVWA; on-premises Connector (CPM, PSM), PSM for SSH, Secure Tunnel, identity connector, connector management agent | Part 3 | verified | cpam-pcarch |
| 37 | SIA, formerly Dynamic Privileged Access; vaulted or zero standing privileges; works with both models | Part 3 | verified | cpam-sia |
| 38 | Secure Cloud Access: JIT to AWS, Azure, Google Cloud consoles | Part 3 | verified | cpam-sca |
| 39 | FedRAMP High covers a Moderate system's needs | Part 3 | inference | — |
| 40 | Choice criteria | Part 3 | design | — |
| 41 | CDM capability areas and IDAM capabilities with CISA's descriptions | Part 4 | verified | cpam-cdm, cpam-idam |
| 42 | What CyberArk contributes per capability | Part 4 | inference | — |
| 43 | M-19-17: ICAM through CDM; FIPS 201 APL distinct | Part 4; Part 5 | verified | cpam-m1917 |
| 44 | Acquisition through DEFEND, GSA MAS with CDM logo, NASA SEWP; integrator deploys | Part 4 | verified | cpam-acq |
| 45 | Dashboards summarize tool data; all civilian agencies use CISA's hosted dashboard | Part 4 | verified | cpam-dash |
| 46 | EO 14028 §3(b)(ii) and §10(k) | Part 5 | verified | cpam-eo |
| 47 | ZTMM v2.0 Optimal JIT and just-enough; privileged credential visibility | Part 5 | verified | cpam-ztmm |
| 48 | ESF PP-23-0248 PAM recommendations | Part 5 | verified | cpam-esf |
| 49 | Listed controls are in the 800-53 Rev. 5 Moderate baseline | Part 5 | verified | cpam-sp80053 |
| 50 | M-21-31 "Privileged Identity & Credential Management" category; retention figures rescinded | Part 5 | verified | cpam-m2131, cpam-m2614 |
| 51 | Risks and decisions | Part 6 | design | — |
| 52 | FIPS certificate number not given; SaaS boundary for SIA, SCA and secrets not stated | Unverified list | not verified | cpam-fips, cpam-mkt |

## Related edits in the same change

- `docs/compliance/Vol_III_Book_01_Privileged_Access_Management.md`: M-22-09 sentence corrected to match Book 04, Chapter 02 (the memo doesn't mandate time-bound privilege, cpam-m2209); SP 800-207 per-session tenet corrected from 2 to 3; CDM sentence reworded per CDM Data Model 6.0 (cpam-cdmdm); CyberArk row split; Idira and FedRAMP sentence (cpam-rn152, cpam-mkt, cpam-frscope).
- `docs/books/b12-security-operations/05-from-log-warehouse-to-detection.md`: new subsection on privileged session telemetry (c05-lra-priv, c05-cyberark-siem, c05-cyberark-codes, c05-idira-audit; the forwarding path is design guidance).
- `docs/books/b04-access/04-privileged-roles-and-tiers.md`, `docs/books/guides/privileged-access-implementation.md`: design guidance and links only.
- `docs/reference/m-19-17-ficam-crosswalk.md`: IV Acquisition 2 and 4 moved from Gap to Partial.
