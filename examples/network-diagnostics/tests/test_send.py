"""Send-EdndEvidence.ps1 against a local web server. No real monitoring tool is involved. Needs PowerShell."""
import json
import os
import shutil
import subprocess
import threading
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import pytest

KIT = Path(__file__).resolve().parents[1]
PWSH = shutil.which("pwsh") or shutil.which("powershell")
pytestmark = pytest.mark.skipif(not PWSH, reason="PowerShell isn't installed")


@pytest.fixture
def case(tmp_path):
    return Path(shutil.copytree(KIT / "sample-case", tmp_path / "case"))


def edit(case, **values):
    for f in (case / "evidence").glob("*.json"):
        r = json.loads(f.read_text(encoding="utf-8"))
        r.update(values)
        f.write_text(json.dumps(r), encoding="utf-8")


def ago(minutes):
    return (datetime.now(timezone.utc) - timedelta(minutes=minutes)).strftime("%Y-%m-%dT%H:%M:%SZ")


def run(case, target, *args, token=None):
    env = {k: v for k, v in os.environ.items() if k != "EDND_SEND_TOKEN"}
    if token:
        env["EDND_SEND_TOKEN"] = token
    return subprocess.run([PWSH, "-NoProfile", "-NonInteractive", "-File", str(KIT / "Send-EdndEvidence.ps1"),
                           "-CasePath", str(case), "-Target", target, *args],
                          capture_output=True, text=True, encoding="utf-8", env=env)


def prtg(case, *args):
    out = run(case, "Prtg", *args)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)["prtg"]


@pytest.fixture
def server():
    seen, answer = [], {"code": 200, "location": None}

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            body = self.rfile.read(int(self.headers["Content-Length"])).decode("utf-8")
            seen.append((self.path, self.headers["Authorization"], body))
            self.send_response(answer["code"])
            if answer["location"]:
                self.send_header("Location", answer["location"])
            self.send_header("Content-Length", "0")
            self.end_headers()

        def log_message(self, *args):
            pass

    s = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{s.server_port}", seen, answer
    s.shutdown()
    s.server_close()


def test_prtg_counts_failures_and_measurements(case):
    edit(case, data_origin="observed", collection_time_utc=ago(10))
    r = prtg(case)
    ch = {c["channel"]: c for c in r["result"]}
    records = [json.loads(f.read_text(encoding="utf-8")) for f in (case / "evidence").glob("*.json")]
    assert ch["Failed checks"]["value"] == sum(x["result_status"] == "Fail" for x in records) > 0
    assert 9 <= ch["Age of the oldest result"]["value"] <= 11
    assert "limitmaxwarning" not in ch["Inconclusive checks"] and ch["Inconclusive checks"]["value"] > 0
    assert 2089.9 in [c["value"] for c in r["result"]]
    assert len(ch) == len(r["result"]) <= 50
    assert "TLS-ISSUER: Fail" in r["text"]


def test_prtg_uses_the_newest_result_for_a_test(case):
    edit(case, data_origin="observed", collection_time_utc=ago(60))
    old = json.loads((case / "evidence/EV-inspected-TLS-ISSUER.json").read_text(encoding="utf-8"))
    old.update(evidence_id="EV-later-TLS-ISSUER", result_status="Pass", collection_time_utc=ago(5))
    (case / "evidence/EV-later-TLS-ISSUER.json").write_text(json.dumps(old), encoding="utf-8")
    assert {c["channel"]: c["value"] for c in prtg(case)["result"]}["Failed checks"] == 0


def test_prtg_reports_old_results(case):
    edit(case, data_origin="observed", collection_time_utc=ago(300))
    age = {c["channel"]: c for c in prtg(case, "-MaxAgeMinutes", "90")["result"]}["Age of the oldest result"]
    assert age["value"] > age["limitmaxerror"] == 90


@pytest.mark.parametrize("break_it, message", [
    (lambda c: None, "simulated"),
    (lambda c: edit(c, data_origin="observed", sensitivity="controlled"), "controlled"),
    (lambda c: edit(c, data_origin="observed", artifact_reference="../outside.json"), "outside the case"),
    (lambda c: (edit(c, data_origin="observed"), (c / "artifacts/direct-probe.json").write_text("{}")), "match its hash"),
    (lambda c: shutil.rmtree(c / "evidence"), "No evidence folder"),
    (lambda c: edit(c, data_origin="observed", collection_time_utc=ago(-60)), "future"),
])
def test_prtg_shows_a_bad_case_as_an_error(case, break_it, message):
    break_it(case)
    r = prtg(case)
    assert r["error"] == 1 and message in r["text"] and "result" not in r


def test_prtg_labels_simulated_data(case):
    assert prtg(case, "-AllowSimulated")["text"].startswith("NOT REAL DATA")


def test_nothing_is_sent_without_send(case, server):
    url, seen, _ = server
    out = run(case, "Splunk", "-Uri", url, "-AllowSimulated", token="secret-value")
    assert out.returncode == 0 and "PREVIEW" in out.stdout and not seen
    assert "secret-value" not in out.stdout


def test_splunk_events(case, server):
    url, seen, _ = server
    out = run(case, "Splunk", "-Uri", url, "-AllowSimulated", "-Send", token="secret-value")
    assert out.returncode == 0, out.stderr
    path, auth, body = seen[0]
    assert (path, auth) == ("/services/collector/event", "Splunk secret-value")
    events = [json.loads(line) for line in body.splitlines()]
    assert len(events) == 10
    e = next(e for e in events if e["event"]["evidence_id"] == "EV-inspected-TLS-ISSUER")
    assert e["time"] == int(datetime(2026, 12, 24, 6, 14, 56, tzinfo=timezone.utc).timestamp())
    assert e["event"]["measurements"]["issuers"] == ["Lab Inspection CA"]
    assert "secret-value" not in out.stdout + out.stderr


def test_log_analytics_sends_an_array_even_for_one_record(case, server):
    url, seen, _ = server
    for f in sorted((case / "evidence").glob("*.json"))[1:]:
        f.unlink()
    out = run(case, "LogAnalytics", "-Uri", url, "-DcrImmutableId", "dcr-0123abc", "-AllowSimulated", "-Send", token="t")
    assert out.returncode == 0, out.stderr
    path, auth, body = seen[0]
    assert path == "/dataCollectionRules/dcr-0123abc/streams/Custom-NetworkDiagnostics_CL?api-version=2023-01-01"
    assert auth == "Bearer t"
    rows = json.loads(body)
    assert isinstance(rows, list) and len(rows) == 1
    assert rows[0]["TimeGenerated"].endswith("Z") and rows[0]["record_id"].startswith("sha256:")


@pytest.mark.parametrize("code", [401, 500, 307])
def test_a_refused_send_fails_and_no_redirect_is_followed(case, server, code):
    url, seen, answer = server
    answer.update(code=code, location=f"{url}/elsewhere" if code == 307 else None)
    out = run(case, "Splunk", "-Uri", url, "-AllowSimulated", "-Send", token="secret-value")
    assert out.returncode != 0 and len(seen) == 1
    assert "secret-value" not in out.stdout + out.stderr


def test_https_and_a_token_are_required(case):
    out = run(case, "Splunk", "-Uri", "http://splunk.contoso.example:8088", "-AllowSimulated", "-Send", token="t")
    assert out.returncode != 0 and "https" in out.stderr
    out = run(case, "Splunk", "-Uri", "https://splunk.contoso.example:8088", "-AllowSimulated", "-Send")
    assert out.returncode != 0 and "EDND_SEND_TOKEN" in out.stderr
