#!/usr/bin/env python3
"""Write this kit's fixtures: one fictional agency (contoso.example) choosing an endpoint detection tool.

Every device, person, price, FedRAMP ID and result is invented. The results say nothing about any real product.
Vendors are Microsoft's fictional example companies. From examples/security-tool-selection:

    python tests/fixtures/make_fixtures.py

It then runs Export-TsSnapshot.ps1 on the two fictional tenants to write snapshots/.
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import shutil
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
KIT = HERE.parents[1]


def text(rel: str, value: str) -> None:
    p = HERE / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(value, encoding="utf-8", newline="\n")


def js(rel: str, value) -> str:
    out = json.dumps(value, indent=2, ensure_ascii=False) + "\n"
    text(rel, out)
    return hashlib.sha256(out.encode("utf-8")).hexdigest()


def table(rel: str, head: str, rows: list[tuple]) -> None:
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(head.split())
    w.writerows(rows)
    text(rel, buf.getvalue())


for old in ("case", "tenant-june", "tenant-december", "snapshots"):
    shutil.rmtree(HERE / old, ignore_errors=True)

# --------------------------------------------------------------------------- the tenant and the Marketplace
G5 = ["AAD_PREMIUM_P2", "ADALLOM_S_STANDALONE", "ATA", "ATP_ENTERPRISE_GOV", "COMMUNICATIONS_DLP", "EXCHANGE_S_ENTERPRISE_GOV",
      "MICROSOFTENDPOINTDLP", "MIP_S_CLP2", "TEAMS_GOV", "THREAT_INTELLIGENCE_GOV", "WINDEFATP"]


def tenant(folder: str, plans: list[str], changed: str, owned_class: str) -> None:
    js(f"{folder}/licenses.json", [{
        "SkuPartNumber": "M365_G5_GCC", "CapabilityStatus": "Enabled", "ConsumedUnits": 480, "PrepaidUnits": {"Enabled": 500},
        "ServicePlans": [{"ServicePlanName": p, "ProvisioningStatus": "Success"} for p in plans]}])
    rows = [("FX-OWNED-01", "Contoso Productivity Cloud", "FedRAMP Certified", owned_class),
            ("FX-FABRIKAM-01", "Fabrikam Endpoint for Government", "FedRAMP Certified", "Class C"),
            ("FX-PROSEWARE-01", "Proseware Detect Commercial", "FedRAMP Certified", "Class B"),
            ("FX-PROSEWARE-02", "Proseware Detect for Government", "FedRAMP Certified", "Class C"),
            ("FX-TAILSPIN-01", "Tailspin Sensor", "Agency Authorization In Process", "Class C")]
    js(f"{folder}/marketplace.json", {
        "_comment": "Fictional listings in the shape of the FedRAMP Marketplace data. None of these IDs or offerings is real.",
        "meta": {"last_change": changed},
        "data": {"Products": [{"fedramp_id": a, "cloud_service_offering": b, "status": c, "cert_class": d} for a, b, c, d in rows]}})


tenant("tenant-june", G5, "2026-06-19T18:00:00Z", "Class C")
tenant("tenant-december", sorted(G5 + ["INSIDER_RISK"]), "2026-12-14T18:00:00Z", "Class D")

# --------------------------------------------------------------------------- the register (G1)
TOOLS = "tool vendor function status owner renewal noticeBy servicePlans"
LIC = ("M365 license manager", "2027-09-30", "2027-06-30")
tools = [
    ("Fabrikam Endpoint", "Fabrikam", "endpoint-detection", "active", "SOC lead", "2026-12-31", "2026-09-30", ""),
    ("Microsoft Defender for Endpoint", "Microsoft", "endpoint-detection", "off", *LIC, "WINDEFATP"),
    ("Microsoft Defender for Office 365", "Microsoft", "email-security", "active", *LIC, "ATP_ENTERPRISE_GOV;THREAT_INTELLIGENCE_GOV"),
    ("Microsoft Defender for Identity", "Microsoft", "identity-threat", "off", *LIC, "ATA"),
    ("Microsoft Purview", "Microsoft", "data-protection", "active", *LIC, "MIP_S_CLP2;COMMUNICATIONS_DLP;MICROSOFTENDPOINTDLP"),
    ("Northwind SIEM", "Northwind", "siem", "active", "SOC lead", "2027-03-31", "2027-01-31", ""),
    ("Microsoft Sentinel", "Microsoft", "siem", "active", "Cloud platform owner", "2027-05-31", "", ""),
    ("Litware Scanner", "Litware", "vulnerability-management", "active", "", "2027-04-30", "2027-02-28", ""),
    ("Litware Vault", "Litware", "privileged-access", "active", "Identity lead", "2027-08-31", "2027-06-30", ""),
    ("Microsoft Entra Privileged Identity Management", "Microsoft", "privileged-access", "active", *LIC, "AAD_PREMIUM_P2"),
]
table("case/tools.csv", TOOLS, tools)
later = [list(t) for t in tools]
later[0][3] = "retired"
later[1][3] = "active"
later[7][4] = "Vulnerability lead"
later.append(["Microsoft Defender for Cloud Apps", "Microsoft", "cloud-app-security", "off", *LIC, "ADALLOM_S_STANDALONE"])
later.append(["Microsoft Purview Insider Risk Management", "Microsoft", "insider-risk", "off", *LIC, "INSIDER_RISK"])
table("case/tools-december.csv", TOOLS, [tuple(t) for t in later])

# --------------------------------------------------------------------------- the requirement and the plan (G2, G4)


def req(id, kind, type, text_, source, test, mark, platforms=None):
    r = {"id": id, "type": type, "kind": kind, "text": text_, "source": source, "test": test, "passMark": mark}
    if platforms:
        r["platforms"] = platforms
    return r


good = [
    req("EDR-1", "coverage", "must", "Report from every in-scope server and workstation", "SI-4; OMB M-22-09", "Coverage comparison", 90),
    req("EDR-2", "detection", "must", "Alert on each agreed test technique", "SI-4", "Test run", "every technique"),
    req("EDR-3", "timed", "must", "Isolate a device on an analyst's order, in minutes", "IR-4", "Timed drill", 15),
    req("EDR-4", "check", "must", "Send alerts to the SIEM with the device ID", "AU-6", "Follow one test alert", "arrives"),
    req("EDR-5", "coverage", "should", "Cover Linux servers with the same console", "Agency risk R-12", "Coverage by platform", 100, ["Linux"]),
]
record = {"_comment": "A fictional requirement record. The pass marks are examples, not federal values.", "function": "endpoint-detection",
          "owner": "SOC lead", "platforms": {"Windows Server": 4, "Windows": 6, "Linux": 2},
          "evidence": "Device ID, user, time in UTC, rule and severity, as JSON, to the SIEM",
          "exit": "Alerts and custom rules, as JSON or CSV", "requirements": good,
          "signed": {"ciso": "CISO, Contoso", "platformOwner": "Endpoint platform owner, Contoso", "on": "2026-06-08"}}
digest = js("case/requirement.json", record)
draft = json.loads(json.dumps(record))
draft["requirements"][1]["text"] = "Alert as well as Fabrikam Endpoint on each test technique"
draft["requirements"][2]["passMark"] = ""
draft["requirements"][4]["source"] = ""
draft["signed"]["platformOwner"] = "<platform owner>"
js("case/requirement-draft.json", draft)

tests = [("T1", "EDR-2", "Credential access simulation"), ("T2", "EDR-2", "Script-based download simulation"),
         ("T3", "EDR-2", "Remote service creation simulation"), ("T4", "EDR-3", "Isolate a workstation"), ("T5", "EDR-4", "Follow a test alert to the SIEM")]
plan = {"_comment": "A fictional pilot plan. requirementSha256 is the hash of the signed requirement record; Invoke-TsRequirement.ps1 prints it.",
        "function": "endpoint-detection", "start": "2026-06-22", "end": "2026-07-31", "requirementSha256": digest,
        "antivirusModes": ["Passive", "Passive mode"],
        "tests": [{"id": a, "requirement": b, "name": c} for a, b, c in tests],
        "windows": [{"from": "2026-07-07T13:00:00Z", "to": "2026-07-07T17:00:00Z"}, {"from": "2026-07-21T13:00:00Z", "to": "2026-07-21T17:00:00Z"}],
        "backoutTriggers": ["A production application fails on a pilot device", "Either agent raises CPU use above 25 percent for an hour"],
        "signed": {"ciso": "CISO, Contoso", "pilotLead": "Pilot lead, Contoso", "on": "2026-06-15"}}
js("case/pilot.json", plan)

# --------------------------------------------------------------------------- the shortlist (G3)
CAND = "id tool role hosting fedrampId offering disposition note"
owned = ("owned-edr", "Microsoft Defender for Endpoint", "owned", "cloud", "FX-OWNED-01", "Contoso Productivity Cloud", "keep", "Class D treatment in system security plan section 10")
current = ("current-edr", "Fabrikam Endpoint", "current", "cloud", "FX-FABRIKAM-01", "Fabrikam Endpoint for Government", "keep", "")
table("case/candidates-draft.csv", CAND, [owned, current,
      ("proseware", "Proseware Detect", "other", "cloud", "FX-PROSEWARE-01", "Proseware Detect for Government", "keep", ""),
      ("tailspin", "Tailspin Sensor", "other", "cloud", "FX-TAILSPIN-01", "Tailspin Sensor", "keep", "")])
table("case/candidates.csv", CAND, [owned, current,
      ("proseware", "Proseware Detect", "other", "cloud", "FX-PROSEWARE-02", "Proseware Detect for Government", "dropped", "can't isolate a device (EDR-3)"),
      ("tailspin", "Tailspin Sensor", "other", "cloud", "FX-TAILSPIN-01", "Tailspin Sensor", "dropped", "not certified in time for the pilot")])

# --------------------------------------------------------------------------- coverage (G5)
devices = [(f"srv-0{i}", "Windows Server") for i in range(1, 5)] + [("lnx-01", "Linux"), ("lnx-02", "Linux")] + [(f"ws-00{i}", "Windows") for i in range(1, 7)]
table("case/inventory.csv", "DeviceName Platform", devices)
table("case/coverage/current-edr.csv", "DeviceName LastSeen", [(n.upper(), "2026-07-31T06:00:00Z") for n, p in devices if p != "Linux"])
table("case/coverage/owned-edr.csv", "DeviceName LastSeen",
      [(f"{n}.contoso.example", "2026-07-12T06:00:00Z" if n == "ws-006" else "2026-07-31T06:00:00Z") for n, _ in devices] + [("old-09.contoso.example", "2026-07-30T06:00:00Z")])
table("case/explanations.csv", "DeviceName tool explanation", [
    ("lnx-01", "current-edr", "No supported agent for this distribution"), ("lnx-02", "current-edr", "No supported agent for this distribution")])

# --------------------------------------------------------------------------- results, hours, cost (G5)
table("case/antivirus-mode.csv", "DeviceName AMRunningMode", [(n, "Normal" if n == "ws-003" else "Passive") for n, p in devices if p != "Linux"])
D1, D2 = "2026-07-07", "2026-07-21"
runs = [
    ("T1", "owned-edr", f"{D1}T13:10:00Z", "alert", 3, "t1-owned.json"), ("T1", "current-edr", f"{D1}T13:10:00Z", "alert", 2, "t1-current.json"),
    ("T2", "owned-edr", f"{D1}T13:40:00Z", "miss", "", "t2-owned-1.json"), ("T2", "owned-edr", f"{D2}T13:40:00Z", "alert", 4, "t2-owned-2.json"),
    ("T2", "current-edr", f"{D1}T13:40:00Z", "alert", 5, "t2-current.json"),
    ("T3", "owned-edr", f"{D1}T14:10:00Z", "alert", 6, "t3-owned.json"), ("T3", "current-edr", f"{D1}T14:10:00Z", "alert", 6, "t3-current.json"),
    ("T4", "owned-edr", f"{D2}T14:30:00Z", "done", 22, "t4-owned.txt"), ("T4", "current-edr", f"{D2}T14:30:00Z", "done", 6, "t4-current.txt"),
    ("T5", "owned-edr", f"{D2}T15:00:00Z", "done", 4, "t5-owned.json"), ("T5", "current-edr", f"{D2}T15:00:00Z", "done", 9, "t5-current.json"),
]
table("case/results.csv", "test tool ranAt result minutes evidence", runs)
for t, tool, when, result, minutes, name in runs:
    body = f"{t} {tool} {when} {result}" + (f" {minutes} min" if minutes != "" else "")
    text(f"case/evidence/{name}", (json.dumps({"fictional": True, "test": t, "tool": tool, "ranAt": when, "result": result}) if name.endswith("json") else body) + "\n")
hours = []
for day, a, o, c in [("2026-06-23", "analyst-1", 3, 1), ("2026-06-30", "analyst-1", 2.5, 1.5), ("2026-07-07", "analyst-1", 4, 3), ("2026-07-07", "analyst-2", 0, 3),
                     ("2026-07-21", "analyst-1", 2, 2), ("2026-07-21", "analyst-2", 0, 1.5)]:
    hours += [(day, a, t, h) for t, h in (("owned-edr", o), ("current-edr", c)) if h]
table("case/hours.csv", "date analyst tool hours", hours)
costs = []
for y in (1, 2, 3):
    costs += [("owned-edr", "license", y, 0, "contract"), ("current-edr", "license", y, 18000 if y == 1 else 24000, "quote" if y == 1 else "renewal")]
costs += [("owned-edr", "ingestion", y, 2400, "estimate") for y in (1, 2, 3)]
costs += [("owned-edr", "servers", 1, 0, "contract"), ("owned-edr", "training", 1, 9000, "quote"), ("owned-edr", "staff", 1, 12000, "measured"), ("owned-edr", "exit", 1, 5000, "estimate"),
          ("current-edr", "ingestion", 1, 0, "measured"), ("current-edr", "servers", 1, 3000, "contract"), ("current-edr", "training", 1, 0, "contract"),
          ("current-edr", "staff", 1, 8000, "measured"), ("current-edr", "exit", 1, 0, "contract")]
table("case/costs.csv", "tool item year amount basis", costs)

# --------------------------------------------------------------------------- gaps and the decision (G6)
GAP = "id requirement tool compensatingControl disposition owner approver reviewBy"
table("case/gaps-draft.csv", GAP, [("GAP-1", "EDR-3", "owned-edr", "", "accept", "SOC lead", "", "2027-01-31")])
table("case/gaps.csv", GAP, [("GAP-1", "EDR-3", "owned-edr", "The network team blocks the device's switch port within 10 minutes", "accept", "SOC lead", "Authorizing official", "2027-01-31")])
decision = {"_comment": "A fictional decision record. It shows the shape, not advice about any product.", "function": "endpoint-detection", "outcome": "owned", "tools": ["owned-edr"],
            "boundary": "", "cites": {"coverage": {"owned-edr": 91.6, "current-edr": 83.3}, "hours": {"owned-edr": 11.5, "current-edr": 12}, "cost": {"owned-edr": 33200, "current-edr": 77000}},
            "bestArgumentForOther": "It isolated a device in 6 minutes, the analysts know it, and it needs no change project.",
            "overlapRetiresOn": "2026-10-30", "nextReview": "2027-08-10", "signed": {"ciso": "CISO, Contoso", "on": "2026-08-10"}}
js("case/decision.json", decision)
bad = json.loads(json.dumps(decision))
bad["cites"]["coverage"]["owned-edr"] = 95
bad["cites"]["cost"]["current-edr"] = 59000
bad["bestArgumentForOther"] = ""
bad["signed"]["on"] = "2026-07-20"
js("case/decision-draft.json", bad)

# --------------------------------------------------------------------------- the change and the retirement (G7, G8)
js("case/change.json", {"_comment": "The fictional move from the old tool to the new one.", "from": "current-edr", "to": "owned-edr", "start": "2026-09-14", "end": "2026-09-18", "retiredVendor": "Fabrikam"})
rep = []
for i in range(5):
    day = f"2026-09-{14 + i}"
    for k, (n, p) in enumerate(devices):
        if n == "ws-004" and i in (2, 3):
            continue  # the old agent came off before the new one reported
        if p != "Linux" and i < 2 + k % 2:
            rep.append((day, n.upper(), "current-edr"))
        if p == "Linux" or i >= 1 + k % 2:
            rep.append((day, f"{n}.contoso.example", "owned-edr"))
table("case/reporting.csv", "date DeviceName tool", rep)
table("case/rules.csv", "rule lastAlert decision reason testedOn", [
    ("Credential dump by unsigned process", "2026-08-02", "keep", "", "2026-09-10"), ("Service installed remotely", "2026-07-19", "change", "Field names differ", "2026-09-10"),
    ("Macro starts a shell", "2026-06-28", "keep", "", ""), ("Legacy toolbar found", "2024-03-11", "drop", "No alert in two years", "")])
table("case/logs.csv", "log keepUntil home", [("Endpoint alerts", "2029-09-30", "Security archive workspace"), ("Device timeline", "2027-03-31", ""), ("Console sign-ins", "2026-09-15", "")])
SOFT = "SoftwareVendor SoftwareName SoftwareVersion Devices"
table("case/software-before.csv", SOFT, [("fabrikam", "endpoint agent", "8.2", 10), ("contoso", "timekeeping", "3.1", 6)])
table("case/software-after.csv", SOFT, [("fabrikam", "endpoint agent", "8.2", 1), ("contoso", "timekeeping", "3.1", 6)])
table("case/retirement.csv", "kind item doneOn evidence", [
    ("agent", "Endpoint agent on every device", "2026-10-02", "software-after.csv"), ("exclusion", "Antivirus exclusions made for the old agent", "2026-10-05", "CHG-LAB-0027"),
    ("account", "svc-fabrikam-deploy", "2026-10-06", "CHG-LAB-0028"), ("key", "API key for the ticketing connector", "", ""), ("firewall", "Outbound rule to the vendor console", "2026-10-06", ""),
    ("connector", "Old tool's SIEM connector", "2026-10-06", "CHG-LAB-0028"), ("data", "Vendor's deletion confirmation", "2026-10-20", "letter-2026-10-20.pdf"), ("contract", "Notice of non-renewal", "2026-09-28", "contract file")])

# --------------------------------------------------------------------------- reassessment (G8)
table("case/triggers.csv", "trigger record", [("fedramp:owned-edr", "CHG-LAB-0031")])

# --------------------------------------------------------------------------- settings
names = ["tools", "requirement", "candidates", "pilot", "inventory", "coverage", "explanations", "antivirusMode", "results", "rawEvidence", "hours", "costs", "gaps", "decision",
         "change", "reporting", "rules", "logs", "softwareBefore", "softwareAfter", "retirement", "triggers"]
files = {"requirement": "requirement.json", "pilot": "pilot.json", "coverage": "coverage", "antivirusMode": "antivirus-mode.csv", "rawEvidence": "evidence", "decision": "decision.json",
         "change": "change.json", "softwareBefore": "software-before.csv", "softwareAfter": "software-after.csv"}


def settings(name: str, comment: str, **over) -> None:
    inputs = {n: "case/" + files.get(n, f"{n}.csv") for n in names}
    inputs.update({k: f"case/{v}" for k, v in over.items()})
    js(f"settings.{name}.json", {"_comment": comment, "environment": "lab", "cloud": "gcc", "tenantId": "00000000-0000-4000-8000-0000000000c0", "tenantDomain": "contoso.example",
                                 "function": "endpoint-detection", "maxAgeDays": 7, "renewalWarnDays": 180, "minPilotDays": 30, "costYears": 3, "inputs": inputs})


settings("lab", "The lab's settings: the fictional contoso.example tenant in GCC. Inputs resolve against this file's folder.")
settings("draft-shortlist", "The same case with the first drafts of the requirement record and the shortlist.", requirement="requirement-draft.json", candidates="candidates-draft.csv")
settings("draft-decision", "The same case with the first drafts of the gap and decision records.", gaps="gaps-draft.csv", decision="decision-draft.json")
settings("reassess", "The same case in December, after the change: the register as it is then.", tools="tools-december.csv")

for month, day in (("june", "2026-06-22"), ("december", "2026-12-15")):
    subprocess.run(["pwsh", "-NoProfile", "-File", str(KIT / "Export-TsSnapshot.ps1"), "-SettingsPath", str(HERE / "settings.draft-shortlist.json"),
                    "-FixturePath", str(HERE / f"tenant-{month}"), "-OutputPath", str(HERE / "snapshots" / day), "-AsOf", f"{day}T12:00:00Z"], check=True)
