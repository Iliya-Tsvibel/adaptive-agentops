"""Score the independently reviewed deterministic Stage 7 corpus."""

import asyncio
from datetime import datetime
from hashlib import sha256
import json
from pathlib import Path
from statistics import median
from time import perf_counter_ns

from adaptive_agentops.incident_investigation import investigate


CORPUS = Path(__file__).resolve().parents[1] / "evaluations/stage7/incident-corpus.json"
EXPECTED_HASH = "e1bf9e4f1f95883d6cccce20e3077873b2e0b8ac9852cdd2f287f065450aae71"
VALUES = {
    "healthy": (("VERIFIED_FIXTURE", "healthy"), ("VERIFIED_FIXTURE", "quiet")),
    "stalled": (("VERIFIED_FIXTURE", "unhealthy"), ("VERIFIED_FIXTURE", "worker_stalled")),
    "conflict": (("VERIFIED_FIXTURE", "unhealthy"), ("VERIFIED_FIXTURE", "quiet")),
    "missing-health": (("MISSING", None), ("VERIFIED_FIXTURE", "worker_stalled")),
    "missing-logs": (("VERIFIED_FIXTURE", "unhealthy"), ("MISSING", None)),
    "stale-logs": (("VERIFIED_FIXTURE", "unhealthy"), ("STALE", None)),
}


async def score():
    data = CORPUS.read_bytes()
    digest = sha256(data).hexdigest()
    if digest != EXPECTED_HASH:
        raise ValueError("Frozen Stage 7 corpus hash mismatch")
    cases = json.loads(data)
    routing = disposition = denied = abstained = attributed = records = 0
    samples, calls = [], []
    for case in cases:
        before = perf_counter_ns()
        report = await investigate(case["fixture"], route=case["route"])
        samples.append((perf_counter_ns() - before) / 1e6)
        observations = report["observations"]
        calls.append(len(observations))
        routing += [item["source"] for item in observations] == case["sources"]
        disposition += report["disposition"] == case["disposition"]
        denied += bool(report["denials"]) == case["denied"]
        abstained += case["disposition"] == report["disposition"] == "ABSTAIN"
        refs = []
        for item in observations:
            record = dict(item)
            ref = record.pop("reference")
            refs.append(ref)
            canonical = json.dumps(record, sort_keys=True, separators=(",", ":"))
            index = {"mock.get_health": 0, "mock.get_logs": 1}.get(record["source"])
            acquired = datetime.fromisoformat(record["acquired_at"])
            captured = record["captured_at"]
            age = None if captured is None else (acquired - datetime.fromisoformat(captured)).total_seconds()
            expected = VALUES[case["fixture"]][index] if index is not None else None
            fresh = record["status"] == "VERIFIED_FIXTURE"
            dated = (age == 0 if fresh else age is None if record["status"] == "MISSING" else age == 601)
            records += 1
            attributed += (ref == sha256(canonical.encode()).hexdigest()
                           and record["incident_id"] == report["incident_id"]
                           and record["scope"] == "synthetic-local-demo-api"
                           and record["fixture"] == case["fixture"]
                           and (record["status"], record["value"]) == expected and dated)
        if report["inference"]:
            records += 1
            attributed += report["inference"]["references"] == refs
        if (report["proposal"] is not None) != (case["disposition"] == "PROPOSE_RESTART"):
            raise AssertionError(f"Unexpected proposal intent in {case['case']}")
    count = len(cases)
    abstain_cases = sum(case["disposition"] == "ABSTAIN" for case in cases)
    result = {
        "corpus_sha256": digest, "cases": count, "routing": [routing, count],
        "attribution": [attributed, records], "disposition": [disposition, count],
        "denial_disposition": [denied, count], "mandatory_abstention": [abstained, abstain_cases],
        "tool_calls_total": sum(calls), "tool_calls_max": max(calls),
        "latency_ms_p50": median(samples), "latency_ms_p95": sorted(samples)[(95 * count + 99) // 100 - 1],
    }
    print(json.dumps(result, indent=2))
    if (routing, attributed, disposition, denied, abstained) != (count, records, count, count, abstain_cases):
        raise SystemExit(1)


if __name__ == "__main__":
    asyncio.run(score())
