# Book 06 — Data Platform: SQL Server Identity, Technical Deep Dive — narration script (practice copy)

## Slide 1 — SQL Server Identity: Strategy and the DBA Runbooks

Welcome. This is the technical deep dive for Data Platform, the Federal Modernization Workbook's book on SQL Server identity. The book moves the SQL Server estate off Windows Authentication and onto Microsoft Entra ID, and this session is for the people who do that work: database administrators, the identity and server teams beside them, and the security staff who sign off. It comes in two parts. Part 1 is the strategy: why the inheritance has to end, how the estate is rationalized, the authentication decision, and how NTLM goes away. Part 2 walks the ten runbooks in the order a DBA runs them. One convention throughout: April 1, 2027 is the program's own NTLM backstop, not a Microsoft deadline, and I'll say which dates are external.

## Slide 2 — Module 1 — The inheritance and the estate

Module 1 is the inheritance and the estate: what Windows Authentication in SQL Server really is, the drivers that end it, and the inventory that decides which instances enter the migration at all. The book's whole order comes out of this module.

## Slide 3 — Windows Authentication, precisely

Start with what the engine actually does. SQL Server doesn't check the password for a Windows login. It trusts the Windows token, and Windows Authentication can't be switched off. Normally the client gets a Kerberos ticket for the instance's service principal name, and no password crosses the network. The table on the slide is the one to remember. When the SPN is right, remote connections use Kerberos. When it's missing, they quietly fall back to NTLM. When it's on the wrong account, they fail outright. That silent fallback is the most consequential fault in the inheritance, because nothing logs which protocol each connection used, and none of these paths gives Conditional Access anything to evaluate. None of this was a mistake. It was correct engineering for a domain-joined world that no longer exists.

## Slide 4 — Three drivers end it; four 2027 dates are real

Three drivers end the inheritance. The first is NTLM itself. Microsoft deprecated every version in June 2024, version 1 is already removed from current Windows, and network NTLM is next. So the program set its own backstop: on April 1, 2027, it blocks NTLM across the estate. The second driver is zero trust: Conditional Access only acts on an Entra token request, and a Kerberos or NTLM exchange never asks it. The third is the engine's own identity, which needs an Entra anchor, and on premises that comes through Azure Arc. The dates that are really due in 2027 are lifecycle dates for older Windows and SQL Server versions, and the slide lists them. Those versions become consolidation candidates.

## Slide 5 — Inventory, rationalize, then gate

Before any authentication work, the estate has to be counted, because a twenty-year estate doesn't know what it has. The instances that matter most are the ones nobody manages, so they're discovered, not pulled from a list, using three instruments that each catch what the others miss: a network sweep, the SPN trail, and Microsoft's assessment tooling. Then three lenses. Utilization finds the zombies, and retiring them is the fastest way to shrink the work. Version matters, because Entra logins need SQL Server 2022 or later. And dependencies, like linked servers and that quarterly cross-database query, most often overturn a naive plan. Each instance then gets one verdict: retain, consolidate or retire. That way, authentication is migrated once, in its final shape.

## Slide 6 — Module 2 — The audit, the principals and the decision

Module 2 is the audit, the principals and the decision: what the audit reads on every surviving instance, the three Arc-eligibility categories, the principal types that replace Windows and SQL logins, and the parallel run that makes the cutover safe.

## Slide 7 — What the authentication audit reads

The audit runs only on what the gate kept, and its deliverable is a compliance record for each instance, not a spreadsheet. It checks the authentication mode, both in the registry and on the running instance, because a mode change only takes effect after a restart. It classifies every login by type. One trap here: the type letters are the view's own values, and a query written against a type that doesn't exist returns zero rows and reports a clean instance. Active SQL logins are a critical finding, and an enabled SA with an old password is the top finding of all. Each run is compared with the last, and drift is a violation.

## Slide 8 — Arc eligibility: three categories, two layers

