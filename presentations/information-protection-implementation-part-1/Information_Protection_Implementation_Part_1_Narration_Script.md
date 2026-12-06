# Companion guide: Information Protection, Part 1 — Information Protection, Part 1 — narration script (practice copy)

## Slide 1 — Information protection, Part 1: Gates 1 to 6

Welcome. This is Part 1 of the narrated briefing for a companion guide in the Federal Modernization Workbook: Information Protection with Microsoft Purview. One thing first: the guide has been reviewed and approved. It builds the information protection that the book Information Protection designs, as twelve gates an operator runs in order, one per chapter of the book. Part 1 covers what Purview offers in G C C, the order of the gates, and Gates 1 to 6: the data classes, the labels, publication, containers, Rights Management and message encryption. Part 2 takes Gates 7 to 12. The facts come from Microsoft Learn, read in November 2026, and nothing here was run in a tenant. We'll go in four parts: why, what, who, and how.

## Slide 2 — A published label isn't protected data

Why a guide on top of a book? Because a published label isn't protected data. The label has to be on the content, its encryption has to open for the right people and stay shut for everyone else, and the agency has to be able to show both. The book Information Protection owns the subject: each chapter has its own how-to, and its last chapter holds the RACI, the evidence catalog and the metrics. This guide doesn't repeat them. It adds the order of the gates, one place that says what Purview offers in G C C, a read-only validate step for every gate with the result that passes, and the requirements each gate supports. The developer workbook's kit runs the same reads every month, and writes nothing to the tenant.

## Slide 3 — What Purview doesn't offer in GCC yet

What does Purview offer in G C C? Microsoft Learn's G C C planning page, read in late November 2026, lists most of what the design needs as available. Six features aren't: the default label for a SharePoint library, authentication context through site labels, Teams data in content explorer, client-side auto-labeling on Office mobile apps, a retention period per communication compliance policy, and AI data security beyond Microsoft Copilot. Each gets a decision record that names its compensating control, and none counts as a failed control. A few more aren't listed at all, so the guide says not yet specified. That doesn't mean available. Microsoft says the status is subject to change, so read the page again at every reassessment.

## Slide 4 — Twelve gates, and three that come early

Here are the twelve gates, one per chapter of the book. The first six build the classes, the labels, their publication, the container labels, Rights Management and message encryption. The last six make the protection work in SharePoint and OneDrive, then D L P, auto-labeling, audit, A I, and operations. The numbering follows the book, but three steps come early. Confirm that auditing is on in week one, because every later check searches the audit log. Rehearse Rights Management recovery before an encrypting label goes past the pilot ring, so nothing is encrypted that the agency can't recover. And turn on SharePoint's label integration before auto-labeling scans, because the services can't read encrypted files until it's on.

## Slide 5 — Gate owners, roles and the shells

Who runs the gates? The platform owner owns most of them. Each data class's policy owner approves its labels, its recoveries and its auto-labeling, and site owners and the security monitor join where their gate needs them. Every reader holds a read role through privileged identity management. One G C C detail from Microsoft Learn: adding security groups to Purview role groups is supported only in commercial organizations, so in G C C the program assigns individual users and keeps a role register. And four shells. Security and Compliance and Exchange Online need no extra parameters in G C C. The Rights Management module uses its default environment. And the SharePoint shell runs in PowerShell 7 only by handing off to Windows PowerShell 5.1.

## Slide 6 — G1: classes, decisions and the inventory

Gate 1 is decisions before configuration. The agency decides its data classes, who owns each one, and the federal decisions that bind them, then finds where that data already lives. It's done when the class register lists every class with its authority, owner and handling rule; each control has a decision record; and a dated inventory shows, per class, where its content is today. The validate step reads the tenant's sensitive information type catalog, and counts each class's content one type and workload at a time. It passes when every type the register names is in the catalog, and a count comes back for each. In G C C, content explorer is available, but Teams data in it is still in development.

## Slide 7 — G2: the label taxonomy

Gate 2 turns the classes into a small set of sensitivity labels, each with its content marking and its encryption rights. Rights go only to mail-enabled groups, Microsoft 365 groups or the tenant's own domain. The labels are built in a test tenant first, then production, from the book's design table. One caution: the move to label groups, the modern label scheme, is irreversible and isn't listed for G C C, so the program doesn't start it without a decision record. The validate step exports the labels in priority order. It passes when there's one row per label in the design, in the design's order, and nothing extra. Then a manual test: apply the label, see the header, open it as a member, and be refused as a non-member.

## Slide 8 — G3: publication and defaults

Gate 3 publishes the labels. Label policies reach a pilot ring first, then each ring in turn, in the order of the book's publishing table. Each default, for documents, email, meetings, and groups and sites, has its reason, and labeling is mandatory for everyone in scope except one approved exclusion group. The validate step exports the label policies and their settings, and passes when each one's labels, scope, exclusion group, default and mandatory settings match the design, in order. Then the labeled sample: apply the default, upgrade, and downgrade with a justification. The audit log should show an event for each step. In G C C, the SharePoint library default and the editing default are still in development.

## Slide 9 — G4: labels on teams, groups and sites

Gate 4 labels the containers: teams, Microsoft 365 groups and SharePoint sites. A container label sets the container's privacy, guest access, sharing and unmanaged-device access, but the files inside don't inherit it. Every C U I team and site gets the label its class needs, and new ones require a label. One danger: change a published container label's group settings and the change doesn't reach groups that already carry it, so create a new label instead. The validate step exports the container labels, and lists every site with its label, its sharing and its Conditional Access policy. It passes when every C U I site has its label and every unlabeled site is in the register. In G C C, authentication context through site labels is still on the backlog.

## Slide 10 — G5: Rights Management and recovery

Gate 5 is the one that keeps encryption from becoming a loss. The Rights Management service encrypts labeled content and mail. It's activated deliberately, with an onboarding control that matches the ring. And the agency keeps a just-in-time way to recover encrypted content when its owner is gone. The super user feature, which can decrypt everything, stays off at rest, with no standing super users. It's turned on only through a privileged identity management procedure, the policy owner approves each recovery, and it ends off again. The validate step passes when the service is enabled, the feature is disabled, and no super users are listed. One G C C caution: the feature isn't on the G C C page, so confirm it in the test tenant first.

## Slide 11 — G6: message encryption

Gate 6 encrypts mail. Mail that leaves the agency is encrypted either by a label the sender chooses, or by a mail flow rule for each scenario the agency approved, with its branding, one-time passcodes and sign-in options. In G C C, Message Encryption, Advanced Message Encryption and revocation are all available. The validate step reads the configuration, runs Microsoft's own end-to-end test from one test mailbox to another, and lists the transport rules. It passes when Rights Management licensing is on, the test's overall result is pass, and each approved scenario's rule is enabled and enforcing for its ring. Then the encrypted test with an external recipient, after each ring and every quarter. That's the end of Part 1. Part 2 takes Gates 7 to 12.
