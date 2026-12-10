# Zero Trust Assessment learning path — Module 2: Running the assessment safely — narration script (practice copy)

## Slide 1 — Module 2: Running the assessment safely

Welcome to Module 2 of The Zero Trust Assessment as Evidence: running the assessment safely. The assessment is read-only, but running it takes more privilege than that suggests, and its output is a map of where the tenant is weak. In this module you prepare a host, consent once, run as a reader, connect in the tenant's own cloud, and hash the output before anyone opens it. It covers Steps 2 to 5 of the Zero Trust Assessment implementation guide, and takes about thirty-five minutes, plus Lab 2 in your own test tenant.

## Slide 2 — Why: read-only, but privileged, and its output is a map

Why does this matter? The assessment only reads, but running it takes real privilege. An administrator consents to the tool's Microsoft Graph read permissions, and the run account needs a set of roles: Global Reader, Security Reader, Reader on the Azure subscriptions in scope, and more. One of them, SharePoint Administrator, can write. And the output is sensitive. It's a map of where the tenant is weak. Microsoft's get-started page on Learn says reports and exports can hold tenant configuration and personal information, to limit access to the output folder, and to remove it when it's no longer needed. So this module treats the run like any other privileged operation: a clean host, consent once, a reader account, the right cloud, and a hash taken before anyone opens a file.

## Slide 3 — What you'll be able to do in Module 2

Here's what you'll be able to do by the end of this module. You'll prepare a clean host with PowerShell seven point six, the pinned module, and a restricted report folder. You'll explain who consents, who runs, and why the two sources' role lists differ. You'll review the delegated grant the consent leaves behind, and say when not to revoke it. You'll connect in Commercial or G C C, and confirm the session's tenant and cloud. And you'll run the assessment and hash its export. You need Module 1, and a skim of the Privileged Access implementation guide's pim model, for the run account's eligible roles. Lab 2 runs in a test tenant, never production.

## Slide 4 — Unit 1: a clean host and a protected report folder

Unit 1 is the host and the output. Learn asks for PowerShell seven. Release three point one point oh's own guide asks for seven point six or later, because its pinned Exchange module needs it, and recommends a dedicated, clean Windows virtual machine. On other platforms, the SharePoint Online and Azure Information Protection checks are skipped. Install the module version the decision record pins, and nothing newer. Every run gets a new, empty folder that only the run account and the evidence custodians can read. And one thing people miss: deleting the report folder doesn't remove PowerShell's separate logging folder, which can also hold tenant data. The tool's guide says so, and the program treats that folder as part of the output.

## Slide 5 — Unit 2: consent and roles, two sources side by side

Unit 2 is consent and roles, from two sources that now agree. Microsoft Learn's get-started and permissions pages say an authorized administrator arranges consent, and that runs use reader roles, preferably Global Reader. The tool's guide for three point one point oh says a Cloud Application Administrator or Application Administrator can grant the delegated consent, and that consent assigns no runtime role. It says the module validates Global Reader for the Graph context, and that the SharePoint tenant commands need SharePoint Administrator. Learn lists thirty-four Graph permissions, and Get Z T Graph Scope in three point one point oh prints the same thirty-four, all read. The program follows the tool's guide, because it describes the version being run. The consent administrator consents and doesn't run the assessment. The run account is a dedicated reader whose roles are activated through pim before each run.

## Slide 6 — What consent leaves behind: a delegated grant

Consent leaves something behind: a delegated permission grant, on the application the tool signs in through. By default that's the Microsoft Graph PowerShell application, which other scripts in the tenant share, so every script that uses it inherits the consent. Learn's page on the Graph PowerShell authentication commands recommends a custom application when you need to isolate the consent it holds, and the tool accepts one with the client I D parameter. The workbook recommends a dedicated application; that's design guidance. Review the grant after every version change, and compare its scopes with the list Get Z T Graph Scope prints. When the tool is retired, revoke a dedicated application's grant, with Learn's revocation command. Never revoke the shared one without asking who else relies on it. Learn also notes that existing tokens stay valid for their lifetime after a grant is deleted.

## Slide 7 — Unit 3: connect in GCC, the tenant's own cloud

Unit 3 connects. Learn's Zero Trust Assessment pages don't mention government clouds; the tool's source does, and the guide matches its parameters to Learn's page for each service. A G C C tenant, the workbook's baseline, uses the worldwide Graph and Azure endpoints, so it connects with the tool's defaults: the Global environment, and the default Exchange environment. That's the same command as commercial. Then confirm the session's tenant and cloud with Get M G Context. And pass the SharePoint admin U R L; otherwise the tool infers one from the initial domain.

