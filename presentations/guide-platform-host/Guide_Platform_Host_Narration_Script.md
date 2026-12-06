# Companion guide: The Platform Host — The Platform Host — narration script (practice copy)

## Slide 1 — The platform host, built and proved

Welcome. This is the narrated briefing for a companion guide in the Federal Modernization Workbook: The Platform Host. One thing first: the guide has been reviewed and approved. The platform host is the program's one governed server: Gitea behind I I S on Windows Server 2025, holding the authoritative repository. The guide is the PowerShell-first runbook that The Transformation Arc calls for: one step per build milestone, the backup and restore, and a read-only check that keeps proving the host talks only to what it should. Its facts come from Microsoft Learn and Gitea's own documentation, read in late November 2026, and the steps a disposable lab could prove were run on Windows Server 2025. We'll go in four parts: why, what, who, and how.

## Slide 2 — A host built from a list, and checked against it

Why a guide for one server? Because of how repository servers usually go: built once by hand, then left, the configuration known only to whoever built it, and the interfaces found by an assessor rather than listed by the owner. The Transformation Arc says the program keeps its source of truth on one governed server, and that its build belongs in a PowerShell-first runbook. Cloud Boundary and Landing Zone, in its Appendix B, lists every conversation the host may have, and says the list is closed: anything off it is a finding. This guide puts those together. Manifest first, then the milestones, then a daily check against the list, recorded as evidence.

## Slide 3 — The host at a glance

Here is the host at a glance. One Windows Server 2025 machine, domain-joined in its own O U. I I S answers on four four three, with one rewrite rule to Gitea on loopback, port three thousand; Gitea runs its own S S H server on two two two two. The service runs as a group managed service account. The database is PostgreSQL in full production, or SQLite on a single host. People sign in through Active Directory over L D A P S, or Entra I D over OpenID Connect. Azure Arc and its monitoring run in commercial Azure, as a documented exception. And recovery is a cold standby: a twenty-four-hour recovery point and a four-hour recovery time.

## Slide 4 — GCC Moderate fit, and what the lab proved

Where does it sit in G C C Moderate? The host is on premises, inside the agency's own boundary, so it isn't a cloud service with a G C C listing. Two planes reach Microsoft's clouds. Entra sign-in uses the tenant the G C C Moderate subscription pairs with, which Microsoft Learn says runs in Azure public. Azure Arc, Azure Monitor and Blob storage run in commercial Azure, recorded as a documented exception with a risk acceptance. What did the lab prove? It builds the single-host profile from the pinned manifest on a fresh Windows Server 2025 runner, runs the check in both PowerShell editions, pushes through I I S, and opens a second listener on purpose to show the check finding it. With no domain and no tenant, the sign-in, Arc and managed service account steps aren't run.

## Slide 5 — One access request, one release manifest

Two lists come before any build. The access request collects everything the build needs from other teams, eleven items from five teams, so it goes in once, with the change record. And the release manifest pins every binary to a U R L and a SHA two fifty-six. Gitea publishes a hash file with each release, and Git for Windows publishes its hashes in the release notes. Microsoft publishes none for U R L Rewrite and A R R, so the manifest records the hash of a download whose Authenticode signature was valid, and the build checks the signer too. The manifest is the upgrade's change record: a new version means a new manifest, reviewed like any other change.

## Slide 6 — Who does what: the RACI

Who does what? The owners are the ones Orientation and Program sets for the milestones. The infrastructure lead is accountable for the access request, the manifest, the server, I I S and Gitea, Azure Arc, and the backup and restore test. The identity lead supplies the managed service account and owns directory and Entra sign-in. The program steward owns the organization, the mirror, the hooks and the webhooks. The proxy and firewall team is consulted on every egress path. And for the daily interface check, the infrastructure lead runs it, but the security officer is accountable for its evidence.

## Slide 7 — Step 1 (M-001): the server, folders and firewall

Now the steps, one per milestone. Step 1 provisions and hardens the server. It joins the domain in its own O U and takes the agency's baseline. The pipeline creates the group managed service account; the host only installs and tests it, and the test prints true. The folders turn inheritance off, give administrators and system full control and the service account modify, and give no broad group write. T L S one point zero and one point one are already off in Windows Server 2025; the guide sets them off explicitly, so the check and an assessor can see it. The firewall publishes four four three and two two two two, and remote management only to the admin subnet.