The audit's most important output is a category for every instance. Category 1 is ready now: Arc connected, the SQL extension deployed, Entra authentication on, and SQL Server 2022 or later. Category 2 is eligible but not yet enabled, and that's a server action, not a SQL Server change. Category 3 isn't eligible yet: older engines, and failover cluster instances on any version. They upgrade, or carry an exception with a sunset date, and an exception doesn't save them from the NTLM block. Then the book's most common misunderstanding. Layer 1 is the engine accepting Entra tokens, and a domain-joined Windows Server 2019 host can do that today. Layer 2 is administrators signing in to the server itself with Entra ID. That needs Windows Server 2025, and it's a separate program.

## Slide 9 — Three principal types replace Windows logins

This is where the engine stops accepting Kerberos and NTLM and starts accepting Entra-issued tokens. On SQL Server 2022 and later, you create a passwordless login from the external provider, and the engine maps the token to it. Two practical points: the instance's identity needs Graph read permission or login creation fails, and Entra connections are always encrypted, so clients must trust the certificate. There are three types. An Entra user login, where Conditional Access enforces MFA before the token is even issued, with no SQL-level bypass. An Entra group login, the familiar AD group pattern; with a dynamic group, people gain and lose access as their HR attributes change. And an application login, for a managed identity or service principal, replacing a SQL login and its stored password.

## Slide 10 — The parallel run and the five decisions

No Windows login is dropped until its Entra replacement is proven. The parallel run has three steps. Create the Entra login, after confirming the person or group really maps to it, which is the most labor-intensive part. Validate it with the real credential. Then disable the old login, don't drop it, and watch for thirty days. And watching means evidence, not silence: only auditing shows what's actually used. Because the old login is only disabled, a wrong mapping locks no one out. Around that pattern sit five decisions, on the slide: consolidation gates migration, the parallel run is required, SQL Authentication is eliminated, older and clustered instances get a path or a dated exception, and the per-instance record is how you prove it's done.

## Slide 11 — Module 3 — NTLM, applications and closure

Module 3 finishes the strategy: the four connection patterns that generate NTLM, the three phases that remove it, how applications upstream of the database are classified, and the closure condition, which has to hold at once and keep holding.

## Slide 12 — Four patterns that generate NTLM

NTLM is a protocol, not a setting, so no single switch removes it. You have to name every connection pattern that produces it, and the book finds four. The most common is a missing or wrong SPN: the client can't get a Kerberos ticket, so it falls back. Second, cross-site connections, where the client can't reach the right domain controller. Check with klist before you touch firewall rules. Third, linked-server passthrough, which is a double hop NTLM can't make, so each definition moves to a mapped login or an Entra or managed identity. Fourth, clients with no domain ticket, like an application on an unjoined host, which moves to a managed identity first. And NTLM version 1 found anywhere is a critical finding, not a migration item.

## Slide 13 — Discover, restrict, eliminate

The program removes NTLM in three phases, and it's worth knowing why the order matters. After the April 2027 block, any connection that needs NTLM fails in Windows itself, before the engine ever sees it. So every pattern has to be fixed before the last phase, not after. Phase A discovers, using the audit and the Windows logs to show what really happened. Phase B restricts, and here precision matters. The first setting blocks only the oldest versions, not NTLM as a whole, and the deny settings for version 2 have no exception list for the server role. Then comes the pattern work. Phase C blocks NTLM on every host, which is safe only after login migration is complete. The book leaves one decision open: whether the date holds for the older long tail.

## Slide 14 — Applications: four classes, two axes

The database is only half of the path. An application that moved user sign-in to Entra ID but still reaches SQL Server with a SQL login hasn't finished. Both legs, user to application and application to database, have to leave Active Directory. For the user leg, the program sorts applications into four classes in strict preference order. OpenID Connect is the destination; SAML is next; Application Proxy fronts an application that can't change; and Entra Domain Services is the last resort, which still uses NTLM and needs a dated exception. The database leg is a second axis, set by evidence: can the driver and the vendor support Entra, and is it a config change or a code change? Together they tell you what moves now and what gets scheduled or excepted.

## Slide 15 — Closure: five conditions, held continuously

A transformation that reaches its end state and stops watching will slide back, because any administrator with permission can switch an instance back to mixed mode. So closure is a posture, not a date. It holds when five conditions are true at once on every production instance: no usable Windows logins apart from a documented break-glass group, SQL Authentication eliminated, Entra authentication observed working and nothing else, the engine holding a cloud identity, and every human using MFA through Conditional Access. No single setting does this, which is why the book names the combined state the Entra-exclusive operational posture. And drift, like a new SQL login or an offline Arc agent, is a violation. The final months before April 2027 are for validation, not migration.

