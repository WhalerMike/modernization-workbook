# Companion guide: Information Protection, Part 2 — Information Protection, Part 2 — narration script (practice copy)

## Slide 1 — Information protection, Part 2: Gates 7 to 12

Welcome to Part 2 of the narrated briefing for Information Protection with Microsoft Purview, a companion guide in the Federal Modernization Workbook. The guide has been reviewed and approved. Part 1 set up the classes, the labels, their publication, the container labels, Rights Management and message encryption. Part 2 takes Gates 7 to 12: SharePoint and OneDrive, D L P, auto-labeling, audit and insider risk, A I, and operations. Then the synthetic events that prove the monitoring works end to end, the requirements, the dangers, and what couldn't be verified. The facts come from Microsoft Learn, read in November 2026, and nothing was run in a tenant. We'll go in four parts: why, what, who, and how.

## Slide 2 — Where protection meets the workloads

Why do the last six gates matter? Because labels and encryption only protect what the services can still read, search and check, and only what the agency can see happening. That's why three of these gates shape the whole order. SharePoint and OneDrive can't read encrypted files until label integration is on, so Gate 7 comes before auto-labeling scans. Every later check searches the audit log, so Gate 10's first step, confirming that auditing is on, happens in week one. And Gate 12 makes it last: a dated baseline every month, compared with the last approved one, where every difference no change ticket explains is drift.

## Slide 3 — GCC availability for Gates 7 to 12

What does G C C offer for these gates? Co-authoring on encrypted files is available. SharePoint's label integration isn't listed on its own, though the features that depend on it are, so the guide says confirm it in the test tenant. D L P for SharePoint, OneDrive, email and Teams, and endpoint D L P, are available; simulation mode isn't listed, so the program treats test mode as the pilot either way. Service-side auto-labeling and exact data match are available; named entity types and new Exchange conditions are still in development. Both audit tiers, with one- and ten-year retention, are available. And Purview's A I data security sees only Microsoft Copilot and supported A I sites.

## Slide 4 — Who owns Gates 7 to 12

Who owns these gates? The platform owner runs every one of them, with someone else at the decisions that aren't theirs to make. The security monitor joins for D L P alerts. Each data class's policy owner approves every auto-labeling policy's move into labeling, and the labels kept out of Copilot. Insider risk and communication compliance belong to the owner of a charter, and they don't start until that charter settles the privacy, legal and labor-relations questions. Audit itself is the floor, and doesn't wait for the charter. And for operations, the assessor samples the evidence package. The full RACI is in the last chapter of the book Information Protection.

## Slide 5 — G7: SharePoint and OneDrive

Gate 7 makes protection work where the files live. Until label integration is on, SharePoint and OneDrive can't search, scan, co-author or apply D L P to the files labels encrypt. So this gate turns it on, with P D F support; moves every legacy I R M library to labels, or records it with a date; and turns on co-authoring for encrypted files. The validate step reads two tenant settings in the SharePoint shell and one in Security and Compliance, and passes when all three are true. Then the book's eight labeled-file tests. One danger: encrypt SharePoint files with user-defined permissions and the services can't process them, so use administrator-defined permissions for file labels.

## Slide 6 — G8: DLP and endpoint DLP

Gate 8 is data loss prevention. Each policy starts from a data outcome, such as C U I isn't sent outside the agency except through the approved partner path. It runs in test mode without notifications as its pilot, then enforces ring by ring, with exceptions that stay narrow, sit in a register, and expire. It's done when every outcome's policy is enabled for everyone in scope, the ring versions are retired, and synthetic content is blocked on each surface with an alert. The validate step lists each policy's mode, and passes when nothing is in a test mode the rollout plan doesn't put there. Then the synthetic test: its match has to reach the audit log, for Exchange, for SharePoint and for endpoints.

## Slide 7 — G9: auto-labeling and sensitive types

Gate 9 finds what users didn't label. Sensitive information types, custom types kept as code, exact data match and classifiers find the content, and service-side policies label it, in simulation first. Each custom type has to match its positive sample and not its negative one, and each policy moves to labeling only with a simulation precision record and the policy owner's approval. Two dangers from Microsoft Learn. A simulation result that says not available is a partial result, not zero matches. And the portal offers to turn a policy on by itself seven days after simulation if nobody edits it. Leave that option unselected, and check each policy's mode after every simulation. None may say enable without an approval in the change record.

## Slide 8 — G10: audit, insider risk, communication

Gate 10 is the floor everything else stands on: audit is on, retained, and routed to the log platform. One trap from Microsoft Learn: read the ingestion setting in Exchange Online PowerShell. In Security and Compliance it always reads false, so a check there fails, or gets fixed needlessly. Then the retention policies the evidence needs, each with its duration and priority. Then the synthetic test: a label applied and removed has to be found by search within the target time, and in the log platform. And where a charter is signed, the insider risk and communication compliance role groups hold only the people the register names. Auditing is never turned off to undo anything.

## Slide 9 — G11: AI data security

Gate 11 is A I data security, and it builds on everything before it. Microsoft 365 Copilot works in the user's own security context and honors labels and their usage rights, so the controls of Gates 2 to 10 are the A I controls. Purview adds visibility into A I interactions, and D L P for the Copilot location, which keeps the labels the decision record names out of Copilot processing. The validate step finds the pilot user's Copilot interactions in the audit log, and checks that the exclusion policy is enabled. Then two tests: a labeled file is cited but not summarized, and a synthetic sensitive value is refused in a prompt. A policy change takes up to four hours to reach Copilot, so test after that.

## Slide 10 — G12: operations and evidence

Gate 12 keeps it all true. Every month the configuration is exported as a dated baseline: nine files, from the labels to the audit status and the Rights Management configuration, each with its hash, run under a read-only role and committed with its change ticket. The drift run compares it with the last approved baseline. A policy back in test mode, rights widened, a label unpublished, the super user feature turned on, audit off, the Copilot policy changed: each difference needs a change ticket, or it's drift. Changes to auditing are themselves in the audit log. The synthetic tests are filed every quarter, and the metrics reported with their trend. And two rules for every rollback: never delete a label, and never turn auditing off.

## Slide 11 — Synthetic events, end to end

How does the agency show that the telemetry, the route and the response all work? With synthetic events, which the guide gathers into one list. A label applied and removed, found in audit search and in the log platform. A downgrade, with its justification. A C U I file uploaded to a lower-labeled site, which raises a sensitivity mismatch event and an email to the uploader and the owners. A super user recovery, visible in the Rights Management admin log, then removed. An encrypted message to an external tester. Synthetic C U I sent out, blocked, with a D L P alert. And a sensitive value in a Copilot prompt, refused. They run on the operating cadence, under a change record.

## Slide 12 — Requirements, dangers and the unverified

Last, the requirements, the dangers and what couldn't be verified. Each gate supports controls, from risk assessment and marking to encryption, audit and change control, and the evidence the security officer keeps is listed gate by gate. The gates support those controls; the agency's assessor decides whether a control is satisfied. The biggest dangers: a label deleted to undo a change, encryption before recovery, audit status read in the wrong shell, and a feature assumed in G C C. And what couldn't be verified: four G C C features the planning page doesn't list on their own, a G C C value for the Rights Management connection, and tenant behavior itself, because nothing here was run in a tenant. The workbook and the learning path take it from here.
