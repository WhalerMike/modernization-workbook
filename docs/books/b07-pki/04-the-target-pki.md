---
title: "Chapter 04 — The Target PKI: Cloud PKI, AD CS and Federal PKI"
description: "The target certificate architecture: what Microsoft Cloud PKI can and can't issue, its two deployment models and the decision matrix between them, what AD CS is kept for, where Federal PKI fits for PIV, and how CyberArk Certificate Manager covers lifecycle management across issuers."
doc-type: workbook-chapter
audience: [Executive, Technical, Customer]
family: b07-pki
book: B07
part: What
series-order: 4
status: baseline
lifecycle: active
tiers_adopted: []
lifecycle_review: 2027-04-01
---

# Chapter 04 — The Target PKI: Cloud PKI, AD CS and Federal PKI

*There's no single replacement for AD CS; the target is four issuers, each chosen for the subjects only it can serve, held together by one root of trust decision and one lifecycle platform.*

::: {.callout-note}
## In this chapter
What Microsoft Cloud PKI is, what it can issue and to whom, and its licensing and cloud availability. Its two deployment models, a cloud root or a cloud issuing CA anchored to your own root, with the decision matrix and the program's recommendation. What AD CS is retained for, including the issuer decision for internal server certificates that [Chapter 02](02-what-ad-cs-holds-up.md) left open. Where the Federal PKI fits for PIV. How certificate lifecycle management with CyberArk Certificate Manager spans all of them.
:::

