// Companion guide — The Platform Host: An Implementation Guide. The guide has been reviewed and approved
// (review-status: approved); the title slide says so. A narrated Why / What / Who / How deck, laid out with ../_build/devwb.js
// in page mode: every fact comes from docs/books/guides/platform-host-implementation.md, and cite names are that guide's
// footnotes (Microsoft Learn, Gitea's documentation and source, IIS.net, Git for Windows and WinSW, read November 26 and 28,
// 2026). The narration names sources by their originals and books by their titles.
// Build (Git Bash): source /c/tmp/deckenv.sh && DATECODE="…" node presentations/guide-platform-host/build.js
const G = "docs/books/guides/platform-host-implementation.md";
require("../_build/devwb.js")({
  workbook: "ph", pages: [G], dir: __dirname,
  base: "Guide_Platform_Host",
  series: "Companion guide: The Platform Host",
  title: "The Platform Host",
  deckTitle: "The platform host, built and proved",
  subtitle: "An implementation guide: Gitea behind IIS on Windows Server 2025",
  map: "Why: built from a list · What: the host, GCC, the manifest · Who: the RACI · How: seven milestones, backup, the check, evidence",
  slides: [
    {
      say: `Welcome. This is the narrated briefing for a companion guide in the Federal Modernization Workbook: The Platform Host. One thing first: the guide has been reviewed and approved. The platform host is the program's one governed server: Gitea behind I I S on Windows Server 2025, holding the authoritative repository. The guide is the PowerShell-first runbook that The Transformation Arc calls for: one step per build milestone, the backup and restore, and a read-only check that keeps proving the host talks only to what it should. Its facts come from Microsoft Learn and Gitea's own documentation, read in late November 2026, and the steps a disposable lab could prove were run on Windows Server 2025. We'll go in four parts: why, what, who, and how.`,
      detail: `The guide builds the platform host (WD-177's reference design, WD-178's cold standby) and proves its interfaces. Review status: approved. Product facts were read on Microsoft Learn, in Gitea's documentation and in Gitea's source at the release the manifest pins, on November 26 and 28, 2026. The program's own positions are labeled design guidance. Starting state: a civilian agency at FedRAMP Moderate on Microsoft 365 GCC (Moderate), whose Entra ID tenant runs in Azure public; an Active Directory forest with an enterprise certification authority; a privileged access workstation path for Tier 0; the managed service account standard in use; the egress allowlist owned by the proxy and firewall team. Names use the fictional contoso. The kit's lab runs on a GitHub-hosted Windows Server 2025 runner.`,
      cite: [],
      ref: "Opening; “In this guide”; “How to read this guide”",
    },
    {
      part: "Why", title: "A host built from a list, and checked against it",
      body: [
        { lead: "A repository server is usually built once by hand, then left; its interfaces found by an assessor, not listed by its owner." },
        { cards: [
          { title: "The Transformation Arc", text: "One governed server holds the program's source of truth; its build belongs in a PowerShell-first runbook.", color: "navy" },
          { title: "Cloud Boundary & Landing Zone", text: "Appendix B lists every interface the host may have, in six families, and says the list is closed.", color: "teal" },
          { title: "This guide", text: "Manifest first, then the milestones, then a daily check against the list, recorded as evidence.", color: "red" },
        ] },
      ],
      sources: "Sources: Guide, “How to read this guide” and “Where agencies are”; The Transformation Arc, Ch 03; Cloud Boundary & Landing Zone, App B.",
      say: `Why a guide for one server? Because of how repository servers usually go: built once by hand, then left, the configuration known only to whoever built it, and the interfaces found by an assessor rather than listed by the owner. The Transformation Arc says the program keeps its source of truth on one governed server, and that its build belongs in a PowerShell-first runbook. Cloud Boundary and Landing Zone, in its Appendix B, lists every conversation the host may have, and says the list is closed: anything off it is a finding. This guide puts those together. Manifest first, then the milestones, then a daily check against the list, recorded as evidence.`,
      detail: `Where agencies are (design guidance, from the program's experience): a repository server is usually built once by hand and then left, its configuration known only to whoever built it, and its interfaces found by an assessor rather than listed by the owner. The Transformation Arc, Chapter 03, explains why the program has one governed server and says the build procedures belong in a separate PowerShell-first runbook: this guide. Cloud Boundary & Landing Zone, Appendix B, lists every interface the finished host has, in six families (A to F), with illustrative configuration. Orientation & Program, Chapter 08, sets the seven build milestones, M-001 to M-007, with owners and gate criteria; the guide follows them one for one. The guide's order (manifest, milestones, daily check) is meant to replace the hand-built server with a build anyone can repeat and a record of every day since.`,
      cite: [],
      ref: "“How to read this guide”; “Federal requirements and KSIs” — Where agencies are",
    },
    {
      part: "What", title: "The host at a glance",
      body: [
        { table: { head: ["Part", "Value"], w: [2.6, 9.55], rows: [
          ["Server", "Windows Server 2025 Standard, 4 vCPU, 8 GB, 100 GB SSD, domain-joined in its own OU"],
          ["Front door", "IIS site FMPReverseProxy on 443, URL Rewrite and ARR; one rule to 127.0.0.1:3000"],
          ["Gitea", "Windows service gitea, bound to loopback; its own SSH server on 2222"],
          ["Service account", "gMSA CORP\\gmsa-fmpgitea$"],
          ["Database", "PostgreSQL (full production) or embedded SQLite (single host)"],
          ["Sign-in", "Active Directory over LDAPS; Entra ID over OpenID Connect"],
          ["Cloud management", "Azure Arc, machine configuration, Azure Monitor Agent, Blob backup: a documented exception"],
          ["Recovery", "Cold standby by default: 24-hour recovery point, 4-hour recovery time (WD-178)"],
        ] }, pt: 12 },
      ],
      sources: "Sources: Guide, “The host at a glance”; Cloud Boundary & Landing Zone, App B; Orientation & Program, Ch 08; WD-177, WD-178.",
      say: `Here is the host at a glance. One Windows Server 2025 machine, domain-joined in its own O U. I I S answers on four four three, with one rewrite rule to Gitea on loopback, port three thousand; Gitea runs its own S S H server on two two two two. The service runs as a group managed service account. The database is PostgreSQL in full production, or SQLite on a single host. People sign in through Active Directory over L D A P S, or Entra I D over OpenID Connect. Azure Arc and its monitoring run in commercial Azure, as a documented exception. And recovery is a cold standby: a twenty-four-hour recovery point and a four-hour recovery time.`,
      detail: `Server: Windows Server 2025 Standard, 4 vCPU, 8 GB RAM, 100 GB SSD, domain-joined in its own OU (Orientation & Program, Ch 08, M-001). Front door: IIS site FMPReverseProxy on 443 with URL Rewrite and ARR; one rule to http://127.0.0.1:3000 (Appendix B, A.1). Gitea: Windows service gitea, bound to loopback, its own SSH server on 2222 (A.2, E.2). Service account: gMSA CORP\\gmsa-fmpgitea$, retriever group DL-gMSA-fmpgitea-Hosts (B.4; WD-159, WD-173); the host's AD dependencies are one dated WD-065 exception, WD-183. Database: PostgreSQL fmp_gitea (full production) or embedded SQLite (single host) (F.2). Sign-in: AD over LDAPS, Entra ID over OpenID Connect (B.1, B.2). Cloud management: Azure Arc, machine configuration, Azure Monitor Agent, Blob backup, in commercial Azure as a documented exception (family C). Recovery: cold standby by default, 24-hour RPO, 4-hour RTO (WD-178).`,
      cite: [],
      ref: "“The host at a glance”",
    },
    {
      part: "What", title: "GCC Moderate fit, and what the lab proved",
      body: [
        { cols: [[{ bullets: [
          "The host is **on premises**, inside the agency's boundary: no GCC listing applies",
          "**Entra sign-in**: the tenant GCC Moderate pairs with, in Azure public",
          "**Arc, Monitor, Blob**: commercial Azure, a documented exception with a risk acceptance",
          "No Intune compliance: Intune doesn't support Windows Server",
        ], label: "GCC Moderate fit", color: "navy", pt: 13 }], [{ bullets: [
          "A fresh **Windows Server 2025** runner, thrown away after each run",
          "Single-host profile from the **pinned manifest**; the check in both shells",
          "A clone and push through IIS; a second listener **found** on purpose",
          "**Not run**: M-003, M-004, M-007, the gMSA steps, PostgreSQL",
        ], label: "What the lab proved", color: "amber", pt: 13 }]] },
      ],
      sources: "Sources: Guide, “GCC Moderate fit” and “What the lab proved”; Learn, cloud feature availability (Microsoft 365 integration).",
      say: `Where does it sit in G C C Moderate? The host is on premises, inside the agency's own boundary, so it isn't a cloud service with a G C C listing. Two planes reach Microsoft's clouds. Entra sign-in uses the tenant the G C C Moderate subscription pairs with, which Microsoft Learn says runs in Azure public. Azure Arc, Azure Monitor and Blob storage run in commercial Azure, recorded as a documented exception with a risk acceptance. What did the lab prove? It builds the single-host profile from the pinned manifest on a fresh Windows Server 2025 runner, runs the check in both PowerShell editions, pushes through I I S, and opens a second listener on purpose to show the check finding it. With no domain and no tenant, the sign-in, Arc and managed service account steps aren't run.`,
      detail: `GCC fit: the host is on premises inside the agency's authorization boundary. Entra ID sign-in uses the tenant the agency's Microsoft 365 GCC (Moderate) subscription is paired with, which runs in Azure public (Learn, cloud feature availability, Microsoft 365 integration). Azure Arc, Azure Monitor and Blob storage run in commercial Azure, recorded as a documented exception with a risk acceptance (Cloud Boundary & Landing Zone, Ch 09; App B, family C). The host reports no Intune compliance, because Intune doesn't support Windows Server (App B, C.2). The lab: a GitHub-hosted Windows Server 2025 Datacenter runner, thrown away after each run; it builds the single-host profile (SQLite) from the pinned manifest, runs the interface check in both shells, smoke-tests a clone and a push through IIS, then opens a second listener on purpose and shows the check finding it. Not run: M-003 (directory sign-in), M-004 (Entra sign-in), M-007 (Azure Arc), the gMSA steps and the PostgreSQL profile; written from Learn and Gitea's documentation and marked "not run in the lab."`,
      cite: ["phg-gcc-entra"],
      ref: "“GCC Moderate fit”; “What the lab proved, and what it couldn't”",
    },
    {
      part: "What", title: "One access request, one release manifest",
      body: [
        { table: { head: ["Component", "Version", "Where the hash comes from"], w: [3.6, 1.5, 7.05], rows: [
          ["Gitea", "28.4.0", "The .sha256 file Gitea publishes with the release"],
          ["Git for Windows", "2.56.1", "The release notes"],
          ["IIS URL Rewrite", "2.1", "No published hash: recorded after a valid Microsoft Authenticode signature"],
          ["IIS Application Request Routing", "3.0", "As URL Rewrite; the signer is checked too"],
        ] }, pt: 12.5 },
        { callout: "eleven items from five teams, from the server and the gMSA to the Arc service principal and the backup storage, submitted once with the change record.", label: "The access request: ", color: "teal" },
      ],
      sources: "Sources: Guide, “Prerequisites: the access request” and “The release manifest”; Gitea and Git for Windows releases; IIS.net; Learn, Get-AuthenticodeSignature.",
      say: `Two lists come before any build. The access request collects everything the build needs from other teams, eleven items from five teams, so it goes in once, with the change record. And the release manifest pins every binary to a U R L and a SHA two fifty-six. Gitea publishes a hash file with each release, and Git for Windows publishes its hashes in the release notes. Microsoft publishes none for U R L Rewrite and A R R, so the manifest records the hash of a download whose Authenticode signature was valid, and the build checks the signer too. The manifest is the upgrade's change record: a new version means a new manifest, reviewed like any other change.`,
      detail: `Access request (owner: infrastructure lead): 1 the VM or server and a computer object in the host's own OU; 2 the gMSA gmsa-fmpgitea through SailPoint, created by the pipeline; 3 a TLS certificate for git.fmp.corp.contoso.com from the enterprise CA, RSA 4096; 4 the runtime egress allowlist and proxy (before M-001); 5 the PostgreSQL database (full production only); 6 a read-only LDAP bind account and LDAPS; 7 an Entra app registration, groups claim and a Conditional Access policy requiring MFA; 8 the upstream URL and the stewards, contributors and readers groups; 9 the signed hook bodies; 10 an Arc onboarding service principal on rg-fmp-governance; 11 the storage account stfmpgovernance for backup. Release manifest (examples/platform-host/manifest/release-manifest.json): Gitea 28.4.0 (released November 15, 2026; hash from the published .sha256 file); Git for Windows 2.56.1 (November 10, 2026; release notes); IIS URL Rewrite 2.1 and ARR 3.0 (no published hash; recorded from the lab's download after a valid Microsoft Authenticode signature). Get-FileHash prints the hash; Get-AuthenticodeSignature prints Valid and the signer. An agency with an internal artifact mirror substitutes its own URLs and keeps the hashes.`,
      cite: ["phg-gitea-release", "phg-git-release", "phg-urlrewrite", "phg-arr", "phg-authenticode"],
      ref: "“Prerequisites: the access request”; “The release manifest”",
    },
    {
      part: "Who", title: "Who does what: the RACI",
      body: [
        { table: { head: ["Activity", "Infra lead", "Identity lead", "Steward", "Proxy/FW", "ISSO"], w: [3.9, 1.65, 1.65, 1.65, 1.65, 1.65], rows: [
          ["Access request and manifest", "A, R", "C", "C", "C", "I"],
          ["M-001, M-002: server, IIS, Gitea", "A, R", "R (gMSA)", "C", "C (egress)", "I"],
          ["M-003, M-004: sign-in", "C", "A, R", "C", "I", "I"],
          ["M-005, M-006: organization, hooks", "C", "I", "A, R", "C (mirror)", "I"],
          ["M-007: Azure Arc", "A, R", "I", "I", "C (Arc)", "I"],
          ["Backup and restore test", "A, R", "I", "I", "I", "C"],
          ["Daily interface check and evidence", "R", "I", "I", "I", "A"],
        ] }, pt: 11.5 },
      ],
      sources: "Sources: Guide, “RACI”; Orientation & Program, Ch 08 (the owners).",
      say: `Who does what? The owners are the ones Orientation and Program sets for the milestones. The infrastructure lead is accountable for the access request, the manifest, the server, I I S and Gitea, Azure Arc, and the backup and restore test. The identity lead supplies the managed service account and owns directory and Entra sign-in. The program steward owns the organization, the mirror, the hooks and the webhooks. The proxy and firewall team is consulted on every egress path. And for the daily interface check, the infrastructure lead runs it, but the security officer is accountable for its evidence.`,
      detail: `RACI (R does it; A accountable; C consulted; I informed), owners from Orientation & Program, Chapter 08. Access request and manifest: infrastructure lead A, R; identity C; steward C; proxy and firewall C; ISSO I. M-001 server, gMSA, folders, firewall: infrastructure A, R; identity R (gMSA); steward I; proxy and firewall C (egress); ISSO I. M-002 IIS, Gitea, reverse proxy: infrastructure A, R; identity I; steward C. M-003, M-004 directory and Entra sign-in: identity A, R; infrastructure C; steward C. M-005, M-006 organization, mirror, hooks, webhooks: steward A, R; infrastructure C; proxy and firewall C (mirror egress). M-007 Azure Arc: infrastructure A, R; proxy and firewall C (Arc endpoints). Backup and restore test: infrastructure A, R; ISSO C. Daily interface check and evidence: infrastructure R; ISSO A.`,
      cite: [],
      ref: "“RACI”",
    },
    {
      part: "How", title: "Step 1 (M-001): the server, folders and firewall",
      body: [
        { steps: [
          { title: "Join and harden", text: "Add-Computer into the host's own OU; the agency's Windows Server 2025 baseline; current updates" },
          { title: "The gMSA", text: "the pipeline creates it; the host runs Install-ADServiceAccount and Test-ADServiceAccount, which prints True" },
          { title: "Folders", text: "inheritance off; Administrators and SYSTEM full control; the gMSA Modify; no broad principal can write" },
          { title: "TLS and firewall", text: "TLS 1.0 and 1.1 Enabled = 0, made explicit; 443 and 2222 published; WinRM 5986 to the admin subnet only" },
          { title: "Proxy", text: "HTTPS_PROXY and NO_PROXY at machine scope; the Arc agent gets its own setting" },
        ] },
        { callout: "Orientation & Program's gate; the check's PH-02, PH-03 and PH-08 pass once Step 2 puts Gitea and IIS on top.", label: "Validate: ", color: "teal" },
      ],
      sources: "Sources: Guide, Step 1; Learn, hardware requirements; Add-Computer; RSAT; gMSA; TLS registry settings; SetEnvironmentVariable; Arc agent proxy.",
      say: `Now the steps, one per milestone. Step 1 provisions and hardens the server. It joins the domain in its own O U and takes the agency's baseline. The pipeline creates the group managed service account; the host only installs and tests it, and the test prints true. The folders turn inheritance off, give administrators and system full control and the service account modify, and give no broad group write. T L S one point zero and one point one are already off in Windows Server 2025; the guide sets them off explicitly, so the check and an assessor can see it. The firewall publishes four four three and two two two two, and remote management only to the admin subnet.`,
      detail: `Step 1 (owner: infrastructure lead). Provision at Orientation & Program's size; Windows Server 2025 needs a 1.4 GHz 64-bit processor with SSE4.2 and POPCNT, 2 GB of RAM and 32 GB of disk at minimum. Add-Computer -DomainName corp.contoso.com -OUPath 'OU=PlatformHost,OU=Tier0,...' -NewName FMP-GIT01. The hardening baseline by Group Policy sets the audit categories the Azure Monitor Agent forwards later. The gMSA: Get-WindowsFeature -Name RSAT-AD*; Install-WindowsFeature RSAT-AD-Tools; Install-ADServiceAccount; Test-ADServiceAccount prints True (not run in the lab: no domain). Folders D:\\Gitea, D:\\GitRepos, E:\\Backups\\Staging: icacls /inheritance:r; Administrators and SYSTEM F; CORP\\gmsa-fmpgitea$ M. TLS 1.0 and 1.1 Server Enabled = 0 under SCHANNEL\\Protocols. Firewall rules in group 'Platform host': 443 and 2222 from Intranet; 5986 from 10.1.20.0/24; every profile on, inbound blocked by default. Proxy: HTTPS_PROXY and NO_PROXY at machine scope; the Arc agent's own proxy.url, which Learn prefers. The lab ran items 5 to 7 in their lab form and also stopped and disabled OpenSSH Server, so nothing answers on 22.`,
      cite: ["phg-hw", "phg-addcomputer", "phg-rsat", "phg-gmsa", "phg-tls", "phg-envvar", "phg-arc-proxy"],
      ref: "“Step 1 (M-001): Provision and harden the server”",
    },
    {
      part: "How", title: "Step 2 (M-002): IIS, Gitea and the reverse proxy",
      body: [
        { cols: [[{ bullets: [
          "IIS with the **WebSocket Protocol**; URL Rewrite, then ARR, from the manifest",
          "Gitea's **app.ini**: HTTP_ADDR 127.0.0.1, port 3000; SSH on 2222; sign-in required; Git hooks off; **Actions off**",
          "Registered with **sc.exe**, delayed start, under the gMSA",
          "Gitea doesn't check RUN_USER on Windows: **PH-07** does",
        ], label: "Gitea", color: "navy", pt: 12.5 }], [{ bullets: [
          "Default Web Site **stopped**: nothing on 80",
          "**One** catch-all, stop-processing rule to loopback",
          "ARR on, **host rewrite off**; HSTS; hourly W3C log",
          "A refused unsigned push shows \"Internal Server Error\": **read Gitea's log**",
        ], label: "The front door", color: "teal", pt: 12.5 }]] },
      ],
      sources: "Sources: Guide, Step 2; Learn, server roles, WebSocket, sc.exe config, HSTS, logFile; Gitea, reverse proxies, Windows service, CLI, config cheat sheet, source.",
      say: `Step 2 builds the service. I I S goes on with the WebSocket protocol, which Gitea's documentation says A R R needs to proxy its live updates. Then U R L Rewrite and A R R, from the manifest. Gitea's settings bind it to loopback, require sign-in, turn off browser-edited hooks, and turn off Actions, which Gitea turns on by default. The service is registered with s c dot exe under the managed service account. On the front door, the default site is stopped, so nothing answers on port eighty. One rewrite rule sends everything to loopback, and A R R's host rewrite is off, or redirects send browsers to loopback. One surprise from the lab: a refused unsigned push reaches the client as an internal server error. Gitea's own log says why.`,
      detail: `Install-WindowsFeature Web-Server, Web-WebSockets, Web-Http-Logging, Web-Filtering, Web-Scripting-Tools (Web-Mgmt-Console only on Desktop Experience). URL Rewrite, then ARR (ARR needs URL Rewrite first); Git for Windows so git.exe is on the PATH. app.ini (Appendix B, A.2): HTTP_ADDR = 127.0.0.1, HTTP_PORT = 3000, START_SSH_SERVER on 2222, DISABLE_REGISTRATION, REQUIRE_SIGNIN_VIEW, INSTALL_LOCK, DISABLE_GIT_HOOKS = true, [actions] ENABLED = false (Gitea's default is true), RUN_USER = gmsa-fmpgitea$; PostgreSQL in full production or DB_TYPE = sqlite3 with an absolute PATH. gitea migrate; sc.exe create, delayed-auto, obj= the gMSA with an empty password (not on Learn; not testable in the lab, which ran Local System). Gitea ignores the RUN_USER check on Windows, so only PH-07 notices a mismatch. Front door: stop the Default Web Site and turn off its auto-start; FMPReverseProxy on 443 with SNI; one stop-processing rule to http://127.0.0.1:3000{UNENCODED_URL}, useOriginalURLEncoding="false"; proxy enabled, reverseRewriteHostInResponseHeaders false; HSTS max-age 31536000; hourly W3C log with Host, BytesSent and BytesRecv added. Validate: clone, push and pull over HTTPS; the lab's direct push to protected main was refused as "Internal Server Error (no message for end users)" and Gitea's log named the unverified commit.`,
      cite: ["phg-features", "phg-gitea-proxy", "phg-gitea-cli", "phg-gitea-winsvc", "phg-sc", "phg-gitea-runuser", "phg-gitea-actions", "phg-hsts", "phg-logfile"],
      ref: "“Step 2 (M-002): IIS, Gitea and the reverse proxy”",
    },
    {
      part: "How", title: "Steps 3 and 4: directory and Entra sign-in",
      body: [
        { cols: [[{ bullets: [
          "A **read-only bind account**, kept under the managed service account standard",
          "**gitea admin auth add-ldap**, LDAPS on 636, stewards as administrators, disabled accounts left out",
          "Run once, from the signed runbook: the password is in the **process arguments**",
        ], label: "Step 3 (M-003): LDAPS", color: "navy", pt: 13 }], [{ bullets: [
          "Single-tenant app; groups claim **ApplicationGroup** only",
          "**Assignment required** on the service principal; the secret straight to the secret store",
          "Conditional Access: Learn's **require MFA** policy, narrowed to this app",
        ], label: "Step 4 (M-004): Entra ID", color: "teal", pt: 13 }]] },
        { callout: "both are written from Learn and Gitea's documentation and weren't run in the lab: no domain, no tenant.", label: "Not run in the lab: ", color: "amber", icon: "FaTriangleExclamation" },
      ],
      sources: "Sources: Guide, Steps 3–4; Gitea, CLI; Learn, application resource, New-MgApplication, app manifest, addPassword, servicePrincipal, require MFA.",
      say: `Steps 3 and 4 are the two sign-in sources, and the lab can run neither. Step 3 registers Active Directory over L D A P S with Gitea's command line. Its bind account is read-only and stays under the managed service account standard. Because the bind password appears in process arguments, the command runs once, from the signed runbook. Step 4 registers an Entra application, single-tenant, sending only the groups assigned to the application, which Microsoft recommends for large organizations. Assignment is required, so only those groups can sign in, and the secret goes straight to the secret store. A Conditional Access policy, Microsoft Learn's require M F A policy narrowed to this application, adds the second factor.`,
      detail: `Step 3 (owner: identity lead; not run in the lab). Bind account: read-only, can search the governed Users OU only; Gitea binds with a DN and password, so it stays a user account under the managed service account standard's rules for accounts that can't be converted (WD-159). gitea admin auth add-ldap, LDAPS on 636, the stewards group as the admin filter, a user filter that leaves out disabled directory accounts, --synchronize-users (Appendix B, B.1); no REST endpoint for authentication sources. gitea admin auth list shows what was registered. Validate: an administrator, a contributor and a read-only account each sign in. Step 4 (owner: identity lead; not run in the lab). New-MgApplication -SignInAudience AzureADMyOrg, redirect URI .../user/oauth2/EntraID/callback, -GroupMembershipClaims ApplicationGroup; New-MgServicePrincipal -AppRoleAssignmentRequired; Add-MgApplicationPassword, 180 days, returned once, to Set-Secret. gitea admin auth add-oauth keyed by group object IDs (Appendix B, B.2's four cautions). Conditional Access: Learn's "Require MFA for all users" with target resources narrowed to this application. Validate: Entra sign-in works, the MFA prompt appears, an existing directory account links.`,
      cite: ["phg-gitea-cli", "phg-newmgapp", "phg-manifest", "phg-addpassword", "phg-ca"],
      ref: "“Step 3 (M-003)”; “Step 4 (M-004)”",
    },
    {
      part: "How", title: "Steps 5 to 7: organization, governance, Arc",
      body: [
        { steps: [
          { title: "Step 5 (M-005)", text: "organization fmp; Stewards, Contributors, Readers; a private pull mirror of the upstream: a quarantine copy, never canon" },
          { title: "Step 6 (M-006)", text: "main protected: no direct push, signed commits, one approval, code owners; hook bodies signed; Git hooks stay off in the browser" },
          { title: "Webhooks", text: "each with a secret, to listed receivers only; receivers check X-Gitea-Signature; ALLOWED_HOST_LIST" },
          { title: "Step 7 (M-007)", text: "azcmagent connect to commercial Azure with the onboarding service principal and the tags; machine configuration; may finish in Phase 1" },
        ] },
        { callout: "CODEOWNERS lines are Go regular expressions, not globs; written as globs, owners are never asked.", label: "Danger: ", color: "red", icon: "FaTriangleExclamation" },
      ],
      sources: "Sources: Guide, Steps 5–7; Gitea, webhooks, code owners; Learn, Arc service principal onboarding, azcmagent connect, Arc agent proxy.",
      say: `Steps 5 to 7. Step 5 creates the organization, three teams, and a pull mirror of the upstream repository. The mirror is a quarantine copy: its syncs skip the receive hooks, so canon moves only by a reviewed push or pull request. Step 6 protects main: no direct push, signed commits, one approval, and the code owners' approval. One caution from Gitea's documentation: code owner lines are regular expressions, not globs. Webhooks go only to listed receivers, each with a secret, and a receiver checks the signature before it acts; the kit has that check. Step 7 onboards the host to Azure Arc in commercial Azure, with the tags from Devices and Endpoints. That milestone may finish in Phase 1.`,
      detail: `Step 5 (owner: program steward): through Gitea's REST API with a write:organization and write:repository token: POST /orgs (fmp, private); teams Stewards (admin), Contributors (write), Readers (read); POST /repos/migrate with mirror = true, mirror_interval 15m, private. The mirror is a quarantine copy (Appendix B, F.1). PH-10 watches its last sync against 24 hours. Step 6 (owner: program steward): POST branch_protections rule_name main, enable_push false, require_signed_commits true, required_approvals 1; .gitea/CODEOWNERS through a pull request, then block_on_codeowner_reviews; Gitea reads the first of CODEOWNERS, docs/CODEOWNERS, .gitea/CODEOWNERS, each line a Go regular expression. Hook bodies signed and deployed by the signed build only for rules Gitea can't express; DISABLE_GIT_HOOKS stays true. Webhooks with a secret; X-Gitea-Signature is the hex HMAC-SHA256 of the raw body; the kit's Test-PhWebhookSignature checks it; [webhook] ALLOWED_HOST_LIST. Step 7 (owner: infrastructure lead; not run in the lab): azcmagent connect with the service principal, --cloud AzureCloud, rg-fmp-governance, Devices & Endpoints Ch 09's tags; azcmagent config set proxy.url; the gMSA added to Hybrid agent extension applications; machine configuration and the Azure Monitor Agent's data collection rules. M-007 may finish in Phase 1, by G1.`,
      cite: ["phg-webhooks", "phg-codeowners", "phg-arc-connect", "phg-arc-proxy"],
      ref: "“Step 5 (M-005)”; “Step 6 (M-006)”; “Step 7 (M-007)”",
    },
    {
      part: "How", title: "Backup, cold restore, and a runner server",
      body: [
        { cols: [[{ bullets: [
          "Nightly task under the gMSA: **stop Gitea**, gitea dump, start it, ship it; 30 days",
          "**No restore command**: Gitea documents the steps by hand",
          "Restore to the standby **yearly and after each upgrade**, timed against 4 hours",
          "A hot standby only after a **recorded decision**: never two writers",
        ], label: "Backup and restore (WD-178)", color: "navy", pt: 12.5 }], [{ bullets: [
          "The host runs **no build jobs**: Actions off, no runner",
          "A runner gets **its own server** and its own gMSA",
          "Pinned in the manifest; registered for the organization only",
          "**Reset** the registration token once the runner is registered",
        ], label: "Build pipelines (WD-186)", color: "teal", pt: 12.5 }]] },
      ],
      sources: "Sources: Guide, “The nightly backup and the cold restore,” “The optional hot standby,” “Build pipelines”; Gitea, backup and restore, runner, registration; WinSW.",
      say: `Recovery next. Every night a task under the managed service account stops Gitea, runs Gitea's dump command, starts it again, and ships the archive. Gitea's documentation says to stop the service for the backup, and it has no restore command, so the guide gives the restore steps by hand. A restore that hasn't been tried isn't a recovery time: restore to the standby at least once a year and after each upgrade, and time it against four hours. A hot standby needs a recorded decision first, because two writers would split the authoritative record. And builds never run on the host. Where a repository needs pipelines, Gitea's runner gets its own server and its own service account, and its registration token is reset once it's registered.`,
      detail: `Backup (owner: infrastructure lead; database team for PostgreSQL): a scheduled task under the gMSA stops Gitea, runs gitea dump (repositories, data folder, configuration and a database dump in one archive), starts Gitea and ships the archive to Blob (full production) or local and SMB targets (single host), 30-day retention (Appendix B, C.4). The lab ran it once: gitea-dump-20261126T055238Z.zip, 21,723 KB. Restore: unzip on the standby or a host rebuilt from Steps 1 and 2; put app.ini, data, log and repositories back; give the gMSA ownership back; import gitea-db.sql or put the SQLite file back; start Gitea; gitea admin regenerate hooks; gitea doctor check. Test it at least yearly and after each Gitea upgrade; time it against 4 hours; keep the record with the check's evidence. Validate: PH-11 finds the newest dump inside the recovery point. Hot standby (WD-178): witness-gated failover, only one node accepts commits; active-active isn't allowed (Governance, Drift & Evidence, Ch 03). Runner server (WD-186; not run in the lab): Windows Server 2025 in the runner OU under its own gMSA (example gmsa-fmprunner$), never gmsa-fmpgitea$; gitea-runner 6.1.0 and WinSW pinned; register with an organization token, labels windows-2025:host; jobs run as the runner's user without isolation, so trusted repositories only; reset the token after registering; [actions] ENABLED only on a service whose interface list names the runner.`,
      cite: ["phg-gitea-backup", "phg-gitea-runner", "phg-gitea-runner-reg", "phg-winsw"],
      ref: "“The nightly backup and the cold restore”; “The optional hot standby”; “Build pipelines: a runner server, not the host”",
    },
    {
      part: "How", title: "Step 8: the interface check",
      body: [
        { table: { head: ["Check", "Compares", "Check", "Compares"], w: [1.15, 4.9, 1.15, 4.95], rows: [
          ["PH-01", "Listeners: loopback 3000 and 2222; nothing on 80 or 22", "PH-07", "The service's account; RUN_USER agrees"],
          ["PH-02", "Firewall profiles, default block, two allow rules", "PH-08", "No broad principal can write the data"],
          ["PH-03", "Certificate key, expiry, name; TLS 1.0 and 1.1 off", "PH-09", "gitea.exe is the pinned binary"],
          ["PH-04", "One rule to loopback; no host rewrite; HSTS", "PH-10", "Anonymous refused; webhooks; mirror; admins"],
          ["PH-05", "Hourly W3C log with the needed fields", "PH-11", "Newest backup inside the recovery point"],
          ["PH-06", "app.ini as approved; secrets never read", "PH-12", "Azure Arc agent connected"],
        ] }, pt: 11.5 },
        { callout: "Windows snapshot in PowerShell 5.1 as an administrator; Gitea snapshot in 7.6 with a read-only token; the check reads only the snapshots and exits 1 on a finding.", label: "Read-only: ", color: "teal" },
      ],
      sources: "Sources: Guide, Step 8; Cloud Boundary & Landing Zone, App B, D.4 (the conformance adapter); the platform host kit.",
      say: `Step 8 is the check. It's the conformance adapter Appendix B describes, built in part: it reads the host, never changes it, and reports anything off the list as a finding. Twelve checks: the listeners, the firewall, T L S, the reverse proxy, the log, Gitea's settings, the service's account, the folder permissions, the pinned binary, Gitea's A P I, the newest backup, and the Arc agent. Two snapshots feed it. The Windows one runs in PowerShell five point one, as an administrator, because I I S keeps its configuration where only administrators can read it. The Gitea one runs in PowerShell seven point six with a read-only token. The check itself reads only the snapshots, and exits with one on any finding. In the lab, starting the default web site on port eighty made the first check fail.`,
      detail: `The check (owner: infrastructure lead runs it; the ISSO keeps the evidence): Appendix B, D.4's conformance adapter, built in part; it covers service health and the TLS inventory; the repository inventory and IIS access summaries are still designs. PH-01 A.1, A.2; PH-02 inbound posture; PH-03 A.1; PH-04 A.1; PH-05 D.5, C.3; PH-06 A.2, A.3, A.5; PH-07 B.4, E.2; PH-08 E.4; PH-09 F.3; PH-10 A.3, A.4, D.2, F.1; PH-11 C.4; PH-12 C.1. Fill the settings file from settings.template.json at work (the kit's copilot-prompts.md). Get-PhWindowsSnapshot.ps1 in Windows PowerShell 5.1 as a member of local Administrators; Get-PhGiteaSnapshot.ps1 in PowerShell 7.6 with a read:admin,read:repository token from the secret store, every call a GET through IIS. Test-PhInterfaces.ps1 runs in either shell. Lab: 11 pass, 0 findings, 1 not checked (PH-12, Arc not required by the lab settings), the same in both shells; with the Default Web Site started, PH-01 "something listens on port 80", exit 1.`,
      cite: ["phg-pslife"],
      ref: "“Step 8: The interface check, and its evidence,” items 1–5",
    },
    {
      part: "How", title: "Evidence, requirements, dangers, the unverified",
      body: [
        { table: { head: ["Danger", "The guard"], w: [5.0, 7.15], rows: [
          ["Gitea bound to every address", "HTTP_ADDR = 127.0.0.1; PH-01"],
          ["The mirror taken as canon", "A quarantine copy; canon moves only by a reviewed push"],
          ["A backup taken while Gitea runs", "Stop the service for the dump; test the restore"],
          ["An unpinned binary", "The manifest's hashes and signers; PH-09"],
          ["A second writer", "Witness-gated failover only, after a recorded decision"],
        ] }, pt: 11.5 },
        { callout: "the gMSA as service and task principal, Steps 3, 4 and 7, PostgreSQL, a non-administrator reading IIS's configuration, the restore time.", label: "Not yet verified: ", color: "amber", icon: "FaTriangleExclamation" },
      ],
      sources: "Sources: Guide, Step 8 items 6–7, “Federal requirements and KSIs,” “Dangers,” “What couldn't be verified.” KSIs: FedRAMP 20x indicators for providers.",
      say: `Last, the evidence. The check runs daily under the managed service account, and each run is recorded with its controls and K S I's, every file's hash, and the hash of the record before it, so a changed or missing run breaks the chain. Those records support configuration, access, contingency and monitoring controls; the assessor decides whether a control is satisfied. The biggest dangers: Gitea bound to every address, the mirror taken as canon, a backup taken while Gitea runs, an unpinned binary, and a second writer. And some things the lab couldn't verify: the managed service account as the service and task account, the sign-in and Arc steps, PostgreSQL, the check's read access without administrator rights, and the restore time. The learning path takes it from here.`,
      detail: `Step 8, item 6: schedule the check daily under the Gitea gMSA, with Read on %windir%\\System32\\inetsrv\\config granted by the change record (Appendix B, E.3); a principal with the gMSA and the Password logon type is common practice, not on Learn; the wrapper Invoke-PhDailyCheck.ps1 isn't in the kit yet. Item 7: each record lists the checks, their SP 800-53 Rev 5 controls and KSIs, every file's SHA-256 and the hash of the record before it; Test-PhEvidence verifies the folder. Requirements (the guide's table): SC-7, SC-7(5), CM-7 (KSI-CNA-MAT, KSI-CNA-RNT); SC-8, SC-12 (KSI-SVC-SIN, KSI-SVC-ASM); CM-6, AC-3 (KSI-SVC-ACM, KSI-IAM-ELP); AU-2, AU-12 (KSI-MLA-LET); AC-6, IA-5 (KSI-IAM-ELP, KSI-IAM-SNU); CM-2, SI-7 (KSI-SVC-ACM, KSI-SVC-VRI); CA-7, SI-4; CP-9, CP-10 (KSI-RPL-ABO); CM-8 (KSI-PIY-GIV, KSI-MLA-EVC); AU-9 (KSI-MLA-OSM). The records support these controls; the assessor decides; KSIs are FedRAMP 20x indicators for cloud service providers that the agency lines its evidence up with. Dangers also include: ARR rewriting the host; the proxy decoding the URL; browser-edited hooks; RUN_USER and the service account disagreeing; the bind password in process arguments; groups overage; a webhook to an unlisted receiver; an unsigned commit refused with a server error; a self-signed certificate in production; Actions left on; a runner on the host; a registration token left valid; CODEOWNERS written as globs. What couldn't be verified: the gMSA as Gitea's service account and the task principal; RSAT-AD-PowerShell as a feature name; ARR's configuration attribute names; useOriginalURLEncoding; a non-administrator reading IIS's configuration; Steps 3, 4 and 7 and PostgreSQL; Gitea's extra loopback listener; azcmagent's JSON field names; the runner under a gMSA; the restore time.`,
      cite: ["phg-gmsa", "phg-schtask"],
      ref: "“Step 8,” items 6–7; “Federal requirements and KSIs, by step”; “Dangers”; “What couldn't be verified”",
    },
  ],
});
