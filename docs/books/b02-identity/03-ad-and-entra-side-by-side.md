---
title: "Chapter 03 — Active Directory and Entra ID, Side by Side"
description: "The foundational crosswalk between the Active Directory world and the Microsoft Entra ID world: trust roots, protocols, cryptography, tooling, the eight core concepts of directory migration, and why the shift is a protocol and governance change rather than a tooling swap."
doc-type: workbook-chapter
audience: [Executive, Technical, Customer]
family: b02-identity
book: B02
part: What
series-order: 3
status: baseline
lifecycle: active
tiers_adopted: []
lifecycle_review: 2027-04-01
---

# Chapter 03 — Active Directory and Entra ID, Side by Side

*The scripts mostly survive the move; the protocols, the session unit, and the policy plane don't.*

::: {.callout-note}
## In this chapter
The two identity worlds at a glance, the security identifiers AD authorizes by and what replaces them, and the protocols each one speaks. Where the old protocols stand in Windows as of late 2026, and how the cryptography changes. Which languages and tools carry over and which modules are gone. The eight core concepts the workbook uses to frame directory migration, and why treating the move as a tooling swap keeps the old failure modes alive.
:::

![The chapter on one page.](../../images/diagrams/b02-identity/art/ch03-opening.png){#fig-ch03-opening fig-alt="Chapter overview. Active Directory and Entra ID, Side by Side: Two worlds. Most words change. Part 1, In AD: The old words. Domain controller; Kerberos and LDAP; Folders and Group Policy; Security IDs. Part 2, In Entra ID: The new words. A cloud service; Tokens: OIDC and OAuth; Facts and groups; Conditional Access. Part 3, What to learn: And unlearn. New tools (Microsoft Graph); Old modules stop working; Keep settings as code. Old sign-in is ending: NTLMv1 is gone (From Windows 11 24H2 and Server 2025); NTLMv2 is next; Kerberos RC4 is on the way out. If you only swap tools, you keep the old problems. Protocol facts as of November 2026."}

## The shift in one paragraph

Microsoft identity has moved from a *directory-and-tickets* world to a *token-and-API* world. In the old world, the on-premises Active Directory domain controller is the trust root.[^c03-adds-overview] It issues Kerberos tickets, answers LDAP queries, and replicates SYSVOL to its peers. Clients talk to domain controllers directly over Kerberos, NTLM, LDAP, and MS-RPC, and administrators automate against those same interfaces. In the new world, the Microsoft Entra ID tenant is the trust root. It issues OAuth 2.0 access tokens and OpenID Connect ID tokens, exposes the directory through the Microsoft Graph REST API, and federates with SaaS applications over SAML 2.0 and OpenID Connect. Around it sits an operating layer that barely existed around Active Directory: infrastructure as code, pipelines as code, and compliance as code.

![Active Directory and Microsoft Entra ID differ in trust root, session unit, and policy plane, and Kerberos or NTLM sessions never reach Conditional Access.](../../images/diagrams/b02-identity/art/ch03-two-worlds.png){#fig-ch03-two-worlds fig-alt="Two rows of three boxes. The top row, labeled Active Directory: directory and tickets, in gray: domain controllers as the trust root (KDC issues tickets, LDAP answers queries, stores the NT hash), which issue Kerberos tickets and NTLM challenge-response sessions, which are configured by Group Policy applied to domain-joined computers and users by OU and site. The bottom row, labeled Microsoft Entra ID: tokens and APIs, in blue: the Entra ID tenant as trust root (token service, Microsoft Graph REST API), which issues signed access, ID and refresh tokens (JWT signed with RS256), which are evaluated by Conditional Access after first-factor sign-in. A dashed orange arrow labeled Entra Connect sync runs from the domain controllers to the tenant. A dashed red arrow from the Kerberos and NTLM sessions to Conditional Access is labeled never evaluated by."}

The figure carries the chapter's main point. A Kerberos ticket or an NTLM exchange is settled between a client and a domain controller. Microsoft Entra Conditional Access is enforced after first-factor authentication to Entra ID completes,[^c03-ca-overview] and when a cloud-native device reaches an on-premises file server or printer, the domain controller still returns a Kerberos ticket-granting ticket or an NTLM response.[^c03-onprem-sso] Every access decision that rides on those protocols sits outside the cloud policy engine. That gap is the silent-failure surface that [Chapter 04](04-the-hidden-migration-surface.md) inventories.

## The two worlds at a glance

| Dimension | Active Directory | Microsoft Entra ID |
|---|---|---|
| Trust root | On-premises domain controllers and the Key Distribution Center (KDC) | The Entra ID tenant |
| Primary authentication protocol | Kerberos v5, with NTLM as fallback through Negotiate | OpenID Connect sign-in; OAuth 2.0 for authorization |
| Directory wire protocol | LDAP and LDAPS; Active Directory Web Services for the PowerShell module | Microsoft Graph REST API over HTTPS |
| Federation | SAML and WS-Federation through Active Directory Federation Services (AD FS) | SAML 2.0 and OpenID Connect directly to the tenant |
| Strong authentication | Smart card logon with certificates from an enterprise CA | Certificate-based authentication with PIV, FIDO2 passkeys, Windows Hello for Business, Microsoft Authenticator |
| Stored password form | NT hash (MD4) | For synced users, a PBKDF2-HMAC-SHA256 hash of the NT hash |
| Session unit | Kerberos ticket-granting ticket and service tickets | JWT access tokens, ID tokens, and refresh tokens |
| Policy plane | Group Policy Objects linked to sites, domains, and OUs | Conditional Access, the Authentication methods policy, and device-management policy |
| Account lifecycle | Manual tools and scripts against the directory | Lifecycle workflows, entitlement management, access reviews |
| Provisioning to applications | LDAP binds and custom connectors | SCIM 2.0 from the Entra provisioning service |
| Audit pipeline | Windows Security event log, forwarded to a SIEM | Entra sign-in and audit logs, streamed to a SIEM through diagnostic settings |
| Infrastructure as code | Little native support | Bicep templates with the Microsoft Graph extension, alongside other declarative tools |
| Compliance authoring | Word and Excel system security plans | OSCAL models (catalog, profile, control mapping, component definition, SSP, assessment plan, assessment results, POA&M) |

: The two identity worlds at a glance {.striped .hover}

Each row is covered in the sections below or in a later chapter. Two rows need a caveat now. Entra ID stores a password hash only for users in scope of password hash synchronization: Microsoft Entra Connect never sends the original MD4 hash; it sends a PBKDF2 derivation of it, salted per user and run through 1,000 iterations of HMAC-SHA256.[^c03-phs] And the policy plane doesn't map one to one. Group Policy configures domain-joined machines.[^c03-compare] Conditional Access decides whether a sign-in gets a token. Device configuration moves to a device-management service, part of the target build in [Chapter 09](09-building-the-entra-target.md).

![Nine identity concepts, from Active Directory to Microsoft Entra ID, with the approach for each.](../../images/diagrams/b02-identity/art/ch03-concept-crosswalk.png){#fig-ch03-concept-crosswalk fig-alt="A table with nine rows and three columns: Active Directory, transformation approach, and Microsoft Entra ID. Trust root moves from domain controllers to the tenant. Structure moves from forests, domains and OUs to a flat tenant. Protocols move from Kerberos, NTLM and LDAP bind to OAuth 2.0, OpenID Connect and SAML. Authorization moves from group membership, OU placement and access control lists to Entra groups and application roles. Delegation moves from domain admin roles and OU delegation to Entra roles, administrative units and just-in-time activation with PIM. Device signal moves from domain join to Intune management and compliance. Workload identity moves from service accounts to managed identities, workload identity federation and service principals. Policy moves from Group Policy to Intune, Conditional Access and Entra ID Governance. Evidence moves from domain controller event logs to Entra, Intune and application logs in a SIEM. A note says it isn't a like-for-like replacement."}

## Security identifiers, and what replaces them {#security-identifiers-and-what-replaces-them}

Active Directory doesn't grant access to a name; it grants it to a security identifier (SID). Every *security principal*, anything the operating system can authenticate (a user, a computer, or a security group they belong to), has one, and the SIDs in a user's access token are what Windows compares with the access control entries on a file, a share or a registry key.[^c03-principals] A domain account's SID is the domain's identifier followed by a relative identifier (RID) from a block the RID master hands each domain controller; it's unique in its domain and never reused, so a deleted and recreated user gets a new SID and none of the old access.[^c03-sids] The forms worth recognizing in a migration inventory:[^c03-sids][^c03-special-identities]

| SID | What it is | Why the migration cares |
|---|---|---|
| `S-1-5-21-<domain>-500` | The domain's built-in Administrator | Never synced; its rights don't carry over |
| `S-1-5-21-<domain>-512`, `-519`, `-518` | Domain Admins, Enterprise Admins, Schema Admins | The privileged groups [Chapter 09](09-building-the-entra-target.md#mapping-ad-privileged-groups-to-entra-roles) maps to Entra roles |
| `S-1-5-21-<domain>-513`, `-515` | Domain Users, Domain Computers | Broad grants on file shares and applications that have to be re-expressed |
| `S-1-5-32-544` | Builtin\Administrators on a machine | Local admin rights; on Entra-joined devices this is set by policy |
| `S-1-1-0` Everyone, `S-1-5-11` Authenticated Users | Special identity groups: membership is computed by the operating system and can't be viewed or edited | A permission granted to them means "anyone the domain authenticated", and has no Entra ID group to map to |

Three facts follow for the migration. First, an object's SID changes when it moves between domains; AD keeps the old one in the multi-valued `sIDHistory` attribute and puts every SID, history included, into the token, so old ACLs keep working.[^c03-sids] SID history is a convenience that becomes a risk: across a forest trust without SID filtering, SIDs from another forest can be injected, so inventory `sIDHistory` and remove what's no longer needed.[^c03-sid-history] Second, Entra ID doesn't use SIDs to authorize cloud resources, but it records them: a synced user or group carries its AD SID in `onPremisesSecurityIdentifier`, and an Entra ID group has a `securityIdentifier` for Windows scenarios.[^c03-graph-user][^c03-graph-group] That's how an Entra-joined device grants local administrator rights to an Entra group: the device policy names the group by an `S-1-12-1-…` SID derived from its object ID.[^c03-local-admin][^c03-lug-csp] Third, every permission in the [inventory](04-the-hidden-migration-surface.md#the-transformation-inventory) that names a domain SID stops resolving when the domain goes; the resource has to be re-permissioned with the target's own model, not with the SID.

## Protocols: what each side speaks

### The Active Directory protocol stack

- **Kerberos v5** (RFC 4120) is the default authentication protocol for domain accounts.[^c03-rfc4120] Clients reach it through SPNEGO, the Simple and Protected GSS-API Negotiation Mechanism (RFC 4178), which Windows exposes as the Negotiate package.[^c03-rfc4178]
- **NTLM** (NTLMv1, NTLMv2, and LANMAN) is the challenge-response fallback when Kerberos can't be used: no line of sight to a domain controller, a local account, or a missing service principal name.
- **LDAP and LDAPS** carry directory reads and writes. Binds can be signed, sealed, or wrapped in TLS, and channel binding ties a SASL bind to its TLS session.
- **MS-RPC and SMB** carry replication, Netlogon, the legacy SAM password-change calls, and Group Policy file delivery from SYSVOL.
- **SAML and WS-Federation** reach SaaS applications through AD FS, a separate federation server the agency runs.[^c03-adfs-overview][^c03-compare]

### The Entra ID protocol stack

- **OAuth 2.0** (RFC 6749) is the authorization framework that issues access tokens to applications.[^c03-rfc6749]
- **OpenID Connect Core 1.0** adds an ID token and user sign-in on top of OAuth 2.0.[^c03-oidc]
- **SAML 2.0** remains supported for applications that need it, now federated directly to the tenant.
- **SCIM 2.0** (RFC 7643 for the schema, RFC 7644 for the protocol) is how the Entra provisioning service creates, updates, and removes accounts in applications.[^c03-rfc7643][^c03-rfc7644] Entra ID acts as a SCIM client for outbound app provisioning and can also expose a SCIM service endpoint for inbound provisioning.[^c03-entra-scim]
- **Proof-of-possession tokens** bind a token to a key the client holds. Microsoft's authentication libraries describe two target variants, mutual-TLS certificate-bound tokens (RFC 8705) for service-to-service calls and DPoP (RFC 9449) for public clients, with the older signed-HTTP-request form being phased out.[^c03-pop][^c03-rfc8705][^c03-rfc9449] Separately, Conditional Access Token Protection accepts only device-bound sign-in session tokens such as the Primary Refresh Token.[^c03-token-protection]
- **FIDO2/WebAuthn passkeys and certificate-based authentication** are the phishing-resistant user credentials. Entra certificate-based authentication validates X.509 certificates, including PIV smart cards and derived PIV credentials, directly against the tenant, without a federation server.[^c03-ms-m2209][^c03-cba]

### The protocol mapping

![For each job the directory performs, the Active Directory protocol and the Entra ID protocol that replaces it.](../../images/diagrams/b02-identity/art/ch03-protocol-mapping.png){#fig-ch03-protocol-mapping fig-alt="A three-column table with columns Job, Active Directory, and Microsoft Entra ID. Authenticate a user: Kerberos v5 with NTLM fallback through Negotiate, versus OpenID Connect sign-in with FIDO2 passkeys or certificate-based authentication. Authorize an app call: Kerberos service ticket for an SPN, versus an OAuth 2.0 access token. Read or change the directory: LDAP or LDAPS and ADWS for the PowerShell module, versus the Microsoft Graph REST API over HTTPS. Provision accounts to apps: LDAP binds and custom connectors, versus SCIM 2.0 from the provisioning service. Federate with SaaS: SAML or WS-Federation through AD FS, versus SAML 2.0 or OIDC directly to the tenant. Enforce access policy: Group Policy on domain-joined devices, versus Conditional Access on each sign-in. Bind a session to a device: Kerberos session keys with no device binding of the ticket, versus Token Protection binding the sign-in session token to the device and proof-of-possession tokens for apps."}

The mapping is a planning aid, not a promise of equivalence. Some Active Directory jobs have no cloud equivalent that applications can use without change. An application that binds to LDAP or expects a Kerberos service ticket keeps needing a domain controller, or a bridge such as Microsoft Entra application proxy with Kerberos constrained delegation, until it's rewritten or replaced.[^c03-kcd]

Kerberos delegation is one of those jobs, and its riskiest form, unconstrained delegation, has no counterpart in Entra ID at all. When a cloud API has to call another API as the user, it uses the OAuth 2.0 on-behalf-of flow: it trades the user's token for a new one scoped to the downstream API, carrying only delegated scopes, never the user's roles.[^c03-obo] Delegation becomes a token per API rather than a ticket that works everywhere, so the unconstrained-delegation findings from the forest assessment ([Chapter 08](08-assessing-the-forest.md)) are fixed in Active Directory and don't migrate.

### What Conditional Access can and can't see

Conditional Access is the Zero Trust policy engine for Entra ID, and its policies run after first-factor authentication to the tenant completes.[^c03-ca-overview] It sees modern-authentication clients and it can block legacy-authentication clients. Microsoft notes that legacy clients don't support multifactor authentication and don't pass device state, so a policy that requires MFA or a compliant device blocks them.[^c03-ca-conditions] Kerberos and NTLM traffic between a client and a domain controller never reaches it.[^c03-onprem-sso] In the program's planning model, every remaining Kerberos or NTLM dependency is an access path with no cloud policy decision, and every one has to be found, moved to a token-based protocol, or accepted as a documented exception.

![Three ways to sign in, and the one Conditional Access can see: Entra ID sign-ins reach it, Kerberos and NTLM never do.](../../images/diagrams/b02-identity/art/ch03-protocol-transition.png){#fig-ch03-protocol-transition fig-alt="Three panels. Legacy: a domain-joined client authenticates to a domain controller with Kerberos or NTLM, then presents its ticket or credentials to on-premises applications. Bridge: a modern client reaches a legacy web application through Entra application proxy, which gets a Kerberos ticket with constrained delegation. Modern: a client authenticates to Microsoft Entra ID, receives a signed, short-lived token and presents it to applications, which validate it. Below, Conditional Access takes identity, device, group, risk, location and application inputs and allows access, requires more controls, limits the session or blocks."}

## Where the old protocols stand in 2026

The Active Directory protocols aren't frozen; Microsoft has been hardening and retiring them. Plans that assume 2015-era defaults will misjudge both the risk and the breakage.

This table is the workbook's single status list for these changes; other chapters and guides link here rather than restating the dates. The "Find it" column names the event or setting that shows what still depends on the old behavior.

| Protocol or setting | Status as of November 2026 | Find it |
|---|---|---|
| NTLM (all versions) | Deprecated since June 2024 and no longer under active feature development. Calls should move to Negotiate, which tries Kerberos first.[^c03-ntlm-deprecated] | Enhanced NTLM auditing: events 4020–4023 on clients and servers and 4030–4033 on domain controllers, in the NTLM Operational log, with a reason code for each use. It's on by default in Windows Server 2025 and Windows 11, version 24H2, and reaches Windows Server 2019 and 2022 with the October 13, 2026 updates.[^c03-kb5064479] |
| NTLMv1 | Removed starting with Windows 11, version 24H2 and Windows Server 2025.[^c03-ntlm-deprecated] Beginning with the October 2026 security update, those versions and Windows 11 25H2 and 26H2 restrict generating NTLMv1-derived credentials for single sign-on by default on devices without Credential Guard, which can break Wi-Fi, Ethernet, and VPN connections that rely on MS-CHAPv2.[^c03-ntlmv1-oct2026] | Events 4024 (audited) and 4025 (blocked) in the NTLM Operational log; the registry value `BlockNtlmv1SSO` sets audit (0) or enforce (1).[^c03-kb5066470] |
| NTLMv2 and LANMAN | Deprecated in Windows Server 2025; NTLMv2 still works but is slated for removal in a future release.[^c03-ws-deprecated] Microsoft's January 2026 plan adds NTLM auditing now, then IAKerb and a local KDC, then network NTLM disabled by default in the next major Windows release.[^c03-ntlm-plan] Microsoft's NTLM FAQ, updated October 19, 2026, says IAKerb and LocalKDC are in Windows Insider preview builds and will be generally available for Windows Server 2025 and Windows 11 "in the coming months"; it gives no date.[^c03-ntlm-faq] Windows Server 2025 also drops the "Do not store LAN Manager hash value on next password change" policy.[^c03-whats-new-2025] | As for NTLM, above. |
| Kerberos RC4 | Deprecated in Windows Server 2025, and Windows Server 2025 domain controllers no longer issue RC4 ticket-granting tickets.[^c03-ws-deprecated][^c03-whats-new-2025] On every supported domain controller version, Microsoft is ending RC4 as the assumed default in phases: the January 13, 2026 updates added audit events; from the April 14, 2026 updates the KDC assumes AES only for accounts with no `msDS-SupportedEncryptionTypes` value, with a temporary rollback setting; and from the July 2026 updates that rollback setting is no longer read.[^c03-kb5073381] What breaks: service accounts whose password was set before the domain generated AES keys, clients that offer only RC4, and keytabs that hold only an RC4 key. Changing an account's password creates its AES keys.[^c03-rc4-detect] Where RC4 can't go yet, Microsoft's guidance is to allow it on that one account, not domain-wide.[^c03-kb5073381] | Events 201–209 in the System log, source Kdcsvc, on each domain controller; events 4768 and 4769 with ticket encryption type 0x17 (RC4); and Microsoft's `List-AccountKeys.ps1` and `Get-KerbEncryptionUsage.ps1` scripts.[^c03-kb5073381][^c03-rc4-detect] |
| Kerberos DES | Disabled by default since Windows Server 2008 R2, and removed from Windows Server 2025 and Windows 11, version 24H2.[^c03-ws-deprecated] | Events 4768 and 4769 with ticket encryption type 0x1 or 0x3.[^c03-rc4-detect] |
| Kerberos across trusts | A referral across a trust uses the trust's encryption types, and Microsoft's troubleshooting article says a trust supports RC4 but not AES by default. Turn on "The other domain supports Kerberos AES Encryption" on both sides, or set it with `ksetup /setenctypeattr`, and test each trust against a Windows Server 2025 domain controller.[^c03-trust-etype] | Kerberos event 14 or `KDC_ERR_ETYPE_NOTSUPP` on cross-domain access.[^c03-trust-etype] |
| Certificate sign-in to Active Directory | Domain controllers have run in Full Enforcement mode since the February 11, 2025 updates, and Compatibility mode ended with the September 9, 2025 updates. A certificate used to sign in needs the SID extension from an enterprise CA or an explicit strong mapping on the account.[^c03-kb5014754-dc] Certificates from CAs outside the forest, PIV cards among them, carry no SID extension; [Book 07, Chapter 06](../b07-pki/06-device-and-user-certificates.md#strong-certificate-mapping-kb5014754) covers their explicit mappings and the name-based strong mapping policy for federal PKI. | Events 39, 40 and 41 in the System log, source Kdcsvc.[^c03-kb5014754-dc] |
| LDAP signing | Required by default for new Active Directory deployments on Windows Server 2025 or later. Upgrades keep existing policy, and if none is set, Windows Server 2025 requires signing.[^c03-ldap-signing] So set the policy explicitly before the first Windows Server 2025 domain controller, or an in-place upgrade changes it. | Events 2887 (daily count of unsigned binds) and 2889 (each client, with LDAP interface event logging at 2).[^c03-ldap-signing] |
| LDAP channel binding | Defaults to "When supported" for new Windows Server 2025 deployments, with auditing on; Windows Server 2022 and earlier default to "Never," with auditing on since the March 2023 updates.[^c03-ldap-cbt] | Events 3039, 3040, 3041, 3074 and 3075 in the Directory Service log.[^c03-ldap-cbt] |
| SMB signing | Windows Server 2025 requires signing on outbound SMB connections by default, and domain controllers still require it inbound. A file server or NAS device that can't sign fails with `STATUS_INVALID_SIGNATURE`, and guest access to shares stops.[^c03-smb-signing] | `Set-SmbClientConfiguration -AuditServerDoesNotSupportSigning $true` logs events 31998 and 31999; the server side logs 3021 and 3022.[^c03-smb-signing] |
| SMB1 | Not installed by default since Windows Server 2019; can't be installed on Windows Server 2028 Preview.[^c03-smb1] | Events 32000 and 32002 in the SMB client Security log.[^c03-smb1] |
| TLS 1.0 and 1.1 | Deprecated in Windows Server 2025.[^c03-ws-deprecated] Windows Server 2025 also requires an RSA key of at least 2,048 bits for TLS server authentication.[^c03-whats-new-2025] Check each server's Schannel `Protocols` registry keys rather than assuming its default. | Schannel event 36871 with internal error state 10013 shows a connection that needed a disabled protocol.[^c03-tls-deprecation] |
| Credential Guard | On by default on eligible domain-joined Windows Server 2025 machines, other than domain controllers. With it on, Kerberos unconstrained delegation, Kerberos DES and NTLMv1 stop working.[^c03-credguard] | Find unconstrained delegation before the upgrade ([Chapter 08](08-assessing-the-forest.md#kerberos-delegation)). |
| Other Windows Server 2025 domain controller changes | Confidential attributes are read and written only over encrypted LDAP connections; the legacy remote SAM password-change methods are blocked by default; a computer account password can't be set to its default value; and the legacy `SupportedEncryptionTypes` registry value is ignored in favor of the Group Policy setting "Network security: Configure encryption types allowed for Kerberos."[^c03-whats-new-2025] | Test provisioning and password-change tools against a Windows Server 2025 domain controller before production ([Chapter 08](08-assessing-the-forest.md#running-old-and-new-domain-controllers-side-by-side)). |

: Status of the Active Directory protocols as of November 2026 {.striped .hover}

### Platform features retiring around the domain

The same releases remove or freeze tools that domain administration still leans on.[^c03-ws-deprecated]

| Feature | Status as of November 2026 | Plan |
|---|---|---|
| Windows PowerShell 2.0 | Removed from Windows Server 2025 starting with the September 2025 update; `powershell -version 2` starts Windows PowerShell 5.1 instead.[^c03-ws-deprecated][^c03-kb5065506] | Remove `-Version 2` from scripts and scheduled tasks. |
| WordPad, the IIS 6 Management Console, SMTP Server and Internet Explorer | Removed from Windows Server 2025. SMTP Server has no replacement in the operating system.[^c03-ws-deprecated] | Move mail relays to Exchange Online or a supported relay. |
| VBScript | Deprecated; a feature on demand, preinstalled in Windows Server 2025 before its removal.[^c03-ws-deprecated] Microsoft's blog says it will no longer be enabled by default around 2027; a removal date is not yet specified.[^c03-vbscript] | Rewrite logon and admin scripts in PowerShell. |
| WMIC | Deprecated; a feature on demand in Windows Server 2025. Removed from Windows 11, version 24H2 and later in August 2026; a removal date for Windows Server is not yet specified.[^c03-ws-deprecated][^c03-removed-client] | Use the PowerShell CIM cmdlets. |
| Windows Server Update Services (WSUS) | Deprecated: no new features, still supported and still receiving updates, with no current plans to remove it from Windows Server 2025.[^c03-ws-deprecated][^c03-wsus] | Plan Azure Update Manager for servers and Intune or Windows Autopatch for clients. |
| Windows Internal Database | Deprecated and to be removed in a future release. AD FS, IPAM, RD Connection Broker and WSUS use it.[^c03-ws-deprecated] | Don't build new dependencies on it; plan SQL Server where the service stays. |
| Remote Mailslots and the Computer Browser service | Deprecated; Remote Mailslots are disabled by default in Windows Server 2025.[^c03-ws-deprecated][^c03-whats-new-2025] | Replace applications that still use them. |
| Windows Server 2025 functional level and 32k database pages | Optional, and only once every domain controller runs Windows Server 2025. The 32k page size can't be undone.[^c03-whats-new-2025] | [Chapter 08](08-assessing-the-forest.md#functional-levels) covers the decision. |

: Platform features retiring around the domain, as of November 2026 {.striped .hover}

**Windows Server 2028 is in preview.** Microsoft Learn lists it as a preview release, gives no release date, and says its removal and deprecation plans can change before release.[^c03-ws2028-removed] Of what Learn lists for it, these matter to the domain: the WINS server role, SMBv1, VBScript, WMIC and the WSUS server role are removed, and Windows PowerShell 5.1 is deprecated, with PowerShell 7 included alongside it.[^c03-ws2028-removed][^c03-ws2028-new] The preview can also join Microsoft Entra ID without Active Directory Domain Services, take sign-in with Microsoft Entra accounts, and enroll in Intune where a tenant opts in to server enrollment, which is off by default and meant for nonproduction evaluation; and new Server Core installations start with hardened security defaults, identity and authentication among them.[^c03-ws2028-new] Neither page mentions NTLM. Microsoft hasn't said that Windows Server 2028 is the "next major release" in which network NTLM is off by default, so plan on the NTLM status in the table above, not on a release name.

The source material for this chapter called NTLM simply "legacy." That understates the schedule: NTLMv1 is already gone from current Windows, and Microsoft has said network NTLM will be off by default in the next major release, though the code stays so administrators can turn it back on by policy.[^c03-ntlm-plan] An agency that waits for the cutover to find its NTLM dependencies will find them in production. That's why NTLM audit data is a named export request in the read-only discovery gap list in [Chapter 07](07-read-only-discovery.md).

## Cryptography

| Purpose | Active Directory | Microsoft Entra ID |
|---|---|---|
| Stored password | NT hash, an MD4 hash of the password[^c03-phs] | For synced users, a salted PBKDF2-HMAC-SHA256 hash of the NT hash; the original MD4 hash isn't sent to the cloud and can't be replayed on-premises[^c03-phs] |
| Ticket or token protection | Kerberos encryption types; RC4 deprecated, AES preferred[^c03-ws-deprecated] | JWT signatures from asymmetric keys such as RS256, published through the tenant's OpenID Connect metadata and rotated on a schedule[^c03-tokens] |
| Transport | LDAP signing and sealing, LDAPS, SMB signing | TLS on every endpoint; the provisioning service connects to applications over TLS 1.2[^c03-provisioning] |
| User credential | Password; smart card logon | Passkeys (FIDO2), certificate-based authentication with PIV, Windows Hello for Business[^c03-ms-m2209] |

: Cryptography in the two worlds {.striped .hover}

The source table listed ES256 and ES384 among Entra's token-signing algorithms and said the cloud hash lives "in an HSM-backed boundary." Microsoft's documentation shows RS256 as the signing algorithm for Entra access and ID tokens and doesn't make the HSM claim for password hashes, so both statements are dropped here.[^c03-tokens]

## Languages and tooling

Most languages carry over; the libraries and endpoints underneath them change.

| Language | Active Directory era | Entra ID era |
|---|---|---|
| PowerShell | `ActiveDirectory` module from RSAT, talking to Active Directory Web Services on a domain controller[^c03-adws] | Microsoft Graph PowerShell SDK and Microsoft Entra PowerShell, both authenticating with MSAL[^c03-graph-ps-migration] |
| .NET (C#) | `System.DirectoryServices`, `System.DirectoryServices.AccountManagement` | MSAL.NET, Microsoft.Identity.Web, the Microsoft Graph SDK, Azure.Identity[^c03-msal] |
| Python | python-ldap, ldap3, pywin32 | MSAL Python, the Microsoft Graph SDK, azure-identity[^c03-msal] |
| JavaScript and TypeScript | Rare | MSAL.js for browser apps, MSAL Node, MSAL React and Angular[^c03-msal] |
| Java and Go | Java via JNDI over LDAP | MSAL Java and MSAL Go[^c03-msal] |
| VBScript | Logon scripts and directory automation | Deprecated in Windows; available as a Feature on Demand in Windows Server 2025 before removal; rewrite in PowerShell[^c03-ws-deprecated] |
| C++ | Native clients over ADSI, LDAP, and SSPI | Little greenfield identity work; native apps usually use MSAL for their platform |
| YAML | Little use | Pipeline definitions, parameter files, and policy-as-code repositories |

: Languages and libraries in the two worlds {.striped .hover}

### The retired modules

PowerShell stayed the primary administration language, but three modules that many scripts still import are gone. Microsoft Learn lists the Azure AD, Azure AD Preview, and MSOnline modules as deprecated and points to Microsoft Graph PowerShell instead.[^c03-graph-ps-migration] MSOnline stopped working between early April and late May 2025, and Microsoft scheduled the AzureAD module's retirement for later in 2025, after the MSOnline migration.[^c03-msol-retire] Microsoft's own security checklist now includes a check to block the legacy Azure AD PowerShell application in the tenant.[^c03-configure-security] Any script that calls `Connect-MsolService` or `Connect-AzureAD` should be treated as already broken. Microsoft publishes cmdlet maps from both old modules to Microsoft Graph PowerShell and to Microsoft Entra PowerShell, which offers a backward-compatibility option for AzureAD scripts.[^c03-entra-ps]

The same task in each world shows the protocol shift inside a familiar language. The Active Directory version reads from a domain controller. The Graph version gets an OAuth token with a named permission scope and calls a REST API.

::: {.callout-warning}
## Illustrative code
The code in this chapter is illustrative. It hasn't been tested against a production forest or tenant. Review it, and run it first in a test environment with read-only permissions.
:::

```powershell
# Active Directory: the RSAT ActiveDirectory module queries a domain controller
Import-Module ActiveDirectory
Get-ADUser -Filter "Department -eq 'Finance'" -Properties Department, Manager |
    Select-Object SamAccountName, Department, Manager

# Microsoft Entra ID: Microsoft Graph PowerShell gets an OAuth token, then calls Graph
Connect-MgGraph -Scopes "User.Read.All"
Get-MgUser -Filter "department eq 'Finance'" -Property "userPrincipalName,department" -All |
    Select-Object UserPrincipalName, Department
```

Two differences matter more than the syntax. The Graph session carries a consented permission (`User.Read.All`) that shows up in the tenant's audit trail, while the Active Directory session runs with whatever rights the signed-in account holds. And the Graph call works from any network that can reach the service; it doesn't need line of sight to a domain controller.

## Infrastructure, pipelines, and compliance as code

Three layers that Active Directory never had grow up around Entra ID.

- **Infrastructure as code.** The Microsoft Graph Bicep extension lets a Bicep template declare Entra resources, such as groups, applications, and service principals, next to Azure resources, and deploy them repeatably.[^c03-graph-bicep] It covers a limited set of resource types today: role-assignable groups can't be deployed through it, and application passwords aren't supported.[^c03-graph-bicep-limits] Other declarative tools fill gaps; the program doesn't prescribe one.
- **Pipelines as code.** In the program's design, changes to identity configuration move through YAML pipelines with review and approval, the same way application code does.
- **Compliance as code.** NIST's Open Security Controls Assessment Language (OSCAL) defines eight models in three layers: catalog, profile, and control mapping (control layer); system security plan and component definition (implementation layer); and assessment plan, assessment results, and plan of action and milestones (assessment layer).[^c03-oscal] The source material listed seven; the control mapping model is the newer addition. Generating these from the configuration, instead of writing them in Word, is what makes the evidence in [Appendix A](appendix-a-federal-requirements-crosswalk.md) regenerable.

## The eight core concepts of directory migration

The Federal Modernization Program frames every migration workstream with eight concepts. They're the program's own architecture principles, not external standards, and they apply beyond identity. Directory migration is where most of them are tested first.

| # | Core concept | What it means |
|---|---|---|
| 1 | Single source of truth | Every claim has one authoritative origin. Every other representation is a pointer, not a copy. |
| 2 | Conversation as the atomic unit | Each interaction binds identity, certificates, addressing, path, quality of service, and telemetry together. |
| 3 | Identity as the root namespace | Addresses, certificates, subnets, policies, and telemetry events all derive from identity. |
| 4 | Deterministic addressing | Addressing is derived from identity and driven by policy. |
| 5 | Certificate-anchored overlay | Mutual TLS anchors tunnels, services, and trust relationships. |
| 6 | Telemetry as control | Telemetry is a real-time control input, not passive reporting. |
| 7 | Embedded governance | Governance runs through orchestrated workflows, not manual tickets. |
| 8 | User experience first | If governance was done right, the migration is invisible to end users. |

: The eight core concepts {.striped .hover}

### How the concepts map to the migration adapters

The program breaks directory migration into adapters, each one an interface to a service that Active Directory either provides or underpins. Each adapter names the concepts it has to satisfy.

| Adapter | Concepts | Why |
|---|---|---|
| IP address management | 1, 4 | Addressing records have one master and are derived from identity, not maintained by hand. |
| PKI | 5 | Certificates anchor service and device trust once Kerberos is no longer the trust mechanism. |
| RADIUS | 3, 5 | Network access decisions key off identity and certificates instead of domain group membership. |
| LDAP proxy | 3 | Applications that still bind over LDAP get identity from the authoritative source, not a stale copy. |
| Directory synchronization engine | 1 | Retiring sync is the moment the single source of truth moves to the cloud identity platform. |
| Device management | 7 | Device configuration moves from Group Policy to workflow-driven policy. |
| NTP | 5 | Time remains a dependency while Kerberos is in use: by default, Kerberos tolerates at most five minutes of clock difference.[^c03-kerberos-skew] |
| Distributed File System | 8 | Users' path names must not break when the namespace behind them changes. |

: Migration adapters and the core concepts they implement {.striped .hover}

The directory synchronization row is the one most programs get wrong. While Microsoft Entra Connect is synchronizing, Active Directory stays the master for synced users and the sync cycle, every 30 minutes by default, is the floor for how fast a change reaches the cloud.[^c03-sync-scheduler] Retiring sync is not a cleanup task at the end. It's the change of authority that concept 1 describes, and it has to be planned as one.

## Why the shift matters

The languages mostly carry over. The protocols, the cryptography, the session unit, and the policy plane don't. A program that treats the move as swapping one admin tool for another will carry Active Directory's silent failures into the new estate: NTLM fallback that nobody audited, services that work only because a service principal name happens to be missing, and database logins that authenticate outside the directory entirely. Those dependencies don't show up in a user count or a group export. They show up when a domain controller is switched off. [Chapter 04](04-the-hidden-migration-surface.md) lays out where they hide, and [Chapter 05](05-delegation-without-ous.md) takes on the other concept that doesn't carry over: delegation through organizational units.

## Key takeaways

1. Identity has moved from directories and tickets to tokens and APIs.
2. Active Directory grants access to a security identifier, so every permission that names one needs a plan.
3. The old Windows protocols are being hardened and retired. Plans built on 2015 defaults misjudge both the risk and the breakage.
4. Most languages carry over. The protocols, the cryptography, the session unit and the policy plane don't.
5. Treating the move as a change of admin tool carries the old silent failures into the new estate.

::: {.callout-tip}
## Continue the book
[← Previous: Chapter 02 — The Structural Problem](02-the-structural-problem.md) · [Book index](index.md) · [Next: Chapter 04 — The Hidden Migration Surface →](04-the-hidden-migration-surface.md)
:::

[^c03-ca-overview]: Microsoft Learn, "What is Conditional Access?," <https://learn.microsoft.com/entra/identity/conditional-access/overview> (accessed Oct 20, 2026).
[^c03-onprem-sso]: Microsoft Learn, "Cloud-native endpoints and on-premises resources," <https://learn.microsoft.com/intune/solutions/cloud-native-endpoints/on-premises-resources> (accessed Oct 20, 2026).
[^c03-phs]: Microsoft Learn, "Implement password hash synchronization with Microsoft Entra Connect Sync," <https://learn.microsoft.com/entra/identity/hybrid/connect/how-to-connect-password-hash-synchronization> (accessed Oct 20, 2026).
[^c03-rfc4120]: IETF, RFC 4120, *The Kerberos Network Authentication Service (V5)*, July 2005, <https://www.rfc-editor.org/rfc/rfc4120> (accessed Oct 20, 2026).
[^c03-rfc4178]: IETF, RFC 4178, *The Simple and Protected Generic Security Service Application Program Interface (GSS-API) Negotiation Mechanism*, October 2005, <https://www.rfc-editor.org/rfc/rfc4178> (accessed Oct 20, 2026).
[^c03-rfc6749]: IETF, RFC 6749, *The OAuth 2.0 Authorization Framework*, October 2012, <https://www.rfc-editor.org/rfc/rfc6749> (accessed Oct 20, 2026).
[^c03-oidc]: OpenID Foundation, *OpenID Connect Core 1.0 incorporating errata set 2*, <https://openid.net/specs/openid-connect-core-1_0.html> (accessed Oct 20, 2026).
[^c03-rfc7643]: IETF, RFC 7643, *System for Cross-domain Identity Management: Core Schema*, September 2015, <https://www.rfc-editor.org/rfc/rfc7643> (accessed Oct 20, 2026).
[^c03-rfc7644]: IETF, RFC 7644, *System for Cross-domain Identity Management: Protocol*, September 2015, <https://www.rfc-editor.org/rfc/rfc7644> (accessed Oct 20, 2026).
[^c03-entra-scim]: Microsoft Learn, "SCIM support in Microsoft Entra ID," <https://learn.microsoft.com/entra/identity/app-provisioning/scim-support-in-entra-id> (accessed Oct 20, 2026).
[^c03-pop]: Microsoft Learn, "Proof-of-Possession (PoP) tokens," MSAL.NET documentation, <https://learn.microsoft.com/entra/msal/dotnet/advanced/proof-of-possession-tokens> (accessed Oct 20, 2026).
[^c03-rfc8705]: IETF, RFC 8705, *OAuth 2.0 Mutual-TLS Client Authentication and Certificate-Bound Access Tokens*, February 2020, <https://www.rfc-editor.org/rfc/rfc8705> (accessed Oct 20, 2026).
[^c03-rfc9449]: IETF, RFC 9449, *OAuth 2.0 Demonstrating Proof of Possession (DPoP)*, September 2023, <https://www.rfc-editor.org/rfc/rfc9449> (accessed Oct 20, 2026).
[^c03-token-protection]: Microsoft Learn, "Token Protection in Microsoft Entra Conditional Access," <https://learn.microsoft.com/entra/identity/conditional-access/concept-token-protection> (accessed Oct 20, 2026).
[^c03-ms-m2209]: Microsoft Learn, "Meet multifactor authentication requirements of memorandum 22-09," <https://learn.microsoft.com/entra/standards/memo-22-09-multi-factor-authentication> (accessed Oct 20, 2026).
[^c03-cba]: Microsoft Learn, "What is Microsoft Entra certificate-based authentication?," <https://learn.microsoft.com/entra/identity/authentication/concept-certificate-based-authentication> (accessed Oct 20, 2026).
[^c03-kcd]: Microsoft Learn, "Windows authentication - Kerberos constrained delegation with Microsoft Entra ID," <https://learn.microsoft.com/entra/architecture/auth-kcd> (accessed Oct 20, 2026).
[^c03-obo]: Microsoft Learn, "Microsoft identity platform and OAuth 2.0 On-Behalf-Of flow" (the middle tier "only uses delegated scopes and not application roles"), <https://learn.microsoft.com/entra/identity-platform/v2-oauth2-on-behalf-of-flow> (accessed Oct 27, 2026).
[^c03-ca-conditions]: Microsoft Learn, "Conditional Access: Conditions," <https://learn.microsoft.com/entra/identity/conditional-access/concept-conditional-access-conditions> (accessed Oct 20, 2026).
[^c03-ntlm-deprecated]: Microsoft Learn, "Deprecated features for Windows client," <https://learn.microsoft.com/windows/whats-new/deprecated-features> (accessed Oct 20, 2026).
[^c03-ntlmv1-oct2026]: Microsoft Learn, "Windows message center," entry "Take action: NTLMv1 hardening changes might affect network connections on devices without Credential Guard," October 14, 2026, <https://learn.microsoft.com/windows/release-health/windows-message-center> (accessed Oct 20, 2026).
[^c03-ws-deprecated]: Microsoft Learn, "Features removed or no longer developed in Windows Server," <https://learn.microsoft.com/windows-server/get-started/removed-deprecated-features-windows-server> (accessed Oct 20, 2026).
[^c03-ntlm-plan]: Microsoft Windows IT Pro Blog, "Advancing Windows security: Disabling NTLM by default," January 29, 2026, <https://techcommunity.microsoft.com/blog/windows-itpro-blog/advancing-windows-security-disabling-ntlm-by-default/4489526> (accessed Oct 20, 2026).
[^c03-ntlm-faq]: Microsoft Windows IT Pro Blog, "Retiring NTLM: Frequently asked questions," September 9, 2026, updated October 19, 2026, <https://techcommunity.microsoft.com/blog/windows-itpro-blog/retiring-ntlm-frequently-asked-questions/4550522> (accessed Nov 22, 2026). "Both features are currently available in Windows Insider preview builds"; "They will be generally available for Windows Server 2025 and Windows 11 in the coming months."
[^c03-ws2028-removed]: Microsoft Learn, "Features removed or no longer developed in Windows Server," Windows Server 2028 (Preview) tabs, <https://learn.microsoft.com/windows-server/get-started/removed-deprecated-features-windows-server> (accessed Nov 22, 2026). "Windows Server 2028 is in preview"; the removal and deprecation plans "can change before release." Removed: the WINS server role, DirectAccess, PPTP and L2TP remote access, SMBv1, VBScript, WMIC, the WSUS server role, legacy BIOS boot, MultiPoint Services, Shielded VMs, ATSVC and .NET Framework 3.5 as an inbox component. Deprecated: BranchCache, the WDS server role, Windows PowerShell 5.1 and Windows Sockets Direct.
[^c03-ws2028-new]: Microsoft Learn, "Windows Server 2028 Preview: New features," <https://learn.microsoft.com/windows-server/get-started/whats-new-windows-server-2028> (accessed Nov 22, 2026). "Windows Server 2028 is currently in PREVIEW"; Microsoft Entra ID join "without requiring Active Directory Domain Services for the join"; Intune server enrollment "is off by default and intended for nonproduction preview evaluation"; secure-by-default settings for new Server Core installations; PowerShell 7 alongside Windows PowerShell 5.1. The page doesn't mention NTLM.
[^c03-ldap-signing]: Microsoft Learn, "LDAP signing overview for Active Directory Domain Services," <https://learn.microsoft.com/windows-server/identity/ad-ds/ldap-signing> (accessed Oct 20, 2026).
[^c03-ldap-cbt]: Microsoft Learn, "LDAP channel binding overview for Active Directory Domain Services," <https://learn.microsoft.com/windows-server/identity/ad-ds/ldap-channel-binding> (accessed Oct 20, 2026; events rechecked Nov 13, 2026).
[^c03-whats-new-2025]: Microsoft Learn, "What's new in Windows Server 2025," section "Active Directory Domain Services" and the TLS and SMB sections, <https://learn.microsoft.com/windows-server/get-started/whats-new-windows-server-2025> (accessed Nov 13, 2026).
[^c03-kb5073381]: Microsoft Support, "How to manage Kerberos KDC usage of RC4 for service account ticket issuance changes related to CVE-2026-20833" (KB5073381), timeline and events 201–209, <https://support.microsoft.com/kb/5073381> (accessed Nov 13, 2026).
[^c03-rc4-detect]: Microsoft Learn, "Detect and remediate RC4 usage in Kerberos," <https://learn.microsoft.com/windows-server/security/kerberos/detect-remediate-rc4-kerberos> (accessed Nov 13, 2026).
[^c03-trust-etype]: Microsoft Learn, "Kerberos unsupported etype error when you access a resource in a trusted domain," <https://learn.microsoft.com/troubleshoot/windows-server/windows-security/unsupported-etype-error-accessing-trusted-domain> (accessed Nov 13, 2026).
[^c03-kb5014754-dc]: Microsoft Support, "KB5014754: Certificate-based authentication changes on Windows domain controllers," <https://support.microsoft.com/topic/kb5014754-certificate-based-authentication-changes-on-windows-domain-controllers-ad2c23b0-15d8-4340-a468-4d4f3b188f16> (accessed Nov 13, 2026).
[^c03-kb5066470]: Microsoft Support, "Manage NTLMv1 changes and prevent network authentication issues in Windows" (KB5066470), <https://support.microsoft.com/help/5066470> (accessed Nov 13, 2026).
[^c03-kb5064479]: Microsoft Support, "Overview of NTLM auditing enhancements in Windows 11, version 24H2, Windows Server 2019, and later versions" (KB5064479), <https://support.microsoft.com/help/5064479> (accessed Nov 13, 2026).
[^c03-smb-signing]: Microsoft Learn, "Control SMB signing behavior" and "Overview of SMB signing," <https://learn.microsoft.com/windows-server/storage/file-server/smb-signing> and <https://learn.microsoft.com/windows-server/storage/file-server/smb-signing-overview> (accessed Nov 13, 2026).
[^c03-smb1]: Microsoft Learn, "SMBv1 isn't installed by default in Windows," <https://learn.microsoft.com/windows-server/storage/file-server/troubleshoot/smbv1-not-installed-by-default-in-windows> (accessed Jan 2, 2027).
[^c03-tls-deprecation]: Microsoft Learn, "TLS 1.0 and TLS 1.1 deprecation in Windows," <https://learn.microsoft.com/windows/win32/secauthn/tls-10-11-deprecation-in-windows> (accessed Nov 13, 2026).
[^c03-credguard]: Microsoft Learn, "Credential Guard overview," sections on default enablement and the features it blocks, <https://learn.microsoft.com/windows/security/identity-protection/credential-guard/> (accessed Nov 13, 2026).
[^c03-kb5065506]: Microsoft Support, "Windows PowerShell 2.0 removal from Windows" (KB5065506), <https://support.microsoft.com/topic/fe6d1edc-2ed2-4c33-b297-afe82a64200a> (accessed Nov 13, 2026).
[^c03-vbscript]: Microsoft Windows IT Pro Blog, "VBScript deprecation: Timelines and next steps," May 22, 2024, <https://techcommunity.microsoft.com/blog/windows-itpro-blog/vbscript-deprecation-timelines-and-next-steps/4148301> (accessed Nov 13, 2026).
[^c03-removed-client]: Microsoft Learn, "Features and functionality removed in Windows client," <https://learn.microsoft.com/windows/whats-new/removed-features> (accessed Nov 13, 2026).
[^c03-wsus]: Microsoft Learn, "Windows Server Update Services (WSUS) overview," and Microsoft Windows IT Pro Blog, "Windows Server Update Services (WSUS) deprecation," September 20, 2024, <https://learn.microsoft.com/windows-server/administration/windows-server-update-services/get-started/windows-server-update-services-wsus> and <https://techcommunity.microsoft.com/blog/windows-itpro-blog/windows-server-update-services-wsus-deprecation/4250436> (accessed Nov 13, 2026).
[^c03-tokens]: Microsoft Learn, "Access tokens in the Microsoft identity platform," <https://learn.microsoft.com/entra/identity-platform/access-tokens> (accessed Oct 20, 2026).
[^c03-provisioning]: Microsoft Learn, "How Application Provisioning works in Microsoft Entra ID," <https://learn.microsoft.com/entra/identity/app-provisioning/how-provisioning-works> (accessed Oct 20, 2026).
[^c03-adws]: Microsoft Learn, "Configure the Active Directory Web Services (ADWS) to start automatically on all the servers," Microsoft Engage Center, <https://learn.microsoft.com/services-hub/microsoft-engage-center/health/remediation-steps-ad/configure-the-active-directory-web-services-adws-to-start-automatically-on-all-servers> (accessed Oct 20, 2026).
[^c03-graph-ps-migration]: Microsoft Learn, "Upgrade from Azure AD PowerShell to Microsoft Graph PowerShell," <https://learn.microsoft.com/powershell/microsoftgraph/migration-steps> (accessed Oct 20, 2026).
[^c03-msal]: Microsoft Learn, "Overview of the Microsoft Authentication Library (MSAL)," <https://learn.microsoft.com/entra/msal/overview> (accessed Oct 20, 2026).
[^c03-msol-retire]: Microsoft Learn, "Archive for Microsoft Entra releases and announcements," January 2025 entry "Take action to avoid impact when legacy MSOnline and AzureAD PowerShell modules retire," <https://learn.microsoft.com/entra/fundamentals/whats-new-archive> (accessed Oct 20, 2026).
[^c03-configure-security]: Microsoft Learn, "Configure Microsoft Entra for increased security (Preview)," <https://learn.microsoft.com/entra/fundamentals/configure-security> (accessed Oct 20, 2026).
[^c03-entra-ps]: Microsoft Learn, "What is Microsoft Entra PowerShell?," <https://learn.microsoft.com/powershell/entra-powershell/overview> (accessed Oct 20, 2026).
[^c03-graph-bicep]: Microsoft Learn, "Bicep templates for Microsoft Graph resources," <https://learn.microsoft.com/graph/templates/bicep/overview-bicep-templates-for-graph> (accessed Oct 20, 2026).
[^c03-graph-bicep-limits]: Microsoft Learn, "Microsoft Graph Bicep feature limitations and restrictions," <https://learn.microsoft.com/graph/templates/bicep/limitations> (accessed Oct 20, 2026).
[^c03-oscal]: National Institute of Standards and Technology, "OSCAL: Layers and Models," <https://pages.nist.gov/OSCAL/learn/concepts/layer/> (accessed Oct 20, 2026).
[^c03-kerberos-skew]: Microsoft Learn, "Kerberos protocol registry entries and KDC configuration keys in Windows," <https://learn.microsoft.com/troubleshoot/windows-server/windows-security/kerberos-protocol-registry-kdc-configuration-keys> (accessed Oct 20, 2026).
[^c03-sync-scheduler]: Microsoft Learn, "Microsoft Entra Connect Sync: Scheduler," <https://learn.microsoft.com/entra/identity/hybrid/connect/how-to-connect-sync-feature-scheduler> (accessed Oct 20, 2026).
[^c03-principals]: Microsoft Learn, "Security principals," <https://learn.microsoft.com/windows-server/identity/ad-ds/manage/understand-security-principals> (accessed Nov 9, 2026).
[^c03-sids]: Microsoft Learn, "Security identifiers," sections "How SIDs work," "SID architecture," "SIDs and globally unique identifiers" and "Well-known SIDs," <https://learn.microsoft.com/windows-server/identity/ad-ds/manage/understand-security-identifiers> (accessed Nov 9, 2026).
[^c03-special-identities]: Microsoft Learn, "Special identity groups," <https://learn.microsoft.com/windows-server/identity/ad-ds/manage/understand-special-identities-groups> (accessed Nov 9, 2026).
[^c03-sid-history]: Microsoft Learn, "Security assessment: Unsecure SID History attributes," <https://learn.microsoft.com/defender-for-identity/security-posture-assessments/accounts>, and "netdom trust" (`/quarantine` accepts only SIDs from the directly trusted domain), <https://learn.microsoft.com/windows-server/administration/windows-commands/netdom-trust> (accessed Nov 9, 2026).
[^c03-graph-user]: Microsoft Learn, "user resource type," `onPremisesSecurityIdentifier`, <https://learn.microsoft.com/graph/api/resources/user?view=graph-rest-1.0> (accessed Nov 9, 2026).
[^c03-graph-group]: Microsoft Learn, "group resource type," `securityIdentifier` and `onPremisesSecurityIdentifier`, <https://learn.microsoft.com/graph/api/resources/group?view=graph-rest-1.0> (accessed Nov 9, 2026).
[^c03-local-admin]: Microsoft Learn, "Manage local administrators on Microsoft Entra joined devices," <https://learn.microsoft.com/entra/identity/devices/assign-local-admin> (accessed Nov 9, 2026).
[^c03-lug-csp]: Microsoft Learn, "Policy CSP - LocalUsersAndGroups" (Entra group SIDs of the form `S-1-12-1-…`), <https://learn.microsoft.com/windows/client-management/mdm/policy-csp-localusersandgroups> (accessed Nov 9, 2026).
[^c03-adds-overview]: Microsoft Learn, "Active Directory Domain Services overview" (sign-in authentication and access control integrated with AD DS; domain controllers hold and replicate the directory), <https://learn.microsoft.com/windows-server/identity/ad-ds/get-started/virtual-dc/active-directory-domain-services-overview> (accessed Nov 9, 2026).
[^c03-compare]: Microsoft Learn, "Compare Active Directory to Microsoft Entra ID" (SaaS apps need a federation system such as AD FS; domain-joined Windows devices managed with Group Policy, Entra-joined devices with Intune), <https://learn.microsoft.com/entra/fundamentals/compare> (accessed Nov 9, 2026).
[^c03-adfs-overview]: Microsoft Learn, "AD FS Overview," <https://learn.microsoft.com/windows-server/identity/ad-fs/ad-fs-overview> (accessed Nov 9, 2026).
