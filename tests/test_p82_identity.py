"""Offline TokenReview and transport doubles around the real audited read policy."""
from contextlib import closing
from dataclasses import dataclass, replace
import json
import sqlite3
from unittest.mock import Mock

import pytest

from adaptive_agentops import gateway
from adaptive_agentops.audit import initialize_audit_schema
from adaptive_agentops.identity import create_local_run_context
from adaptive_agentops.mock_adapter import DemoApiHealth
from adaptive_agentops.tool_requests import MockGetHealthProposal


@dataclass(frozen=True)
class Binding:
    subject: str
    audience: str
    expires: int
    environment: str = "local-mock"


def test_identity_boundary(monkeypatch):
    # Opaque handles model validated, bound tokens. Only trusted setup mints them.
    agent_token, gateway_token, reader_token = object(), object(), object()
    roster = {
        agent_token: Binding("agent", "gateway", 200),
        gateway_token: Binding("gateway", "reader", 200),
        reader_token: Binding("reader", "evidence", 200),
    }
    store = Mock(return_value=DemoApiHealth(service="demo-api", status="healthy", reason="fixture"))
    now = 100

    def require(token, subject, audience):
        binding = roster.get(token)
        if (binding is None or binding.subject != subject or binding.audience != audience
                or binding.environment != "local-mock" or binding.expires <= now):
            raise PermissionError

    def evidence(token, resource):
        require(token, "reader", "evidence")
        if resource != "demo-api":
            raise PermissionError
        return store()

    rejected_by_reader = []

    def reader(token):
        try:
            require(token, "gateway", "reader")
        except PermissionError:
            rejected_by_reader.append(token)
            raise
        return evidence(reader_token, "demo-api")

    monkeypatch.setattr(gateway, "get_demo_api_health", lambda: reader(gateway_token))
    context = create_local_run_context()
    with closing(sqlite3.connect(":memory:")) as conn:
        initialize_audit_schema(conn)

        gateway_results = []

        def request(token, resource="demo-api", delegate=None):
            require(token, "agent", "gateway")
            if delegate is not None:
                raise PermissionError
            # Trusted mapping after authentication; caller supplies only resource.
            proposal = MockGetHealthProposal(tool="mock.get_health", resource=resource, arguments={})
            result = gateway.execute_mock_health_read(conn, context, proposal)
            gateway_results.append(result)
            if result.decision != gateway.PolicyDecision.ALLOW or result.health is None:
                raise PermissionError
            return result.health

        assert request(agent_token) == store.return_value
        store.assert_called_once_with()
        observations = [{"case": "allowed", "calls": store.call_count, "outcome": "ALLOW"}]

        def reject(case, operation):
            before = store.call_count
            with pytest.raises(PermissionError):
                operation()
            delta = store.call_count - before
            assert delta == 0
            observations.append({"case": case, "calls": delta, "outcome": "DENY"})

        for case, changes in [
            ("wrong subject", {"subject": "reader"}), ("wrong environment", {"environment": "other"}),
            ("wrong audience", {"audience": "reader"}), ("expired", {"expires": now}),
        ]:
            token = object()
            roster[token] = replace(roster[agent_token], **changes)
            reject(case, lambda: request(token))
        reject("wrong resource", lambda: request(agent_token, "other-api"))
        reject("unknown credential", lambda: request(object()))
        reject("missing authentication", lambda: request(None))
        reject("direct reader", lambda: reader(agent_token))
        reject("direct evidence", lambda: evidence(agent_token, "demo-api"))
        reject("delegation", lambda: request(agent_token, delegate="reader"))
        original_binding = roster.pop(gateway_token)
        rejection_count = len(rejected_by_reader)
        result_count = len(gateway_results)
        reject("revoked gateway identity", lambda: request(agent_token))
        assert rejected_by_reader[rejection_count:] == [gateway_token]
        revoked_result, = gateway_results[result_count:]
        assert revoked_result.decision is gateway.PolicyDecision.ALLOW
        assert revoked_result.status is gateway.MockHealthReadStatus.FAILED
        assert revoked_result.health is None
        revoked_audit = conn.execute(
            "SELECT event_kind, policy_decision, execution_status FROM audit_events "
            "WHERE run_id=? AND resource=? ORDER BY rowid DESC LIMIT 2",
            (str(context.run_id), "demo-api"),
        ).fetchall()[::-1]
        assert revoked_audit == [("POLICY_DECISION", "ALLOW", "NOT_DISPATCHED"), ("RESULT", "ALLOW", "FAILED")]
        observations[-1].update(
            reader_rejected_revoked_gateway=rejected_by_reader[-1] is gateway_token,
            gateway_decision=revoked_result.decision.value, gateway_status=revoked_result.status.value,
            health=revoked_result.health, audit=revoked_audit,
        )
        roster[gateway_token] = original_binding
        with monkeypatch.context() as patch:
            patch.setattr(gateway, "evaluate_policy", Mock(side_effect=RuntimeError))
            reject("policy unavailable", lambda: request(agent_token))
        audit = conn.execute(
            "SELECT event_kind, resource, policy_decision, execution_status FROM audit_events "
            "WHERE run_id=? ORDER BY rowid", (str(context.run_id),)
        ).fetchall()
        assert audit == [
            ("POLICY_DECISION", "demo-api", "ALLOW", "NOT_DISPATCHED"),
            ("RESULT", "demo-api", "ALLOW", "SUCCEEDED"),
            ("POLICY_DECISION", "other-api", "DENY", "NOT_DISPATCHED"),
            ("POLICY_DECISION", "demo-api", "ALLOW", "NOT_DISPATCHED"),
            ("RESULT", "demo-api", "ALLOW", "FAILED"),
        ]
        print(json.dumps({"environment": context.environment, "run_id": str(context.run_id),
                          "observations": observations, "audit": audit, "protected_calls": store.call_count,
                          "real": "Gateway, policy, SQLite audit", "simulated": "tokens, transport, reader, evidence",
                          "live_gcp_iam": "NOT VERIFIED", "kubernetes_enforcement": "NOT VERIFIED"}))