![The chapter on one page.](../../images/diagrams/b07-pki/art/ch04-opening.png){#fig-ch04-opening fig-alt="Chapter overview. The Target PKI: There is no one replacement. There are four, and each has its own job. Part 1, Microsoft Cloud PKI: Managed devices. Laptops and phones; Not servers. Part 2, AD CS, what is left: Inside names. Domain controllers; Internal servers. Part 3, A public CA: Outside names. Public websites. Part 4, Federal PKI: People. PIV cards. What you choose: Keep your own root (Our recommendation); Or start a new one in the cloud (Then everything must learn to trust it). Over all four: One tool keeps track, and renews the servers (CyberArk Certificate Manager). Ask who must trust it. That tells you who should issue it."}

The PKI guide this book replaces described Microsoft Cloud PKI as eliminating "the need for on-premises ADCS infrastructure for most certificate use cases." That's true for devices and wrong for the estate. Cloud PKI issues certificates to devices enrolled in Microsoft Intune, and only to them.[^c04-cpki-fund] Domain controllers, servers, network equipment, code-signing keys and PIV cards are all outside that boundary, and together they hold up much of what [Chapter 02](02-what-ad-cs-holds-up.md) inventoried.

So the target isn't "Cloud PKI instead of AD CS." It's an issuer for each class of subject: Cloud PKI for Intune-managed devices, AD CS for the things only it can serve, the Federal PKI for PIV, and public CAs for names the internet must trust. Microsoft Entra ID sits beside all of them as a relying party, not an issuer ([Book 02, Chapter 04](../b02-identity/04-the-hidden-migration-surface.md)). A certificate lifecycle management (CLM) platform inventories and renews across the issuers that don't manage their own lifecycle.

![Each class of subject gets the issuer that can serve it; the lifecycle platform covers the issuers that don't renew their own certificates.](../../images/diagrams/b07-pki/art/ch04-issuer-map.png){#fig-ch04-issuer-map fig-alt="Four issuers and what each serves. Microsoft Cloud PKI serves managed devices through SCEP and Intune: Windows, macOS, iOS and Android. Retained AD CS serves what only it can: domain controllers and LDAPS, servers, NPS and RADIUS, network devices, and code signing. A public CA serves names the internet must trust. The Federal PKI issues PIV cards through the card management system. CyberArk Certificate Manager, the certificate lifecycle platform, handles discovery, inventory, ownership and renewal for AD CS and public CA certificates. Microsoft Entra ID is a relying party, not an issuer: it checks certificates from Cloud PKI, AD CS and the Federal PKI against its trust store."}

## Microsoft Cloud PKI

Cloud PKI is a Microsoft-hosted PKI managed in the Intune admin center. It hosts the root and issuing CAs, a SCEP registration authority for each issuing CA, the CRL distribution point and the Authority Information Access (AIA) endpoint, which together replace the on-premises CA, NDES server and Intune Certificate Connector for device certificates.[^c04-cpki] The device builds its own key pair and request, so the private key never leaves the device; the registration authority checks the request against an Intune-signed challenge before the issuing CA signs it.[^c04-cpki] [Chapter 06](06-device-and-user-certificates.md) covers the profiles that drive it.

### What it can and can't issue

| Cloud PKI can | Cloud PKI can't |
|---|---|
| Issue leaf certificates to Intune MDM-enrolled Android, iOS/iPadOS, macOS and Windows devices whose platform supports the Intune SCEP profile[^c04-cpki] | Issue to anything not enrolled in Intune. Microsoft states plainly that it issues only to MDM-enrolled devices.[^c04-cpki-fund] Intune's supported platforms don't include Windows Server,[^c04-intune-platforms] so no domain controller, NPS server, web server or SQL Server gets a Cloud PKI certificate ([Book 05, Chapter 09](../b05-devices/09-servers-under-azure-arc.md)) |
| Issue user and device client-authentication certificates for Wi-Fi, VPN and other certificate-based authentication[^c04-cpki-fund] | Issue the TLS server certificates that RADIUS servers, Wi-Fi infrastructure and VPN gateways present to clients. Microsoft says these must come from another PKI or CA[^c04-cpki-deploy] |
| Issue through SCEP, renew and revoke, with RSA 2048, 3072 or 4096 and SHA-256, SHA-384 or SHA-512[^c04-cpki] | Issue through PKCS or imported PKCS profiles; leaf issuance is SCEP only.[^c04-cpki] The guide's use-case map paired Cloud PKI with PKCS for server deployment; that's corrected in [Chapter 02](02-what-ad-cs-holds-up.md) |
| Publish a CRL for each CA, valid seven days, republished every 3.5 days and on every revocation[^c04-cpki] | Answer OCSP; its documented features include CRL and AIA endpoints but no OCSP responder.[^c04-cpki] Entra CBA doesn't use OCSP either[^c04-cba-overview] |
| Host up to three CAs per tenant, counting Cloud PKI root, Cloud PKI issuing and BYOCA issuing CAs together[^c04-cpki] | Offer a data residency option[^c04-cpki] |

![What Cloud PKI can and can't issue to.](../../images/diagrams/b07-pki/art/ch04-cloud-pki-reach.png){#fig-ch04-cloud-pki-reach fig-alt="Cloud PKI can issue to Windows and macOS computers, iPhone, iPad and Android devices enrolled in Intune, and to users on those devices for Wi-Fi and VPN sign-in. It cannot issue to domain controllers or any other Windows Server; to RADIUS, VPN and web servers, whose TLS certificates come from another CA; or to anything not enrolled, such as network gear, code signing and PIV cards."}

The three-CA ceiling is a design constraint, not a footnote. A two-tier cloud hierarchy uses two of the three; a BYOCA design uses one per issuing CA. Plan the CA count before creating anything, because a CA's extended key usages can't be edited after creation, and adding an EKU later means creating a new CA.[^c04-cpki-configure]

![How the two deployment models use the three CAs a tenant can hold.](../../images/diagrams/b07-pki/art/ch04-three-ca-limit.png){#fig-ch04-three-ca-limit fig-alt="Cloud PKI allows three CAs per tenant, and a CA's purposes cannot be edited later. A new cloud hierarchy uses two, a cloud root and a cloud issuing CA, and leaves one. Bring your own CA uses one cloud issuing CA and leaves two."}

### Keys

Licensed Cloud PKI CAs use signing and encryption keys held in Azure Managed HSM, which needs no Azure subscription of your own. CAs created during an Intune Suite or standalone Cloud PKI trial use software-backed keys, and those keys can't be converted to HSM-backed keys after purchase.[^c04-cpki] For the root of trust decision below, that means the cloud root's key is Microsoft-managed in an HSM; under BYOCA the root key stays wherever your AD CS root keeps it.

### Licensing

Cloud PKI requires a subscription in addition to Intune Plan 1 or Plan 2.[^c04-cpki] It's available as a standalone add-on and as part of the Intune Suite.[^c04-addons] Microsoft now calls these "advanced capabilities (formerly Microsoft Intune Suite)."[^c04-whatsnew] Starting July 2026, Microsoft 365 E5 and E7 include Cloud PKI for commercial customers; Microsoft says Government plans are planned to align with the enterprise packaging subject to compliance and regulatory requirements.[^c04-whatsnew][^c04-planning] The PKI guide's licensing line ("Intune Suite add-on or standalone Cloud PKI license") was accurate when written; for a government tenant, confirm the entitlement on the current SKU rather than assuming the commercial E5 change applies.

### Cloud availability

Intune doesn't have a separate GCC instance: GCC tenants use the commercial Intune service.[^c04-intune-gov] For a GCC tenant, Cloud PKI availability follows the commercial service; licensing is the question to settle (above).

## Two deployment models

Cloud PKI offers two ways to anchor trust, and both can coexist in one tenant.[^c04-cpki-deploy]

- **Cloud PKI root CA.** You create a root and one or more issuing CAs in the cloud, private to the tenant. It's a two-tier hierarchy. The root's validity is 5, 10, 15, 20 or 25 years in the admin center, and an issuing CA's is 2, 4, 6, 8 or 10 years, never longer than its root; the Graph API allows custom periods.[^c04-cpki-configure] Every relying party (devices, RADIUS servers, VPN gateways, web servers) has to be given the new root.[^c04-cpki-deploy]
- **Bring your own CA (BYOCA).** You create an issuing CA in the cloud, Intune generates a certificate signing request, and your private CA signs it. The private CA can be AD CS or a non-Microsoft CA, and N-tier private hierarchies are supported.[^c04-cpki][^c04-cpki-deploy] Relying parties that already trust the private root trust the Cloud PKI issued certificates through the existing chain.[^c04-cpki-deploy]

![A cloud root creates a new trust chain every relying party must learn; BYOCA adds a cloud issuing CA under the root they already trust.](../../images/diagrams/b07-pki/art/ch04-cloud-root-vs-byoca.png){#fig-ch04-cloud-root-vs-byoca fig-alt="Two ways to anchor Cloud PKI. With a Cloud PKI root CA, the cloud root has its key in Azure Managed HSM and is valid 5 to 25 years, and signs a cloud issuing CA valid 2 to 10 years that serves Intune devices through SCEP; the cost is that RADIUS, VPN gateways, web servers and every other relying party need the new root. With bring your own CA, recommended here, your offline AD CS root keeps its key on premises and signs both the AD CS issuing CA, for domain controllers and servers, and a cloud issuing CA whose validity your root sets; the gain is that everyone already trusts the root, though you still deploy the new issuing CA certificate. With BYOCA the root CRL becomes a production dependency and must stay reachable over HTTP, including from Entra ID."}

### What BYOCA actually requires

Four details in Microsoft's procedure correct or sharpen the PKI guide:

- **The signer doesn't have to be the root.** The guide said the offline root must come online to sign the request. Microsoft says the signing CA "can be a root or issuing CA from any tier of the private CA," using AD CS Web Enrollment or `certreq.exe` with the Subordinate Certification Authority template.[^c04-byoca][^c04-pkcs10] The program still signs with the root, at a key ceremony, for the reasons under the recommendation below.
- **The signer sets the terms.** A BYOCA issuing CA's validity period isn't configurable; the signing CA determines it. The signing CA also determines the hash algorithm. The key size you choose for the BYOCA CA (RSA 2048, 3072 or 4096) is the upper bound for SCEP profiles that use it, and 1024-bit keys and SHA-1 aren't supported.[^c04-byoca] Renewal repeats the process: Intune creates a new request, your CA signs it, and the renewed CA is staged for testing before activation.[^c04-renew]
- **The AIA comes from your CA.** A BYOCA issuing CA's AIA property is whatever the private CA's AIA configuration says, and AD CS defaults to an LDAP AIA location. Configure an HTTP AIA location on the signing CA before signing.[^c04-byoca] Microsoft notes that the Android OS requires servers to return the entire certificate chain and doesn't discover missing certificates by following AIA paths, so deploy the full chain to Android-managed devices and the relying parties they talk to.[^c04-cpki-deploy]
- **Relying parties still get one new certificate.** Relying parties already have the private root, but Microsoft recommends also deploying the BYOCA issuing CA certificate to them (by Group Policy for domain members), because AIA retrieval isn't guaranteed on every platform.[^c04-cpki-deploy] Managed devices need the private root and the BYOCA issuing CA through Intune trusted certificate profiles.[^c04-cpki-deploy]

One consequence matters more than any of these. Under BYOCA the private root CRL stays where it is, and every relying party, Entra ID included, must still be able to fetch it. Entra CBA accepts only one CRL distribution point per CA, over HTTP (or HTTPS; HTTP recommended), and fails sign-in if it can't reach a configured CRL.[^c04-cba-overview][^c04-cba-crl] An offline root that publishes its CRL only over LDAP, or publishes it late, breaks the cloud issuer as surely as the on-premises one. The root's CRL schedule is a production dependency for the life of the BYOCA CA.

![How a private root signs a cloud issuing CA, and what to do before and after.](../../images/diagrams/b07-pki/art/ch04-byoca-ceremony.png){#fig-ch04-byoca-ceremony fig-alt="How your root signs a cloud issuing CA. Intune creates a request. At a key ceremony, your offline root, powered on for this, signs it. Intune loads the certificate, whose validity and hash the signer set. At renewal, the renewed CA is staged for testing and then activated. Before you sign, add an HTTP address for AIA, because AD CS uses LDAP by default. After you sign, keep the root CRL on schedule, because sign-in now depends on it."}

### The deployment-model decision matrix

The matrix carries forward the PKI guide's criteria. Rows marked "corrected" changed after verification; the rest are the program's assessment.

| Criterion | Cloud PKI root CA | BYOCA |
|---|---|---|
| Existing private PKI | Not required | Required: a private CA at any tier to sign the request[^c04-byoca] |
| Trust chain | New chain; deploy the new root to every relying party[^c04-cpki-deploy] | Existing chain preserved; also deploy the BYOCA issuing CA certificate[^c04-cpki-deploy] |
| Root key custody | Microsoft-managed in Azure Managed HSM (licensed CAs)[^c04-cpki] | Organization-managed, wherever the AD CS root key is held |
| Validity and algorithms | Chosen at creation within Microsoft's ranges[^c04-cpki-configure] | Set by the signing CA (corrected)[^c04-byoca] |
| Signing ceremony | None | Once at creation and at each renewal; the signer may be the root or an issuing CA (corrected)[^c04-byoca][^c04-renew] |
| Ongoing on-premises dependency | None | The private root's CRL must stay published and reachable over HTTP (added)[^c04-cba-overview] |
| Audit posture | One provider operates the whole chain | The existing root's controls and evidence carry over; its hardening gate ([Chapter 03](03-hardening-what-stays.md)) applies to the cloud issuer too |
| Cross-forest trust | The new root has to reach every forest | Uses the root trust the forests already share |
| CA count (of three per tenant)[^c04-cpki] | Two for a minimal hierarchy | One per BYOCA issuing CA |
| Licensing | Cloud PKI entitlement (corrected from "Intune Suite license only")[^c04-cpki][^c04-whatsnew] | Cloud PKI entitlement plus the cost of keeping the private root |
| Domain controller, LDAPS and server certificates | Can't serve; Cloud PKI issues only to Intune-enrolled devices[^c04-cpki-fund] | Can't serve, for the same reason |
| Rollback | Revert devices to AD CS autoenrollment and redistribute trust | Simpler: the original root and its issuing CAs keep running |

### The program's recommendation

For an organization with an established AD CS hierarchy, an offline root and cross-forest trust, the program's recommended model is BYOCA. It preserves the trust chain every relying party already holds, needs one cloud CA rather than two, and keeps a natural rollback path. For an organization building PKI for the first time alongside cloud-first identity, a Cloud PKI root removes every on-premises dependency.

Three program rules go with the BYOCA choice:

1. **Harden first.** The root's hierarchy passes the [Chapter 03](03-hardening-what-stays.md) gate before it signs a cloud issuing CA.
2. **Sign with the root.** The cloud issuing CA is signed by the offline root, not by an existing AD CS issuing CA. That keeps the cloud issuer a peer of the AD CS issuing CAs, so its validity doesn't depend on theirs and retiring them later doesn't touch it.
3. **Treat the root CRL as production.** Publish it to an internet-reachable HTTP location on a schedule with margin (Microsoft's AD CS design guidance is to publish a CRL at an HTTP internet or extranet location and to set the AIA and CDP locations before a CA issues anything),[^c04-pki-design] monitor it ([Chapter 08](08-lifecycle-monitoring-and-decommissioning.md)), and record the next ceremony date before the current CRL expires.

## AD CS, retained for what only it can do

AD CS stays because some subjects can't be served by Cloud PKI and some protocols are anchored in the domain. The table records what it's kept for and when each use ends. The classifications are from [Chapter 02](02-what-ad-cs-holds-up.md).

| Kept for | Why nothing else serves it now | Ends when |
|---|---|---|
| Domain controller and KDC certificates | Servers can't get Cloud PKI certificates;[^c04-cpki-fund] smart card and certificate logon to the domain needs a DC certificate chaining to a CA in the forest's NTAuth store[^c04-ntauth-3p] | The last domain controller retires |
| LDAPS | Same server limit; LDAP clients need the chain | LDAP-bound applications move ([Book 02, Chapter 04](../b02-identity/04-the-hidden-migration-surface.md)) |
| NPS, RADIUS and VPN gateway server certificates | Cloud PKI doesn't provide relying-party TLS certificates[^c04-cpki-deploy] | RADIUS moves to a successor service. Until then these are internal server certificates under the issuer decision below |
| Internal server TLS, including SQL Server | Servers aren't Intune-managed[^c04-intune-platforms] ([Book 06, Chapter 22](../b06-data-platform/22-where-sql-server-touches-adcs.md)) | See the issuer decision below |
| Network equipment and other non-Intune devices through NDES | Cloud PKI serves only Intune-enrolled devices[^c04-cpki-fund] | The devices are replaced or another enrollment path is approved |
| HSM-held code signing | The key and ceremony stay with the HSM | The signing requirement ends |
| S/MIME issuance and key history | Delivery can move to Intune imported PKCS, but the issuer and its key history stay ([Chapter 02](02-what-ad-cs-holds-up.md)) | Mail encryption moves to another mechanism and old keys are no longer needed |

### The issuer decision for internal server certificates

[Chapter 02](02-what-ad-cs-holds-up.md) classified internal server TLS as BRIDGE until this chapter named its issuer. The workbook's recommendation:

- **Internal names** are issued by the retained AD CS hierarchy, requested and renewed through CyberArk Certificate Manager rather than by hand or by server autoenrollment. That gives every server certificate an owner, an expiry alert and automated renewal in one place ([Chapter 05](05-who-owns-the-certificate-estate.md)). The decision covers NPS and RADIUS servers, VPN gateways, Remote Desktop gateways and SQL Server as well as web servers. Domain controller certificates, which also serve LDAPS, stay on autoenrollment ([Chapter 07](07-coexistence-and-migration.md)).
- **Names the internet must trust** are issued by a public CA, also through the CLM platform, because public lifetimes are on the shrinking CA/Browser Forum schedule ([Chapter 01](01-why-certificates-outlive-every-migration.md)).
- **After Active Directory.** Enterprise CAs need AD; standalone CAs don't use certificate templates.[^c04-templates] When the forest retires, server issuance moves to a standalone AD CS issuing CA under the same root, still driven by the CLM platform, which supports both enterprise and standalone Microsoft CAs.[^c04-tpf-msca] Template-based policy then lives in the CLM platform's policy rather than in AD. That keeps server certificates on the existing trust chain with no new root to distribute.

![Who issues a server's certificate depends on who has to trust the name.](../../images/diagrams/b07-pki/art/ch04-server-issuer.png){#fig-ch04-server-issuer fig-alt="Who issues a server's certificate depends on who has to trust the name. If the internet must trust it, a public CA issues it and the lifecycle platform renews it, because public lifetimes keep getting shorter. If only the agency must trust it, such as web, SQL Server, RADIUS or a VPN gateway, retained AD CS issues it and the lifecycle platform renews it, with an owner and an alert for every certificate. For a domain controller, including LDAPS, retained AD CS issues it through autoenrollment until the last domain controller retires. When Active Directory is gone, server certificates move to a standalone CA under the same root, so no new trust is needed."}

Every retained CA stays under the [Chapter 03](03-hardening-what-stays.md) baseline for as long as it issues. Retirement order and evidence are in [Chapter 08](08-lifecycle-monitoring-and-decommissioning.md).

## Federal PKI for PIV

PIV certificates aren't issued by Cloud PKI or by the program's AD CS, and the migration doesn't change their issuer. The Federal PKI is a network of CAs that issue PIV and PIV-Interoperable credentials, other person certificates and a small number of federal enterprise device certificates. Its root and trust anchor for the federal government is the Federal Common Policy CA G2 (FCPCAG2). Shared service providers operate CAs under the Federal Common Certificate Policy and are contracted to issue the certificates on PIV cards.[^c04-fpki] FIPS 201-3 sets the PIV standard and its PKI requirements.[^c04-fips201] PIV issuance, the card management system and revocation on separation are covered in [Book 03, Chapter 09](../b03-hr-identity/09-credentials-and-certificates.md).

What the target PKI has to do for PIV is trust, not issue:

- **Distribute the federal root.** FCPCAG2 isn't in the Microsoft, Mozilla or Apple trust stores by default, so agencies add it to the trust stores of government-managed devices and servers.[^c04-fpki] Use an Intune trusted certificate profile for managed devices and Group Policy for domain members.
- **Keep NTAuth right while the domain exists.** Smart card logon to the domain with certificates from a non-Microsoft CA needs that issuing CA published to the forest's NTAuth store, and each authenticating domain controller needs a domain controller certificate.[^c04-ntauth-3p] That's one more reason AD CS stays for domain controllers until they retire.
- **Upload the chain to Entra ID.** Entra CBA validates PIV certificates against the CAs in its trust store and checks the issuing CA's HTTP CRL ([Chapter 06](06-device-and-user-certificates.md)); it doesn't issue anything.[^c04-cba-overview]

![The three places that have to trust a PIV card.](../../images/diagrams/b07-pki/art/ch04-piv-trust.png){#fig-ch04-piv-trust fig-alt="The Federal PKI issues the PIV card through the card management system. Three places have to trust it. On devices and servers, add the federal root, which is not in the Microsoft, Mozilla or Apple trust stores by default. On domain controllers, publish the issuing CA to NTAuth for as long as the domain exists. In Microsoft Entra ID, upload the chain and check the CRL over HTTP."}

What the PIV credential is, derived PIV, and accepting other agencies' PIV through federation are in [Chapter 09](09-federal-workforce-credentials.md).

### The contractor PIV path {#the-contractor-piv-path}

**Pending proof.** The contractor PIV path is the program's design and hasn't yet been validated in practice; the criteria for Proved are in the evaluation's [Status and review](../../evaluations/oracle-contingent-worker-contractor-source.md#status-and-review).

Contractors get PIV cards from the same issuers, but no HR record starts or ends them. [Book 03, Chapter 09](../b03-hr-identity/09-credentials-and-certificates.md#the-contractor-piv-path) sets the path; in PKI terms it has four points *(design guidance)*:

- **Issue.** The contractor source's joiner sends the sponsorship request, because FIPS 201-3 allows issuance only once a proper authority has authorized it.[^c04-fips201] No contractor record, no certificate request.
- **Bind.** The card management system writes the certificate binding on every issuance and reissue, for contractors as for employees, and removes the old value ([Chapter 06](06-device-and-user-certificates.md#username-bindings-and-affinity)).
- **Revoke and report.** The card management system publishes termination, revocation and expiry events back to the identity pipeline, where a contractor's termination or expiry ends the engagement. A revocation reaches Entra CBA only when the CA publishes a newer CRL and Entra's cache refreshes,[^c04-cba-crl] so the account disable, not the CRL, is what stops sign-in ([Chapter 09](09-federal-workforce-credentials.md#revocation-at-separation-is-the-hr-leaver-gates-job)).
- **End.** The contractor's end date, capped by the contract's completion date, is the notification that starts FIPS 201-3's 18-hour termination clock for a card that can't be collected.[^c04-fips201] The pipeline sends it on the date; nobody has to remember.

The comparison of contractor sources, and the agency evidence behind these points, is in the evaluation [Contractors as Oracle Contingent Workers](../../evaluations/oracle-contingent-worker-contractor-source.md#part-5-the-contractor-piv-path).

## Certificate lifecycle management

Cloud PKI and Intune handle issuance, renewal and revocation for the certificates they put on managed devices.[^c04-cpki] Nothing Microsoft-native does the same for server certificates from AD CS, public TLS certificates, appliance certificates or certificates nobody inventoried. That gap is the CLM platform's job: discovery, inventory, ownership, policy and automated renewal across issuers. It grows more urgent as public TLS lifetimes fall ([Chapter 01](01-why-certificates-outlive-every-migration.md); [Vol I Book 03](https://github.com/WhalerMike/modernization-workbook/blob/main/docs/compliance/Vol_I_Book_03_Certificates_Tokens_Cryptographic_Identity.md)). Certificates used as application credentials in Entra ID are a separate case, renewed by the application's owner rather than the CLM platform; their approved issuers, key protection and rollover are in [Chapter 08](08-lifecycle-monitoring-and-decommissioning.md#application-certificate-credentials).

The program's CLM platform is **CyberArk Certificate Manager** (now part of Palo Alto Networks), from its existing machine-identity vendor. Venafi became part of CyberArk on October 1, 2024,[^c04-venafi] and Palo Alto Networks completed its acquisition of CyberArk on February 11, 2026.[^c04-pan] The SaaS edition is now marketed as Next-Generation Trust Security; the self-hosted edition continues as Certificate Manager, Self-Hosted, on the Trust Protection Foundation.[^c04-ngts] The program consolidates certificate lifecycle management on this platform and doesn't add a second CLM vendor. Its scope in the target:

| Issuer | Who manages the lifecycle |
|---|---|
| Cloud PKI | Intune issues, renews and revokes. CyberArk documents no Cloud PKI import, so getting these certificates into the CLM inventory for reporting needs a custom job from Microsoft Graph's Cloud PKI leaf-certificate report, a beta API, into the CLM's import interface; the CLM never manages them[^c04-cpki-graph] |
| AD CS (retained) | The CLM platform requests, renews and tracks server certificates through its Microsoft CA integration, which supports enterprise and standalone CAs[^c04-tpf-msca] |
| Public CAs | The CLM platform |
| Federal PKI (PIV) | The card management system and the agency's credentialing office ([Book 03](../b03-hr-identity/09-credentials-and-certificates.md)) |

Two facts from the vendor documentation and the FedRAMP Marketplace shape how the program deploys it.

- **Its CA account is privileged.** To enroll through a Microsoft CA, Certificate Manager, Self-Hosted uses an account with Read, Issue and Manage Certificates, and Request Certificates permissions on the CA.[^c04-tpf-msca] Issue and Manage Certificates is the AD CS certificate-manager right, so the account falls under the ESC7 review in [Chapter 03](03-hardening-what-stays.md), and [Chapter 05](05-who-owns-the-certificate-estate.md) scopes it.
- **The SaaS edition has no FedRAMP listing.** In the FedRAMP Marketplace dataset as of October 20, 2026, Palo Alto Networks' authorized packages for the identity platform it acquired, now named Idira, cover privileged access management, access management and endpoint privilege management. None of them is Certificate Manager or Next-Generation Trust Security.[^c04-fedramp] Until a certificate-management package is authorized, the workbook recommends deploying **Certificate Manager, Self-Hosted** inside the agency's own authorization boundary, alongside the CAs it manages. That's the workbook's recommendation, to be revisited when the Marketplace changes.

## Key takeaways

1. No single product replaces AD CS. The target uses several issuers, each for the subjects only it can serve.
2. Cloud PKI issues to managed devices. AD CS stays for what's anchored in the domain.
3. PIV certificates come from the Federal PKI, and the migration doesn't change their issuer.
4. Server, public TLS and appliance certificates need a lifecycle platform of their own.

::: {.callout-tip}
## Continue the book
[← Previous: Chapter 03 — Hardening What Stays](03-hardening-what-stays.md) · [Book index](index.md) · [Next: Chapter 05 — Who Owns the Certificate Estate →](05-who-owns-the-certificate-estate.md)
:::

[^c04-cpki-fund]: Microsoft Learn, "Microsoft Cloud PKI fundamentals," <https://learn.microsoft.com/intune/cloud-pki/fundamentals> (accessed Oct 20, 2026).
[^c04-cpki]: Microsoft Learn, "Overview of Microsoft Cloud PKI for Microsoft Intune" (prerequisites, features, architecture, trial, known issues and limitations), <https://learn.microsoft.com/intune/cloud-pki/> (accessed Oct 20, 2026).
[^c04-intune-platforms]: Microsoft Learn, "Supported operating systems and browsers in Intune," <https://learn.microsoft.com/intune/fundamentals/ref-supported-platforms> (accessed Oct 20, 2026).
[^c04-cpki-deploy]: Microsoft Learn, "Microsoft Cloud PKI deployment for Microsoft Intune," section "Option 1: Microsoft Cloud PKI root CA" ("Android OS requires servers to return an entire certificate chain and doesn't do certificate discovery following AIA paths"), <https://learn.microsoft.com/intune/cloud-pki/deployment-models> (accessed Oct 21, 2026).
[^c04-cba-overview]: Microsoft Learn, "What is Microsoft Entra certificate-based authentication?" (unsupported scenarios), <https://learn.microsoft.com/entra/identity/authentication/concept-certificate-based-authentication> (accessed Oct 20, 2026).
[^c04-cpki-configure]: Microsoft Learn, "Configure root and issuing CA for Microsoft Cloud PKI," <https://learn.microsoft.com/intune/cloud-pki/configure-ca> (accessed Oct 20, 2026).
[^c04-addons]: Microsoft Learn, "Use Microsoft Intune Suite add-on capabilities" (available add-ons), <https://learn.microsoft.com/intune/fundamentals/add-ons> (accessed Oct 20, 2026).
[^c04-whatsnew]: Microsoft Learn, "What's new in Microsoft Intune," weeks of June 29, 2026 (service release 2606) and September 28, 2026 (service release 2609), <https://learn.microsoft.com/intune/whats-new/> (accessed Oct 20, 2026).
[^c04-planning]: Microsoft Learn, "Microsoft Intune planning guide" (Step 3, determine costs and licensing), <https://learn.microsoft.com/intune/fundamentals/planning-guide> (accessed Oct 20, 2026).
[^c04-intune-gov]: Microsoft Learn, Intune service description for US Government, <https://learn.microsoft.com/intune/fundamentals/government-service> (accessed Oct 20, 2026).
[^c04-byoca]: Microsoft Learn, "Configure Microsoft Cloud PKI - Bring your own CA," <https://learn.microsoft.com/intune/cloud-pki/configure-byoca> (accessed Oct 20, 2026).
[^c04-renew]: Microsoft Learn, "Renew a certificate authority in Cloud PKI," <https://learn.microsoft.com/intune/cloud-pki/renew-ca> (accessed Oct 20, 2026).
[^c04-cba-crl]: Microsoft Learn, "Microsoft Entra certificate-based authentication Certificate Revocation List (CRL)" ("supports only HTTP or HTTPS. We recommend using HTTP instead of HTTPS for CRL distribution"; the CBA overview still says the CDP "can be only HTTP URLs"; Entra caches the CRL, so a newly revoked certificate isn't detected until the cache refreshes with a newer CRL), <https://learn.microsoft.com/en-us/entra/identity/authentication/concept-certificate-based-authentication-certificate-revocation-list> (accessed Oct 21, 2026).
[^c04-ntauth-3p]: Microsoft Learn, "Guidelines for enabling smart card logon with third-party certification authorities," <https://learn.microsoft.com/troubleshoot/windows-server/certificates-and-public-key-infrastructure-pki/enabling-smart-card-logon-third-party-certification-authorities> (accessed Oct 20, 2026).
[^c04-templates]: Microsoft Learn, "Manage AD CS certificate templates on an enterprise CA," <https://learn.microsoft.com/windows-server/identity/ad-cs/manage-certificate-templates> (accessed Oct 20, 2026).
[^c04-tpf-msca]: CyberArk, "Microsoft Active Directory Certificate Services (ADCS) - Enterprise and Standalone" (Trust Protection Foundation CA template), documentation version 26.1, <https://docs.venafi.com/Docs/current/TopNav/Content/Drivers/cco-MicrosoftCertServices-CATemplate-tpp.php> (accessed Oct 20, 2026).
[^c04-fpki]: GSA, IDManagement.gov, "Federal Public Key Infrastructure 101," <https://www.idmanagement.gov/university/fpki/> (accessed Oct 20, 2026).
[^c04-fips201]: NIST, FIPS 201-3, *Personal Identity Verification (PIV) of Federal Employees and Contractors*, January 2022, §2.1 (issuance only after a proper authority has authorized it) and §2.9.4 (if the card can't be collected, termination within 18 hours of notification), <https://csrc.nist.gov/pubs/fips/201-3/final> (accessed Oct 20, 2026; §2.1 and §2.9.4 re-checked Oct 30, 2026).
[^c04-venafi]: Thoma Bravo, "CyberArk Completes Acquisition of Machine Identity Management Leader Venafi," October 1, 2024, <https://www.thomabravo.com/press-releases/cyberark-completes-acquisition-of-machine-identity-management-leader-venafi> (accessed Oct 20, 2026).
[^c04-pan]: Palo Alto Networks, "Palo Alto Networks Completes Acquisition of CyberArk to Secure the AI Era," press release, February 11, 2026, filed as Exhibit 99.1 to Form 8-K, <https://www.sec.gov/Archives/edgar/data/1327567/000119312526045600/d40626dex991.htm> (accessed Oct 21, 2026).
[^c04-cpki-graph]: Microsoft Learn, "retrieveCloudPkiLeafCertificateSummaryReport" (Microsoft Graph beta), <https://learn.microsoft.com/graph/api/intune-cloudpkigraphservice-devicemanagementreports-retrievecloudpkileafcertificatesummaryreport?view=graph-rest-beta> (accessed Oct 22, 2026); CyberArk, Certificate Manager, Self-Hosted 26.1 documentation, CA import types (Microsoft CA, Amazon Private CA, Certificate Manager SaaS) (accessed Oct 22, 2026).
[^c04-ngts]: Palo Alto Networks, "CyberArk Certificate Manager is now Next-Generation Trust Security" (cyberark.com/products/certificate-manager redirects here), <https://www.paloaltonetworks.com/network-security/next-gen-trust-security/certificate-manager> (accessed Oct 20, 2026).
[^c04-fedramp]: General Services Administration, FedRAMP Marketplace product dataset (packages FR2001619337, FR2001619708, FR1913470600 and FR2317253567 for Palo Alto Networks; no package for Certificate Manager or Next-Generation Trust Security), <https://www.fedramp.gov/marketplace/products.json> (dataset last changed Oct 20, 2026; accessed Oct 20, 2026).
[^c04-pkcs10]: Microsoft Learn, "Submit certificate requests using a PKCS #10 or a PKCS #7 file" (Web Enrollment advanced request; on an enterprise CA the appropriate template is named Subordinate Certification Authority by default), <https://learn.microsoft.com/windows-server/identity/ad-cs/submit-pkcs-certificate-request> (accessed Nov 9, 2026).
[^c04-pki-design]: Microsoft Learn, "PKI design considerations using Active Directory Certificate Services," section "Authority Information Access and Certificate Revocation List Distribution Point settings" (configure AIA and CDP before the CA issues any certificates; changing a CDP URL affects only newly issued certificates; publish a CRL on an HTTP internet or extranet location; avoid delta CRLs on offline root CAs), <https://learn.microsoft.com/windows-server/identity/ad-cs/pki-design-considerations> (accessed Nov 9, 2026).
