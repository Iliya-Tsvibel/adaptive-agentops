"""Submit an actual deterministic incident proposal under the fixture Agent UID."""

import asyncio
from hashlib import sha256
import json
import os
from pathlib import Path
import sys


def main():
    if not (sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):
        raise RuntimeError("Expected isolated native Stage 7.N probe")
    stage = Path(__file__).resolve().parents[1]
    sys.path.extend((str(stage), str(stage / "deps")))
    from adaptive_agentops.incident_investigation import investigate
    from adaptive_agentops.stage4_boundary import Endpoint, IdentityError, Link, TrustedUIDs
    from adaptive_agentops.stage4_boundary.hardened import submit_restart_proposal
    from adaptive_agentops.tool_requests import MockRestartServiceProposal
    from scripts import stage4_native_acceptance as legacy

    mode, fixture, *connection = sys.argv[1:]
    if mode not in {"report", "submit"} or os.getuid() != os.geteuid():
        raise RuntimeError("Unexpected Stage 7.N probe mode or identity")
    if mode == "report" and (os.getuid() != legacy.AGENT or connection):
        raise RuntimeError("Incident report must run as the fixture Agent")
    report = asyncio.run(investigate(fixture))
    observed = report["observations"]
    for item in observed:
        internal = {key: value for key, value in item.items() if key != "reference"}
        canonical = json.dumps(internal, sort_keys=True, separators=(",", ":")).encode()
        if item["reference"] != sha256(canonical).hexdigest() or item["incident_id"] != report["incident_id"]:
            raise RuntimeError("Invalid incident attribution")
    if any(name in sys.modules for name in ("httpx", "adaptive_agentops.ollama_adapter")):
        raise RuntimeError("Deterministic incident unexpectedly loaded model transport")

    intent = report["proposal"]
    if mode == "report":
        print(json.dumps({
            "disposition": report["disposition"], "has_proposal": intent is not None,
            "sources": [item["source"] for item in observed],
        }))
        return

    path, resource = connection
    if fixture != "stalled" or intent is None or len(observed) != 2 or (
        report["inference"]["references"] != [item["reference"] for item in observed]
    ):
        raise RuntimeError("No attributable Stage 7 proposal")
    if resource == "outside-scope":
        # A separate negative fixture changes only the typed resource.
        intent = {**intent, "resource": resource}
    elif resource != "demo-api":
        raise RuntimeError("Unexpected fixture resource")
    proposal = MockRestartServiceProposal.model_validate(intent)
    endpoint = Endpoint(Link.AGENT_CONTROL, path, legacy.PROPOSERS)
    uids = TrustedUIDs(legacy.AGENT, legacy.CONTROL, legacy.TARGET)
    try:
        admitted = submit_restart_proposal(endpoint, uids, proposal)
    except IdentityError:
        if os.getuid() == legacy.AGENT:
            raise
        admitted = False
    print(json.dumps(admitted))


if __name__ == "__main__":
    main()
