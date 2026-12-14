# Adaptive AgentOps

Adaptive AgentOps controls and records what an AI agent can read during an incident investigation. A policy gateway authenticates the caller, checks which resources it may access, and records the decision before contacting a separate reader. The reader keeps its own record of protected reads.

## Local demo

The demo runs on one host using Linux containers, Docker Engine 28+, Compose v2, Bash, and OpenSSL. No cloud account or model API key is required.

```bash
bash scripts/p84_demo.sh up
```

Open the printed loopback URL and use the operator session key from the printed file path. Run a stalled investigation to see the health and log evidence, then try the forbidden read and inspect the audit trail. Run the printed cleanup command when finished.

The demo uses synthetic data and performs read-only investigations. Restart proposals are displayed for review.

## Architecture and verification

- [Architecture](docs/architecture/product-mvp.md)
- [Security model](SECURITY.md)
- [Compose runtime and verification](docs/tasks/stage8/product-runtime.md)
- [Kubernetes workload identity and GitOps lab](docs/tasks/stage8/kubernetes-product-lab.md)

The accepted source version is `0.2.0rc1`, verified for the documented nonproduction profiles.
