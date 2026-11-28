"""Unprivileged checks of Stage 7.N staging and recovery eligibility."""

from pathlib import Path
import subprocess
import sys
import sysconfig

import pytest

from scripts import stage42_native_setup as setup
from scripts import stage7n_native_acceptance as acceptance


def test_stage7_sources_are_exact_and_leave_earlier_scopes_without_stage7():
    added = {
        "adaptive_agentops/incident_investigation.py",
        "scripts/stage7n_native_acceptance.py",
        "scripts/stage7n_native_probe.py",
    }
    assert set(setup._SCOPE_SOURCES[70]) == set(setup.STAGE6E_SOURCES) | added
    assert len(setup._SCOPE_SOURCES[70]) == len(setup.STAGE6E_SOURCES) + len(added)
    assert all(not added.intersection(paths) for number, paths in setup._SCOPE_SOURCES.items() if number < 70)
    assert "adaptive_agentops/ollama_adapter.py" not in setup._SCOPE_SOURCES[70]
    assert all((Path(__file__).resolve().parents[1] / path).is_file() for path in setup._SCOPE_SOURCES[70])


def test_deterministic_investigation_does_not_load_model_transport():
    code = """
import asyncio
import sys

sys.path.extend(sys.argv[1:])
from adaptive_agentops.incident_investigation import investigate

report = asyncio.run(investigate("stalled"))
assert report["proposal"]["resource"] == "demo-api"
assert [item["source"] for item in report["observations"]] == ["mock.get_health", "mock.get_logs"]
assert "httpx" not in sys.modules
assert "adaptive_agentops.ollama_adapter" not in sys.modules
"""
    result = subprocess.run(
        (sys.executable, "-I", "-B", "-S", "-c", code, str(Path(__file__).resolve().parents[1]),
         sysconfig.get_path("purelib")),
        stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=5,
    )
    assert result.returncode == 0, result.stderr


def test_native_staging_rejects_nonempty_or_unverified_store_paths(tmp_path):
    fresh = tmp_path / "fresh"
    fresh.mkdir()
    acceptance.require_fresh_paths(fresh)

    snapshot = tmp_path / "snapshot"
    snapshot.mkdir()
    (snapshot / "target.sqlite3").write_bytes(b"fixture")
    link = tmp_path / "link"
    link.symlink_to(fresh, target_is_directory=True)
    for untrusted in (snapshot, link, tmp_path / "missing"):
        with pytest.raises(RuntimeError, match="requires empty trusted disposable state paths"):
            acceptance.require_fresh_paths(fresh, untrusted)
