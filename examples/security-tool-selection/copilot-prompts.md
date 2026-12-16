# Prompts for filling the kit's inputs at work

Use these in Microsoft 365 Copilot Chat at work, with the agency's own documents. Paste the answer into the template, check every line yourself, and keep the filled file inside the agency's boundary. Copilot drafts. The CISO, the platform owner and the authorizing official decide.

## The tool register (`templates/tools.csv`)

> From the attached contract list and product inventory, list each security tool as CSV with the columns tool, vendor, function, status, owner, renewal, noticeBy, servicePlans. Use these function values only: endpoint-detection, email-security, identity-threat, cloud-app-security, data-protection, insider-risk, siem, vulnerability-management, cloud-posture, privileged-access. status is active, off or retired. Write dates as yyyy-mm-dd. Leave a value empty when the documents don't give it.

## The requirement record (`templates/requirement.json`)

> From the attached security plan and incident reports, draft requirements for the function I name. For each one give an ID, what it must do, must or should, its source (a control, a memorandum or a signed risk), how to test it and a pass mark. Don't name any product or vendor. Mark a requirement "must" only when a source in the documents supports it. Write "UNKNOWN" for a pass mark the documents don't give.

> Read this requirement record as someone who doesn't know which product the team prefers. Which lines could only one product pass? Quote each one and suggest neutral wording.

## The pilot plan (`templates/pilot.json`)

> From the attached requirement record, list each "must" that has no test in the attached pilot plan.

## The cost table (`templates/costs.csv`)

> From the attached quotes and contracts, list each cost as CSV with the columns tool, item, year, amount, basis. item is license, ingestion, servers, training, staff or exit. basis is quote, contract, renewal, measured or estimate. Use the renewal price for years 2 and 3, not the first-year price, and flag any year the documents don't price. Write amounts without commas.

## The old tool's rules (`templates/rules.csv`)

> From the attached rule export, list each enabled rule as CSV with the columns rule, lastAlert, decision, reason, testedOn. Leave decision, reason and testedOn empty. Sort by lastAlert, oldest first.

## Reading a run

> Here is `results.csv` from the kit's coverage check. Group the uncovered devices by the likely cause the attached explanations give. Don't guess a cause for a device with no explanation.

> Here is our draft decision record. What is the strongest honest argument for the option we didn't choose, using only the attached results?
