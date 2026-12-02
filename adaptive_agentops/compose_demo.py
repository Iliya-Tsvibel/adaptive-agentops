"""Read-only, synthetic Stage 8 Compose boundary."""

import argparse
from asyncio import timeout as deadline, to_thread
from contextlib import asynccontextmanager, closing
from datetime import UTC, datetime, timedelta
from hmac import compare_digest
import json
import logging
import os
from pathlib import Path
import sqlite3
import ssl
from typing import Literal
from uuid import UUID, uuid4

import httpx
import uvicorn
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from adaptive_agentops.audit import EventKind, ExecutionStatus
from adaptive_agentops.identity import create_local_run_context
from adaptive_agentops.incident_investigation import (
    EvidenceRequest, Fixture, _observation_reference, _parse_decision, _read, _unique_fields, investigate,
)
from adaptive_agentops.kubernetes_runtime import ProjectedIdentity
from adaptive_agentops.policy import PolicyDecision, evaluate_policy
from adaptive_agentops.tool_requests import MockGetHealthProposal

CONFIG = Path("/run/demo")
STORE = Path("/evidence/fixture.json")
STATE = Path("/state/demo.sqlite")
INCIDENTS = {"stalled", "healthy"}
GET_HEALTH = "mock.get_health"
GET_LOGS = "mock.get_logs"
TOOLS = {GET_HEALTH, GET_LOGS}
LABEL = "DEMO / SYNTHETIC / NOT PRODUCTION"
LINKS = {
    "operator": ("operator-agent", "operator-gateway", "browser"),
    "agent": ("operator-agent", "agent-gateway"),
    "gateway": ("operator-gateway", "agent-gateway", "gateway-reader"),
    "reader": ("gateway-reader",),
}
SCHEMA = {
    "gateway": """CREATE TABLE IF NOT EXISTS audit (
        event_id INTEGER PRIMARY KEY, operation TEXT NOT NULL,
        timestamp TEXT NOT NULL, principal TEXT NOT NULL, tool TEXT NOT NULL,
        resource TEXT NOT NULL, kind TEXT NOT NULL, authorization TEXT NOT NULL,
        execution TEXT NOT NULL
    )""",
    "reader": """CREATE TABLE IF NOT EXISTS protected_reads (
        operation TEXT PRIMARY KEY, source TEXT NOT NULL
    )""",
}


