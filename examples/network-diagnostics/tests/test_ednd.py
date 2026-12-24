"""Tests for the network diagnostics kit: a local TLS service stands in for both kinds of path."""
import contextlib
import datetime as dt
import io
import json
import shutil
import socket
import ssl
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KIT))
import ednd  # noqa: E402

HOST = "service.contoso.example"


def run(*argv):
    with contextlib.redirect_stdout(io.StringIO()) as out:
        code = ednd.main(list(argv))
    return code, out.getvalue()


def make_cert(folder: Path, organization: str) -> Path:
    from cryptography import x509
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import ec
    from cryptography.x509.oid import NameOID
    now = dt.datetime(2026, 1, 1)
    name = lambda o, c: x509.Name([x509.NameAttribute(NameOID.ORGANIZATION_NAME, o), x509.NameAttribute(NameOID.COMMON_NAME, c)])
    ca_key, key = ec.generate_private_key(ec.SECP256R1()), ec.generate_private_key(ec.SECP256R1())

    def build(subject, public, ca):
        ski = x509.SubjectKeyIdentifier.from_public_key(public)
        aki = x509.AuthorityKeyIdentifier.from_issuer_public_key(ca_key.public_key())
        usage = x509.KeyUsage(not ca, False, False, False, False, ca, ca, False, False)
        b = (x509.CertificateBuilder().subject_name(subject).issuer_name(name(organization, "Test Root")).public_key(public)
             .serial_number(x509.random_serial_number()).not_valid_before(now).not_valid_after(now + dt.timedelta(days=36500))
             .add_extension(x509.BasicConstraints(ca, None), True).add_extension(ski, False).add_extension(aki, False)
             .add_extension(usage, True))
        if not ca:
            b = b.add_extension(x509.SubjectAlternativeName([x509.DNSName(HOST)]), False)
        return b.sign(ca_key, hashes.SHA256())

    pem = serialization.Encoding.PEM
    (folder / "ca.pem").write_bytes(build(name(organization, "Test Root"), ca_key.public_key(), True).public_bytes(pem))
    (folder / "server.pem").write_bytes(
        key.private_bytes(pem, serialization.PrivateFormat.PKCS8, serialization.NoEncryption())
        + build(name("Contoso", HOST), key.public_key(), False).public_bytes(pem))
    return folder / "ca.pem"


class Service:
    """A TLS server whose body streams (hold=False) or arrives at once after the same time (hold=True)."""

    def __init__(self, folder, hold):
        self.context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        self.context.load_cert_chain(folder / "server.pem")
        self.hold, self.listener = hold, socket.create_server(("127.0.0.1", 0))
        self.port = self.listener.getsockname()[1]
        threading.Thread(target=self.serve, daemon=True).start()

    def serve(self):
        while True:
            try:
                client, _ = self.listener.accept()
            except OSError:
                return
            with contextlib.suppress(OSError), self.context.wrap_socket(client, server_side=True) as tls:
                tls.recv(4096)
                tls.sendall(b"HTTP/1.1 200 OK\r\nConnection: close\r\n\r\n")
                for _ in range(5):
                    if not self.hold:
                        tls.sendall(b"token ")
                    time.sleep(0.04)
                if self.hold:
                    tls.sendall(b"token " * 5)


class Case(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.dir)
        self.case = self.dir / "case"

    def record(self, name):
        return json.loads((self.case / "evidence" / f"EV-{name}.json").read_text())