## Slide 8 — Step 2 (M-002): IIS, Gitea and the reverse proxy

Step 2 builds the service. I I S goes on with the WebSocket protocol, which Gitea's documentation says A R R needs to proxy its live updates. Then U R L Rewrite and A R R, from the manifest. Gitea's settings bind it to loopback, require sign-in, turn off browser-edited hooks, and turn off Actions, which Gitea turns on by default. The service is registered with s c dot exe under the managed service account. On the front door, the default site is stopped, so nothing answers on port eighty. One rewrite rule sends everything to loopback, and A R R's host rewrite is off, or redirects send browsers to loopback. One surprise from the lab: a refused unsigned push reaches the client as an internal server error. Gitea's own log says why.

## Slide 9 — Steps 3 and 4: directory and Entra sign-in

Steps 3 and 4 are the two sign-in sources, and the lab can run neither. Step 3 registers Active Directory over L D A P S with Gitea's command line. Its bind account is read-only and stays under the managed service account standard. Because the bind password appears in process arguments, the command runs once, from the signed runbook. Step 4 registers an Entra application, single-tenant, sending only the groups assigned to the application, which Microsoft recommends for large organizations. Assignment is required, so only those groups can sign in, and the secret goes straight to the secret store. A Conditional Access policy, Microsoft Learn's require M F A policy narrowed to this application, adds the second factor.

## Slide 10 — Steps 5 to 7: organization, governance, Arc

Steps 5 to 7. Step 5 creates the organization, three teams, and a pull mirror of the upstream repository. The mirror is a quarantine copy: its syncs skip the receive hooks, so canon moves only by a reviewed push or pull request. Step 6 protects main: no direct push, signed commits, one approval, and the code owners' approval. One caution from Gitea's documentation: code owner lines are regular expressions, not globs. Webhooks go only to listed receivers, each with a secret, and a receiver checks the signature before it acts; the kit has that check. Step 7 onboards the host to Azure Arc in commercial Azure, with the tags from Devices and Endpoints. That milestone may finish in Phase 1.

## Slide 11 — Backup, cold restore, and a runner server

Recovery next. Every night a task under the managed service account stops Gitea, runs Gitea's dump command, starts it again, and ships the archive. Gitea's documentation says to stop the service for the backup, and it has no restore command, so the guide gives the restore steps by hand. A restore that hasn't been tried isn't a recovery time: restore to the standby at least once a year and after each upgrade, and time it against four hours. A hot standby needs a recorded decision first, because two writers would split the authoritative record. And builds never run on the host. Where a repository needs pipelines, Gitea's runner gets its own server and its own service account, and its registration token is reset once it's registered.

## Slide 12 — Step 8: the interface check

Step 8 is the check. It's the conformance adapter Appendix B describes, built in part: it reads the host, never changes it, and reports anything off the list as a finding. Twelve checks: the listeners, the firewall, T L S, the reverse proxy, the log, Gitea's settings, the service's account, the folder permissions, the pinned binary, Gitea's A P I, the newest backup, and the Arc agent. Two snapshots feed it. The Windows one runs in PowerShell five point one, as an administrator, because I I S keeps its configuration where only administrators can read it. The Gitea one runs in PowerShell seven point six with a read-only token. The check itself reads only the snapshots, and exits with one on any finding. In the lab, starting the default web site on port eighty made the first check fail.

## Slide 13 — Evidence, requirements, dangers, the unverified

Last, the evidence. The check runs daily under the managed service account, and each run is recorded with its controls and K S I's, every file's hash, and the hash of the record before it, so a changed or missing run breaks the chain. Those records support configuration, access, contingency and monitoring controls; the assessor decides whether a control is satisfied. The biggest dangers: Gitea bound to every address, the mirror taken as canon, a backup taken while Gitea runs, an unpinned binary, and a second writer. And some things the lab couldn't verify: the managed service account as the service and task account, the sign-in and Arc steps, PostgreSQL, the check's read access without administrator rights, and the restore time. The learning path takes it from here.
