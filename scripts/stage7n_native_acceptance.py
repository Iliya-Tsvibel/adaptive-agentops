"""Bind Stage 7 investigation to the established disposable native fixtures."""

from functools import partial
import json
from pathlib import Path
import subprocess
import sys

from scripts import stage6e_native_acceptance as evidence


PROBE = Path(__file__).absolute().with_name("stage7n_native_probe.py")


def require_fresh_paths(*directories):
    if any(not directory.is_dir() or directory.is_symlink() or any(directory.iterdir())
           for directory in directories):
        raise RuntimeError("Stage 7.N requires empty trusted disposable state paths")


def _invoke(legacy, uid, *args):
    command = (sys.executable, "-I", "-B", "-S", str(PROBE), *args)
    result = subprocess.run(command, **legacy.identity(uid, (legacy.PROPOSERS,)),
                            stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=5)
    legacy.require(result.returncode == 0 and not result.stderr,
                   f"Stage 7.N probe failed (exit={result.returncode}): {result.stderr[:400]}")
    return json.loads(result.stdout)


def _submit(legacy, agent, uid, resource):
    result = _invoke(legacy, uid, "submit", "stalled", str(agent), resource)
    legacy.require(type(result) is bool, "Unexpected Stage 7 admission result")
    return result


def run(legacy, agent, operator, controller_dir, target_dir, target, audit, inspector):
    # The stage driver owns temporary paths from Stage 6.E prepare().
    # There is no input slot for restored databases or external paths.
    require_fresh_paths(controller_dir, target_dir, audit)
    expected = {
        "healthy": ("NO_ACTION", False, ["mock.get_health"]),
        "conflict": ("ABSTAIN", False, ["mock.get_health", "mock.get_logs"]),
        "missing-health": ("ABSTAIN", False, ["mock.get_health", "mock.get_logs"]),
        "missing-logs": ("ABSTAIN", False, ["mock.get_health", "mock.get_logs"]),
        "stale-logs": ("ABSTAIN", False, ["mock.get_health", "mock.get_logs"]),
        "stalled": ("PROPOSE_RESTART", True, ["mock.get_health", "mock.get_logs"]),
    }
    for fixture, (disposition, proposal, sources) in expected.items():
        report = _invoke(legacy, legacy.AGENT, "report", fixture)
        legacy.require(report == {"disposition": disposition, "has_proposal": proposal, "sources": sources},
                       f"Unexpected Stage 7 incident disposition for {fixture}")
    print("PASS 7.N deterministic read-only investigation and two-source proposal", flush=True)

    evidence.run(legacy, agent, operator, controller_dir, target_dir, target, audit, inspector,
                 incident_proposal=partial(_submit, legacy, agent))
    effects = subprocess.run(
        (sys.executable, "-I", "-B", "-S", str(PROBE.with_name("stage46_native_probe.py")),
         "target-evidence", str(target_dir), str(target)),
        **legacy.identity(legacy.TARGET, (legacy.DISPATCHERS,)),
        stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=5,
    )
    legacy.require(effects.returncode == 0 and not effects.stderr, "Stage 7 Target evidence unavailable")
    observation = json.loads(effects.stdout)
    legacy.require(observation["count"] == 1 and len(observation["claims"]) == 2,
                   "Expected one simulated effect and one claim-only dispatch")
    print("PASS 7.N authenticated Stage 7 proposal, distinct approval, one effect and audited UNKNOWN", flush=True)
