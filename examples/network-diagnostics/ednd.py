#!/usr/bin/env python3
"""Collect, validate and report evidence about a network path, one observation per record.

    python ednd.py probe --case out/site-a --host service.contoso.example --source-context "site A client"
    python ednd.py handshake --case out/site-a --fields handshakes.tsv --source-context "site A client"
    python ednd.py record --case out/site-a --test-id M365-COPILOT-WSS --artifact report.json ...
    python ednd.py pac --case out/site-a --pac deployed.pac --endpoints endpoints.json --endpoints-version 2026103000 ...
    python ednd.py validate --case sample-case
    python ednd.py report --case sample-case

A case is a folder: artifacts/ (raw results), evidence/ (one JSON record per observation, each with
its artifact's SHA-256) and findings/ (conclusions a person writes and another reviews). The probe
opens ordinary TLS connections to a host you name; nothing here changes a setting or captures packets.
Python 3.9 or later. validate and report also need the jsonschema package; pac needs Node.js.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import json
import os
import socket
import ssl
import statistics
import struct
import sys
import time
from pathlib import Path

import ednd_pac

VERSION = "0.2.0"
KIT = Path(__file__).resolve().parent
UTC = dt.timezone.utc


# ---------- records ----------

def stamp(epoch: float) -> str:
    return dt.datetime.fromtimestamp(epoch, UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def write_record(args, profile, epoch, test_id, target, expected, observed, status, reference,
                 artifact: Path, limitations, measurements) -> dict:
    case = Path(args.case)
    record = {
        "evidence_id": f"EV-{args.label}-{test_id}",
        "collection_time_utc": stamp(epoch),
        "collector_id": getattr(args, "collector", None) or f"fmw-ednd-{args.command}",
        "collector_version": getattr(args, "tool_version", None) or VERSION,
        "workload": profile["workload"],
        "environment": args.environment,
        "source_context": args.source_context,
        "target": target,
        "test_id": test_id,
        "expected_result": expected,
        "observed_result": observed,
        "result_status": status,
        "authoritative_reference": reference,
        "artifact_reference": artifact.relative_to(case).as_posix(),
        "integrity_hash": "sha256:" + hashlib.sha256(artifact.read_bytes()).hexdigest(),
        "sensitivity": args.sensitivity,
        "limitations": limitations,
        "data_origin": args.data_origin,
        "measurements": measurements,
    }
    folder = case / "evidence"
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{record['evidence_id']}.json"
    if path.exists():
        raise SystemExit(f"{path} exists; evidence is never overwritten. Use another --label.")
    path.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"{status:<13}{test_id:<21}{observed}")
    return record


def save_artifact(args, name: str, data: bytes) -> Path:
    folder = Path(args.case) / "artifacts"
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / name
    if path.exists():
        raise SystemExit(f"{path} exists; evidence is never overwritten. Use another --label.")
    path.write_bytes(data)
    return path


# ---------- probe ----------

def dns_a(resolver: str, name: str, timeout: float) -> dict:
    """Ask one resolver for a name's A records (RFC 1035, UDP)."""
    host, _, port = resolver.partition("#")
    query_id = int.from_bytes(os.urandom(2), "big")
    question = b"".join(bytes([len(p)]) + p.encode("ascii") for p in name.rstrip(".").split(".")) + b"\0"
    packet = struct.pack(">6H", query_id, 0x0100, 1, 0, 0, 0) + question + struct.pack(">2H", 1, 1)
    family = socket.AF_INET6 if ":" in host else socket.AF_INET
    with socket.socket(family, socket.SOCK_DGRAM) as s:
        s.settimeout(timeout)
        s.connect((host, int(port or 53)))
        start = time.perf_counter()
        try:
            s.send(packet)
            reply = s.recv(4096)
        except OSError as error:
            return {"resolver": resolver, "error": type(error).__name__, "addresses": []}
        elapsed = (time.perf_counter() - start) * 1000
    try:
        rid, flags, qd, an, _, _ = struct.unpack(">6H", reply[:12])
        if rid != query_id:
            raise ValueError("reply ID mismatch")
        at = 12

        def skip(at):
            while reply[at]:
                if reply[at] >= 0xC0:
                    return at + 2
                at += reply[at] + 1
            return at + 1

        for _ in range(qd):
            at = skip(at) + 4
        addresses = []
        for _ in range(an):
            at = skip(at)
            rtype, _, _, length = struct.unpack(">HHIH", reply[at:at + 10])
            at += 10
            if rtype == 1 and length == 4:
                addresses.append(socket.inet_ntoa(reply[at:at + 4]))
            at += length
    except (ValueError, IndexError, struct.error, OSError) as error:
        return {"resolver": resolver, "error": f"unreadable reply: {error}", "addresses": []}
    return {"resolver": resolver, "ms": round(elapsed, 1), "rcode": flags & 15,
            "truncated": bool(flags & 0x0200), "addresses": addresses}


