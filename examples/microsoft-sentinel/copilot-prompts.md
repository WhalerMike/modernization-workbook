# Prompts for filling the kit's inputs at work

Use these in Microsoft 365 Copilot Chat at work, with the agency's own documents. Paste the answer into the template, check every line yourself, and keep the filled file inside the agency's boundary. Copilot drafts. The CISO, the records officer and the detection engineer decide.

## The source register (`templates/source-register.csv`)

> From the attached system inventory and logging plan, list each log source as CSV with the columns Source, Table, AnalyticsDays, TotalDays, MaxSilence, Owner, Rules, Activities, Evidence. Write MaxSilence as minutes, hours or days, such as 30m, 4h or 1d. Owner is a role, not a person. Leave a value empty when the documents don't give it. Don't guess a table name.

> The attached file lists ten logging activities, (a) to (j). For each source on the attached register, suggest which activities its records show. Quote the part of the product's documentation that supports each one. Leave Activities empty where you can't quote support.

## The written reasons (`templates/explanations.csv`)

> From the attached results.csv, list each failed TB row as CSV with the columns item, reason, record, reviewBy. Put the table name in item. Leave the other columns empty for the owner to fill.

## The access list (`templates/access.csv`)

> From the attached access.csv written by the kit, list each principal that can change the workspace. For each one, find the ticket or role description in the attached documents that explains it. Write "UNKNOWN" where the documents don't explain it.

## The reductions (`templates/cuts.csv`)

> From the attached change records, list each change that reduced what we collect or keep as CSV with the columns id, table, action, madeOn, change, agreedBy. Write dates as yyyy-mm-dd. Leave agreedBy empty unless the record names the detection engineer's approval.

## A rule's description

> Read this KQL query. In two sentences, say what it finds and one normal activity that could set it off. Don't say it is accurate.

## Reading a run

> Here is results.csv from the kit's rules check. Group the failures by what has to happen next: deploy the library, ask who changed the rule, or run a test. Don't suggest turning a rule off.

> Here is drift.csv from this month's run, and our change log. Which changes have no record? Draft one question for each owner.