## Slide 16 — Module 4 — Runbooks R01–R05: inventory to Entra logins

Part 2 is the runbooks. Module 4 covers the first five, from prerequisites to login migration. One rule runs through all ten: anything that changes state plans first or writes a reviewable script, then goes through change control. The commands are illustrative, so run them in test first.

## Slide 17 — R01 — Prerequisites and the evidence model

Runbook R01 changes nothing in production. It sets up what the other nine assume. First, the toolchain: PowerShell 7.1 or later, a plain Python interpreter for computing integrity seals, and the program's modules, with live Azure and Graph calls behind an explicit opt-in switch. Second, the evidence model. Every function emits a sealed envelope with its records, counts and provenance, and the seal leaves out the timestamp, so identical inputs give an identical hash. That makes every artifact reproducible, and runs comparable over time. Third, the safety model: read-only functions run directly, and anything that changes state plans by default or only writes a script. Fourth, every function accepts captured snapshots, so you can test the whole chain without touching a live estate.

## Slide 18 — R02 — Estate discovery and the consolidation gate

Runbook R02 is count everything first, decide what survives second. The program's scripts find instances from their SPNs and a target list, but they miss anything without an SPN, like an Express instance an installer quietly dropped on an application server. So cast a wider net with the other discovery tools. The inventory function then merges every source, collapses duplicates, records which tool found each instance, and makes a first-pass call: long unused means retire, older engines consolidate, and newer ones are retained. Anything unclear lands in review, never silently in retain. One caution: usage statistics reset whenever the engine restarts, so read the start time beside them. Architects confirm or override each verdict, with the reason recorded. And warn security operations before network sweeps.

## Slide 19 — R03 — The authentication audit

Runbook R03 is the audit script itself. It changes nothing, so run it first and run it often. Watch one trap: an under-privileged audit account sees only part of the login list, with no error. So grant the narrowest read that sees every login, and check the count against a known instance. It runs in three passes, from discovery only up to the deep audit, and produces a readiness verdict per instance, flagging blockers like mixed mode, an enabled SA and orphaned logins. It doesn't spot failover cluster instances, so flag those from the cluster inventory. The slide notes two input defects to work around. And the script degrades rather than crashing. Keep every run under version control, because it's the raw input to monitoring in R09.

## Slide 20 — R04 — Arc deployment and the managed identity

Runbook R04 gives the host its cloud identity. Connecting a server to Arc creates a managed identity with no secret anyone has to manage, and without it there's no Entra login. The prerequisites carry the traps. In a GCC-Moderate tenant, the Arc resources live in a commercial subscription in the same tenant. And the engine contacts Entra ID directly, not through the agent's proxy, which is the one people miss: the agent shows Connected while Entra logins fail. Then four steps: enroll, validate the token, confirm the extension, and turn on Entra authentication, on a pilot first. Two program functions need correcting before you run them for real. And rollback has a catch: reconnecting creates a new identity, so permissions must be granted again.

## Slide 21 — R05 — Login migration and the parallel run

Runbook R05 adds the Entra login beside the Windows one, watches both for thirty days, and disables before it drops. Don't start until the instance is on SQL Server 2022 or later, connected to Arc, and the estate is consolidated. The one piece of real judgment is mapping each Windows login to an Entra principal. The program builds that from the identity reconciliation, not a spreadsheet, prefers groups, and flags anything unresolved. Then create matching database users with the same permissions. During the thirty days, capture logins with SQL Server Audit, because a point-in-time query misses short connections. You exit when every application also shows up on its Entra login. Cutover is disabling the old login, so rollback is just re-enabling it, and the login is dropped only after thirty more days show nothing depends on it. And close an enabled SA here: disable it and rename it.

## Slide 22 — Module 5 — Runbooks R06–R10: NTLM to certificates

Module 5 covers the last five runbooks: NTLM, groups and the Conditional Access perimeter, applications, continuous monitoring, and certificates. Detection stays read-only, and every change is dry-run first through change control. By the end, the posture is provable on every scheduled run.