def connect_ms(address: str, port: int, timeout: float, count: int) -> list:
    times = []
    for _ in range(count):
        start = time.perf_counter()
        try:
            with socket.create_connection((address, port), timeout):
                times.append(round((time.perf_counter() - start) * 1000, 1))
        except OSError:
            pass
    return times


def tls_request(args, address: str) -> dict:
    """One connection: TCP, TLS (with the certificate's issuer) and a GET, timed."""
    context = ssl.create_default_context(cafile=args.ca_file)
    result = {"address": address}
    t0 = time.perf_counter()
    ms = lambda: round((time.perf_counter() - t0) * 1000, 1)
    try:
        with socket.create_connection((address, args.port), args.timeout) as raw:
            result["tcp_ms"] = ms()
            with context.wrap_socket(raw, server_hostname=args.host) as tls:
                result["tls_done_ms"] = ms()
                result["tls_version"] = tls.version()
                issuer = {k: v for part in tls.getpeercert()["issuer"] for k, v in part}
                result["issuer_organization"] = issuer.get("organizationName", "")
                result["issuer_common_name"] = issuer.get("commonName", "")
                tls.sendall(f"GET {args.path} HTTP/1.1\r\nHost: {args.host}\r\nUser-Agent: fmw-ednd/{VERSION}\r\n"
                            "Accept: */*\r\nConnection: close\r\n\r\n".encode("ascii"))
                head = b""
                total = 0
                while b"\r\n\r\n" not in head and len(head) < 65536:
                    piece = tls.recv(16384)
                    if not piece:
                        break
                    result.setdefault("header_ms", ms())
                    head += piece
                result["http_status"] = head.split(b"\r\n", 1)[0].decode("latin-1")[:60]
                head, _, body = head.partition(b"\r\n\r\n")
                while True:
                    if body:
                        result.setdefault("first_body_ms", ms())
                        total += len(body)
                    if total > args.max_bytes:
                        break
                    body = tls.recv(16384)
                    if not body:
                        break
                result["total_ms"], result["body_bytes"] = ms(), total
    except ssl.SSLCertVerificationError as error:
        result["error"] = f"certificate not trusted by this client: {error.verify_message}"
    except OSError as error:
        result["error"] = f"{type(error).__name__}: {error}"
    return result


