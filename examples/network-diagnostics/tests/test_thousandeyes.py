"""Get-ThousandEyesEvidence.ps1 on made-up results and a local web server. No ThousandEyes account is involved."""
import json
import os
import shutil
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import pytest

KIT = Path(__file__).resolve().parents[1]
FIXTURE = KIT / "tests/fixtures/thousandeyes-http-server.json"
HOST = "service.contoso.example"
PWSH = shutil.which("pwsh") or shutil.which("powershell")
pytestmark = pytest.mark.skipif(not PWSH, reason="PowerShell isn't installed")


def run(case, *args, token="secret-value", host=HOST):
    env = {k: v for k, v in os.environ.items() if k != "EDND_TE_TOKEN"}
    if token:
        env["EDND_TE_TOKEN"] = token
    out = subprocess.run([PWSH, "-NoProfile", "-NonInteractive", "-File", str(KIT / "Get-ThousandEyesEvidence.ps1"),
                          "-CasePath", str(case), "-TargetHost", host, "-DataOrigin", "simulated", *args],
                         capture_output=True, text=True, encoding="utf-8", env=env)
    assert "secret-value" not in out.stdout + out.stderr
    return out


def records(case):
    found = [json.loads(f.read_text(encoding="utf-8")) for f in sorted((case / "evidence").glob("*.json"))]
    return {r["evidence_id"].split("-")[2]: r for r in found}


def data():
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


def from_file(tmp_path, page, **kw):
    path = tmp_path / "in.json"
    path.write_text(json.dumps(page), encoding="utf-8")
    return run(tmp_path / "case", "-InputPath", str(path), **kw)


def test_each_agent_is_judged_and_the_case_is_valid(tmp_path):
    out = run(tmp_path / "case", "-InputPath", str(FIXTURE))
    assert out.returncode == 0, out.stderr
    r = records(tmp_path / "case")
    assert {k: v["result_status"] for k, v in r.items()} == {"1001": "Pass", "1002": "Fail", "1003": "Fail", "1004": "Inconclusive"}
    assert r["1002"]["measurements"]["issuers"] == ["Contoso Inspection CA"]
    assert r["1003"]["measurements"]["rounds_not_on_list"] == 1 and r["1003"]["measurements"]["tls_median_ms"] == 40
    assert "unable to get local issuer" in r["1004"]["observed_result"]
    assert r["1001"]["collection_time_utc"] == "2026-12-24T15:05:00Z"
    check = subprocess.run([sys.executable, str(KIT / "ednd.py"), "validate", "--case", str(tmp_path / "case")], capture_output=True, text=True)
    assert "4 evidence record(s), 0 finding(s), 0 problem(s)" in check.stdout


def test_evidence_is_never_overwritten(tmp_path):
    assert run(tmp_path / "case", "-InputPath", str(FIXTURE)).returncode == 0
    before = {f: f.read_bytes() for f in (tmp_path / "case").rglob("*.json")}
    out = run(tmp_path / "case", "-InputPath", str(FIXTURE))
    assert out.returncode != 0 and "never overwritten" in out.stderr
    assert before == {f: f.read_bytes() for f in (tmp_path / "case").rglob("*.json")}


def test_order_of_certificates_does_not_matter(tmp_path):
    page = data()
    for r in page["results"]:
        r.get("sslCertificates", []).reverse()
    assert from_file(tmp_path, page).returncode == 0
    assert records(tmp_path / "case")["1002"]["result_status"] == "Fail"


@pytest.mark.parametrize("host, status", [("other.contoso.example", "Pass"), ("a.b.contoso.example", "Inconclusive"),
                                          ("service.fabrikam.example", "Inconclusive")])
def test_only_a_certificate_that_names_the_host_counts(tmp_path, host, status):
    assert run(tmp_path / "case", "-InputPath", str(FIXTURE), host=host).returncode == 0
    assert records(tmp_path / "case")["1001"]["result_status"] == status


def test_missing_or_untrusted_certificates_are_not_a_pass(tmp_path):
    page = data()
    a = [r for r in page["results"] if r["agent"]["agentId"] == "1001"]
    del a[0]["sslCertificates"]
    c = next(r for r in page["results"] if r["agent"]["agentId"] == "1002")
    page["results"] = a + [c]
    c["sslCertificates"][1].update(issuerName="Microsoft Azure RSA TLS Issuing CA 03", hasValidSigningCert=False)
    assert from_file(tmp_path, page).returncode == 0
    assert {r["result_status"] for r in records(tmp_path / "case").values()} == {"Warning"}


@pytest.mark.parametrize("page, message", [({"results": []}, "empty"), ({"error": "x"}, "no 'results'"),
                                           ({"results": [{"date": "2026-12-24T15:00:00Z"}]}, "no agent")])
def test_unreadable_results_write_nothing(tmp_path, page, message):
    out = from_file(tmp_path, page)
    assert out.returncode != 0 and message in " ".join(out.stderr.split()) and not (tmp_path / "case").exists()


@pytest.fixture
def server():
    state = {"seen": [], "pages": {}, "code": 200}

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            state["seen"].append((self.path, self.headers["Authorization"]))
            body = json.dumps(state["pages"].get("second" if "cursor" in self.path else "first", {})).encode()
            self.send_response(state["code"])
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            pass

    s = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    state["url"] = f"http://127.0.0.1:{s.server_port}"
    yield state
    s.shutdown()
    s.server_close()


def test_every_page_is_read(tmp_path, server):
    first, second = data(), data()
    first["results"], second["results"] = first["results"][:3], second["results"][3:]
    first["_links"]["next"] = {"href": server["url"] + "/v7/test-results/5001/http-server?cursor=abc"}
    server["pages"] = {"first": first, "second": second}
    out = run(tmp_path / "case", "-ApiBase", server["url"] + "/v7", "-TestId", "5001", "-AccountGroupId", "77")
    assert out.returncode == 0, out.stderr
    assert server["seen"][0] == ("/v7/test-results/5001/http-server?expand=certificate&window=12h&aid=77", "Bearer secret-value")
    assert len(server["seen"]) == 2 and records(tmp_path / "case")["1003"]["measurements"]["rounds"] == 2
    assert len(json.loads((tmp_path / "case/artifacts/thousandeyes-http-server.json").read_text())["pages"]) == 2


@pytest.mark.parametrize("link, message", [("https://collector.fabrikam.example/v7/x", "another server"), ("same", "repeat")])
def test_a_bad_next_link_stops_the_run(tmp_path, server, link, message):
    page = data()
    page["_links"]["next"] = {"href": server["url"] + "/v7/loop?cursor=a" if link == "same" else link}
    server["pages"] = {"first": page, "second": page}
    out = run(tmp_path / "case", "-ApiBase", server["url"] + "/v7", "-TestId", "5001")
    assert out.returncode != 0 and message in out.stderr and not (tmp_path / "case").exists()


def test_refused_requests_and_wrong_servers_write_nothing(tmp_path, server):
    server["code"] = 401
    assert run(tmp_path / "case", "-ApiBase", server["url"], "-TestId", "5001").returncode != 0
    out = run(tmp_path / "case", "-ApiBase", "https://api.thousandeyes.us.fabrikam.example/v7", "-TestId", "5001")
    assert out.returncode != 0 and "ApiBase must be" in out.stderr
    out = run(tmp_path / "case", "-ApiBase", server["url"], "-TestId", "5001", token=None)
    assert out.returncode != 0 and "EDND_TE_TOKEN" in out.stderr
    assert not (tmp_path / "case").exists()
