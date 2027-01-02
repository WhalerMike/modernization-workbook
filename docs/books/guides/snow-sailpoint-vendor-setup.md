---
title: "ServiceNow and SailPoint, Click by Click: The Vendor Setup"
subtitle: "Every screen, field and button the vendors document for connecting SailPoint's sources, opening ServiceNow's front door, actuating, and running the managed service account request, in the order a build team does them"
description: "A companion to the Ticket-to-Machine guide and the managed service account request pack. From SailPoint's, ServiceNow's and Microsoft's own documentation, it gives the menu paths, field labels and buttons for each setup step: Entra ID and Active Directory sources, the virtual appliance and IQService, the HR source, correlation and lifecycle states, Native Change Detection, SailPoint's three ServiceNow apps, the custom finding endpoint and the workflow that posts to it, the Microsoft Entra ID spoke, change records from requests, and the machine account request, approval and change record behind a new gMSA. Vendor screenshots are described and linked, not copied; Microsoft Learn screenshots are reused under CC BY 4.0. Where the vendor pages disagree, or a step couldn't be confirmed, the page says so."
doc-type: workbook-guide
audience: [Technical]
family: guides
status: draft
lifecycle: active
tiers_adopted: []
lifecycle_review: 2027-05-28
research-status: draft
research-type: implementation guide
research-book: "Books 13, 15"
date-modified: 2026-11-28
review-status: approved
reviewed-sha256: 9637438f89876ca53a434e6ce0126d50f9aa94672d323f6911a9fa9b82c535e9
last-reviewed: 2027-01-01
---
# ServiceNow and SailPoint, Click by Click: The Vendor Setup {.unnumbered}

::: {.callout-warning}
## Read from the vendor pages, not run
The authors haven't run these steps: there's no test tenant yet. Every label here comes from the vendor's public documentation, read on November 28, 2026, and each step links the page it comes from. Check each label against your release before a change window; vendors rename screens. Neither product is endorsed: this is the example the [Ticket-to-Machine guide](ttm-servicenow-sailpoint.md) builds on.
:::

## How to use this page

The [Ticket-to-Machine guide](ttm-servicenow-sailpoint.md) says *what* each gate does and what evidence it leaves; the [managed service account request pack](msa-request-pack.md) says what an owner fills in. This page is the click-by-click layer under both: where each setting lives in SailPoint Identity Security Cloud (ISC), ServiceNow and Microsoft Entra, in the order a build team sets them.