class ProbeTests(Case):
    def probe(self, organization, hold, *extra):
        ca = make_cert(self.dir, organization)
        service = Service(self.dir, hold)
        self.addCleanup(service.listener.close)
        return run("probe", "--case", str(self.case), "--label", "t", "--host", HOST, "--address", "127.0.0.1", "--port", str(service.port),
                   "--path", "/stream", "--streaming", "--count", "2", "--timeout", "3", "--source-context", "unit test", *extra, *(["--ca-file", str(ca)] if "--no-ca" not in extra else []))

    def test_expected_issuer_and_stream_pass(self):
        self.probe("DigiCert Inc", False)
        self.assertEqual(self.record("t-TLS-ISSUER")["result_status"], "Pass")
        self.assertEqual(self.record("t-STREAM-FIRST-BYTE")["result_status"], "Pass")
        self.assertEqual(run("validate", "--case", str(self.case))[0], 0)

    def test_other_issuer_fails_and_held_stream_warns(self):
        self.probe("Fictional Inspection CA", True)
        self.assertEqual(self.record("t-TLS-ISSUER")["result_status"], "Fail")
        self.assertEqual(self.record("t-STREAM-FIRST-BYTE")["result_status"], "Warning")

    def test_tcp_connect_never_passes(self):
        self.probe("DigiCert Inc", False)
        self.assertEqual(self.record("t-TCP-CONNECT")["result_status"], "Inconclusive")

    def test_untrusted_certificate_is_inconclusive(self):
        make_cert(self.dir, "Untrusted")
        service = Service(self.dir, False)
        self.addCleanup(service.listener.close)
        run("probe", "--case", str(self.case), "--label", "t", "--host", HOST, "--address", "127.0.0.1", "--port", str(service.port),
            "--count", "1", "--source-context", "unit test")
        self.assertEqual(self.record("t-TLS-ISSUER")["result_status"], "Inconclusive")

    def test_evidence_is_never_overwritten(self):
        self.probe("DigiCert Inc", False)
        with self.assertRaises(SystemExit):
            self.probe("DigiCert Inc", False)

    def test_dns_reply_with_a_cname_and_silent_resolver(self):
        server = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        server.bind(("127.0.0.1", 0))
        self.addCleanup(server.close)

        def answer():
            q, who = server.recvfrom(512)
            server.sendto(q[:2] + b"\x81\x80\0\1\0\2\0\0\0\0" + q[12:] + b"\xc0\x0c\0\5\0\1\0\0\0\x3c\0\4\1a\xc0\x0c"
                          + b"\xc0\x0c\0\1\0\1\0\0\0\x3c\0\4\x0a\1\2\3", who)

        threading.Thread(target=answer, daemon=True).start()
        resolver = f"127.0.0.1#{server.getsockname()[1]}"
        self.assertEqual(ednd.dns_a(resolver, HOST, 2)["addresses"], ["10.1.2.3"])
        self.assertIn("error", ednd.dns_a(resolver, HOST, 0.2))


class HandshakeTests(Case):
    def export(self, gap, streams=5):
        lines = ["\t".join(ednd.FIELDS)]
        for i in range(streams):
            t = 1798092000 + i
            for at, syn, ack, kind in ((0, 1, 0, ""), (.02, 1, 1, ""), (.021, 0, 1, "1"), (.041 + gap, 0, 1, "2")):
                lines.append(f"{i}\t{t + at:.6f}\t{syn}\t{ack}\t{kind}")
        path = self.dir / "h.tsv"
        path.write_text("\n".join(lines) + "\n")
        run("handshake", "--case", str(self.case), "--label", "t", "--fields", str(path), "--source-context", "unit test")
        return self.record("t-TLS-HANDSHAKE-GAP")

    def test_small_gap_passes(self):
        self.assertEqual(self.export(0.001)["result_status"], "Pass")

    def test_large_gap_warns_but_never_fails(self):
        self.assertEqual(self.export(0.045)["result_status"], "Warning")

    def test_few_handshakes_are_inconclusive(self):
        self.assertEqual(self.export(0.045, 4)["result_status"], "Inconclusive")


class RecordTests(Case):
    def test_another_tools_report_becomes_evidence(self):
        report = self.dir / "report.json"
        report.write_text("{}")
        args = ["record", "--case", str(self.case), "--label", "t", "--artifact", str(report), "--collector", "example-tool", "--tool-version", "1",
                "--test-id", "M365-COPILOT-WSS", "--target", HOST, "--expected", "WebSocket connects", "--observed", "Failed", "--status", "Fail",
                "--reference", "https://learn.microsoft.com/", "--limitation", "One client", "--source-context", "unit test"]
        with self.assertRaises(SystemExit):
            run(*args, "--collected", "2026-12-24T10:00:00-05:00")
        run(*args, "--collected", "2026-12-24T15:00:00Z")
        self.assertEqual(self.record("t-M365-COPILOT-WSS")["collection_time_utc"], "2026-12-24T15:00:00Z")
        self.assertEqual(run("validate", "--case", str(self.case))[0], 0)


