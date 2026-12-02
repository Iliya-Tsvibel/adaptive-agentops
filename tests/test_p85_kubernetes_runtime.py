import ssl

import pytest

from adaptive_agentops.kubernetes_runtime import ProjectedIdentity


@pytest.fixture
def projected(tmp_path, monkeypatch):
    monkeypatch.setattr(ssl, "create_default_context", lambda **kwargs: object())
    (tmp_path / "agent-gateway").write_text("first")
    (tmp_path / "api-token").write_text("review")
    return tmp_path, ProjectedIdentity("gateway", tmp_path)


@pytest.mark.parametrize(("audience", "username", "reason"), [
    ("aao-p85:agent-gateway", "system:serviceaccount:p85-lab:agent", None),
    ("aao-p85:gateway-reader", "system:serviceaccount:p85-lab:agent", "tokenreview-rejected"),
    ("aao-p85:agent-gateway", "system:serviceaccount:p85-lab:reader", "subject-mismatch"),
    ("aao-p85:agent-gateway", "system:serviceaccount:other:agent", "subject-mismatch"),
])
def test_review_binding(projected, monkeypatch, audience, username, reason):
    _, identity = projected

    def review(proposal):
        assert proposal["spec"] == {"token": "projected", "audiences": ["aao-p85:agent-gateway"]}
        return {"status": {"authenticated": True, "audiences": [audience], "user": {"username": username}}}

    monkeypatch.setattr(identity, "review", review)
    assert identity.rejection_reason(["Bearer projected"], "agent-gateway") == reason
    assert identity.rejection_reason(["Bearer projected"], "gateway-reader") == "invalid-credential"
    assert identity.rejection_reason(["Bearer projected", "Bearer projected"], "agent-gateway") == "invalid-credential"


def test_rotation_rereads_file_without_claiming_native_rotation(projected):
    path, _ = projected
    agent = ProjectedIdentity("agent", path)
    assert agent.outbound("agent-gateway") == "first"
    (path / "agent-gateway").write_text("second")
    assert agent.outbound("agent-gateway") == "second"
    with pytest.raises(ValueError):
        agent.outbound("gateway-reader")


def test_review_failure_denies(projected, monkeypatch):
    _, identity = projected

    def unavailable(_):
        raise TimeoutError

    monkeypatch.setattr(identity, "review", unavailable)
    assert identity.rejection_reason(["Bearer projected"], "agent-gateway") == "tokenreview-rejected"


def test_optimized_native_probe_rejects_false_pass(tmp_path):
    import os
    from pathlib import Path
    import subprocess
    import sys

    root = Path(__file__).resolve().parents[1]
    code = """
from pathlib import Path
import sys
import p85_lab
if sys.flags.optimize != 1:
    raise RuntimeError("Expected optimized invocation")
p85_lab.exec_python = lambda *args, **kwargs: ({}, {}, {})
p85_lab.native_probe(Path.cwd())
"""
    env = dict(os.environ, P85_CLUSTER="offline", P85_IMAGE="offline")
    env["PYTHONPATH"] = os.pathsep.join([str(root), str(root / "scripts")])
    result = subprocess.run([sys.executable, "-O", "-c", code], cwd=tmp_path, env=env,
                            text=True, capture_output=True, timeout=10)
    assert result.returncode != 0
    assert "Authorized investigation did not return both protected sources" in result.stderr
    assert "PASS" not in result.stdout
    assert not (tmp_path / "native-passport.json").exists()