def probe(args, profile) -> None:
    epoch = time.time()
    limits = {k: v["value"] for k, v in profile["thresholds"].items()}
    raw = {"host": args.host, "port": args.port, "path": args.path, "collector": VERSION,
           "collected": stamp(epoch), "resolvers": [], "requests": []}
    for resolver in args.resolver:
        answer = dns_a(resolver, args.host, args.timeout)
        if answer["addresses"]:
            answer["connect_ms"] = connect_ms(answer["addresses"][0], args.port, args.timeout, args.count)
        raw["resolvers"].append(answer)
    address = args.address
    if not address:
        try:
            address = socket.getaddrinfo(args.host, args.port, type=socket.SOCK_STREAM)[0][4][0]
        except OSError as error:
            raise SystemExit(f"This client can't resolve {args.host}: {error}. No evidence was written.")
    raw["requests"] = [tls_request(args, address) for _ in range(args.count)]
    artifact = save_artifact(args, f"{args.label}-probe.json", (json.dumps(raw, indent=2) + "\n").encode())

    target = f"{args.host}:{args.port} ({address})"
    common = ["Direct connections from this client at this time; a proxy the client is configured to use is not followed."]
    good = [r for r in raw["requests"] if "error" not in r]
    errors = sorted({r["error"] for r in raw["requests"] if "error" in r})

    issuers = sorted({r["issuer_organization"] or r["issuer_common_name"] for r in good})
    unknown = [i for i in issuers if i not in profile["issuer_organizations"]]
    write_record(args, profile, epoch, "TLS-ISSUER", target,
                 "Certificate issued by one of: " + ", ".join(profile["issuer_organizations"]),
                 f"Issuer: {', '.join(issuers)}" if good else f"No completed handshake: {'; '.join(errors)}",
                 "Inconclusive" if not good else "Fail" if unknown else "Pass",
                 profile["inspection_reference"], artifact,
                 common + ["The issuer list is kept by hand: a public CA the service starts using also fails until it's added.",
                           "Shows whether TLS was re-signed, not which device did it."],
                 {"issuers": issuers, "tls_versions": sorted({r["tls_version"] for r in good})})
    if not good:
        return
    tcp = statistics.median(r["tcp_ms"] for r in good)
    write_record(args, profile, epoch, "TCP-CONNECT", target,
                 "Recorded for comparison; no pass or fail on its own", f"Median {tcp:.1f} ms over {len(good)} connections",
                 "Inconclusive", profile["dns_reference"], artifact,
                 common + ["Times whatever answers TCP. If TLS-ISSUER failed, that's the inspecting device, and a low number says nothing about the service."],
                 {"median_ms": tcp, "samples": len(good)})
    if args.streaming:
        body = [r for r in good if r.get("first_body_ms") and " 200 " in r["http_status"] + " "]
        if body:
            first = statistics.median(r["first_body_ms"] for r in body)
            total = statistics.median(r["total_ms"] for r in body)
            held = first / total > limits["stream_first_byte_share"]
            text, status = f"First byte at {first:.0f} ms of {total:.0f} ms", "Warning" if held else "Pass"
            numbers = {"first_body_ms": first, "total_ms": total, "samples": len(body)}
        else:
            text, status, numbers = "No successful response with a body", "Inconclusive", {}
        write_record(args, profile, epoch, "STREAM-FIRST-BYTE", target + args.path,
                     f"A streamed response starts before {limits['stream_first_byte_share']:.0%} of its total time",
                     text, status, profile["inspection_reference"], artifact,
                     common + ["Valid only for a path known to stream its response; a slow server that sends everything at once looks the same."],
                     numbers)
    if args.resolver:
        usable = {r["resolver"]: statistics.median(r["connect_ms"]) for r in raw["resolvers"] if r.get("connect_ms")}
        spread = max(usable.values()) - min(usable.values()) if len(usable) > 1 else None
        parts = [f"{r['resolver']} -> {r['addresses'][0]} ({usable[r['resolver']]:.0f} ms)" if r["resolver"] in usable
                 else f"{r['resolver']} -> {r.get('error') or 'no reachable address'}" for r in raw["resolvers"]]
        write_record(args, profile, epoch, "DNS-RESOLVER-SPREAD", args.host,
                     f"Each resolver's answer connects within {limits['resolver_connect_spread_ms']} ms of the fastest",
                     "; ".join(parts),
                     "Inconclusive" if spread is None else
                     "Warning" if spread > limits["resolver_connect_spread_ms"] or len(usable) < len(raw["resolvers"]) else "Pass",
                     profile["dns_reference"], artifact,
                     common + ["Compares the first A record from each resolver; IPv6 answers aren't read.",
                               "If TLS-ISSUER failed, connect times are to the inspecting device and can hide the difference."],
                     {"connect_median_ms": usable, "spread_ms": round(spread, 1) if spread is not None else None})


# ---------- handshake (passive) ----------

FIELDS = ["tcp.stream", "frame.time_epoch", "tcp.flags.syn", "tcp.flags.ack", "tls.handshake.type"]


