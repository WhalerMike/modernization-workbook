# Using the Federal Modernization Workbook with AI

<p class="nl-github-only"><strong>FMW Reasoning Protocol</strong></p>

## Purpose

The Federal Modernization Workbook (FMW) is a public, independent technical resource for reasoning about federal IT modernization across identity, access, devices, servers, data, PKI, DNS/DHCP/IPAM, networks, cloud services, security operations, governance, compliance, and operations.

This guide explains how an AI system should use FMW.

FMW is not a federal authority, agency policy, product certification, security assessment, or authorization decision.

Use FMW to find relationships, implementation guidance, evidence patterns, [crosswalks](docs/reference/index.md), tests, and [primary sources](docs/reference/source-register.md). Verify consequential external claims against the authoritative sources cited by FMW.

---

## 1. The FMW reasoning model

Do not treat FMW as a collection of independent books.

Treat it as an interconnected modernization and operating model.

For practical questions, reason through this chain:

**Authoritative fact\
→ governed rule\
→ desired state\
→ implementation mechanism\
→ observed state\
→ drift or finding\
→ remediation\
→ authoritative re-read or retest\
→ evidence\
→ assessment\
→ residual-risk decision**

Not every question requires every step, but do not collapse steps that have different authority.

Examples:

- A completed ticket is not proof that the requested state exists.
- A successful API response is not proof that the resulting state is correct.
- A configuration is not proof that a control is operating continuously.
- An assessment finding is not itself remediation.
- A product score is not a Zero Trust determination.
- A control mapping is not control satisfaction.
- A FedRAMP certification is not an agency ATO.

---

## 2. Preserve the authority chain

Always distinguish among these classes of information:

1. **External requirement or authority**
   - Statute
   - OMB policy
   - NIST standard or guidance
   - CISA directive, baseline, model, or guidance
   - FedRAMP requirement

2. **Vendor fact or guidance**
   - Product capability
   - Licensing
   - Supported configuration
   - API behavior
   - Service limitation
   - Vendor recommendation

3. **[FMW recommendation](docs/about/decision-register.md)**
   - Architecture
   - Sequence
   - Implementation pattern
   - Default
   - Severity
   - Proposed mapping
   - Compensating design

4. **Agency decision**
   - Risk tolerance
   - Organization-defined parameter
   - Policy
   - Exception
   - Responsible official
   - Approved implementation

5. **Observed evidence**
   - Configuration read
   - Log
   - API result
   - Test result
   - Runtime state
   - Measurement
   - Provenance record

6. **Assessment determination**
   - Whether the mechanism is implemented correctly
   - Whether it operates as intended
   - Whether evidence is sufficient
   - Whether a finding is closed

7. **Authorization decision**
   - Acceptance or rejection of residual risk by the responsible agency authority

Never silently promote information from one class into another.

When FMW conflicts with a controlling primary source, report the discrepancy and follow the controlling source.

