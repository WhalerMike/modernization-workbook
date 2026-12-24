"""The PAC checks behind `ednd.py pac`: what a PAC file decides, what the published endpoint list
asks for, and the route a client's connections took."""
from __future__ import annotations

import csv
import fnmatch
import hashlib
import ipaddress
import json
import shutil
import subprocess
from pathlib import Path

ORDER = ["Optimize", "Allow", "Default"]
SCOPE = {"1": ["Optimize"], "2": ["Optimize", "Allow"]}  # Get-PacFile's two types
FIELDS = ["tcp.stream", "frame.time_epoch", "ip.dst", "ipv6.dst", "tcp.dstport",
          "tls.handshake.extensions_server_name", "http.request.method", "http.request.uri"]
SAMPLE = "fmw-sample"  # stands in for a wildcard


class Endpoints:
    """Microsoft's endpoint list, as the web service returns it."""

    def __init__(self, path: Path):
        self.sets = json.loads(path.read_text(encoding="utf-8-sig"))
        if not isinstance(self.sets, list) or not all(isinstance(s, dict) and s.get("category") in ORDER for s in self.sets):
            raise SystemExit(f"{path} isn't the endpoint service's JSON list; see the README for the command that saves it.")
        self.patterns = [(u.lower(), s) for s in self.sets for u in s.get("urls", [])]

    def match(self, host: str):
        """(category, set IDs) for a host: the highest-priority category wins, as Microsoft directs."""
        found = [s for u, s in self.patterns if fnmatch.fnmatchcase(host.lower(), u)]
        if not found:
            return None, []
        category = min((s["category"] for s in found), key=ORDER.index)
        return category, sorted({s["id"] for s in found if s["category"] == category})

    def published(self, ids, address: str):
        """Whether an address is in the sets' published ranges; None if they publish none."""
        ranges = [ipaddress.ip_network(r) for s in self.sets if s["id"] in ids for r in s.get("ips", [])]
        ip = ipaddress.ip_address(address)
        same = [r for r in ranges if r.version == ip.version]
        return any(ip in r for r in same) if same else None

    def without_names(self):
        return sorted(s["id"] for s in self.sets if not s.get("urls"))


def decide(pac: Path, hosts, client=None) -> dict:
    node = shutil.which("node")
    if not node:
        raise SystemExit("The pac command runs the PAC file with Node.js, which isn't on this machine's path.")
    request = {"client": client, "addresses": [{"url": f"https://{h}/", "host": h} for h in hosts]}
    done = subprocess.run([node, str(Path(__file__).with_name("pac_eval.js")), str(pac)], input=json.dumps(request),
                          capture_output=True, text=True, encoding="utf-8", timeout=60)
    if done.returncode:
        reason = [line for line in done.stderr.splitlines() if "Error" in line]
        raise SystemExit(f"The PAC file didn't run: {reason[0].strip() if reason else 'unknown error'}")
    return {d["host"]: d for d in json.loads(done.stdout)["decisions"]}


def route_of(decision: dict) -> str:
    """The first choice in a PAC decision: direct, proxy or unknown."""
    if not decision.get("decision") or decision.get("unsettled"):
        return "unknown"
    return "direct" if decision["decision"].split(";")[0].strip().upper() == "DIRECT" else "proxy"


def proxy_hosts(decisions) -> set:
    found = set()
    for d in decisions.values():
        for choice in (d.get("decision") or "").split(";"):
            parts = choice.split()
            if len(parts) == 2:
                found.add(parts[1].rsplit(":", 1)[0].strip("[]").lower())
    return found


def read_streams(path: Path) -> list:
    """One entry per connection: its first time, destination, the name asked for, and whether a CONNECT was sent."""
    streams: dict = {}
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f, delimiter="\t")
        missing = [c for c in FIELDS if c not in (reader.fieldnames or [])]
        if missing:
            raise SystemExit(f"{path} lacks {', '.join(missing)}; export it with the README's tshark command.")
        for row in reader:
            if not row["tcp.stream"]:
                continue
            s = streams.setdefault(row["tcp.stream"], {"time": float(row["frame.time_epoch"]), "connect": None, "sni": None,
                                                       "address": row["ip.dst"] or row["ipv6.dst"], "port": row["tcp.dstport"]})
            if row["http.request.method"] == "CONNECT" and not s["connect"]:
                s["connect"] = row["http.request.uri"].rsplit(":", 1)[0].strip("[]").lower()
            if row["tls.handshake.extensions_server_name"] and not s["sni"]:
                s["sni"] = row["tls.handshake.extensions_server_name"].split(",")[0].lower()
    return list(streams.values())


def coverage(endpoints: Endpoints, pac: Path, policy: str, client=None):
    rows = []
    samples = {u: u.replace("*", SAMPLE) for u, _ in endpoints.patterns}
    decisions = decide(pac, sorted(set(samples.values())), client)
    for pattern, host in sorted(samples.items()):
        category, ids = endpoints.match(host)
        rows.append({"pattern": pattern, "category": category, "sets": ids, "decision": decisions[host].get("decision"),
                     "pac": route_of(decisions[host]), "list": "direct" if category in SCOPE[policy] else "proxy",
                     **({"error": decisions[host]["error"]} if "error" in decisions[host] else {})})
    return rows


def routes(endpoints: Endpoints, pac: Path, policy: str, streams, proxies, client=None):
    """Compare each connection to a listed address with the PAC file and with the list. Connections to
    anything else are counted, never named."""
    proxies = {p.lower() for p in proxies}
    names = sorted({s["connect"] or s["sni"] for s in streams if s["connect"] or s["sni"]})
    listed = [n for n in names if endpoints.match(n)[0]]
    decisions = decide(pac, listed, client)
    proxies |= proxy_hosts(decisions)
    rows, skipped = {}, {"not_listed": 0, "name_hidden_by_proxy": 0, "no_name": 0}
    for s in streams:
        name = s["connect"] or s["sni"]
        if not name:
            skipped["no_name"] += 1
        elif not s["connect"] and name in proxies:
            skipped["name_hidden_by_proxy"] += 1
        elif name not in listed:
            skipped["not_listed"] += 1
        else:
            seen = "proxy" if s["connect"] or s["address"] in proxies else "direct"
            category, ids = endpoints.match(name)
            row = rows.setdefault((name, seen), {"host": name, "category": category, "sets": ids, "seen": seen,
                                                 "pac": route_of(decisions[name]),
                                                 "list": "direct" if category in SCOPE[policy] else "proxy", "connections": 0})
            row["connections"] += 1
            if seen == "direct" and endpoints.published(ids, s["address"]) is False:
                row["outside_published_ranges"] = row.get("outside_published_ranges", 0) + 1
    return [rows[k] for k in sorted(rows)], skipped


def digest(path: Path) -> str:
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()
