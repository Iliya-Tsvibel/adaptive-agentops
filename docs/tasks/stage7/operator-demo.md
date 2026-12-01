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
Inspect model_status and routes to distinguish model advice, policy-required
reads and denied route requests. READ_LOGS can add one log read. FINISH
is denied when a log read is pending. The model receives no raw source text
and has no authority to submit or approve a proposal.

On the reviewed Quadro T2000 host, Ollama 0.40.14 stalled in the CUDA
runner's warm-up with the installed model. Start a temporary CPU-only
daemon as your normal user using the same local model store. Use a
terminal with loopback access and port 11434 available:

```bash
OLLAMA_HOST=127.0.0.1:11434 OLLAMA_NO_CLOUD=1 OLLAMA_NUM_PARALLEL=1 \
  CUDA_VISIBLE_DEVICES=-1 OLLAMA_VULKAN=0 ollama serve
```

Run the commands below from a second terminal. Expect FINISH with one
read for healthy and READ_LOGS with two reads for stalled. Missing health
reports NO_OBSERVATION with two reads and skips inference. Stop the
temporary daemon when finished. The adapter keeps its 20-second HTTPX
read timeout and 30-second cooperative request deadline.

```bash
python -m adaptive_agentops.incident_investigation healthy --local-model
python -m adaptive_agentops.incident_investigation stalled --local-model
python -m adaptive_agentops.incident_investigation missing-health --local-model
```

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
