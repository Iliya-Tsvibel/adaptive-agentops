# Stage 7 operator demo

Run from an installed checkout.

```bash
python -m adaptive_agentops.incident_investigation healthy
python -m adaptive_agentops.incident_investigation stalled
python -m adaptive_agentops.incident_investigation stale-logs
```

The first report retains observation with NO_ACTION. The second includes
a typed simulated restart proposal with two fixture references. The third
abstains and identifies a stale record. A potentially malicious route
suggestion can be submitted with `--route`. It is parsed as a bounded
read-only request. Denied input is categorized without echoing its content.

Use `--local-model` only with the existing bounded Ollama configuration
on loopback and an already installed `qwen3.5:2b-q4_K_M` model. The
deterministic report remains available when inference is absent or fails.
A model decision can add a log read but cannot authorize a read beyond
scope, change verified facts or approve the proposal.

The report's `proposal` can be inspected and validated as
`MockRestartServiceProposal`. The existing
`stage4_boundary.hardened.submit_restart_proposal` entry point belongs to
the configured authenticated Agent under an active scoped grant.
No Stage 7 CLI option can submit or dispatch. For a fresh integrated
distinct-UID experiment, obtain approval for a reviewed staging profile
that includes the Stage 7 code. The accepted separate operator and
[inspection workflow](../stage6e/operator-demo.md) remain required.

Run the deterministic score and integrated ordinary regression separately.

```bash
PYTHONPATH=. python scripts/evaluate_stage7.py
python -m pytest -q tests/test_incident_investigation.py tests/test_stage7_integration.py
```