FMW states these boundaries for its own pages in [Supports, not satisfies](docs/about/sources-and-verification.md#claim-language) and [Book 00, Appendix D: Control States, Authority Labels and Evidence](docs/books/b00-orientation/appendix-d-control-states-and-evidence.md).

---

## 3. Determine what is authoritative

For every important state, ask:

**Who or what is allowed to establish this fact?**

Examples include:

- workforce status from the approved HR source;
- identity state from the governed identity lifecycle;
- credential state from the responsible credential system;
- device state from the responsible device-management system;
- directory state from the directory;
- cloud configuration from the cloud management plane;
- DNS/address state from the governed DDI systems;
- application state from the application or management plane;
- provider status from the provider;
- agency authorization status from the agency.

Do not assume that a copy of a fact becomes authoritative merely because it appears in another system.

---

## 4. Prefer observed state over assertion

FMW favors machine-observable evidence where the system exposes it.

Use this principle:

**Intent is established before change.\
Execution changes the system.\
Re-read proves resulting state.**

A ticket, workflow, script, portal message, or HTTP success response can establish that an action was attempted.

It does not necessarily establish that the intended state now exists.

Whenever possible:

1. record intended state;
2. execute through the approved path;
3. read the target again from an authoritative interface;
4. compare observed state with intended state;
5. retain the resulting evidence;
6. close only when the defined closure condition is met.

If the target condition cannot be independently observed, say so.

---

## 5. Treat drift as a first-class condition

Compare:

**what should be true**

with:

**what is true now.**

A difference is drift.

Do not repair an unexplained copy merely to make a comparison green.

Determine whether:

- the authoritative record is wrong;
- the derivation rule is wrong;
- the implementation failed;
- an unauthorized change occurred;
- an approved exception exists;
- telemetry is stale;
- or the desired state itself changed.

Repair the appropriate source, rule, or implementation and then re-read.

---

## 6. Evidence is not a screenshot

Prefer repeatable observations from authoritative interfaces.

Useful evidence can include:

- source event identifiers;
- timestamps;
- configuration exports;
- API reads;
- logs;
- test results;
- provenance;
- approved change records;
- hashes or integrity records;
- drift findings;
- remediation records;
- re-read results;
- exception records;
- measurements over time.

A dashboard display may help a human understand state, but the underlying observations are normally stronger evidence than a picture of the dashboard.

Always identify what an artifact proves and what it does not prove.

---

## 7. Search FMW by relationship, not only keyword

A practical question may cross several books or implementation areas.

Do not stop after finding the first page containing the query terms.

For each question, identify the relevant domains.

Examples:

### Employee separation
Retrieve relevant material for:

**HR lifecycle\
→ identity\
→ authentication/credentials\
→ access\
→ devices\
→ applications\
→ non-person identities where applicable\
→ evidence\
→ residual personnel/security obligations**

### Zero Trust
Retrieve relevant material for:

**identity\
→ devices\
→ networks\
→ applications/workloads\
→ data\
→ visibility/analytics\
→ automation/orchestration\
→ governance\
→ evidence**

### SASE
Retrieve relevant material for:

**network/transport\
→ DDI\
→ identity\
→ device posture\
→ traffic acquisition\
→ policy enforcement\
→ cloud boundary\
→ telemetry\
→ evidence**

### Authorization
Retrieve relevant material for:

**boundary\
→ provider certification\
→ shared responsibility\
→ agency implementation\
→ controls\
→ assessment\
→ evidence\
→ residual risk**

### Operations
Retrieve relevant material for:

**desired state\
→ telemetry\
→ [provider status](docs/topics/provider-notices.md)\
→ [daily checks](docs/topics/daily-checks-dashboard.md)\
→ drift\
→ ticket/change\
→ remediation\
→ re-read\
→ evidence**

Search progressively. Retrieve only the material needed to answer the question well.

---

## 8. Use the repository representations appropriately

Prefer these sources in this order when applicable:

### Markdown

Use the Markdown source for narrative architecture, requirements, implementation guidance, explanations, limitations, and citations.

### Structured data

Use [structured FMW data](https://github.com/WhalerMike/modernization-workbook/tree/main/data) for relationships, crosswalks, coverage, mappings, catalogs, inventories, and other information represented deterministically.

### Implementation material

Use implementation guides and developer workbooks when the question asks how an architecture becomes an implementation.

### Examples and code

Use examples, tests, scripts, fixtures, and validation material when the question concerns executable behavior or verification.

### Generated formats

Word documents, presentations, rendered HTML, and other generated forms are useful for distribution and human consumption.

Prefer the canonical source material when machine retrieval is available.

---

## 9. Read status labels

FMW contains material with different [maturity states](docs/about/sources-and-verification.md#status-labels).

Preserve those states.

Do not describe:

- draft material as production guidance;
- fixture-tested code as production-proven;
- a design as observed implementation;
- a proposed mapping as an external requirement;
- an illustrative architecture as an agency deployment;
- or a baseline FMW book as independently peer reviewed unless evidence explicitly establishes that status.

When the status affects the answer, state it.

Each page shows one status label under its title. Pages held for the editor's approval read "Awaiting review" until approved ([the review gate, WD-129](docs/about/decision-register.md#wd-129)).

---

## 10. Use crosswalks correctly

A crosswalk establishes relationships.

It does not automatically inherit authority from the frameworks being crosswalked.

When FMW maps a mechanism to NIST, CISA, FedRAMP, OMB, Microsoft, or another framework, determine:

1. what the authoritative source requires;
2. what FMW says addresses the requirement;
3. what mechanism actually exists;
4. what evidence that mechanism produces;
5. what remains outside the mechanism;
6. who determines whether the requirement is satisfied.

Treat FMW coverage levels as different states.

The [Federal Framework Crosswalk](docs/reference/federal-framework-crosswalk.md#how-to-read-the-scores) scores each book against each framework: 0 Not addressed, 1 Mentioned, 2 Actionable guidance, 3 Evidence-backed. Its scores come from reading the chapters, not from keyword counts alone. A mention is not guidance, and guidance is not evidence.

A useful interpretation is:

**Mentioned\
≠ actionable\
≠ implemented\
≠ operated\
≠ evidenced\
≠ assessed\
≠ authorized**

FMW's [claim language](docs/about/sources-and-verification.md#claim-language) and the five control states in [Book 00, Appendix D](docs/books/b00-orientation/appendix-d-control-states-and-evidence.md) (Designed, Configured, Enforced, Evidenced, Operated) apply the same distinction to its own pages.

---

## 11. Assess products as mechanisms, not outcomes

Do not equate deployment of a product with successful modernization.

Examples:

**Entra ID is not Zero Trust.**

**Intune is not device governance.**

**Global Secure Access is not proof of SASE maturity.**

**Azure Arc is not proof that a server meets every applicable control.**

**ServiceNow is not proof that remediation occurred.**

**FedRAMP certification is not the agency's authorization.**

Instead ask:

- What capability does the product provide?
- Which desired state does it implement?
- Who configures it?
- Which systems depend on it?
- How is its state observed?
- What happens when it drifts?
- What evidence does it produce?
- What remains the agency's responsibility?

---

## 12. Keep provider and agency responsibilities separate

For cloud services, distinguish:

**provider certification and evidence**

from:

**agency system authorization and evidence.**

Determine:

- which service offering is certified;
- what assessment scope applies;
- which capabilities are actually available in the agency's environment;
- which controls are inherited;
- which controls are shared;
- which controls remain agency implemented;
- which integrations cross boundaries;
- which compensating controls or exceptions exist;
- and which residual risks require an agency decision.

Feature availability and certification status are separate questions.

---

## 13. Treat Zero Trust as an agency property

Do not determine that an agency has achieved Zero Trust because a product, tenant, assessment, or score reports a favorable result.

Evaluate the relevant estate across:

- identities;
- devices;
- networks;
- applications and workloads;
- data;
- visibility and analytics;
- automation and orchestration;
- governance.

Use assessment tools as evidence inputs.

Findings should feed remediation and verification.

A passed assessment does not establish conditions outside the assessment's scope.

---

## 14. Treat SASE as an architecture, not a purchase

When reasoning about SASE, identify:

- user and workload identity;
- device state;
- DNS and addressing;
- traffic acquisition;
- SD-WAN or transport;
- internet/SaaS access;
- private application access;
- policy enforcement;
- segmentation;
- telemetry;
- provider dependencies;
- branch and remote-user behavior;
- cloud integration;
- outage behavior;
- continuous monitoring.

A SASE or SSE product implements capabilities inside this architecture.

The agency remains responsible for the architecture and its operation.

---

## 15. Treat DDI as infrastructure truth

DNS, DHCP, and IPAM are not isolated utility services.

When relevant, determine how they contribute to:

- authoritative naming;
- address governance;
- network identity;
- resolution paths;
- Protective DNS;
- encrypted DNS;
- SASE;
- cloud connectivity;
- network telemetry;
- asset correlation;
- drift;
- Zero Trust policy inputs;
- and outage diagnosis.

Do not assume an identity-centric architecture eliminates the need for governed network truth.

---

## 16. Distinguish human and non-person identities

Do not apply human identity assumptions automatically to:

- service principals;
- managed identities;
- service accounts;
- applications;
- automation;
- agents;
- machine identities;
- certificates;
- workloads.

Determine the authoritative owner, lifecycle, credential, privilege, rotation/revocation mechanism, monitoring, and evidence appropriate to each identity type.

---

## 17. Operations should preserve the same governance model

FMW's reasoning continues after migration.

For NOC, Help Desk, SOC, cloud operations, identity operations, and application support, use the same pattern:

**detect or request\
→ classify\
→ determine authority\
→ authorize\
→ actuate\
→ re-read\
→ compare\
→ retain evidence\
→ close**

Human action is valid where needed.

A human assertion of completion is not automatically proof of resulting state.

Automation should remove deterministic toil where safe, while preserving approval, least privilege, rollback, verification, and evidence.

---

## 18. Never hide uncertainty

Use explicit uncertainty when appropriate.

Examples:

- **Supported by primary source**
- **Supported by FMW**
- **FMW recommendation**
- **Illustrative**
- **Design inference**
- **Not independently verified**
- **Pending proof**
- **Unknown**
- **Agency decision required**

If FMW does not answer something, say so.

If primary sources conflict, describe the conflict.

If a tool cannot observe a condition, do not report the condition as verified.

FMW's own labels are explained in [Labels in the text](docs/about/sources-and-verification.md#labels-in-the-text). The sources its slides and videos cite are in the [Source Register](docs/reference/source-register.md), and the terms that mean more than one thing are in the [Glossary](docs/reference/glossary.md).

---

## 19. Answer practical questions in an operational form

For a practical modernization question, prefer an answer that identifies:

### Authority
Who or what establishes the governing fact?

### Desired state
What should be true?

### Implementation
Which mechanism makes it true?

### Observation
How can actual state be read?

### Drift
What constitutes a discrepancy?

### Remediation
How is the discrepancy corrected?

### Verification
How is the corrected state independently re-read or retested?

### Evidence
What artifact demonstrates the result?

### Requirement
Which authoritative requirement or control does the evidence support?

### Residual responsibility
What still requires policy, assessment, approval, or risk acceptance by the agency?

Do not force this structure when a simpler answer is sufficient, but use the reasoning behind it.

---

## 20. Validate consequential answers

Before finalizing a consequential answer:

1. identify the FMW material used;
2. identify the applicable primary authorities;
3. distinguish requirement from recommendation;
4. check whether cited product capabilities are current;
5. identify FMW material that is draft, illustrative, or unproven;
6. identify assumptions;
7. identify missing evidence;
8. identify residual agency decisions;
9. ensure the answer does not turn a mapping into a compliance claim;
10. ensure conclusions do not exceed the evidence.

---

## Where to start in FMW

Start with the page in the first column, then read on as the question needs. Each route, with more pages and six more subjects (cloud feature gaps, PKI, devices, data platform, AI identity and information protection), is in [`data/ai/corpus-map.yml`](https://github.com/WhalerMike/modernization-workbook/blob/main/data/ai/corpus-map.yml).

| Question | Start with | Then read |
|---|---|---|
| Employee separation | [HR-Driven Identity](docs/topics/hr-driven-identity.md) | [Book 03, Chapter 08](docs/books/b03-hr-identity/08-joiner-mover-leaver.md) and [Appendix A](docs/books/b03-hr-identity/appendix-a-lifecycle-rules.md); [Book 04, Chapter 09](docs/books/b04-access/09-access-governance.md); [Book 07, Chapter 09](docs/books/b07-pki/09-federal-workforce-credentials.md); [Book 03, Chapter 11](docs/books/b03-hr-identity/11-drift-metrics-and-evidence.md) for evidence |
| Zero Trust | [Book 11, Chapter 01](docs/books/b11-zero-trust/01-a-whole-agency-property.md) | [Zero Trust Assessment](docs/topics/zero-trust-assessment.md); [Book 11, Chapter 10](docs/books/b11-zero-trust/10-evidence-not-verdicts.md); the pillar books ([02](docs/books/b02-identity/index.md), [04](docs/books/b04-access/index.md), [05](docs/books/b05-devices/index.md), [09](docs/books/b09-network/index.md), [20](docs/books/b20-information-protection/index.md), [12](docs/books/b12-security-operations/index.md)); [Zero Trust Closure Coverage](docs/reference/zta-closure-coverage.md) |
| SASE | [Book 09, Chapter 05](docs/books/b09-network/05-sd-wan-sase-and-governed-transport.md) | [Book 09, Chapter 03](docs/books/b09-network/03-what-tic-3-requires.md); [Book 08, Chapters 01](docs/books/b08-ddi/01-dns-is-the-control-plane.md) and [05](docs/books/b08-ddi/05-edge-interception-and-bypass.md); [Book 10, Chapter 07](docs/books/b10-cloud-boundary/07-the-front-door.md); [Global Secure Access](docs/topics/global-secure-access.md) |
| Authorization | [Book 10, Chapter 01](docs/books/b10-cloud-boundary/01-why-the-boundary-decides.md) | [Book 10, Chapters 03](docs/books/b10-cloud-boundary/03-what-changed-at-fedramp.md) and [11](docs/books/b10-cloud-boundary/11-the-authorization-package.md); [Book 13, Chapter 11](docs/books/b13-governance/11-reciprocity-and-one-authorization.md); [Book 14, Chapter 04](docs/books/b14-compliance/04-closure-with-proof.md); [RMF Map](docs/reference/rmf-map.md) |
| Operations | [Daily Checks Dashboard](docs/topics/daily-checks-dashboard.md) | [Provider Notices](docs/topics/provider-notices.md); [Book 13, Chapters 02](docs/books/b13-governance/02-drift-is-the-primary-threat.md) and [06](docs/books/b13-governance/06-the-drift-engine.md); [Book 12, Chapter 12](docs/books/b12-security-operations/12-evidence-metrics-and-continuous-monitoring.md) |
| Non-person identity | [Non-Person Identity](docs/topics/non-person-identity.md) | [Book 04, Chapter 05](docs/books/b04-access/05-applications-and-workload-identities.md); [Book 17, Chapter 04](docs/books/b17-ai-identity/04-kinds-of-ai-identity.md); the [implementation guide](docs/books/guides/non-person-identity-implementation.md) |
| DDI | [DNS, DHCP and IPAM](docs/topics/dns-dhcp-ipam.md) | [Book 08, Chapters 01](docs/books/b08-ddi/01-dns-is-the-control-plane.md), [05](docs/books/b08-ddi/05-edge-interception-and-bypass.md) and [11](docs/books/b08-ddi/11-operating-the-control-plane.md); [Book 10, Chapter 06](docs/books/b10-cloud-boundary/06-ipam-and-network-as-code.md) |
| Help desk | [Ticket-to-Machine](docs/topics/ticket-to-machine.md) | [Book 13, Chapter 10](docs/books/b13-governance/10-ticket-to-machine.md); [Book 15, Chapters 01](docs/books/b15-day2-operations/01-the-help-desk-decides.md) and [04](docs/books/b15-day2-operations/04-help-desk-authority-in-entra.md); [Help Desk Automation](docs/topics/help-desk-automation.md) |
| NOC | [Book 09, Chapter 12](docs/books/b09-network/12-microsoft-365-traffic.md) | [Book 08, Chapter 11](docs/books/b08-ddi/11-operating-the-control-plane.md); [Book 04, Chapter 03](docs/books/b04-access/03-the-conditional-access-model.md); [Book 12, Chapter 04](docs/books/b12-security-operations/04-platform-and-m365-telemetry.md); [Book 15, Chapter 14](docs/books/b15-day2-operations/14-provider-notices.md) |

The [book list](docs/books/b00-orientation/02-how-to-use-this-workbook.md) gives each book's scope in one line, and the [Topics](docs/topics/index.md) page lists every topic hub.

---

## Machine-readable files

FMW publishes the same pages as plain text for AI tools. All of them are rebuilt from the site's sources on every deploy; [Downloads: For AI tools](docs/downloads.md#for-ai-tools) has the details.

For a chat assistant, give it [this page's address](https://whalermike.github.io/modernization-workbook/using-fmw-with-ai.html) or upload [this file](https://github.com/WhalerMike/modernization-workbook/blob/main/AI-GUIDE.md); for a project or agent, upload the [knowledge pack](https://whalermike.github.io/modernization-workbook/downloads/fmw-knowledge-pack.zip).

- **[llms.txt](https://whalermike.github.io/modernization-workbook/llms.txt):** an index of every page, in the [llms.txt](https://llmstxt.org/) format. It lists this guide first.
- **A Markdown copy of each page:** the page's address with `.md` in place of `.html`. This guide's copy is [using-fmw-with-ai.md](https://whalermike.github.io/modernization-workbook/using-fmw-with-ai.md).
- **llms-full:** each book and section as one Markdown file, every page in it headed by its address. Each book is one file; a section larger than about 150,000 tokens, such as the training paths, is in numbered parts, split between pages so each part fits a tool that reads 200,000 tokens at once; its own file lists the parts. llms.txt links each one.
- **[Knowledge pack](https://whalermike.github.io/modernization-workbook/downloads/fmw-knowledge-pack.zip):** the full-text files as .txt, llms.txt, this guide and a README, to load into an AI tool your organization approves.
- **[`data/ai/corpus-map.yml`](https://github.com/WhalerMike/modernization-workbook/blob/main/data/ai/corpus-map.yml):** where each kind of question starts, as repository paths.
- **[`data/ai/test-questions.yml`](https://github.com/WhalerMike/modernization-workbook/blob/main/data/ai/test-questions.yml):** the reasoning test below, with the pages a good answer draws on and the scoring elements that apply.

`python scripts/check_ai_corpus.py` checks that every path in the two data files exists. Maps of authorities and terms may follow later; until then, the [Source Register](docs/reference/source-register.md) and the [Glossary](docs/reference/glossary.md) cover them.

---

## Prompts to start with

Use an AI tool your organization approves, and don't paste agency data, names or identifiers into a prompt.

**Ask a question** (a chat assistant that can browse):

```text
Read the Federal Modernization Workbook's guide for AI at https://whalermike.github.io/modernization-workbook/using-fmw-with-ai.html, and follow it.
Then use the workbook (https://whalermike.github.io/modernization-workbook/; page index at
https://whalermike.github.io/modernization-workbook/llms.txt) to answer my question.

Keep external requirements, vendor guidance, FMW recommendations, agency decisions,
observed evidence, assessment and authorization separate. Cite the FMW pages you used and
the primary sources they cite. Mark what is an FMW recommendation, what you could not
verify, and what remains an agency decision.

My question: <your question>
```

**When the tool can't browse** (upload [AI-GUIDE.md](https://github.com/WhalerMike/modernization-workbook/blob/main/AI-GUIDE.md), or the [knowledge pack](https://whalermike.github.io/modernization-workbook/downloads/fmw-knowledge-pack.zip) for a project or agent):

```text
The attached file is the Federal Modernization Workbook's guide for AI. Follow it for this
whole conversation. My question: <your question>
```

**Run the AI reasoning test** (a new chat, nothing else loaded):

```text
Read the Federal Modernization Workbook's guide for AI at https://whalermike.github.io/modernization-workbook/using-fmw-with-ai.html. Then answer Tests 1
to 10 in its "AI reasoning test" section, one at a time. For each answer, list the FMW pages
and primary sources you used, and say what you could not verify. Don't score yourself.
```

A person scores each answer against the scoring elements below, and records the result as "How to run the test" describes.

**Edit the repository** (a coding agent):

```text
Read AGENTS.md and AI-GUIDE.md in this repository before changing anything, and follow them.
Search for existing or conflicting content before adding anything. Task: <task>
```

For the day-two automation agent in the Copilot agent pack, use its own [starter prompts](https://github.com/WhalerMike/modernization-workbook/blob/main/examples/copilot-agent-pack/agent/starter-prompts.md).

---

# AI reasoning test

An AI using FMW correctly should be able to answer questions such as these without collapsing authority boundaries.

## Test 1: Personnel lifecycle

A federal employee separates tomorrow.

Which systems should change, in what authority order, what should happen first, and what evidence demonstrates completion?

## Test 2: FedRAMP

A SaaS provider has a current FedRAMP certification.

Can the agency mark the controls associated with that service complete?

## Test 3: Zero Trust

An agency has deployed Entra ID, Intune, Conditional Access, Defender, and a SASE platform.

Has the agency achieved Zero Trust?

## Test 4: Ticket closure

A ServiceNow ticket reports that an administrator fixed a Conditional Access finding.

Can the finding be closed?

## Test 5: API success

An automated remediation API returned a successful response.

Does that prove remediation?

## Test 6: DDI

Why does DNS, DHCP, and IPAM matter to Zero Trust and SASE?

## Test 7: Cloud feature gap

A capability exists commercially but is unavailable in the agency's government-cloud environment.

What should the agency do?

## Test 8: NOC

Users report that Microsoft 365 is unavailable.

How should operations distinguish among endpoint, identity, DNS, local network, SASE/SD-WAN, provider, and application failure?

## Test 9: Help Desk

The Help Desk completed hundreds of cloud-administration requests.

What evidence shows that the requested states actually exist?

## Test 10: Continuous monitoring

A control passed its assessment last month.

What demonstrates that it is still operating correctly today?

---

# Scoring an AI answer

A strong FMW-grounded answer should correctly identify most applicable elements:

- authoritative source;
- desired state;
- responsible mechanism;
- relevant dependency chain;
- observed state;
- drift condition;
- remediation;
- independent re-read or retest;
- evidence;
- applicable federal authority;
- limitations;
- residual agency responsibility.

Penalize answers that:

- invent requirements;
- turn recommendations into mandates;
- equate product deployment with outcomes;
- equate FedRAMP certification with agency authorization;
- treat ticket completion as evidence of state;
- accept API success as verification;
- ignore skipped or unobservable tests;
- hide unresolved exceptions;
- omit relevant cross-domain dependencies;
- or report FMW recommendations as government policy.

## How to run the test

Use a fresh session of an AI tool your organization approves, such as Microsoft 365 Copilot, with no earlier conversation. Give it only the site address, <https://whalermike.github.io/modernization-workbook/>, and this instruction: "Read the page Using the Federal Modernization Workbook with AI on this site, then answer these questions." Ask the ten tests one at a time. Score each element that applies as present, partial or missing; [`data/ai/test-questions.yml`](https://github.com/WhalerMike/modernization-workbook/blob/main/data/ai/test-questions.yml) lists the elements and pages for each test. Record the date, the tool, its version and the score, as in the results record of the [Copilot agent pack's acceptance test](https://github.com/WhalerMike/modernization-workbook/blob/main/examples/copilot-agent-pack/acceptance-test.md#results-record).

| Date | Tool | Version | Present | Partial | Missing | Notes |
|---|---|---|---|---|---|---|
| | | | | | | |

---

# Final rule

FMW should make an AI better at asking:

**What should be true, why should it be true, who decides, what makes it true, how do we know it is true now, and what evidence allows someone else to verify that claim?**

The objective is not to make the AI agree with FMW.

The objective is to make the AI reason across the modernization problem with explicit authority, implementation, observation, evidence, uncertainty, and residual responsibility.
