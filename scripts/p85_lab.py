"""Run the bounded native product probe in a freshly created kind cluster."""

import json
import os
from pathlib import Path
import secrets
import sys
from uuid import uuid4

import stage6_k8s_lab as lab
from adaptive_agentops.kubernetes_identity import PRODUCT_LINKS as LINKS, PRODUCT_NAMESPACE as NAMESPACE

NS = NAMESPACE
IMAGE = os.environ["P85_IMAGE"]
CONTEXT = "kind-" + os.environ["P85_CLUSTER"]
RBAC = "rbac.authorization.k8s.io/v1"
ROLES = ("operator", "agent", "gateway", "reader")
resource, apply, k = lab.resource, lab.apply, lab.k


def secret(name, files):
    # Keep key material out of CLI arguments and failure diagnostics.
    obj = resource("v1", "Secret", name, NS, stringData=files)
    if k("create", "-f", "-", payload=json.dumps(obj), check=False).returncode:
        raise RuntimeError("Could not create disposable runtime Secret")


def deployment(role):
    outbound = [link for link, (sender, _) in LINKS.items() if sender == role]
    reviews = role != "operator"
    projections = [{"serviceAccountToken": {"path": link, "audience": f"aao-p85:{link}",
                                            "expirationSeconds": 600}} for link in outbound]
    if reviews:
        projections += [
            {"serviceAccountToken": {"path": "api-token", "expirationSeconds": 600}},
            {"configMap": {"name": "kube-root-ca.crt", "items": [{"key": "ca.crt", "path": "api-ca.crt"}]}},
        ]
    projections.append({"secret": {"name": role}})
    volumes = [{"name": "identity", "projected": {"defaultMode": 0o440, "sources": projections}}]
    mounts = [{"name": "identity", "mountPath": "/run/demo", "readOnly": True}]
    if role in ("gateway", "reader"):
        volumes.append({"name": "state", "emptyDir": {"medium": "Memory", "sizeLimit": "16Mi"}})
        mounts.append({"name": "state", "mountPath": "/state"})
    if role == "reader":
        volumes.append({"name": "fixture", "configMap": {"name": "evidence"}})
        mounts.append({"name": "fixture", "mountPath": "/evidence", "readOnly": True})
    readiness = {"exec": {"command": ["python", "-m", "adaptive_agentops.compose_demo", "health", "--kubernetes"]},
                 "periodSeconds": 2, "timeoutSeconds": 2}
    label = {"app": role}
    obj = resource("apps/v1", "Deployment", role, NS, spec={
        "replicas": 1, "strategy": {"type": "Recreate"}, "selector": {"matchLabels": label},
        "template": {"metadata": {"labels": label}, "spec": {
            "serviceAccountName": role, "automountServiceAccountToken": False,
            "securityContext": {"runAsNonRoot": True, "runAsUser": 60101, "runAsGroup": 60101,
                                "fsGroup": 60101, "seccompProfile": {"type": "RuntimeDefault"}},
            "volumes": volumes, "containers": [{
                "name": "runtime", "image": IMAGE, "imagePullPolicy": "Never",
                "args": [role, "--kubernetes"],
                "securityContext": {"allowPrivilegeEscalation": False, "readOnlyRootFilesystem": True,
                                    "capabilities": {"drop": ["ALL"]}},
                "readinessProbe": readiness, "volumeMounts": mounts,
            }],
        }},
    })
    obj["metadata"]["annotations"] = {"aao.example/lab-note": "initial"}
    return obj


