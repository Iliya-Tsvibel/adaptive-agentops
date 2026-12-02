from datetime import UTC, datetime
import json
from uuid import uuid4

from fastapi.testclient import TestClient
import httpx
import pytest

from adaptive_agentops import compose_demo as demo
from adaptive_agentops.incident_investigation import FIXTURES, _read, investigate


@pytest.mark.parametrize(("tool", "resource", "principal", "incident", "allowed"), [
    (demo.GET_HEALTH, "demo-api", "incident-investigator-v1", "stalled", True),
    (demo.GET_LOGS, "demo-api", "incident-investigator-v1", "healthy", True),
    (demo.GET_LOGS, "other-api", "incident-investigator-v1", "stalled", False),
    (demo.GET_HEALTH, "other-api", "incident-investigator-v1", "stalled", False),
    (demo.GET_HEALTH, "", "incident-investigator-v1", "stalled", False),
    (demo.GET_HEALTH, "demo-api", "reader", "stalled", False),
    (demo.GET_HEALTH, "demo-api", "incident-investigator-v1", "unknown", False),
    ("mock.restart_service", "demo-api", "incident-investigator-v1", "stalled", False),
])
def test_compose_read_policy(tool, resource, principal, incident, allowed):
    envelope = demo.ReadEnvelope(tool=tool, resource=resource, incident=incident, incident_id=str(uuid4()))
    assert demo.policy(principal, envelope) is (demo.PolicyDecision.ALLOW if allowed else demo.PolicyDecision.DENY)


def test_policy_exception_prevents_transport(tmp_path, monkeypatch):
    monkeypatch.setattr(demo, "CONFIG", tmp_path)
    monkeypatch.setattr(demo, "STATE", tmp_path / "test.sqlite")
    for i, link in enumerate(demo.LINKS["gateway"], start=1):
        (tmp_path / link).write_text(str(i) * 64)
    monkeypatch.setattr(demo.ssl, "create_default_context", lambda **kwargs: None)

    def unavailable(principal, envelope):
        raise ValueError("policy unavailable")

    def unexpected_transport(*args, **kwargs):
        pytest.fail("Policy exception reached protected transport")

    monkeypatch.setattr(demo, "policy", unavailable)
    monkeypatch.setattr(demo.httpx, "AsyncClient", unexpected_transport)
    with TestClient(demo.make_app("gateway")) as client:
        response = client.post("/read", headers={"Authorization": "Bearer " + "2" * 64}, json={
            "tool": demo.GET_HEALTH, "resource": "demo-api", "incident": "stalled", "incident_id": str(uuid4()),
        })
    assert response.status_code == 503
    assert demo.report() == []


def test_existing_investigator_uses_supplied_source():
    import asyncio
    from datetime import UTC, datetime

    calls = []

    async def source(raw, fixture, incident):
        calls.append((json.loads(raw)["tool"], incident))
        return _read(raw, fixture, FIXTURES["stalled"], incident, datetime.now(UTC))

    result = asyncio.run(investigate("healthy", read_evidence=source))
    assert [tool for tool, _ in calls] == [demo.GET_HEALTH, demo.GET_LOGS]
    assert {incident for _, incident in calls} == {result["incident_id"]}
    assert result["disposition"] == "PROPOSE_RESTART"


@pytest.fixture
def reader_response(tmp_path, monkeypatch):
    monkeypatch.setattr(demo, "CONFIG", tmp_path)
    monkeypatch.setattr(demo, "STATE", tmp_path / "test.sqlite")
    for i, link in enumerate(("operator-gateway", "agent-gateway", "gateway-reader", "operator-agent"), 1):
        (tmp_path / link).write_text(str(i) * 64)
    monkeypatch.setattr(demo.ssl, "create_default_context", lambda **kwargs: None)
    gateway = demo.make_app("gateway")
    agent = demo.make_app("agent")
    client = httpx.AsyncClient
    fixture = {"reads": []}

    async def upstream(request):
        if request.url.host == "gateway":
            if "gateway_reply" in fixture:
                return fixture["gateway_reply"]
            async with client(transport=httpx.ASGITransport(app=gateway)) as forwarded:
                return await forwarded.send(request)
        fixture["reads"].append(json.loads(request.content))
        return fixture["reply"](fixture["reads"][-1])

    monkeypatch.setattr(demo.httpx, "AsyncClient",
                        lambda **kwargs: client(transport=httpx.MockTransport(upstream)))
    with TestClient(gateway) as gateway_client, TestClient(agent, raise_server_exceptions=False) as agent_client:
        yield fixture, gateway_client, agent_client