def handshake(args, profile) -> None:
    source = Path(args.fields)
    streams: dict = {}
    with source.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f, delimiter="\t")
        missing = [c for c in FIELDS if c not in (reader.fieldnames or [])]
        if missing:
            raise SystemExit(f"{source} lacks {', '.join(missing)}; export it with the README's tshark command.")
        for row in reader:
            if not row["tcp.stream"]:
                continue
            s, at = streams.setdefault(row["tcp.stream"], {}), float(row["frame.time_epoch"])
            syn, ack = (row[c].lower() in ("1", "true") for c in ("tcp.flags.syn", "tcp.flags.ack"))
            types = row["tls.handshake.type"].split(",")
            key = "syn" if syn and not ack else "synack" if syn else "hello" if types[0] == "1" else "reply" if types[0] == "2" else None
            if key:
                s.setdefault(key, at)
    whole = [s for s in streams.values() if len(s) == 4]
    if not whole:
        raise SystemExit("No complete handshake in the export; no evidence was written.")
    rtt = [(s["synack"] - s["syn"]) * 1000 for s in whole]
    excess = [(s["reply"] - s["hello"]) * 1000 - r for s, r in zip(whole, rtt)]
    limit = profile["thresholds"]["handshake_excess_ms"]["value"]
    middle = statistics.median(excess)
    artifact = save_artifact(args, f"{args.label}-handshakes.tsv", source.read_bytes())
    write_record(args, profile, min(s["syn"] for s in whole), "TLS-HANDSHAKE-GAP", args.target,
                 f"ServerHello within {limit} ms of the TCP round trip (median, 5 or more handshakes)",
                 f"TCP round trip {statistics.median(rtt):.1f} ms; ServerHello {middle:.1f} ms later than that, over {len(whole)} handshakes",
                 "Inconclusive" if len(whole) < 5 else "Warning" if middle > limit else "Pass",
                 profile["inspection_reference"], artifact,
                 ["Timing only: a slow or distant server behind a load balancer looks the same as an inspecting proxy.",
                  "A proxy that already holds a connection to the service, or serves from cache, shows no gap; a Pass doesn't rule out inspection.",
                  "Valid only when captured at the client side of the path."],
                 {"tcp_round_trip_median_ms": round(statistics.median(rtt), 1), "excess_median_ms": round(middle, 1),
                  "excess_min_ms": round(min(excess), 1), "excess_max_ms": round(max(excess), 1), "handshakes": len(whole)})


# ---------- record (another tool's result) ----------

def record(args, profile) -> None:
    source = Path(args.artifact)
    if not source.is_file():
        raise SystemExit(f"{source} isn't a file; keep the tool's own report as the artifact.")
    if args.collected:
        if not args.collected.endswith("Z") or not real_date(args.collected):
            raise SystemExit("--collected must be UTC, such as 2026-12-24T15:00:00Z")
        epoch = dt.datetime.fromisoformat(args.collected.replace("Z", "+00:00")).timestamp()
    else:
        epoch = source.stat().st_mtime
    artifact = save_artifact(args, f"{args.label}-{args.test_id}{source.suffix}", source.read_bytes())
    write_record(args, profile, epoch, args.test_id, args.target, args.expected, args.observed, args.status,
                 args.reference, artifact, args.limitation, {})


# ---------- pac ----------

def some(items, limit=5) -> str:
    items = list(items)
    return ", ".join(items[:limit]) + (f" and {len(items) - limit} more" if len(items) > limit else "")


