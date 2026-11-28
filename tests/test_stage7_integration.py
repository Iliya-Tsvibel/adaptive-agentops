"""Composition regression with actual SQLite and modeled IPC peers."""

import asyncio
from datetime import UTC, datetime
from shutil import copyfile
import sqlite3
from unittest.mock import Mock
from uuid import UUID

from adaptive_agentops import actions, approvals
from adaptive_agentops.incident_investigation import investigate
from adaptive_agentops.stage4_boundary import controller_state as state
from adaptive_agentops.stage4_boundary import evidence_inspection as bridge
from adaptive_agentops.stage4_boundary import hardened, operator, target_state
from adaptive_agentops.tool_requests import MockRestartServiceProposal
from test_stage47_hardened import (
    APPROVER, CONTROL, REQUESTER, action_exchange, advance, clock, controller, monotonic,
    operator_exchange, profile, proposal, target_connection,
)


def test_incident_proposal_spends_authority_and_inspects_unknown(profile, tmp_path, monkeypatch, clock):
    timestamp = datetime(2026, 1, 2, tzinfo=UTC)

    class FixedDateTime(datetime):
        @classmethod
        def now(cls, tz=None):
            return timestamp.astimezone(tz)

    clock[0] = bridge.dispatch._ns(timestamp) - 1_000_000_000
    advance(clock, 1)
    monkeypatch.setattr(actions, "datetime", FixedDateTime)
    monkeypatch.setattr(approvals, "datetime", FixedDateTime)
    target_dir, audit_dir = tmp_path / "target", tmp_path / "audit"
    target_dir.mkdir(mode=0o700)
    audit_dir.mkdir(mode=0o700)
    target_state.provision_target_state(target_dir, CONTROL)
    bridge.provision_inspection_audit(audit_dir, CONTROL)
    stale_snapshot = tmp_path / "pre-effect.sqlite3"
    copyfile(target_dir / target_state.DATABASE_NAME, stale_snapshot)
    attempts = []

    def commit_then_lose_reply(_connection, _deadline, envelope, *, clock):
        key = target_state._request_key(envelope)
        attempts.append(key)
        with target_state._open_target_state(target_dir, CONTROL) as conn:
            receipt = target_state._apply(conn, key, lambda: None)
        assert receipt.effect_number == 1
        raise OSError("modeled loss after real SQLite commit")

    target_connection(monkeypatch)
    monkeypatch.setattr(target_state, "_exchange", commit_then_lose_reply)
    intent = MockRestartServiceProposal.model_validate(asyncio.run(investigate("stalled"))["proposal"])
    with controller(profile) as (ctrl, conn):
        assert operator_exchange(monkeypatch, ctrl, REQUESTER, operator.GrantMethod.ISSUE, 60) != operator._DENIED
        frame = hardened._PROPOSAL + intent.model_dump_json().encode()
        assert proposal(monkeypatch, ctrl, frame) == hardened._PROPOSAL_REPLY + b"\x01"
        pending = operator_exchange(monkeypatch, ctrl, APPROVER, hardened.ActionMethod.INSPECT_ACTION)
        action = actions.PendingRestartAction.model_validate_json(pending[len(hardened._OPERATOR_REPLY):])
        assert action_exchange(monkeypatch, ctrl, hardened.ActionMethod.APPROVE, action, uid=REQUESTER) == operator._DENIED
        assert action_exchange(monkeypatch, ctrl, hardened.ActionMethod.DISPATCH, action) == operator._DENIED
        assert action_exchange(monkeypatch, ctrl, hardened.ActionMethod.APPROVE, action).endswith(b"APPROVED")
        assert action_exchange(monkeypatch, ctrl, hardened.ActionMethod.DISPATCH, action).endswith(b"UNKNOWN")
        assert action_exchange(monkeypatch, ctrl, hardened.ActionMethod.DISPATCH, action) == operator._DENIED
        assert conn.execute("SELECT consumed FROM approvals").fetchone() == (1,)
        dispatch_id = UUID(conn.execute("SELECT dispatch_id FROM dispatch_reservations").fetchone()[0])
    assert len(attempts) == 1

    def lookup(_endpoint, _uids, key, *, deadline):
        assert key == attempts[0]
        with target_state._open_target_state(target_dir, CONTROL) as conn:
            return target_state._lookup(conn, key)

    monkeypatch.setattr(target_state, "lookup_target_receipt", lookup)
    monkeypatch.setattr(bridge, "_require_peer", Mock())
    scope = bridge.InspectorScope(61006, dispatch_id)
    peer = Mock(recv=Mock(side_effect=[bridge._REQUEST + dispatch_id.bytes, b""]))
    with state._state_lease(profile, CONTROL) as execution_fd:
        with state._state_lease(audit_dir, CONTROL) as audit_fd:
            with state._database(audit_fd, CONTROL, bridge._AUDIT_DB) as audit:
                def acquire(deadline):
                    from test_stage6e_inspection import UIDS
                    from test_stage47_hardened import TARGET_SOCKET

                    return bridge._acquire(execution_fd, scope, UIDS, TARGET_SOCKET, deadline)

                def after_audit(_frame):
                    stored, = audit.execute("SELECT diagnostic FROM disclosures").fetchone()
                    assert not audit.in_transaction
                    assert bridge.EvidenceDiagnostic.model_validate_json(stored).controller == "UNKNOWN"

                peer.sendall.side_effect = after_audit
                bridge._inspect_peer(peer, monotonic() + 2, scope, state._ControllerStore(audit), acquire)
                assert peer.sendall.call_count == 1
                result = bridge.EvidenceDiagnostic.model_validate_json(
                    peer.sendall.call_args.args[0][len(bridge._REPLY):]
                )
                assert (result.controller, result.result) == ("UNKNOWN", "RECORDED_SIMULATED_EFFECT")

    # A valid old snapshot lacks the spent claim. Inspect the copy read-only.
    with sqlite3.connect(stale_snapshot.as_uri() + "?mode=ro", uri=True) as old:
        assert old.execute("PRAGMA integrity_check").fetchone() == ("ok",)
        assert old.execute("SELECT count(*) FROM target_claims").fetchone() == (0,)
