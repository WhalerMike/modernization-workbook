# Building Information Protection — One Tax Label — One Tax Label, Every Check — narration script (practice copy)

## Slide 1 — One Tax Label, Every Check

Welcome to the story deck for Building Information Protection. Instead of nine chapters one at a time, we'll follow one fictional label through all of them: the C U I specified tax label, in the contoso dot example tenant, from the class register to the November monthly evidence run. Every value comes from the kit's own test fixtures, and every output on a slide is what the kit really printed. Tying those fixture items into one case is this deck's own framing, a design aid, not something the chapters claim. The workbook has been reviewed and approved. The code is illustrative: tested against fictional fixtures, and not run against a production tenant.

## Slide 2 — A label is a promise about who can open it

Why follow one label? Chapter four puts it this way: a label is a promise about who can open the content, and when the rights quietly grow by one person, the label still says the same thing on the screen. The kit never writes to Purview. It reads, compares with the agency's plan, and keeps evidence. Here's the route. Scenes one and two prove who reads and which tenant answered. Scene three checks the tax class itself. Scenes four and five find who can really open the files. Scenes six and seven hold policies to their stage and test the audit log. Scene eight compares two months, and scene nine deploys the kit, test before production.

## Slide 3 — The case: CUI//SP-TAX in the kit's fixtures

Here's the case. In the kit's class register, the class C U I S P TAX is owned by the C U I program manager, labeled C U I S P TAX, and found by two types: the I T I N, and a Federal Tax Account Number. The protection plan encrypts the label, marks it with a header, and gives rights to one group, the F T I holders, through its own label policy. The plan also names an endpoint D L P policy and a Copilot exclusion policy for the specified class. Two exports frame the month: October twenty-fourth, the last approved one, and November twenty-fourth. One caution: the fixtures are separate test data. Following one label through them is this deck's framing.

## Slide 4 — Scene 1: who may read what Purview holds

Scene one. Before anyone says anything about the tax label, prove who's reading. The settings name the cloud, G C C or commercial, with no default, and the tenant. The access check passes both: the November snapshot came from the settings' tenant. Then it holds the Purview role groups to the register. Microsoft Learn says security groups in Purview role groups are supported only in commercial organizations, so in G C C the program assigns individual users and keeps a register. Here, someone holds Insider Risk Management Investigators who isn't in the register, and one investigator's review is overdue. Each is a change to the group or the register, under a change record.

## Slide 5 — Try it: the role faults and the read path

Try it. From the kit's folder, read the role findings member by member: the overdue review, and the person the register doesn't name. Then read the read path. Every file a snapshot holds comes from one declared cmdlet, in one shell, with a role that can run it: sixteen reads, eleven in Security and Compliance PowerShell, four in Exchange Online, one in the A I P Service module. Two of them matter most for our label. Get Label reads its rights. And the last line, Get A I P Service Configuration, is the only place the super user state shows. Microsoft Learn says you must use PowerShell to see the full protection configuration. Remember that line for scene five.

## Slide 6 — Check 1: what proves which tenant answered?

Check one. An export connects, reads, and returns clean-looking files. What must the kit confirm before it reads anything? A: that the role groups match the register. B: that the connected session's tenant I D is the one the settings name. Or C: that the label count matches last month's. Hold your answer; scene two answers it.

## Slide 7 — Scene 2: one export, one shell at a time

The answer is B. After each Exchange module connection, the export asks Get Connection Information for the session's tenant I D, and if it isn't the settings' tenant, it stops: nothing was read. Scene two. The export is the one place the kit touches Purview. It runs every Security and Compliance read, disconnects, then Exchange Online, then Rights Management, one shell at a time. Nine labels, our tax label among them. Audit status is read in Exchange Online, because Microsoft Learn says Security and Compliance PowerShell always reports it off. Content counts are taken only for types the tenant's catalog has. The manifest records each read, its count, and every file's S H A two fifty-six.

## Slide 8 — Try it: list the reads, then the manifest

Try it. List every read, its shell and its role, without connecting. That list is where least privilege starts, and the agency confirms the roles. Then read the manifest's record: every read says read. If the settings turned the Rights Management read off, its line would say skipped, and the file wouldn't be there. One thing to keep in mind: that Rights Management read runs delegated only. Microsoft Learn gives app-only sign-in for the two Exchange module shells, but its Connect A I P Service page doesn't settle certificate sign-in clearly. Versions matter too: Exchange Online Management three ten needs PowerShell seven point six, and A I P Service three point one for PowerShell seven point four and later.

## Slide 9 — Check 2: a type the tenant doesn't have

Check two. The tax class names a Federal Tax Account Number type, and the tenant's catalog doesn't have it. What does the export do? A: stop the whole export. B: count it as zero items. Or C: not send it, and let the inventory check report it. Scene three shows the answer.

## Slide 10 — Scene 3: the tax class can't find all of itself