## Slide 8 — Where agencies are: each service in GCC

Here's where each service stands in G C C, from the guide's availability table. Microsoft Graph: G C C uses the worldwide graph dot microsoft dot com, with the Global environment. Exchange Online: the default environment, so no parameter is needed. Security and Compliance: the default endpoint. Azure: Azure Cloud. And the SharePoint admin address ends in dash admin dot sharepoint dot com. Until a run has been proved in your own cloud, run one pillar at a time in a test tenant of the same cloud, and keep ScubaGear as the federal baseline tool.

## Slide 9 — Unit 4: the run, then hash the export first

Unit 4 is the run itself. Microsoft says the runtime varies with the tenant's size and throttling; the default timeout is twenty-four hours, and the progress dashboard and diagnostic files show whether it's still working. The disable-telemetry switch suppresses the tool's one telemetry event, which carries the tenant I D. Whether to use it is the see-so's decision, written in the decision record. The no-browser switch keeps the report from opening on screen. As soon as the run ends, before anyone opens or copies a file, hash the export, S H A two fifty-six. That hash is what later shows the output wasn't changed. And if the run fails, capture a support package in the same session, before you close it. The guide's Step 5 has the command, and says to write the package to a separate protected folder.

## Slide 10 — Lab 2, steps 1 to 3: host, consent, review the grant

Lab 2 runs the real tool in a test tenant, never production. The authors haven't run it, as the page says. You need a test tenant in the cloud you'll assess, with fictional users; a consent administrator; a reader account with Global Reader, Security Reader and SharePoint Administrator, eligible through pim; and a Windows host with PowerShell seven point six. Values you supply are in angle brackets. Step one prepares the host: check the PowerShell version, install the pinned module, create the report folder, and restrict it. Step two consents once, as the consent administrator: print the scopes the tool will request, then connect to Graph and accept the prompt. Step three reviews the grant while you're still signed in. The scope field lists every permission the tool's application now holds in the tenant. Compare it with the list Get Z T Graph Scope printed, and keep the output.

## Slide 11 — Lab 2, steps 4 to 6: connect, run, hash, back out

Step four connects as the reader, after activating its roles in pim, in a new PowerShell session. The command on the slide is for G C C and commercial. Then confirm the session's tenant, environment and account. Step five runs the assessment and hashes the export. Keep the report folder: Modules 3 and 4 read it. Step six backs it all out, when you finish the path. Disconnect, and remove the reader's role assignments in the test tenant. If you consented on a dedicated application, remove its grant as a Cloud Application Administrator, with the grant I D from step three. Don't revoke the shared Microsoft Graph PowerShell grant if anything else in the tenant uses it. Then delete the report folder.

## Slide 12 — The federal requirement and evidence for Module 2

The federal requirement, from NIST special publication eight hundred fifty-three, revision five. C M six, configuration settings: the host's pinned module and PowerShell versions, recorded for each run. A C six, least privilege: read roles only, activated just in time, with the consent administrator separate from the run account; the evidence is the role assignments, the pim activations, and the grant review. C A two and C A seven: the assessment run, in the tenant's own cloud; the evidence is the connection context and the export's hash. And A U nine, protection of audit information: hashes taken before anyone opened the files. Each row lines up with a fed-ramp twenty X key security indicator. The evidence supports the controls; the assessor decides.

## Slide 13 — Check yourself: two questions on Module 2

Check yourself with two questions. First: Learn and Get Z T Graph Scope in three point one point oh both list thirty-four Graph permissions, but a new release can add one before Learn changes. Which list does the consent review compare against? The answer is b: Get Z T Graph Scope's, because it's what the version you're running requests. Second: a G C C tenant connects with which environment value? The answer is a, Global, because G C C uses the worldwide Graph and Azure endpoints. There's no separate G C C value. The module page has three more questions, each linked to the unit that answers it.

## Slide 14 — Summary: a safe run, hashed before it's opened

To sum up. You prepared a clean host with the pinned module and a restricted report folder. You consented once, as a consent administrator, and reviewed the grant the consent left behind. You connected in the tenant's own cloud, starting with G C C. And you ran the assessment as a reader and hashed its export before anyone opened it. The evidence an I S S O keeps from this module: the module and PowerShell versions, the grant review, the reader's role assignments and pim activations, the connection context, and the export's hash. Next is Module 3, from results to a closure register, where the kit turns an export into findings with owners.