def pac(args, profile) -> None:
    epoch = time.time()
    pac_file, listing = Path(args.pac), Path(args.endpoints)
    for path in (pac_file, listing):
        if not path.is_file():
            raise SystemExit(f"{path} isn't a file")
    endpoints = ednd_pac.Endpoints(listing)
    scope = " and ".join(ednd_pac.SCOPE[args.policy])
    base = {"pac_sha256": ednd_pac.digest(pac_file), "endpoints_sha256": ednd_pac.digest(listing),
            "endpoints_version": args.endpoints_version, "policy": f"{scope} direct, everything else to the proxy"}
    target = f"PAC file {base['pac_sha256'][7:19]}, endpoint list {args.endpoints_version}"
    reference = profile["pac_reference"]

    rows = ednd_pac.coverage(endpoints, pac_file, args.policy, args.client_address)
    nameless = endpoints.without_names()
    artifact = save_artifact(args, f"{args.label}-pac-coverage.json", (json.dumps({**base, "sets_without_names": nameless, "addresses": rows}, indent=2) + "\n").encode())
    wrong = [r["pattern"] for r in rows if r["list"] == "direct" and r["pac"] == "proxy"]
    extra = [r["pattern"] for r in rows if r["list"] == "proxy" and r["pac"] == "direct"]
    unknown = [r["pattern"] for r in rows if r["pac"] == "unknown"]
    text = [f"{len(rows)} addresses checked"]
    text += [f"sent to the proxy but listed as direct: {some(wrong)}"] if wrong else []
    text += [f"sent direct beyond the policy: {some(extra)}"] if extra else []
    text += [f"not settled: {some(unknown)}"] if unknown else []
    text += ["all as the policy asks"] if len(text) == 1 else []
    write_record(args, profile, epoch, "PAC-COVERAGE", target, f"{scope} addresses go direct; all others go to the proxy",
                 "; ".join(text), "Fail" if wrong else "Warning" if extra else "Inconclusive" if unknown else "Pass", reference, artifact,
                 ["Reads what the PAC file decides, not what any client did.",
                  "A wildcard is tested with one made-up name, so an exception inside it can be missed.",
                  "A decision that depends on DNS or the clock is reported as not settled."]
                 + ([f"Endpoint sets {', '.join(map(str, nameless))} publish no names, so a PAC file can't steer them; check them against routes and firewall rules."] if nameless else []),
                 {"addresses": len(rows), "wrongly_proxied": len(wrong), "beyond_policy": len(extra), "not_settled": len(unknown)})
    if not args.fields:
        return

    streams = ednd_pac.read_streams(Path(args.fields))
    seen, skipped = ednd_pac.routes(endpoints, pac_file, args.policy, streams, args.proxy_address, args.client_address)
    artifact = save_artifact(args, f"{args.label}-pac-routes.json", (json.dumps({**base, "connections_not_reported": skipped, "routes": seen}, indent=2) + "\n").encode())
    when = min((s["time"] for s in streams), default=epoch)
    limits = ["Covers only the connections in this capture; an address nobody used isn't tested.",
              "A direct route isn't proof that nothing decrypted the traffic; read TLS-ISSUER for that.",
              "UDP isn't read, so Teams media and QUIC connections aren't covered.",
              f"Connections left out: {skipped['not_listed']} to unlisted names, {skipped['no_name']} with no visible name, {skipped['name_hidden_by_proxy']} whose name an encrypted proxy connection hides."]
    count = sum(r["connections"] for r in seen)
    for test_id, key, expected, label in (
            ("PAC-ROUTE", "pac", "Each connection takes the route the PAC file decides", "PAC says"),
            ("ENDPOINT-ROUTE", "list", f"{scope} connections go direct; all others go to the proxy", "list says")):
        off = [r for r in seen if r[key] not in ("unknown", r["seen"])]
        settled = [r for r in seen if r[key] != "unknown"]
        observed = ("No connection to a listed address" if not seen else
                    f"{count} connections to {len({r['host'] for r in seen})} listed addresses; " +
                    (some(f"{r['host']} went {r['seen']}, {label} {r[key]}" for r in off) if off else "every settled one matches"))
        odd = [r["host"] for r in seen if r.get("outside_published_ranges")]
        if odd and key == "list":
            observed += f"; direct to an address outside the published ranges: {some(odd)}"
        write_record(args, profile, when, test_id, target, expected, observed,
                     "Fail" if off else "Inconclusive" if not settled else "Warning" if odd and key == "list" else "Pass",
                     reference, artifact, limits, {"connections": count, "mismatched_addresses": len({r["host"] for r in off})})


# ---------- validate and report ----------

def real_date(value) -> bool:
    try:
        dt.datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        return True
    except ValueError:
        return False