def reader_observation(envelope):
    raw = json.dumps({"tool": envelope["tool"], "resource": envelope["resource"], "arguments": {}})
    return _read(raw, envelope["incident"], FIXTURES[envelope["incident"]],
                 envelope["incident_id"], datetime.now(UTC))


def invalid_reply(case, envelope):
    if case == "empty":
        return httpx.Response(200, json={})
    if case == "invalid-json":
        return httpx.Response(200, content=b"{")
    if case == "array":
        return httpx.Response(200, json=[])
    observation = reader_observation(envelope)
    if case == "missing":
        del observation["value"]
    elif case == "type":
        observation["value"] = False
    elif case == "source":
        observation["source"] = demo.GET_LOGS
    elif case == "scope":
        observation["scope"] = "synthetic-local-other-api"
    elif case == "fixture":
        observation["fixture"] = "healthy"
    elif case == "incident":
        observation["incident_id"] = str(uuid4())
    elif case == "date":
        observation["captured_at"] = "yesterday"
    elif case == "value":
        observation["value"] = "quiet"
    elif case == "reference":
        observation["reference"] = "0" * 64
        return httpx.Response(200, json=observation)
    observation.pop("reference")
    observation["reference"] = demo._observation_reference(observation)
    return httpx.Response(200, json=observation)


@pytest.mark.parametrize("case", ["empty", "invalid-json", "array", "missing", "type", "source",
                                  "scope", "fixture", "incident", "date", "value", "reference"])
def test_reader_observation_fails_audit_and_abstains(reader_response, case):
    fixture, gateway, agent = reader_response
    fixture["reply"] = lambda envelope: invalid_reply(case, envelope)
    response = gateway.post("/read", headers={"Authorization": "Bearer " + "2" * 64},
                            json={"incident": "stalled", "incident_id": str(uuid4()),
                                  "tool": demo.GET_HEALTH, "resource": "demo-api"})
    investigation = agent.post("/investigate", headers={"Authorization": "Bearer " + "4" * 64},
                               json="stalled")
    records = demo.report()
    observed = (response.status_code, records[-2]["execution"], investigation.status_code)
    assert observed == (502, "FAILED", 200)
    assert investigation.json() == {"disposition": "ABSTAIN", "reason": "Required protected evidence unavailable"}
    assert len(fixture["reads"]) == 2
    assert [(r["authorization"], r["execution"]) for r in records] == [
        ("ALLOW", "FAILED"), ("ALLOW", "NOT_DISPATCHED"),
        ("ALLOW", "FAILED"), ("ALLOW", "NOT_DISPATCHED"),
    ]


def test_agent_rejects_invalid_success_from_gateway(reader_response):
    fixture, _, agent = reader_response
    fixture["gateway_reply"] = httpx.Response(200, json={"unexpected": "upstream-only"})
    response = agent.post("/investigate", headers={"Authorization": "Bearer " + "4" * 64},
                          json="stalled")
    assert response.status_code == 200
    assert response.json() == {"disposition": "ABSTAIN", "reason": "Required protected evidence unavailable"}
    assert fixture["reads"] == []


def test_valid_reader_health_and_logs_succeed(reader_response):
    fixture, _, agent = reader_response
    fixture["reply"] = lambda envelope: httpx.Response(200, json=reader_observation(envelope))
    response = agent.post("/investigate", headers={"Authorization": "Bearer " + "4" * 64},
                          json="stalled")
    assert response.status_code == 200
    assert [item["source"] for item in response.json()["observations"]] == [demo.GET_HEALTH, demo.GET_LOGS]
    assert [row["execution"] for row in demo.report()] == [
        "SUCCEEDED", "NOT_DISPATCHED", "SUCCEEDED", "NOT_DISPATCHED",
    ]
    assert len(fixture["reads"]) == 2
