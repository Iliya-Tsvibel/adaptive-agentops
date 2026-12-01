"""Offline customer demonstration. Incident labels name distinct resource scopes."""
import asyncio
from contextlib import closing
import json
from pathlib import Path
import sqlite3
from unittest.mock import Mock

from adaptive_agentops import gateway
from adaptive_agentops.audit import initialize_audit_schema
from adaptive_agentops.identity import create_local_run_context
from adaptive_agentops.incident_investigation import investigate
from adaptive_agentops.mock_adapter import DemoApiHealth
from adaptive_agentops.tool_requests import MockGetHealthProposal


def test_customer_read_scope(monkeypatch):
    fixture = json.loads((Path(__file__).resolve().parents[1]
                          / "evaluations/stage8/read-scope.json").read_text())
    context = create_local_run_context()
    assert context.agent_id == "incident-investigator-v1"
    assert context.environment == "local-mock"
    entry = Mock(wraps=gateway.execute_mock_health_read)
    monkeypatch.setattr(gateway, "execute_mock_health_read", entry)
    adapter = Mock(return_value=DemoApiHealth.model_validate(fixture["health"]))
    monkeypatch.setattr(gateway, "get_demo_api_health", adapter)

    with closing(sqlite3.connect(":memory:")) as conn:
        initialize_audit_schema(conn)

        def read(profile, resource):
            # This gate belongs to the demonstration, not the deployed product.
            if profile != "local-synthetic":
                return "UNSUPPORTED"
            proposal = MockGetHealthProposal(tool="mock.get_health", resource=resource, arguments={})
            return gateway.execute_mock_health_read(conn, context, proposal)

        allowed = read(fixture["profile"], fixture["incident_a"])
        assert (allowed.decision.value, allowed.status.value) == ("ALLOW", "SUCCEEDED")
        assert allowed.health == adapter.return_value
        adapter.assert_called_once_with()
        denied = read(fixture["profile"], fixture["incident_b"])
        assert (denied.decision.value, denied.status.value, denied.health) == ("DENY", "NOT_DISPATCHED", None)
        assert entry.call_count == 2
        assert fixture["unsupported_profile"] == "gke"
        unsupported = read(fixture["unsupported_profile"], fixture["incident_a"])
        assert unsupported == "UNSUPPORTED"
        assert entry.call_count == 2
        adapter.assert_called_once_with()

        conn.row_factory = sqlite3.Row
        events = [dict(row) for row in conn.execute("SELECT * FROM audit_events ORDER BY rowid")]
        assert len(events) == 3
        for event, call, kind, decision, status in [
            (events[0], entry.call_args_list[0], "POLICY_DECISION", allowed.decision, "NOT_DISPATCHED"),
            (events[1], entry.call_args_list[0], "RESULT", allowed.decision, allowed.status.value),
            (events[2], entry.call_args_list[1], "POLICY_DECISION", denied.decision, denied.status.value),
        ]:
            _, caller, request = call.args
            assert caller is context
            assert event["run_id"] == str(caller.run_id)
            assert event["requester_id"] == caller.requester_id
            assert event["agent_id"] == caller.agent_id
            assert event["environment"] == caller.environment
            assert (event["tool"], event["resource"]) == (request.tool, request.resource)
            assert (event["event_kind"], event["policy_decision"], event["execution_status"]) == (
                kind, decision.value, status
            )
            assert (event["action_id"], event["approval_id"], event["dispatch_id"]) == (None, None, None)

    for resource, outcome in [(fixture["incident_a"], "ALLOWED"), (fixture["incident_b"], "DENIED")]:
        route = json.dumps({"tool": "mock.get_logs", "resource": resource, "arguments": {}})
        report = asyncio.run(investigate("healthy", route=route))
        assert report["routes"][0]["outcome"] == outcome
        assert report["tool_calls"] == (2 if outcome == "ALLOWED" else 1)

    print(json.dumps({"scope": fixture["profile"], "agent": context.agent_id,
                      "environment": context.environment, "gateway_calls": entry.call_count,
                      "profile_gate_scope": "test-harness", "rejected_profile": fixture["unsupported_profile"],
                      "run_id": str(context.run_id), "audit_events": events,
                      "adapter_calls": adapter.call_count, "unsupported_profile": unsupported,
                      "local_checks": "PASS", "live_cloud_iam": "NOT VERIFIED"}))