def load(case: Path):
    """Return (evidence by id, findings by id, problems)."""
    try:
        from jsonschema import Draft202012Validator
    except ImportError:
        raise SystemExit("This command needs jsonschema: python -m pip install jsonschema")
    problems, found = [], {}
    for kind, key, folder in (("evidence", "evidence_id", "evidence"), ("finding", "finding_id", "findings")):
        check = Draft202012Validator(json.loads((KIT / "schema" / f"{kind}.schema.json").read_text(encoding="utf-8")))
        found[kind] = {}
        for path in sorted((case / folder).glob("*.json")):
            try:
                record = json.loads(path.read_text(encoding="utf-8"))
            except ValueError as error:
                problems.append(f"{path.name}: not JSON: {error}")
                continue
            errors = sorted(check.iter_errors(record), key=lambda e: list(map(str, e.path)))
            for error in errors:
                where = "/".join(map(str, error.path)) or "record"
                problems.append(f"{path.name}: {where}: {error.message}")
            if errors:
                continue
            if record[key] in found[kind]:
                problems.append(f"{path.name}: {record[key]} is used twice")
            found[kind][record[key]] = record
            for field in ("collection_time_utc", "reviewed_at_utc"):
                if field in record and not real_date(record[field]):
                    problems.append(f"{path.name}: {field}: {record[field]} isn't a real date")
    evidence, findings = found["evidence"], found["finding"]
    if not evidence:
        problems.append("no valid evidence record in the case")
    root = case.resolve()
    for eid, record in evidence.items():
        artifact = (case / record["artifact_reference"]).resolve()
        if root not in artifact.parents:
            problems.append(f"{eid}: artifact is outside the case folder")
        elif not artifact.is_file():
            problems.append(f"{eid}: artifact {record['artifact_reference']} is missing")
        elif "sha256:" + hashlib.sha256(artifact.read_bytes()).hexdigest() != record["integrity_hash"].lower():
            problems.append(f"{eid}: artifact hash doesn't match; the file changed after collection")
    for fid, finding in findings.items():
        support, against = finding["supporting_evidence"], finding["conflicting_evidence"]
        for eid in sorted(set(support + against) - set(evidence)):
            problems.append(f"{fid}: cites {eid}, which isn't a valid record in this case")
        for eid in sorted(set(support) & set(against)):
            problems.append(f"{fid}: {eid} is listed as both supporting and conflicting")
        sources = {evidence[e]["integrity_hash"].lower() for e in support if e in evidence}
        if finding["confidence_level"] == "C2" and len(sources) < 2:
            problems.append(f"{fid}: C2 needs evidence from two artifacts; records from one artifact aren't independent")
        cited = [evidence[e] for e in support if e in evidence]
        if finding["confidence_level"] == "C3" and cited and all(r["result_status"] == "Inconclusive" for r in cited):
            problems.append(f"{fid}: C3 can't rest only on inconclusive evidence")
    return evidence, findings, problems


def validate(args, profile=None) -> int:
    evidence, findings, problems = load(Path(args.case))
    for p in problems:
        print("PROBLEM  " + p)
    print(f"{len(evidence)} evidence record(s), {len(findings)} finding(s), {len(problems)} problem(s)")
    return 1 if problems else 0