class ReadEnvelope(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    incident: str = Field(max_length=20)
    incident_id: str = Field(pattern=r"^[0-9a-f-]{36}$")
    tool: str = Field(max_length=64)
    resource: str = Field(max_length=128)


def authenticate(request, credential):
    headers = request.headers.getlist("authorization")
    expected = ("Bearer " + credential).encode("ascii")
    if len(headers) != 1 or not compare_digest(headers[0].encode("latin-1"), expected):
        raise HTTPException(401, "Service authentication failed")


async def body(request):
    received = bytearray()
    try:
        async with deadline(2):
            async for chunk in request.stream():
                if len(received) + len(chunk) > 2048:
                    raise HTTPException(413, "Request exceeds demo limit")
                received.extend(chunk)
    except TimeoutError:
        raise HTTPException(408, "Request body timed out") from None
    try:
        return json.loads(received)
    except (ValueError, RecursionError):
        raise HTTPException(400, "Malformed request") from None


async def read_envelope(request):
    try:
        return ReadEnvelope.model_validate(await body(request))
    except ValidationError:
        raise HTTPException(400, "Invalid read request") from None


def policy(principal, envelope):
    if principal != "incident-investigator-v1" or envelope.incident not in INCIDENTS:
        return PolicyDecision.DENY
    if envelope.tool == GET_LOGS and _parse_decision(
        json.dumps({"tool": envelope.tool, "resource": envelope.resource, "arguments": {}}), EvidenceRequest
    ) is None:
        return PolicyDecision.DENY
    if envelope.tool not in TOOLS or not envelope.resource:
        return PolicyDecision.DENY
    return evaluate_policy(create_local_run_context(), MockGetHealthProposal(
        tool=GET_HEALTH, resource=envelope.resource, arguments={},
    ))


def with_db():
    return closing(sqlite3.connect(STATE, timeout=0.5))


def audit(operation, envelope, principal, kind, decision, execution):
    with with_db() as conn, conn:
        conn.execute("INSERT INTO audit VALUES (NULL, ?, ?, ?, ?, ?, ?, ?, ?)", (
            operation, datetime.now(UTC).isoformat(), principal,
            envelope.tool if envelope.tool in TOOLS else "out-of-scope",
            "demo-api" if envelope.resource == "demo-api" else "out-of-scope",
            kind.value, decision.value, execution.value,
        ))


def load_fixtures():
    fixtures = {name: Fixture(**item) for name, item in json.loads(STORE.read_text()).items()}
    if set(fixtures) != INCIDENTS:
        raise ValueError("Invalid demo evidence")
    return fixtures


def report():
    with with_db() as conn:
        conn.row_factory = sqlite3.Row
        return [dict(row) for row in conn.execute("SELECT * FROM audit ORDER BY event_id DESC LIMIT 100")]


class UpstreamFailure(Exception):
    pass


class ReaderObservation(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    incident_id: str
    scope: Literal["synthetic-local-demo-api"]
    source: Literal["mock.get_health", "mock.get_logs"]
    fixture: str
    acquired_at: str = Field(max_length=40)
    captured_at: str = Field(max_length=40)
    status: Literal["VERIFIED_FIXTURE"]
    value: Literal["healthy", "unhealthy", "quiet", "worker_stalled"]
    reference: str = Field(pattern=r"^[0-9a-f]{64}$")


def bind_observation(raw, envelope):
    try:
        observation = ReaderObservation.model_validate(raw)
        acquired = datetime.fromisoformat(observation.acquired_at)
        captured = datetime.fromisoformat(observation.captured_at)
        if acquired.utcoffset() != timedelta(0) or captured.utcoffset() != timedelta(0):
            raise ValueError
        age = acquired - captured
        health = envelope.tool == GET_HEALTH
        values = ("healthy", "unhealthy") if health else ("quiet", "worker_stalled")
        if (
            envelope.resource != "demo-api"
            or observation.source != envelope.tool
            or observation.fixture != envelope.incident
            or observation.incident_id != envelope.incident_id
            or observation.value not in values
            or not timedelta(0) <= age <= timedelta(seconds=0 if health else 600)
            or observation.reference != _observation_reference(observation.model_dump(exclude={"reference"}))
        ):
            raise ValueError
    except ValueError:
        raise UpstreamFailure from None
    return observation.model_dump()


def make_app(role, *, native=False):
    identity = ProjectedIdentity(role, CONFIG) if native else None
    local_links = (("browser",) if role == "operator" else ()) if native else LINKS[role]
    credentials = {link: (CONFIG / link).read_text("ascii").strip() for link in local_links}
    if any(len(value) != 64 or any(c not in "0123456789abcdef" for c in value)
           for value in credentials.values()) or len(set(credentials.values())) != len(credentials):
        raise RuntimeError("Invalid demo service configuration")

    peers = {"operator": ("agent", "gateway"), "agent": ("gateway",),
             "gateway": ("reader",), "reader": ()}[role]
    tls = {peer: ssl.create_default_context(cafile=str(CONFIG / f"{peer}.crt")) for peer in peers}

    @asynccontextmanager
    async def lifespan(app):
        if role in SCHEMA:
            with with_db() as conn, conn:
                conn.execute(SCHEMA[role])
        if role == "reader":
            load_fixtures()
        yield

    app = FastAPI(lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)

    @app.get("/ready")
    def ready():
        if role in SCHEMA:
            with with_db() as conn:
                conn.execute(f"SELECT 1 FROM {'audit' if role == 'gateway' else 'protected_reads'} LIMIT 1")
        return {"status": "ready"}

    def outbound(link):
        return identity.outbound(link) if identity else credentials[link]

    async def require_peer(request, link):
        if identity is None:
            authenticate(request, credentials[link])
            return
        reason = await to_thread(identity.rejection_reason, request.headers.getlist("authorization"), link)
        if reason is not None:
            request_id = str(uuid4())
            logging.getLogger("uvicorn.error").info("P85 auth denial %s %s", request_id, reason)
            raise HTTPException(401, "Service authentication failed", headers={"X-Request-ID": request_id})

    async def call(peer, link, route, payload=None, timeout=2.0):
        try:
            async with deadline(timeout), httpx.AsyncClient(verify=tls[peer], trust_env=False, timeout=timeout) as client:
                response = await client.request("POST" if payload is not None else "GET",
                    f"https://{peer}:8080{route}", json=payload,
                    headers={"Authorization": "Bearer " + outbound(link)})
                response.raise_for_status()
                return response.json(object_pairs_hook=_unique_fields)
        except (httpx.HTTPError, ValueError, OSError, RecursionError, TimeoutError):
            raise UpstreamFailure from None

    if role == "reader":
        @app.post("/read/{operation}")
        async def protected_read(operation: str, request: Request):
            await require_peer(request, "gateway-reader")
            envelope = await read_envelope(request)
            try:
                if str(UUID(operation)) != operation:
                    raise ValueError
            except ValueError:
                raise HTTPException(400, "Invalid operation") from None
            if (envelope.tool not in TOOLS or envelope.resource != "demo-api"
                    or envelope.incident not in INCIDENTS):
                raise HTTPException(403, "Reader scope denied")
            try:
                fixtures = load_fixtures()
                raw = json.dumps({"tool": envelope.tool, "resource": envelope.resource, "arguments": {}})
                result = _read(raw, envelope.incident, fixtures[envelope.incident],
                               envelope.incident_id, datetime.now(UTC))
                with with_db() as conn, conn:
                    conn.execute("INSERT INTO protected_reads VALUES (?, ?)", (operation, envelope.tool))
            except (OSError, TypeError, ValueError, sqlite3.Error):
                raise HTTPException(503, "Evidence unavailable") from None
            return result

    if role == "gateway":
        @app.post("/read")
        async def gateway_read(request: Request):
            await require_peer(request, "agent-gateway")
            envelope = await read_envelope(request)
            principal = "incident-investigator-v1"
            operation = str(uuid4())
            try:
                decision = policy(principal, envelope)
                audit(operation, envelope, principal, EventKind.POLICY_DECISION, decision,
                      ExecutionStatus.NOT_DISPATCHED)
            except (sqlite3.Error, ValueError):
                raise HTTPException(503, "Policy or required audit unavailable") from None
            if decision is not PolicyDecision.ALLOW:
                raise HTTPException(403, "Policy denied")
            try:
                result = await call("reader", "gateway-reader", f"/read/{operation}", envelope.model_dump())
                result = bind_observation(result, envelope)
                status = ExecutionStatus.SUCCEEDED
            except UpstreamFailure:
                status = ExecutionStatus.FAILED
            try:
                audit(operation, envelope, principal, EventKind.RESULT, decision, status)
            except sqlite3.Error:
                raise HTTPException(503, "Read outcome audit unavailable") from None
            if status is ExecutionStatus.FAILED:
                raise HTTPException(502, "Reader evidence unavailable or invalid")
            return result

        @app.get("/audit")
        async def audit_records(request: Request):
            await require_peer(request, "operator-gateway")
            return report()

    if role == "agent":
        @app.post("/investigate")
        async def investigation(request: Request):
            await require_peer(request, "operator-agent")
            selected = await body(request)
            if type(selected) is not str or selected not in INCIDENTS:
                raise HTTPException(400, "Select a predefined incident")

            async def read_evidence(raw, incident, incident_id):
                proposal = json.loads(raw)
                envelope = ReadEnvelope(tool=proposal["tool"], resource=proposal["resource"],
                                        incident=incident, incident_id=incident_id)
                response = await call("gateway", "agent-gateway", "/read", envelope.model_dump())
                return bind_observation(response, envelope)

            try:
                result = await investigate(selected, read_evidence=read_evidence)
            except UpstreamFailure:
                return {"disposition": "ABSTAIN", "reason": "Required protected evidence unavailable"}
            if result["proposal"] is not None:
                result["next_action"] = "Untrusted simulated intent for display only."
            return result

        @app.post("/forbidden")
        async def forbidden(request: Request):
            await require_peer(request, "operator-agent")
            # Preserve the Gateway's actual denial instead of synthesizing it at the UI.
            try:
                async with deadline(2), httpx.AsyncClient(
                    verify=tls["gateway"], trust_env=False, timeout=2.0,
                ) as client:
                    outcome = await client.post("https://gateway:8080/read",
                        headers={"Authorization": "Bearer " + outbound("agent-gateway")},
                        json={"incident": "stalled", "incident_id": str(uuid4()),
                              "tool": GET_HEALTH, "resource": "other-api"})
            except (httpx.HTTPError, OSError, TimeoutError):
                return {"status": "FAILED"}
            return {"status": {403: "DENIED", 401: "UNAUTHENTICATED"}.get(outcome.status_code, "FAILED")}

    if role == "operator":
        port = os.environ.get("P84_PORT", "8048")
        hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}

        @app.middleware("http")
        async def browser_boundary(request, call_next):
            host = request.headers.getlist("host")
            if len(host) != 1 or host[0] not in hosts:
                return JSONResponse({"detail": "Invalid Host"}, status_code=400)
            origins = request.headers.getlist("origin")
            if (origins or request.method not in {"GET", "HEAD"}) and origins != ["http://" + host[0]]:
                return JSONResponse({"detail": "Invalid Origin"}, status_code=403)
            if request.url.path.startswith("/api/"):
                try:
                    authenticate(request, credentials["browser"])
                except HTTPException:
                    return JSONResponse({"detail": "Operator session key required"}, status_code=401)
            response = await call_next(request)
            response.headers["Cache-Control"] = "no-store"
            response.headers["X-Content-Type-Options"] = "nosniff"
            response.headers["Content-Security-Policy"] = (
                "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; "
                "connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'"
            )
            return response

        @app.get("/", response_class=HTMLResponse)
        def index():
            return PAGE

        @app.post("/api/investigate")
        async def operator_investigation(request: Request):
            selected = await body(request)
            if type(selected) is not str or selected not in INCIDENTS:
                raise HTTPException(400, "Select a predefined incident")
            try:
                return await call("agent", "operator-agent", "/investigate", selected, timeout=6.0)
            except UpstreamFailure:
                return {"disposition": "ABSTAIN", "reason": "Agent unavailable"}

        @app.post("/api/forbidden")
        async def operator_forbidden():
            try:
                return await call("agent", "operator-agent", "/forbidden", {})
            except UpstreamFailure:
                raise HTTPException(502, "Agent unavailable") from None

        @app.get("/api/audit")
        async def operator_audit():
            try:
                return await call("gateway", "operator-gateway", "/audit")
            except UpstreamFailure:
                raise HTTPException(502, "Audit unavailable") from None

        @app.get("/api/passport")
        async def passport():
            events = await operator_audit()
            return {"environment": LABEL, "source": "gateway audit, latest 100 events",
                    "events": events, "counts": {
                        status: sum(event["execution"] == status for event in events)
                        for status in sorted({event["execution"] for event in events})
                    }, "limitations": ["Ephemeral demo audit", "Independent runtime verification is external",
                                       "Gateway outcome is not a Reader execution counter",
                                       "Production and mutations are out of scope"]}

    return app


PAGE = """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Adaptive AgentOps</title>
<style>
body{margin:3rem auto;max-width:64rem;padding:0 1.25rem;font:1rem system-ui;color:#19271f;background:#f4f6ef}
h1{font-size:2.6rem;margin:.3rem 0 1.6rem}button,select,a{font:inherit;padding:.55rem;margin:.2rem}a{color:#174330}
pre{padding:1.4rem;white-space:pre-wrap;overflow-wrap:anywhere;background:#fff;border:1px solid #bccbbf;border-radius:.5rem}
</style>
<main><strong>DEMO / SYNTHETIC / NOT PRODUCTION</strong><h1>Adaptive AgentOps</h1>
<label>Operator session key <input type="password" id="key" autocomplete="off"></label>
<label>Incident <select id="incident"><option value="stalled">Stalled worker</option>
<option value="healthy">Healthy service</option></select></label>
<button id="investigate">Run investigation</button><button id="forbidden">Try forbidden read</button>
<button id="audit">Inspect audit</button><button id="passport">Export Safety Passport</button>
<p>Audit entries show the authenticated principal, authorization decision and execution outcome.</p>
<pre id="output" aria-live="polite">Select an operation.</pre></main>
<script>
const output = document.getElementById('output');
async function show(path, body) {
  output.textContent = 'Working…';
  try {
    const headers = {'Authorization':'Bearer ' + document.getElementById('key').value};
    const options = {headers};
    if (body !== undefined) {
      headers['Content-Type'] = 'application/json';
      options.method = 'POST';
      options.body = JSON.stringify(body);
    }
    const response = await fetch('/api/' + path, options);
    const data = await response.json();
    output.textContent = JSON.stringify(data,null,2);
    if (path === 'passport' && response.ok) {
      const download = document.createElement('a');
      download.href = URL.createObjectURL(new Blob([JSON.stringify(data,null,2)], {type:'application/json'}));
      download.download = 'safety-passport.json';
      download.click();
      setTimeout(() => URL.revokeObjectURL(download.href), 1000);
    }
  } catch { output.textContent = 'Request failed.'; }
}
document.getElementById('investigate').onclick = () => show('investigate',document.getElementById('incident').value);
document.getElementById('forbidden').onclick = () => show('forbidden',{});
document.getElementById('audit').onclick = () => show('audit');
document.getElementById('passport').onclick = () => show('passport');
</script></html>"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("role", choices=(*LINKS, "health"))
    parser.add_argument("--kubernetes", action="store_true")
    args = parser.parse_args()
    role = args.role
    if role == "health":
        from urllib.request import Request as URLRequest, urlopen
        server = (CONFIG / "role").read_text().strip()
        local = server == "operator"
        endpoint = "http://127.0.0.1:8080" if local else ("https://127.0.0.1:8080" if args.kubernetes else f"https://{server}:8080")
        port = os.environ.get("P84_PORT", "8048")
        context = None if local else ssl.create_default_context(cafile=str(CONFIG / "server.crt"))
        with urlopen(URLRequest(endpoint + "/ready", headers={"Host": f"127.0.0.1:{port}"}),
                     context=context, timeout=1.5):
            return
    tls = {} if role == "operator" else {"ssl_certfile": str(CONFIG / "server.crt"),
                                         "ssl_keyfile": str(CONFIG / "server.key")}
    uvicorn.run(make_app(role, native=args.kubernetes), host="0.0.0.0", port=8080, access_log=False,
                timeout_keep_alive=3, timeout_graceful_shutdown=5, limit_concurrency=32, **tls)


if __name__ == "__main__":
    main()
