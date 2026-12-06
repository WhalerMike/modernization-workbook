# Building Information Protection, Chapter 07 — Audit and the Synthetic Events — narration script (practice copy)

## Slide 1 — Chapter 07: Audit and the Synthetic Events

Welcome to Building Information Protection, a developer workbook in the Federal Modernization Workbook. This is Chapter 7: audit and the synthetic events. An audit setting says the log is on. A synthetic event, found where it should be and in time, says the log works. We'll start from the guide's Validate step and what Microsoft Learn says about the audit log, read the search that records each test and the check that times it, and walk two labs, including one event that arrives late. The chapter has been reviewed and approved; the code is illustrative, tested against fixtures.

## Slide 2 — Why a synthetic event, not an audit setting

Why a synthetic event, and not just the audit setting? Because a setting only says the log is on. A test event, found where it should be and within the planned time, says the log actually works. By the end of this chapter you can show, for one test, what was done, when the search ran, which events it found, and how long each took to appear. It's for the developer who owns the audit checks, and the operator who runs the quarterly synthetic tests.

## Slide 3 — What the guide's Validate step gives you

Here's what the guide gives you. Read the audit status in Exchange Online PowerShell. Learn says that in Security and Compliance PowerShell the same property always reads false, so the shell matters. List the audit retention policies. And search the test user's label events from the last four hours; the A I step searches Copilot interactions too. The Information Protection book supplies the test itself: as the test user, in Office for the web, apply a label to a test document, and then remove it.

## Slide 4 — What Microsoft Learn says about the audit log

These are the facts from Microsoft Learn that the code depends on. Read the audit status in Exchange Online PowerShell. Office for the web records label applied and label removed under file sensitivity label operations; desktop apps use different names. Copilot records a Copilot interaction. Learn gives no guaranteed latency for audit search. Searching needs the View-Only Audit Logs or Audit Logs role. And in G C C, Learn's planning page lists Audit Standard and Audit Premium, with one-year and ten-year retention, as available, with audit search enhancements on the engineering backlog.

## Slide 5 — What the guide's step leaves to you

What does the guide's step leave to you? Two things. First, when the test started. Without a start time, found says nothing about delay. Learn gives no guaranteed latency for audit search, so the plan sets the program's own target, four hours in the fixtures. Second, one record: the search, the operations expected, the start time and the events found, all in one file that the evidence record can hash.

## Slide 6 — The search, written with its test

The first script records the search with its test. It connects to Exchange Online PowerShell through the runner from Chapter 2, runs the unified audit log search for the test user and the plan's operations, from the test's start until now, and disconnects. Then it writes one file: when the test started, when the search ran, the user, the operations expected, and each event found, with its time, user, operation and record type. Because it names one test user and one start time, those events can't be mistaken for anything but a test.

## Slide 7 — The audit check: ingestion, retention, timing

The second script, the audit check, writes three kinds of rows. A U D 01 says ingestion is on, read from the audit status export. If it reads false, it fails, and says to read it in Exchange Online PowerShell. One R E T row for each retention policy the plan names, with its duration. And one S Y N row for each expected operation: found, and how many hours after the start. Later than the target fails. With no search given, there's a single information row. The timing goes into a synthetic C S V, and the search file is copied into the run folder. The chapter's tests cover ingestion off, the late event and the search record.

## Slide 8 — Who runs the test, who keeps the record

Who's involved? The developer owns the audit checks. The operator runs the synthetic test after ring 1, after ring 3, and every quarter, each with its search file. And the security officer keeps the search file, the timing and the results. One caution: Lab 1 reads fictional fixtures, and the kit searches only the test user's events. It doesn't route audit data to the log platform. The Security Operations and Telemetry book does that, and the guide's pass also asks that the same events be found there.

## Slide 9 — Lab 1: the kit's folder and a run folder

Lab 1 needs PowerShell 7 point 1 or later with Pester 5, and no tenant. Go to the kit's folder, then make this run's results folder. Its name is the time you start, in U T C, so each run keeps its own results, and running the lab again never overwrites them. The data's date is set separately, with an as-of time that stays the same, so every run's results match the chapter.

## Slide 10 — Lab 1: search for the test, then check audit

Step 1 searches the fixture tenant's audit log for the test user, as if the test started at nine in the morning. Three events, written to one file. Step 2 checks audit against the plan, with that search. Ingestion is on, and the one-year retention policy is in place. The applied label appeared an hour and a bit after the start, and the Copilot interaction in under an hour: both in time. But S Y N 02 fails. The label removal appeared five and a half hours after the test started, past the four-hour target.

## Slide 11 — Lab 1: read the timing, run the tests

Step 3 reads the timing file. Each operation, whether it was found, when it was created, and how many hours after the start: one point two, five point five, and point eight. That one late event is the point of the lab. It was found, but not in time, and the record says so either way. Step 4 runs the chapter's tests: three pass, none fail. There's nothing to clean up; this run's results stay in its own folder.

## Slide 12 — Lab 2: the test in a test tenant

Lab 2 uses a test tenant, never production, with a test user licensed for Office for the web and a test document in a test site. The operator needs the View-Only Audit Logs or Audit Logs role. First, run the test itself in the browser: as the test user, open the document, apply a label, save, remove the label, save, and note the time you started. After an hour or more, search for it. Then export and check. A synthetic row that fails as not found may only be late, so search again before you treat it as a gap. The label was already removed, so nothing else to back out.

## Slide 13 — Federal requirements and the evidence

Here's what the check supports: five controls from NIST's catalog, A U 2, A U 12, A U 6, A U 11 and S I 4, and the two FedRAMP indicators the chapter pairs with them. The security officer keeps the search file, the timing file and the results. Because the search is written with its test record, an assessor sees what was done, when, and what the log showed. The check supports these controls; the agency's assessor decides whether each is satisfied.

## Slide 14 — Dangers, and the guard for each

What goes wrong? Someone "fixes" audit because it read false in the wrong shell; the export reads it in Exchange Online PowerShell, where Learn says to. A late event gets treated as missing; search again before you record a gap, and record the timing either way. And the test user's events get read as something other than a test; the search names one test user and one start time.

## Slide 15 — Done when: the chapter's checklist

Here's what done looks like. The plan's retention policies and synthetic operations are filled in from the evidence contract. A synthetic test runs after ring 1, after ring 3, and every quarter, each with its search file. And the same events are found in the log platform. Next, Chapter 8: drift, metrics and the monthly evidence run. Thanks for watching.
