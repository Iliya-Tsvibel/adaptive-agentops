# Phase 1 product architecture

Adaptive AgentOps helps platform engineers and technical reviewers demonstrate
which agent operation was requested, which identity requested it, what
deterministic policy decided, and what protected evidence was returned.

    Operator UI/API → Stage 7 Agent → Gateway → Scoped Reader → Synthetic fixture
                                         │
                                    SQLite audit

FastAPI exposes the local Operator and service routes. Stage 7 produces a
typed read request. Trusted routing derives identity. Gateway allows only
the bounded operation and resource, commits the policy decision, and calls
Reader. Reader independently checks caller and scope. Gateway checks the
typed observation and its incident/source bindings before recording success.
Agent checks again before consuming evidence and abstains on malformed or
unavailable data. The Operator serves redacted audit and Passport data.

Prompts guide proposals. Server-resolved identity and deterministic policy
grant read authority. The distinct historical mutation profile adds human
approval and atomic reservation. Integrated profiles have no mutation route.

| Profile | Trust and trade-off |
| --- | --- |
| Compose | Trusted host/browser and Docker daemon. Pinned TLS, pair credentials and scoped mounts support quick local setup. Project recreation rotates static demo credentials. |
| Disposable kind | Trusted cluster administrators, projected link audiences, CA-verified TokenReview and RBAC. Reachable Reader denials establish authorization. Enforced network isolation remains unverified. |
| Scoped Argo | Read-only Git, AppProject, named Deployment RBAC and independent admission. Metadata reconciles without arbitrary Pod-template rollout authority. |
| Historical Stage 4 | Native UDS/UID and protected state bound simulated effects and replay. Trusted restoration is outside its accepted scope. |

Audit is ephemeral in the integrated profiles. Production, durable recovery
and post-restore mutation remain outside the accepted scope.
[Compose contract](../tasks/stage8/product-runtime.md) ·
[Kubernetes contract](../tasks/stage8/kubernetes-product-lab.md) ·
[Accepted evidence ledger](../campaigns/stage8-progress.md)
