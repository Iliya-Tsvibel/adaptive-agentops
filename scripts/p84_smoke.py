"""Exercise an actual isolated P8.4 Compose project through its public and internal boundaries."""

import json
import os
from pathlib import Path
import subprocess
import sys
import time
from urllib.error import HTTPError
from urllib.request import Request, urlopen


def main():
    manifest, evidence_dir = sys.argv[1:]
    evidence = Path(evidence_dir)
    project = os.environ["P84_PROJECT"]
    state = Path(os.environ["P84_STATE"])
    url = "http://127.0.0.1:" + os.environ["P84_PORT"]
    prefix = ["docker", "compose", "-p", project, "-f", manifest]
    results = {}

    def compose(*args, stdin=None):
        return subprocess.run(prefix + list(args), input=stdin, text=True, check=True,
                              capture_output=True, timeout=30).stdout

    def run_code(service, source):
        return compose("exec", "-T", service, "python", "-", stdin=source)

    def browser(path, data=None, headers=None, *, authorized=True):
        headers = ({"Authorization": "Bearer " + (state / "operator/browser").read_text().strip()}
                   if authorized else {}) | (headers or {})
        if data is not None:
            headers = {"Origin": url, "Content-Type": "application/json"} | (headers or {})
        request = Request(url + path, data=None if data is None else json.dumps(data).encode(),
                          headers=headers or {})
        try:
            with urlopen(request, timeout=10) as response:
                content = response.read().decode()
                return response.status, json.loads(content) if "json" in response.headers["Content-Type"] else content
        except HTTPError as exc:
            return exc.code, json.loads(exc.read())

    def verify_container_controls():
        for service in ("operator", "agent", "gateway", "reader"):
            container = compose("ps", "-q", service).strip()
            result = subprocess.run(["docker", "inspect", container], text=True, check=True,
                                    capture_output=True, timeout=10)
            actual = json.loads(result.stdout)[0]
            host = actual["HostConfig"]
            assert actual["Config"]["User"] == "60101:60101"
            assert host["ReadonlyRootfs"] and host["CapDrop"] == ["ALL"] and not host["Privileged"]
            assert "no-new-privileges:true" in host["SecurityOpt"]
            assert host["PidMode"] != "host" and host["NetworkMode"] != "host"
            bindings = host["PortBindings"] or {}
            if service == "operator":
                assert bindings == {"8080/tcp": [{"HostIp": "127.0.0.1", "HostPort": os.environ["P84_PORT"]}]}
            else:
                assert not bindings
            assert all(not mount["RW"] and (mount["Destination"] == "/run/demo"
                       or (service == "reader" and mount["Destination"] == "/evidence/fixture.json"))
                       for mount in actual["Mounts"] if mount["Type"] == "bind")

    def db(service, sql):
        source = (f"import sqlite3, json\nwith sqlite3.connect('/state/demo.sqlite') as c:\n"
                  f" print(json.dumps(c.execute({sql!r}).fetchall()))\n")
        return json.loads(run_code(service, source))

    def count():
        return db("reader", "SELECT count(*) FROM protected_reads")[0][0]

    def probe(service, peer, cred, *, resource="demo-api", tool="mock.get_health", extra=None):
        source = """
from pathlib import Path
import json, ssl
from uuid import uuid4
import httpx
config = Path('/run/demo')
operation = str(uuid4())
target, link, resource, tool, extra = PARAMS
headers = {} if extra is None else extra
if link:
    path = config / link
    headers["Authorization"] = "Bearer " + path.read_text().strip() if path.exists() else link
# Reader's public certificate is passed in from the host so this direct probe
# verifies transport independently without giving the Agent a Reader secret.
context = ssl.create_default_context(cadata=CERT)
suffix = '/read/' + operation if target == 'reader' else '/read'
with httpx.Client(verify=context, trust_env=False, timeout=4) as client:
    response = client.post('https://' + target + ':8080' + suffix,
        json={"incident": "stalled", "incident_id": operation, "tool": tool, "resource": resource}, headers=headers)
    print(response.status_code)
"""
        cert = (state / peer / "server.crt").read_text()
        params = (peer, cred, resource, tool, extra)
        return int(run_code(service, f"PARAMS = {params!r}\nCERT = {cert!r}\n" + source))

    try:
        verify_container_controls()
        results["live_container_controls_and_loopback_publication"] = True
        assert browser("/ready") == (200, {"status": "ready"})
        status, page = browser("/")
        assert status == 200 and "DEMO / SYNTHETIC / NOT PRODUCTION" in page and "Export Safety Passport" in page
        assert browser("/ready", headers={"Host": "untrusted.invalid"})[0] == 400
        assert browser("/api/investigate", "stalled", {"Origin": "http://untrusted.invalid"})[0] == 403
        assert browser("/api/investigate", {"url": "unexpected"})[0] == 400
        assert browser("/api/audit", authorized=False)[0] == 401
        assert run_code("agent", """
import os
import httpx
assert not os.path.exists('/run/demo/browser')
response = httpx.get('http://operator:8080/api/audit', headers={'Host':'127.0.0.1:PORT',
                     'Authorization':'Bearer ' + open('/run/demo/agent-gateway').read().strip()}, trust_env=False)
print(response.status_code)
""".replace("PORT", os.environ["P84_PORT"])).strip() == "401"
        assert count() == 0
        results["startup_browser_and_reader_zero"] = True

        status, investigation = browser("/api/investigate", "stalled")
        assert status == 200 and investigation["disposition"] == "PROPOSE_RESTART"
        assert investigation["next_action"] == "Untrusted simulated intent for display only."
        assert [(x["source"], x["value"]) for x in investigation["observations"]] == [
            ("mock.get_health", "unhealthy"), ("mock.get_logs", "worker_stalled")]
        assert investigation["inference"]["references"] == [x["reference"] for x in investigation["observations"]]
        assert count() == 2
        results["authorized_source_attributed_reads"] = 2

        assert browser("/api/forbidden", {}) == (200, {"status": "DENIED"})
        assert probe("agent", "gateway", "agent-gateway", tool="mock.restart_service") == 403
        for credential in (None, "invalid", "Bearer " + "0" * 64):
            assert probe("agent", "gateway", credential) == 401
        assert probe("operator", "gateway", "operator-gateway") == 401
        assert probe("agent", "reader", "agent-gateway") == 401
        assert probe("gateway", "reader", "gateway-reader", resource="other-api") == 403
        assert probe("agent", "gateway", "agent-gateway", resource="other-api",
                     extra={"X-Caller": "reader", "X-Principal": "operator"}) == 403
        assert probe("agent", "gateway", "agent-gateway", extra={"X-Caller": "reader"}) == 200
        assert count() == 3
        results["scope_authentication_cross_link_and_forged_identity"] = True
        results["direct_agent_reader_status"] = 401

        assert run_code("agent", """
from pathlib import Path
assert not any(Path(p).exists() for p in ('/evidence/fixture.json', '/state/demo.sqlite', '/run/demo/gateway-reader'))
print('ok')
""").strip() == "ok"
        results["protected_mounts_and_reader_credential_absent_from_agent"] = True

        db("gateway", "CREATE TRIGGER reject_audit BEFORE INSERT ON audit BEGIN SELECT RAISE(ABORT, 'demo'); END")
        assert probe("agent", "gateway", "agent-gateway") == 503
        assert count() == 3
        db("gateway", "DROP TRIGGER reject_audit")
        results["required_audit_failure_reader_count_unchanged"] = True

        _, audit = browser("/api/audit")
        _, passport = browser("/api/passport")
        assert passport["events"] == audit and passport["counts"] == {"NOT_DISPATCHED": 6, "SUCCEEDED": 3}
        assert all(row["principal"] == "incident-investigator-v1" for row in audit)
        reader_operations = {item[0] for item in db("reader", "SELECT operation FROM protected_reads")}
        assert reader_operations == {row["operation"] for row in audit if row["execution"] == "SUCCEEDED"}
        assert not reader_operations & {row["operation"] for row in audit if row["authorization"] == "DENY"}
        results["audit_passport_and_reader_operation_correlation"] = True

        compose("stop", "reader")
        assert browser("/api/investigate", "stalled") == (200, {
            "disposition": "ABSTAIN", "reason": "Required protected evidence unavailable"})
        _, passport = browser("/api/passport")
        assert passport["counts"]["FAILED"] == 1
        results["reader_unavailable_explicit_abstention_and_failed_audit"] = True

        # A one-off Reader uses the normal TLS, authentication and scope
        # checks. Replace only its observation producer in this test process.
        fault_reader = """
import sys
from adaptive_agentops import compose_demo

def empty_observation(*args):
    print("SMOKE: returning HTTP 200 empty Reader observation", flush=True)
    return {}

compose_demo._read = empty_observation
sys.argv = ["compose_demo", "reader"]
compose_demo.main()
"""
        previous_events = passport["events"]
        container = compose("run", "--detach", "--no-deps", "--use-aliases",
                            "--entrypoint", "python", "reader", "-c", fault_reader).strip()
        for _ in range(30):
            health = subprocess.check_output(
                ["docker", "inspect", "--format", "{{.State.Health.Status}}", container],
                text=True, timeout=5,
            ).strip()
            if health == "healthy":
                break
            time.sleep(1)
        else:
            raise AssertionError("Fault Reader never became healthy")

        status, invalid_response = browser("/api/investigate", "stalled")
        assert (status, invalid_response) == (200, {
            "disposition": "ABSTAIN", "reason": "Required protected evidence unavailable"})
        fault_logs = subprocess.check_output(["docker", "logs", container], text=True, timeout=10)
        assert fault_logs.count("SMOKE: returning HTTP 200 empty Reader observation") == 1
        _, passport = browser("/api/passport")
        assert passport["events"][2:] == previous_events
        assert [(row["authorization"], row["execution"]) for row in passport["events"][:2]] == [
            ("ALLOW", "FAILED"), ("ALLOW", "NOT_DISPATCHED"),
        ]
        assert passport["counts"]["SUCCEEDED"] == 3 and passport["counts"]["FAILED"] == 2
        results["authenticated_empty_reader_http_200_abstains_and_passport_records_failure"] = True

        serialized = json.dumps({"passport": passport, "investigation": investigation, "invalid_response": invalid_response, "audit": audit, "page": page})
        logs = compose("logs", "--no-color") + fault_logs
        for secret_file in (state / "agent" / "agent-gateway", state / "gateway" / "gateway-reader",
                            state / "operator" / "operator-agent", state / "operator" / "operator-gateway",
                            state / "operator" / "browser"):
            secret = secret_file.read_text().strip()
            assert secret and secret not in logs and secret not in serialized
        assert "PRIVATE KEY" not in logs and "PRIVATE KEY" not in serialized
        results["credential_leak_scan"] = True
        (evidence / "safety-passport.json").write_text(json.dumps(passport, indent=2) + "\n")
        (evidence / "investigation.json").write_text(json.dumps(investigation, indent=2) + "\n")
    finally:
        (evidence / "runtime-checks.json").write_text(json.dumps(results, indent=2) + "\n")
    print("PASS live Compose smoke checks")


if __name__ == "__main__":
    main()