class PacTests(Case):
    """Needs Node.js, which runs the PAC file; the tests fail rather than skip without it."""
    INPUTS = KIT / "sample-case-pac" / "inputs"

    def pac(self, pac, rows=None, policy="1", *extra):
        args = ["pac", "--case", str(self.case), "--label", "t", "--pac", str(pac), "--endpoints", str(self.INPUTS / "endpoints.json"),
                "--endpoints-version", "test", "--policy", policy, "--source-context", "unit test", *extra]
        if rows is not None:
            path = self.dir / "routes.tsv"
            path.write_text("\n".join("\t".join(map(str, r)) for r in [ednd.ednd_pac.FIELDS] + rows) + "\n")
            args += ["--fields", str(path)]
        run(*args)

    def written(self, body):
        path = self.dir / "test.pac"
        path.write_text("function FindProxyForURL(url, host) {" + body + "}")
        return path

    @staticmethod
    def direct(stream, host, address):
        return [stream, "1798092000.0", address, "", 443, host, "", ""]

    @staticmethod
    def proxied(stream, host):
        return [stream, "1798092000.0", "10.9.0.30", "", 8080, "", "CONNECT", host + ":443"]

    def status(self, test):
        return self.record("t-" + test)["result_status"]

    def test_correct_file_passes(self):
        self.pac(self.INPUTS / "correct.pac")
        self.assertEqual(self.status("PAC-COVERAGE"), "Pass")

    def test_only_the_planted_fault_is_flagged(self):
        self.pac(self.INPUTS / "faulty.pac", [self.direct(0, "mail.contoso.example", "10.9.0.10"), self.proxied(1, "team.files.contoso.example"),
                                              self.proxied(2, "login.contoso.example")])
        coverage = self.record("t-PAC-COVERAGE")
        self.assertEqual((coverage["result_status"], coverage["measurements"]["wrongly_proxied"]), ("Fail", 1))
        self.assertIn("*.files.contoso.example", coverage["observed_result"])
        self.assertEqual(self.status("PAC-ROUTE"), "Pass")
        route = self.record("t-ENDPOINT-ROUTE")
        self.assertEqual((route["result_status"], route["measurements"]["mismatched_addresses"]), ("Fail", 1))
        self.assertIn("team.files.contoso.example went proxy", route["observed_result"])

    def test_client_that_ignores_the_file(self):
        self.pac(self.INPUTS / "correct.pac", [self.direct(0, "login.contoso.example", "10.9.0.12")])
        self.assertEqual(self.status("PAC-ROUTE"), "Fail")

    def test_type_2_expects_allow_direct(self):
        self.pac(self.INPUTS / "correct.pac", None, "2")
        self.assertIn("login.contoso.example", self.record("t-PAC-COVERAGE")["observed_result"])

    def test_everything_direct_is_wider_than_the_policy(self):
        self.pac(self.written('return "DIRECT";'))
        self.assertEqual(self.status("PAC-COVERAGE"), "Warning")

    def test_dns_dependent_decision_isnt_settled(self):
        self.pac(self.written('if (host == "help.contoso.example" && !isInNet(dnsResolve(host) || host, "10.0.0.0", "255.0.0.0")) return "PROXY p:1";'
                              'return (shExpMatch(host, "mail.*") || dnsDomainIs(host, ".files.contoso.example")) ? "DIRECT" : "PROXY p:1";'))
        self.assertEqual(self.status("PAC-COVERAGE"), "Inconclusive")

    def test_unlisted_names_are_counted_not_recorded(self):
        self.pac(self.INPUTS / "correct.pac", [self.direct(0, "private.fabrikam.example", "10.9.0.99")])
        self.assertEqual(self.status("ENDPOINT-ROUTE"), "Inconclusive")
        for path in self.case.rglob("*.json"):
            self.assertNotIn("fabrikam", path.read_text())

    def test_direct_to_an_unpublished_address_warns(self):
        self.pac(self.INPUTS / "correct.pac", [self.direct(0, "mail.contoso.example", "10.9.0.99")])
        self.assertEqual(self.status("ENDPOINT-ROUTE"), "Warning")

    def test_highest_priority_category_wins(self):
        listing = self.dir / "e.json"
        listing.write_text(json.dumps([{"id": 1, "urls": ["*.contoso.example"], "category": "Default"}, {"id": 2, "urls": ["mail.contoso.example"], "category": "Optimize"}]))
        self.assertEqual(ednd.ednd_pac.Endpoints(listing).match("mail.contoso.example"), ("Optimize", [2]))

    def test_broken_file_stops_without_evidence(self):
        with self.assertRaises(SystemExit):
            self.pac(self.written("return ("))
        self.assertFalse(self.case.exists())

    def test_sample_case(self):
        shutil.copytree(KIT / "sample-case-pac", self.case)
        before = (self.case / "report.md").read_text(encoding="utf-8")
        self.assertEqual(run("report", "--case", str(self.case))[0], 0)
        self.assertEqual((self.case / "report.md").read_text(encoding="utf-8"), before)