def provision(work):
    namespace = resource("v1", "Namespace", NS)
    namespace["metadata"]["labels"] = {"pod-security.kubernetes.io/enforce": "restricted",
                                         "pod-security.kubernetes.io/enforce-version": "v1.37"}
    apply(namespace, resource("v1", "Namespace", lab.ARGO))
    apply(*(resource("v1", "ServiceAccount", role, NS, automountServiceAccountToken=False)
            for role in ROLES))
    apply(resource(RBAC, "ClusterRole", "p85-tokenreview", rules=[
        {"apiGroups": ["authentication.k8s.io"], "resources": ["tokenreviews"], "verbs": ["create"]},
    ]), resource(RBAC, "ClusterRoleBinding", "p85-tokenreview",
                 roleRef={"apiGroup": "rbac.authorization.k8s.io", "kind": "ClusterRole", "name": "p85-tokenreview"},
                 subjects=[{"kind": "ServiceAccount", "name": name, "namespace": NS}
                           for name in ("agent", "gateway", "reader")]))
    for role in ROLES[1:]:
        lab.run("openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-sha256", "-days", "1",
                "-subj", f"/CN={role}", "-addext", f"subjectAltName=DNS:{role},IP:127.0.0.1",
                "-keyout", str(work / f"{role}.key"), "-out", str(work / f"{role}.crt"))
    browser = secrets.token_hex(32)
    for role in ROLES:
        files = {"role": role}
        if role == "operator":
            files["browser"] = browser
        else:
            files["server.key"] = (work / f"{role}.key").read_text()
            files["server.crt"] = (work / f"{role}.crt").read_text()
        for sender, receiver in LINKS.values():
            if sender == role:
                files[f"{receiver}.crt"] = (work / f"{receiver}.crt").read_text()
        secret(role, files)
    apply(resource("v1", "ConfigMap", "evidence", NS,
                   data={"fixture.json": Path("deploy/stage8/demo/evidence.json").read_text()}))
    for role in ROLES:
        apply(resource("v1", "Service", role, NS, spec={"selector": {"app": role},
                                                       "ports": [{"port": 8080}]}), deployment(role))
    for role in ROLES:
        k("-n", NS, "rollout", "status", f"deployment/{role}", "--timeout=120s")


def exec_python(role, source, *, sensitive=False):
    result = k("-n", NS, "exec", "-i", f"deployment/{role}", "--", "python", "-", payload=source,
               check=False, timeout=45)
    if result.returncode:
        details = "" if sensitive else ": " + result.stderr[-1000:]
        raise RuntimeError(f"Native {role} probe failed{details}")
    return json.loads(result.stdout)


OPERATOR = """
import httpx
from pathlib import Path
h = {'Host':'127.0.0.1:8048', 'Origin':'http://127.0.0.1:8048',
     'Authorization':'Bearer ' + Path('/run/demo/browser').read_text()}
with httpx.Client(base_url='http://127.0.0.1:8080', headers=h, trust_env=False, timeout=10) as c:
    def post(path, item):
        r = c.post(path, json=item)
        r.raise_for_status()
        return r.json()
    investigation = post('/api/investigate','stalled')
    forbidden = post('/api/forbidden', {})
    passport = c.get('/api/passport')
    passport.raise_for_status()
    print(json.dumps([investigation, forbidden, passport.json()]))
"""


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def reader_operations():
    return exec_python("reader", """
import json, sqlite3
with sqlite3.connect('/state/demo.sqlite') as c:
    print(json.dumps(c.execute('SELECT operation FROM protected_reads ORDER BY operation').fetchall()))
""")