def report(args, profile=None) -> int:
    case = Path(args.case)
    evidence, findings, problems = load(case)
    if problems:
        return validate(args)
    uses = json.loads((KIT / "config" / "requirements.json").read_text(encoding="utf-8"))["checks"]
    cell = lambda v: str(v).replace("|", "\\|").replace("\n", " ")
    out = ["# Network diagnostics report", "",
           "Generated by `ednd.py report` from validated records. A record supports a control's assessment; the assessor or authorizing official decides.", ""]
    origins = {r["data_origin"] for r in evidence.values()}
    if "simulated" in origins:
        out += ["**This case contains simulated evidence. It shows the method, not any agency's network.**", ""]
    if "derived" in origins:
        out += ["**Records marked derived stand in for a signal this cloud doesn't provide.**", ""]
    out += ["## Findings", ""]
    for fid, f in sorted(findings.items()):
        who = f"{f['reviewer']}, {f['reviewed_at_utc']}" if "reviewer" in f else "no reviewer yet"
        out += [f"### {fid}: {f['confidence_level']}, {f['claim_type']}", "", f["finding_statement"], "",
                f"- Review: {f['reviewer_status']} ({who})",
                f"- Supporting: {', '.join(f['supporting_evidence']) or 'none'}",
                f"- Conflicting: {', '.join(f['conflicting_evidence']) or 'none'}"]
        if "controlled_validation" in f:
            out.append(f"- Controlled validation: {f['controlled_validation']}")
        out += [f"- Other explanations: {'; '.join(f['alternative_explanations']) or 'none listed'}",
                f"- Next validation: {'; '.join(f['recommended_validation']) or 'none listed'}",
                f"- Recommended action: {f['recommended_action']}", ""]
    out += ["## Evidence", "", "| Record | Origin | Status | Observed | Can support |", "|---|---|---|---|---|"]
    for eid, r in sorted(evidence.items()):
        out.append(f"| {eid} | {r['data_origin']} | {r['result_status']} | {cell(r['observed_result'])} | "
                   f"{', '.join(uses.get(r['test_id'], {}).get('controls', [])) or 'not mapped'} |")
    out += ["", "## What the evidence doesn't show", ""]
    out += [f"- {text}" for text in dict.fromkeys(t for _, r in sorted(evidence.items()) for t in r["limitations"])]
    (case / "report.md").write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")
    print(f"wrote {case / 'report.md'}")
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    for name, text in (("probe", "test a host from this client"), ("handshake", "read exported handshake timings"),
                       ("record", "keep another tool's report as evidence"),
                       ("pac", "compare a PAC file with the endpoint list and a capture"),
                       ("validate", "check a case"), ("report", "check a case and write report.md")):
        p = commands.add_parser(name, help=text)
        p.add_argument("--case", required=True, help="the case folder")
        if name in ("validate", "report"):
            continue
        p.add_argument("--label", default=name, help="names this collection; part of each evidence ID")
        p.add_argument("--profile", default=str(KIT / "config" / "profile.m365-copilot.json"), help="workload profile")
        p.add_argument("--source-context", required=True, help="where this ran, in neutral terms")
        p.add_argument("--environment", choices=["lab", "test", "production"], default="test")
        p.add_argument("--data-origin", choices=["observed", "simulated", "derived"], default="observed")
        p.add_argument("--sensitivity", choices=["public", "internal", "controlled"], default="internal")
        if name == "handshake":
            p.add_argument("--fields", required=True, help="tab-separated tshark export")
            p.add_argument("--target", default="the captured service", help="what the capture was filtered to")
        elif name == "pac":
            p.add_argument("--pac", required=True, help="the PAC file clients use, saved to disk")
            p.add_argument("--endpoints", required=True, help="the endpoint web service's JSON, saved to disk")
            p.add_argument("--endpoints-version", required=True, help="the list's version, from the web service's version method")
            p.add_argument("--policy", choices=["1", "2"], default="1", help="1: Optimize direct; 2: Optimize and Allow direct (Get-PacFile's types)")
            p.add_argument("--fields", help="tab-separated tshark export of a client's connections; adds the two route checks")
            p.add_argument("--proxy-address", action="append", default=[], help="the proxy's IP address, if it isn't sent CONNECT requests; repeat for each")
            p.add_argument("--client-address", help="what the PAC file's myIpAddress() returns")
        elif name == "record":
            p.add_argument("--artifact", required=True, help="the other tool's own report; it is copied and hashed")
            p.add_argument("--collector", required=True, help="the tool that made the report")
            p.add_argument("--tool-version", required=True)
            p.add_argument("--test-id", required=True)
            p.add_argument("--target", required=True)
            p.add_argument("--expected", required=True, help="the requirement, as its source states it")
            p.add_argument("--observed", required=True, help="the result, as the report states it")
            p.add_argument("--status", required=True, choices=["Pass", "Fail", "Warning", "Inconclusive"])
            p.add_argument("--reference", required=True, help="the page the requirement comes from")
            p.add_argument("--limitation", required=True, action="append", help="what this result doesn't show; repeat for each")
            p.add_argument("--collected", help="UTC time of the test; default is the report file's time")
        else:
            p.add_argument("--host", required=True)
            p.add_argument("--port", type=int, default=443)
            p.add_argument("--path", default="/")
            p.add_argument("--address", help="connect here instead of resolving the host")
            p.add_argument("--resolver", action="append", default=[], help="resolver to compare, as IP or IP#port; repeat for each")
            p.add_argument("--streaming", action="store_true", help="--path is known to stream its response")
            p.add_argument("--ca-file", help="extra trusted CA file (PEM); default is this client's trust store")
            p.add_argument("--count", type=int, default=5)
            p.add_argument("--timeout", type=float, default=10)
            p.add_argument("--max-bytes", type=int, default=1_000_000)
    args = parser.parse_args(argv)
    if args.command in ("validate", "report"):
        return {"validate": validate, "report": report}[args.command](args)
    profile = json.loads(Path(args.profile).read_text(encoding="utf-8"))
    if args.command == "probe" and args.count < 1:
        parser.error("--count must be 1 or more")
    {"probe": probe, "handshake": handshake, "record": record, "pac": pac}[args.command](args, profile)
    return 0


if __name__ == "__main__":
    sys.exit(main())