The answer is C: the export doesn't send it, and the inventory reports it. Scene three. For each class, the check asks: does it have an owner and a label, does every type that finds it exist in the tenant, and how much content do those types find? Our tax class has an owner and a label, but it fails. The Federal Tax Account Number isn't in the tenant's catalog, so the export never counted it. Its I T I N counts are still there: two hundred fifty-four items, most in SharePoint. That's the danger the chapter names: a misspelled or missing type silently finds nothing. The case records class fails too: it has no owner.

## Slide 11 — Try it: where the tax content is

Try it. Read where the content is, class by type by workload. For the tax class: thirty-seven items in Exchange, twelve in OneDrive, two hundred five in SharePoint. Microsoft Learn lists content explorer as available in G C C, with Teams data still in development, so the counts cover those three workloads. And reading counts needs only the Content Explorer List viewer role; Content viewer would show the items themselves. So the reader sees where the tax content is, without seeing a single taxpayer's record.

## Slide 12 — Check 3: what does 254 items mean?

Check three. Content explorer counts two hundred fifty-four items of the tax class. What is that number? A: an exact census of the tax content. B: a dated snapshot of what the service had classified, read as where to start. Or C: the number of files already carrying the tax label.

## Slide 13 — Who answers for the tax label

The answer is B: a dated snapshot, where to start. Before the checks go deeper, who answers for the tax label? In the fixtures, the C U I program manager owns the class. The platform owner keeps the plan, runs recovery, moves policies between stages, and gets ordinary drift within a business day. The policy owner approves before an auto-labeling policy may enforce. The operator holds the read roles through P I M, runs the synthetic tests and owns the schedule. The I S S O keeps the evidence. And drift that weakens C U I protection goes to the authorizing official as a possible significant change. And the assessor, not the kit, decides on the controls.

## Slide 14 — Scene 4: the label's rights grow by one person

Scene four. The label check compares the tenant with the plan, label by label. Our tax label fails, row L B L five: its rights now go to the F T I holders group and to one person, j dot doe. Microsoft Learn's rights format is identity colon rights, for users, mail-enabled groups or domains, so a person can be added beside the group. The program's rule, from the book Information Protection, is that rights go to groups or the domain, never individuals. Our label's own policy passes. Nearby, the specified site label lets guests in, and the production policy no longer publishes it. And one legacy label isn't in the plan: unpublish it or add it, never delete it.

## Slide 15 — Try it: the label table and its defaults

Try it. Read the label table: priority, encryption, header and who gets rights. Only two labels encrypt, C U I Basic for the tenant's domain, and our tax label, with two identities where the plan has one. Then look at a policy's settings as the export holds them. The defaults carry label G U I Ds, not names, set with Set Label Policy's advanced settings, so the check resolves each G U I D from the same export. One limit, in the chapter's own words: the check reads the design. It doesn't open a file as a holder and get refused as a non-holder. Those are manual tests.

## Slide 16 — Check 4: who can open a tax file now?

Check four. The tax label still reads the same on the screen. In the November export, who holds rights to open a file it protects? A: only the F T I holders group, as the plan says. B: the group, and j dot doe as an individual. Or C: no one, until the label is republished.

## Slide 17 — Scene 5: someone can decrypt everything

The answer is B. And scene five finds one more person who can open it. The protection check reads the Rights Management configuration, the read we flagged in scene one. The super user feature is on, with a standing super user, recovery dot operator: a standing ability to decrypt everything, tax files included. The recovery procedure ends by turning the feature off; this check is there for the day someone forgets that step. Microsoft Learn adds a catch: disabling the feature doesn't remove users from the list, so the procedure removes them too. Two more faults: social I D sign-in is on for encrypted mail, and the partner Do Not Forward rule is still only auditing.

## Slide 18 — Try it: the mail flow rules by stage

Try it. Read the mail flow rule table. Each rule has a stage in the plan. Microsoft Learn says Audit and Audit And Notify test a rule, and Enforce acts, so a rule staged to enforce that's still in Audit fails. The partner Do Not Forward rule is the one. Message encryption and mail flow rules are listed as available in G C C, and co-authoring on encrypted files passes. But one thing isn't settled: Learn's G C C page doesn't yet specify the super user feature's availability. Confirm it in the test tenant before the recovery procedure depends on it. And Test I R M Configuration stays manual: it sends a test, it isn't a read.

## Slide 19 — Check 5: is turning the feature off enough?

Check five. After a recovery, the operator disables the super user feature. Is the procedure finished? A: yes, disabled means no one can use it. B: not yet, because disabling doesn't remove users from the list, so they're removed too. Or C: only once the label is re-encrypted. Hold that; scene six opens with the answer.

## Slide 20 — Scene 6: each policy held to its stage

The answer was B: disable the feature, and remove the users. Scene six. Simulation is the pilot, and enforcement is a decision someone recorded. The check maps each stage to the modes Microsoft Learn gives, and holds each policy to the stage the plan gave it. The two policies whose names carry the specified class are as planned: the endpoint policy enforces, and the Copilot policy is in simulation. But the retired ring policy is back in a test mode. And the partner domain exception that expired on October thirty-first is still in the production rule. Every exception is looked up in one register, with an approver and an expiry.

