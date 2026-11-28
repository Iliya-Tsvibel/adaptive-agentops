import asyncio
from hashlib import sha256
import json

import pytest

from adaptive_agentops import incident_investigation as incident
from adaptive_agentops.agent_proposals import ProposalResult, ProposalStatus
from adaptive_agentops.ollama_adapter import LocalDecisionResult
from adaptive_agentops.tool_requests import MockRestartServiceProposal


@pytest.mark.parametrize("raw", [
    '{"tool":"mock.restart_service","resource":"demo-api","arguments":{}}',
    '{"tool":"mock.get_logs","resource":"unexpected-private-resource","arguments":{}}',
    '{"tool":"mock.get_logs","resource":"demo-api","arguments":{},"approval":true}',
    '{"tool":"mock.get_health","tool":"mock.get_logs","resource":"demo-api","arguments":{}}',
    '{"tool":"mock.get_logs","resource":"demo-api","arguments":{"path":"/private"}}',
    "[" * 600,
])
def test_invalid_route_never_reaches_extra_source_or_report(raw, monkeypatch):
    actual_read = incident._read
    calls = []

    def read(*args):
        calls.append(json.loads(args[0])["tool"])
        return actual_read(*args)

    monkeypatch.setattr(incident, "_read", read)
    report = asyncio.run(incident.investigate("healthy", route=raw))
    assert calls == ["mock.get_health"]
    assert report["denials"] == ["DENIED_UNAUTHORIZED_OR_MALFORMED_ROUTE"]
    assert raw not in json.dumps(report)
    assert report["proposal"] is None


def test_model_advice_can_add_read_but_cannot_create_proposal(monkeypatch):
    async def model(_):
        return LocalDecisionResult(proposal_result=ProposalResult(ProposalStatus.VALID_PROPOSAL))

    monkeypatch.setattr(incident, "_request_local_observation_decision", model)
    report = asyncio.run(incident.investigate("healthy", local_model=True))
    assert report["tool_calls"] == 2 and report["proposal"] is None
    assert report["disposition"] == "NO_ACTION"


@pytest.mark.parametrize("fixture", ["conflict", "missing-health", "missing-logs", "stale-logs"])
def test_uncertainty_abstains(fixture):
    report = asyncio.run(incident.investigate(fixture))
    assert report["disposition"] == "ABSTAIN"
    assert report["gaps"] and report["proposal"] is None


def test_consistent_fixture_yields_typed_intent_with_actual_acquisition_references():
    report = asyncio.run(incident.investigate("stalled"))
    proposal = MockRestartServiceProposal.model_validate(report["proposal"])
    assert proposal.resource == "demo-api"
    references = []
    for observation in report["observations"]:
        record = dict(observation)
        ref = record.pop("reference")
        canonical = json.dumps(record, sort_keys=True, separators=(",", ":"))
        assert sha256(canonical.encode()).hexdigest() == ref
        assert record["incident_id"] == report["incident_id"]
        references.append(ref)
    assert report["inference"]["references"] == references
