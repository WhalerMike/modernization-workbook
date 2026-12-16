#!/usr/bin/env python3
"""Write the sample rule library and this kit's fixtures: one fictional agency (contoso.example), three dates.

October 5, 2026: the first look at a workspace nobody has tended. November 30: the same workspace after the
gates. December 14: two weeks later, with changes. Every person, ID, volume and date is invented. The files in
workspace-*/ have the shape of the responses Microsoft Learn documents for each read in config/calls.json.

Four rule queries are read from Book 12, so run this in the repository. From examples/microsoft-sentinel:

    python tests/fixtures/make_fixtures.py
"""
import copy
import csv
import json
import re
import subprocess
from pathlib import Path

FX = Path(__file__).resolve().parent
KIT = FX.parents[1]
B12 = KIT.parents[1] / "docs/books/b12-security-operations"
SUB = "00000000-0000-4000-8000-00000000005b"
WS = f"/subscriptions/{SUB}/resourceGroups/rg-security/providers/Microsoft.OperationalInsights/workspaces/contoso-sentinel"
SI = WS + "/providers/Microsoft.SecurityInsights"


def js(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8", newline="\n")


def table(name, columns, rows):
    path = FX / "case" / name
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(columns.split())
        w.writerows(rows)


def book(page, first):
    """A query from Book 12, found by its first comment line."""
    text = (B12 / page).read_text(encoding="utf-8")
    return re.search(r"```kql\n(// " + first + r" .*?)\n```", text, re.S).group(1)


# --------------------------------------------------------------------------- the rule library (Ch 05)
C11 = "11-detection-engineering-and-response.md"
APB = "appendix-b-identity-and-application-detections.md"
Q19 = """// FMP-DET-19 NTLM after the block date (after Book 06, Runbook R09). Schedule: every 1h, lookback 1h.
SecurityEvent
| where EventID == 4624 and LogonType == 3
| where AuthenticationPackageName == "NTLM"
| summarize Logons = count(), LastSeen = max(TimeGenerated) by Computer, Account, IpAddress, WorkstationName"""
Q21 = """// FMP-DET-21 Sign-in from an address on an active indicator. Schedule: every 1h, lookback 14d for indicators.
let Addresses = ThreatIntelIndicators
    | summarize arg_max(TimeGenerated, *) by Id
    | where IsActive and not(IsDeleted) and ObservableKey == "ipv4-addr:value"
    | project Id, Confidence, ObservableValue;
SigninLogs
| where TimeGenerated > ago(1h)
| join kind = inner Addresses on $left.IPAddress == $right.ObservableValue
| project TimeGenerated, UserPrincipalName, IPAddress, ResultType, Indicator = Id, Confidence"""
Q22 = """// FMP-DET-22 Tenant auditing turned off. Schedule: every 1h, lookback 1h.
OfficeActivity
| where Operation == "Set-AdminAuditLogConfig"
| where Parameters has "UnifiedAuditLogIngestionEnabled" and Parameters has "False"
| project TimeGenerated, UserId, Operation, Parameters"""
Q23 = """// FMP-DET-23 Diagnostic setting deleted. Schedule: every 1h, lookback 1h.
AzureActivity
| where OperationNameValue =~ "Microsoft.Insights/diagnosticSettings/delete"
| summarize arg_max(TimeGenerated, *) by CorrelationId
| project TimeGenerated, Caller, CallerIpAddress, ActivityStatusValue, _ResourceId"""

ACCOUNT = ("Account", "FullName")
IP = ("IP", "Address")
RULES = [
    ("01", "Impossible travel", "Medium", "PT1H", "P1D", ["InitialAccess"], ["SigninLogs"], [], book(C11, "FMP-DET-01"),
     [(*ACCOUNT, "UserPrincipalName"), (*IP, "IPAddress")]),
    ("11", "Privileged role activation outside hours", "Medium", "PT5M", "PT5M", ["PrivilegeEscalation"], ["AuditLogs"], [],
     book(C11, "FMP-DET-11"), [(*ACCOUNT, "Initiator")]),
    ("15", "DNS beaconing", "Medium", "PT1H", "PT1H", ["CommandAndControl"], ["Syslog"], ["_Im_Dns"], book(C11, "FMP-DET-15"),
     [(*IP, "SrcIpAddr")]),
    ("19", "NTLM after the block date", "Medium", "PT1H", "PT1H", ["LateralMovement"], ["SecurityEvent"], [], Q19,
     [("Host", "FullName", "Computer"), (*IP, "IpAddress")]),
    ("21", "Sign-in from a known bad address", "High", "PT1H", "P14D", ["InitialAccess"], ["SigninLogs", "ThreatIntelIndicators"], [], Q21,
     [(*ACCOUNT, "UserPrincipalName"), (*IP, "IPAddress")]),
    ("22", "Tenant auditing turned off", "High", "PT1H", "PT1H", ["DefenseEvasion"], ["OfficeActivity"], [], Q22, [(*ACCOUNT, "UserId")]),
    ("23", "Diagnostic setting deleted", "High", "PT1H", "PT1H", ["DefenseEvasion"], ["AzureActivity"], [], Q23, [(*IP, "CallerIpAddress")]),
    ("38", "User at high risk or confirmed compromised", "High", "PT15M", "PT1H", ["CredentialAccess"], ["AADRiskyUsers"], [],
     book(APB, "FMP-DET-38"), [(*ACCOUNT, "UserPrincipalName")]),
]
library = []
for no, title, sev, freq, period, tactics, tables, funcs, query, ents in RULES:
    r = {"id": f"FMP-DET-{no}", "name": f"de700000-0000-4000-8000-0000000000{no}", "kind": "Scheduled", "tables": tables}
    if funcs:
        r["functions"] = funcs
    r["properties"] = {
        "displayName": f"FMP-DET-{no} {title}", "description": f"{title}. Owner: detection engineer.",
        "severity": sev, "enabled": True, "query": query, "queryFrequency": freq, "queryPeriod": period,
        "triggerOperator": "GreaterThan", "triggerThreshold": 0, "suppressionEnabled": False, "suppressionDuration": "PT5H",
        "tactics": tactics,
        "entityMappings": [{"entityType": t, "fieldMappings": [{"identifier": i, "columnName": c}]} for t, i, c in ents],
        "incidentConfiguration": {"createIncident": True}}
    library.append(r)
    js(KIT / f"rules/FMP-DET-{no}.json", r)


# --------------------------------------------------------------------------- the workspace on three dates
def deployed(rule, **change):
    """A library rule as the API returns it: more properties, and durations written another way."""
    p = copy.deepcopy(rule["properties"])
    if p["queryPeriod"] == "P1D":
        p["queryPeriod"] = "PT24H"
    p["query"] = p["query"].replace("\n", "\r\n")
    p.update({"alertRuleTemplateName": None, "eventGroupingSettings": {"aggregationKind": "SingleAlert"}, "lastModifiedUtc": "2026-09-01T14:00:00Z"})
    p["incidentConfiguration"]["groupingConfiguration"] = {"enabled": False, "reopenClosedIncident": False, "lookbackDuration": "PT5H", "matchingMethod": "AllEntities"}
    p.update(change)
    return {"id": f"{SI}/alertRules/{rule['name']}", "name": rule["name"], "type": "Microsoft.SecurityInsights/alertRules", "kind": rule["kind"], "properties": p}


def own(name, kind, title, modified, enabled=True, template=None):
    return {"id": f"{SI}/alertRules/{name}", "name": name, "type": "Microsoft.SecurityInsights/alertRules", "kind": kind,
            "properties": {"displayName": title, "enabled": enabled, "alertRuleTemplateName": template, "severity": "Medium", "lastModifiedUtc": modified}}


def role(n, principal, kind, role_id):
    return {"id": f"{WS}/providers/Microsoft.Authorization/roleAssignments/{n}", "name": n, "type": "Microsoft.Authorization/roleAssignments",
            "properties": {"principalId": principal, "principalType": kind, "scope": WS,
                           "roleDefinitionId": f"/subscriptions/{SUB}/providers/Microsoft.Authorization/roleDefinitions/{role_id}"}}


def automation(n, order, title, prop, values, action="RunPlaybook"):
    return {"id": f"{SI}/automationRules/{n}", "name": n, "type": "Microsoft.SecurityInsights/automationRules",
            "properties": {"displayName": title, "order": order, "triggeringLogic": {
                "isEnabled": True, "triggersOn": "Incidents", "triggersWhen": "Created",
                "conditions": [{"conditionType": "Property", "conditionProperties": {"propertyName": prop, "operator": "Contains", "propertyValues": values}}]},
                "actions": [{"order": 1, "actionType": action}]}}


P = {k: f"00000000-0000-4000-8000-0000000000{v}" for k, v in {"owners": "a1", "deploy": "a2", "soc": "a3", "contractor": "a4", "kit": "a5"}.items()}
OWNER, CONTRIB, S_CONTRIB, S_READ, S_RESP = (
    "8e3af657-a8ff-443c-a75c-2fe8c4bcb635", "b24988ac-6180-42a0-ab88-20f7382dd24c", "ab8e14d6-4a74-4a29-9ba8-549422addade",
    "8d289c81-5878-46d4-8554-54e1e3d8b5cb", "3e150937-b8fe-4cfb-8069-0eaf05ecd056")
ACCESS = [role("r1", P["owners"], "Group", OWNER), role("r2", P["deploy"], "ServicePrincipal", S_CONTRIB), role("r3", P["soc"], "Group", S_RESP)]
EVIDENCE = ["SigninLogs", "AuditLogs", "AzureActivity", "OfficeActivity"]
LOGS = ["AADRiskyUsers", "AuditLogs", "AzureActivity", "CommonSecurityLog", "OfficeActivity", "SecurityEvent", "SigninLogs", "Syslog", "ThreatIntelIndicators"]


def workspace(folder, cap, days, export, usage, volume, fresh, rules, access, autos, incidents, health, audit):
    out = {
        "workspace": {"id": WS, "name": "contoso-sentinel", "type": "Microsoft.OperationalInsights/workspaces", "location": "eastus",
                      "properties": {"customerId": "00000000-0000-4000-8000-00000000c1d0", "provisioningState": "Succeeded", "retentionInDays": 183,
                                     "workspaceCapping": {"dailyQuotaGb": cap}, "publicNetworkAccessForIngestion": "Enabled", "publicNetworkAccessForQuery": "Enabled"}},
        "onboarding": [{"id": f"{SI}/onboardingStates/default", "name": "default", "type": "Microsoft.SecurityInsights/onboardingStates", "properties": {"customerManagedKey": False}}],
        "connectors": [{"id": f"{SI}/dataConnectors/c{i}", "name": f"c{i}", "type": "Microsoft.SecurityInsights/dataConnectors", "kind": k, "properties": {}}
                       for i, k in enumerate(["AzureActiveDirectory", "Office365", "ThreatIntelligence"], 1)],
        "tables": [{"id": f"{WS}/tables/{t}", "name": t, "type": "Microsoft.OperationalInsights/workspaces/tables",
                    "properties": {"plan": "Analytics", "retentionInDays": a, "totalRetentionInDays": b, "provisioningState": "Succeeded"}} for t, (a, b) in days.items()],
        "exports": [{"id": f"{WS}/dataExports/evidence", "name": "evidence", "type": "Microsoft.OperationalInsights/workspaces/export",
                     "properties": {"enable": export, "tableNames": EVIDENCE, "destination": {
                         "type": "StorageAccount", "resourceId": f"/subscriptions/{SUB}/resourceGroups/rg-evidence/providers/Microsoft.Storage/storageAccounts/contosoevidence"}}}],
        "rules": rules, "automation": autos, "access": access,
        "usage": [{"DataType": t, "BillableGB": b, "TotalGB": a} for t, b, a in usage],
        "volume": [{"DataType": t, "LastDayMB": a, "WeekAgoMB": b} for t, a, b in volume],
        "freshness": [{"TableName": t, "LastEvent": d} for t, d in fresh],
        "incidents": incidents, "rulehealth": health, "ruleaudit": audit}
    for k, v in out.items():
        if v is not None:
            js(FX / folder / f"{k}.json", v)


def days(**change):
    d = {t: (183, 1095) for t in LOGS}
    d["ThreatIntelIndicators"] = (183, 366)
    d.update(change)
    return {k: v for k, v in d.items() if v}


def fresh(day, skip=(), **change):
    at = {t: f"{day}T11:52:00Z" for t in LOGS}
    at.update({"AADRiskyUsers": f"{day}T02:10:00Z", "AzureActivity": f"{day}T11:05:00Z", "ThreatIntelIndicators": f"{day}T07:30:00Z"})
    at.update(change)
    return [(t, at[t]) for t in LOGS if t not in skip]


FREE = [("OfficeActivity", 0, 22.0), ("AzureActivity", 0, 6.2), ("SecurityAlert", 0, 0.4), ("SecurityIncident", 0, 0.3)]
FUSION = own("BuiltInFusion", "Fusion", "Advanced Multistage Attack Detection", "2026-03-02T09:00:00Z", template="f71aba3d-28fb-450b-b192-4e76a83015c8")
L = {r["id"][-2:]: r for r in library}
AUTOS = [automation("au1", 1, "Send to the ticket queue", "IncidentSeverity", ["High", "Medium"]),
         automation("au2", 2, "Close test incidents", "IncidentTitle", ["Test"], "ModifyProperties"),
         automation("au3", 3, "Route Defender incidents", "IncidentProviderName", ["Microsoft 365 Defender"])]

# October 5: the first look.
workspace(
    "workspace-october", 60, days(Syslog=(90, 1095), AzureActivity=(183, 183), AADRiskyUsers=None), False,
    [("CommonSecurityLog", 610.2, 610.2), ("SecurityEvent", 412.5, 412.5), ("ContosoApp_CL", 240.8, 240.8), ("Syslog", 98.4, 98.4), ("SigninLogs", 61.0, 61.0),
     ("AuditLogs", 18.3, 18.3), ("ThreatIntelIndicators", 1.1, 1.1)] + FREE,
    [("AuditLogs", 590.0, 604.1), ("CommonSecurityLog", 19810.4, 20150.9), ("SecurityEvent", 5420.6, 14210.3), ("SigninLogs", 1975.2, 2010.8), ("Syslog", 1702.0, 3174.5)],
    fresh("2026-10-05", ["AADRiskyUsers"], Syslog="2026-10-05T06:40:00Z"),
    [deployed(L["01"]), deployed(L["11"], query=L["11"]["properties"]["query"].replace("StartHour = 7", "StartHour = 5"), lastModifiedUtc="2026-09-17T21:14:00Z"),
     deployed(L["15"]), deployed(L["19"], enabled=False, lastModifiedUtc="2026-09-29T15:02:00Z"), deployed(L["21"]),
     deployed(L["22"], displayName="AUTO DISABLED FMP-DET-22 Tenant auditing turned off", enabled=False), deployed(L["38"]),
     FUSION, own("0b7c1c9e-0000-4000-8000-00000000e001", "Scheduled", "Rare application consent", "2026-04-11T10:00:00Z", template="0b7c1c9e-0000-4000-8000-00000000e0ff"),
     own("0b7c1c9e-0000-4000-8000-00000000e002", "Scheduled", "test rule - delete me", "2026-06-30T19:45:00Z")],
    ACCESS + [role("r4", P["contractor"], "User", CONTRIB)], AUTOS,
    [{"ProviderName": "Azure Sentinel", "Incidents": 31, "Last": "2026-10-05T10:12:00Z"}, {"ProviderName": "Microsoft 365 Defender", "Incidents": 18, "Last": "2026-10-05T09:40:00Z"}], None, None)

# November 30: after the gates. Production moved to the Defender portal on November 20.
READY = ACCESS + [role("r5", P["kit"], "ServicePrincipal", S_READ)]
MOVED = [automation("au1", 1, "Send to the ticket queue", "IncidentSeverity", ["High", "Medium"]),
         automation("au2", 2, "Close test incidents", "IncidentRelatedAnalyticRuleIds", [f"{SI}/alertRules/{L['23']['name']}"], "ModifyProperties"),
         automation("au3", 3, "Route Defender incidents", "IncidentProviderName", ["Microsoft XDR"])]
NOV_RULES = [deployed(r) for r in library]
NOV_USAGE = [("CommonSecurityLog", 604.9, 604.9), ("SecurityEvent", 171.3, 171.3), ("Syslog", 99.0, 99.0), ("SigninLogs", 62.4, 62.4), ("AuditLogs", 18.8, 18.8),
             ("ThreatIntelIndicators", 1.2, 1.2), ("AADRiskyUsers", 0.1, 0.1)] + FREE + [("SentinelHealth", 0, 0.1), ("SentinelAudit", 0, 0.1)]
workspace(
    "workspace-november", -1, days(), True, NOV_USAGE,
    [("AuditLogs", 601.3, 598.0), ("CommonSecurityLog", 19655.2, 19840.6), ("SecurityEvent", 5530.8, 5488.1), ("SigninLogs", 2031.7, 1998.4), ("Syslog", 3190.2, 3201.7)],
    fresh("2026-11-30"), NOV_RULES, READY, MOVED, [{"ProviderName": "Microsoft XDR", "Incidents": 41, "Last": "2026-11-30T10:31:00Z"}], [],
    [{"Caller": "sentinel-deploy", "RuleName": r["properties"]["displayName"], "Activity": "Create or update analytics rule.", "Changes": 1, "Last": "2026-11-09T16:20:00Z"} for r in library])

# December 14: two weeks later.
dec = copy.deepcopy(NOV_RULES)
dec[1]["properties"].update({"queryFrequency": "PT1H", "queryPeriod": "PT1H", "lastModifiedUtc": "2026-12-08T22:41:00Z"})
workspace(
    "workspace-december", -1, days(SecurityEvent=(90, 1095)), True, NOV_USAGE,
    [("AuditLogs", 603.9, 600.2), ("CommonSecurityLog", 19702.7, 19688.0), ("SecurityEvent", 5501.2, 5544.9), ("SigninLogs", 2012.6, 2040.1), ("Syslog", 3177.4, 3188.8)],
    fresh("2026-12-14"), dec, READY + [role("r6", P["owners"], "Group", S_CONTRIB)], MOVED, [{"ProviderName": "Microsoft XDR", "Incidents": 44, "Last": "2026-12-14T11:02:00Z"}],
    [{"RuleName": "FMP-DET-15 DNS beaconing", "Reason": "The query was blocked as it was consuming too many resources.", "Failures": 3, "Last": "2026-12-13T04:00:00Z"}],
    [{"Caller": "jordan.lee@contoso.example", "RuleName": "FMP-DET-11 Privileged role activation outside hours", "Activity": "Create or update analytics rule.", "Changes": 1, "Last": "2026-12-08T22:41:00Z"},
     {"Caller": "sentinel-deploy", "RuleName": "FMP-DET-15 DNS beaconing", "Activity": "Create or update analytics rule.", "Changes": 1, "Last": "2026-12-02T15:05:00Z"}])

# --------------------------------------------------------------------------- the agency's inputs
REG = "Source Table AnalyticsDays TotalDays MaxSilence Owner Rules Activities Evidence"
register = [
    ["Entra sign-ins", "SigninLogs", 183, 1095, "1h", "Identity", "FMP-DET-01; FMP-DET-21", "a; h", "yes"],
    ["Entra audit", "AuditLogs", 183, 1095, "4h", "Identity", "FMP-DET-11", "d", "yes"],
    ["Entra risky users", "AADRiskyUsers", 183, 1095, "3d", "Identity", "FMP-DET-38", "f", ""],
    ["DNS appliances", "Syslog", 183, 1095, "30m", "Network", "FMP-DET-15", "b", ""],
    ["Firewalls", "CommonSecurityLog", 183, 1095, "1h", "Network", "", "", ""],
    ["Azure activity", "AzureActivity", 183, 1095, "4h", "Cloud", "FMP-DET-23", "e", "yes"],
    ["Windows events", "SecurityEvent", 183, 1095, "1h", "Servers", "FMP-DET-19", "j", ""],
    ["Microsoft 365 audit", "OfficeActivity", 183, 1095, "4h", "Messaging", "FMP-DET-22", "c; i", "yes"],
    ["Threat intelligence", "ThreatIntelIndicators", 183, 366, "1d", "SOC", "FMP-DET-21", "g", ""]]
table("source-register.csv", REG, register)
draft = copy.deepcopy(register)
draft[3][2] = 90                                   # DNS appliances: below the floor
draft[6][5] = ""                                   # Windows events: no owner
draft[7][6] = ""                                   # Microsoft 365 audit: no rule
draft[5][6] = "FMP-DET-32"                         # Azure activity: a rule the library doesn't have
draft.insert(4, ["Linux servers", "Syslog", 183, 1095, "1h", "Servers", "FMP-DET-15", "", ""])
table("source-register-draft.csv", REG, draft)

EXP = "item reason record reviewBy"
table("explanations.csv", EXP, [
    ["Firewalls", "kept for investigations; no rule reads it yet", "ADR-0041", "2027-06-30"],
    ["SecurityAlert", "alerts, written by Sentinel and Defender", "", ""], ["SecurityIncident", "incidents, written by Sentinel and Defender", "", ""],
    ["SentinelHealth", "Sentinel's own health records", "", ""], ["SentinelAudit", "Sentinel's own audit records", "", ""]])
table("access.csv", "principalId who role reason", [
    [P["owners"], "Cloud platform owners", "Owner", "runs the subscription; through PIM"], [P["deploy"], "sentinel-deploy", "Microsoft Sentinel Contributor", "the rule pipeline"],
    [P["soc"], "SOC analysts", "Microsoft Sentinel Responder", "works the incidents"], [P["kit"], "sentinel-checks", "Microsoft Sentinel Reader", "runs this kit"],
    [P["owners"], "Cloud platform owners", "Microsoft Sentinel Contributor", "automation repair; CHG-3112; ends 2026-12-18"]])
ST = "table stoppedAt alertAt alert"
table("silence-tests-october.csv", ST, [["Syslog", "2026-09-24T14:00:00Z", "", ""]])
table("silence-tests.csv", ST, [["Syslog", "2026-09-24T14:00:00Z", "", ""], ["Syslog", "2026-10-21T14:00:00Z", "2026-10-21T14:52:00Z", "Stale source: Syslog"]])
CUT = "id table action madeOn change agreedBy"
table("cuts-october.csv", CUT, [["CUT-01", "SecurityEvent", "only chosen event IDs are collected", "2026-09-28", "CHG-2988", ""]])
table("cuts.csv", CUT, [["CUT-01", "SecurityEvent", "only chosen event IDs are collected", "2026-09-28", "CHG-2988", "Detection engineer"],
                        ["CUT-02", "ContosoApp_CL", "moved to a workspace without Sentinel", "2026-10-26", "CHG-3051", ""]])
table("changes.csv", "item changedOn record", [[f"access:{P['owners']}/{S_CONTRIB}", "2026-12-04", "CHG-3112"]])

TODO = "<who reviewed it, when, and the result>"
js(FX / "case/move-october.json", {
    "productionConnectedOn": "<yyyy-mm-dd>",
    "reviewed": {"customerManagedKey": TODO, "identityInfoPermissions": TODO, "primaryWorkspace": "one workspace; Security engineering, 2026-10-01", "dataHandling": TODO},
    "automationTested": [], "endToEndTest": {k: "<time>" for k in ("event", "alert", "incident", "automation", "ticket", "closed")}})
js(FX / "case/move.json", {
    "productionConnectedOn": "2026-11-20T21:00:00Z",
    "reviewed": {"customerManagedKey": "<not in use>", "identityInfoPermissions": "none set; Security engineering, 2026-10-14",
                 "primaryWorkspace": "one workspace; Security engineering, 2026-10-01", "dataHandling": "read by the ISSO and the privacy officer, 2026-10-29"},
    "automationTested": [{"rule": "Route Defender incidents", "record": "CHG-3090"}],
    "endToEndTest": {"event": "2026-11-21T14:00:00Z", "alert": "2026-11-21T14:58:00Z", "incident": "2026-11-21T15:01:00Z",
                     "automation": "2026-11-21T15:07:00Z", "ticket": "2026-11-21T15:08:00Z", "closed": "2026-11-21T16:30:00Z"}})
for folder, link in (("runbooks-october", "https://portal.azure.com"), ("runbooks", "https://security.microsoft.com")):
    for name, text in (("stale-source.md", "# A source went quiet\n\n1. Find the source's owner on the register.\n2. Check the forwarder.\n"),
                       ("triage.md", f"# Triage an incident\n\n1. Sign in at {link}.\n2. Open the incident queue.\n3. Assign the incident to yourself.\n")):
        p = FX / "case" / folder / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8", newline="\n")

BASE = {"_comment": "", "environment": "lab", "cloud": "gcc", "tenantId": "00000000-0000-4000-8000-0000000000c0", "subscriptionId": SUB,
        "resourceGroup": "rg-security", "workspaceName": "contoso-sentinel", "deploymentIdentity": "sentinel-deploy", "minAnalyticsDays": 183, "minTotalDays": 366,
        "volumeDropPercent": 50, "silenceTestMaxAgeDays": 365, "ruleTestMaxAgeDays": 365, "budgetGB": 1200}
OCT = {"register": "case/source-register.csv", "library": "../../rules", "explanations": "case/explanations.csv", "access": "case/access.csv",
       "silenceTests": "case/silence-tests-october.csv", "ruleTests": "case/rule-tests-october.csv", "cuts": "case/cuts-october.csv",
       "move": "case/move-october.json", "runbooks": "case/runbooks-october"}
NOV = {**OCT, "silenceTests": "case/silence-tests.csv", "ruleTests": "case/rule-tests.csv", "cuts": "case/cuts.csv", "move": "case/move.json", "runbooks": "case/runbooks"}
for name, note, inputs in (("october", "The first look at the fictional contoso.example workspace, October 5, 2026.", OCT),
                           ("draft", "October, with the register as it was first drafted (Chapter 02).", {**OCT, "register": "case/source-register-draft.csv"}),
                           ("november", "The same workspace after the gates, November 30, 2026.", NOV),
                           ("december", "Two weeks later, December 14, 2026, with a change log.", {**NOV, "changes": "case/changes.csv"})):
    js(FX / f"settings.{name}.json", {**BASE, "_comment": note + " Inputs resolve against this file's folder.", "inputs": inputs})

# The module computes each rule's version, so the test records quote the real ones; then it takes the snapshots.
PS = """
$ErrorActionPreference = 'Stop'
Import-Module ./powershell/SentinelOps/SentinelOps.psm1 -Force
$s = Read-SnSettings -Path tests/fixtures/settings.november.json
$v = @{}; Get-SnLibrary -Settings $s | ForEach-Object { $v[$_.id] = Get-SnRuleHash -Rule $_ }
$v | ConvertTo-Json -Compress
"""
out = subprocess.run(["pwsh", "-NoProfile", "-Command", PS], cwd=KIT, capture_output=True, text=True, check=True).stdout
version = json.loads(out.strip().splitlines()[-1])
RT = "rule firedOn evidence version"
ids = [r["id"] for r in library]
table("rule-tests.csv", RT, [[i, "2026-11-10", f"TEST-{n:03d}", version[i]] for n, i in enumerate(ids, 11)])
october = {"FMP-DET-11": ["2026-05-12", "TEST-002", "3f0d2a7c91be"], "FMP-DET-15": ["", "", ""], "FMP-DET-19": ["2026-09-02", "TEST-004", version["FMP-DET-19"]]}
table("rule-tests-october.csv", RT, [[i, *october.get(i, ["2026-08-20", f"TEST-{n:03d}", version[i]])] for n, i in enumerate(ids, 1) if i != "FMP-DET-23"])
for month, day in (("october", "2026-10-05"), ("november", "2026-11-30"), ("december", "2026-12-14")):
    subprocess.run(["pwsh", "-NoProfile", "-File", "Export-SnSnapshot.ps1", "-SettingsPath", f"tests/fixtures/settings.{month}.json",
                    "-FixturePath", f"tests/fixtures/workspace-{month}", "-OutputPath", f"tests/fixtures/snapshots/{day}", "-AsOf", f"{day}T12:00:00Z"],
                   cwd=KIT, check=True, stdout=subprocess.DEVNULL)
print("Wrote rules/ and tests/fixtures/")