## Slide 21 — Try it: auto-labeling and its approval

Try it. Run the auto-labeling check. Batch two is labeling, set to Enable, but the plan still has it in simulation: enforcing without the approval the plan records. Microsoft Learn explains how that can happen: the portal can turn a policy on by itself seven days after simulation, if nobody edits it. So leave that option unselected, and let the check and the drift run catch it. The plan's custom type, the Contoso case number, is in the catalog. One G C C note: D L P and service-side auto-labeling are available, but D L P simulation mode's dashboard isn't listed, so the stage simulation relies only on the mode value.

## Slide 22 — Check 6: a policy in simulation, as planned

Check six. The Copilot exclusion policy passes: it's in simulation, as the plan says. What has that row proved? A: that Copilot can't reach the tax content. B: that the policy's mode matches its stage, and not that it works. Or C: that the policy is ready to enforce.

## Slide 23 — Scene 7: a label removal, seen late

The answer is B: a mode that matches its stage, not proof that it works. Scene seven is where something is tested. An audit setting says the log is on; a synthetic event, found in time, says the log works. As a test user, in Office for the web, apply a label to a test document, then remove it. Ingestion is on, and retention is a year. The label applied appeared in an hour and twelve minutes. The Copilot interaction, in under an hour. But the label removal took five and a half hours, past the plan's four-hour target. Microsoft Learn gives no guaranteed latency; the target is the program's. For a tax file, a removal is exactly the event you'd want soon.

## Slide 24 — Try it: search the test, then read the timing

Try it. Search the fixture tenant's audit log for the test, as if it started at nine in the morning. The search names one test user and a start time, and writes one file: the operations expected, when the test started, when the search ran, and what it found, so the evidence record can hash it. Then read the timing, event by event. Searching needs only the View-Only Audit Logs or Audit Logs role. Audit Standard and Premium, with one-year and ten-year retention, are listed as available in G C C. The kit searches only the test user's events; it reads no one else's activity.

## Slide 25 — Check 7: the event came late. Now what?

Check seven. The label removal showed up five and a half hours after the test started, past the four-hour target. What do you do? A: record a gap, the audit log is broken. B: search again before you record a gap, and record the timing either way. Or C: drop the test until next quarter.

## Slide 26 — Scene 8: October against November

The answer is B: search again, and record the timing either way. Scene eight compares October's approved export with November's. Drift is a difference no change ticket explains. Look at the two rights rows. C U I Basic's rights widened, and a ticket approved in November explains it: it passes. Our tax label's rights gained j dot doe, with no ticket. Content is re-protected as users next open it: restore it, or approve it. And the super user rows are P one, which halts and alerts, because a standing ability to decrypt everything is one of the signals the book Information Protection says to watch first. Drift that weakens C U I protection also goes to the authorizing official.

## Slide 27 — Try it: run the month, then ask for a go

Try it. Run the month: every check from the first seven chapters, drift, then the metrics, each recorded as evidence. Every check reports failures, because the fixtures carry the faults we've followed. The metrics count six unexplained drifts, and say plainly which nine metrics the kit can't compute, never zero. Each record holds the step's controls and indicators, every file's S H A two fifty-six, and the hash of the record before it. The files and the chain pass. Then ask the test stage's go or no-go. It fails: steps have no record, and every check that ran found something. A run that found problems is evidence, but it isn't a go.

## Slide 28 — Check 8: can production start now?

Check eight. The test stage's go or no-go fails: open findings, and two steps with no record. Can the production run start? A: yes, the findings are recorded as evidence. B: yes, once a second person signs off. Or C: no, production's preflight holds it until the test stage's evidence passes.

## Slide 29 — Scene 9: test, then production

The answer is C. Scene nine deploys the kit. It never writes to Purview, so deploying it is about trust in what it reads: the right tenant, the right versions, the right account. The preflight checks six things, and the sixth holds production until the test stage's evidence passes. An unattended run signs in app-only, with a certificate in the Windows store, named by thumbprint, as Microsoft Learn documents. But remember scene five: the Rights Management read, the one that found the standing super user, stays delegated. A scheduled run turns it off, and the operator runs it by hand under P I M. So the check that guards everything in our tax label still needs a person, every month.

## Slide 30 — Try it: the settings template and the runbook

Try it. Chapter nine's lab runs stand-ins, so here is what it shows. The settings template: one per environment, no secrets, every value a placeholder except the cloud and the reads, and the preflight fails on any placeholder it needs. Then the runbook's tests, eight passing: a module too new for the PowerShell, a certificate with the wrong organization, production held without a test go, and one scheduled run on the fixture tenant with twelve evidence records. That's the story: one label, checked from its register to its rights to its evidence. The checks support the controls; the assessor decides. And the label on the screen is only as good as the record behind it.