## Slide 23 — R06 — NTLM detection and remediation

Runbook R06 is detect, then remediate, and most of what you find is a missing or misplaced name, not a protocol choice. In the program's experience, a missing SPN is the most common cause of silent NTLM, and a duplicate is the second. Three read-only audits map the SPNs, the collisions and the delegation settings. Remediation changes production, so the tools only produce reviewable plans. Register missing SPNs, leave each one with exactly one enabled owner, and move linked servers to Entra or Kerberos, with a stored password only as a documented exception. The Group Policy steps tighten in stages, with the full block last, on April 1, 2027. Verify from a remote client that the connection reads Kerberos. Because the block comes last, the fixes are proven long before anything is refused.

## Slide 24 — R07 — Groups, admin units and the CA perimeter

Runbook R07 moves the access-control layer. The group model survives. What changes is who maintains membership, who can administer it, and the boundary every sign-in has to cross. Phase 1 is read-only: export the groups and the Conditional Access policies, and classify every group into one of four types, from organizational unit (OU)-based groups that become dynamic, to distribution lists that never get a SQL login. Phase 2 has a fixed order. Create the DBA administrative unit with restricted management turned on at creation, because that can't be changed later. Then scope the DBA lead's admin role to it through PIM, and add the groups. The payoff: once every login is an Entra principal, Conditional Access becomes the perimeter for human access, which the pilot needs to confirm for Arc.

## Slide 25 — R08 — Application chain and connection strings

Runbook R08 is the last mile. An application that signs users in with Entra ID but reaches the database with a stored password has moved its front door and left the back door where it was. Phase 1 inventories which applications still bind to LDAP, using domain controller logs, and joins that to the audit so each application gets a class and a planned connection-string change. Phase 2 is the simplest change and the most gated. It's made in application configuration, never by a script. In production, name a specific authentication mode rather than the default, which tries providers in sequence and can switch identity. Three gates come before cutover: the login exists, it has the right role, and the change was tested on a production-equivalent stack. Rollback is the old connection string.

## Slide 26 — R09 — Continuous monitoring and closure

Runbook R09 keeps proving the posture. Closure isn't a day on the calendar; it's a record that keeps coming back clean, and everything here is read-only. The deep audit runs on a schedule, and each run is projected onto the per-instance closure record, which comes out closed, closed with an exception, or open, with the failing fields named. The difference between two runs becomes drift events, like mixed mode turned back on or the Arc agent going offline. One caution: a registry change is invisible until the service restarts. On top of that sits a behavioral layer, where any NTLM or Kerberos connection is an immediate alert. When six evidence sets hold together across the validation period, the transformation is closed, and April 1, 2027 arrives as a non-event.

## Slide 27 — R10 — Certificate discovery for AD CS

Runbook R10 is discovery, not provisioning. Before anyone sets a date to switch off the certificate authority, someone has to find out what it still signs. The PKI and Certificates book has made the decision: a retained AD CS hierarchy for internal server certificates, and Cloud PKI for Intune-managed devices. So this runbook gathers the evidence for how it applies to each SQL Server certificate. A read-only audit records the issuing CA on every certificate, with a few checks inside the engine. Then three dependencies. The engine's TLS certificate matters most, because every Entra connection requires encryption. Certificate-mapped logins carry less risk than the source claimed. And certificate-based sign-in, the interim answer for the NTLM long tail, needs a replacement CA first. The finding comes down to one question: does AD CS retire before its replacement is ready? If so, the interim posture is lost exactly when it's needed.

## Slide 28 — What to take back to the estate

To close, five things to take back to the estate. Count before you migrate, because migrating an instance you should have retired is wasted work against a fixed date. Measure, don't assume, because a missing SPN turns Kerberos into NTLM silently. Keep it reversible: create, validate, disable, observe for thirty days, then drop. Finish the chain, because an instance isn't closed while an application still reaches it with a stored password. And prove it continuously, so done is a queryable posture rather than a claim. April 1, 2027 is the program's backstop. If the work is finished well before it, and the evidence has been clean for months, the block arrives as a non-event. Data Platform has the chapters and all ten runbooks, with every external claim footnoted. Thank you.