class ValidateTests(Case):
    def setUp(self):
        super().setUp()
        shutil.copytree(KIT / "sample-case", self.case)

    def change(self, path, **values):
        file = self.case / path
        data = json.loads(file.read_text())
        data.update(values)
        file.write_text(json.dumps({k: v for k, v in data.items() if v is not None}))

    def assertProblem(self, text):
        code, out = run("validate", "--case", str(self.case))
        self.assertEqual(code, 1, out)
        self.assertIn(text, out)

    def test_sample_case_is_valid_and_its_report_is_current(self):
        before = (self.case / "report.md").read_text(encoding="utf-8")
        self.assertEqual(run("report", "--case", str(self.case))[0], 0)
        self.assertEqual((self.case / "report.md").read_text(encoding="utf-8"), before)
        self.assertIn("simulated evidence", before)

    def test_confirmed_with_no_evidence(self):
        self.change("findings/FN-001.json", supporting_evidence=[])
        self.assertProblem("supporting_evidence")

    def test_same_record_on_both_sides(self):
        self.change("findings/FN-001.json", conflicting_evidence=["EV-inspected-TLS-ISSUER"])
        self.assertProblem("both supporting and conflicting")

    def test_unknown_record(self):
        self.change("findings/FN-001.json", supporting_evidence=["EV-nowhere"])
        self.assertProblem("isn't a valid record")

    def test_supported_needs_two_artifacts(self):
        self.change("findings/FN-003.json", supporting_evidence=["EV-direct-DNS-RESOLVER-SPREAD", "EV-direct-TLS-ISSUER"])
        self.assertProblem("aren't independent")

    def test_confirmed_cause_needs_a_controlled_change(self):
        self.change("findings/FN-002.json", controlled_validation=None)
        self.assertProblem("controlled_validation")

    def test_cause_needs_an_alternative(self):
        self.change("findings/FN-004.json", alternative_explanations=[])
        self.assertProblem("alternative_explanations")

    def test_accepted_needs_a_reviewer(self):
        self.change("findings/FN-001.json", reviewer_status="Accepted")
        self.assertProblem("reviewer")

    def test_time_must_be_utc_and_real(self):
        self.change("evidence/EV-direct-TLS-ISSUER.json", collection_time_utc="2026-12-24T00:00:00-05:00")
        self.assertProblem("collection_time_utc")
        self.change("evidence/EV-direct-TLS-ISSUER.json", collection_time_utc="2026-02-30T00:00:00Z")
        self.assertProblem("isn't a real date")

    def test_changed_or_outside_artifact(self):
        with (self.case / "artifacts" / "direct-probe.json").open("a") as f:
            f.write(" ")
        self.assertProblem("hash doesn't match")
        self.change("evidence/EV-direct-TLS-ISSUER.json", artifact_reference="../outside.json")
        self.assertProblem("outside the case folder")

    def test_empty_case_isnt_a_pass(self):
        shutil.rmtree(self.case / "evidence")
        self.assertProblem("no valid evidence")


if __name__ == "__main__":
    unittest.main()