- **Bold** text is the exact label on the screen, as the vendor's page prints it.
- **Screenshots.** SailPoint's and ServiceNow's documentation isn't openly licensed, so this page doesn't copy their screenshots or their text. Each step says what the vendor's screenshot shows and links the page. Microsoft Learn's documentation is licensed CC BY 4.0, so its screenshots appear here, pinned and credited.
- **Releases.** ServiceNow pages are Zurich unless a step says otherwise. SailPoint's pages carry no revision date; they were read on November 28, 2026. SailPoint's current help names the product *SailPoint Human Fabric*; this page keeps the name *Identity Security Cloud* the other guides use.
- **Tenant names.** A FedRAMP ISC tenant uses `<org>.saas.sailpointfedramp.com` and `<org>.api.saas.sailpointfedramp.com`; SailPoint's examples use the commercial `<org>.api.identitynow.com`. Substitute your tenant's host in every URL below.[^vs-va-req]
- **Already covered elsewhere.** The ServiceNow integration users and their inbound OAuth clients are in [Chapter 02 of the developer workbook](../../project-plans/developer-workbooks/ticket-to-machine/02-servicenow-client-and-least-privilege.md); the ISC API clients and their scopes in [Chapter 03](../../project-plans/developer-workbooks/ticket-to-machine/03-sailpoint-client-and-scopes.md); the finding table and its endpoint in the [kit README](https://github.com/WhalerMike/modernization-workbook/tree/main/examples/servicenow-sailpoint). This page points to them rather than repeating them.

## The order of work

| Part | What it sets up | Ticket-to-Machine gate | Who does it |
|---|---|---|---|
| [A. SailPoint sources](#part-a) | API access, the Entra and AD sources, the virtual appliance, the HR source, correlation, lifecycle states, Native Change Detection | [Step 3](ttm-servicenow-sailpoint.md#step-3-connect-the-sources-and-measure-the-starting-drift) | SailPoint administrator; Entra Privileged Role Administrator for consent; AD administrator |
| [B. ServiceNow's front door](#part-b) | The Store installs, the account source for ServiceNow, the finding endpoint and the workflow that posts to it, the Service Catalog app, the Service Desk app | [Step 4](ttm-servicenow-sailpoint.md#step-4-open-the-front-door) | ServiceNow platform owner; SailPoint administrator |
| [C. Actuation](#part-c) | The Microsoft Entra ID spoke; change records raised from requests | [Step 5](ttm-servicenow-sailpoint.md#step-5-actuate-on-the-native-surface) | ServiceNow platform owner; change manager |
| [D. The managed service account request](#part-d) | The machine account subtype, its form and approvals, the pre-approval check, the change record's required fields, and the create | [How it's enforced](msa-request-pack.md#msa-standard-enforcement) | SailPoint administrator; change manager; the pipeline's owner |

: Four parts, in build order {.striped .hover}

![The four parts, in build order.](../../images/diagrams/guides/art/vendor-setup-opening.png){#fig-vendor-setup-opening fig-alt="Chapter overview. Connect SailPoint and ServiceNow: Four parts, in this order. Practice in a test system first. Part 1, Part A: SailPoint can see. HR: who works here; AD and Entra ID: their accounts; Did something change? Part 2, Part B: ServiceNow's front door. People ask here; Problems land here. Part 3, Part C: Do the work. A flow makes the change; A change record for it. Part 4, Part D: Service accounts. A form for each request; Checked before a person looks. Before you start: We read these steps. We have not run them (Check each button name in your version). Let it look first. Let it change things later."}

Do Parts A to C in a SailPoint sandbox tenant and a ServiceNow sub-production instance first, with synthetic data, as the Ticket-to-Machine guide's [prerequisites](ttm-servicenow-sailpoint.md#prerequisites) say.

## Part A: SailPoint sources {#part-a}

### A1. Give the people and clients their access

1. **Grant user levels.** **Admin** > **Identity Management** > **Identities**, find the person, **Actions** > **Set User Levels**, tick the levels, check with **View**, **Save**. The change applies at their next sign-in. **Source Admin** creates and configures sources; **Source Sub-Admin** does the same only for sources whose **Governance Group for Source Management** they belong to; **Admin** has everything and shouldn't be combined with other elevated levels. SailPoint requires MFA for admins.[^vs-levels]
2. **Create an API client** for each automated caller. **Admin** > **Global** > **Security Settings** > **API Management** > **Create API Client**. On **New API Client**: a **Description**; leave **Set as Public** clear (it turns off client credentials); tick **Client Credentials**; choose **Other / No associated vendor integration**; tick only the **Scopes** the client needs, never `sp:scopes:all`; **Create**. Copy the client ID and secret then: the secret isn't shown again.[^vs-keys] The kit's seven clients and their scopes are in [Chapter 03](../../project-plans/developer-workbooks/ticket-to-machine/03-sailpoint-client-and-scopes.md).
3. **Or a personal access token**, for a person's scripted work: the user icon > **Preferences** > **Personal Access Tokens** > **New Token**, fill in **What is this token for?**, an expiry (six months by default; a blank date never expires, so always set one), scopes, **Create**. Ten per user; a token never exceeds its owner's user levels; scope changes take up to 30 minutes. Admins see every token under **Admin** > **Global** > **Security Settings** > **Personal Access Tokens**.[^vs-keys]

The vendor page's screenshots show where the client ID appears and the bulk-delete control.

### A2. Register SailPoint's app in Entra ID

SailPoint's Entra connector signs in as an app registration in your tenant. Use Microsoft Learn's path and labels, which follow the current Entra admin center; SailPoint's page still says portal.azure.com.[^vs-sp-entra-prereq]

![Who can consent to SailPoint's permissions.](../../images/diagrams/guides/art/vendor-who-can-consent.png){#fig-vendor-who-can-consent fig-alt="Who Can Say Yes to SailPoint? Most app administrators cannot. SailPoint asks: 'May I read your users?' These cannot say yes: Application and Cloud App admins. This one can: Privileged Role Administrator: For a short time, with PIM. SailPoint's app needs owners, too: Two owners and a sponsor, like any other app. This is admin consent for Microsoft Graph application permissions."}

1. **Register it.** As at least an Application Developer, in the Entra admin center: **Entra ID** > **App registrations** > **New registration**. A **Name** in your naming standard (SailPoint's example is *SailPointAzureADManagement*); **Supported account types**: **Single tenant only**; no redirect URI (the connector doesn't use one); **Register**. Record the **Application (client) ID** from **Overview**.[^vs-learn-register]
2. **Give it a certificate, not a secret.** SailPoint recommends its *JWT Certificate Credentials* grant, and Learn says secrets shouldn't be used in production. Issue the certificate from the agency's PKI (SailPoint's example builds a self-signed one), then **Certificates & secrets** > **Certificates** > **Upload certificate**, choose the `.cer`, `.pem` or `.crt` file, **Add**, and record the **Thumbprint**. Keep the private key and its password for step A3.[^vs-sp-entra-prereq][^vs-learn-creds]

![Upload the connector's certificate on the Certificates tab. Image: Microsoft Learn, [Add and manage app credentials in Microsoft Entra ID](https://learn.microsoft.com/entra/identity-platform/how-to-add-credentials), CC BY 4.0.](../../images/learn/entra-identity-platform-how-to-add-credentials/add-client-certificate.png){#fig-vs-add-client-certificate fig-alt="Screenshot of the Microsoft Entra admin center, showing the Certificates tab in the Certificates and secrets pane in an app registration. App registrations is highlighted in the left navigation, and the breadcrumb reads Home > App registrations > Contoso-app. The page Contoso-app | Certificates & secrets has Certificates & secrets highlighted in the Manage menu, tabs Certificates (0) (highlighted), Client secrets (0) and Federated credentials (0), an Upload certificate button (highlighted), and an empty table with columns Thumbprint, Description, Start date, Expires and Certificate ID. On the right, the Upload certificate pane asks for a .cer, .pem or .crt file, a Description, and Add and Cancel buttons."}

3. **Add the Microsoft Graph application permissions** the features you'll use need, and no more: **API permissions** > **Add a permission** > **Microsoft Graph** > **Application permissions**, tick them under **Select permissions**, **Add permissions**.[^vs-learn-perms] SailPoint's table, by feature:[^vs-sp-entra-prereq]

| Feature | Application permission |
|---|---|
| Account aggregation, delta, single account, role and group membership | `User.Read.All` |
| Group aggregation | `Group.Read.All` |
| License packs and plans | `Organization.Read.All` |
| Application roles; consented permissions on service principals | `Application.Read.All`; `DelegatedPermissionGrant.Read.All` |
| Directory roles as entitlements | `RoleManagement.Read.Directory` |
| Access packages | `EntitlementManagement.Read.All` |
| PIM for groups eligibility | `PrivilegedAccess.Read.AzureADGroup`, `PrivilegedAssignmentSchedule.Read.AzureADGroup`, `PrivilegedEligibilitySchedule.Read.AzureADGroup` |
| Create, update, enable, disable, delete users; licenses | `User.ReadWrite.All` |
| Create, update, delete groups | `Group.ReadWrite.All` |
| Add or remove users on a service principal | `AppRoleAssignment.ReadWrite.All` |
| Add or remove directory roles | `RoleManagement.ReadWrite.Directory` |
| Add or remove access packages | `EntitlementManagement.ReadWrite.All` |

: SailPoint's Entra connector: Graph application permissions by feature {.striped .hover}

   For Gate 3, which only reads, grant the read rows only. Add the write rows when Gate 5 turns on provisioning, as a change with its own record. SailPoint also lists `Directory.Read.All` and `Directory.ReadWrite.All` as a shortcut; don't take it. Set-password and delete-user also need the app to hold the **User Administrator** directory role, and changing an administrator's account needs **Privileged Authentication Administrator** as well.[^vs-sp-entra-prereq]

4. **Grant admin consent.** **Grant admin consent for** *your tenant*, then confirm. Only a **Privileged Role Administrator** can consent to Microsoft Graph application permissions; a Cloud Application Administrator or Application Administrator can't, whatever another Learn page's sign-in step implies.[^vs-learn-consent]

![After adding the permissions, Grant admin consent on the Configured permissions table; the Status column shows Not granted until it's done. Image: Microsoft Learn, [Configure app permissions for a web API](https://learn.microsoft.com/entra/identity-platform/quickstart-configure-app-access-web-apis), CC BY 4.0.](../../images/learn/entra-identity-platform-quickstart-configure-app-access-web-apis/portal-03-grant-admin-consent-button.png){#fig-vs-grant-consent-button fig-alt="Screenshot of the Configured permissions section of an app registration. Text explains that applications are authorized to call APIs when they're granted permissions as part of the consent process. Two buttons: Add a permission, and Grant admin consent for Contoso, which is outlined in red. A table with columns API / Permissions name, Type, Description, Admin consent required and Status lists Microsoft Graph (1) with Files.Read.All, type Application, description Read files in all site collections, admin consent required Yes, and status Not granted for Contoso with a warning icon."}

   The same button is on the enterprise application: **Entra ID** > **Enterprise apps** > **All applications**, the app, **Security** > **Permissions**.[^vs-learn-consent]

![The enterprise application's Permissions page, where a Privileged Role Administrator can review and grant consent. Image: Microsoft Learn, [Grant tenant-wide admin consent to an application](https://learn.microsoft.com/entra/identity/enterprise-apps/grant-admin-consent), CC BY 4.0.](../../images/learn/identity-enterprise-apps-grant-admin-consent/grant-tenant-wide-admin-consent.png){#fig-vs-grant-consent-enterprise fig-alt="Screenshot of an enterprise application's Permissions page in the Microsoft Entra admin center. Breadcrumb Home > Enterprise applications | All applications > Microsoft Entra SAML Toolkit 1; title Microsoft Entra SAML Toolkit 1 | Permissions. The left menu lists Manage items (Properties, Owners, Roles and administrators, Users and groups, Single sign-on, Provisioning, Self-service, Custom security attributes), Security items (Conditional Access, Permissions, selected, Token encryption) and Activity items. The page explains that an administrator can grant permissions on behalf of all users or directly to the app, with a blue Grant admin consent for Contoso button outlined in red. Below, Admin consent and User consent tabs and a table of Microsoft Graph permissions: offline_access and openid (Delegated) and Application.Read.All (Application)."}

5. **Record the app** as a non-person identity with two owners and a sponsor, on the [non-person identity track](non-person-identity-implementation.md#step-1-inventory-every-non-person-identity).

![Read permissions first, write permissions later.](../../images/diagrams/guides/art/vendor-look-then-change.png){#fig-vendor-look-then-change fig-alt="Look First. Change Later. What SailPoint may do in Entra ID. At first: It can read. Users; Groups; Apps and roles. Later, if you need it: It can change. Turn a user off; Add a person to a group; One more permission for each. Do not take the shortcut: One permission that covers everything is too much. The shortcut permissions are Directory.Read.All and Directory.ReadWrite.All."}

### A3. Create the Entra ID source in ISC

1. **Admin** > **Connections** > **Sources** > **Create New**. Search for the Entra ID connector, then **Actions** > **Standard Setup** (Express Setup makes a minimal read-only source; Standard shows every setting).[^vs-sp-sources][^vs-sp-entra-connect]
2. On the create dialog: **Source Name** (up to 128 characters), **Description**, **Source Owner**, leave **Authoritative Source** clear (HR is authoritative, not Entra), **Continue**.
3. **Base Configuration.** Check the owner; set **Governance Group for Source Management** if Source Sub-Admins will manage it; leave **Enable Provisioning** off until Gate 5. **Save**.
4. **Connection Settings.** **Grant Type**: **JWT Certificate Credentials**. Then **Client ID** (from A2), **Certificate** (the certificate's text), **Private Key** (the RSA key's text), **Private Key Password**, and **Domain Name** (the tenant's `*.onmicrosoft.com` name). Tick **Use Continuous Access Evaluation**.[^vs-sp-entra-connect] The vendor page's screenshot shows this form with each field marked required.
5. **Endpoints.** Leave them alone. The connector defaults to `https://graph.microsoft.com` and `https://login.microsoftonline.com`, which a GCC tenant uses.[^vs-sp-entra-prereq][^vs-graph-deploy] SailPoint's endpoint overrides, set only through its API, are for other Microsoft clouds.
6. **Aggregation Settings.** Tick **Delta Aggregation**. Leave **Aggregate All Groups** clear to read only security groups, or tick it to include Microsoft 365 groups. **Page Size** defaults to 100.
7. **Filter Settings.** Optional **User Filters** (for example `accountEnabled eq true`) and **Group Filters**. SailPoint cautions against filtering out group memberships; don't, because the drift check needs them.
8. **Review and Test** > **Test Connection**.
9. **Schedule aggregation.** **Account Management** > **Account Aggregation** > **Enable Schedule**, **Frequency** (**Daily**, **Weekly** or **Monthly**) and **Start Time**, **Save**. The time zone is the cluster's GMT offset and doesn't change for daylight saving time. On the same page, keep **Enable Account Deletion** on with a low **Percentage of Deleted Accounts Allowed**, so a bad read can't delete accounts en masse. Then **Entitlement Management** > **Entitlement Aggregation** > **Enable Schedule** the same way.[^vs-sp-loading]

### A4. Deploy the virtual appliance cluster

Active Directory is on-premises, so ISC reaches it through a virtual appliance (VA) cluster.[^vs-va-req][^vs-va-deploy]

1. **Size and place it.** At least two VAs per cluster, one per host, and a separate sandbox cluster. Each VA: 4 vCPU, 16 GB RAM, 128 GB disk; vSphere 8.0 or later, Hyper-V on Windows Server 2016 or later, or a cloud image. Not in a DMZ. No load balancer.
2. **Open the network.** Outbound only: 443 (HTTPS), 53 (DNS), 123 (NTP, unless every VA uses a local NTP server); inbound 22 (SSH) from inside only. Allow the FedRAMP host list: `*.sailpointfedramp.com`, `*.secure-api.saas.sailpointfedramp.com` and `va-docker.secure-api.saas.sailpointfedramp.com`, the Flatcar update hosts, and the AWS GovCloud (us-gov-west-1) FIPS endpoints SailPoint lists. Keep 10.255.255.241/28 free on the VA's network. Deep packet inspection works only if the VA trusts your inspection CA.[^vs-va-req]
3. **Build each VM.** Download the image SailPoint links (`va-azure-latest.zip` for Hyper-V; it extracts to about 132 GB). Hyper-V: **New** > **Virtual Machine**, **Generation 1**, the external switch, **Use an existing virtual hard disk**. Sign in as `sailpoint` with the vendor's default password and change it at once with `passwd`; a lost password means rebuilding the VA. Set a static address in `/etc/systemd/network/static.network`, then `sudo reboot`.[^vs-va-deploy]
4. **FIPS.** FedRAMP tenants may need FIPS mode on each VA. It can't be reversed, and SailPoint's procedure is behind its Compass sign-in; get it from SailPoint support before you pair.[^vs-va-deploy]
5. **Create the cluster.** In ISC: **Admin** > **Connections** > **Virtual Appliances** > **Create New**. The **Create New Virtual Appliance Cluster** dialog has **Cluster Name**, **Cluster Description**, **Time Zone** (aggregation schedules follow it), **Cluster Type**: **Standard** (it can't change later), and **Enable Debugging** (leave it clear). **Save**. The vendor page's screenshot shows the dialog filled in.
6. **Pair each VA.** On the cluster, **Edit** > **Virtual Appliances** > **Add New** > **VA**, enter a **VA Description**, **Save**. On the VA, run the FedRAMP form of the bootstrap: `va-bootstrap -t govcloud set-passphrase` (the same passphrase on every VA in the cluster; it can't start with a special character or contain `!`, `/`, `\` or spaces), then `va-bootstrap -t govcloud pair` for a pairing code. Enter the code in **Pairing Code** within 4 hours and select **Pair**. Allow about 30 minutes for the status to reach **Connected**.[^vs-va-deploy] The page's screenshot of this dialog prints the commands with a `-t dev` flag; don't copy it.

### A5. Install IQService

IQService is the Windows service the AD connector needs for any provisioning, for password work, and for reading and writing managed service accounts. A read-only source doesn't need it, but Part D does, so install it now.[^vs-iqs]

1. **Pick the host.** A domain-joined Windows Server 2016 to 2025 server with .NET 4.8 or later, 4 cores and 8 GB at minimum, and the AD PowerShell module: `Install-WindowsFeature -Name RSAT-AD-PowerShell -IncludeAllSubFeature`. Open 389, 636, 88, 9389, 3268, 3269, 53, 445 and 464 from it to the domain controllers.[^vs-iqs-admin][^vs-ad-ps]
2. **Get its certificate.** From the agency's PKI: Server Authentication EKU, the host's FQDN as CN and as a SAN DNS entry, private key in the Local Computer **Personal** store, a chain the host trusts.[^vs-iqs-tls]
3. **Install it TLS-only.** Download it from the source's **Download IQService** link, unzip to `C:\SailPoint\IQService\`, check the DLLs are signed, then in an elevated prompt:

   ```powershell
   .\IQService.exe -i -o 5051   # install with a TLS port only
   .\IQService.exe -a "CONTOSO\svc-iqs-client"   # the client-authentication user
   .\IQService.exe -s           # start it
   .\IQService.exe -v           # confirm no non-TLS port
   ```

   The client-authentication user needs no rights; it can't be a gMSA, because client authentication needs a password.[^vs-iqs-tls]
4. **Run the service least-privileged.** As a domain user or a gMSA with **Log on as a service**, Full Control on `HKLM\SOFTWARE\SailPoint\IQService Instances\<instance>` and on the install folder, and Full Control on the certificate's private key (**All tasks** > **Manage Private Keys**).[^vs-iqs-admin]
5. **Turn on managed service account support** only after TLS: `.\IQService.exe -g` to list the optional services, then `.\IQService.exe -g --enable GMSAPasswordData`. SailPoint's install banner calls this service `GMSAPassword` and its AD pages `GMSAPasswordData`; use the name the list prints.[^vs-iqs]
6. **Trust its certificate on each VA.** Put the issuing chain as a PEM file in `/home/sailpoint/certificates` and restart the VA's connector gateway.[^vs-iqs-tls]

### A6. Create the Active Directory source

1. **Admin** > **Connections** > **Sources** > **Create New**, search *Active Directory*, **Configure**. **Source Name**, **Description**, **Source Owner**; **Connection Type**: **Direct Connection**; **Virtual Appliance Cluster**: the cluster from A4; **Authoritative Source** clear; **Continue**.[^vs-ad-connect]
2. **Forest Settings.** **Forest Name**; **Global Catalog Server** as `host:port` (a TLS port, because **Use Transport Layer Security (TLS)** is ticked by default); the service account and password; **Authentication Type** **Simple**. The page's text calls the account field *Service Account User* and the screenshot labels it **Service Account**.
3. **Domain Settings.** **Forest Name**, **Domain DN** (for example `DC=CONTOSO,DC=COM`), service account and password, **Servers** (press Enter after each; blank means a serverless bind through DNS), **Port**, **Authentication Type**, and TLS. With TLS on, each VA needs the domain's certificate at `/home/sailpoint/certificates/ad-resource.cer`.
4. **Account and Group Settings.** At least one **Search DN** under **User Search Scope**; add the OU that holds managed service accounts under **Managed Service Account Search Scope**, which Part D needs; **Group Search Scope** falls back to the account scope if blank. DNs are case-sensitive.
5. **IQService Settings.** **IQService Host** (FQDN), **IQService Port** (the TLS port from A5), **IQService User** and **IQService Password** (the client-authentication user), **Use Transport Layer Security (TLS)** ticked. The vendor's screenshot shows these five fields.[^vs-iqs]
6. **Review and Test** > **Test Connection**, then schedule aggregation as in A3, step 9.

**The service account's rights.** SailPoint's baseline is membership of **Account Operators**; reading needs **Read All Properties** and **Read Members**, and delta aggregation adds **Replicating Directory Changes** on the domain and read on the Deleted Objects container.[^vs-ad-perms] For Gate 3, which only reads, grant the read rights alone, delegated on the OUs in scope, and record the account as an [AD service account](service-account-migration.md). Account Operators is one of the privileged groups [Book 02's forest assessment](../b02-identity/08-assessing-the-forest.md) counts, so adding the account to it is a decision for the AD owners, and it's needed only when the source provisions.

**The connector can run under a gMSA**, with conditions: **Strong (SASL)** authentication only, the non-TLS port 389 for the forest and domain connections, IQService on TLS with `GMSAPasswordData` enabled, and port 88 open between the VA, the IQService host and the domain controllers. In **Domain Settings**, tick **Use gMSA as a Service Account**, choose **Strong (SASL)**, clear TLS, set port 389 and give the gMSA's UPN.[^vs-ad-gmsa] Weigh that trade (a managed password, but LDAP without TLS) with the AD owners before choosing it.

### A7. Connect HR and build the identities

HR is the authoritative source; Entra and AD accounts correlate to the identities it creates. The example is Oracle HCM Cloud.[^vs-hcm]

1. **Prepare Oracle.** Three HCM Extract files on an SFTP server, comma-delimited UTF-8, PGP-encrypted and signed: active, terminated and future workers, with the upper-case headers SailPoint lists (`PERSON_NUMBER`, `HIRE_DATE`, `TERMINATION_DATE`, `WORKER_TYPE`, `ASSIGNMENT_STATUS`, `WORK_EMAIL` and the rest). For delta aggregation, in **Setup and Maintenance** > **Manage HCM Atom Feeds**, tick the new-hire event on **Person's Assignment Changed**. The integration account needs a role copied from **Human Capital Management Integration Specialist**, or the custom roles SailPoint lists.
2. **Create the source** with **Authoritative Source** ticked. **Connection Settings**: **File Transport** SFTP, **Host**, **Port**, **Username**, **Authentication Type** **Public Key** (**SSH Private Key**, **SSH Private Key Passphrase**), the three file paths, the PGP keys and password, the Oracle **URL**, and **API Authentication Settings** > **Authentication Type** **OAuth 2.0 JWT User Assertion** in preference to **Basic Authentication**. SailPoint recommends FIPS-compliant algorithms on the SFTP server.
3. **Aggregation Settings.** Tick the worker types the program governs (**Aggregate Employes**, as the screen spells it, **Aggregate Contractors**, **Aggregate Pending Workers**); set **Past Termination Offset** and **Future Offset**.
4. **Identity profile.** **Admin** > **Identity Management** > **Identity Profiles** > **Create New**, name it and pick the HR source, **Save** (not while an aggregation runs). Under **Mappings**, map the three required attributes (**User Name**, **Work Email**, **Last Name**) and map `PERSON_NUMBER` to **identificationNumber**, the identity's employee number. ISC has no built-in `employeeId` attribute. **Preview** an identity, then **Apply Changes**.[^vs-profiles]
5. **Correlation.** On each of the Entra and AD sources, before its first aggregation: **Account Management** > **Account Correlation**. In the **Correlation Configuration** row, **Identity Attribute** **identificationNumber**, **Account Attribute** the account's `employeeId` (Entra) or `employeeID` (AD), **Operation** **Equals**. **Add Criteria** for a fallback, **Save**, then **Test** for an estimated match rate. Matching ignores case. If you change correlation later, re-aggregate with optimization off.[^vs-correlation]
6. **Uncorrelated accounts are the drift.** **Account Management** > **Uncorrelated Accounts** lists them, and **Download Correlation File** gives a CSV for manual links; **Admin** > **Global** > **Reports** > **Uncorrelated Accounts** reports across sources. Treat each as an orphan candidate, as [Step 3](ttm-servicenow-sailpoint.md#step-3-connect-the-sources-and-measure-the-starting-drift) says, not an error to clear.[^vs-correlation]
7. **Lifecycle states.** In the identity profile, **Lifecycle Management**: the defaults (pre-hire, active, leave of absence, terminated, archived) start disabled. For each, set **Settings for Previous Accounts** (**Enable Accounts**, **Disable Accounts**, **Delete Accounts**, each for **No sources**, **All sources** or **Specific sources**), **Access Profiles**, **Email Notification List** and **Identity State**; **Remove all access** is on by default for terminated and archived. Then **Enable Lifecycle**, **Save**, **Apply Changes**. Map **Lifecycle State (cloudLifecycleState)** in **Mappings** to a transform whose values equal each state's technical name exactly. Lifecycle actions run once and don't retry, so the re-read in [Step 6](ttm-servicenow-sailpoint.md#step-6-close-only-on-a-re-read) still applies.[^vs-lifecycle]

### A8. Turn on Native Change Detection

1. **Admin** > **Connections** > **Sources**, the Entra or AD source, **Account Management** > **Native Change Detection**.[^vs-ncd]
2. Turn on **Enable Native Change Detection**.
3. Choose the operations to watch (account creations, updates, deletions) and the attributes and entitlements the record governs, for example `memberOf` and the attributes Book 03's [writer table](../b03-hr-identity/05-the-provisioning-pipeline.md) assigns. Operations and attributes combine with AND. **Save**.
4. **Run an aggregation.** Changes are found only when an aggregation compares new data with stored data; nothing is real-time. Each changed account, correlated or not, fires one **Native Change Account Created**, **Updated** or **Deleted** event.

The help page has no screenshot of this panel, so the exact checkbox labels weren't confirmed. The setting also has an API, which [Chapter 04's Lab 2](../../project-plans/developer-workbooks/ticket-to-machine/04-drift-to-a-typed-task.md#lab-2-a-sailpoint-sandbox-and-a-servicenow-developer-instance) uses; SailPoint's API specification requires the Admin user level for it. It isn't available on Non-Employee Lifecycle Management sources. Search the audit trail with `name:"Update Native Change Detected"`.[^vs-ncd]

![Native Change Detection finds a change at the next aggregation.](../../images/diagrams/guides/art/vendor-next-look.png){#fig-vendor-next-look fig-alt="Found on the Next Look, Not Right Away: How SailPoint sees a change. Step 1, Someone changes AD: By hand. Step 2, Nothing happens yet: SailPoint has not looked. Step 3, It looks: On a schedule. Step 4, It tells you: Now a ticket opens. How often should it look? That is the longest time a change can hide. The feature is Native Change Detection."}

## Part B: ServiceNow's front door {#part-b}

### B1. Get the apps from the Store

1. **Which Store.** ServiceNow's government cloud has its own isolated Store; sign in to that one. Apps there aren't accredited, so the agency does its own security review before requesting one. SailPoint's apps are partner apps: on the listing, **Request purchase**; the purchase completes by email, and the app can take two business days after the licence is confirmed to reach your instance. If Application Manager shows *App Terms Not Accepted*, use **Accept Terms** on the listing.[^vs-snow-regulated] Whether SailPoint's apps are offered on the government Store wasn't confirmed; ask SailPoint before Gate 1.
2. **Install.** As `admin` (or `sn_appclient.app_client_user`): **All** > **Admin Center** > **Application Manager** > **Available for you**, search, **Install**, pick the **Version**, procure any dependency marked as needed, **Install**. Don't select **Load demo data** on anything but a development instance. On a domain-separated instance, install from the global domain.[^vs-snow-install]
3. **The three SailPoint apps** and their scopes, as SailPoint names them: *SailPoint Identity Security Cloud for Service Catalog* (`x_sap_intidn`), *SailPoint for Service Desk* (`x_sap_sdim`) and *SailPoint Identity Governance connector* (`x_sapo_iiq_connect`). Each needs its own SailPoint licence. SailPoint's compatibility matrix lists Service Catalog 5.0 to 5.4, Service Desk 1.1 and 1.2, and the connector 1.0.6 for Zurich.[^vs-sp-snow-intro]

### B2. Let ISC read ServiceNow's users

Both SailPoint apps need ServiceNow accounts correlated to identities, through the Identity Governance connector.[^vs-sp-ig]

1. Install the connector app (B1). Check that the role `x_sapo_iiq_connect.admin` exists afterward; if it doesn't, reinstall from the Store.
2. Create its ServiceNow integration user (**All** > **User Administration** > **Users** > **New**, **Identity type** **Machine**, which ticks **Web service access only**) and give it `x_sapo_iiq_connect.admin`.[^vs-snow-user]
3. In global scope, **System Definition** > **Tables**: on `sys_user`, `sys_user_group`, `sys_user_grmember` and `sys_user_has_role`, under **Application Access**, tick **Can read**, **Can create**, **Can update** and **Allow Access to this table via web services**, **Update**.
4. In ISC, create the source (**Create New**, search the connector, **Standard Setup**). **Connection Settings**: **Host URL**, **OAuth 2.0**, **Grant Type** **Client Credentials**, **Oauth 2.0 Token URL** (`https://<instance>.service-now.com/oauth_token.do`), **Client ID**, **Client Secret**. The inbound client-credentials integration on the ServiceNow side is the one [Chapter 02](../../project-plans/developer-workbooks/ticket-to-machine/02-servicenow-client-and-least-privilege.md) creates for each integration user. **Test Connection**, then correlate on the user name as in A7, step 5.

### B3. Build the finding endpoint

The typed identity finding is a custom table and a Scripted REST API in a scoped application; the kit ships the script and the table's columns ([Build 1](snow-sailpoint-integration-kit.md#build-1-drift-to-a-typed-task); [kit README](https://github.com/WhalerMike/modernization-workbook/tree/main/examples/servicenow-sailpoint)). The screens:

1. **The app.** **All** > **App Engine** > **ServiceNow Studio** > **Create** > **App**: **Name**, **Description**, **Scope** **Scoped**, **Continue**; keep the default admin and user roles, **Continue**.[^vs-snow-studio] The scope name is the namespace in the endpoint's URL.
2. **The table.** **All** > **System Definition** > **Tables** > **New**: **Label**, **Name** (the scope prefix is fixed), **Extends Table** **Task**, **Create module**; under **Controls**, **Auto-number**; leave **Allow access to this table via web services** clear, because only the scripted endpoint writes to it. **Submit**. Set the prefix in **All** > **System Definition** > **Number Maintenance**: **Table**, **Prefix** (for example `IDF`), **Number**, **Number of digits**.[^vs-snow-table][^vs-snow-number]
3. **The API.** With `web_service_admin`: **All** > **System Web Services** > **Scripted REST APIs** > **New**, **Name**, **API ID**, **Submit**. In the **Resources** related list, **New**: **Name**, **HTTP method** **POST**, **Relative path**, the kit's script, **Submit**. The URL is `https://<instance>/api/<scope>/<api_id>/<path>`.[^vs-snow-sr]
4. **Lock it down.** On the resource's **Security** tab, keep **Requires authentication** and tick **Requires ACL authorization**, then name an ACL of type **REST_Endpoint** that requires the app's role, which only the finding writer holds. Clearing **Requires authentication** makes the resource public.[^vs-snow-sr-acl]
5. **Restrict the caller.** **All** > **System Security** > **Machine Identity Access Controls** > **New**: **Name**, **Application**, **Active**, a **REST API Policy** naming only this API, then **Insert a row below** to add the finding writer. A listed user reaches only what the control names, whatever its roles.[^vs-snow-mi]

ServiceNow's pages for these screens have no instructional screenshots, apart from two figures on the Studio page (the basic-details form and the roles list).

### B4. Point a SailPoint workflow at it

One workflow per trigger posts to the endpoint ([Build 1](snow-sailpoint-integration-kit.md#build-1-drift-to-a-typed-task)).

1. **Create.** **Admin** > **Workflows** > **Create Workflow**. **Start with a JSON File** imports the kit's `drift-to-servicenow.json`; **Start in the Workflow Builder** starts blank. Name and description, **Continue to Builder**.[^vs-wf-build] The admin who creates a workflow becomes its owner and a token is made for it, so use an admin who won't leave, and reassign ownership (**Owner**, **Save**, only while the workflow is disabled) before they do.
2. **Trigger.** Drag **Native Change Account Updated** (or **Identity Attributes Changed**, with **Attribute to Filter** for one attribute or an **Advanced** JSONPath **Filter**) onto the canvas.[^vs-wf-triggers]
3. **HTTP Request action.** From **Actions**: **Authentication Type**, **Request URL** (the B3 endpoint), **Method** **POST**, **Request Content Type** **JSON**, **Request Body**, using `{{ $.trigger.account.id }}`-style variables from the **Variable Selector**. Responses must be JSON; the action times out after 90 seconds.[^vs-wf-actions]
4. **Credentials: check your tenant first.** Since March 2026 a new HTTP Request action takes its credentials only from **Parameter Storage** (**Admin** > **Global** > **Parameter Storage** > **Create Parameter**, **Type** *OAuth 2.0 Client Credentials Grant*, with **Token URL**, **Client ID**, **Client Secret** and **Credential Location**), and SailPoint says that feature isn't available in FedRAMP environments.[^vs-wf-actions][^vs-param][^vs-wf-v3] The kit's workflow file sets the client ID and secret on the action itself, the older form. Whether a FedRAMP tenant still offers that form, or what it offers instead, wasn't confirmed: ask SailPoint before building Gate 4. Never put a secret in a plain header; use **Sensitive Request Headers**, which are masked in the definition and in execution history.
5. **End every branch** in **Success** or **Failure**; a workflow with errors saves but can't be tested or enabled.
6. **Test, then enable.** Workflows are created disabled. **Test Workflow**, replace the sample IDs, **Start Test**; the test runs real actions, so point it at a sub-production instance. Then the **Status** toggle on the workflow list. Disable a workflow before editing it. Each run is on the **Executions** tab for 90 days.[^vs-wf-manage][^vs-wf-api] **Download Script** exports the definition for review and source control.

### B5. Install and configure the Service Catalog app

People's access requests go through SailPoint's Service Catalog app: a request raised in ServiceNow, checked for separation of duties, approved, provisioned by ISC, and its status written back.[^vs-cat-index]

1. **ISC first.** An Admin-level ISC account and a personal access token with the scopes SailPoint lists for the app (identity, access request, approval, role, access profile, entitlement, source, certification, separation-of-duties, search and tenant scopes, about forty-five in all) and not `sp:scopes:all`.[^vs-cat-conn]
2. **The service account registry.** In ServiceNow: **System OAuth** > **Application Registry** > **New** > **Connect to a third-party OAuth provider**. **Client ID** and **Client Secret** from the token, **Grant Type** **Client Credentials**, **Token URL** `https://<org>.api.<host>/oauth/token`, **Save**. SailPoint marks this required from app version 5.3.
3. **Optionally, per-user sign-in.** So that requests run as the real ISC user, not the service account: in ISC, **Admin** > **Global** > **Security Settings** > **API Management** > **New**, tick **Authorization Code** and **Refresh token**, **Redirect URL** `https://<instance>.service-now.com/oauth_redirect.do`, the same scopes, **Create**. In ServiceNow, a second registry: **Default Grant type** Authorization code, **Authorization URL** `https://<org>.<host>/oauth/authorize`, **Token URL**, **Redirect URL**, **Active**. The vendor page's screenshot shows this registry form filled in.
4. **Setup page.** **SailPoint Identity Security Cloud for Service Catalog** > **Setup**, then:[^vs-cat-conn][^vs-cat-other]
   - **Identity Security Cloud URL**: the tenant's API host.
   - **Application Registries OAuth Provider Name for Service Account**: the registry from step 2. Leave the two personal-access-token fields blank; SailPoint is retiring them.
   - **SailPoint attribute to correlate with ServiceNow account** and **ServiceNow Account attribute to correlate with the SailPoint Identity Cube** (for example `user_name`).
   - **Approval Flow**: **Configurable Approvals**, for the approval routing Gate 2 decided.
   - **Separation of Duties policy checks**: **Hard: reject submission**, so a violating request can't be submitted; **Soft: allow submission** only warns.
   - **Specify the field name that will be used to store the access request ID from SailPoint**: keep `correlation_id`; it links the request to a Service Desk ticket (B6).
   - **Auto Approve Enabled**: **No**, so a requester can't approve their own request.
   - **Property to determine which logs to print**: **warn** in production.
   - **Save**.
5. **Make ISC defer to ServiceNow.** Set `approvalsMustBeExternal` to `true` with `PUT /beta/access-request-config`, so only requests from ServiceNow are approved; afterward only an Admin can request in ISC's own interface.[^vs-cat-app]
6. **Approval rules and definitions.** **SailPoint Identity Security Cloud for Service Catalog** > **Approval Rules** > **New**: **Approval Rule Name**, **Approval Type** (for example **ServiceNow Group**, **ServiceNow Manager**, **Identity Security Cloud Governance Group** or **Identity Security Cloud Primary Owner**), **All Must Sign**. Then **Approval Definitions** > **New**: **Access Object Type**, **Access Object Name** (exact), **Order** (100 runs before 200; equal orders run in parallel), **Active**. Turn on **Generic Approval Definition Enabled** and name the defaults exactly *SAILPOINT DEFAULT ROLE DEFINITION*, *SAILPOINT DEFAULT ACCESS PROFILE DEFINITION* and *SAILPOINT DEFAULT ENTITLEMENT DEFINITION*, so nothing goes unapproved. The vendor page shows each rule type's form and a three-level example.[^vs-cat-app]
7. **Roles.** Grant `x_sap_intidn.user` to requesters and to every approver (an approver without it fails with an expired-session error), `x_sap_intidn.onbehalfof` to those who request for others, and `x_sap_intidn.sapadmin` to the app's administrators only.[^vs-cat-app]
8. **Event subscriptions (version 5.4 and later).** Status now arrives by events, not a 24-hour poll. Create a ServiceNow user with **Identity type** **Machine** and the roles `rest_service`, `x_sap_intidn.user` and `itil`. In ISC, **Admin** > **Event Triggers**, and **+ Subscribe** to each of five triggers (**ServiceNow Approval Request Created for Service Catalog**, **ServiceNow Approval Request Updated for Service Catalog**, **ServiceNow Access Request Completed for Service Catalog**, **ServiceNow Access Request Cancelled for Service Catalog**, **Access Request Decision**), **Subscription Type** **HTTP**, **Integration URL** `https://<instance>.service-now.com/api/x_sap_intidn/isc_event_processor`, that user's credentials, and the filter SailPoint gives for each, which selects only requests whose origin is the Service Catalog integration. Test each with **Test Subscription** and check **SailPoint Identity Security Cloud** > **ISC Events** > **ISC Event Processings** in ServiceNow.[^vs-cat-conn][^vs-triggers-ui]
9. **Publish the request page.** Nothing appears to users until it's linked: add the *ISC Request* widget page or the **Manage Access** page (`?id=manage_access`) to the portal menu (**Service Portal** > **Portals** > **Service Portal**, **Main menu**, **New**: **Label**, **Type** URL, **HREF / URL**, **Condition**), or use the *SailPoint Access Request* record producer. The vendor page's screenshots walk through each screen.[^vs-cat-page]
10. **Test.** One request through the portal: the requester picks users (stage 1), access (stage 2), reviews and submits (stage 4); the request item shows the separation-of-duties check and the approvers Gate 2 named; **Requested SailPoint Items** shows its **Correlation ID**. Errors ISC0001 to ISC0007 in the app's log name the missing piece.[^vs-cat-trouble]

### B6. Install and configure the Service Desk app

For disconnected applications only: ISC turns a provisioning action it can't perform into a Service Request or an Incident, and treats it as done when the ticket's status says so. Each one is a declared exception (Gate 5), and closure still waits for the re-read ([Step 6](ttm-servicenow-sailpoint.md#step-6-close-only-on-a-re-read)).[^vs-sdim]

1. **ServiceNow.** Install *SailPoint for Service Desk* 1.0.8 or later (earlier versions can't track the request item). Give the integration user `x_sap_sdim.admin`; for incidents, add `sn_incident_read`. For each source, a catalog item (the default is *SailPoint Access Request*) with a workflow that creates a catalog task; record each item's `sys_id`.[^vs-sdim-snow]
2. **ISC.** **Admin** > **Connections** > **Service Desk** > **Create**. **General Settings**: **Name**, **Description** (list the sources it serves), **Integration Type** *ServiceNow Service Desk*, **Ticket Type** **Service Request**, **Connection Type** **VA-Based** or **SaaS** (fixed once created), **Integration Owner**; then the cluster for VA-based. Pick the **Sources**, each provisioning-enabled and disconnected.[^vs-sdim-connect]
3. **Connectivity and Authentication.** **URL** `https://<instance>.service-now.com`, **Authentication Type** **OAuth2**, **Grant Type** **Refresh Token**: **Token URL** `https://<instance>.service-now.com/oauth_token.do`, **Refresh Token**, **Client ID**, **Client Secret**. The page's screenshots show each grant type's fields. Avoid **Basic**.
4. **Ticket Creation.** **Short Description**, **Opened By** (the service account's `sys_id`), **Description** (an Apache Velocity template), **Requested For**. **Add Field**: a Single Value named `track_ritm` with value `true`, so the request item is tracked, and one named for the linking property (default `correlation_id`) with value `$!plan.arguments.identityRequestId`, which links the ticket to the catalog request (B5). Under **View Advanced Properties**, **Resource** is `/api/x_sap_sdim/sailpoint_cart_js_api/create_ticket`.[^vs-sdim-config]
5. **Catalog Mapping.** Each **SailPoint Source** to its **Catalog Item** `sys_id`.
6. **Status Mapping.** **Add Status** for each ServiceNow state: map *closed complete* to **Committed**; *closed incomplete*, *closed skipped* and *closed rejected* to **Failed**; open states to **Queued**. At least one **Committed** row is required. Tracking the request item, the states are numbers (`3` is closed complete in a standard instance; confirm on yours). The mapping decides when ISC treats the task as done, which is why the program's closure still waits for its own re-read. ISC polls on an interval set through `/v3/service-desk-integrations/status-check-configuration`.[^vs-sdim-config]
7. **Requester Source**: the Identity Governance source from B2.
8. **Test** with one manual-provisioning request: the ticket number appears under **Search** > **Account Activity**, the fulfiller closes it in ServiceNow, and ISC's task completes with the close notes copied back.

## Part C: Actuation {#part-c}

### C1. The Microsoft Entra ID spoke

For A0 and A1 tasks a ServiceNow flow performs directly ([Step 5](ttm-servicenow-sailpoint.md#step-5-actuate-on-the-native-surface)). It needs an Integration Hub subscription.[^vs-spoke]

1. **Register its app in Entra** as in A2, with the redirect URI `https://<instance>.service-now.com/oauth_redirect.do`, a certificate or a short-lived secret (Learn caps secrets at 24 months and advises under 12; ServiceNow's licence-management page offers *Never*, which the program doesn't use), single tenant, and only the application permissions for the actions you'll run. ServiceNow's table lists alternatives for each action; pick the narrowest:[^vs-spoke][^vs-learn-creds]

| Spoke action | Narrowest listed application permission |
|---|---|
| Look up User | `User.Read.All` |
| Disable User; Enable User; Update User | `User.ReadWrite.All` |
| Add or Remove User to/from Group | `GroupMember.ReadWrite.All` |
| Assign User License | `User.ReadWrite.All` |
| Reset Password (cloud-created users only, not federated) | `User-PasswordProfile.ReadWrite.All` |
| Change Password; Revoke User SignIn Sessions | No application permission listed |

: Microsoft Entra ID spoke actions and their narrowest Graph permission {.striped .hover}

2. **Configure the connection.** **All** > **Process Automation** > **Workflow Studio** > **Integrations** > **Connections** > **Outbound connections**, find the **AzureAD** alias, **View Details**, **Configure**: **Auth URL** and **Token URL** (`https://login.microsoftonline.com/<directory-id>/oauth2/v2.0/authorize` and `.../token`), **OAuth Client ID**, **OAuth Client Secret**, **OAuth Redirect URL**, then **Configure and Get OAuth Token**. The connection URL is `https://graph.microsoft.com`, which a GCC tenant uses.[^vs-spoke-setup][^vs-graph-deploy]
3. **Use client credentials.** The spoke's registry record defaults to the authorization-code grant, which acts as one Entra user. Switch it to client credentials for background flows; ServiceNow's steps for that are in knowledge article KB0993701, which wasn't read, and the scope value it needs isn't on the public page.[^vs-spoke-setup]
4. **Start from the samples.** The spoke ships *User Onboarding* and *User Offboarding* flows in Draft. Copy, don't activate, them.

### C2. Raise a change record from a request

[Gap 3](ttm-servicenow-sailpoint.md#step-5-actuate-on-the-native-surface) needs a change record for the classes that require one.

1. **Catalog item.** **Service Catalog** > **Catalog Definition** > **Maintain Items** > **New**; clear **Workflow** and **Execution Plan** so the flow runs.[^vs-flow-catalog]
2. **Flow.** **Process Automation** > **Workflow Studio** > **New** > **Flow**, trigger **Service Catalog**. **Get Catalog Variables** (input: the requested item), then **Create Record** on **Change Request** with **Parent** set to the requested item, so the change links back. Attach it in the catalog item's **Flow** field. Catalog items are global and don't travel with the app's update set.[^vs-flow-catalog][^vs-create-task]
3. **For pre-approved work, a standard change template.** **Change** > **Standard Change** > **My Proposals** > **New**: **Short description**, **Category**, **Assignment Group**, **Configuration item**, **Change Request values**; **Save**, **Request Approval**. Once the change management group approves, it's published to the **Standard Change Catalog**. The ITSM spoke's **Create Standard Change Request** action exposes only the descriptions; community posts set the template version on **Create Record** instead, but no ServiceNow page shows a request item raising a standard change from a template, so test it.[^vs-std-propose][^vs-itsm-spoke]

## Part D: The managed service account request {#part-d}

The standard's request flow and its [five enforcement layers](msa-request-pack.md#msa-standard-enforcement) are decided; this part is where each is set. It needs the AD source (A6) with IQService (A5) and a **Managed Service Account Search Scope**.

### D1. A subtype and a request form

1. **Subtype.** **Admin** > **Connections** > **Sources**, the AD source, **Machine Accounts** > **Account Subtypes** > **Create Subtype**: **Name**, **Technical Name** (fixed once saved), **Description**, **Save**. At most 20 subtypes per source.[^vs-mis-config]
2. **Owners.** **Machine Accounts** > **Mappings**, the **Machine Account Owner** tile, **Account to Identity**: map the account's owner tag to the identity. Unmapped, an account has no owner, and certifications have no one to send it to.
3. **The form.** **Admin** > **Global** > **Forms**: one Text field per request field the standard sets (system ID, environment, tier, the second owner, the sponsor, the target), each **Mark as required**, with a minimum and maximum length and a regular expression whose error message says what's wrong. Conditions show or hide fields (up to 20 rules and 20 effects each). A default value isn't validated, so don't set one that could fail.[^vs-forms] These are the form's rules in enforcement row 1.
4. **Attach it.** On the subtype: **Account Creation** > **Creation Form** > **Start Setup**, pick it under **Account Request Form**, **Save**. **Attribute Mappings**: set each account attribute to **Form** (from a field), **Generator** (for example `$(userInput.<technicalKey>)`), **Static** or **Disabled**. **Password Settings**: **Do not set password**, because a gMSA's password is managed by AD.[^vs-mis-requests]

### D2. Approvals

1. **Approval Settings** > **Machine Account Creation Requests**: **Requires Approval** on, **Approval Type** **Multi-Step**, reviewers in the order the standard sets (**Source Owner** is the default; **Governance Group** for the identity governance office; **Requester's Manager**), comments required on deny. **Save**, **Review**.[^vs-mis-requests]
2. **Governance group.** **Admin** > **Identities** > **Governance Groups** > **Create Group** (**Name**, **Description**, **Owner**), **Membership** > **Add Members**. Any member acts for the group; an empty group sends its work to the Admin; leavers aren't removed automatically, so review membership.[^vs-govgroups]
3. **Turn creation on last.** **Creation Form** > **Enable Account Creation**, **Save**, only after the form and approvals are set. That creates the entitlement that lets a person request the account type; mark it requestable and give it its own approval.[^vs-mis-requests]
4. **What the requester does.** **Create** > **Machine Account**: **Source**, **Subtype**, **Primary Owner**, **Additional Owners**, **Description**, **Continue**; the form; optional entitlements; **Create Account**. They track it under **Request Center** > **My Requests** > **Account Requests**.[^vs-mar-user]

### D3. The pre-approval check: what the documentation supports

Enforcement row 2 runs Chapter 12's request check on the submitted request, through an *Access Request Submitted* workflow. What SailPoint documents:

- The trigger is request-response: a synchronous answer within 10 seconds, or an acknowledgement within 10 seconds and an answer before the subscription's deadline (one hour by default). Only one subscription is allowed on it. **Admin** > **Event Triggers** > **+ Subscribe**, **Subscription Type** **HTTP**, **Integration URL**, **Response type**, **Authentication Type**, **Response Deadline**.[^vs-ars][^vs-ars-respond][^vs-triggers-ui]
- On an entitlement, **Require Approval** > **Workflow** lists only enabled workflows that use this trigger.[^vs-entitlements]
- The trigger's documented input is the request's ID, who it's for, who asked and the items requested. **It carries no form answers**, so the checking service would have to read them separately; the request pack already records that the field names weren't found ([what couldn't be verified](msa-request-pack.md#what-couldnt-be-verified)).
- A machine account creation request is an account request, approved through the subtype's **Approval Settings**. No SailPoint page says this trigger fires on one, which the standard [already notes](msa-request-pack.md#msa-standard-enforcement). What it documents firing on is the request for the creation entitlement (D2, step 3), which is an ordinary access request.

So until it's tested in a sandbox, rely on the form's rules (D1) and Chapter 12's check in the pipeline (enforcement row 6), and treat the pre-approval workflow as unproven.

### D4. The change record's required fields

1. **The template.** The request pack's [ServiceNow change template](msa-request-pack.md) lists the fields. Propose it as a standard change template (C2, step 3).
2. **Hold Implement until they're filled.** **All** > **Change** > **Administration** > **Change Models**, the model, **Model States**. On the transition into **Implement**, **New** condition: **Name**, **Requires** **Mandatory Fields**, the fields, **Active**, **Save**. This is how a change model blocks a state until fields are set; ServiceNow's page has no example for Implement, so test it. Don't enable and then edit ServiceNow's example models.[^vs-change-model]
3. **On the request form**, a catalog variable takes a regular expression only if it's a Single Line Text type: **All** > **Service Catalog** > **Catalog Variables** > **Variable Validation Regex** > **New** (**Name**, **Validation message**, **Regular Expression**), then the variable's **Validation Regex**. A catalog UI policy (**Catalog UI Policies** > **New**, an action with **Mandatory** **True**) runs in the browser only; a data policy enforces on the server.[^vs-regex][^vs-uipolicy][^vs-datapolicy]

### D5. The create, and SailPoint's alternative

In the workbook's recommended design, the pipeline creates the gMSA after approval and the change record ([recommendation WD-163](../../about/decision-register.md#wd-163)). It runs Learn's commands with the standard's settings, on a domain controller or a host with the AD module, as an account delegated to create `msDS-GroupManagedServiceAccount` objects (Account Operators can't by default).[^vs-gmsa-manage] The forest needs its KDS root key first, once, and up to 10 hours for it to replicate ([set it up once](msa-request-pack.md#msa-standard-setup)). For an account with no SPN, the create is the standard's [new gMSA for a new workload](msa-request-pack.md#msa-standard-new-gmsa), step 2, with the placeholders of the [service accounts guide](service-account-migration.md#placeholders):

```powershell
New-ADGroup -Name "DL-gMSA-<app>-Hosts" -SamAccountName "DL-gMSA-<app>-Hosts" -GroupScope DomainLocal -Path "<retriever-group-ou>"
Add-ADGroupMember -Identity "DL-gMSA-<app>-Hosts" -Members "<host>$"
New-ADServiceAccount -Name gmsa-<app> -DNSHostName gmsa-<app>.<domain-fqdn> -Path "<service-account-ou>" -RestrictToOutboundAuthenticationOnly -ManagedPasswordIntervalInDays 30 -PrincipalsAllowedToRetrieveManagedPassword "DL-gMSA-<app>-Hosts" -KerberosEncryptionType AES256
```

Then, on each host, `Install-ADServiceAccount` and `Test-ADServiceAccount`, which returns `True`. An account that needs an SPN drops `-RestrictToOutboundAuthenticationOnly` and registers the SPN after approval ([the standard's settings](msa-request-pack.md#msa-standard-settings)).

The name is `gmsa-<app>`, 15 characters or fewer before the `$`, as the [service accounts guide, Migration A](service-account-migration.md#migration-a) and [the standard's settings](msa-request-pack.md#msa-standard-settings) give it ([WD-159](../../about/decision-register.md#wd-159), [WD-173](../../about/decision-register.md#wd-173)). Learn requires the name to be unique in the forest, and the password interval can be set only at creation.[^vs-gmsa-manage][^vs-new-adsa] Learn's pages for these steps have no screenshots.

SailPoint's AD connector can create the gMSA itself, through IQService and the AD module: object type `msDS-GroupManagedServiceAccount`, with `sAMAccountName`, `dNSHostName`, `msDS-GroupMSAMembership` and `msDS-SupportedEncryptionTypes` (AES256 by default) among the create attributes.[^vs-ad-mis] The workbook recommends the pipeline so the create runs Chapter 12's check and writes the evidence; the connector route is the alternative if that decision changes.

### D6. Watch the result

A saved search sends the owners and the identity governance office a regular list, for example of machine accounts with no owner: run the query, **Save Search**, then the **Star** icon > **Clock** icon > **New Subscription**, a time zone, **Daily**, **Weekly** or **Monthly**, the subscribers, **Subscribe**. Up to 10 subscriptions per search; leave the results summary out of the email.[^vs-saved]

## Where the vendor pages disagree {#disagreements}

| Topic | One page says | Another says | What this page does |
|---|---|---|---|
| Who can consent to Graph application permissions | Learn's permissions quickstart signs in as Cloud Application Administrator, then grants consent | Learn's admin-consent page: only Privileged Role Administrator, for Graph application permissions | Privileged Role Administrator (A2) |
| IQService's managed service account service | SailPoint's install banner: `GMSAPassword` | SailPoint's AD pages: `GMSAPasswordData` | Use the name `IQService.exe -g` lists (A5) |
| AD source field labels | Text: *Service Account User*, *Service Account Password* | Screenshot: **Service Account**, **Password** | The screenshot's labels (A6) |
| VA pairing commands | Page text: `va-bootstrap pair`; FedRAMP: `-t govcloud` | The page's screenshot: `-t dev` | `-t govcloud` (A4) |
| Entra JWT grant | SailPoint's security page: delegated | SailPoint's permissions page: application | Application permissions with the certificate (A2) |
| Client secret expiry | ServiceNow's licence-management page offers *Never* and multitenant | Learn: 24 months at most, under 12 advised, single tenant | Learn's rules (C1) |
| Trigger filter JSONPath | SailPoint's triggers page: Goessner | SailPoint's builder page: Jayway | Test filters in a sandbox (B4) |
| Creation entitlement name | Admin help: *Create Machine Account — {Source} / {Subtype}* | User help: *Machine Account Creation - [source]/[subtype]* | Search for both (D2) |
| Machine identity request setting | **Admin** > **System Settings** > **Feature Settings** | **Admin** > **Global** > **System Settings** > **Feature Settings** | Look under **Global** first |
| Asynchronous trigger acknowledgement | `200 OK` | `202 Accepted` | Test both (D3) |
| Outbound-only gMSA | Learn's manage page passes `-DNSHostName` and `-ManagedPasswordIntervalInDays` with `-RestrictToOutboundAuthenticationOnly` | The cmdlet reference doesn't allow them in that set | The group form only (D5) |

: Vendor pages that contradict each other {.striped .hover}

## What couldn't be verified {#what-couldnt-be-verified}

- **The HTTP Request action's credentials in a FedRAMP tenant.** New actions take credentials only from Parameter Storage, which SailPoint says isn't available in FedRAMP environments; whether the older inline form the kit uses still works there wasn't found (B4). This decides whether Gate 4's workflows can sign in to ServiceNow.
- **Whether *Access Request Submitted* fires on a machine account request,** and how a checking service would read the form's answers (D3).
- **Whether SailPoint's three apps are on ServiceNow's government Store** (B1). The Store renders with JavaScript and its listings couldn't be read.
- **Native Change Detection's checkbox labels and limits** (A8): no screenshot, no tenant.
- **The spoke's client-credentials switch and scope** (C1): in KB0993701, not read.
- **The ACL form for a scripted REST endpoint:** described only in community posts; ServiceNow's page for it wasn't opened (B3).
- **Requested-item state numbers** for the Service Desk status mapping: SailPoint's page lists the numbers without names (B6).
- **A request item raising a standard change from a template:** no ServiceNow page shows it (C2).
- **SailPoint's FIPS procedure for the VA and its network-tunnel setup:** behind SailPoint's Compass sign-in (A4).
- **Page dates:** SailPoint's pages show none.

## Status and review

*Draft, waiting for the program owner's review.* Written from the vendors' public documentation on November 28, 2026, and not run. Verification log: [`_verification/snow-sailpoint-vendor-setup.md`](https://github.com/WhalerMike/modernization-workbook/blob/main/docs/books/guides/_verification/snow-sailpoint-vendor-setup.md).

## Back to the guides

- [Ticket-to-Machine on ServiceNow and SailPoint](ttm-servicenow-sailpoint.md): the gates this page sets up.
- [Integrating ServiceNow and SailPoint (Pass 1)](snow-sailpoint-integration-kit.md): the kit's three builds.
- [Requesting a Managed Service Account](msa-request-pack.md) and [Non-Person Identity: Service Accounts](msa-request-pack.md#msa-standard-enforcement): the request Part D configures.

<!-- revisions:start: generated by scripts/generate_revisions.py from data/editions.yml; edit those, not this section -->

## Version and revision history {#version-history}

**Version 1.4**, in [edition 2026.12.4](../../about/archive.md#edition-2026-12-4) (December 10, 2026). Every edition is kept on the [Archive](../../about/archive.md) page; every change between editions is in the [commit history](https://github.com/WhalerMike/modernization-workbook/commits/main/docs/books/guides/snow-sailpoint-vendor-setup.md).

| Version | Edition | Date | Changes |
|---|---|---|---|
| 1.4 | [2026.12.4](../../about/archive.md#edition-2026-12-4) | 2026-12-10 | Record edition 2026.12.3: ZTA and Book 11 decks re-recorded, zta-results -Detail ([#1004](https://github.com/WhalerMike/modernization-workbook/pull/1004)) |
| 1.3 | [2026.12.3](../../about/archive.md#edition-2026-12-3) | 2026-12-10 | Record edition 2026.12.2: the 8 re-recorded decks ([#988](https://github.com/WhalerMike/modernization-workbook/pull/988)) |
| 1.2 | [2026.12.2](../../about/archive.md#edition-2026-12-2) | 2026-12-06 | Record edition 2026.12.1: every deck with a video, and the narration audio on a companion Release ([#986](https://github.com/WhalerMike/modernization-workbook/pull/986)) |
| 1.1 | [2026.12.1](../../about/archive.md#edition-2026-12-1) | 2026-12-06 | Record edition 2026.12: 42 re-recorded decks, every published deck and the Word editions ([#983](https://github.com/WhalerMike/modernization-workbook/pull/983)) |
| 1.0 | [2026.12](../../about/archive.md#edition-2026-12) | 2026-12-05 | ServiceNow and SailPoint, click by click: the vendor setup guide ([#884](https://github.com/WhalerMike/modernization-workbook/pull/884)); Approve: 131 waiting pages, WD-184, WD-185 (option 2) and WD-186 ([#887](https://github.com/WhalerMike/modernization-workbook/pull/887)); Guides and training: the workbook's decisions read as recommendations ([#902](https://github.com/WhalerMike/modernization-workbook/pull/902)); gMSA docs, part 3: every create command follows the standard, with a test ([#922](https://github.com/WhalerMike/modernization-workbook/pull/922)); Cleanup PR 2: one home per shared fact, and a facts check ([#932](https://github.com/WhalerMike/modernization-workbook/pull/932)); Clarity review 5: terms with more than one meaning (glossary, the program, example domains, register flags, recommendation wording) ([#938](https://github.com/WhalerMike/modernization-workbook/pull/938)); Approve all 293 waiting pages (Mike: "Approve all") ([#965](https://github.com/WhalerMike/modernization-workbook/pull/965)) |

: Versions of this guide, newest first {.striped .hover}

<!-- revisions:end -->

[^vs-va-req]: SailPoint, "Virtual Appliance Requirements" (sizing; ports 22, 53, 123, 443; the FedRAMP allow-list hosts and AWS GovCloud FIPS endpoints; reserved range 10.255.255.241/28), <https://documentation.sailpoint.com/saas/help/va/requirements_va.html>, and the FedRAMP tenant hosts on SailPoint's network-requests help (accessed November 28, 2026).
[^vs-va-deploy]: SailPoint, "Deploying Virtual Appliances" (Hyper-V Generation 1; static address; **Create New Virtual Appliance Cluster**; `va-bootstrap -t govcloud set-passphrase` for FedRAMP; pairing within 4 hours; FIPS mode irreversible), <https://documentation.sailpoint.com/saas/help/va/deploy_va.html> (accessed November 28, 2026).
[^vs-levels]: SailPoint, "User Levels" (Admin, Source Admin, Source Sub-Admin, Source Configuration Assignee; **Set User Levels**), <https://documentation.sailpoint.com/saas/help/common/users/user_levels.html> (accessed November 28, 2026).
[^vs-keys]: SailPoint, "Managing API Keys and Personal Access Tokens" (**API Management** > **Create API Client**; **Personal Access Tokens** > **New Token**; ten per user; scope changes up to 30 minutes), <https://documentation.sailpoint.com/saas/help/common/api_keys.html> (accessed November 28, 2026).
[^vs-sp-entra-prereq]: SailPoint, Microsoft Entra ID SaaS connector, "Prerequisites" (app registration; JWT certificate credentials recommended; Graph permissions by feature; User Administrator and Privileged Authentication Administrator roles; default endpoints `graph.microsoft.com` and `login.microsoftonline.com`), <https://documentation.sailpoint.com/connectors/microsoft/entra_id/saas/help/prerequisites.html> (accessed November 28, 2026).
[^vs-sp-entra-connect]: SailPoint, Microsoft Entra ID SaaS connector, "Connecting" (**Grant Type** options and fields; **Aggregation Settings**; **Filter Settings**; **Test Connection**), <https://documentation.sailpoint.com/connectors/microsoft/entra_id/saas/help/connecting.html> (accessed November 28, 2026).
[^vs-learn-register]: Microsoft Learn, "How to register an app in Microsoft Entra ID" (**Entra ID** > **App registrations** > **New registration**; single tenant recommended), <https://learn.microsoft.com/entra/identity-platform/quickstart-register-app> (accessed November 28, 2026).
[^vs-learn-creds]: Microsoft Learn, "Add and manage app credentials in Microsoft Entra ID" (certificate recommended; secrets 24 months at most, under 12 advised, not for production), <https://learn.microsoft.com/entra/identity-platform/how-to-add-credentials> (accessed November 28, 2026).
[^vs-learn-perms]: Microsoft Learn, "Configure app permissions for a web API" (**API permissions** > **Add a permission** > **Microsoft Graph** > **Application permissions**; **Grant admin consent for** the tenant), <https://learn.microsoft.com/entra/identity-platform/quickstart-configure-app-access-web-apis> (accessed November 28, 2026).
[^vs-learn-consent]: Microsoft Learn, "Grant tenant-wide admin consent to an application" (Privileged Role Administrator for Microsoft Graph application permissions; Cloud Application Administrator and Application Administrator can't consent to them; the enterprise application's **Security** > **Permissions** path), <https://learn.microsoft.com/entra/identity/enterprise-apps/grant-admin-consent> (accessed November 28, 2026).
[^vs-graph-deploy]: Microsoft Learn, "Microsoft Graph national cloud deployments" (Microsoft 365 GCC uses the worldwide endpoints), <https://learn.microsoft.com/graph/deployments> (accessed November 28, 2026).
[^vs-sp-sources]: SailPoint, "Configuring Sources" (**Create New**; **Standard Setup** and **Express Setup**; the create dialog's fields; **Enable Provisioning** off by default), <https://documentation.sailpoint.com/saas/help/sources/config_sources.html> (accessed November 28, 2026).
[^vs-sp-loading]: SailPoint, "Loading Account Data" (**Enable Schedule**, **Frequency**, the cluster's GMT offset; **Enable Account Deletion**), <https://documentation.sailpoint.com/saas/help/accounts/loading_data.html>, and "Aggregating Entitlements," <https://documentation.sailpoint.com/saas/help/loading_entitlements/aggregating_entitlements.html> (accessed November 28, 2026).
[^vs-iqs]: SailPoint, Active Directory connector, "IQService Settings" (when IQService is needed; the five fields; enabling optional services after TLS), <https://documentation.sailpoint.com/connectors/microsoft/active_directory/va/help/iqservice/index.html> (accessed November 28, 2026).
[^vs-iqs-admin]: SailPoint, IQService administration guide, "Prerequisites" and "Installing and Registering IQService" (Windows Server 2016 to 2025; ports to the domain controllers; least-privilege rights for the service account), <https://documentation.sailpoint.com/connectors/iqservice/help/prerequisites.html>, <https://documentation.sailpoint.com/connectors/iqservice/help/install_register.html> (accessed November 28, 2026).
[^vs-iqs-tls]: SailPoint, "Configuring TLS and Client Authentication for IQService" (certificate requirements; `IQService.exe -a`; a gMSA can't be the client-authentication user; the VA's certificates directory), <https://documentation.sailpoint.com/connectors/microsoft/active_directory/va/help/iqservice/configuring_tls_and_client_authentication_for_iqservice.html> (accessed November 28, 2026).
[^vs-ad-ps]: SailPoint, Active Directory connector, "Active Directory PowerShell Commands" (the AD module on the IQService host; `Install-WindowsFeature -Name RSAT-AD-PowerShell -IncludeAllSubFeature`), <https://documentation.sailpoint.com/connectors/microsoft/active_directory/va/help/active_directory_powershell.html> (accessed November 28, 2026).
[^vs-ad-connect]: SailPoint, Active Directory connector, "Connecting" (**Forest Settings**, **Domain Settings**, the search scopes including **Managed Service Account Search Scope**, **IQService Settings**), <https://documentation.sailpoint.com/connectors/microsoft/active_directory/va/help/connecting.html> (accessed November 28, 2026).
[^vs-ad-perms]: SailPoint, Active Directory connector, "Required Permissions" (Account Operators baseline; read rights; Replicating Directory Changes and the Deleted Objects container for delta), <https://documentation.sailpoint.com/connectors/microsoft/active_directory/va/help/required_permissions.html> (accessed November 28, 2026).
[^vs-ad-gmsa]: SailPoint, Active Directory connector, "Using a gMSA Account" (Strong (SASL) only; non-TLS port 389; `GMSAPasswordData`; port 88), <https://documentation.sailpoint.com/connectors/microsoft/active_directory/va/help/using_gmsa_account.html> (accessed November 28, 2026).
[^vs-hcm]: SailPoint, Oracle HCM Cloud SaaS connector, overview and "Connecting" (the three extract files; required headers; Atom feeds; roles; connection and aggregation settings), <https://documentation.sailpoint.com/connectors/oracle/hcm_cloud/saas/help/index.html>, <https://documentation.sailpoint.com/connectors/oracle/hcm_cloud/saas/help/connecting.html> (accessed November 28, 2026).
[^vs-profiles]: SailPoint, "Identity Profiles" (required attributes; **Mappings**; **Preview**; **Apply Changes**; `identificationNumber`), <https://documentation.sailpoint.com/saas/help/setup/identity_profiles.html> (accessed November 28, 2026).
[^vs-correlation]: SailPoint, "Correlating Accounts" (**Account Correlation**; **Equals**; **Test**; case-insensitive by default; uncorrelated accounts), <https://documentation.sailpoint.com/saas/help/accounts/correlation.html> (accessed November 28, 2026).
[^vs-lifecycle]: SailPoint, "Lifecycle States" (the defaults; **Settings for Previous Accounts**; `cloudLifecycleState`; actions run once), <https://documentation.sailpoint.com/saas/help/provisioning/lifecycle.html> (accessed November 28, 2026).
[^vs-ncd]: SailPoint, "Managing Native Change Detection" (detected on aggregation only; operations and attributes combine with AND; the three event triggers; not for Non-Employee Lifecycle Management sources), <https://documentation.sailpoint.com/saas/help/sources/native_change_detection.html>, and SailPoint's API specification for `native-change-detection-config` (Admin user level; `idn:sources:read`, `idn:sources:update`), <https://github.com/sailpoint-oss/api-specs/blob/main/idn/v2025/paths/native-change-detection-config.yaml> (accessed November 28, 2026).
[^vs-snow-regulated]: ServiceNow, "Available regulated environments" (environments with an isolated Store instance), <https://www.servicenow.com/docs/r/VbEA8DxUy61CFZ25mbYrcQ/VHU4zAdCjZkmR77lHBQOVw> (Yokohama, updated March 12, 2026); "Using the ServiceNow Store in a regulated environment" (apps not accredited; the customer's own security review), <https://www.servicenow.com/docs/r/UrSRFFKWBbfQBgoRlt~ltw/TiCZcKyr3h3Fe~6X4FHd9g> (Australia, updated March 12, 2026); and the paid-app request for a regulated environment (**Request purchase**; up to two business days), <https://www.servicenow.com/docs/r/VbEA8DxUy61CFZ25mbYrcQ/elogGAI_y1DC1S5jorqEtQ> (Yokohama, updated March 12, 2026), all accessed November 28, 2026.
[^vs-snow-install]: ServiceNow, "Install an application or plugin" (**Application Manager** > **Available for you**; **Version**; dependencies; global domain), <https://www.servicenow.com/docs/r/7LhbZn3yz3Q58qhjZoU9iQ/UBnRObk9jbCaSYjNAHUN_w> (Zurich, updated July 31, 2025; accessed November 28, 2026).
[^vs-sp-snow-intro]: SailPoint, "Getting Started with ServiceNow" (the apps; separate licences; the compatibility matrix), <https://documentation.sailpoint.com/connectors/servicenow/service_catalog/va/help/index.html> (accessed November 28, 2026).
[^vs-sp-ig]: SailPoint, ServiceNow Identity Governance connector (install; `x_sapo_iiq_connect.admin`; table access; connection settings), <https://documentation.sailpoint.com/connectors/servicenow_identity_governance/saas/help/install_snow_app.html> and its sibling pages (accessed November 28, 2026).
[^vs-snow-user]: ServiceNow, "Create a user" (**Web service access only**; **Identity type** Machine), <https://www.servicenow.com/docs/r/7LhbZn3yz3Q58qhjZoU9iQ/3VaN0iZLSqAEHZDp2SGJGQ> (Zurich, updated July 31, 2025; accessed November 28, 2026).
[^vs-snow-studio]: ServiceNow, "Create an application in ServiceNow Studio," <https://www.servicenow.com/docs/r/zurich/application-development/servicenow-studio-classic/create-an-application-in-servicenow-studio.html> (Zurich, updated July 31, 2025; accessed November 28, 2026).
[^vs-snow-table]: ServiceNow, "Create a table" (**Extends Table**; **Auto-number**; **Application Access**), <https://www.servicenow.com/docs/r/7LhbZn3yz3Q58qhjZoU9iQ/pbSAtv52AHeaCKvzblBTNA> (Zurich, updated July 31, 2025; accessed November 28, 2026).
[^vs-snow-number]: ServiceNow, "Add auto-numbering records in a table" (**Number Maintenance**; **Prefix**, **Number**, **Number of digits**), <https://www.servicenow.com/docs/r/7LhbZn3yz3Q58qhjZoU9iQ/9igLaLDaskvf~49NwwJRtg> (Zurich, updated July 31, 2025; accessed November 28, 2026).
[^vs-snow-sr]: ServiceNow, "Scripted REST APIs" and "Create a scripted REST API" (the URI; `web_service_admin`; REST_Endpoint ACLs), <https://www.servicenow.com/docs/r/zurich/api-reference/rest-api-explorer/c_CustomWebServices.html>, <https://www.servicenow.com/docs/r/zurich/api-reference/rest-api-explorer/t_CreateAScriptedRESTService.html> (Zurich, updated July 31, 2025); "Create a scripted REST API resource," <https://www.servicenow.com/docs/r/api-reference/rest-api-explorer/t_CreateAScriptedRESTAPIResource.html> (served as Brazil, updated September 10, 2026), all accessed November 28, 2026.
[^vs-snow-sr-acl]: ServiceNow, require an ACL on a scripted REST resource (**Security** tab; **Requires authentication**; **Requires ACL authorization**), <https://www.servicenow.com/docs/r/MVRCUFVyKWd7vUoUukbW6g/LwRFIcqk_ltYnPkDbS6kag> (Zurich, updated July 31, 2025; accessed November 28, 2026).
[^vs-snow-mi]: ServiceNow, "Machine Identity Access Controls" (**REST API Policy**; listed users reach only the named resources), <https://www.servicenow.com/docs/r/oJu9n0q6rU~F9UHAnNCt5w/tDBt7XLLj1dq0eiUWLNNTw> (Zurich, updated July 31, 2025; accessed November 28, 2026).
[^vs-wf-build]: SailPoint, "Building Workflows" (**Create Workflow**; **Start with a JSON File**; the owner and its token; errors block testing and enabling; size limits), <https://documentation.sailpoint.com/saas/help/workflows/workflow-build.html> (accessed November 28, 2026).
[^vs-wf-triggers]: SailPoint, "Workflow Triggers" (Native Change and Identity triggers; **Attribute to Filter**; JSONPath filters), <https://documentation.sailpoint.com/saas/help/workflows/workflow-triggers.html> (accessed November 28, 2026).
[^vs-wf-actions]: SailPoint, "Workflow Actions," HTTP Request (**Authentication Type** options; **Request URL**; **Method**; **Request Content Type**; **Sensitive Request Headers**; JSON responses; 90-second timeout), <https://documentation.sailpoint.com/saas/help/workflows/workflow-actions.html> (accessed November 28, 2026).
[^vs-param]: SailPoint, "Managing Parameters" (**Parameter Storage** > **Create Parameter**; OAuth 2.0 client credentials fields; regions with Nitro Enclaves only), <https://documentation.sailpoint.com/saas/help/parameter_storage/managing_parameters.html> (accessed November 28, 2026).
[^vs-wf-v3]: SailPoint Community blog, "Enhancement: HTTP Request Action with Parameter Storage" (March 10, 2026: new HTTP Request actions use Parameter Storage; existing ones keep running; not available in FedRAMP environments), <https://community.sailpoint.com/blog/Enhancement-HTTP-Request-Action-with-Parameter-Storage> (accessed November 28, 2026). A community blog, not documentation.
[^vs-wf-manage]: SailPoint, "Managing Workflows" (**Status** toggle; disable before editing; **Executions** for 90 days), <https://documentation.sailpoint.com/saas/help/workflows/workflow-manage.html> (accessed November 28, 2026).
[^vs-wf-api]: SailPoint's Identity Security Cloud API specification, workflows (created disabled; tested only while disabled; scopes `sp:workflow:read`, `sp:workflow:manage`, `sp:workflow-execute:external`, `sp:workflow-execution:read`), <https://github.com/sailpoint-oss/api-specs> (`idn/v3`, `idn/v2025`; accessed November 28, 2026).
[^vs-cat-index]: SailPoint, "Integrating SailPoint with ServiceNow Service Catalog" (prerequisites; Admin user and personal access token; order of work), <https://documentation.sailpoint.com/connectors/servicenow/service_catalog/va/help/index.html> (accessed November 28, 2026).
[^vs-cat-conn]: SailPoint, Service Catalog, "Configuring Connection Parameters" (the scopes; the two registries; the Setup page's connection fields; the five event subscriptions and their integration user), <https://documentation.sailpoint.com/connectors/servicenow/service_catalog/va/help/configuring_connection_parameters.html> (accessed November 28, 2026).
[^vs-cat-other]: SailPoint, Service Catalog, "Configuring Other Parameters" (correlation, approval flow, separation of duties, auto-approve and log properties), <https://documentation.sailpoint.com/connectors/servicenow/service_catalog/va/help/configuring_other_parameters.html> (accessed November 28, 2026).
[^vs-cat-app]: SailPoint, Service Catalog, "Application-Level Configuration" (roles; **Approval Flow**; `approvalsMustBeExternal`; **Approval Rules**; **Approval Definitions**; generic definitions), <https://documentation.sailpoint.com/connectors/servicenow/service_catalog/va/help/application_level_configuration.html> (accessed November 28, 2026).
[^vs-cat-page]: SailPoint, Service Catalog, "Configuring the Access Page" (Manage Access, widget pages, record producers, the portal menu item), <https://documentation.sailpoint.com/connectors/servicenow/service_catalog/va/help/configuring_access_page.html> (accessed November 28, 2026).
[^vs-cat-trouble]: SailPoint, Service Catalog, "Using the ServiceNow Portal" and "Troubleshooting" (the four request stages; **Requested SailPoint Items**; errors ISC0001 to ISC0007), <https://documentation.sailpoint.com/connectors/servicenow/service_catalog/va/help/using_servicenow_portal.html>, <https://documentation.sailpoint.com/connectors/servicenow/service_catalog/va/help/troubleshooting.html> (accessed November 28, 2026).
[^vs-triggers-ui]: SailPoint, "Using Event Triggers" (**Admin** > **Event Triggers** > **+ Subscribe**; HTTP fields; **Response Deadline**; one subscription per response-required trigger; **Test Subscription**), <https://documentation.sailpoint.com/saas/help/common/event_triggers.html> (accessed November 28, 2026).
[^vs-sdim]: SailPoint, "Integrating SailPoint with ServiceNow Service Desk" (licence; Service Request and Incident only; best practices), <https://documentation.sailpoint.com/connectors/service_desk_integrations/servicenow/help/index.html> (accessed November 28, 2026).
[^vs-sdim-snow]: SailPoint, Service Desk, "Configuring ServiceNow for Service Request" (catalog items, `sys_id`, the workflow; `x_sap_sdim.admin`; version 1.0.8 for request items), <https://documentation.sailpoint.com/connectors/service_desk_integrations/servicenow/help/configuring_service_request.html> (accessed November 28, 2026).
[^vs-sdim-connect]: SailPoint, Service Desk, "Connecting" (**Admin** > **Connections** > **Service Desk** > **Create**; **General Settings**; connectivity and authentication), <https://documentation.sailpoint.com/connectors/service_desk_integrations/servicenow/help/connecting.html> (accessed November 28, 2026).
[^vs-sdim-config]: SailPoint, Service Desk, "Configuring" (ticket creation; `track_ritm`; catalog mapping; status mapping to Committed, Queued and Failed; the status-check configuration; linking with the Service Catalog), <https://documentation.sailpoint.com/connectors/service_desk_integrations/servicenow/help/configuring.html> (accessed November 28, 2026).
[^vs-spoke]: ServiceNow, "Microsoft Entra ID spoke" (Integration Hub subscription; actions and their Graph permissions; Reset Password not for federated users; the **AzureAD** alias at `https://graph.microsoft.com`), <https://www.servicenow.com/docs/bundle/zurich-integrate-applications/page/administer/integrationhub/concept/microsoft-azure-ad-spoke.html> (Zurich, updated June 8, 2026; accessed November 28, 2026).
[^vs-spoke-setup]: ServiceNow, "Set up the Microsoft Entra ID spoke" (the Entra registration; **Outbound connections**; the connection fields; **Configure and Get OAuth Token**; authorization code by default, KB0993701 for client credentials), <https://www.servicenow.com/docs/r/zurich/integrate-applications/integration-hub/set-up-azure.html> (Zurich, updated July 31, 2025; accessed November 28, 2026).
[^vs-flow-catalog]: ServiceNow, "Create a flow with a Service Catalog trigger" (clear **Workflow** and **Execution Plan**; **Get Catalog Variables**; the item's **Flow** field), <https://www.servicenow.com/docs/r/0MvJg~UYByX0VxWLomI71w/tfVdGoqsD7kgwcGjAFwJ5A> (Zurich, updated August 13, 2025; accessed November 28, 2026).
[^vs-create-task]: ServiceNow, "Create Task" action (**Table**, **Field Values**, **Wait**), <https://www.servicenow.com/docs/r/0MvJg~UYByX0VxWLomI71w/mypXJ2nhQNbbz_xJScTShw> (Zurich, updated July 31, 2025; accessed November 28, 2026).
[^vs-std-propose]: ServiceNow, "Propose a standard change template" (**My Proposals** > **New**; **Request Approval**; publication to the Standard Change Catalog), <https://www.servicenow.com/docs/r/MlbQAgTiiiMOLOw9T36wJg/s_JvFegNYnj6EEWAD2OxAQ> (Zurich, updated September 10, 2026; accessed November 28, 2026).
[^vs-itsm-spoke]: ServiceNow, ITSM spoke actions (Create Standard Change Request and others; inputs not documented), <https://www.servicenow.com/docs/r/0MvJg~UYByX0VxWLomI71w/8IDqRtYMP74MUcVAjZVO9A> (Zurich, updated July 31, 2025; accessed November 28, 2026).
[^vs-mis-config]: SailPoint, "Configuring Machine Accounts" (subtypes; 20 per source; **Mappings**; the owner tile), <https://documentation.sailpoint.com/saas/help/machine/account_configuration.html> (accessed November 28, 2026).
[^vs-forms]: SailPoint, "Forms" (required fields; minimum and maximum length; regular expression with an error message; conditions; limits), <https://documentation.sailpoint.com/saas/help/forms/index.html> (accessed November 28, 2026).
[^vs-mis-requests]: SailPoint, "Managing Machine Account Requests" (**Creation Form**; **Attribute Mappings**; **Password Settings**; **Approval Settings**; **Enable Account Creation**; the creation entitlement), <https://documentation.sailpoint.com/saas/help/machine/account_requests.html> (accessed November 28, 2026).
[^vs-govgroups]: SailPoint, "Creating and Managing Governance Groups," <https://documentation.sailpoint.com/saas/help/common/users/governance_groups.html> (accessed November 28, 2026).
[^vs-mar-user]: SailPoint, user help, "Requesting Machine Accounts" (**Create** > **Machine Account**; tracking under **Account Requests**), <https://documentation.sailpoint.com/saas/user-help/machine_accounts/index.html> (accessed November 28, 2026).
[^vs-ars]: SailPoint Developer, "Access Request Submitted" event trigger (request-response; its input and output fields), <https://developer.sailpoint.com/docs/extensibility/event-triggers/triggers/access-request-submitted> (accessed November 28, 2026).
[^vs-ars-respond]: SailPoint Developer, "Responding to response required triggers" (synchronous within 10 seconds; asynchronous acknowledgement and callback; the deadline), <https://developer.sailpoint.com/docs/extensibility/event-triggers/responding-request-response-trigger> (accessed November 28, 2026).
[^vs-entitlements]: SailPoint, "Configuring Entitlement Requests" (**Require Approval** > **Workflow** lists only enabled workflows on this trigger; **Mark as Requestable**), <https://documentation.sailpoint.com/saas/help/requests/config_entitlements.html> (accessed November 28, 2026).
[^vs-change-model]: ServiceNow, "Configure change model states" (**Model States**; transitions; **Requires** **Mandatory Fields**), <https://www.servicenow.com/docs/r/it-service-management/change-management/configure-change-model-states.html> (served as Brazil, updated September 10, 2026; accessed November 28, 2026).
[^vs-regex]: ServiceNow, "Define a regular expression for a variable" (**Variable Validation Regex**), <https://www.servicenow.com/docs/bundle/yokohama-servicenow-platform/page/product/service-catalog-management/task/define-regex-vrble.html> (Yokohama, updated January 30, 2025), and "Create a Service Catalog variable" (Validation Regex on Single Line Text variables only), <https://www.servicenow.com/docs/r/8K~WUyyBmjUR0pLPxM8yeA/9PsGFhRWHhit~RhUTlhtcg> (Australia, updated March 12, 2026), both accessed November 28, 2026.
[^vs-uipolicy]: ServiceNow, "Create a UI policy for catalog items," <https://www.servicenow.com/docs/r/q4dSP2Icgr1SFv5wanVXvQ/g6evJT7o7ueyzSZ3nOISGg> (Australia, updated March 12, 2026; accessed November 28, 2026).
[^vs-datapolicy]: ServiceNow, "Create a data policy," <https://www.servicenow.com/docs/r/platform-administration/t_CreateADataPolicy.html> (served as Brazil, updated September 10, 2026), and "Data policy fields," <https://www.servicenow.com/docs/r/zurich/platform-administration/r_DataPolicyFields.html> (Zurich, updated July 31, 2025), both accessed November 28, 2026.
[^vs-gmsa-manage]: Microsoft Learn, "Manage group Managed Service Accounts" (prerequisites; delegated rights to create gMSA objects, which Account Operators lack by default; `New-ADServiceAccount`; names unique in the forest), <https://learn.microsoft.com/windows-server/identity/ad-ds/manage/group-managed-service-accounts/group-managed-service-accounts/manage-group-managed-service-accounts>, and "Create the Key Distribution Services KDS Root Key" (up to 10 hours before gMSA creation), <https://learn.microsoft.com/windows-server/identity/ad-ds/manage/group-managed-service-accounts/group-managed-service-accounts/create-the-key-distribution-services-kds-root-key> (accessed November 28, 2026).
[^vs-new-adsa]: Microsoft Learn, "New-ADServiceAccount" (parameter sets; the password interval only at creation; `SamAccountName` of 15 characters or fewer), <https://learn.microsoft.com/powershell/module/activedirectory/new-adserviceaccount> (accessed November 28, 2026).
[^vs-ad-mis]: SailPoint, Active Directory connector, "Machine Account Attributes" and "Provisioning" (`msDS-GroupManagedServiceAccount`; the create attributes; AES256 default), <https://documentation.sailpoint.com/connectors/microsoft/active_directory/va/help/provisioning.html> (accessed November 28, 2026).
[^vs-saved]: SailPoint, "Managing Saved Searches" (subscriptions; 10 per search; the results summary flagged as a risk), <https://documentation.sailpoint.com/saas/help/search/saved-searches.html> (accessed November 28, 2026).