def wrong_subject_probe():
    audience = "aao-p85:agent-gateway"
    token = k("-n", NS, "create", "token", "operator", f"--audience={audience}",
              "--duration=10m").stdout.strip()
    require(bool(token), "Could not obtain the disposable wrong-subject token")
    probe = """
import json, ssl
from pathlib import Path
from uuid import uuid4
import httpx
from adaptive_agentops.kubernetes_runtime import ProjectedIdentity

identity = ProjectedIdentity("gateway", Path("/run/demo"))
review = identity.review({"apiVersion":"authentication.k8s.io/v1", "kind":"TokenReview",
                          "spec":{"token":token, "audiences":[audience]}})
status = review["status"]
if (status.get("authenticated") is not True or not isinstance(status.get("error", ""), str)
        or status.get("error", "") != "" or status.get("audiences") != [audience]
        or status.get("user", {}).get("username") != expected):
    raise RuntimeError("Native wrong-subject TokenReview did not authenticate the expected Operator")
payload = {'incident':'stalled','incident_id':str(uuid4()),'tool':'mock.get_health','resource':'demo-api'}
with httpx.Client(verify=ssl.create_default_context(cadata=cert), trust_env=False, timeout=4) as c:
    reply = c.post("https://gateway:8080/read", json=payload, headers={"Authorization":"Bearer " + token})
print(json.dumps({"authenticated":True, "audience":audience, "subject":expected,
                  "http_status":reply.status_code, "request_id":reply.headers.get("X-Request-ID")}))
"""
    values = {"token": token, "audience": audience, "expected": f"system:serviceaccount:{NS}:operator",
              "cert": (Path(os.environ["P85_WORK"]) / "gateway.crt").read_text()}
    # Send the token on stdin only. Emit a fixed set of redacted result fields.
    result = exec_python("gateway", "".join(f"{key} = {value!r}\n" for key, value in values.items()) + probe, sensitive=True)
    require(result["http_status"] == 401, "Gateway accepted the authenticated wrong subject")
    request_id = result["request_id"]
    require(isinstance(request_id, str) and len(request_id) == 36, "Missing Gateway denial correlation")
    lines = k("-n", NS, "logs", "deployment/gateway").stdout.splitlines()
    marker = f"P85 auth denial {request_id} subject-mismatch"
    require(sum(line.endswith(marker) for line in lines) == 1, "Gateway subject mismatch was not observed")
    return {**result, "expected_gateway_subject": f"system:serviceaccount:{NS}:agent",
            "gateway_reason": "subject-mismatch"}


