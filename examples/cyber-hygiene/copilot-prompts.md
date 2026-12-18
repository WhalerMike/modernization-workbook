# Copilot prompts for the Cyber Hygiene attestation

Use these prompts at work to turn each team's export into the source file the kit reads, and to draft the change reasons. Each prompt is ready to copy. Paste it into Copilot, then paste what it asks for.

The kit reads CSV files in the columns of [`templates/exposed-scope.template.csv`](templates/exposed-scope.template.csv): `type,value,owner,source,hosting,system,notes`.

## Before you use Copilot

- **Use only your agency's approved tools.** Use Microsoft 365 Copilot Chat signed in with your work account. If your license shows a Work and Web choice, choose Work. Never use a personal account, a personal repository or a public repository.
- **Check what your agency allows.** A list of the agency's public addresses and domains is a map of its attack surface. Ask your ISSO before you paste any of it into Copilot.
- **Copilot drafts. You decide.** A suggestion is not an inventory, an approval or evidence. The owner named on each row checks it; the CISO, or the official the CISO names, approves the list.
- **Nothing comes back to the public workbook.** Your source files, lists and evidence stay inside your agency.

## Prompt 1: turn a firewall or IPAM export into a source file

```text
Convert the export below into CSV with exactly these columns: type,value,owner,source,hosting,system,notes.
Rules: one row per public address or CIDR range; type is ip; leave out private addresses
(10.0.0.0/8, 172.16.0.0/12, 192.168.0.0/16, 100.64.0.0/10, fc00::/7) and list them separately
after the CSV; owner is <owner team>; source is <system the export came from>; hosting is agency
unless the export says a provider or contractor hosts it; put the rule or object name in system.
Don't invent addresses, and don't merge rows. Export:
[paste the export]
```

## Prompt 2: turn a registrar or DNS zone list into a source file

```text
Convert the list below into CSV with exactly these columns: type,value,owner,source,hosting,system,notes.
Rules: one row per registered domain the agency owns, type domain, lowercase, no trailing dot;
list host names (names under a domain, such as www or portal) as type hostname instead; owner is
<owner team>; source is <registrar or DNS system>; hosting is agency. Flag, after the CSV, any
domain that looks parked, redirect-only or expired, so a person can decide whether it stays. List:
[paste the list]
```

## Prompt 3: draft the reasons for this quarter's changes

```text
Below are this quarter's additions and removals (changes.csv from the attestation kit) and the
change tickets that touched our internet-facing systems. For each row, draft one CSV row with the
columns type,value,reason,change,approvedOn. Use only what the tickets say; where no ticket
matches, write <no ticket found> in change and leave reason empty for the owner to fill.
Changes:
[paste changes.csv]
Tickets (number, date, summary):
[paste the ticket list]
```
