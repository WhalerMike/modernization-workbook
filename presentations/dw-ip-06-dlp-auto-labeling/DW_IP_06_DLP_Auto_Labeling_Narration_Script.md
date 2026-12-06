# Building Information Protection, Chapter 06 — DLP and Auto-Labeling — narration script (practice copy)

## Slide 1 — Chapter 06: DLP and Auto-Labeling

Welcome to Building Information Protection, a developer workbook in the Federal Modernization Workbook. This is Chapter 6: D L P and auto-labeling. Simulation is the pilot, and enforcement is a decision someone recorded. The check holds each policy to the stage that decision gave it, and holds every D L P exception to the register. We'll start from the guide's validate steps, read how the code maps a stage to the modes Microsoft Learn gives, and walk two labs: one on fixtures that finds three faults, and one against a test tenant mid-rollout. The chapter has been reviewed and approved; the code is illustrative, tested against fixtures.

## Slide 2 — Why each policy needs a stage

Why does a policy need a stage? Because simulation is the pilot, and enforcement is a decision someone recorded, but a policy can move without that decision. Microsoft Learn says the portal can turn an auto-labeling policy on by itself, seven days after simulation, if nobody edits it, and the book Information Protection warns about exactly that. By the end of this chapter you can say which policies enforce, which are still in simulation, which moved without approval, and which exceptions have outlived their approval. It's for the developer who owns these checks, and the platform owner who moves policies between stages.

## Slide 3 — What the guide and Microsoft Learn give you

Here's the starting point. The guide's gate 8 lists the D L P policies with their mode, and their rules. It passes when each outcome's production policy is enabled, retired ring policies are disabled, and nothing is in a test mode the rollout plan doesn't put there. Gate 9 lists the auto-labeling policies, and none may be enabled without the policy owner's approval. Microsoft Learn gives the four modes both kinds of policy use: enable, disable, test with notifications, and test without. And Learn's G C C planning page lists D L P for files, email, Teams and endpoints, and service-side auto-labeling, as available. Simulation mode isn't listed.

## Slide 4 — What the guide leaves to you

What does the guide leave to you? Two things. First, the rollout plan as data: each D L P and auto-labeling policy, with its stage, in the plan. Without it, nothing says whether a policy in test mode is supposed to be there. Second, exceptions with expiry. The book Information Protection puts every exception in one register, with an approver and an expiry date. Microsoft Learn shows where exceptions live in the tenant: a recipient-domain exception on a rule, and a sender-group exception on a policy. The check reads every one of them in the export and looks each one up in the register.

## Slide 5 — Stages and the modes each one allows

Here's the heart of the check. A function maps each stage to the modes Microsoft Learn gives for both cmdlets. A policy in simulation may test with or without notifications. At the notify stage, it tests with notifications. At enforce, it's enabled. Retired, it's disabled. A planned policy missing from the export fails, and so does an exported policy the plan doesn't name. And the message says which way it moved. Enabled early reads: enforcing without the approval the plan records. Out of enable while the stage is enforce reads: enforcement is off.

## Slide 6 — Every exception held to the register

Then the exceptions. The D L P check reads every recipient-domain exception in a rule, and every sender-group exception on a policy, and looks each one up in the kit's exception register by kind, policy and target. An exception with no entry fails, and so does one whose entry has expired. A separate row lists every register entry past its expiry, whatever it covers. And the auto-labeling check also confirms that each custom sensitive information type the plan names is in the catalog. The chapter's tests cover the three faults, and an exception with no register entry.

## Slide 7 — Who approves a move, and what the check can't see

Who's involved? The developer owns the checks. The platform owner moves policies between stages, and each move is made under a change record that updates the plan in the same change. And each auto-labeling policy's owner approves it before it's enabled. Two cautions. The check reads modes and exceptions; it doesn't measure whether a policy works. The book's synthetic tests and the D L P alert dispositions do that. And Microsoft Learn's G C C page doesn't list the dashboard for D L P simulation mode, so the simulation stage relies only on the mode value.

## Slide 8 — Lab 1: run the DLP check

Lab 1 runs on the kit's fictional fixtures, with no tenant. In PowerShell 7, in the kit's folder, make the run's results folder, then run the D L P check. Three rows fail. The retired ring policy, version 1 of the external email policy, is back in test with notifications, though the plan has it retired. And old partner dot example is still an exception in the production rule, but its register entry expired on October 31, so both its own row and the expired-register row fail. The Copilot policy passes: it's in simulation, as planned. The other two exceptions are in the register, each with an approver and an expiry.

## Slide 9 — Lab 1: the exceptions the export holds

Step 2 reads the exceptions the export holds, as the check wrote them. Three exceptions, all on the production policy, version 2. Two recipient domains, partner dot example and old partner dot example, and one sender group. Each row names the register entry it was matched to, and that entry's expiry. Partner dot example's entry runs to June 2027, and the sender group's to March 2027, so both pass. Old partner dot example's entry expired at the end of October 2026, so it fails. The exception is still in the rule; its approval isn't.

## Slide 10 — Lab 1: the auto-labeling check, and the tests

Step 3 runs the auto-labeling check. Batch 1 is enabled, as its enforce stage says. Batch 2 is enabled too, but the plan still has it in simulation: it's labeling content without the approval the plan records. The drift run in Chapter 8 shows it moved this month, with no change ticket. No exported policy is missing from the plan, and the custom sensitive information type, Contoso Case Number, is in the catalog. Step 4 runs the chapter's tests: three passed, none failed. Nothing to clean up; the results stay in the run folder.

## Slide 11 — Lab 2: a ring move before the change is made

Lab 2 uses a test tenant, never production, with one D L P policy created in test without notifications, as the book Information Protection shows, and the same policy in the plan at the simulation stage. Export and check, and the policy's row passes. Now change its stage in the plan to enforce, without touching the tenant, and run the check again. It fails, with enforcement is off. That's how a ring move shows up before the change is made. Back it out: put the plan's stage back to simulation and remove the output folder. Nothing changed in the tenant.

## Slide 12 — Federal requirements and the evidence

Here's what these checks support, from NIST's control catalog. For D L P: information flow enforcement, media use, system monitoring, and incident handling. For auto-labeling: security and privacy attributes, and information location. The chapter's row names one of FedRAMP's key security indicators, shown on the slide. The information system security officer keeps the results, the exceptions table, and the exception register itself. The checks support these controls; the agency's assessor decides whether a control is satisfied.

## Slide 13 — Dangers, and the guard for each

What can go wrong? An auto-labeling policy turns itself on. Leave the portal's seven-day option unselected; the auto-labeling rows and the drift run catch it if it happens anyway. An exception outlives its agreement: the exception rows check each expiry, and the expired-register row covers the whole register. And a Copilot policy rolled back for a test and left there. It's a planned stage like any other, so the check sees it, and the drift run raises it to its own signal.

## Slide 14 — Done when: the chapter's checklist

Here's what done looks like. Every D L P and auto-labeling policy is in the plan, with its stage. Every exception is in the register, with an approver and an expiry. And each stage move is made under a change record that updates the plan in the same change. Next, Chapter 7: audit and the synthetic events. Thanks for watching.