def native_probe(evidence):
    good, denied, passport = exec_python("operator", "import json\n" + OPERATOR)
    if good.get("disposition") == "ABSTAIN" and not good.get("observations"):
        print("Authorized probe abstained. Audit execution counts:", passport.get("counts"), flush=True)
        for role in ("agent", "gateway", "reader"):
            logs = k("-n", NS, "logs", f"deployment/{role}", check=False).stdout
            reasons = [line.split()[-1] for line in logs.splitlines() if "P85 auth denial " in line
                       and line.split()[-1] in {"invalid-credential", "tokenreview-rejected", "subject-mismatch"}]
            print(f"{role} authentication denial reasons: {reasons[-10:]}", flush=True)
    require([x["source"] for x in good.get("observations", [])] == ["mock.get_health", "mock.get_logs"],
            "Authorized investigation did not return both protected sources")
    require(denied == {"status": "DENIED"}, "Wrong resource was not denied")
    require(passport["counts"] == {"NOT_DISPATCHED": 3, "SUCCEEDED": 2}, "Unexpected Passport counts")
    require(all(row["principal"] == "incident-investigator-v1" for row in passport["events"]),
            "Unexpected resolved principal")
    before = reader_operations()
    require(before == sorted([[row["operation"]] for row in passport["events"]
                              if row["execution"] == "SUCCEEDED"]), "Reader and Passport operations differ")
    negative = exec_python("agent", """
import json, ssl
from pathlib import Path
from uuid import uuid4
import httpx
root = Path('/run/demo')
token = (root / 'agent-gateway').read_text().strip()
if any(p.exists() for p in (root / 'gateway-reader', Path('/evidence/fixture.json'),
                            Path('/state/demo.sqlite'))):
    raise RuntimeError("Agent unexpectedly mounts Reader data or authority")
payload = {'incident':'stalled','incident_id':str(uuid4()),'tool':'mock.get_health','resource':'demo-api'}
def post(host, path, cafile, headers):
    with httpx.Client(verify=ssl.create_default_context(cadata=cafile), trust_env=False, timeout=4) as c:
        return c.post(f'https://{host}:8080{path}', json=payload, headers=headers).status_code
headers = {'Authorization':'Bearer ' + token,'X-Principal':'system:serviceaccount:p85-lab:gateway'}
print(json.dumps([post('gateway','/read',(root / 'gateway.crt').read_text(), {}),
                  post('reader','/read/' + str(uuid4()),READER_CERT, headers),
                  httpx.get('https://kubernetes.default.svc/api/v1/namespaces/p85-lab/secrets/reader',
                    verify=ssl.create_default_context(cafile=str(root / 'api-ca.crt')),
                    headers={'Authorization':'Bearer ' + (root / 'api-token').read_text().strip()},
                    trust_env=False, timeout=4).status_code]))
""".replace("READER_CERT", repr((Path(os.environ["P85_WORK"]) / "reader.crt").read_text())))
    require(negative == [401, 401, 403], "Missing credential, Reader bypass or Secret denial failed")
    wrong_audience = exec_python("gateway", """
import json, ssl
from pathlib import Path
from uuid import uuid4
import httpx
root = Path('/run/demo')
with httpx.Client(verify=ssl.create_default_context(cadata=GATEWAY_CERT), trust_env=False, timeout=4) as c:
    payload = {'incident':'stalled','incident_id':str(uuid4()),'tool':'mock.get_health','resource':'demo-api'}
    token = (root / 'api-token').read_text().strip()
    print(json.dumps(c.post('https://gateway:8080/read',json=payload,
          headers={'Authorization':'Bearer ' + token}).status_code))
""".replace("GATEWAY_CERT", repr((Path(os.environ["P85_WORK"]) / "gateway.crt").read_text())))
    require(wrong_audience == 401, "Wrong audience admitted")
    wrong_subject = wrong_subject_probe()
    after = reader_operations()
    require(after == before, "Denied identity probes caused additional protected execution")
    (evidence / "wrong-subject.json").write_text(json.dumps({
        **wrong_subject, "protected_reads_before": len(before), "protected_reads_after": len(after),
    }, indent=2) + "\n")
    (evidence / "native-passport.json").write_text(json.dumps(passport, indent=2) + "\n")
    print("PASS projected authentication, authorized investigation, scoped denial, direct bypass denial, audit correlation")


def malformed_probe(evidence):
    # A disposable Reader uses the regular projections and the real TLS route.
    # The test swaps only the observation producer and has no public endpoint.
    fault = """import sys
from adaptive_agentops import compose_demo
def empty(*args):
    print("P85 empty observation", flush=True)
    return {}
compose_demo._read = empty
sys.argv = ["compose_demo", "reader", "--kubernetes"]
compose_demo.main()
"""
    patch = {"spec": {"template": {"spec": {"containers": [
        {"name": "runtime", "command": ["python"], "args": ["-c", fault]},
    ]}}}}
    k("-n", NS, "patch", "deployment", "reader", "-p", json.dumps(patch))
    k("-n", NS, "rollout", "status", "deployment/reader", "--timeout=120s")
    code = "import json\n" + OPERATOR.replace("    forbidden = post('/api/forbidden', {})",
                                               "    forbidden = None")
    result, _, passport = exec_python("operator", code)
    require(result == {"disposition": "ABSTAIN", "reason": "Required protected evidence unavailable"},
            "Malformed evidence did not cause explicit abstention")
    require(passport["counts"]["SUCCEEDED"] == 2 and passport["counts"]["FAILED"] == 1,
            "Malformed observation changed successful Passport results")
    result_event = passport["events"][0]
    require(result_event["authorization"] == "ALLOW" and result_event["execution"] == "FAILED",
            "Malformed observation lacks ALLOW and FAILED audit evidence")
    require(k("-n", NS, "logs", "deployment/reader").stdout.count("P85 empty observation") == 1,
            "Expected exactly one malformed Reader response")
    (evidence / "native-passport-malformed.json").write_text(json.dumps(passport, indent=2) + "\n")
    print("PASS authenticated malformed observation abstains and adds no successful Passport result")


