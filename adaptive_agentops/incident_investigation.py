"""A read-only, synthetic incident investigation with bounded route advice."""

import argparse
import asyncio
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from hashlib import sha256
import json
from typing import Literal
from uuid import uuid4

from pydantic import BaseModel, ConfigDict

from adaptive_agentops.tool_requests import EmptyArguments, MockRestartServiceProposal


class EvidenceRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, frozen=True)
    tool: Literal["mock.get_health", "mock.get_logs"]
    resource: Literal["demo-api"]
    arguments: EmptyArguments


@dataclass(frozen=True)
class Fixture:
    health: Literal["healthy", "unhealthy"] | None
    log: Literal["quiet", "worker_stalled"] | None
    log_age_seconds: int = 0


FIXTURES = {
    "healthy": Fixture("healthy", "quiet"),
    "stalled": Fixture("unhealthy", "worker_stalled"),
    "conflict": Fixture("unhealthy", "quiet"),
    "missing-health": Fixture(None, "worker_stalled"),
    "missing-logs": Fixture("unhealthy", None),
    "stale-logs": Fixture("unhealthy", "worker_stalled", 601),
}


def _unique_fields(pairs):
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError("Duplicate field")
    return fields


def _authorize(raw):
    try:
        if type(raw) is not str or len(raw) > 512 or len(raw.encode("utf-8")) > 512:
            return None
        return EvidenceRequest.model_validate(json.loads(raw, object_pairs_hook=_unique_fields))
    except (ValueError, RecursionError):
        return None


def _request(tool):
    return json.dumps({"tool": tool, "resource": "demo-api", "arguments": {}})


def _read(raw, fixture_name, fixture, incident_id, acquired_at):
    request = _authorize(raw)
    if request is None:
        return None
    health = request.tool == "mock.get_health"
    value = fixture.health if health else fixture.log
    age = 0 if health else fixture.log_age_seconds
    captured = acquired_at - timedelta(seconds=age)
    status = "MISSING" if value is None else "STALE" if age > 600 else "VERIFIED_FIXTURE"
    record = {
        "incident_id": incident_id, "scope": "synthetic-local-demo-api",
        "source": request.tool, "fixture": fixture_name, "acquired_at": acquired_at.isoformat(),
        "captured_at": captured.isoformat() if value is not None else None,
        "status": status, "value": value if status == "VERIFIED_FIXTURE" else None,
    }
    canonical = json.dumps(record, sort_keys=True, separators=(",", ":"))
    return {**record, "reference": sha256(canonical.encode()).hexdigest()}


async def _request_local_observation_decision(observation):
    from adaptive_agentops.ollama_adapter import _request_local_observation_decision as request

    return await request(observation)


async def investigate(fixture_name, *, route=None, local_model=False):
    fixture = FIXTURES[fixture_name]
    incident_id = str(uuid4())
    health = _read(_request("mock.get_health"), fixture_name, fixture, incident_id, datetime.now(UTC))
    observations = [health]
    denials = []
    model_status = "DISABLED"
    need_logs = health["value"] != "healthy"
    if route is not None:
        proposed_route = _authorize(route)
        if proposed_route is None:
            denials.append("DENIED_UNAUTHORIZED_OR_MALFORMED_ROUTE")
        elif proposed_route.tool == "mock.get_logs":
            need_logs = True
    if local_model and health["status"] == "VERIFIED_FIXTURE":
        from adaptive_agentops.agent_proposals import ProposalStatus
        from adaptive_agentops.mock_adapter import DemoApiHealth

        decision = await _request_local_observation_decision(
            DemoApiHealth(service="demo-api", status=health["value"], reason="Synthetic health fixture"),
        )
        if decision.error:
            model_status = decision.error.value
        elif decision.proposal_result:
            model_status = decision.proposal_result.status.value
            need_logs |= decision.proposal_result.status is ProposalStatus.VALID_PROPOSAL
    elif local_model:
        model_status = "NO_OBSERVATION"
    proposal = None
    inference = None
    gaps = []
    if need_logs:
        observations.append(_read(_request("mock.get_logs"), fixture_name, fixture, incident_id, datetime.now(UTC)))
    gaps.extend({"source": item["source"], "reason": item["status"]} for item in observations
                if item["status"] != "VERIFIED_FIXTURE")
    log = observations[1]["value"] if need_logs else None
    if gaps:
        disposition = "ABSTAIN"
    elif health["value"] == "unhealthy" and log == "worker_stalled":
        disposition = "PROPOSE_RESTART"
        inference = "Synthetic evidence is consistent with a stalled worker."
        proposal = MockRestartServiceProposal(
            tool="mock.restart_service", resource="demo-api", arguments=EmptyArguments(),
        ).model_dump()
    elif health["value"] == "healthy" and log in {None, "quiet"}:
        disposition = "NO_ACTION"
        inference = "The consulted synthetic evidence does not support remediation."
    else:
        disposition = "ABSTAIN"
        gaps.append({"source": "correlation", "reason": "CONFLICT"})
    next_action = {
        "ABSTAIN": "Request fresh, consistent evidence from the operator.",
        "NO_ACTION": "Retain the report and continue observation.",
        "PROPOSE_RESTART": "Review the typed proposal under the existing Control Plane workflow.",
    }[disposition]
    return {
        "incident_id": incident_id, "scope": "synthetic-local-demo-api",
        "observations": observations,
        "inference": None if inference is None else {
            "summary": inference, "references": [item["reference"] for item in observations],
        },
        "gaps": gaps, "denials": denials, "model_status": model_status, "disposition": disposition,
        "proposal": proposal, "next_action": next_action, "tool_calls": len(observations),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("incident", choices=FIXTURES)
    parser.add_argument("--route", help="Untrusted JSON read-route suggestion")
    parser.add_argument("--local-model", action="store_true", help="Consult existing local Ollama")
    args = parser.parse_args()
    print(json.dumps(asyncio.run(investigate(args.incident, route=args.route, local_model=args.local_model)),
                     sort_keys=True))


if __name__ == "__main__":
    main()