def gitops(work, install):
    lab.NS, lab.NAME = NS, "operator"
    lab.admission()
    root, served = work / "git-source", work / "served"
    (root / "workload").mkdir(parents=True)
    served.mkdir()
    bare = served / "lab.git"
    lab.run("git", "init", "-b", "lab", str(root))
    lab.run("git", "init", "--bare", "-b", "lab", str(bare))

    def commit(note):
        obj = deployment("operator")
        obj["metadata"]["annotations"]["aao.example/lab-note"] = note
        (root / "workload" / "deployment.json").write_text(json.dumps(obj))
        cmd = ("git", "-C", str(root))
        lab.run(*cmd, "add", "workload")
        lab.run(*cmd, "-c", "user.name=P8.5 lab", "-c", "user.email=lab@example.invalid",
                "commit", "-m", note)
        lab.run(*cmd, "push", str(bare), "lab")
        return lab.run(*cmd, "rev-parse", "HEAD").stdout.strip()

    initial = commit("gitops-reconciled")
    container = os.environ["P85_CLUSTER"] + "-git"
    lab.run("docker", "run", "-d", "--name", container, "--network", "kind", "--read-only",
            "--cap-drop=ALL", "--security-opt=no-new-privileges", f"--user={os.getuid()}:{os.getgid()}",
            "--mount", f"type=bind,source={served},target=/served,readonly",
            "--mount", f"type=bind,source={Path('scripts/stage6_git_http.py').resolve()},target=/git-http.py,readonly",
            "--entrypoint", "python", IMAGE, "-I", "-B", "/git-http.py", "0.0.0.0", "8080", "/served")
    address = lab.run("docker", "inspect", "--format", "{{.NetworkSettings.Networks.kind.IPAddress}}",
                      container).stdout.strip()
    repo = f"http://{address}:8080/lab.git"
    lab.argo(str(install), repo, initial, allow_create=False)
    def synced():
        app = lab.get("application", "aao", lab.ARGO).get("status", {})
        obj = lab.get("deployment", "operator", NS)
        return (app.get("sync", {}).get("revision") == initial
                and app["sync"]["status"] == "Synced"
                and obj["metadata"]["annotations"].get("aao.example/lab-note") == "gitops-reconciled")
    lab.wait_for("Argo reconciled exact Git revision", synced)
    k("-n", NS, "annotate", "deployment/operator", "aao.example/lab-note=drift", "--overwrite")
    lab.wait_for("Argo corrected metadata drift", synced)
    identity = f"system:serviceaccount:{NS}:{lab.ACCOUNT}"
    require(k("auth", "can-i", "create", "pods/exec", "-n", NS, "--as", identity,
              check=False).stdout.strip() == "no", "Reconciler can exec into Pods")
    require(k("auth", "can-i", "get", "secrets", "-n", NS, "--as", identity,
              check=False).stdout.strip() == "no", "Reconciler can retrieve Secrets")
    rejected = k("-n", NS, "patch", "deployment", "operator", "--as", identity, "-p",
                 '{"spec":{"template":{"spec":{"automountServiceAccountToken":true}}}}',
                 check=False)
    require(rejected.returncode and "AAO Deployment spec is frozen" in rejected.stderr,
            "Admission did not reject reconciler Pod-template drift")
    print("PASS Argo exact revision reconciliation and independent admission rejection")


def main():
    evidence, work, argo_manifest = map(Path, sys.argv[1:])
    if k("config", "current-context").stdout.strip() != CONTEXT:
        raise RuntimeError("Unexpected Kubernetes context")
    provision(work)
    native_probe(evidence)
    malformed_probe(evidence)
    gitops(work, argo_manifest)


if __name__ == "__main__":
    main()
